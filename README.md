# Airbnb Voice Booking Agent

A production-ready LiveKit-based voice assistant that books Airbnbs using the Airbnb MCP server.

## Architecture

This project implements a modular voice agent with clear separation of concerns:

```
┌─────────────────────────────────────────────────────────────┐
│                      LiveKit Voice Layer                     │
│  ┌──────────┐      ┌─────────┐      ┌──────────┐          │
│  │   STT    │─────▶│  Agent  │─────▶│   TTS    │          │
│  │(Deepgram)│      │ Control │      │(OpenAI)  │          │
│  └──────────┘      └─────────┘      └──────────┘          │
└───────────────────────┬─────────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────────────────┐
│                      Agent Layer                             │
│  ┌──────────┐      ┌─────────┐      ┌──────────┐          │
│  │ Planner  │─────▶│  State  │◀─────│ Executor │          │
│  │  (LLM)   │      │ Machine │      │   (MCP)  │          │
│  └──────────┘      └─────────┘      └──────────┘          │
└───────────────────────┬─────────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────────────────┐
│                       MCP Layer                              │
│  ┌──────────────┐           ┌──────────────────┐           │
│  │ MCP Client   │◀─────────▶│  Tool Adapter    │           │
│  │  (Airbnb)    │           │ (MCP→OpenAI)     │           │
│  └──────────────┘           └──────────────────┘           │
└─────────────────────────────────────────────────────────────┘
```

### Components

#### 1. **Voice Layer** (`voice/`)
- **livekit_agent.py**: Main orchestrator for LiveKit voice interactions
- **stt.py**: Speech-to-text using Deepgram
- **tts.py**: Text-to-speech using OpenAI

#### 2. **Agent Layer** (`agent/`)
- **planner.py**: Interfaces with LLM (GPT-4) to plan actions based on conversation context
- **executor.py**: Executes tool calls by invoking MCP tools
- **state.py**: State machine managing booking flow (SEARCH → REVIEW → CONFIRM → BOOK)

#### 3. **MCP Integration Layer** (`mcp_integration/`)
- **airbnb_client.py**: MCP client that connects to Airbnb MCP server at runtime
- **adapter.py**: Converts MCP tool schemas to OpenAI function calling format

#### 4. **Prompting** (`prompts/`)
- **system.txt**: System prompt enforcing conversation flow and safety rules

## Key Features

### Runtime MCP Integration
- Connects to `@openbnb/mcp-server-airbnb` at runtime (not at dev time)
- Dynamically loads available tools from the MCP server
- Executes tool calls through MCP protocol

### LLM Tool Calling
- Uses OpenAI's function calling to let the LLM decide when to search Airbnb
- Automatic tool selection based on conversation context
- Iterative planning with tool execution loop

### State Machine Safety
- Prevents accidental bookings without explicit confirmation
- Enforces confirmation of price, dates, and guest count
- State transitions: SEARCH → REVIEW → CONFIRM → BOOK

### Voice-First Design
- Natural conversational flow optimized for voice
- Concise responses suitable for speech output
- Real-time speech-to-text and text-to-speech

## Setup

### Prerequisites
- Python 3.10+
- Node.js and npm (for MCP server)
- LiveKit Cloud account or self-hosted LiveKit server
- OpenAI API key
- Deepgram API key

### Installation

1. **Clone and navigate to the project**:
```bash
cd voice_agent
```

2. **Install Python dependencies**:
```bash
pip install -r requirements.txt
```

3. **Install Airbnb MCP server** (verify it works):
```bash
npx -y @openbnb/mcp-server-airbnb
```

4. **Create `.env` file**:
```bash
cp .env.example .env
```

Edit `.env` with your credentials:
```
OPENAI_API_KEY=sk-...
DEEPGRAM_API_KEY=...
LIVEKIT_URL=wss://your-project.livekit.cloud
LIVEKIT_API_KEY=APIxxxxx
LIVEKIT_API_SECRET=secretxxxxx
```

### Getting API Keys

- **OpenAI**: https://platform.openai.com/api-keys
- **Deepgram**: https://console.deepgram.com/
- **LiveKit**: https://cloud.livekit.io/ (free tier available)

## Running the Agent

### Development Mode

```bash
python main.py dev
```

This starts the agent in development mode, waiting for LiveKit connections.

### Production Mode

```bash
python main.py start
```

### Connect a Client

Use the LiveKit Playground or build a simple web client:

```html
<!DOCTYPE html>
<html>
<head>
    <script src="https://unpkg.com/livekit-client/dist/livekit-client.umd.min.js"></script>
</head>
<body>
    <button id="connect">Connect to Agent</button>
    <script>
        document.getElementById('connect').onclick = async () => {
            const room = new LivekitClient.Room();
            await room.connect('YOUR_LIVEKIT_URL', 'YOUR_TOKEN');
            await room.localParticipant.setMicrophoneEnabled(true);
        };
    </script>
</body>
</html>
```

## How It Works

### Conversation Flow

1. **User speaks**: "Find me a place in San Francisco for next weekend"
2. **STT converts** speech to text
3. **Planner** sends conversation + available tools to LLM
4. **LLM decides** to call `airbnb_search` tool with parameters
5. **Executor** invokes MCP client to call the tool
6. **MCP client** executes the search via Airbnb API
7. **Results** are returned to LLM
8. **LLM generates** natural language response
9. **TTS converts** response to speech
10. **User hears**: "I found 5 great options in San Francisco..."

### Tool Execution Example

```python
# LLM requests tool call
{
    "function": "airbnb_search",
    "arguments": {
        "location": "San Francisco",
        "checkin": "2026-01-10",
        "checkout": "2026-01-12",
        "adults": 2
    }
}

# Executor calls MCP client
results = await mcp_client.call_tool("airbnb_search", arguments)

# Results returned to LLM
{
    "listings": [
        {"id": "123", "name": "Cozy Studio", "price": "$150/night"},
        ...
    ]
}
```

### State Machine Protection

The state machine ensures safe booking:

```python
# User: "Book the first one"
# State: REVIEW → Cannot transition directly to BOOK

# Agent: "Before I book, let me confirm: ..."
# State: REVIEW → CONFIRM

# User: "Yes, book it"
# State: CONFIRM → BOOK (only if confirmation_received=True)
```

## Available MCP Tools

The agent has access to these Airbnb tools at runtime:

1. **airbnb_search**: Search for listings
   - Parameters: location, checkin, checkout, adults, children, infants, pets, minPrice, maxPrice

2. **airbnb_listing_details**: Get detailed information about a specific listing
   - Parameters: id, checkin, checkout, adults, children, infants, pets

## Project Structure

```
voice_agent/
├── main.py                    # Entry point
├── agent/
│   ├── planner.py            # LLM interaction & planning
│   ├── executor.py           # Tool execution via MCP
│   └── state.py              # Booking state machine
├── mcp_integration/
│   ├── airbnb_client.py      # MCP client implementation
│   └── adapter.py            # MCP→OpenAI schema converter
├── voice/
│   ├── livekit_agent.py      # LiveKit voice assistant
│   ├── stt.py                # Speech-to-text wrapper
│   └── tts.py                # Text-to-speech wrapper
├── prompts/
│   └── system.txt            # System prompt with rules
├── requirements.txt          # Python dependencies
└── .env.example              # Environment variables template
```

## Customization

### Change LLM Model

Edit `voice/livekit_agent.py`:

```python
agent = AirbnbVoiceAgent(
    model="gpt-4o-mini"  # or "gpt-3.5-turbo"
)
```

### Modify System Prompt

Edit `prompts/system.txt` to change agent behavior, personality, or rules.

### Add More Tools

If the Airbnb MCP server adds new tools, the agent will automatically discover and use them (no code changes needed).

## Troubleshooting

### "MCP client not connected"
Ensure Node.js is installed and `npx` is available:
```bash
which npx
npx -y @openbnb/mcp-server-airbnb
```

### "Missing required environment variables"
Verify all variables in `.env` are set:
```bash
cat .env
```

### "No audio" in LiveKit
Check microphone permissions and LiveKit room configuration.

### Tool calls failing
Check MCP server logs and verify the tool exists:
```bash
# The agent logs available tools on startup
```

### MCP Server Package
The project uses `@openbnb/mcp-server-airbnb` which is a real, working MCP server that provides:
- No API keys required
- Real Airbnb search functionality
- Detailed property information

## Production Considerations

### Security
- Store API keys in secure secret management (not `.env` in production)
- Implement rate limiting for tool calls
- Add authentication for LiveKit room access

### Scalability
- Deploy multiple agent workers
- Use LiveKit SFU for large-scale deployments
- Cache search results to reduce API calls

### Monitoring
- Add structured logging with correlation IDs
- Track tool call latency and success rates
- Monitor conversation turn times

### Error Handling
- Implement retry logic for transient failures
- Graceful degradation if MCP server is unavailable
- Fallback responses for LLM timeouts

## License

MIT

