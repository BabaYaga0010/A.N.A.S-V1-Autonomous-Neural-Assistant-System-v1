"""Live bridge / proxy server.
Listens on 127.0.0.1:9001 POST /query {text:...}
Forwards request to settings.assistant_endpoint if set (in backend/settings.json). Otherwise forwards to the local stub at 127.0.0.1:9000/query.
Returns the assistant reply as JSON {reply: ...}.
"""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse
import urllib.request
import urllib.error
import os

HOST = '127.0.0.1'
PORT = 9001
STUB = 'http://127.0.0.1:9000/query'
SETTINGS_FILE = os.path.join(os.path.dirname(__file__), 'settings.json')


def get_forward_url():
    try:
        with open(SETTINGS_FILE, 'r') as f:
            data = json.load(f)
            url = data.get('assistant_endpoint')
            # Avoid forwarding to this bridge itself or to the stub (prevents loop)
            if url and url not in (STUB, f'http://{HOST}:{PORT}/query', 'http://127.0.0.1:9001/query'):
                return url
    except Exception:
        pass
    return STUB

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
        forward_url = get_forward_url()
        payload = json.dumps({'text': text}).encode('utf-8')
        req = urllib.request.Request(forward_url, data=payload, headers={'Content-Type': 'application/json'})
        try:
            with urllib.request.urlopen(req, timeout=15) as resp:
                resp_body = resp.read()
                try:
                    parsed_resp = json.loads(resp_body.decode('utf-8'))
                except Exception:
                    parsed_resp = {'reply': resp_body.decode('utf-8')}
                self._set_headers(200)
                self.wfile.write(json.dumps(parsed_resp).encode())
        except urllib.error.HTTPError as e:
            body = e.read().decode('utf-8')
            self._set_headers(500)
            self.wfile.write(json.dumps({'error': f'Upstream HTTP error: {e.code}', 'body': body}).encode())
        except Exception as e:
            self._set_headers(500)
            self.wfile.write(json.dumps({'error': f'Upstream request failed: {str(e)}'}).encode())

    def log_message(self, format, *args):
        return

if __name__ == '__main__':
    server = HTTPServer((HOST, PORT), Handler)
    print(f"Live bridge listening on http://{HOST}:{PORT}/query -> forwards to settings.assistant_endpoint or {STUB}")
    server.serve_forever()
