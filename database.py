import sqlite3

DB_NAME = "assistant.db"


def create_database():
    conn = sqlite3.connect(DB_NAME)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            amount REAL NOT NULL,
            category TEXT NOT NULL
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            task TEXT NOT NULL,
            due_date TEXT NOT NULL,
            status TEXT DEFAULT 'Pending'
        )
    """)

    conn.commit()
    conn.close()


def add_expense_record(amount, category):
    conn = sqlite3.connect(DB_NAME)
    conn.execute(
        "INSERT INTO expenses (amount, category) VALUES (?, ?)",
        (amount, category)
    )
    conn.commit()
    conn.close()


def get_expenses():
    conn = sqlite3.connect(DB_NAME)
    rows = conn.execute(
        "SELECT amount, category FROM expenses ORDER BY id DESC"
    ).fetchall()
    conn.close()
    return rows


def add_task_record(task, due_date):
    conn = sqlite3.connect(DB_NAME)
    conn.execute(
        "INSERT INTO tasks (task, due_date) VALUES (?, ?)",
        (task, due_date)
    )
    conn.commit()
    conn.close()


def get_tasks():
    conn = sqlite3.connect(DB_NAME)
    rows = conn.execute(
        "SELECT task, due_date FROM tasks "
        "WHERE status = 'Pending' ORDER BY id DESC"
    ).fetchall()
    conn.close()
    return rows
