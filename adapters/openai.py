import os
import logging
from typing import List, Dict, Optional
from domain.model import ModelLLMProvider
from openai import AsyncOpenAI

logger = logging.getLogger('adapters.openai')

class OpenAIProvider(ModelLLMProvider):
    def __init__(self, model: Optional[str] = None):
        self.api_key = os.getenv("OPENAI_API_KEY")
        self.client = AsyncOpenAI(api_key=self.api_key) if self.api_key else None
        self.model = model or os.getenv("OPENAI_MODEL", "gpt-4o-mini")

    async def generate_response(self, messages: List[Dict[str, str]], tools: Optional[List[Dict]] = None, **kwargs) -> str:
        if not self.client:
            return "OpenAI API Key not configured."
        
        try:
            params = {
                "model": self.model,
                "messages": messages,
            }
            if tools:
                params["tools"] = tools
                params["tool_choice"] = "auto"

            response = await self.client.chat.completions.create(**params)
            message = response.choices[0].message

            # If there are tool calls, we return them in the format expected by the Agent [#! tool(args) ]
            if message.tool_calls:
                tool_calls_text = ""
                for tc in message.tool_calls:
                    name = tc.function.name
                    args = tc.function.arguments
                    tool_calls_text += f"[#! {name}({args}) ]"
                return tool_calls_text
            
            return message.content or ""
        except Exception as e:
            logger.error(f"OpenAI request failed: {e}")
            if "429" in str(e):
                return "Error: OpenAI Rate Limit (429). Please check your quota or wait a few moments."
            return f"OpenAI error: {str(e)}"
