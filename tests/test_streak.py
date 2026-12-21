from datetime import date, datetime, time

import pytest

from streak_engine.streak import (
    calculate_streak,
    count_workouts_per_day,
    longest_streak,
    planned_sessions_on,
)

MON, WED, FRI, SAT, SUN = 0, 2, 4, 5, 6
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
    log = [workout(4), workout(11), workout(14), workout(16)]  # skipped Mon 7, Wed 9
    assert calculate_streak(MON_WED_FRI, log, WED_16_EVENING) == 3


def test_most_recent_past_day_skipped_gives_zero():
    log = [workout(7), workout(9), workout(11)]  # skipped Mon 14, Wed 16
    now = datetime(2026, 12, 17, 12, 0)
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
    plan = {MON: [time(7, 0), time(18, 0)], WED: [time(7, 0)]}
    log = [workout(7), workout(7, 18), workout(9), workout(14)]  # skipped Wed 16
    assert calculate_streak(plan, log, datetime(2026, 12, 17, 9, 0)) == 0


def test_extra_workouts_on_same_day_count_once_per_plan():
    log = [workout(14), workout(14, 12), workout(14, 18), workout(16)]
    assert calculate_streak(MON_WED_FRI, log, WED_16_EVENING) == 2


def test_future_workouts_are_ignored():
    log = [workout(14), workout(18)]  # Fri 18 is after now
    assert calculate_streak(MON_WED_FRI, log, datetime(2026, 12, 15, 9, 0)) == 1


def test_one_missed_day_in_a_week_is_forgiven():
    log = [workout(7), workout(11), workout(14), workout(16)]  # skipped Wed 9
    assert calculate_streak(MON_WED_FRI, log, WED_16_EVENING) == 4


def test_grace_day_resets_in_a_new_week():
    log = [workout(7), workout(9), workout(16)]  # skipped Fri 11, Mon 14
    assert calculate_streak(MON_WED_FRI, log, WED_16_EVENING) == 3


def test_second_miss_in_week_resets_from_that_day():
    # Mon 7 is forgiven, Fri 11 breaks, so Wed 9 is lost too.
    log = [workout(4), workout(9), workout(14), workout(16)]
    assert calculate_streak(MON_WED_FRI, log, WED_16_EVENING) == 2


def test_partly_missed_day_uses_grace_and_keeps_done_workouts():
    plan = {MON: [time(7, 0), time(18, 0)]}
    log = [workout(7), workout(7, 18), workout(14)]
    assert calculate_streak(plan, log, datetime(2026, 12, 15, 9, 0)) == 3


def test_plan_with_only_empty_days_gives_zero_streak():
    assert calculate_streak({MON: []}, [workout(14)], WED_16_EVENING) == 0


def test_saturday_and_sunday_misses_are_in_different_weeks():
    plan = {SAT: [time(7, 0)], SUN: [time(7, 0)]}
    log = [workout(5), workout(6)]  # skipped Sat 12, Sun 13
    assert calculate_streak(plan, log, datetime(2026, 12, 14, 9, 0)) == 2


def test_sunday_and_saturday_misses_are_in_the_same_week():
    plan = {SAT: [time(7, 0)], SUN: [time(7, 0)]}
    log = [workout(5)]  # skipped Sun 6, Sat 12
    assert calculate_streak(plan, log, datetime(2026, 12, 13, 9, 0)) == 0


def test_missed_first_day_uses_the_grace_day():
    log = [workout(9)]  # joined Mon 7 and skipped it, then skipped Fri 11
    now = datetime(2026, 12, 12, 12, 0)
    assert calculate_streak(MON_WED_FRI, log, now, start_date=date(2026, 12, 7)) == 0


def test_one_missed_first_day_is_forgiven():
    log = [workout(9), workout(11)]  # joined Mon 7 and skipped it
    now = datetime(2026, 12, 12, 12, 0)
    assert calculate_streak(MON_WED_FRI, log, now, start_date=date(2026, 12, 7)) == 2


def test_workouts_before_start_date_are_ignored():
    log = [workout(4), workout(7)]
    now = datetime(2026, 12, 8, 9, 0)
    assert calculate_streak(MON_WED_FRI, log, now, start_date=date(2026, 12, 7)) == 1


def test_start_date_after_today_gives_zero_streak():
    start = date(2026, 12, 18)
    log = [workout(16)]
    assert calculate_streak(MON_WED_FRI, log, WED_16_EVENING, start_date=start) == 0


@pytest.mark.parametrize("bad", [datetime(2026, 12, 7, 9, 0), "2026-12-07", 20261207, True])
def test_start_date_must_be_a_date(bad):
    with pytest.raises(TypeError, match="start_date"):
        calculate_streak(MON_WED_FRI, [], WED_16_EVENING, start_date=bad)


def test_start_date_none_is_allowed():
    assert calculate_streak(MON_WED_FRI, [workout(16)], WED_16_EVENING, start_date=None) == 1


def test_start_date_today_counts_only_todays_workout():
    start = date(2026, 12, 16)
    log = [workout(14), workout(16)]  # Mon 14 is before the start and ignored
    assert calculate_streak(MON_WED_FRI, log, WED_16_EVENING, start_date=start) == 1
    assert calculate_streak(MON_WED_FRI, [], WED_16_EVENING, start_date=start) == 0


def test_start_date_before_first_workout_counts_the_missed_days():
    log = [workout(9)]  # skipped Mon 7 (grace), did Wed 9, skipped Fri 11 (reset)
    now = datetime(2026, 12, 12, 12, 0)
    assert calculate_streak(MON_WED_FRI, log, now, start_date=date(2026, 12, 7)) == 0
    assert calculate_streak(MON_WED_FRI, log, now) == 1  # without it Mon 7 is never seen


def test_mid_week_start_date_ignores_earlier_days():
    log = [workout(9), workout(11)]  # Wed 9 is before the Thu 10 start
    now = datetime(2026, 12, 12, 12, 0)
    assert calculate_streak(MON_WED_FRI, log, now, start_date=date(2026, 12, 10)) == 1


def test_empty_plan_with_start_date_gives_zero_streak():
    now = datetime(2026, 12, 12, 12, 0)
    assert calculate_streak({}, [], now, start_date=date(2026, 12, 7)) == 0
    assert calculate_streak({}, [workout(9)], now, start_date=date(2026, 12, 7)) == 0


def test_longest_streak_empty_log_gives_zero():
    assert longest_streak(MON_WED_FRI, [], WED_16_EVENING) == 0


def test_longest_streak_empty_plan_gives_zero():
    assert longest_streak({}, [workout(14), workout(16)], WED_16_EVENING) == 0
    assert longest_streak({MON: []}, [workout(14)], WED_16_EVENING) == 0


def test_longest_streak_matches_current_streak_when_unbroken():
    log = [workout(7), workout(9), workout(11), workout(14), workout(16)]
    assert longest_streak(MON_WED_FRI, log, WED_16_EVENING) == 5


def test_longest_streak_keeps_earlier_longer_streak():
    # Mon 7, Wed 9, Fri 11 done, then skipped Mon 14 (grace) and Wed 16 (reset).
    log = [workout(7), workout(9), workout(11), workout(18)]
    now = datetime(2026, 12, 18, 20, 0)
    assert calculate_streak(MON_WED_FRI, log, now) == 1
    assert longest_streak(MON_WED_FRI, log, now) == 3


def test_longest_streak_second_miss_in_week_resets():
    # Week of Sun 6: Mon 7 done, Wed 9 missed (grace), Fri 11 missed (reset).
    # Week of Sun 13: Mon 14 and Wed 16 done.
    log = [workout(7), workout(14), workout(16)]
    assert longest_streak(MON_WED_FRI, log, WED_16_EVENING) == 2


def test_longest_streak_one_miss_in_week_is_forgiven():
    log = [workout(7), workout(11), workout(14), workout(16)]  # skipped Wed 9
    assert longest_streak(MON_WED_FRI, log, WED_16_EVENING) == 4


def test_longest_streak_today_not_done_yet_keeps_streak():
    log = [workout(7), workout(9), workout(11), workout(14)]
    assert longest_streak(MON_WED_FRI, log, datetime(2026, 12, 16, 6, 0)) == 4


def test_longest_streak_ignores_unplanned_and_extra_workouts():
    # Tue 15 is not planned, and the second workout on Mon 14 is extra.
    log = [workout(14), workout(14, 18), workout(15), workout(16)]
    assert longest_streak(MON_WED_FRI, log, WED_16_EVENING) == 2


def test_longest_streak_ignores_future_workouts():
    log = [workout(14), workout(16), workout(18)]  # Fri 18 is after now
    assert longest_streak(MON_WED_FRI, log, WED_16_EVENING) == 2
    assert longest_streak(MON_WED_FRI, [workout(18)], WED_16_EVENING) == 0


def test_longest_streak_two_planned_workouts_same_day():
    plan = {MON: [time(7, 0), time(18, 0)], WED: [time(7, 0)]}
    log = [workout(7), workout(7, 18), workout(9)]  # Mon 14 missed (grace), Wed 16 missed
    assert longest_streak(plan, log, datetime(2026, 12, 17, 9, 0)) == 3


@pytest.mark.parametrize("bad", [date(2026, 12, 16), "2026-12-16", None])
def test_longest_streak_now_must_be_a_datetime(bad):
    with pytest.raises(TypeError, match="now"):
        longest_streak(MON_WED_FRI, [workout(14)], bad)
