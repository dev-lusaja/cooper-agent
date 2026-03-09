import os
import aiohttp
import logging
from typing import List, Dict, Optional
from domain.model import ModelLLMProvider, ModelEmbeddingProvider

logger = logging.getLogger('adapters.ollama')

class OllamaProvider(ModelLLMProvider, ModelEmbeddingProvider):
    def __init__(self, model: Optional[str] = None):
        self.base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
        self.model = model or os.getenv("OLLAMA_MODEL", "llama3")
        self.embedding_model = os.getenv("OLLAMA_EMBEDDING_MODEL", self.model)

    async def generate_response(self, messages: List[Dict[str, str]], tools: Optional[List[Dict]] = None, **kwargs) -> str:
        url = f"{self.base_url}/api/chat"
        
        # If tools are passed but the model is Ollama (which doesn't always support native Tool Calling),
        # we ensure the system message has the tools.
        # (The Agent already does this in full_system_prompt, but we can add a "reminder" here if desired)
        
        payload = {
            "model": self.model,
            "messages": messages,
            "stream": False
        }

        # Ollama usually works better if tools are described in the prompt.
        # Although the Agent does this globally, here we ensure the provider is aware.
        if tools:
            logger.info("Tools provided to Ollama provider (relying on prompt-based usage)")

        async with aiohttp.ClientSession() as session:
            try:
                async with session.post(url, json=payload) as resp:
                    if resp.status == 200:
                        data = await resp.json()
                        return data.get("message", {}).get("content", "")
                    else:
                        error_text = await resp.text()
                        logger.error(f"Ollama error: {resp.status} - {error_text}")
                        return f"Error connecting to Ollama: {resp.status}"
            except Exception as e:
                logger.error(f"Ollama connection failed: {e}")
                return f"Ollama connection failed: {str(e)}"

    async def generate_embeddings(self, text: str) -> List[float]:
        url = f"{self.base_url}/api/embeddings"
        payload = {
            "model": self.embedding_model,
            "prompt": text
        }
        async with aiohttp.ClientSession() as session:
            try:
                async with session.post(url, json=payload) as resp:
                    if resp.status == 200:
                        data = await resp.json()
                        return data.get("embedding", [])
                    else:
                        error_text = await resp.text()
                        logger.error(f"Ollama error: {resp.status} - {error_text}")
                        raise Exception(f"Ollama error: {resp.status}")
            except Exception as e:
                logger.error(f"Ollama embedding failed: {e}")
                raise Exception(f"Ollama embedding failed: {str(e)}")
