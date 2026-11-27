# Agent Workflow & Tool Integration – Module 5

This project follows the syllabus:
- Tools/functions
- Agent state
- Memory/checkpointing
- Human-in-the-loop approval
- Error handling
- Optional multi-agent pattern

## Files
- `main.py` – terminal input and approval
- `agent.py` – LangGraph nodes, edges and workflow
- `state.py` – TypedDict state
- `tools.py` – LangChain tools
- `database.py` – SQLite functions
- `requirements.txt` – dependencies

## Setup (Windows)

```bash
python -m venv .venv
.venv\\Scripts\\activate
pip install -r requirements.txt
ollama pull qwen2.5:7b
python main.py
```

If Ollama is not running, open another terminal and run `ollama serve`.

## Test prompts
1. `Add 500 rupees for food`
2. `Show my expenses`
3. `Remind me to submit my assignment tomorrow`
4. Answer `yes` at approval.
5. `Show my pending tasks`
6. Create another task and answer `no`.

## How approval works
The Task Agent calls `prepare_task`. This function does not save anything.
LangGraph pauses at `interrupt()` and asks the user for approval.
Only the `save_task_node` writes to SQLite after approval.
If the user says no, the reject node finishes without saving.

## Syllabus mapping
- Tools: add_expense, show_expenses, prepare_task, show_tasks
- State: AgentState in state.py
- Memory: MemorySaver in agent.py
- Approval: interrupt() in approval_node
- Error handling: validation and try/except blocks
- Multi-agent: Supervisor, Expense Agent and Task Agent

## Teaching note
The code uses the same StateGraph, node, edge, conditional edge, START,
END, compile and invoke patterns used in class. Supervisor routing uses
simple Python keyword checks; specialist agents use Ollama tool calling.

This version handles one specialist per user message. MemorySaver keeps
checkpoints in memory while the program runs. SQLite records persist.
Due dates are stored as text; this project does not send scheduled alerts.
