import asyncio
import json
import urllib.request
import urllib.error

# Simple async adapter to forward user text to an external assistant endpoint.
# Expects a JSON POST {"text": "..."} and a JSON response {"reply": "..."} or plain text.

DEFAULT_ENDPOINT = "http://127.0.0.1:9000/query"

def _post_sync(url, data, timeout=15):
    payload = json.dumps({'text': data}).encode('utf-8')
    req = urllib.request.Request(url, data=payload, headers={'Content-Type': 'application/json'})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        body = resp.read()
        ct = resp.headers.get('Content-Type', '')
        if resp.status != 200:
            raise RuntimeError(f"Assistant endpoint error: {resp.status} - {body.decode('utf-8')}")
        if 'application/json' in ct:
            return json.loads(body.decode('utf-8'))
        else:
            return {'reply': body.decode('utf-8')}

async def query(text, endpoint=None, timeout=15):
    url = endpoint or DEFAULT_ENDPOINT
    loop = asyncio.get_event_loop()
    try:
        result = await loop.run_in_executor(None, _post_sync, url, text, timeout)
        if isinstance(result, dict):
            if 'reply' in result:
                return result.get('reply') or ''
            if 'text' in result:
                return result.get('text') or ''
            # fallback
            return str(result)
        else:
            return str(result)
    except Exception:
        raise

# Synchronous wrapper for convenience
def query_sync(text, endpoint=None, timeout=15):
    return asyncio.get_event_loop().run_until_complete(query(text, endpoint=endpoint, timeout=timeout))
