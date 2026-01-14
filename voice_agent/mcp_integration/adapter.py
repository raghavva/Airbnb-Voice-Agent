from typing import List, Dict, Any


class MCPToOpenAIAdapter:
    @staticmethod
    def convert_tool_schema(mcp_tool: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "type": "function",
            "function": {
                "name": mcp_tool["name"],
                "description": mcp_tool["description"],
                "parameters": mcp_tool["input_schema"]
            }
        }
    
    @staticmethod
    def convert_tools(mcp_tools: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        return [MCPToOpenAIAdapter.convert_tool_schema(tool) for tool in mcp_tools]
    
    @staticmethod
    def format_tool_result(tool_name: str, result: Any) -> Dict[str, Any]:
        import json
        
        if isinstance(result, (dict, list)):
            content = json.dumps(result, indent=2)
        else:
            content = str(result)
        
        return {
            "role": "tool",
            "tool_call_id": None,
            "name": tool_name,
            "content": content
        }

