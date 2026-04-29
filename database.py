import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "expenses.db"

def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS transactions (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            date        TEXT    NOT NULL,
            type        TEXT    NOT NULL,
            category    TEXT    NOT NULL,
            description TEXT,
            amount      REAL    NOT NULL
        )
    """)
    conn.commit()
    conn.close()
    print("Database initialized!")

def add_transaction(date, ttype, category, amount, description=""):
    conn = get_connection()
    conn.execute(
        "INSERT INTO transactions (date, type, category, description, amount) VALUES (?, ?, ?, ?, ?)",
        (date, ttype, category, description, amount),
    )
    conn.commit()
    conn.close()

def get_all_transactions():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM transactions ORDER BY date DESC").fetchall()
    conn.close()
    return [dict(r) for r in rows]

def get_transactions_by_month(year, month):
    month_str = f"{year}-{month:02d}"
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM transactions WHERE date LIKE ? ORDER BY date",
        (f"{month_str}%",),
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]

def delete_transaction(tid):
    conn = get_connection()
    conn.execute("DELETE FROM transactions WHERE id = ?", (tid,))
    conn.commit()
    conn.close()

init_db()