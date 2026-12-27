
"""SQLite database configuration."""

import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

DATABASE_DIR = BASE_DIR / "database"
DATABASE_PATH = DATABASE_DIR / "expenses.db"


def get_connection():

    DATABASE_DIR.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DATABASE_PATH)

    connection.row_factory = sqlite3.Row

    connection.execute("PRAGMA foreign_keys = ON")

    return connection


def initialize_database():

    with get_connection() as connection:

        connection.executescript("""

        CREATE TABLE IF NOT EXISTS categories (

            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category_name TEXT NOT NULL UNIQUE

        );

        CREATE TABLE IF NOT EXISTS transactions (

            id INTEGER PRIMARY KEY AUTOINCREMENT,
            transaction_date TEXT NOT NULL,
            description TEXT NOT NULL,
            amount REAL NOT NULL CHECK(amount > 0),
            transaction_type TEXT NOT NULL
                CHECK(transaction_type IN ('Debit', 'Credit')),
            category_id INTEGER NOT NULL,

            FOREIGN KEY(category_id)
            REFERENCES categories(id)

        );

        CREATE TABLE IF NOT EXISTS file_processing_history (

            id INTEGER PRIMARY KEY AUTOINCREMENT,
            file_name TEXT NOT NULL,
            file_hash TEXT NOT NULL,
            total_records INTEGER DEFAULT 0,
            success_records INTEGER DEFAULT 0,
            failed_records INTEGER DEFAULT 0,
            status TEXT NOT NULL,
            started_at TEXT NOT NULL,
            completed_at TEXT,
            error_message TEXT

        );

        CREATE INDEX IF NOT EXISTS idx_transaction_date
        ON transactions(transaction_date);

        """)

        categories = [
            "Food",
            "Grocery",
            "Travel",
            "Shopping",
            "Medical",
            "Bills",
            "Others",
            "Income"
        ]

        connection.executemany(
            """
            INSERT OR IGNORE INTO categories(category_name)
            VALUES (?)
            """,
            [(category,) for category in categories]
        )


def get_category_id(connection, category_name):

    connection.execute(
        """
        INSERT OR IGNORE INTO categories(category_name)
        VALUES (?)
        """,
        (category_name,)
    )

    result = connection.execute(
        """
        SELECT id FROM categories
        WHERE category_name = ?
        """,
        (category_name,)
    ).fetchone()

    return result["id"]


def get_latest_transaction_month():

    with get_connection() as connection:

        result = connection.execute(
            """
            SELECT MAX(substr(transaction_date, 1, 7)) AS month
            FROM transactions
            """
        ).fetchone()

    return result["month"] if result else None
