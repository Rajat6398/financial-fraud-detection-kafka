import sqlite3
from src.config import DB_PATH

def get_connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    return sqlite3.connect(DB_PATH)

def initialize_database():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS transaction_predictions (
                transaction_id TEXT PRIMARY KEY,
                transaction_type TEXT NOT NULL,
                amount REAL NOT NULL,
                hour INTEGER NOT NULL,
                fraud_probability REAL NOT NULL,
                predicted_fraud INTEGER NOT NULL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)
