import logging
import tempfile
import os
import asyncio
import json
from pathlib import Path

log = logging.getLogger("tts_engine")

# Providers
from tts_providers import piper as piper_provider
from tts_providers import azure as azure_provider

# Local fallback (pyttsx3)
try:
    import pyttsx3
    _HAS_PYTTSX3 = True
except Exception:
    _HAS_PYTTSX3 = False

SETTINGS_FILE = Path(__file__).parent / 'settings.json'


def _load_settings():
    try:
        if SETTINGS_FILE.exists():
            with open(SETTINGS_FILE, 'r') as f:
                return json.load(f)
    except Exception:
        pass
    return {}


def _synthesize_local_pyttsx3(text: str) -> bytes | None:
    if not _HAS_PYTTSX3:
        log.debug('pyttsx3 not available')
        return None
    try:
        engine = pyttsx3.init()
        with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as tmp:
            wav_path = tmp.name
        engine.save_to_file(text, wav_path)
        engine.runAndWait()
        with open(wav_path, 'rb') as f:
            data = f.read()
        try:
            os.remove(wav_path)
        except Exception:
            pass
        return data
    except Exception as e:
        log.exception('pyttsx3 synth failed: %s', e)
        return None


def speak(text: str) -> bytes | None:
    """Synchronous speak: choose provider based on settings/env and return audio bytes."""
    if not text:
        return None

    settings = _load_settings()
    provider = os.environ.get('TTS_PROVIDER') or settings.get('tts_provider') or 'piper'

    # If Azure configured and selected, try Azure first
    if provider == 'azure' or os.environ.get('AZURE_TTS_KEY'):
        endpoint = os.environ.get('AZURE_TTS_ENDPOINT')
        region = os.environ.get('AZURE_TTS_REGION')
        key = os.environ.get('AZURE_TTS_KEY')
        voice = settings.get('tts_voice')
        try:
            audio = azure_provider.synthesize(text, voice=voice, fmt='wav', endpoint=endpoint, region=region, key=key)
            if audio:
                return audio
        except Exception as e:
            log.warning('Azure synth failed, falling back: %s', e)

    # If Piper configured (server URL in env or settings) try it next
    if provider == 'piper' or os.environ.get('PIPER_SERVER_URL') or settings.get('piper_server_url'):
        endpoint = os.environ.get('PIPER_SERVER_URL') or settings.get('piper_server_url')
        voice = settings.get('tts_voice')
        try:
            audio = piper_provider.synthesize(text, voice=voice, fmt='wav', endpoint=endpoint)
            if audio:
                return audio
        except Exception as e:
            log.warning('Piper synth failed, falling back: %s', e)

    # Fallback to local pyttsx3
    audio = _synthesize_local_pyttsx3(text)
    if audio:
        return audio

    # Final fallback: no audio
    log.debug('No TTS provider available')
    return None


async def speak_async(text: str) -> bytes | None:
    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(None, speak, text)
