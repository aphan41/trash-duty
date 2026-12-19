import sqlite3


def get_db():
    conn = sqlite3.connect("trash.db")
    conn.row_factory = sqlite3.Row
    return conn


def initialize_db():
    with get_db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS rotation (
                id INTEGER PRIMARY KEY,
                current_index INTEGER NOT NULL,
                is_full INTEGER NOT NULL
            )
        """)

        conn.execute("""
            INSERT OR IGNORE INTO rotation
            VALUES (1, 0, 0)
        """)


if __name__ == "__main__":
    initialize_db()
    print("Database created successfully!")