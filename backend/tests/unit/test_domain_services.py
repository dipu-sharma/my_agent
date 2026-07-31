import unittest
from datetime import datetime, timezone
from src.domain.models import TimeWindow, DelayRule
from src.domain.services import is_within_time_window, calculate_scheduled_dispatch_time

class TestDomainServices(unittest.TestCase):

    def test_is_within_time_window_always_allowed_when_empty(self):
        now = datetime.now(timezone.utc)
        self.assertTrue(is_within_time_window(now, []))

    def test_is_within_time_window_allowed(self):
        # Wednesday 10:00 AM UTC
        wednesday_dt = datetime(2026, 7, 29, 10, 0, 0, tzinfo=timezone.utc)
        time_window = TimeWindow(
            start_time="09:00",
            end_time="17:00",
            days_of_week=[0, 1, 2, 3, 4],  # Mon-Fri
            timezone="UTC"
        )
        self.assertTrue(is_within_time_window(wednesday_dt, [time_window]))

    def test_is_within_time_window_outside_hours(self):
        # Wednesday 8:00 PM (20:00) UTC
        wednesday_night = datetime(2026, 7, 29, 20, 0, 0, tzinfo=timezone.utc)
        time_window = TimeWindow(
            start_time="09:00",
            end_time="17:00",
            days_of_week=[0, 1, 2, 3, 4],
            timezone="UTC"
        )
        self.assertFalse(is_within_time_window(wednesday_night, [time_window]))

    def test_calculate_scheduled_dispatch_time_with_jitter(self):
        delay_rule = DelayRule(min_delay_seconds=60, max_delay_seconds=120, apply_random_jitter=True)
        received_at = datetime(2026, 7, 29, 10, 0, 0, tzinfo=timezone.utc)
        dispatch_dt = calculate_scheduled_dispatch_time(received_at, delay_rule)

        diff_seconds = (dispatch_dt - received_at).total_seconds()
        self.assertTrue(60 <= diff_seconds <= 120)

if __name__ == "__main__":
    unittest.main()
