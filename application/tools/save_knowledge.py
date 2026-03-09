from typing import Dict
from domain.model import Tool
import logging
import re

logger = logging.getLogger('bot.tools.save_knowledge')

class SaveKnowledgeTool(Tool):
    def __init__(self, knowledge_manager):
        self.km = knowledge_manager

    @property
    def name(self) -> str:
        return "save_knowledge"

    @property
    def description(self) -> str:
        return "Saves information to the local knowledge base. Use this to remember facts or notes."

    @property
    def parameters(self) -> Dict:
        return {
            "type": "object",
            "properties": {
                "filename": {
                    "type": "string",
                    "description": "Descriptive name for the knowledge file (e.g. user_preferences, project_notes)."
                },
                "content": {
                    "type": "string",
                    "description": "The actual information to be saved."
                }
            },
            "required": ["filename", "content"]
        }

    async def run(self, filename: str = None, content: str = None, **kwargs) -> str:
        # Values should arrive directly via kwargs if the Agent parses JSON
        filename = filename or kwargs.get('filename')
        content = content or kwargs.get('content')

        if not filename or not content:
            logger.warning(f"Missing filename or content. Kwargs: {kwargs}")
            return "Error: both 'filename' and 'content' are required."

        logger.info(f"Saving knowledge file: {filename}")
        try:
            success = await self.km.save_note(filename, content)
            if success:
                return f"Successfully saved to knowledge base: {filename}"
            else:
                return "Failed to save note (unknown error)."
        except Exception as e:
            logger.error(f"Error in save_knowledge tool: {e}")
            return f"Error: {str(e)}"
