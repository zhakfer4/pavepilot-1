"""Local HTTP API and dashboard. Uses only the Python standard library."""
import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from agent import Agent, public_record

STATIC = Path(__file__).parent / "static"
agent = Agent()

class Handler(BaseHTTPRequestHandler):
    def respond(self, status, payload, content_type="application/json; charset=utf-8"):
        data = json.dumps(payload).encode() if content_type.startswith("application/json") else payload
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        path = self.path.split("?")[0]
        if path == "/":
            self.respond(200, (STATIC / "index.html").read_bytes(), "text/html; charset=utf-8")
        elif path == "/health":
            self.respond(200, {"status": "ok"})
        elif path == "/api/inspections":
            self.respond(200, {"records": [public_record(r) for r in agent.records],
                               "queue": [public_record(r) for r in agent.queue()]})
        else:
            self.respond(404, {"error": "Not found"})

    def do_POST(self):
        if self.path != "/api/ask":
            return self.respond(404, {"error": "Not found"})
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size <= 8192:
                return self.respond(400, {"error":"Invalid request size"})
            body = json.loads(self.rfile.read(size))
            if not isinstance(body, dict):
                raise ValueError("Expected a JSON object")
            result = agent.ask(body.get("question"))
        except (ValueError, UnicodeError):
            return self.respond(400, {"error": "Send a JSON object containing a question of 1–500 characters."})
        self.respond(200, result)

if __name__ == "__main__":
    host = os.environ.get("HOST", "127.0.0.1")
    port = int(os.environ.get("PORT", "8000"))
    print(f"PavePilot listening on {host}:{port}", flush=True)
    with ThreadingHTTPServer((host, port), Handler) as server:
        server.serve_forever()
