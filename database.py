import sqlite3
from datetime import datetime
from typing import List, Tuple

# Define the database file name
DB_NAME = "finance.db"


def init_db():
    """
    Initializes the database connection.
    Creates the 'expenses' table if it does not exist yet.
    """
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            amount REAL NOT NULL,
            category TEXT,
            date TEXT
        )
    ''')

    conn.commit()
    conn.close()


def add_expense(amount: float, category: str):
    """
    Inserts a new expense record into the database.
    """
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    current_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    cursor.execute('INSERT INTO expenses (amount, category, date) VALUES (?, ?, ?)',
                   (amount, category, current_date))

    conn.commit()
    conn.close()


def get_category_summary() -> List[Tuple[str, float]]:
    """
    Groups expenses by category and sums them up.

    Returns:
        List of tuples: [('Pizza', 150.0), ('Taxi', 50.0), ...]
    """
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    # SQL query to group by category and sum amounts
    cursor.execute('SELECT category, SUM(amount) FROM expenses GROUP BY category')
    results = cursor.fetchall()

    conn.close()
    return results


def get_recent_expenses(limit=10) -> List[Tuple]:
    """
    Fetches the last 'limit' expenses to show history and IDs.
    Returns: List of tuples (id, amount, category, date)
    """
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    # Get last items, ordered by ID descending (newest first)
    cursor.execute('SELECT id, amount, category, date FROM expenses ORDER BY id DESC LIMIT ?', (limit,))
    results = cursor.fetchall()

    conn.close()
    return results


def delete_expense(expense_id: int) -> bool:
    """
    Deletes an expense by its ID.
    Returns: True if deleted, False if ID not found.
    """
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    # Check if exists first (optional, but good for feedback)
    cursor.execute('SELECT id FROM expenses WHERE id = ?', (expense_id,))
    if not cursor.fetchone():
        conn.close()
        return False

    # Delete the row
    cursor.execute('DELETE FROM expenses WHERE id = ?', (expense_id,))
    conn.commit()
    conn.close()
    return True