import os
import sqlite3
import logging
from abc import ABC, abstractmethod
from typing import List, Dict, Optional
from datetime import datetime
from dataclasses import dataclass

logger = logging.getLogger('bot.memory')

@dataclass
class Message:
    conversation_id: str
    role: str
    content: str
    timestamp: datetime = None

    def to_dict(self) -> Dict[str, str]:
        return {"role": self.role, "content": self.content}

class MemoryException(Exception):
    pass

class MemoryRepository(ABC):
    @abstractmethod
    def add_message(self, message: Message):
        pass

    @abstractmethod
    def get_messages(self, conversation_id: str, limit: int) -> List[Message]:
        pass

    @abstractmethod
    def clear(self, conversation_id: str):
        pass

class MemoryManager:
    def __init__(self, repository: MemoryRepository, max_history: int = None):
        self.repository = repository
        self.max_history = max_history or int(os.getenv("MEMORY_MAX_HISTORY", 15))

    def add_message(self, conversation_id: str, role: str, content: str):
        try:
            message = Message(conversation_id=str(conversation_id), role=role, content=content)
            self.repository.add_message(message)
        except Exception as e:
            raise MemoryException(f"Error adding message to memory: {e}")

    def get_messages(self, conversation_id: str) -> List[Dict[str, str]]:
        try:
            messages = self.repository.get_messages(str(conversation_id), self.max_history)
            return [msg.to_dict() for msg in messages]
        except Exception as e:
            raise MemoryException(f"Error getting messages from memory: {e}")

    def clear(self, conversation_id: str):
        try:
            self.repository.clear(str(conversation_id))
        except Exception as e:
            raise MemoryException(f"Error clearing memory: {e}")
