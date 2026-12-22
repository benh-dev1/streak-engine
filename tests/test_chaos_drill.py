from demo.server import handle_api
from demo.state import new_state


def test_next_day_returns_200_when_railway_environment_unset(monkeypatch):
    monkeypatch.delenv("RAILWAY_ENVIRONMENT", raising=False)
    status, body = handle_api("/api/next-day", {"state": new_state()})
    assert status == 200
    assert body["variables"]["demo_day"] == "2026-12-21"


def test_next_day_returns_500_when_railway_environment_set(monkeypatch):
    monkeypatch.setenv("RAILWAY_ENVIRONMENT", "production")
    status, body = handle_api("/api/next-day", {"state": new_state()})
    assert status == 500
    assert body == {"error": "chaos drill: simulated production outage"}
