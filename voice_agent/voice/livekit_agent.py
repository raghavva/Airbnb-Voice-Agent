import logging
from typing import Optional
from livekit import rtc
from livekit.agents import (
    AutoSubscribe,
    JobContext,
    WorkerOptions,
    cli,
    llm,
)
from livekit.agents.voice import Agent as VoiceAgent, AgentSession
from livekit.plugins import openai as openai_plugin

from voice_agent.agent.planner import AgentPlanner
from voice_agent.agent.executor import AgentExecutor
from voice_agent.agent.state import ConversationState, BookingState
from voice_agent.mcp_integration.airbnb_client import AirbnbMCPClient
from voice_agent.mcp_integration.adapter import MCPToOpenAIAdapter
from voice_agent.voice.stt import SpeechToText
from voice_agent.voice.tts import TextToSpeech


logger = logging.getLogger("voice-agent")


class AirbnbVoiceAgent:
    def __init__(
        self,
        openai_api_key: str,
        deepgram_api_key: str,
        system_prompt: str,
        model: str = "gpt-4o"
    ):
        self.openai_api_key = openai_api_key
        self.deepgram_api_key = deepgram_api_key
        self.system_prompt = system_prompt
        self.model = model
        
        self.mcp_client: Optional[AirbnbMCPClient] = None
        self.planner: Optional[AgentPlanner] = None
        self.executor: Optional[AgentExecutor] = None
        self.state: Optional[ConversationState] = None
        self.tools: list = []
    
    async def setup(self):
        self.mcp_client = AirbnbMCPClient()
        await self.mcp_client.connect()
        logger.info("Connected to Airbnb MCP server")
        
        mcp_tools = await self.mcp_client.list_tools()
        self.tools = MCPToOpenAIAdapter.convert_tools(mcp_tools)
        logger.info(f"Loaded {len(self.tools)} tools from MCP server")
        
        self.planner = AgentPlanner(
            api_key=self.openai_api_key,
            model=self.model,
            system_prompt=self.system_prompt
        )
        
        self.executor = AgentExecutor(self.mcp_client)
        self.state = ConversationState()
    
    async def teardown(self):
        if self.mcp_client:
            await self.mcp_client.disconnect()
            logger.info("Disconnected from Airbnb MCP server")
    
    async def handle_conversation_turn(self, user_message: str) -> str:
        self.planner.add_user_message(user_message)
        
        max_iterations = 5
        iteration = 0
        
        while iteration < max_iterations:
            iteration += 1
            
            message = await self.planner.plan(self.tools)
            
            if message.tool_calls:
                logger.info(f"LLM requested {len(message.tool_calls)} tool calls")
                
                self.planner.add_assistant_message(
                    content=message.content or "",
                    tool_calls=[
                        {
                            "id": tc.id,
                            "type": "function",
                            "function": {
                                "name": tc.function.name,
                                "arguments": tc.function.arguments
                            }
                        }
                        for tc in message.tool_calls
                    ]
                )
                
                tool_results = await self.executor.execute_tool_calls(message.tool_calls)
                
                for result in tool_results:
                    self.planner.add_tool_result(
                        tool_call_id=result["tool_call_id"],
                        tool_name=result["name"],
                        result=result["content"]
                    )
                    
                    if result["name"] == "airbnb_search":
                        self.state.transition_to(BookingState.REVIEW)
                
                continue
            
            if message.content:
                self.planner.add_assistant_message(content=message.content)
                return message.content
            
            break
        
        return "I apologize, I'm having trouble processing your request. Could you please rephrase?"
    
    def create_voice_assistant(self, ctx: JobContext) -> VoiceAgent:
        initial_ctx = llm.ChatContext()
        initial_ctx.add_message(
            role="system",
            content=self.system_prompt
        )
        
        stt_instance = SpeechToText(api_key=self.deepgram_api_key).get_instance()
        tts_instance = TextToSpeech(api_key=self.openai_api_key).get_instance()
        
        assistant = VoiceAgent(
            instructions=self.system_prompt,
            vad=ctx.proc.userdata.get("vad"),
            stt=stt_instance,
            llm=openai_plugin.LLM(model=self.model, api_key=self.openai_api_key),
            tts=tts_instance,
            chat_ctx=initial_ctx,
        )
        
        return assistant


async def entrypoint(ctx: JobContext):
    import os
    
    logger.info("Starting Airbnb voice agent")
    
    system_prompt_path = os.path.join(
        os.path.dirname(__file__), "..", "prompts", "system.txt"
    )
    with open(system_prompt_path, "r") as f:
        system_prompt = f.read()
    
    agent = AirbnbVoiceAgent(
        openai_api_key=os.environ["OPENAI_API_KEY"],
        deepgram_api_key=os.environ["DEEPGRAM_API_KEY"],
        system_prompt=system_prompt
    )
    
    await agent.setup()
    
    try:
        await ctx.connect(auto_subscribe=AutoSubscribe.AUDIO_ONLY)
        
        participant = await ctx.wait_for_participant()
        logger.info(f"Participant connected: {participant.identity}")
        
        voice_agent = agent.create_voice_assistant(ctx)
        
        session = AgentSession(
            stt=SpeechToText(api_key=os.environ["DEEPGRAM_API_KEY"]).get_instance(),
            llm=openai_plugin.LLM(model="gpt-4o", api_key=os.environ["OPENAI_API_KEY"]),
            tts=TextToSpeech(api_key=os.environ["OPENAI_API_KEY"]).get_instance(),
            vad=ctx.proc.userdata.get("vad"),
        )
        
        # Note: The agent's full response (including [CHAT] section) will automatically
        # appear in the LiveKit chat transcript. The [VOICE] and [CHAT] markers help
        # organize the content but both sections are visible to users in the chat window.
        
        @session.on("user_speech_committed")
        def on_user_speech(msg: llm.ChatMessage):
            logger.info(f"User said: {msg.content}")
        
        @session.on("agent_speech_committed")
        def on_agent_speech(msg: llm.ChatMessage):
            logger.info(f"Agent response: {msg.content[:100]}...")
            # The full response (including URLs) automatically appears in chat transcript
            if "[VOICE]" in str(msg.content) and "[CHAT]" in str(msg.content):
                logger.info("✓ Detected split voice/chat format - full content in chat window")
            elif "airbnb.com/rooms" in str(msg.content):
                logger.info("✓ Airbnb URLs included in chat window")
        
        await session.start(voice_agent, room=ctx.room)
        
        await session.say("Hello! I'm your Airbnb booking assistant. How can I help you find a place to stay?")
        
    finally:
        await agent.teardown()


def main():
    cli.run_app(WorkerOptions(entrypoint_fnc=entrypoint))

