
import sqlite3
from datetime import datetime


class MemoryManager:
    def __init__(self, database_path="database/jarvis.db"):
        self.database_path = database_path
        self.create_database()

    def connect(self):
        return sqlite3.connect(self.database_path)

    def create_database(self):
        with self.connect() as connection:
            connection.execute("""
                CREATE TABLE IF NOT EXISTS memories (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    content TEXT NOT NULL,
                    category TEXT DEFAULT 'general',
                    created_at TEXT NOT NULL
                )
            """)

    def save_memory(self, content, category="general"):
        with self.connect() as connection:
            connection.execute(
                """
                INSERT INTO memories (content, category, created_at)
                VALUES (?, ?, ?)
                """,
                (content, category, datetime.now().isoformat())
            )
        return True

    def get_memories(self, category=None):
        with self.connect() as connection:
            if category:
                cursor = connection.execute(
                    "SELECT id, content, category, created_at FROM memories WHERE category = ?",
                    (category,)
                )
            else:
                cursor = connection.execute(
                    "SELECT id, content, category, created_at FROM memories"
                )
            return cursor.fetchall()

    def search_memories(self, keyword):
        with self.connect() as connection:
            cursor = connection.execute(
                """
                SELECT id, content, category, created_at
                FROM memories
                WHERE content LIKE ?
                """,
                (f"%{keyword}%",)
            )
            return cursor.fetchall()

    def delete_memory(self, memory_id):
        with self.connect() as connection:
            cursor = connection.execute(
                "DELETE FROM memories WHERE id = ?",
                (memory_id,)
            )
            return cursor.rowcount > 0
