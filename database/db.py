import sqlite3
from pathlib import Path
from contextlib import closing

# Database location
DB_PATH = Path(__file__).parent / "expenses.db"


# Connect to database
def get_connection():
    return sqlite3.connect(DB_PATH)


# Create table
def create_table():

    with closing(get_connection()) as conn:

        conn.execute("""
            CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT NOT NULL,
                description TEXT NOT NULL,
                category TEXT NOT NULL,
                amount REAL NOT NULL CHECK(amount > 0)
            )
        """)

        conn.commit()


# CREATE: Add expense
def add_expense(date, description, category, amount):

    with closing(get_connection()) as conn:

        conn.execute("""
            INSERT INTO expenses
            (date, description, category, amount)
            VALUES (?, ?, ?, ?)
        """, (date, description, category, amount))

        conn.commit()


# READ: Retrieve expenses
def get_expenses():

    with closing(get_connection()) as conn:

        cursor = conn.execute("""
            SELECT id, date, description, category, amount
            FROM expenses
            ORDER BY date DESC, id DESC
        """)

        return cursor.fetchall()


# UPDATE: Edit expense
def update_expense(
    expense_id, date, description, category, amount
):

    with closing(get_connection()) as conn:

        cursor = conn.execute("""
            UPDATE expenses
            SET date = ?,
                description = ?,
                category = ?,
                amount = ?
            WHERE id = ?
        """, (
            date,
            description,
            category,
            amount,
            expense_id
        ))

        conn.commit()

        return cursor.rowcount > 0


# DELETE: Remove expense
def delete_expense(expense_id):

    with closing(get_connection()) as conn:

        cursor = conn.execute("""
            DELETE FROM expenses
            WHERE id = ?
        """, (expense_id,))

        conn.commit()

        return cursor.rowcount > 0


# Test database
if __name__ == "__main__":

    create_table()

    print("Database is ready!")