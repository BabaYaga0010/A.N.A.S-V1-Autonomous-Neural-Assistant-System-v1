"""Adapter for Piper TTS server.

This module expects a running Piper HTTP server reachable at PIPER_SERVER_URL
(e.g. http://127.0.0.1:59125). It POSTs JSON {"text":..., "voice":..., "format":"wav"}
and expects raw audio bytes in the response with an audio/* Content-Type.

If no endpoint is provided, it reads the PIPER_SERVER_URL env var.
"""
import os
import requests
import logging
from typing import Optional

log = logging.getLogger("tts.piper")

DEFAULT_TIMEOUT = 15


def synthesize(text: str, voice: Optional[str] = None, fmt: str = "wav", endpoint: Optional[str] = None, timeout: int = DEFAULT_TIMEOUT) -> bytes:
    """Synthesize text using Piper server. Returns raw audio bytes (wav or mp3) on success.

    Raises RuntimeError on failure with an explanatory message.
    """
    if not text:
        return b""

    url = endpoint or os.environ.get('PIPER_SERVER_URL')
    if not url:
        raise RuntimeError('PIPER_SERVER_URL not set (provide Piper server URL in env or pass endpoint)')

    url = url.rstrip('/')
    # Try a common synth endpoint; leave flexibility for server variants
    candidates = [f"{url}/synthesize", f"{url}/api/tts", f"{url}/tts"]

    payload = {
        "text": text,
        "voice": voice or None,
        "format": fmt
    }

    last_err = None
    headers = {'Accept': 'audio/*', 'Content-Type': 'application/json'}
    for u in candidates:
        try:
            resp = requests.post(u, json=payload, headers=headers, timeout=timeout)
            if resp.status_code != 200:
                last_err = f"{u} -> {resp.status_code}: {resp.text}"
                continue
            ct = resp.headers.get('Content-Type', '')
            if ct.startswith('audio/') or ct == 'application/octet-stream':
                return resp.content
            # Some servers return JSON with base64 audio
            try:
                j = resp.json()
                if isinstance(j, dict):
                    if 'audio' in j:
                        import base64
                        return base64.b64decode(j['audio'])
                    if 'result' in j and isinstance(j['result'], dict) and 'audio' in j['result']:
                        import base64
                        return base64.b64decode(j['result']['audio'])
            except Exception:
                pass
            # Fallback: return raw body
            return resp.content
        except Exception as e:
            last_err = str(e)
            log.debug("Piper synth attempt failed (%s): %s", u, e)
            continue

    raise RuntimeError(f"Piper synthesis failed. Last error: {last_err}")
