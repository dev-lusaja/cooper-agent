import os
import logging
import re
from dotenv import load_dotenv
from domain.model import ModelManager
from domain.knowledge import KnowledgeManager
from domain.memory import MemoryManager
from adapters.ollama import OllamaProvider
from adapters.openai import OpenAIProvider
from adapters.anthropic import AnthropicProvider
from adapters.gemini import GeminiProvider
from adapters.chroma_repository import ChromaRepository
from adapters.sqlite_memory_repository import SQLiteMemoryRepository
from application.tools.tools import initialize_tools, registry, get_tool_descriptions, get_tools_json
import json

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(name)s %(message)s')
logger = logging.getLogger('bot')

load_dotenv()

# Initialize Providers
llm_providers = {
    "ollama": OllamaProvider(),
    "openai": OpenAIProvider(),
    "anthropic": AnthropicProvider(),
    "gemini": GeminiProvider()
}

embedding_providers = {
    "ollama": OllamaProvider(),
}

# Initialize Managers
model_manager = ModelManager(llm_providers=llm_providers, embedding_providers=embedding_providers)

# New: Chroma Repository for semantic search
knowledge_repo = ChromaRepository(model_manager=model_manager)
knowledge = KnowledgeManager(repository=knowledge_repo) 

# SQLite Persistent Memory
db_path = os.getenv("MEMORY_DB_PATH", "memory.db")
memory_repo = SQLiteMemoryRepository(db_path=db_path)
memory = MemoryManager(repository=memory_repo)

# Initialize Tools using the new Registry
initialize_tools(knowledge_manager=knowledge)


class Agent:

    def __init__(self):
        # Initial synchronous setup if necessary
        pass

    async def initialize(self):
        """Async initialization (knowledge synchronization, etc.)"""
        logger.info("Initializing Agent knowledge...")
        await knowledge.sync_knowledge()
        logger.info("Agent knowledge initialized.")

    def load_system_prompt(self, file_path=None):
        if file_path is None:
            file_path = os.getenv("PROMPT_FILE", "prompt.txt")
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                return f.read()
        except Exception as e:
            logger.error(f"Error loading system prompt: {e}")
            return "You are a helpful AI Agent."

    def get_name(self):
        return os.getenv("AGENT_NAME")

    def get_language(self):
        return os.getenv("AGENT_LANGUAGE")

    async def process_agent_loop(self, conversation_id, user_name, user_message):
        # 1. Persist User Message immediately
        # We include the author name in the log but store the content in memory
        logger.info(f"New message from {user_name}: {user_message}")
        memory.add_message(conversation_id, "user", user_message)
        
        # 2. RAG: Search local knowledge (Semantic search)
        local_context = await knowledge.search_knowledge(user_message)
        
        # 3. Build Full AI Context (System + Recent History)
        history = memory.get_messages(conversation_id)
        # 4. Construct current prompt    
        full_system_prompt = self.load_system_prompt()
        full_system_prompt = full_system_prompt.replace("{tools}", get_tool_descriptions())
        full_system_prompt = full_system_prompt.replace("{agent_name}", self.get_name() or "Agent")
        full_system_prompt = full_system_prompt.replace("{agent_language}", self.get_language() or "English")
        
        if local_context and "No specific documents found" not in local_context:
            full_system_prompt += f"\n\nLOCAL KNOWLEDGE CONTEXT (found matches):\n{local_context}"
        
        # Initialize message list for AI (History now INCLUDES the current user message)
        messages = [{"role": "system", "content": full_system_prompt}]
        messages.extend(history)
        
        # logger.info(f"Full System Prompt: {full_system_prompt}")

        # 4. Agent Loop (allowing recursive tool calls)
        max_iterations = 5
        current_iteration = 0
        final_response = ""

        while current_iteration < max_iterations:
            # Pass tools JSON to the model provider
            response = await model_manager.chat(messages, tools=get_tools_json())
            logger.info(f"AI Response (Iter {current_iteration}): {response}")
            
            # Save assistant thought/tool call to memory
            memory.add_message(conversation_id, "assistant", response)
            messages.append({"role": "assistant", "content": response})
            
            # Check for Tool Use (supports both traditional and bridged native tool calling format)
            tool_calls = list(re.finditer(r"\[#\!\s*(\w+)\((.*?)\)\s*\]", response, re.DOTALL))
            
            if not tool_calls:
                final_response = response
                break
            
            tool_outputs = []
            for match in tool_calls:
                tool_name = match.group(1)
                tool_args_raw = match.group(2).strip()
                
                if tool_name in registry.tools:
                    tool = registry.tools[tool_name]
                    
                    # Attempt to parse JSON arguments
                    kwargs = {}
                    try:
                        # Clean up tool_args_raw in case of extra quotes or problematic formatting
                        if (tool_args_raw.startswith('{') and tool_args_raw.endswith('}')):
                            kwargs = json.loads(tool_args_raw)
                        elif (tool_args_raw.startswith('"') and tool_args_raw.endswith('"') and 
                              tool_args_raw.count('"') == 2 and '{' in tool_args_raw):
                            # Case where model might wrap JSON in quotes: "{"key": "val"}"
                            inner_json = tool_args_raw[1:-1].replace('\\"', '"')
                            kwargs = json.loads(inner_json)
                        else:
                            # Fallback: Treat it as an 'args' field if not JSON (for compatibility)
                            kwargs = {'args': tool_args_raw}
                    except json.JSONDecodeError:
                        logger.warning(f"JSON decode failed for tool {tool_name}. Raw: {tool_args_raw}")
                        kwargs = {'args': tool_args_raw}

                    logger.info(f"Executing tool: {tool_name} with parameters: {kwargs}")
                    tool_output = await tool.run(**kwargs)
                    logger.info(f"Tool Output ({tool_name}): {tool_output[:200]}...")
                    tool_outputs.append(f"Result of {tool_name}:\n{tool_output}")
                else:
                    tool_outputs.append(f"Tool {tool_name} not found in registry.")
            
            # Combine all observations
            combined_observation = "OBSERVATIONS:\n" + "\n---\n".join(tool_outputs)
            messages.append({"role": "user", "content": combined_observation})
            memory.add_message(conversation_id, "user", combined_observation)
            
            current_iteration += 1
        
        if not final_response:
            final_response = response # Fallback to last response

        return final_response

    async def set_model(self, name: str = None):
        if not name:
            return f"Current provider: **{model_manager.current_llm_provider}**\nAvailable: `ollama`, `openai`, `anthropic`, `gemini`"
        
        if model_manager.set_llm_provider(name.lower()):
            return f"Provider switched to **{name}**"
        else:
            return f"Provider **{name}** not found."

    async def memory_clear(self, conversation_id):
        try:
            memory.clear(conversation_id)
            return True
        except Exception as e:
            logger.error(f"Error clearing memory: {e}")
            return False
