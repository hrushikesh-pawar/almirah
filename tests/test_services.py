from datetime import date, timedelta

from almirah.wardrobe.services import logging_streak

TODAY = date(2026, 12, 10)


def days_ago(*ns):
    return [TODAY - timedelta(days=n) for n in ns]


def test_no_logs_means_no_streak():
    assert logging_streak([], TODAY) == 0


def test_streak_counts_consecutive_days_including_today():
    assert logging_streak(days_ago(0, 1, 2), TODAY) == 3


def test_unlogged_today_does_not_break_streak_yet():
    assert logging_streak(days_ago(1, 2, 3), TODAY) == 3


def test_gap_ends_the_streak():
    assert logging_streak(days_ago(0, 1, 3, 4, 5), TODAY) == 2


def test_two_logs_on_one_day_count_once():
    assert logging_streak(days_ago(0, 0, 1), TODAY) == 2


def test_missed_yesterday_and_today_is_zero():
    assert logging_streak(days_ago(2, 3), TODAY) == 0
