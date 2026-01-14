# Split Voice & Chat Output Guide

## Overview

Your agent now provides **dual output**:
- 🗣️ **Voice**: Brief highlights (property name, price, key feature)
- 💬 **Chat**: Full details (ratings, amenities, URLs, host info)

This creates a better user experience - quick voice updates with detailed written information.

## How It Works

### The Agent's Response Flow

```
User: "Find me a place in Paris for 2 people"
       ↓
Agent searches Airbnb via MCP
       ↓
LLM generates response with [VOICE] and [CHAT] sections
       ↓
Parser extracts both sections
       ↓
┌────────────────────┬────────────────────┐
│   Voice Output     │   Chat Window      │
├────────────────────┼────────────────────┤
│ Brief summary:     │ Full details:      │
│ "I found 3 options"│ Property names     │
│ Names & prices     │ Ratings ⭐         │
│ Key highlights     │ Bedrooms/baths     │
│ "Details in chat"  │ Clickable URLs 🔗  │
│                    │ Amenities ✨       │
│                    │ Cancellation 📋    │
│                    │ Host info 👤       │
└────────────────────┴────────────────────┘
```

## Example Interaction

### What User Hears (Voice) 🔊
> "I found 3 great options. First, Cozy Downtown Loft at $120 per night with city views. Second, Beachfront Villa at $250 per night near the ocean. Third, Modern Studio at $95 per night in the arts district. I've sent the complete details with links to your chat."

### What User Sees (Chat) 📱
```
🏠 Search Results

**1. Cozy Downtown Loft** - $120/night
⭐ 4.9 (127 reviews) | 🛏️ 1 bed | 🚿 1 bath
📍 View listing: https://www.airbnb.com/rooms/12345678
✨ Amenities: WiFi, Kitchen, Workspace, City view
📋 Flexible cancellation
👤 Hosted by Sarah (Superhost)

**2. Beachfront Villa** - $250/night
⭐ 5.0 (89 reviews) | 🛏️ 3 beds | 🚿 2 baths
📍 View listing: https://www.airbnb.com/rooms/87654321
✨ Amenities: WiFi, Pool, Beach access, BBQ, Parking
📋 Moderate cancellation
👤 Hosted by Michael (Superhost)
```

## Technical Implementation

### 1. System Prompt (`prompts/system.txt`)
Instructs the LLM to format responses with markers:

```
[VOICE]
Brief spoken content here
[/VOICE]

[CHAT]
Detailed written content here
[/CHAT]
```

### 2. Response Parser (`livekit_agent.py`)
```python
async def parse_and_send_response(content: str):
    # Extract [VOICE] section → speak it
    # Extract [CHAT] section → send to chat
```

### 3. Event Handler
Intercepts agent responses and routes them appropriately:
- Voice section → TTS (text-to-speech)
- Chat section → Data channel message

## Customizing the Output

### Adjust Voice Brevity
Edit `prompts/system.txt` to change how much is spoken:

```
**VOICE OUTPUT:**
- Property name and price ONLY
- Say "Check chat for details"
```

Or make it more detailed:
```
**VOICE OUTPUT:**
- Property name, price, location
- Top 2 amenities
- Rating if 4.5+
```

### Customize Chat Format

Change the chat formatting in `prompts/system.txt`:

#### Minimal Style:
```
1. Cozy Loft - $120 - https://airbnb.com/rooms/123
2. Beach Villa - $250 - https://airbnb.com/rooms/456
```

#### Rich Style (current):
```
🏠 **Property Name** - $120/night
⭐ 4.9 | 🛏️ 1 bed | 🚿 1 bath
📍 URL | ✨ Amenities | 📋 Policy | 👤 Host
```

#### Table Style:
```
| Property | Price | Rating | Beds | Link |
|----------|-------|--------|------|------|
| Loft     | $120  | 4.9⭐  | 1🛏️ | [View](url) |
```

## Benefits

### User Experience
✅ **Faster**: Don't wait for agent to read all details
✅ **Multi-tasking**: Hear highlights while reviewing written info
✅ **Clickable**: Links work in chat but not in voice
✅ **Scannable**: Visual formatting easier to compare

### Technical
✅ **Efficient**: Reduces voice output time
✅ **Flexible**: Easy to adjust voice vs. chat content
✅ **Accessible**: Both audio and visual information
✅ **Actionable**: Users can click URLs immediately

## Testing

### Test the Split Output

```bash
cd /Users/raghavvamshithamshetty/Desktop/Test
source voice_agent/venv/bin/activate
python -m voice_agent.main dev
```

In LiveKit Playground:
1. Connect to agent
2. Say: "Find me a place in Tokyo"
3. **Listen**: Hear brief highlights
4. **Look**: Check chat for full details with links

### Verify Logs

Check terminal output:
```
✓ Detected split voice/chat format
📝 Sending detailed info to chat
✓ Airbnb URLs included in response
```

## Troubleshooting

### Voice Says Full Response
**Issue**: Agent speaks everything including URLs

**Fix**: Check that LLM is using `[VOICE]` and `[CHAT]` markers
- Look for "✓ Detected split voice/chat format" in logs
- If not present, LLM isn't following prompt format
- Strengthen the prompt instructions

### Chat Doesn't Show Details
**Issue**: Chat window empty or shows same as voice

**Fix**: 
1. Verify data channel is working
2. Check LiveKit Playground supports data messages
3. Fallback: Full response appears in chat transcript anyway

### URLs Not Clickable
**Issue**: Links appear as plain text

**Fix**: Ensure URLs use `https://` format (with protocol)

### Too Much/Little in Voice
**Issue**: Voice output too long or too brief

**Fix**: Edit `prompts/system.txt` voice section requirements:
```
VOICE OUTPUT (30 seconds max):
- Property name
- Price
- ONE key feature
```

## Advanced Customization

### Add Images to Chat
If LiveKit supports images:

```python
# In chat section of prompt
📷 Photo: https://image-url.jpg
```

### Add Interactive Buttons
If using custom chat UI:

```
[CHAT]
**Property 1** - $120/night
[View Details] [Book Now] [Save]
```

### Conditional Formatting
Different format based on result count:

```
If 1-3 results: Show full details for each
If 4-6 results: Show summary with "See more" link  
If 7+ results: Show top 3 + count of others
```

### Multi-Language Support
Provide voice in user's language, chat in English:

```
[VOICE]
J'ai trouvé 3 options...
[/VOICE]

[CHAT]
🏠 Search Results (English)
1. Cozy Loft...
```

## Summary

✅ **Voice**: Brief, conversational highlights
✅ **Chat**: Complete details with URLs and formatting
✅ **Automatic**: Parser handles split routing
✅ **Customizable**: Edit prompt to adjust content
✅ **User-friendly**: Best of both audio and visual

Your agent now provides an optimal voice + visual experience! 🎉

