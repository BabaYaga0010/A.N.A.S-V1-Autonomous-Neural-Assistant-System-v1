"""Azure Cognitive Services Text-to-Speech adapter (REST API).

Usage:
  synthesize(text, voice=None, fmt='wav', endpoint=None, region=None, key=None)

This will call the Azure TTS endpoint and return raw audio bytes.
Expect env vars or settings:
- AZURE_TTS_KEY
- AZURE_TTS_REGION (or provide full AZURE_TTS_ENDPOINT like https://<region>.tts.speech.microsoft.com)

"""
import os
import requests
import logging
from typing import Optional

log = logging.getLogger('tts.azure')

DEFAULT_TIMEOUT = 15

# Map simple fmt inputs to Azure OutputFormat values
AUDIO_FORMAT_MAP = {
    'wav': 'riff-16khz-16bit-mono-pcm',
    'pcm': 'raw-16khz-16bit-mono-pcm',
    'mp3': 'audio-16khz-128kbitrate-mono-mp3',
}

# Default voice if none provided
DEFAULT_VOICE = 'en-US-JennyNeural'


def synthesize(text: str, voice: Optional[str] = None, fmt: str = 'wav', endpoint: Optional[str] = None, region: Optional[str] = None, key: Optional[str] = None, timeout: int = DEFAULT_TIMEOUT) -> bytes:
    if not text:
        return b''

    # Resolve key/endpoint/region from args or env
    key = key or os.environ.get('AZURE_TTS_KEY')
    region = region or os.environ.get('AZURE_TTS_REGION')
    endpoint = endpoint or os.environ.get('AZURE_TTS_ENDPOINT')

    if not endpoint:
        if not region:
            raise RuntimeError('Azure TTS requires AZURE_TTS_REGION or AZURE_TTS_ENDPOINT')
        endpoint = f'https://{region}.tts.speech.microsoft.com/cognitiveservices/v1'

    if not key:
        raise RuntimeError('Azure TTS requires AZURE_TTS_KEY')

    output_format = AUDIO_FORMAT_MAP.get(fmt, AUDIO_FORMAT_MAP['wav'])
    voice_name = voice or DEFAULT_VOICE

    ssml = f"""<speak version='1.0' xml:lang='en-US'>
  <voice name='{voice_name}'>
    {escape_xml(text)}
  </voice>
</speak>"""

    headers = {
        'Ocp-Apim-Subscription-Key': key,
        'Content-Type': 'application/ssml+xml',
        'X-Microsoft-OutputFormat': output_format,
        'User-Agent': 'ada-v2-tts/1.0',
    }

    try:
        resp = requests.post(endpoint, data=ssml.encode('utf-8'), headers=headers, timeout=timeout)
        if resp.status_code != 200:
            raise RuntimeError(f'Azure TTS error: {resp.status_code} {resp.text[:200]}')
        return resp.content
    except Exception as e:
        log.exception('Azure TTS request failed: %s', e)
        raise


def escape_xml(s: str) -> str:
    # Minimal XML escaping
    return (s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
            .replace('"', '&quot;').replace("'", '&apos;'))
