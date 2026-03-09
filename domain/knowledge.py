import os
import logging
import glob
from domain.knowledge_repository import KnowledgeRepository

logger = logging.getLogger('bot.knowledge_manager')

class KnowledgeException(Exception):
    pass

class KnowledgeManager:
    def __init__(self, repository: KnowledgeRepository, knowledge_dir: str = None):
        self.repository = repository
        self.knowledge_dir = knowledge_dir or os.getenv("KNOWLEDGE_DIR", "knowledge")
        if not os.path.exists(self.knowledge_dir):
            os.makedirs(self.knowledge_dir)

    async def sync_knowledge(self):
        """Reads local .md files and indexes their content in the repository."""
        files = glob.glob(os.path.join(self.knowledge_dir, "*.md"))
        for file_path in files:
            try:
                with open(file_path, "r", encoding="utf-8") as f:
                    content = f.read()
                    filename = os.path.basename(file_path)
                    await self.repository.add_document(
                        content=content,
                        metadata={"source": filename, "type": "file"}
                    )
            except Exception as e:
                logger.error(f"Error indexing {file_path}: {e}")

    async def search_knowledge(self, query: str) -> str:
        """
        Semantic search using the vector repository.
        """
        results = await self.repository.search(query)
        
        if not results:
            return "No specific documents found for that query in local knowledge."
            
        context = []
        for res in results:
            source = res.metadata.get("source", "unknown")
            context.append(f"--- DOCUMENT: {source} (Score: {res.score:.2f}) ---\n{res.content}\n")
            
        return "\n".join(context)

    async def save_note(self, filename: str, content: str) -> bool:
        """Permite al bot guardar notas e indexarlas inmediatamente."""
        filename = "".join(c for c in filename if c.isalnum() or c in (' ', '.', '_', '-')).strip()
        filename = filename.replace(' ', '_')
        if not filename.endswith(".md"):
            filename += ".md"
        
        file_path = os.path.join(self.knowledge_dir, filename)
        abs_path = os.path.abspath(file_path)
        
        try:
            logger.info(f"Saving note to: {abs_path}")
            with open(file_path, "w", encoding="utf-8") as f:
                f.write(content)
            
            # Index in the vector repository
            await self.repository.add_document(
                content=content,
                metadata={"source": filename, "type": "note"}
            )
            
            logger.info(f"Successfully saved and indexed: {filename}")
            return True
        except Exception as e:
            logger.error(f"Error saving note {filename}: {e}")
            raise KnowledgeException(f"Error saving note {filename}: {e}")
