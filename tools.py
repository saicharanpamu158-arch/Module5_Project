from langchain_core.tools import tool
from database import add_expense_record, get_expenses, get_tasks


# EXPENSE TOOLS

@tool
def add_expense(amount: float, category: str) -> str:
    """Save an expense with its amount and category."""
    try:
        if amount <= 0:
            return "Amount must be greater than zero."

        if not category.strip():
            return "Please provide an expense category."

        add_expense_record(amount, category)
        return f"Expense saved: Rs.{amount} for {category}."

    except Exception as error:
        return f"Could not save expense: {error}"


@tool
def show_expenses() -> str:
    """Show all saved expenses."""
    try:
        rows = get_expenses()

        if not rows:
            return "No expenses found."

        return "\n".join(
            f"Rs.{amount} - {category}"
            for amount, category in rows
        )

    except Exception as error:
        return f"Could not read expenses: {error}"


# TASK TOOLS

@tool
def prepare_task(task: str, due_date: str) -> str:
    """Prepare a task for approval. This function does not save it."""
    if not task.strip() or not due_date.strip():
        return "Task name and due date are required."

    return f"Task prepared: {task}, due: {due_date}."


@tool
def show_tasks() -> str:
    """Show all pending tasks."""
    try:
        rows = get_tasks()

        if not rows:
            return "No pending tasks."

        return "\n".join(
            f"{task} - Due: {due_date}"
            for task, due_date in rows
        )

    except Exception as error:
        return f"Could not read tasks: {error}"
