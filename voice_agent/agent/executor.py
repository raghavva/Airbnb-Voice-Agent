import json
from typing import Dict, Any, List
from voice_agent.mcp_integration.airbnb_client import AirbnbMCPClient


class AgentExecutor:
    def __init__(self, mcp_client: AirbnbMCPClient):
        self.mcp_client = mcp_client
    
    async def execute_tool_calls(self, tool_calls: List[Any]) -> List[Dict[str, Any]]:
        results = []
        
        for tool_call in tool_calls:
            tool_name = tool_call.function.name
            
            try:
                arguments = json.loads(tool_call.function.arguments)
            except json.JSONDecodeError:
                arguments = {}
            
            try:
                result = await self.mcp_client.call_tool(tool_name, arguments)
                result_content = json.dumps(result, indent=2) if isinstance(result, (dict, list)) else str(result)
            except Exception as e:
                result_content = json.dumps({"error": str(e)})
            
            results.append({
                "tool_call_id": tool_call.id,
                "name": tool_name,
                "content": result_content
            })
        
        return results

