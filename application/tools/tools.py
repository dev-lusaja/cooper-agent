import logging
from typing import Dict, List
from application.tools.save_knowledge import SaveKnowledgeTool
from application.tools.web_search import WebSearchTool
from domain.model import Tool

logger = logging.getLogger('bot.tools_registry')


class ToolRegistry:
    def __init__(self):
        self.tools: Dict[str, Tool] = {}

    def register_tool(self, tool_instance: Tool):
        if tool_instance.name in self.tools:
            raise ValueError(f"Duplicate tool name detected: {tool_instance.name}")
        self.tools[tool_instance.name] = tool_instance
        logger.info(f"Registered tool: {tool_instance.name}")

    def get_tool_descriptions(self) -> str:
        desc = []
        for name, tool in self.tools.items():
            tool_info = f"- {name}: {tool.description}"
            params = tool.parameters.get("properties", {})
            required = tool.parameters.get("required", [])
            
            if params:
                param_desc = []
                for p_name, p_info in params.items():
                    req_star = "*" if p_name in required else ""
                    p_type = p_info.get("type", "string")
                    p_text = p_info.get("description", "")
                    param_desc.append(f"  - {p_name}{req_star} ({p_type}): {p_text}")
                
                if param_desc:
                    tool_info += "\n" + "\n".join(param_desc)
            
            desc.append(tool_info)
        return "\n".join(desc)

    def get_tools_json(self) -> List[Dict]:
        """Returns the tools in the JSON format expected by the OpenAI/Gemini API."""
        tools = []
        for name, tool in self.tools.items():
            tools.append({
                "type": "function",
                "function": {
                    "name": name,
                    "description": tool.description,
                    "parameters": tool.parameters
                }
            })
        return tools

# Global registry instance
registry = ToolRegistry()

def initialize_tools(knowledge_manager):
    # Load Core Tools
    save_knowledge_tool = SaveKnowledgeTool(knowledge_manager)
    web_search_tool = WebSearchTool()
    tools = [save_knowledge_tool, web_search_tool]
    for tool in tools:
        registry.register_tool(tool)
    return registry.tools

def get_tool_descriptions():
    return registry.get_tool_descriptions()

def get_tools_json():
    return registry.get_tools_json()
