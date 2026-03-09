import sqlite3
import os
import sys
from dotenv import load_dotenv

def inspect_memory():
    load_dotenv()

    db_path = os.getenv("MEMORY_DB_PATH", "memory.db")
        
    if not os.path.exists(db_path):
        print(f"Error: Database file '{db_path}' not found.")
        return

    print(f"--- Inspecting SQLite Memory: {db_path} ---")
    
    try:
        with sqlite3.connect(db_path) as conn:
            cursor = conn.execute("SELECT conversation_id, role, content, timestamp FROM messages ORDER BY timestamp ASC")
            rows = cursor.fetchall()
            
            if not rows:
                print("Memory is empty.")
                return

            current_conv = None
            for row in rows:
                conv_id, role, content, timestamp = row
                
                if conv_id != current_conv:
                    print(f"\n[Conversation: {conv_id}]")
                    current_conv = conv_id
                
                prefix = "  👤 User" if role == "user" else "  🤖 Agent"
                print(f"{timestamp} | {prefix}: {content[:100]}{'...' if len(content) > 100 else ''}")
                
    except Exception as e:
        print(f"Error reading database: {e}")

if __name__ == "__main__":
    inspect_memory()
