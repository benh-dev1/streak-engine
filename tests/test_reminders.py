from datetime import date, datetime, time

import pytest

from streak_engine.reminders import check_weekdays, next_reminders, reminders_on

MON, WED, FRI = 0, 2, 4
MON_WED_FRI = {MON: [time(7, 0)], WED: [time(7, 0)], FRI: [time(7, 0)]}

# December 2026: Mon 14, Tue 15, Wed 16, Fri 18, Mon 21
MON_14 = date(2026, 12, 14)


def at(day, hour, minute=0):
    return datetime(2026, 12, day, hour, minute)


def test_reminders_on_gives_sorted_times_before_each_workout():
    plan = {MON: [time(18, 0), time(7, 0)]}
    assert reminders_on(plan, MON_14, 30) == [at(14, 6, 30), at(14, 17, 30)]


def test_reminders_on_unplanned_day_is_empty():
    assert reminders_on(MON_WED_FRI, date(2026, 12, 15), 30) == []


def test_empty_plan_gives_no_reminders():
    assert next_reminders({}, at(14, 12)) == []


def test_plan_with_only_empty_days_gives_no_reminders():
    assert next_reminders({MON: [], WED: []}, at(14, 12)) == []


def test_zero_count_gives_no_reminders():
    assert next_reminders(MON_WED_FRI, at(14, 12), count=0) == []


def test_next_reminders_across_the_week():
    assert next_reminders(MON_WED_FRI, at(14, 12)) == [
        at(16, 6, 30),
        at(18, 6, 30),
        at(21, 6, 30),
    ]


def test_reminder_later_today_is_included():
    assert next_reminders(MON_WED_FRI, at(14, 6, 0), count=1) == [at(14, 6, 30)]


def test_reminder_time_already_passed_is_skipped():
    # Workout at 07:00 is still ahead, but its 06:30 reminder is past.
    assert next_reminders(MON_WED_FRI, at(14, 6, 45), count=1) == [at(16, 6, 30)]


def test_reminder_exactly_now_is_skipped():
    assert next_reminders(MON_WED_FRI, at(14, 6, 30), count=1) == [at(16, 6, 30)]


def test_two_workouts_same_day_get_two_reminders():
    plan = {MON: [time(7, 0), time(18, 0)]}
    assert next_reminders(plan, at(14, 0), count=3) == [
        at(14, 6, 30),
        at(14, 17, 30),
        at(21, 6, 30),
    ]


def test_duplicate_workout_times_give_one_reminder():
    plan = {MON: [time(7, 0), time(7, 0)]}
    assert next_reminders(plan, at(14, 0), count=2) == [at(14, 6, 30), at(21, 6, 30)]


def test_reminder_can_fall_on_previous_day():
    plan = {WED: [time(0, 15)]}
    assert next_reminders(plan, at(14, 12), count=1) == [at(15, 23, 45)]


def test_custom_minutes_before():
    assert next_reminders(MON_WED_FRI, at(14, 12), count=1, minutes_before=60) == [
        at(16, 6, 0)
    ]


@pytest.mark.parametrize("bad_day", [7, -1, "monday"])
def test_weekday_outside_0_to_6_raises(bad_day):
    with pytest.raises(ValueError):
        next_reminders({bad_day: [time(7, 0)]}, at(14, 12))


def test_check_weekdays_accepts_every_day_0_to_6():
    check_weekdays({day: [time(7, 0)] for day in range(7)})
