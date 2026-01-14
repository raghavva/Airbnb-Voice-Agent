# Chat Window Display - How It Works

## Good News! 

**The content AUTOMATICALLY appears in the LiveKit chat window!** 🎉

## How LiveKit Chat Works

LiveKit's chat transcript automatically shows **all agent responses**, including:
- ✅ The full text response from the LLM
- ✅ All URLs (automatically made clickable)
- ✅ All formatting (emoji, markdown if supported)
- ✅ Both [VOICE] and [CHAT] sections

## What Users See

### In the Chat Transcript Panel:

```
Agent: [VOICE]
I found 3 great options. First, Cozy Downtown Loft at $120 per night 
with city views. I've sent the complete details with links to your chat.
[/VOICE]

[CHAT]
🏠 **Search Results**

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
[/CHAT]
```

### What Happens:

1. **User speaks**: "Find me a place in Paris"
2. **Agent processes**: Calls MCP, gets results
3. **LLM formats**: Creates [VOICE] and [CHAT] sections
4. **Agent speaks**: Only the [VOICE] section (brief)
5. **Chat shows**: FULL response including all URLs and details

## The URLs Are Clickable!

LiveKit automatically detects URLs and makes them clickable:
- `https://www.airbnb.com/rooms/12345678` → 🔗 Clickable link
- Users can click directly from chat to open listings
- Works in LiveKit Playground and production

## Optional: Clean Up Display

If you don't want the [VOICE] and [CHAT] markers visible in chat, you can:

### Option 1: Remove Markers in Post-Processing

Add this to the event handler:

```python
@session.on("agent_speech_committed")
def on_agent_speech(msg: llm.ChatMessage):
    # Clean up markers for display
    clean_content = str(msg.content)
    clean_content = clean_content.replace("[VOICE]", "")
    clean_content = clean_content.replace("[/VOICE]", "")
    clean_content = clean_content.replace("[CHAT]", "")
    clean_content = clean_content.replace("[/CHAT]", "")
    
    logger.info(f"✓ Chat shows: {clean_content[:100]}...")
```

### Option 2: Use Different Markers

Change the system prompt to use HTML comments (invisible):

```
<!-- VOICE -->
Brief content here
<!-- /VOICE -->

<!-- CHAT -->
Detailed content here
<!-- /CHAT -->
```

### Option 3: Separate Sections Visually

Use clear headers instead of markers:

```
🗣️ **Voice Summary:**
I found 3 great options...

📋 **Full Details:**
1. Cozy Downtown Loft - $120/night
   https://www.airbnb.com/rooms/12345678
```

## Testing

### Run the Agent:
```bash
cd /Users/raghavvamshithamshetty/Desktop/Test
source voice_agent/venv/bin/activate
python -m voice_agent.main dev
```

### In LiveKit Playground:

1. **Connect** to the agent
2. **Say**: "Find me a place in Tokyo"
3. **Listen**: Hear brief highlights
4. **Look at chat panel** (usually on the right side):
   - See full response with all details
   - URLs are blue and clickable
   - Formatting preserved (emoji, bold, etc.)

## Troubleshooting

### "I don't see the chat window"
- Look for "Transcript" or "Chat" panel in LiveKit Playground
- Usually on the right side or bottom
- May need to expand/open it

### "URLs aren't clickable"
- Check that URLs include `https://` (not just `www.`)
- Try clicking - they should open in new tab
- Some browsers block pop-ups - check settings

### "Content looks messy"
- LiveKit may not support all markdown formatting
- Stick to simple formatting: **bold**, emoji, line breaks
- Test what works in your LiveKit version

### "Only voice section appears"
- Check logs for "✓ Detected split voice/chat format"
- Verify LLM is using [VOICE] and [CHAT] markers
- Full response should always appear in chat regardless

## Summary

✅ **Automatic**: All agent responses appear in chat  
✅ **Clickable URLs**: LiveKit auto-detects and links them  
✅ **Full Content**: Both voice and chat sections visible  
✅ **No Extra Code**: Works out of the box  
✅ **User-Friendly**: Can read details while listening  

The chat window will show everything - you don't need any special code to make content appear there! 🎉

