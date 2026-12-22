from datetime import date, datetime

import pytest

from demo.server import handle_api
from demo.state import (
    PLAN,
    advance_day,
    demo_now,
    handle_message,
    is_workout_message,
    new_state,
    variables,
    week_of,
)
from streak_engine.reminders import next_reminders
from streak_engine.streak import (
    calculate_streak,
    count_workouts_per_day,
    longest_streak,
    planned_sessions_on,
)


@pytest.mark.parametrize("text", ["workout done", "workout", "אימון", "  workout  ", " אימון\t"])
def test_exact_workout_messages_count(text):
    assert is_workout_message(text)


@pytest.mark.parametrize(
    "text",
    ["", "   ", "Workout", "WORKOUT DONE", "workout done!", "workouts", "did a workout", "workout  done", "אימון!"],
)
def test_other_messages_are_ignored(text):
    assert not is_workout_message(text)


def test_is_workout_message_rejects_non_string():
    with pytest.raises(TypeError):
        is_workout_message(None)


def test_plan_has_one_workout_every_day():
    assert sorted(PLAN) == list(range(7))
    assert all(len(times) == 1 for times in PLAN.values())


def test_new_state_starts_on_a_sunday_with_no_workouts():
    state = new_state()
    assert date.fromisoformat(state["today"]).weekday() == 6
    assert state["start"] == state["today"]
    assert state["workouts"] == []


def test_workout_message_logs_on_demo_day():
    state, logged = handle_message(advance_day(new_state()), "workout")
    assert logged
    assert [datetime.fromisoformat(w).date() for w in state["workouts"]] == [date(2026, 12, 21)]


def test_other_message_does_not_log():
    state, logged = handle_message(new_state(), "hello")
    assert not logged
    assert state["workouts"] == []


def test_two_workouts_on_same_day_are_both_logged():
    state, _ = handle_message(new_state(), "workout")
    state, _ = handle_message(state, "אימון")
    assert variables(state)["workouts_per_day"] == {"2026-12-20": 2}


def test_advance_day_moves_one_day_and_keeps_workouts():
    state, _ = handle_message(new_state(), "workout done")
    moved = advance_day(state)
    assert moved["today"] == "2026-12-21"
    assert moved["workouts"] == state["workouts"]


def test_invalid_state_fails_loudly():
    with pytest.raises(ValueError):
        variables({"start": "2026-12-20", "today": "not a date", "workouts": []})
    with pytest.raises(ValueError):
        variables({"start": "2026-12-21", "today": "2026-12-20", "workouts": []})
    with pytest.raises(ValueError):
        variables({"start": "2026-12-20", "today": "2026-12-20"})


def test_week_of_runs_sunday_to_saturday():
    assert week_of(date(2026, 12, 23)) == (date(2026, 12, 20), date(2026, 12, 26))
    assert week_of(date(2026, 12, 20)) == (date(2026, 12, 20), date(2026, 12, 26))
    assert week_of(date(2026, 12, 26)) == (date(2026, 12, 20), date(2026, 12, 26))


def build(*steps):
    """Run a list of steps: 'w' logs a workout, '>' moves to the next day."""
    state = new_state()
    for step in steps:
        state = advance_day(state) if step == ">" else handle_message(state, "workout")[0]
    return state


@pytest.mark.parametrize(
    "steps",
    [
        [],
        ["w"],
        ["w", ">"],
        ["w", ">", ">", "w", ">"],
        ["w", ">", ">", "w", ">", ">", ">"],
        ["w", "w", ">", "w", ">", ">", ">", ">", ">", ">", "w", ">"],
        [">", ">", ">"],
    ],
)
def test_variables_match_streak_engine_functions(steps):
    state = build(*steps)
    now = demo_now(state)
    completed = [datetime.fromisoformat(w) for w in state["workouts"]]
    start = date.fromisoformat(state["start"])
    shown = variables(state)
    assert shown["demo_day"] == now.date().isoformat()
    assert shown["workouts_per_day"] == {
        day.isoformat(): n for day, n in sorted(count_workouts_per_day(completed).items())
    }
    assert shown["planned_today"] == planned_sessions_on(PLAN, now.date())
    assert shown["current_streak"] == calculate_streak(PLAN, completed, now, start)
    assert shown["longest_streak"] == longest_streak(PLAN, completed, now)
    assert shown["next_reminders"] == [r.isoformat(timespec="minutes") for r in next_reminders(PLAN, now)]


def test_first_missed_day_in_week_is_forgiven():
    # Sunday done, Monday missed, now Tuesday.
    assert variables(build("w", ">", ">"))["current_streak"] == 1


def test_second_missed_day_in_week_resets_streak():
    # Sunday done, Monday missed, Tuesday done, Wednesday missed, now Thursday.
    assert variables(build("w", ">", ">", "w", ">", ">"))["current_streak"] == 0


def test_todays_unfinished_workout_does_not_break_streak():
    assert variables(build("w", ">"))["current_streak"] == 1


@pytest.mark.parametrize(
    "steps",
    [
        [],
        ["w"],
        ["w", ">"],
        ["w", ">", ">", "w", ">"],
        ["w", ">", ">", "w", ">", ">", ">"],
        ["w", "w", ">", "w", ">", ">", ">", ">", ">", ">", "w", ">"],
        [">", ">", ">"],
    ],
)
def test_total_workouts_matches_logged_count(steps):
    state = build(*steps)
    assert variables(state)["total_workouts"] == len(state["workouts"]) == steps.count("w")


def test_total_workouts_starts_at_zero():
    assert variables(new_state())["total_workouts"] == 0


def test_total_workouts_counts_valid_workouts_across_days():
    state = build("w", ">", "w", "w", ">")
    assert variables(state)["total_workouts"] == 3


def test_total_workouts_ignores_other_messages():
    state, _ = handle_message(new_state(), "hello")
    assert variables(state)["total_workouts"] == 0


def test_total_workouts_resets_to_zero():
    state = build("w", ">", "w")
    assert variables(state)["total_workouts"] == 2
    _, response = handle_api("/api/reset", {"state": state})
    assert response["variables"]["total_workouts"] == 0
    assert response["state"]["workouts"] == []
