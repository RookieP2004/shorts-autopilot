"""Make-up check for a daily Short whose run died (owner 2026-12-20: "why no video uploaded yesterday?").

Slot a writes channel/runs/<id>.started right after cloning. A later bonus run (slot b at 16:36, slot c at 21:06) calls
`python -m autopilot makeup`: if today's slot-a Short has no log line and its run never started, or started over
MAX_HOURS ago, it prints `MAKEUP <id>` and the bonus run makes that Short instead of a bonus one. Otherwise `MAKEUP none`.
"""
import datetime as dt
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IST = dt.timezone(dt.timedelta(hours=5, minutes=30))
MAX_HOURS = 3.0


def marker(sid):
    return os.path.join(ROOT, "channel", "runs", f"{sid}.started")


def logged(sid):
    p = os.path.join(ROOT, "channel", "memory", "log.md")
    return any(l.startswith(sid + " |") for l in open(p, encoding="utf-8").read().splitlines())


def check(now=None):
    now = now or dt.datetime.now(IST)
    sid = now.strftime("%Y-%m-%d") + "-a"
    if logged(sid):
        return None, f"{sid} is logged"
    m = marker(sid)
    if not os.path.exists(m):
        return sid, f"no log line and the slot-a run never started (no {os.path.relpath(m, ROOT)})"
    try:
        started = dt.datetime.fromisoformat(open(m).read().strip())
    except ValueError:
        started = dt.datetime.fromtimestamp(os.path.getmtime(m), IST)
    age = (now - started).total_seconds() / 3600
    if age > MAX_HOURS:
        return sid, f"no log line and the slot-a run started {age:.1f} h ago (it died)"
    return None, f"slot-a run started {age:.1f} h ago and may still be working"


def start(sid, now=None):
    now = now or dt.datetime.now(IST)
    os.makedirs(os.path.dirname(marker(sid)), exist_ok=True)
    open(marker(sid), "w").write(now.isoformat(timespec="seconds") + "\n")
    print(f"started {sid}")


def main(argv):
    if argv and argv[0] == "--start":
        start(argv[1])
        return 0
    sid, why = check()
    print(why)
    print(f"MAKEUP {sid}" if sid else "MAKEUP none")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
