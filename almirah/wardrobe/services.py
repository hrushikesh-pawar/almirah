"""Pure functions with no database or request access, so they are trivial to unit-test."""

from collections.abc import Iterable
from datetime import date, timedelta


def logging_streak(logged_dates: Iterable[date], today: date) -> int:
    """Consecutive days with at least one outfit logged, ending today.

    If today isn't logged yet the streak still counts up to yesterday, so the
    morning before you log doesn't show a broken streak.
    """
    days = set(logged_dates)
    day = today if today in days else today - timedelta(days=1)
    streak = 0
    while day in days:
        streak += 1
        day -= timedelta(days=1)
    return streak
