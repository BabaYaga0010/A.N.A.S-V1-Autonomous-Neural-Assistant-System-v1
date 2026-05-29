"""Simple TTS engine stub.
This module provides a pluggable interface for speaking text.
By default it logs and is a no-op. We keep it lightweight so you can swap in a real TTS later.
"""
import logging

log = logging.getLogger("tts_engine")

class TTS:
    def __init__(self):
        self.available = False

    def speak(self, text: str):
        """Speak text aloud (synchronous).
        Currently a no-op: logs the text. Replace implementation to call an actual TTS.
        """
        log.info(f"TTS.speak() called with: {text}")

    async def speak_async(self, text: str):
        self.speak(text)

# Export a single instance
_default = TTS()

def speak(text: str):
    _default.speak(text)

async def speak_async(text: str):
    await _default.speak_async(text)
