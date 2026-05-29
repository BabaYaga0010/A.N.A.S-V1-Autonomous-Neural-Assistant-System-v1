import aiohttp
import asyncio

# Simple async adapter to forward user text to an external assistant endpoint.
# Expects a JSON POST {"text": "..."} and a JSON response {"reply": "..."} or plain text.

DEFAULT_ENDPOINT = "http://127.0.0.1:9000/query"

async def query(text, endpoint=None, timeout=15):
    """Send text to configured assistant endpoint and return reply as string.

    This is intentionally small and tolerant: it will try to parse JSON {reply: ...}
    or fall back to plain text body.
    """
    url = endpoint or DEFAULT_ENDPOINT
    try:
        async with aiohttp.ClientSession() as sess:
            async with sess.post(url, json={"text": text}, timeout=timeout) as resp:
                ct = resp.headers.get("Content-Type", "")
                if resp.status != 200:
                    text_body = await resp.text()
                    raise RuntimeError(f"Assistant endpoint error: {resp.status} - {text_body}")

                if "application/json" in ct:
                    data = await resp.json()
                    # Accept multiple shapes
                    if isinstance(data, dict):
                        if "reply" in data:
                            return data.get("reply") or ""
                        if "text" in data:
                            return data.get("text") or ""
                        # Fallback: join values
                        return str(data)
                    else:
                        return str(data)
                else:
                    # plain text
                    return await resp.text()
    except asyncio.TimeoutError:
        raise
    except Exception as e:
        raise

# Synchronous wrapper for convenience
def query_sync(text, endpoint=None, timeout=15):
    return asyncio.get_event_loop().run_until_complete(query(text, endpoint=endpoint, timeout=timeout))
