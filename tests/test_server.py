import json
import threading
import urllib.request
from http.server import ThreadingHTTPServer

import pytest

from demo.server import DemoHandler, handle_api
from demo.state import new_state


def test_message_route_logs_workout():
    status, body = handle_api("/api/message", {"state": new_state(), "message": " workout "})
    assert status == 200
    assert body["logged"] is True
    assert body["variables"]["workouts_per_day"] == {"2026-12-20": 1}


def test_message_route_ignores_other_text():
    status, body = handle_api("/api/message", {"state": new_state(), "message": "hi"})
    assert status == 200
    assert body["logged"] is False
    assert body["state"]["workouts"] == []


def test_next_day_route_moves_date():
    status, body = handle_api("/api/next-day", {"state": new_state()})
    assert status == 200
    assert body["variables"]["demo_day"] == "2026-12-21"


def test_reset_route_returns_fresh_state():
    status, body = handle_api("/api/reset", {})
    assert status == 200
    assert body["state"] == new_state()


def test_unknown_route_is_404():
    assert handle_api("/api/nope", {})[0] == 404


@pytest.mark.parametrize(
    "body",
    [{}, {"state": "x"}, {"state": {"start": "bad", "today": "bad", "workouts": []}}],
)
def test_bad_state_is_400(body):
    assert handle_api("/api/state", body)[0] == 400


def test_message_must_be_text():
    assert handle_api("/api/message", {"state": new_state(), "message": 5})[0] == 400


@pytest.fixture
def server():
    httpd = ThreadingHTTPServer(("127.0.0.1", 0), DemoHandler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{httpd.server_address[1]}"
    httpd.shutdown()


def test_http_serves_page_and_api(server):
    with urllib.request.urlopen(server + "/") as page:
        assert b"streak-engine demo" in page.read()
    request = urllib.request.Request(
        server + "/api/message",
        data=json.dumps({"state": new_state(), "message": "אימון"}).encode(),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(request) as response:
        assert json.load(response)["logged"] is True
