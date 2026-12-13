"""Calculate the current streak of consecutive planned workouts completed.

A plan maps a weekday (0 = Monday ... 6 = Sunday) to a list of workout times.
The log is a list of datetimes when the user completed a workout.
"""

from collections import Counter
from datetime import timedelta


def count_workouts_per_day(completed):
    """Return how many workouts were logged on each date."""
    return Counter(workout.date() for workout in completed)


def planned_sessions_on(plan, day):
    """Return how many workouts the plan schedules on the given date."""
    return len(plan.get(day.weekday(), []))


def calculate_streak(plan, completed, now):
    """Count consecutive planned workouts completed, going back from now.

    Today's unfinished workouts do not break the streak, since the day is not over.
    Workouts on unplanned days, and extra workouts beyond the plan, are ignored.
    """
    if not plan:
        return 0
    done_per_day = count_workouts_per_day(completed)
    today = now.date()
    streak = min(done_per_day[today], planned_sessions_on(plan, today))
    day = today - timedelta(days=1)
    while True:
        planned = planned_sessions_on(plan, day)
        if done_per_day[day] < planned:
            return streak
        streak += planned
        day -= timedelta(days=1)
