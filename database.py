"""SQLite database configuration and backward-compatible schema migration."""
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


def _add_column_if_missing(connection, table, column, declaration):
    columns = {row["name"] for row in connection.execute(f"PRAGMA table_info({table})")}
    if column not in columns:
        connection.execute(f"ALTER TABLE {table} ADD COLUMN {column} {declaration}")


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
            transaction_type TEXT NOT NULL CHECK(transaction_type IN ('Debit', 'Credit')),
            category_id INTEGER NOT NULL,
            FOREIGN KEY(category_id) REFERENCES categories(id)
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
        """)
        # Non-destructive migration: existing rows are retained and labelled Legacy.
        for column, declaration in [
            ("person_name", "TEXT NOT NULL DEFAULT 'Legacy'"),
            ("source", "TEXT NOT NULL DEFAULT 'Custom'"),
            ("external_transaction_id", "TEXT"),
            ("utr_no", "TEXT"),
            ("account", "TEXT"),
        ]:
            _add_column_if_missing(connection, "transactions", column, declaration)
        _add_column_if_missing(connection, "file_processing_history", "person_name", "TEXT NOT NULL DEFAULT 'Legacy'")
        _add_column_if_missing(connection, "file_processing_history", "source", "TEXT NOT NULL DEFAULT 'Custom'")
        connection.executescript("""
        CREATE INDEX IF NOT EXISTS idx_transaction_date ON transactions(transaction_date);
        CREATE INDEX IF NOT EXISTS idx_transaction_person_date ON transactions(person_name, transaction_date);
        CREATE INDEX IF NOT EXISTS idx_transaction_source ON transactions(source);
        CREATE INDEX IF NOT EXISTS idx_history_hash_person ON file_processing_history(file_hash, person_name, source);
        CREATE UNIQUE INDEX IF NOT EXISTS uq_transaction_external_id
            ON transactions(person_name, source, external_transaction_id)
            WHERE external_transaction_id IS NOT NULL AND external_transaction_id <> '';
        CREATE UNIQUE INDEX IF NOT EXISTS uq_transaction_person_utr
            ON transactions(person_name, utr_no)
            WHERE utr_no IS NOT NULL AND utr_no <> '';
        """)
        categories = ["Food", "Grocery", "Travel", "Shopping", "Medical", "Bills", "Others", "Income"]
        connection.executemany("INSERT OR IGNORE INTO categories(category_name) VALUES (?)", [(c,) for c in categories])


def get_category_id(connection, category_name):
    connection.execute("INSERT OR IGNORE INTO categories(category_name) VALUES (?)", (category_name,))
    result = connection.execute("SELECT id FROM categories WHERE category_name = ?", (category_name,)).fetchone()
    return result["id"]


def get_latest_transaction_month(person_name=None):
    with get_connection() as connection:
        if person_name:
            result = connection.execute("SELECT MAX(substr(transaction_date,1,7)) AS month FROM transactions WHERE person_name=?", (person_name,)).fetchone()
        else:
            result = connection.execute("SELECT MAX(substr(transaction_date,1,7)) AS month FROM transactions").fetchone()
    return result["month"] if result else None
