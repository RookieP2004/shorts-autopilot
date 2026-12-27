"""Make-up check for a daily Short whose run died (owner 2026-12-20: "why no video uploaded yesterday?").

Slot a writes channel/runs/<id>.started right after cloning. A later bonus run (slot b at 16:36, slot c at 21:06) calls
`python -m autopilot makeup`: if today's slot-a Short has no log line and its run never started, or started over
MAX_HOURS ago (log.md is read from GitHub too, so a run still working is never doubled; run the check again
right before the upload), it prints `MAKEUP <id>` and the bonus run makes that Short instead of a bonus one. Otherwise `MAKEUP none`.
"""
import datetime as dt
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IST = dt.timezone(dt.timedelta(hours=5, minutes=30))
MAX_HOURS = 6.0      # lesson 2026-12-27: a live slot-a run took ~4 h; 3 h made a duplicate Short


def marker(sid):
    return os.path.join(ROOT, "channel", "runs", f"{sid}.started")


def _remote_log():
    """log.md as it is on GitHub right now (a slot-a run still working pushes there, not into this clone)."""
    import subprocess
    try:
        subprocess.run(["git", "-C", ROOT, "fetch", "-q", "origin", "main"], timeout=60, capture_output=True)
        r = subprocess.run(["git", "-C", ROOT, "show", "origin/main:channel/memory/log.md"], capture_output=True,
                           text=True, timeout=30)
        return r.stdout if r.returncode == 0 else ""
    except Exception:
        return ""


def logged(sid):
    p = os.path.join(ROOT, "channel", "memory", "log.md")
    text = open(p, encoding="utf-8").read() + "\n" + _remote_log()
    return any(l.startswith(sid + " |") for l in text.splitlines())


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
