from typing import List, Dict, Any, Optional
from openai import AsyncOpenAI


class AgentPlanner:
    def __init__(self, api_key: str, model: str = "gpt-4o", system_prompt: Optional[str] = None):
        self.client = AsyncOpenAI(api_key=api_key)
        self.model = model
        self.system_prompt = system_prompt or "You are a helpful assistant."
        self.conversation_history: List[Dict[str, Any]] = []
    
    def add_system_message(self):
        if not self.conversation_history or self.conversation_history[0]["role"] != "system":
            self.conversation_history.insert(0, {
                "role": "system",
                "content": self.system_prompt
            })
    
    def add_user_message(self, content: str):
        self.conversation_history.append({
            "role": "user",
            "content": content
        })
    
    def add_assistant_message(self, content: str, tool_calls: Optional[List[Dict]] = None):
        message = {
            "role": "assistant",
            "content": content
        }
        if tool_calls:
            message["tool_calls"] = tool_calls
        self.conversation_history.append(message)
    
    def add_tool_result(self, tool_call_id: str, tool_name: str, result: str):
        self.conversation_history.append({
            "role": "tool",
            "tool_call_id": tool_call_id,
            "name": tool_name,
            "content": result
        })
    
    async def plan(self, tools: List[Dict[str, Any]]) -> Dict[str, Any]:
        self.add_system_message()
        
        response = await self.client.chat.completions.create(
            model=self.model,
            messages=self.conversation_history,
            tools=tools if tools else None,
            tool_choice="auto" if tools else None
        )
        
        return response.choices[0].message
    
    def clear_history(self):
        self.conversation_history = []

