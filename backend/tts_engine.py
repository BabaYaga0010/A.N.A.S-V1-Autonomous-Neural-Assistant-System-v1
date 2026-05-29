"""TTS engine using pyttsx3 (fallback no-op).

API:
- async def speak_async(text: str) -> bytes|None: synthesize to WAV and return raw bytes (WAV). Returns None on failure.
- def speak(text: str) -> bytes|None: synchronous version.

Notes:
- This uses pyttsx3.save_to_file to write to a temporary WAV file and returns its bytes.
- If pyttsx3 isn't installed or fails, functions fall back to logging and return None.
"""
import logging
import tempfile
import os
import asyncio

log = logging.getLogger("tts_engine")

try:
    import pyttsx3
    _HAS_PYTTSX3 = True
except Exception:
    _HAS_PYTTSX3 = False


def _synthesize_to_wav(text: str, wav_path: str, rate: int | None = None) -> bool:
    try:
        if not _HAS_PYTTSX3:
            log.warning("pyttsx3 not available; cannot synthesize audio")
            return False
        engine = pyttsx3.init()
        if rate is not None:
            try:
                engine.setProperty('rate', rate)
            except Exception:
                pass
        # pyttsx3 supports save_to_file
        engine.save_to_file(text, wav_path)
        engine.runAndWait()
        return os.path.exists(wav_path)
    except Exception as e:
        log.exception("TTS synthesis failed: %s", e)
        return False


def speak(text: str) -> bytes | None:
    """Synchronous speak: synthesize text and return WAV bytes, or None on failure."""
    if not text:
        return None
    try:
        with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as tmp:
            wav_path = tmp.name
        ok = _synthesize_to_wav(text, wav_path)
        if not ok:
            try:
                os.remove(wav_path)
            except Exception:
                pass
            return None
        with open(wav_path, 'rb') as f:
            data = f.read()
        try:
            os.remove(wav_path)
        except Exception:
            pass
        return data
    except Exception as e:
        log.exception('speak failed: %s', e)
        return None


async def speak_async(text: str) -> bytes | None:
    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(None, speak, text)
