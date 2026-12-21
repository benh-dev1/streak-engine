"""Calculate the current streak of consecutive planned workouts completed.

A plan maps a weekday (0 = Monday ... 6 = Sunday) to a list of workout times.
The log is a list of datetimes when the user completed a workout.
"""

from collections import Counter
from datetime import date, datetime, timedelta


def count_workouts_per_day(completed):
    """Return how many workouts were logged on each date."""
    return Counter(workout.date() for workout in completed)


def planned_sessions_on(plan, day):
    """Return how many workouts the plan schedules on the given date."""
    return len(plan.get(day.weekday(), []))


def calculate_streak(plan, completed, now, start_date=None):
    """Count planned workouts completed in the current streak.

    Each Sunday-Saturday week has one grace day: the first day with a missed
    workout is forgiven, the second one resets the streak.
    Today's unfinished workouts do not break the streak, since the day is not over.
    Tracking starts at start_date, or at the first logged workout without one.
    Raises TypeError if start_date is not a date (a datetime is rejected too).
    Workouts on unplanned days, and extra workouts beyond the plan, are ignored.
    """
    # datetime is a subclass of date, so it needs its own check.
    if start_date is not None and (
        isinstance(start_date, datetime) or not isinstance(start_date, date)
    ):
        raise TypeError(f"start_date must be a date or None, got {type(start_date).__name__}")
    done_per_day = count_workouts_per_day(completed)
    today = now.date()
    day = start_date or min(done_per_day, default=today)
    if day > today:
        return 0
    streak = 0
    graced_week = None
    while day < today:
        planned = planned_sessions_on(plan, day)
        # ISO weeks start on Monday, so shift a day to start them on Sunday.
        week = (day + timedelta(days=1)).isocalendar()[:2]
        if done_per_day[day] >= planned:
            streak += planned
        elif week != graced_week:
            graced_week = week
            streak += done_per_day[day]
        else:
            streak = 0
        day += timedelta(days=1)
    return streak + min(done_per_day[today], planned_sessions_on(plan, today))


def longest_streak(plan, completed, now):
    """Return the highest streak reached between the first logged workout and now.

    Uses calculate_streak's rules by checking the streak as it stood on each
    day from the first logged workout up to today, and keeping the highest.
    Raises TypeError if now is not a datetime.
    """
    if not isinstance(now, datetime):
        raise TypeError(f"now must be a datetime, got {type(now).__name__}")
    if not completed:
        return 0
    days_tracked = (now.date() - min(count_workouts_per_day(completed))).days
    checkpoints = (now - timedelta(days=back) for back in range(days_tracked + 1))
    return max((calculate_streak(plan, completed, day) for day in checkpoints), default=0)
