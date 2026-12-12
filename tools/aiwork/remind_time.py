"""Parse a human reminder time into a UTC ISO-8601 string. Stdlib only, no LLM.

Accepted (local time = America/New_York unless tz passed):
  in 2h | in 30m | in 3d | in 1w          relative
  today 5pm | tomorrow 9am | fri 3:30pm   day + optional time (default 09:00)
  noon | 15:00 | 9am                      time only (next occurrence)
  2026-10-25 | 2026-10-25 14:30           ISO (date only = 09:00); offset/Z honored
"""
import os
import re
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

LOCAL_TZ = ZoneInfo(os.environ.get("AIWORK_TZ") or "America/New_York")
FORMAT_HELP = ("Use: 'in 2h', 'tomorrow 9am', 'fri 3pm', 'today 17:30', or '2026-10-25 14:30'.")
_DAYS = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]
_REL = {"m": "minutes", "h": "hours", "d": "days", "w": "weeks"}


def _time_of_day(s):
    """'9am' | '3:30pm' | '15:00' | 'noon' -> (hour, minute) or None."""
    s = s.strip().lower()
    if s == "noon":
        return 12, 0
    m = re.fullmatch(r"(\d{1,2})(?::(\d{2}))?\s*(am|pm)?", s)
    if not m:
        return None
    h, mi, ap = int(m.group(1)), int(m.group(2) or 0), m.group(3)
    if ap:
        if not 1 <= h <= 12:
            return None
        h = h % 12 + (12 if ap == "pm" else 0)
    if h > 23 or mi > 59:
        return None
    return h, mi


def parse_when(text, now=None, tz=LOCAL_TZ):
    """Return UTC ISO string (same shape as store._now()). Raises ValueError on bad input."""
    now = (now or datetime.now(timezone.utc)).astimezone(tz)
    s = text.strip().lower()
    if not s:
        raise ValueError(FORMAT_HELP)

    m = re.fullmatch(r"(?:in\s+)?(\d+)\s*([mhdw])", s)
    if m:
        due = now + timedelta(**{_REL[m.group(2)]: int(m.group(1))})
        return due.astimezone(timezone.utc).isoformat()

    if re.match(r"\d{4}-\d{2}-\d{2}", s):
        try:
            d = datetime.fromisoformat(text.strip().replace("Z", "+00:00"))
        except ValueError:
            raise ValueError(FORMAT_HELP) from None
        if d.tzinfo is None:
            if len(s) == 10:
                d = d.replace(hour=9)
            d = d.replace(tzinfo=tz)
        return d.astimezone(timezone.utc).isoformat()

    day, _, rest = s.partition(" ")
    tod = None
    if day in ("today", "tomorrow") or day[:3] in _DAYS:
        tod = _time_of_day(rest) if rest else (9, 0)
    else:  # bare time, next occurrence
        tod = _time_of_day(s)
        day = "next"
    if tod is None:
        raise ValueError(FORMAT_HELP)
    cand = now.replace(hour=tod[0], minute=tod[1], second=0, microsecond=0)
    if day == "today":
        pass
    elif day == "tomorrow":
        cand += timedelta(days=1)
    elif day == "next":
        if cand <= now:
            cand += timedelta(days=1)
    else:  # weekday: today if still ahead, else next occurrence
        ahead = (_DAYS.index(day[:3]) - now.weekday()) % 7
        cand += timedelta(days=ahead)
        if cand <= now:
            cand += timedelta(days=7)
    # re-attach tz after date arithmetic so DST shifts keep wall-clock time
    cand = datetime(cand.year, cand.month, cand.day, cand.hour, cand.minute, tzinfo=tz)
    return cand.astimezone(timezone.utc).isoformat()
