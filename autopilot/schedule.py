"""Today's posting time (owner, 2026-12-09: "you used to upload daily on different times according to the audience data").

The run uploads as soon as the Short passes the gate and the visual check, as **private with publish_at** = today's slot
time, so YouTube makes it public at the right moment however long the render took (nothing waits inside the run).
Times come from channel/style.json "schedule" (the owner's 2026-11-27 viewer heatmap: peak 18:00-23:59 IST every day,
brightest Sat 19-22, strong Sun evening and Sun/Mon 00:00-01:00, Tue 17:00 also busy; 56.6% of views from the US).

`python -m autopilot schedule [--date YYYY-MM-DD] [--slot a|b|c]` prints the target in IST, the publish_at value for
Zapier and what to do when the target is already close or past.
"""
import datetime as dt
import json
import os

IST = dt.timezone(dt.timedelta(hours=5, minutes=30))
DAYS = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]
DEFAULT = {"slot_a": {"mon": "19:30", "tue": "17:45", "wed": "20:30", "thu": "18:30", "fri": "21:15", "sat": "19:45",
                      "sun": "20:00"},
           "offset_min": {"a": 0, "b": 180, "c": 300}, "min_lead_min": 20}


def settings():
    p = os.path.join(os.path.dirname(__file__), "..", "channel", "style.json")
    try:
        return {**DEFAULT, **json.load(open(p)).get("schedule", {})}
    except (OSError, ValueError):
        return DEFAULT


def target(day=None, slot="a", now=None):
    s = settings()
    now = now or dt.datetime.now(IST)
    day = day or now.astimezone(IST).date()
    hh, mm = map(int, s["slot_a"][DAYS[day.weekday()]].split(":"))
    t = dt.datetime.combine(day, dt.time(hh, mm), IST) + dt.timedelta(minutes=s["offset_min"].get(slot, 0))
    return t, now


def report(date=None, slot="a"):
    day = dt.date.fromisoformat(date) if date else None
    t, now = target(day, slot)
    lead = (t - now).total_seconds() / 60
    s = settings()
    utc = t.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    if lead >= s["min_lead_min"]:
        how = (f"SCHEDULE: upload now with privacy_status \"private\" and publish_at \"{utc}\" (goes public "
               f"{t:%a %d %b %H:%M} IST = {t.astimezone(dt.timezone(dt.timedelta(hours=-5))):%H:%M} ET)")
    else:
        how = (f"NOW: the {t:%H:%M} IST slot is {'past' if lead < 0 else 'too close'}; upload public right away")
    return f"slot {slot}: {t:%Y-%m-%d %H:%M} IST\n{how}"
