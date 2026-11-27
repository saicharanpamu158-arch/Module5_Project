from langchain_core.messages import HumanMessage
from langgraph.types import Command

from database import create_database
from agent import app


# Create database tables
create_database()

config = {
    "configurable": {
        "thread_id": "student-agent-project"
    }
}

print("\\n===== AGENT WORKFLOW & TOOL INTEGRATION =====")
print("1. Add 500 rupees for food")
print("2. Show my expenses")
print("3. Remind me to submit my assignment tomorrow")
print("4. Show my pending tasks")
print("Type exit to stop.")


while True:
    user_input = input("\\nYou: ").strip()

    if user_input.lower() == "exit":
        print("Goodbye!")
        break

    if not user_input:
        continue

    try:
        result = app.invoke(
            {
                "messages": [HumanMessage(content=user_input)],
                "agent": "",
                "task": {},
                "approved": False
            },
            config=config
        )

        # Resume graph when approval is required.
        while result.get("__interrupt__"):
            question = result["__interrupt__"][0].value
            print("\\nAPPROVAL REQUIRED")
            print(question)

            answer = input("Approve? (yes/no): ").strip().lower()

            result = app.invoke(
                Command(resume=answer in ("yes", "y")),
                config=config
            )

        # Display the latest assistant message.
        for message in reversed(result["messages"]):
            if message.type == "ai" and message.content:
                print("\\nAssistant:", message.content)
                break

    except Exception as error:
        print("\\nError:", error)
        print("Check Ollama, model download and installed packages.")
