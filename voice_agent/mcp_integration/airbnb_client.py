import asyncio
import json
from typing import List, Dict, Any, Optional
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


class AirbnbMCPClient:
    def __init__(self, server_command: str = "npx", server_args: Optional[List[str]] = None):
        if server_args is None:
            server_args = ["-y", "@openbnb/mcp-server-airbnb"]
        
        self.server_params = StdioServerParameters(
            command=server_command,
            args=server_args,
            env=None
        )
        self.session: Optional[ClientSession] = None
        self.read = None
        self.write = None
        self._client_context = None
    
    async def connect(self):
        self._client_context = stdio_client(self.server_params)
        self.read, self.write = await self._client_context.__aenter__()
        self.session = ClientSession(self.read, self.write)
        await self.session.__aenter__()
        await self.session.initialize()
    
    async def disconnect(self):
        if self.session:
            await self.session.__aexit__(None, None, None)
        if self._client_context:
            await self._client_context.__aexit__(None, None, None)
    
    async def list_tools(self) -> List[Dict[str, Any]]:
        if not self.session:
            raise RuntimeError("MCP client not connected")
        
        result = await self.session.list_tools()
        return [
            {
                "name": tool.name,
                "description": tool.description,
                "input_schema": tool.inputSchema
            }
            for tool in result.tools
        ]
    
    async def call_tool(self, tool_name: str, arguments: Dict[str, Any]) -> Any:
        if not self.session:
            raise RuntimeError("MCP client not connected")
        
        result = await self.session.call_tool(tool_name, arguments)
        
        if result.isError:
            raise RuntimeError(f"Tool call failed: {result.content}")
        
        content_list = []
        for content in result.content:
            if hasattr(content, 'text'):
                try:
                    parsed = json.loads(content.text)
                    content_list.append(parsed)
                except json.JSONDecodeError:
                    content_list.append(content.text)
            else:
                content_list.append(str(content))
        
        return content_list[0] if len(content_list) == 1 else content_list

