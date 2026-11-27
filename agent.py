from langchain_ollama import ChatOllama
from langchain_core.messages import SystemMessage, AIMessage, HumanMessage
from langgraph.graph import StateGraph, START, END
from langgraph.prebuilt import ToolNode
from langgraph.checkpoint.memory import MemorySaver
from langgraph.types import interrupt

from state import AgentState
from database import add_task_record
from tools import add_expense, show_expenses, prepare_task, show_tasks


# STEP 2: Connect to Ollama
llm = ChatOllama(
    model="qwen2.5:7b",
    temperature=0
)


# STEP 3: Connect tools to the agents
expense_llm = llm.bind_tools([add_expense, show_expenses])
task_llm = llm.bind_tools([prepare_task, show_tasks])

# prepare_task is handled by the graph after approval.
tools_node = ToolNode([add_expense, show_expenses, show_tasks])


# STEP 4: Define Nodes

def supervisor_node(state: AgentState):
    # Simple routing using Python keywords.
    # This keeps the supervisor easy to understand for students.
    user_text = ""

    for message in reversed(state["messages"]):
        if isinstance(message, HumanMessage):
            user_text = message.content.lower()
            break

    expense_words = [
        "expense", "spent", "spend", "food", "shopping",
        "transport", "groceries", "rent", "bill"
    ]

    task_words = [
        "task", "remind", "reminder", "assignment",
        "project", "meeting", "pending", "todo"
    ]

    if any(word in user_text for word in expense_words):
        return {
            "agent": "expense",
            "messages": [AIMessage(content="Supervisor selected Expense Agent.")]
        }

    if any(word in user_text for word in task_words):
        return {
            "agent": "task",
            "messages": [AIMessage(content="Supervisor selected Task Agent.")]
        }

    return {
        "agent": "none",
        "messages": [AIMessage(
            content="I can help with expenses and tasks. "
                    "Try adding an expense or creating a task."
        )]
    }


def expense_node(state: AgentState):
    response = expense_llm.invoke(
        [
            SystemMessage(content="""
You are the Expense Agent.
Use add_expense when the user gives an amount and category.
Use show_expenses when the user asks to view expenses.
Ask for missing details. Do not claim success unless a tool confirms it.
""")
        ] + state["messages"]
    )

    return {"messages": [response]}


def task_node(state: AgentState):
    response = task_llm.invoke(
        [
            SystemMessage(content="""
You are the Task Agent.
If the user wants to create a task and has supplied the task name and
due date, call prepare_task with those details.
Do not ask again for information already in the user's message.
If details are missing, ask only for the missing information.
Use show_tasks to list pending tasks.
Never say a task is saved; prepare_task only prepares it.
""")
        ] + state["messages"]
    )

    task_details = {}

    for tool_call in response.tool_calls:
        if tool_call["name"] == "prepare_task":
            task_details = {
                "task": tool_call["args"].get("task", ""),
                "due_date": tool_call["args"].get("due_date", "")
            }
            break

    return {
        "messages": [response],
        "task": task_details
    }


# STEP 5: Define Conditional Edges

def route_supervisor(state: AgentState):
    if state["agent"] == "expense":
        return "expense"
    if state["agent"] == "task":
        return "task"
    return END


def route_expense(state: AgentState):
    last_message = state["messages"][-1]

    if last_message.tool_calls:
        return "tools"

    return END


def route_task(state: AgentState):
    last_message = state["messages"][-1]

    for tool_call in last_message.tool_calls:
        if tool_call["name"] == "prepare_task":
            return "approval"

        if tool_call["name"] == "show_tasks":
            return "tools"

    return END


# STEP 6: Human Approval Node

def approval_node(state: AgentState):
    task = state["task"]

    if not task.get("task") or not task.get("due_date"):
        return {"approved": False}

    answer = interrupt(
        f"Approve this task?\\n"
        f"Task: {task['task']}\\n"
        f"Due date: {task['due_date']}\\n"
        "Enter yes or no."
    )

    return {"approved": answer is True}


def route_approval(state: AgentState):
    if state["approved"]:
        return "save"
    return "reject"


def save_task_node(state: AgentState):
    task = state["task"]

    try:
        add_task_record(task["task"], task["due_date"])
        message = (
            f"Task saved successfully: {task['task']} "
            f"(Due: {task['due_date']})."
        )
    except Exception as error:
        message = f"Error while saving task: {error}"

    return {
        "messages": [AIMessage(content=message)],
        "task": {}
    }


def reject_task_node(state: AgentState):
    return {
        "messages": [
            AIMessage(content="Task was not saved because approval was declined.")
        ],
        "task": {}
    }


def route_after_tools(state: AgentState):
    if state["agent"] == "expense":
        return "expense"
    return "task"


# STEP 7: Create Graph

workflow = StateGraph(AgentState)

workflow.add_node("supervisor", supervisor_node)
workflow.add_node("expense", expense_node)
workflow.add_node("task", task_node)
workflow.add_node("tools", tools_node)
workflow.add_node("approval", approval_node)
workflow.add_node("save", save_task_node)
workflow.add_node("reject", reject_task_node)

# Connect START to Supervisor
workflow.add_edge(START, "supervisor")

# Supervisor chooses the specialist
workflow.add_conditional_edges(
    "supervisor",
    route_supervisor,
    {
        "expense": "expense",
        "task": "task",
        END: END
    }
)

# Expense Agent decides whether to call a tool
workflow.add_conditional_edges(
    "expense",
    route_expense,
    {
        "tools": "tools",
        END: END
    }
)

# Task Agent decides whether to show tasks or request approval
workflow.add_conditional_edges(
    "task",
    route_task,
    {
        "tools": "tools",
        "approval": "approval",
        END: END
    }
)

# Approval decides whether to save or reject
workflow.add_conditional_edges(
    "approval",
    route_approval,
    {
        "save": "save",
        "reject": "reject"
    }
)

# After a tool runs, return to the relevant agent
workflow.add_conditional_edges(
    "tools",
    route_after_tools,
    {
        "expense": "expense",
        "task": "task"
    }
)

workflow.add_edge("save", END)
workflow.add_edge("reject", END)


# STEP 8: Add Memory and Compile Graph
memory = MemorySaver()

app = workflow.compile(checkpointer=memory)
