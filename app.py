"""Run locally: python app.py"""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
from coach import CoachError, EXERCISES, STAGES, make_hint

STATIC = Path(__file__).parent
MAX_REQUEST = 96_000

class Handler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        # Do not log learner submissions or API details.
        pass

    def send(self, status, content, kind="application/json; charset=utf-8"):
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(content)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Content-Security-Policy", "default-src 'self'; script-src 'self'; style-src 'self'; connect-src 'self'; object-src 'none'; frame-ancestors 'none'; base-uri 'none'")
        self.end_headers()
        self.wfile.write(content)

    def json(self, status, obj):
        self.send(status, json.dumps(obj, ensure_ascii=False).encode())

    def local_host(self):
        return self.headers.get("Host") in {f"127.0.0.1:{self.server.server_port}", f"localhost:{self.server.server_port}"}

    def do_GET(self):
        if not self.local_host():
            return self.json(403, {"error": "Local access only."})
        if self.path == "/api/config":
            return self.json(200, {"exercises": {key: {k: v for k, v in ex.items() if k != "hints"} for key, ex in EXERCISES.items()}, "stages": STAGES, "ai_enabled": bool(os.environ.get("OPENAI_API_KEY"))})
        files = {"/": ("index.html", "text/html"), "/app.js": ("app.js", "text/javascript"), "/style.css": ("style.css", "text/css")}
        if self.path not in files:
            return self.json(404, {"error": "Not found."})
        path, kind = files[self.path]
        self.send(200, (STATIC / path).read_bytes(), kind + "; charset=utf-8")

    def do_POST(self):
        if not self.local_host() or self.headers.get("Origin") not in {None, f"http://127.0.0.1:{self.server.server_port}", f"http://localhost:{self.server.server_port}"}:
            return self.json(403, {"error": "Local requests only."})
        if self.path != "/api/hint":
            return self.json(404, {"error": "Not found."})
        if self.headers.get_content_type() != "application/json":
            return self.json(415, {"error": "Use JSON."})
        try:
            length = int(self.headers.get("Content-Length", "-1"))
            if not 0 < length <= MAX_REQUEST:
                return self.json(413, {"error": "Request is too large or empty."})
            payload = json.loads(self.rfile.read(length))
            self.json(200, make_hint(payload))
        except CoachError as exc:
            self.json(400, {"error": str(exc)})
        except (ValueError, UnicodeError):
            self.json(400, {"error": "Invalid JSON."})

if __name__ == "__main__":
    port = int(os.environ.get("HINTCOACH_PORT", "8000"))
    with ThreadingHTTPServer(("127.0.0.1", port), Handler) as server:
        print(f"HintCoach is ready at http://127.0.0.1:{server.server_port}")
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
