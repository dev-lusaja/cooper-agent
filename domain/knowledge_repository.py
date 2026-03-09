from abc import ABC, abstractmethod
from typing import List, Dict, Optional
from dataclasses import dataclass

@dataclass
class KnowledgeResult:
    content: str
    metadata: Dict[str, any]
    score: float

class KnowledgeRepository(ABC):
    @abstractmethod
    async def search(self, query: str, limit: int = 5) -> List[KnowledgeResult]:
        """Searches for information semantically similar to the query."""
        pass

    @abstractmethod
    async def add_document(self, content: str, metadata: Optional[Dict[str, any]] = None):
        """Adds a document to the knowledge store."""
        pass

    @abstractmethod
    async def clear(self):
        """Deletes all stored knowledge."""
        pass
