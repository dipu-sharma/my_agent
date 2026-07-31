import random
from datetime import datetime, time, timedelta, timezone
import pytz
from typing import List, Optional
from src.domain.models import TimeWindow, DelayRule

def is_within_time_window(target_dt: datetime, time_windows: List[TimeWindow]) -> bool:
    """Checks whether the given target datetime falls within any allowed time window."""
    if not time_windows:
        return True  # If no policy time window is specified, default to allowed anytime

    for tw in time_windows:
        try:
            tz = pytz.timezone(tw.timezone)
        except Exception:
            tz = pytz.UTC

        local_dt = target_dt.astimezone(tz)
        current_day = local_dt.weekday()  # Monday=0, Sunday=6

        if current_day not in tw.days_of_week:
            continue

        start_h, start_m = map(int, tw.start_time.split(":"))
        end_h, end_m = map(int, tw.end_time.split(":"))

        start_t = time(start_h, start_m)
        end_t = time(end_h, end_m)
        current_t = local_dt.time()

        if start_t <= end_t:
            if start_t <= current_t <= end_t:
                return True
        else:  # Overnight window (e.g. 22:00 to 06:00)
            if current_t >= start_t or current_t <= end_t:
                return True

    return False

def calculate_scheduled_dispatch_time(
    received_at: datetime,
    delay_rule: DelayRule,
    allowed_time_windows: Optional[List[TimeWindow]] = None
) -> datetime:
    """Calculates the scheduled dispatch datetime based on delay rules and time window policy."""
    delay = delay_rule.min_delay_seconds
    if delay_rule.apply_random_jitter and delay_rule.max_delay_seconds > delay_rule.min_delay_seconds:
        delay = random.randint(delay_rule.min_delay_seconds, delay_rule.max_delay_seconds)

    scheduled_dt = received_at + timedelta(seconds=delay)

    windows = allowed_time_windows or []
    # If the scheduled time falls outside the allowed time window, adjust to the next allowed window
    if not is_within_time_window(scheduled_dt, windows):
        # Move forward by 30-minute intervals until within window
        for _ in range(48 * 7):  # Max 7 days check
            scheduled_dt += timedelta(minutes=30)
            if is_within_time_window(scheduled_dt, windows):
                break

    return scheduled_dt
