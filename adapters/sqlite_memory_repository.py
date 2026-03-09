import sqlite3
import logging
import os
from typing import List
from domain.memory import MemoryRepository, Message

logger = logging.getLogger('bot.sqlite_memory')

class SQLiteMemoryRepository(MemoryRepository):
    def __init__(self, db_path: str = "memory.db"):
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        # Ensure parent directory exists
        db_dir = os.path.dirname(os.path.abspath(self.db_path))
        if db_dir:
            os.makedirs(db_dir, exist_ok=True)
            
        with sqlite3.connect(self.db_path) as conn:
            # Enable WAL mode for better concurrency
            conn.execute("PRAGMA journal_mode=WAL")
            conn.execute("""
                CREATE TABLE IF NOT EXISTS messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    conversation_id TEXT NOT NULL,
                    role TEXT NOT NULL,
                    content TEXT NOT NULL,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """)
            conn.execute("CREATE INDEX IF NOT EXISTS idx_conv_id ON messages(conversation_id)")
            conn.commit()

    def add_message(self, message: Message):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                "INSERT INTO messages (conversation_id, role, content) VALUES (?, ?, ?)",
                (message.conversation_id, message.role, message.content)
            )
            conn.commit()

    def get_messages(self, conversation_id: str, limit: int) -> List[Message]:
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute(
                """
                SELECT conversation_id, role, content, timestamp 
                FROM messages 
                WHERE conversation_id = ? 
                ORDER BY timestamp DESC 
                LIMIT ?
                """,
                (conversation_id, limit)
            )
            rows = cursor.fetchall()
            messages = []
            for row in reversed(rows):
                messages.append(Message(
                    conversation_id=row[0],
                    role=row[1],
                    content=row[2],
                    timestamp=row[3]
                ))
            return messages

    def clear(self, conversation_id: str):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("DELETE FROM messages WHERE conversation_id = ?", (conversation_id,))
            conn.commit()
