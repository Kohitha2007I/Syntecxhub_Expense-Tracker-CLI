"""
database.py — SQLite persistence layer for Expense Tracker
"""
import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "expenses.db")


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS transactions (
                id        INTEGER PRIMARY KEY AUTOINCREMENT,
                date      TEXT    NOT NULL,
                type      TEXT    NOT NULL,
                category  TEXT    NOT NULL,
                amount    REAL    NOT NULL,
                note      TEXT    DEFAULT ''
            )
        """)
        conn.commit()


def add_transaction(date, type_, category, amount, note=""):
    with get_connection() as conn:
        cur = conn.execute(
            "INSERT INTO transactions (date, type, category, amount, note) VALUES (?,?,?,?,?)",
            (date, type_, category, amount, note),
        )
        conn.commit()
        return cur.lastrowid


def list_transactions(month=None, type_=None):
    query = "SELECT * FROM transactions WHERE 1=1"
    params = []
    if month:
        query += " AND strftime('%Y-%m', date) = ?"
        params.append(month)
    if type_:
        query += " AND type = ?"
        params.append(type_)
    query += " ORDER BY date DESC"
    with get_connection() as conn:
        return conn.execute(query, params).fetchall()


def delete_transaction(id_):
    with get_connection() as conn:
        conn.execute("DELETE FROM transactions WHERE id = ?", (id_,))
        conn.commit()


def monthly_summary(month):
    with get_connection() as conn:
        rows = conn.execute("""
            SELECT type, category, SUM(amount) AS total
            FROM transactions
            WHERE strftime('%Y-%m', date) = ?
            GROUP BY type, category
            ORDER BY type, total DESC
        """, (month,)).fetchall()
    return rows


def all_months():
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT DISTINCT strftime('%Y-%m', date) AS m FROM transactions ORDER BY m DESC"
        ).fetchall()
    return [r["m"] for r in rows]