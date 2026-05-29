import sys
import asyncio

# Fix for asyncio subprocess support on Windows
# MUST BE SET BEFORE OTHER IMPORTS
if sys.platform == 'win32':
    asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

import socketio
import uvicorn
from fastapi import FastAPI
import asyncio
import threading
import sys
import os
import json
from datetime import datetime
from pathlib import Path

# Backend helpers
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# New assistant adapter and TTS stub
from assistant_adapter import query as assistant_adapter_query
import tts_engine

# Try to import FaceAuthenticator; if mediapipe/cv2 isn't installed, provide a lightweight stub.
try:
    from authenticator import FaceAuthenticator
except Exception:
    class FaceAuthenticator:
        def __init__(self, reference_image_path="reference.jpg", on_status_change=None, on_frame=None):
            self.reference_image_path = reference_image_path
            self.on_status_change = on_status_change
            self.on_frame = on_frame
            self.authenticated = True
        async def start_authentication_loop(self):
            if self.on_status_change:
                await self.on_status_change(True)
        def stop(self):
            pass

# NOTE: Hardware/voice agents (Kasa, CAD, Printer, Gemini voice) removed in refactor.
# Keep references minimal and return clear errors for removed features.

# Create a Socket.IO server
sio = socketio.AsyncServer(async_mode='asgi', cors_allowed_origins='*')
app = FastAPI()
app_socketio = socketio.ASGIApp(sio, app)

import signal

# --- SHUTDOWN HANDLER ---
def signal_handler(sig, frame):
    print(f"\n[SERVER] Caught signal {sig}. Exiting gracefully...")
    # Force kill
    print("[SERVER] Force exiting...")
    os._exit(0)

signal.signal(signal.SIGINT, signal_handler)
signal.signal(signal.SIGTERM, signal_handler)

# Global state
# audio_loop / ada-based realtime voice has been deprecated in this refactor
audio_loop = None
loop_task = None
authenticator = None
SETTINGS_FILE = "settings.json"

DEFAULT_SETTINGS = {
    "face_auth_enabled": False,
    "assistant_endpoint": None,
    "tool_permissions": {
        "generate_cad": False,
        "run_web_agent": False,
        "write_file": False,
        "read_directory": False,
        "read_file": False,
        "create_project": False,
        "switch_project": False,
        "list_projects": False,
        "create_directory": False,
        "iterate_cad": False,
        "print_stl": False,
        "discover_printers": False,
        "control_light": False,
        "list_smart_devices": False
    },
    "printers": [],
    "kasa_devices": [],
    "camera_flipped": False
}

SETTINGS = DEFAULT_SETTINGS.copy()


def load_settings():
    global SETTINGS
    if os.path.exists(SETTINGS_FILE):
        try:
            with open(SETTINGS_FILE, 'r') as f:
                loaded = json.load(f)
                # Merge with defaults to ensure new keys exist
                for k, v in loaded.items():
                    if k == "tool_permissions" and isinstance(v, dict):
                        SETTINGS["tool_permissions"].update(v)
                    else:
                        SETTINGS[k] = v
            print(f"Loaded settings: {SETTINGS}")
        except Exception as e:
            print(f"Error loading settings: {e}")


def save_settings():
    try:
        with open(SETTINGS_FILE, 'w') as f:
            json.dump(SETTINGS, f, indent=4)
        print("Settings saved.")
    except Exception as e:
        print(f"Error saving settings: {e}")

# Load on startup
load_settings()

authenticator = None

@app.on_event("startup")
async def startup_event():
    import sys
    print(f"[SERVER DEBUG] Startup Event Triggered")
    print(f"[SERVER DEBUG] Python Version: {sys.version}")
    try:
        loop = asyncio.get_running_loop()
        print(f"[SERVER DEBUG] Running Loop: {type(loop)}")
        policy = asyncio.get_event_loop_policy()
        print(f"[SERVER DEBUG] Current Policy: {type(policy)}")
    except Exception as e:
        print(f"[SERVER DEBUG] Error checking loop: {e}")

    try:
        import inspect
        print(f"[SERVER DEBUG] assistant_adapter_query object: {assistant_adapter_query}")
        try:
            print(f"[SERVER DEBUG] assistant_adapter_query signature: {inspect.signature(assistant_adapter_query)}")
        except Exception as _:
            pass
    except Exception as e:
        print(f"[SERVER DEBUG] assistant_adapter_query introspect error: {e}")

@app.get("/status")
async def status():
    return {"status": "running", "service": "A.D.A Backend (refactored)"}

@sio.event
async def connect(sid, environ):
    print(f"Client connected: {sid}")
    await sio.emit('status', {'msg': 'Connected to A.D.A Backend'}, room=sid)

    global authenticator

    # Callback for Auth Status
    async def on_auth_status(is_auth):
        print(f"[SERVER] Auth status change: {is_auth}")
        await sio.emit('auth_status', {'authenticated': is_auth})

    # Callback for Auth Camera Frames
    async def on_auth_frame(frame_b64):
        await sio.emit('auth_frame', {'image': frame_b64})

    # Initialize Authenticator if not already done
    if authenticator is None:
        authenticator = FaceAuthenticator(
            reference_image_path="reference.jpg",
            on_status_change=on_auth_status,
            on_frame=on_auth_frame
        )

    # Check if already authenticated or needs to start
    if authenticator.authenticated:
        await sio.emit('auth_status', {'authenticated': True})
    else:
        if SETTINGS.get("face_auth_enabled", False):
            await sio.emit('auth_status', {'authenticated': False})
            asyncio.create_task(authenticator.start_authentication_loop())
        else:
            print("Face Auth Disabled. Auto-authenticating.")
            await sio.emit('auth_status', {'authenticated': True})

@sio.event
async def disconnect(sid):
    print(f"Client disconnected: {sid}")

# Deprecated: start_audio (real-time Gemini audio) is no longer supported in this refactor.
@sio.event
async def start_audio(sid, data=None):
    print("start_audio called but feature is removed in refactor. Use 'assistant_adapter_query' or 'user_input' events instead.")
    await sio.emit('error', {'msg': 'start_audio removed: use assistant_adapter_query or user_input events'}, room=sid)

@sio.event
async def stop_audio(sid):
    print("stop_audio called but audio loop is not active in refactor.")
    await sio.emit('status', {'msg': 'Audio loop not active (removed)'} , room=sid)

@sio.event
async def pause_audio(sid):
    await sio.emit('status', {'msg': 'Audio pause not supported'}, room=sid)

@sio.event
async def resume_audio(sid):
    await sio.emit('status', {'msg': 'Audio resume not supported'}, room=sid)

@sio.event
async def confirm_tool(sid, data):
    request_id = data.get('id')
    confirmed = data.get('confirmed', False)
    print(f"[SERVER DEBUG] Received confirmation response for {request_id}: {confirmed}")
    await sio.emit('status', {'msg': 'Confirmation received (server stub)'}, room=sid)

@sio.event
async def shutdown(sid, data=None):
    print("[SERVER] SHUTDOWN SIGNAL RECEIVED FROM FRONTEND (refactored)")
    print("[SERVER] Graceful shutdown complete. Terminating process...")
    os._exit(0)

@sio.event
async def user_input(sid, data):
    """Receive user text from frontend and forward to the configured assistant endpoint.
    Falls back to the default assistant adapter endpoint if settings.assistant_endpoint is not set.
    """
    text = data.get('text', '').strip() if data else ''
    print(f"[SERVER DEBUG] user_input received: '{text}'")
    if not text:
        await sio.emit('error', {'msg': 'Empty input provided'}, room=sid)
        return

    # Log locally (optional)
    try:
        # Send to assistant adapter
        endpoint = SETTINGS.get('assistant_endpoint')
        reply = await assistant_adapter_query(text, endpoint)
        print(f"[SERVER DEBUG] assistant raw reply: {repr(reply)}")

        # Emit transcription to frontend
        await sio.emit('transcription', {'sender': 'Assistant', 'text': reply}, room=sid)
        await sio.emit('status', {'msg': 'Assistant replied'}, room=sid)

        # Optionally speak via TTS engine: synthesize audio and emit base64 bytes to frontend
        try:
            audio_bytes = await tts_engine.speak_async(reply)
            if audio_bytes:
                import base64
                b64 = base64.b64encode(audio_bytes).decode('ascii')
                await sio.emit('audio', {'encoding': 'wav', 'audio_b64': b64}, room=sid)
        except Exception:
            pass

    except Exception as e:
        print(f"Error forwarding to assistant: {e}")
        await sio.emit('error', {'msg': f'Assistant error: {str(e)}'}, room=sid)


@sio.event
async def assistant_query(sid, data):
    # Alias for user_input; kept for clarity
    await user_input(sid, data)


# Memory endpoints
@sio.event
async def save_memory(sid, data):
    try:
        messages = data.get('messages', [])
        if not messages:
            print("No messages to save.")
            return

        memory_dir = Path("long_term_memory")
        memory_dir.mkdir(exist_ok=True)

        provided_name = data.get('filename')
        if provided_name:
            if not provided_name.endswith('.txt'):
                provided_name += '.txt'
            filename = memory_dir / Path(provided_name).name
        else:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = memory_dir / f"memory_{timestamp}.txt"

        with open(filename, 'w', encoding='utf-8') as f:
            for msg in messages:
                sender = msg.get('sender', 'Unknown')
                text = msg.get('text', '')
                f.write(f"[{sender}] {text}\n")
        print(f"Conversation saved to {filename}")
        await sio.emit('status', {'msg': 'Memory Saved Successfully'}, room=sid)

    except Exception as e:
        print(f"Error saving memory: {e}")
        await sio.emit('error', {'msg': f"Failed to save memory: {str(e)}"}, room=sid)


@sio.event
async def upload_memory(sid, data):
    print(f"Received memory upload request")
    try:
        memory_text = data.get('memory', '')
        if not memory_text:
            print("No memory data provided.")
            return

        endpoint = SETTINGS.get('assistant_endpoint')
        context_msg = f"System Notification: The user has uploaded a long-term memory file. Please load the following context into your understanding:\n\n{memory_text}"
        reply = await assistant_adapter_query(context_msg, endpoint)
        print(f"[SERVER DEBUG] assistant raw reply (memory upload): {repr(reply)}")
        await sio.emit('status', {'msg': 'Memory Loaded into Assistant Context'}, room=sid)

    except Exception as e:
        print(f"Error uploading memory: {e}")
        await sio.emit('error', {'msg': f"Failed to upload memory: {str(e)}"}, room=sid)


# Removed hardware/agents handlers — respond with clear message
async def feature_removed(sid, feature_name: str):
    await sio.emit('error', {'msg': f"Feature '{feature_name}' removed in refactor"}, room=sid)


@sio.event
async def discover_kasa(sid):
    await feature_removed(sid, 'discover_kasa (Kasa smart home)')

@sio.event
async def control_kasa(sid, data):
    await feature_removed(sid, 'control_kasa (Kasa smart home)')

@sio.event
async def generate_cad(sid, data):
    await feature_removed(sid, 'generate_cad (CAD)')

@sio.event
async def iterate_cad(sid, data):
    await feature_removed(sid, 'iterate_cad (CAD)')

@sio.event
async def discover_printers(sid):
    await feature_removed(sid, 'discover_printers (3D printers)')

@sio.event
async def add_printer(sid, data):
    await feature_removed(sid, 'add_printer (3D printers)')

@sio.event
async def print_stl(sid, data):
    await feature_removed(sid, 'print_stl (3D printers)')

@sio.event
async def get_slicer_profiles(sid):
    await feature_removed(sid, 'get_slicer_profiles (3D printers)')


@sio.event
async def get_settings(sid):
    await sio.emit('settings', SETTINGS, room=sid)

@sio.event
async def update_settings(sid, data):
    print(f"Updating settings: {data}")
    if "tool_permissions" in data:
        SETTINGS["tool_permissions"].update(data["tool_permissions"])
    if "face_auth_enabled" in data:
        SETTINGS["face_auth_enabled"] = data["face_auth_enabled"]
        if not data["face_auth_enabled"]:
            await sio.emit('auth_status', {'authenticated': True}, room=sid)
            if authenticator:
                authenticator.stop()
    if "assistant_endpoint" in data:
        SETTINGS["assistant_endpoint"] = data["assistant_endpoint"]
        print(f"[SERVER] assistant_endpoint set to: {SETTINGS['assistant_endpoint']}")

    if "camera_flipped" in data:
        SETTINGS["camera_flipped"] = data["camera_flipped"]
        print(f"[SERVER] Camera flip set to: {data['camera_flipped']}")

    save_settings()
    await sio.emit('settings', SETTINGS, room=sid)


# Backwards compatibility events
@sio.event
async def get_tool_permissions(sid):
    await sio.emit('tool_permissions', SETTINGS["tool_permissions"], room=sid)

@sio.event
async def update_tool_permissions(sid, data):
    print(f"Updating permissions (legacy event): {data}")
    SETTINGS["tool_permissions"].update(data)
    save_settings()
    await sio.emit('tool_permissions', SETTINGS["tool_permissions"], room=sid)


if __name__ == "__main__":
    uvicorn.run(
        "server:app_socketio",
        host="127.0.0.1",
        port=8000,
        reload=False,
        loop="asyncio",
        reload_excludes=["temp_cad_gen.py", "output.stl", "*.stl"]
    )
