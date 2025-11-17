# database.py (Conceptual - requires additional libraries like 'sqlite3' or 'SQLAlchemy')

import sqlite3

DATABASE_NAME = "smart_todo.db"

def init_db():
    """Initializes the SQLite database and creates the Tasks table."""
    conn = sqlite3.connect(DATABASE_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY,
            description TEXT NOT NULL,
            priority TEXT NOT NULL,
            category TEXT NOT NULL,
            deadline_date DATETIME,
            is_completed BOOLEAN NOT NULL DEFAULT 0,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        );
    """)
    conn.commit()
    conn.close()

# You would call init_db() when the application starts.