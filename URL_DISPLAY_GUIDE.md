# How Airbnb URLs Appear in LiveKit Playground

## What Was Changed

### 1. **Updated System Prompt** (`prompts/system.txt`)
Added instructions for the LLM to always include full Airbnb URLs in responses:

```
FORMATTING RESULTS:
When presenting Airbnb search results, ALWAYS include:
1. Property name
2. Price per night
3. Full Airbnb URL in this format: https://www.airbnb.com/rooms/{listing_id}
4. Brief description of key amenities
```

### 2. **Agent Response Handling**
Added logging to track when URLs are included in responses

## How It Works

When a user searches for Airbnb listings:

1. **User says**: "Find me a place in Paris for 2 people"
2. **Agent calls** the `airbnb_search` MCP tool
3. **MCP returns** JSON with listing data including `id` fields
4. **LLM formats** the response with URLs based on the listing IDs
5. **Response appears** in both voice AND the LiveKit Playground chat window

### Example Response Format

```
I found 3 great options in Paris:

1. Charming Montmartre Studio - $95/night
   View listing: https://www.airbnb.com/rooms/12345678
   
2. Eiffel Tower View Apartment - $180/night
   View listing: https://www.airbnb.com/rooms/87654321
   
3. Seine Riverside Loft - $150/night
   View listing: https://www.airbnb.com/rooms/45678901
```

## Where URLs Appear

### LiveKit Playground Chat Window
✅ URLs will be **clickable links** in the chat transcript
✅ Each response from the agent appears as a chat message
✅ Users can click URLs to open Airbnb listings in a new tab

### Voice Output
✅ Agent will say: "View listing at airbnb.com slash rooms slash..."
✅ Or simplified: "I've sent you the links in the chat"

## Testing the URL Display

### Test Command
```bash
cd /Users/raghavvamshithamshetty/Desktop/Test
source voice_agent/venv/bin/activate
python -m voice_agent.main dev
```

### In LiveKit Playground:
1. Connect to the agent
2. Say: "Find me a place in Tokyo"
3. Check the **chat transcript panel** on the right
4. URLs should appear as clickable blue links

## Customizing URL Format

If you want to change how URLs are displayed, edit `prompts/system.txt`:

### Option 1: Markdown Links (if LiveKit supports)
```
[View this property](https://www.airbnb.com/rooms/{listing_id})
```

### Option 2: Short Format
```
🏠 Property Name - $120/night
🔗 airbnb.com/rooms/12345678
```

### Option 3: With More Details
```
Property: Cozy Studio
Price: $120/night
Location: Downtown
Direct link: https://www.airbnb.com/rooms/12345678
Book now: https://www.airbnb.com/book/stays/12345678
```

## Verifying MCP Returns URLs

Test that the MCP server returns listing IDs:

```python
# test_mcp_urls.py
import asyncio
from voice_agent.mcp_integration.airbnb_client import AirbnbMCPClient

async def test():
    client = AirbnbMCPClient()
    await client.connect()
    
    result = await client.call_tool(
        "airbnb_search",
        {"location": "Paris", "adults": 2}
    )
    
    print("Search result structure:")
    if isinstance(result, dict) and "listings" in result:
        for listing in result["listings"][:3]:
            listing_id = listing.get("id", "NO_ID")
            name = listing.get("name", "Unknown")
            price = listing.get("price", "N/A")
            print(f"\n{name}")
            print(f"  ID: {listing_id}")
            print(f"  Price: {price}")
            print(f"  URL: https://www.airbnb.com/rooms/{listing_id}")
    
    await client.disconnect()

asyncio.run(test())
```

Run it:
```bash
python test_mcp_urls.py
```

## Troubleshooting

### URLs Not Appearing
1. **Check agent logs** for "✓ Airbnb URLs included in response"
2. **Verify MCP tool** returns `id` fields
3. **Test system prompt** - make sure it's loaded correctly

### URLs Not Clickable
- LiveKit Playground should auto-detect URLs
- Make sure URLs use `https://` (not `http://`)
- Check browser doesn't block pop-ups

### Wrong URL Format
If Airbnb URLs have changed format, update `prompts/system.txt`:
```
Full Airbnb URL in this format: https://www.airbnb.com/rooms/{listing_id}
```

## Advanced: Send URLs as Data Messages

If you want URLs in a separate chat channel (not voice transcript):

```python
# In livekit_agent.py, add after session.start():

# Send URLs as data channel message
async def send_links(listings):
    message = "🔗 Property Links:\n\n"
    for i, listing in enumerate(listings, 1):
        message += f"{i}. https://www.airbnb.com/rooms/{listing['id']}\n"
    
    # Send as data channel message
    await ctx.room.local_participant.publish_data(
        message.encode('utf-8'),
        topic="airbnb_links"
    )
```

## Summary

✅ **System prompt updated** to include URLs in all responses
✅ **LiveKit chat window** displays agent responses with clickable links
✅ **No code changes needed** for basic URL display
✅ **Automatic**: URLs appear whenever agent presents search results

The agent will now naturally include Airbnb URLs in its responses, and they'll appear as clickable links in the LiveKit Playground chat window!

