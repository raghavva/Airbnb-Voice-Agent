#!/usr/bin/env python3
import os
from dotenv import load_dotenv
from voice_agent.voice.livekit_agent import main


if __name__ == "__main__":
    load_dotenv()
    
    required_env_vars = [
        "OPENAI_API_KEY",
        "DEEPGRAM_API_KEY",
        "LIVEKIT_URL",
        "LIVEKIT_API_KEY",
        "LIVEKIT_API_SECRET"
    ]
    
    missing_vars = [var for var in required_env_vars if not os.getenv(var)]
    if missing_vars:
        print(f"Error: Missing required environment variables: {', '.join(missing_vars)}")
        print("\nPlease create a .env file with the following variables:")
        for var in required_env_vars:
            print(f"{var}=your_value_here")
        exit(1)
    
    main()

