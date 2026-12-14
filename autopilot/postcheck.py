"""End-of-run check (owner, 2026-11-26: "learn from problems like this, they should not repeat"). A Short is only done
when it is on YouTube, has its thumbnail, and its Reel is handled. Prints what's missing, or POSTCHECK OK.
  python -m autopilot postcheck 2026-11-26-a"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def check(sid):
    miss = []
    log = open(os.path.join(ROOT, "channel", "memory", "log.md"), encoding="utf-8").read().splitlines()
    line = next((l for l in log if l.startswith(sid + " |")), None)
    if not line:
        miss.append(f"no log.md line for {sid}")
    else:
        manual = "YT manual (owner)" in line   # Zapier used up: the owner uploads it himself (2026-12-03)
        if not manual and not re.search(r"youtube\.com/shorts/[\w-]{11}|youtu\.be/[\w-]{11}|watch\?v=[\w-]{11}", line):
            miss.append("no YouTube link in the log line: the video is not posted (see lessons.md, 11-24/11-26)")
        if not sid.endswith("-L") and " | IG " not in line:
            miss.append("no Instagram Reel in the log line (post it, or queue it for the YouTube time: ' | IG queued HH:MM IST')")
    led = json.load(open(os.path.join(ROOT, "channel", "zapier_ledger.json")))
    calls = led["calls"] if isinstance(led, dict) and "calls" in led else led
    kinds = {c.get("kind") for c in calls if c.get("ref") == sid}
    manual = bool(line) and "YT manual (owner)" in line
    if "upload" not in kinds and not manual:
        miss.append("no upload recorded in the Zapier ledger")
    if not manual and not kinds & {"thumb", "thumb_owner"}:
        miss.append("no thumbnail set yet: set it 10-15 min after the upload; every post needs one (lessons.md, 12-01)")
    return miss


def stale_reels(now=None):
    """Shorts whose Reel was queued for the YouTube time (owner 2026-12-14) but never posted, once that time is over 1 h
    past. The next run posts them first (late is better than never)."""
    import datetime as dt
    now = now or dt.datetime.now(dt.timezone(dt.timedelta(hours=5, minutes=30)))
    out = []
    for l in open(os.path.join(ROOT, "channel", "memory", "log.md"), encoding="utf-8").read().splitlines():
        m = re.search(r" \| IG queued (\d{1,2}):(\d{2})", l)
        if not m or "instagram.com" in l:
            continue
        sid = l.split(" |", 1)[0].strip()
        try:
            day = dt.date.fromisoformat(sid[:10])
        except ValueError:
            continue
        due = dt.datetime(day.year, day.month, day.day, int(m.group(1)), int(m.group(2)), tzinfo=now.tzinfo)
        if now - due > dt.timedelta(hours=1):
            out.append(sid)
    return out


def main(argv):
    if argv and argv[0] == "--stale-reels":
        st = stale_reels()
        print("STALE REELS: " + " ".join(st) if st else "STALE REELS: none")
        return 0
    sid = argv[0]
    miss = check(sid)
    if miss:
        print("POSTCHECK MISSING for " + sid + ":\n- " + "\n- ".join(miss))
        return 1
    print("POSTCHECK OK " + sid)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
