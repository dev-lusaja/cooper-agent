import os
import chromadb
from chromadb.config import Settings
from typing import List, Dict, Optional
from domain.knowledge_repository import KnowledgeRepository, KnowledgeResult
from domain.model import ModelManager

class ChromaRepository(KnowledgeRepository):
    def __init__(self, model_manager: ModelManager, persist_directory: str = None):
        persist_directory = persist_directory or os.getenv("KNOWLEDGE_DB_PATH", "knowledge_db")
        self.client = chromadb.PersistentClient(path=persist_directory, settings=Settings(anonymized_telemetry=False))
        self.model_manager = model_manager
        self.collection = self.client.get_or_create_collection(
            name="agent_knowledge",
            metadata={"hnsw:space": "cosine"}
        )

    async def search(self, query: str, limit: int = 5) -> List[KnowledgeResult]:
        # Generate embedding for the query
        query_embedding = await self.model_manager.embed(query)
        
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=limit
        )
        
        knowledge_results = []
        if results['documents']:
            for i in range(len(results['documents'][0])):
                knowledge_results.append(KnowledgeResult(
                    content=results['documents'][0][i],
                    metadata=results['metadatas'][0][i] if results['metadatas'] else {},
                    score=results['distances'][0][i] if results['distances'] else 0.0
                ))
        
        return knowledge_results

    async def add_document(self, content: str, metadata: Optional[Dict[str, any]] = None):
        # Generate embedding for the content
        embedding = await self.model_manager.embed(content)
        
        # Use filename as ID if present to avoid duplicates, 
        # otherwise use a hash of the content to detect changes.
        if metadata and metadata.get("source"):
            doc_id = metadata["source"]
        else:
            import hashlib
            doc_id = hashlib.md5(content.encode()).hexdigest()
        
        # Use upsert so that if the ID already exists, it is updated instead of duplicated or failing
        self.collection.upsert(
            ids=[doc_id],
            embeddings=[embedding],
            documents=[content],
            metadatas=[metadata or {}]
        )

    async def clear(self):
        self.client.delete_collection("agent_knowledge")
        self.collection = self.client.create_collection("agent_knowledge")
