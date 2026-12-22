"""Demo state and the values shown on the page.

The state is plain JSON kept by the browser:
  {"start": "YYYY-MM-DD", "today": "YYYY-MM-DD", "workouts": ["YYYY-MM-DDTHH:MM", ...]}
Every streak and reminder number comes from streak_engine; nothing here
re-implements its rules.
"""

from datetime import date, datetime, time, timedelta

from streak_engine.reminders import next_reminders
from streak_engine.streak import (
    calculate_streak,
    count_workouts_per_day,
    longest_streak,
    planned_sessions_on,
)

DEMO_START = date(2026, 12, 20)  # A Sunday, so the demo opens on the first day of a week.
DEMO_CLOCK = time(12, 0)  # The demo's time of day, Asia/Jerusalem.
WORKOUT_TIME = time(18, 0)
PLAN = {weekday: [WORKOUT_TIME] for weekday in range(7)}
WORKOUT_MESSAGES = {"workout done", "workout", "אימון"}


def is_workout_message(text):
    """Return True only if the trimmed text is exactly one of WORKOUT_MESSAGES."""
    if not isinstance(text, str):
        raise TypeError(f"message must be a string, got {type(text).__name__}")
    return text.strip() in WORKOUT_MESSAGES


def new_state():
    """Return the starting state: day one, no workouts."""
    return {"start": DEMO_START.isoformat(), "today": DEMO_START.isoformat(), "workouts": []}


def parse_state(state):
    """Return (start, today, workouts) from a state, raising ValueError if it is invalid."""
    try:
        start = date.fromisoformat(state["start"])
        today = date.fromisoformat(state["today"])
        workouts = [datetime.fromisoformat(w) for w in state["workouts"]]
    except (KeyError, TypeError) as error:
        raise ValueError(f"invalid state: {error!r}") from error
    if today < start:
        raise ValueError("today is before start")
    if any(w.date() < start or w.date() > today for w in workouts):
        raise ValueError("workout outside the demo range")
    return start, today, workouts


def demo_now(state):
    """Return the demo's current datetime: the demo day at DEMO_CLOCK."""
    _, today, _ = parse_state(state)
    return datetime.combine(today, DEMO_CLOCK)


def handle_message(state, message):
    """Return (new state, logged) after a chat message."""
    now = demo_now(state)
    if not is_workout_message(message):
        return state, False
    logged = state["workouts"] + [now.isoformat(timespec="minutes")]
    return {**state, "workouts": logged}, True


def advance_day(state):
    """Return the state moved forward by one demo day."""
    tomorrow = demo_now(state).date() + timedelta(days=1)
    return {**state, "today": tomorrow.isoformat()}


def week_of(day):
    """Return the (Sunday, Saturday) of the week that holds day."""
    sunday = day - timedelta(days=(day.weekday() + 1) % 7)
    return sunday, sunday + timedelta(days=6)


def variables(state):
    """Return every value the page shows, computed by streak_engine."""
    start, today, workouts = parse_state(state)
    now = datetime.combine(today, DEMO_CLOCK)
    sunday, saturday = week_of(today)
    per_day = count_workouts_per_day(workouts)
    return {
        "demo_day": today.isoformat(),
        "demo_now": now.isoformat(timespec="minutes"),
        "week": [sunday.isoformat(), saturday.isoformat()],
        "workouts_per_day": {day.isoformat(): n for day, n in sorted(per_day.items())},
        "total_workouts": len(workouts),
        "planned_today": planned_sessions_on(PLAN, today),
        "current_streak": calculate_streak(PLAN, workouts, now, start),
        "longest_streak": longest_streak(PLAN, workouts, now),
        "next_reminders": [r.isoformat(timespec="minutes") for r in next_reminders(PLAN, now)],
    }
