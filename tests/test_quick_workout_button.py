import json
import re
import threading
import urllib.request
from html.parser import HTMLParser
from http.server import ThreadingHTTPServer

import pytest

from demo.server import DemoHandler
from demo.state import WORKOUT_MESSAGES, new_state


class ChatFormButtons(HTMLParser):
    """Collect the attributes and text of every button inside the chat form."""

    def __init__(self):
        super().__init__()
        self.in_form = False
        self.buttons = []
        self.current = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "form" and attrs.get("id") == "chat-form":
            self.in_form = True
        elif tag == "button" and self.in_form:
            self.current = {**attrs, "text": ""}

    def handle_data(self, data):
        if self.current is not None:
            self.current["text"] += data

    def handle_endtag(self, tag):
        if tag == "button" and self.current is not None:
            self.buttons.append(self.current)
            self.current = None
        elif tag == "form":
            self.in_form = False


@pytest.fixture
def server():
    httpd = ThreadingHTTPServer(("127.0.0.1", 0), DemoHandler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{httpd.server_address[1]}"
    httpd.shutdown()


def get_page(server):
    with urllib.request.urlopen(server + "/") as page:
        return page.read().decode()


def post_message(server, state, message):
    request = urllib.request.Request(
        server + "/api/message",
        data=json.dumps({"state": state, "message": message}).encode(),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(request) as response:
        return json.load(response)


def post_next_day(server, state):
    request = urllib.request.Request(
        server + "/api/next-day",
        data=json.dumps({"state": state}).encode(),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(request) as response:
        return json.load(response)


def quick_workout_button(page):
    parser = ChatFormButtons()
    parser.feed(page)
    matches = [b for b in parser.buttons if b.get("id") == "quick-workout"]
    assert len(matches) == 1, "expected exactly one Quick Workout button in the chat form"
    return matches[0]


def test_page_keeps_title_text(server):
    assert "streak-engine demo" in get_page(server)


def test_page_has_quick_workout_button_in_chat_form(server):
    button = quick_workout_button(get_page(server))
    assert button["text"].strip() == "Quick Workout"
    assert button.get("type") == "button"


def test_quick_workout_button_sends_workout_message(server):
    page = get_page(server)
    button = quick_workout_button(page)
    assert button.get("data-message") == "workout"
    assert button["data-message"] in WORKOUT_MESSAGES
    assert '$("quick-workout").addEventListener("click"' in page
    assert 'call("/api/message"' in page


def test_page_keeps_send_button(server):
    parser = ChatFormButtons()
    parser.feed(get_page(server))
    assert any(b.get("type") == "submit" and b["text"].strip() == "Send" for b in parser.buttons)


def test_workout_message_logs_and_increments_counts(server):
    body = post_message(server, new_state(), "workout")
    assert body["logged"] is True
    assert body["variables"]["current_streak"] == 1
    assert body["variables"]["total_workouts"] == 1


def test_workout_on_next_day_grows_streak(server):
    first = post_message(server, new_state(), "workout")
    moved = post_next_day(server, first["state"])
    second = post_message(server, moved["state"], "workout")
    assert second["logged"] is True
    assert second["variables"]["current_streak"] == 2
    assert second["variables"]["total_workouts"] == 2


def test_second_tap_same_day_counts_workout_but_not_streak(server):
    first = post_message(server, new_state(), "workout")
    second = post_message(server, first["state"], "workout")
    assert second["logged"] is True
    assert second["variables"]["total_workouts"] == 2
    assert second["variables"]["current_streak"] == 1


def test_composer_wraps_on_narrow_screens(server):
    composer_rule = re.search(r"\.composer \{([^}]*)\}", get_page(server)).group(1)
    assert "flex-wrap: wrap" in composer_rule


def test_quick_workout_button_is_disabled_while_request_runs(server):
    page = get_page(server)
    handler = re.search(r'\$\("quick-workout"\)\.addEventListener\("click", async \(\) => \{(.*?)\n\}\);', page, re.S)
    assert handler, "expected an async click handler for the Quick Workout button"
    body = handler.group(1)
    assert body.index("disabled = true") < body.index("await sendMessage") < body.index("disabled = false")
