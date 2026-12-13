from datetime import date, datetime, time

from streak_engine.streak import (
    calculate_streak,
    count_workouts_per_day,
    planned_sessions_on,
)

MON, WED, FRI = 0, 2, 4
MON_WED_FRI = {MON: [time(7, 0)], WED: [time(7, 0)], FRI: [time(7, 0)]}

# December 2026: Mon 7, Wed 9, Fri 11, Mon 14, Wed 16
WED_16_EVENING = datetime(2026, 12, 16, 20, 0)


def workout(day, hour=7):
    return datetime(2026, 12, day, hour, 30)


def test_count_workouts_per_day_groups_by_date():
    counts = count_workouts_per_day([workout(7), workout(7, 18), workout(9)])
    assert counts == {date(2026, 12, 7): 2, date(2026, 12, 9): 1}


def test_planned_sessions_on_counts_times_for_weekday():
    plan = {MON: [time(7, 0), time(18, 0)]}
    assert planned_sessions_on(plan, date(2026, 12, 7)) == 2
    assert planned_sessions_on(plan, date(2026, 12, 8)) == 0


def test_empty_plan_gives_zero_streak():
    assert calculate_streak({}, [workout(14), workout(16)], WED_16_EVENING) == 0


def test_empty_log_gives_zero_streak():
    assert calculate_streak(MON_WED_FRI, [], WED_16_EVENING) == 0


def test_all_planned_workouts_completed():
    log = [workout(7), workout(9), workout(11), workout(14), workout(16)]
    assert calculate_streak(MON_WED_FRI, log, WED_16_EVENING) == 5


def test_skipped_day_resets_streak():
    log = [workout(7), workout(11), workout(14), workout(16)]  # skipped Wed 9
    assert calculate_streak(MON_WED_FRI, log, WED_16_EVENING) == 3


def test_most_recent_past_day_skipped_gives_zero():
    log = [workout(7), workout(9), workout(11)]  # skipped Mon 14
    now = datetime(2026, 12, 15, 12, 0)
    assert calculate_streak(MON_WED_FRI, log, now) == 0


def test_today_not_done_yet_keeps_streak():
    log = [workout(7), workout(9), workout(11), workout(14)]
    assert calculate_streak(MON_WED_FRI, log, datetime(2026, 12, 16, 6, 0)) == 4


def test_unplanned_day_workouts_are_ignored():
    log = [workout(14), workout(15), workout(16)]  # Tue 15 is not planned
    assert calculate_streak(MON_WED_FRI, log, WED_16_EVENING) == 2


def test_two_planned_workouts_same_day_both_done():
    plan = {MON: [time(7, 0), time(18, 0)]}
    log = [workout(7), workout(7, 18), workout(14), workout(14, 18)]
    assert calculate_streak(plan, log, datetime(2026, 12, 14, 20, 0)) == 4


def test_two_planned_workouts_same_day_one_missed_breaks_streak():
    plan = {MON: [time(7, 0), time(18, 0)]}
    log = [workout(7), workout(7, 18), workout(14)]
    assert calculate_streak(plan, log, datetime(2026, 12, 15, 9, 0)) == 0


def test_extra_workouts_on_same_day_count_once_per_plan():
    log = [workout(14), workout(14, 12), workout(14, 18), workout(16)]
    assert calculate_streak(MON_WED_FRI, log, WED_16_EVENING) == 2


def test_future_workouts_are_ignored():
    log = [workout(14), workout(18)]  # Fri 18 is after now
    assert calculate_streak(MON_WED_FRI, log, datetime(2026, 12, 15, 9, 0)) == 1
