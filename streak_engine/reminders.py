"""Calculate the next reminder times for a workout plan.

A plan maps a weekday (0 = Monday ... 6 = Sunday) to a list of workout times.
Each workout gets one reminder, a set number of minutes before it starts.
"""

from datetime import datetime, timedelta


def reminders_on(plan, day, minutes_before):
    """Return the sorted reminder times for the workouts planned on a date."""
    workout_times = sorted(set(plan.get(day.weekday(), [])))
    lead = timedelta(minutes=minutes_before)
    return [datetime.combine(day, workout) - lead for workout in workout_times]


def check_weekdays(plan):
    """Raise ValueError if any plan key is not a weekday from 0 to 6."""
    for day in plan:
        if day not in range(7):
            raise ValueError(f"Plan weekday must be 0-6, got {day!r}")


def next_reminders(plan, now, count=3, minutes_before=30):
    """Return the next `count` reminder times strictly after now."""
    check_weekdays(plan)
    if not any(plan.values()):
        return []
    upcoming = []
    day = now.date()
    while len(upcoming) < count:
        upcoming += [r for r in reminders_on(plan, day, minutes_before) if r > now]
        day += timedelta(days=1)
    return upcoming[:count]
