from typing import Dict
from domain.model import Tool
from ddgs import DDGS
import logging
import re

logger = logging.getLogger('bot.tool.web_search')

class WebSearchTool(Tool):
    @property
    def name(self) -> str:
        return "web_search"

    @property
    def description(self) -> str:
        return "Searches the web for real-time information. Useful for news, weather, or facts not in your training data."

    @property
    def parameters(self) -> Dict:
        return {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "What to search for on the web."
                }
            },
            "required": ["query"]
        }

    async def run(self, query: str = None, **kwargs) -> str:
        query = query or kwargs.get('query') or kwargs.get('args')
        
        if not query:
            return "Error: No search query provided."

        try:
            logger.info(f"Performing web search for: {query}")
            with DDGS() as ddgs:
                results = list(ddgs.text(query, max_results=5))
                
            if not results:
                return "No results found."
                
            formatted_results = []
            for r in results:
                formatted_results.append(f"Title: {r['title']}\nLink: {r['href']}\nSnippet: {r['body']}\n")
                
            return "\n".join(formatted_results)
        except Exception as e:
            logger.error(f"Web search error: {e}")
            return f"Error during web search: {str(e)}"
