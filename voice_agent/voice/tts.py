from livekit.agents import tts
from livekit.plugins import openai as openai_plugin


class TextToSpeech:
    def __init__(self, api_key: str, voice: str = "alloy"):
        self.tts = openai_plugin.TTS(api_key=api_key, voice=voice)
    
    def get_instance(self) -> tts.TTS:
        return self.tts

