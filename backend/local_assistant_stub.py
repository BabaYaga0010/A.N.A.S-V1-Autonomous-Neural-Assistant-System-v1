"""Local assistant stub server using built-in http.server (no external deps).
Listens on 127.0.0.1:9000 POST /query {text:...} and returns JSON {reply: ...}.
"""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse
import datetime

HOST = '127.0.0.1'
PORT = 9000

class Handler(BaseHTTPRequestHandler):
    def _set_headers(self, status=200):
        self.send_response(status)
        self.send_header('Content-Type', 'application/json')
        self.end_headers()

    def do_POST(self):
        parsed = urlparse(self.path)
        if parsed.path != '/query':
            self._set_headers(404)
            self.wfile.write(json.dumps({'error': 'not found'}).encode())
            return
        length = int(self.headers.get('Content-Length', 0))
        body = self.rfile.read(length) if length > 0 else b''
        try:
            data = json.loads(body.decode('utf-8')) if body else {}
        except Exception:
            self._set_headers(400)
            self.wfile.write(json.dumps({'error': 'invalid json'}).encode())
            return
        text = data.get('text', '')
        if not text:
            reply = ''
        else:
            lower = text.lower()
            if 'hello' in lower or 'hi' in lower:
                reply = 'Hello — I am your local A.D.A bridge (stub).'
            elif 'who are you' in lower or 'what are you' in lower:
                reply = 'I am a test assistant stub for ada_v2. Replace me with a real assistant later.'
            elif 'time' in lower:
                reply = 'Server time: ' + datetime.datetime.now().isoformat()
            else:
                reply = f"(stub) You said: {text}"
        self._set_headers(200)
        self.wfile.write(json.dumps({'reply': reply}).encode())

    def log_message(self, format, *args):
        # Silence default logging (optional)
        return

if __name__ == '__main__':
    server = HTTPServer((HOST, PORT), Handler)
    print(f"Stub server listening on http://{HOST}:{PORT}/query")
    server.serve_forever()
