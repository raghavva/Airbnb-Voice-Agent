from livekit.agents import stt
from livekit.plugins import deepgram


class SpeechToText:
    def __init__(self, api_key: str):
        self.stt = deepgram.STT(api_key=api_key)
    
    def get_instance(self) -> stt.STT:
        return self.stt

