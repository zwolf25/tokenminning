"""Plain-assert check for remind_time.parse_when. Run: .venv/bin/python test_remind_time.py"""
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

from remind_time import parse_when

NY = ZoneInfo("America/New_York")
# Wed 2026-10-07 10:00 local (EDT, UTC-4)
NOW = datetime(2026, 10, 7, 10, 0, tzinfo=NY).astimezone(timezone.utc)


def at(s):
    return datetime.fromisoformat(parse_when(s, NOW)).astimezone(NY).strftime("%Y-%m-%d %H:%M")


assert at("in 2h") == "2026-10-07 12:00"
assert at("30m") == "2026-10-07 10:30"
assert at("in 3d") == "2026-10-10 10:00"
assert at("today 5pm") == "2026-10-07 17:00"
assert at("tomorrow") == "2026-10-08 09:00"            # day only = 09:00
assert at("tomorrow 9am") == "2026-10-08 09:00"
assert at("fri 3:30pm") == "2026-10-09 15:30"
assert at("wed 9am") == "2026-10-14 09:00"             # same weekday, time passed -> next week
assert at("wed 5pm") == "2026-10-07 17:00"             # same weekday, still ahead -> today
assert at("noon") == "2026-10-07 12:00"
assert at("9am") == "2026-10-08 09:00"                 # bare time already past -> tomorrow
assert at("2026-10-25") == "2026-10-25 09:00"
assert at("2026-10-25 14:30") == "2026-10-25 14:30"
assert parse_when("2026-10-25T14:30:00Z", NOW).startswith("2026-10-25T14:30:00")  # offset honored
# DST: 2026-11-01 01:30 local is before fall-back; 'in 1d' keeps absolute 24h, dates keep wall clock
assert at("2026-11-02 09:00") == "2026-11-02 09:00"
assert parse_when("in 2h", NOW).endswith("+00:00")
for bad in ("", "garbage", "tomorrow 25pm", "13pm", "someday", "2026-13-40"):
    try:
        parse_when(bad, NOW)
        raise SystemExit(f"expected ValueError for {bad!r}")
    except ValueError:
        pass
print("ok")
