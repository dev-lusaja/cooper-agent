import os
import logging
import json
from typing import List, Dict, Optional
from domain.model import ModelLLMProvider
import google.generativeai as genai

logger = logging.getLogger('adapters.gemini')

class GeminiProvider(ModelLLMProvider):
    def __init__(self, model: Optional[str] = None):
        self.api_key = os.getenv("GEMINI_API_KEY")
        if self.api_key:
            genai.configure(api_key=self.api_key)
        
        self.model_name = model or os.getenv("GEMINI_MODEL", "gemini-1.5-flash")

    async def generate_response(self, messages: List[Dict[str, str]], tools: Optional[List[Dict]] = None, **kwargs) -> str:
        if not self.api_key:
            return "Gemini API Key not configured."
        
        try:
            # Prepare tools for Gemini
            gemini_tools = []
            if tools:
                # Gemini expects a tool object that contains list of function declarations
                function_declarations = []
                for t in tools:
                    f = t["function"]
                    function_declarations.append({
                        "name": f["name"],
                        "description": f["description"],
                        "parameters": f["parameters"]
                    })
                gemini_tools = [{"function_declarations": function_declarations}]

            model = genai.GenerativeModel(self.model_name, tools=gemini_tools)
            
            # Convert messages to Gemini format
            contents = []
            system_instruction = None
            
            for msg in messages:
                if msg["role"] == "system":
                    system_instruction = msg["content"]
                    continue
                
                role = "user" if msg["role"] == "user" else "model"
                contents.append({
                    "role": role,
                    "parts": [{"text": msg["content"]}]
                })
            
            if system_instruction:
                # In latest google-generativeai, system_instruction can be passed to GenerativeModel
                model = genai.GenerativeModel(
                    self.model_name, 
                    tools=gemini_tools,
                    system_instruction=system_instruction
                )
            
            response = await model.generate_content_async(contents)
            
            # Check for tool calls
            if response.candidates and response.candidates[0].content.parts:
                full_text = ""
                for part in response.candidates[0].content.parts:
                    if part.text:
                        full_text += part.text
                    if part.function_call:
                        name = part.function_call.name
                        args = {k: v for k, v in part.function_call.args.items()}
                        full_text += f"[#! {name}({json.dumps(args)}) ]"
                return full_text
            
            return response.text
        except Exception as e:
            logger.error(f"Gemini request failed: {e}")
            return f"Gemini error: {str(e)}"

