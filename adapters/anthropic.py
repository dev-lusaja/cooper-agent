import os
import aiohttp
import logging
from typing import List, Dict, Optional
from domain.model import ModelLLMProvider

logger = logging.getLogger('adapters.anthropic')

class AnthropicProvider(ModelLLMProvider):
    def __init__(self, model: Optional[str] = None):
        self.api_key = os.getenv("ANTHROPIC_API_KEY")
        self.model = model or os.getenv("ANTHROPIC_MODEL", "claude-3-haiku-20240307")

    async def generate_response(self, messages: List[Dict[str, str]], tools: Optional[List[Dict]] = None, **kwargs) -> str:
        if not self.api_key:
            return "Anthropic API Key not configured."
        
        url = "https://api.anthropic.com/v1/messages"
        headers = {
            "x-api-key": self.api_key,
            "anthropic-version": "2023-06-01",
            "content-type": "application/json"
        }
        
        system_msg = next((m['content'] for m in messages if m['role'] == 'system'), "")
        filtered_messages = [m for m in messages if m['role'] != 'system']
        
        # Map tools from OpenAI format to Anthropic format
        anthropic_tools = []
        if tools:
            for t in tools:
                f = t["function"]
                anthropic_tools.append({
                    "name": f["name"],
                    "description": f["description"],
                    "input_schema": f["parameters"]
                })

        payload = {
            "model": self.model,
            "max_tokens": 1024,
            "system": system_msg,
            "messages": filtered_messages
        }
        if anthropic_tools:
            payload["tools"] = anthropic_tools

        async with aiohttp.ClientSession() as session:
            try:
                async with session.post(url, headers=headers, json=payload) as resp:
                    if resp.status == 200:
                        data = await resp.json()
                        content = data.get("content", [])
                        
                        text_response = ""
                        for block in content:
                            if block["type"] == "text":
                                text_response += block["text"]
                            elif block["type"] == "tool_use":
                                # Bridge format
                                name = block["name"]
                                inputs = block["input"]
                                text_response += f"[#! {name}({json.dumps(inputs)}) ]"
                        
                        return text_response
                    else:
                        error_data = await resp.text()
                        logger.error(f"Anthropic error: {resp.status} - {error_data}")
                        return f"Anthropic error: {resp.status}"
            except Exception as e:
                return f"Anthropic request failed: {str(e)}"
