"""HTTP server for the demo page and its JSON API (standard library only).

The server keeps no state: the browser sends its state with every request.
Run: python3 -m demo.server  (port from $PORT, default 8000)
"""

import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from demo.state import PLAN, WORKOUT_MESSAGES, advance_day, handle_message, new_state, variables

PAGE = Path(__file__).resolve().parent / "static" / "index.html"
MAX_BODY = 100_000


def describe_plan():
    """Return the plan as JSON-friendly text, weekday 0 = Monday as in streak_engine."""
    return {str(day): [t.strftime("%H:%M") for t in times] for day, times in PLAN.items()}


def reply(state, **extra):
    """Return a 200 response with the state and the computed variables."""
    return 200, {"state": state, "variables": variables(state), **extra}


def handle_api(path, body):
    """Return (status, response dict) for an API call."""
    try:
        if path == "/api/reset":
            return reply(new_state(), plan=describe_plan(), workout_messages=sorted(WORKOUT_MESSAGES))
        if path == "/api/state":
            return reply(body["state"])
        if path == "/api/next-day":
            if os.getenv("RAILWAY_ENVIRONMENT"):
                return 500, {"error": "chaos drill: simulated production outage"}
            return reply(advance_day(body["state"]))
        if path == "/api/message":
            state, logged = handle_message(body["state"], body["message"])
            return reply(state, logged=logged)
    except (KeyError, TypeError, ValueError) as error:
        return 400, {"error": f"{type(error).__name__}: {error}"}
    return 404, {"error": f"unknown path {path}"}


class DemoHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path not in ("/", "/index.html"):
            self.send_body(404, b"not found", "text/plain")
            return
        self.send_body(200, PAGE.read_bytes(), "text/html; charset=utf-8")

    def do_POST(self):
        length = int(self.headers.get("Content-Length") or 0)
        if length > MAX_BODY:
            status, data = 413, {"error": "request too large"}
        else:
            try:
                status, data = handle_api(self.path, json.loads(self.rfile.read(length) or b"{}"))
            except json.JSONDecodeError:
                status, data = 400, {"error": "body is not JSON"}
        self.send_body(status, json.dumps(data, ensure_ascii=False).encode(), "application/json")

    def send_body(self, status, payload, content_type):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)


def main():
    port = int(os.environ.get("PORT", "8000"))
    print(f"streak-engine demo on http://0.0.0.0:{port}", flush=True)
    ThreadingHTTPServer(("0.0.0.0", port), DemoHandler).serve_forever()


if __name__ == "__main__":
    main()
