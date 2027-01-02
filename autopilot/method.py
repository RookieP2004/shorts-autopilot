"""Left or right: which method makes today's video. Both grow from the same root (docs/idea-root.md).

  python3 -m autopilot.method                       today's choice, and where its steps are
  python3 -m autopilot.method plan 2027-01-05 3d    one day        (also: monday ... sunday, or default)
  python3 -m autopilot.method plan 2027-01-05 clear
  python3 -m autopilot.method steps 2d|3d [5]       the steps and sub-steps of a method (or of one step)
  python3 -m autopilot.method results               how each method performs, from the shared log and stats
The choice lives in channel/method.json. A day beats a weekday, a weekday beats the default."""
import datetime as dt
import json
import os
import re
import statistics
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CFG = os.path.join(ROOT, "channel", "method.json")
DAYS = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]
M = {"2d": {"name": "LEFT: 2D", "steps": "docs/method.md", "styles": "channel/atlas/ (python3 -m autopilot atlas)",
            "map": "docs/production-map.md", "ladder": "docs/keyword-ladder.md", "checks": "docs/graphics-checklist.md", "skill": "shorts-autopilot"},
     "3d": {"name": "RIGHT: 3D", "steps": "ved3d/docs/method-3d.md", "styles": "ved3d/atlas/ (python3 ved3d/engine/atlas3d.py)",
            "map": "ved3d/docs/production-map-3d.md", "ladder": "ved3d/docs/keyword-ladder-3d.md", "checks": "ved3d/docs/graphics-checklist-3d.md", "skill": "ved-3d-explainer"}}


def load():
    with open(CFG, encoding="utf8") as f:
        return json.load(f)


def choose(day=None, cfg=None):
    """-> ('2d'|'3d', why)"""
    c = cfg or load()
    day = day or (dt.datetime.now(dt.timezone.utc) + dt.timedelta(hours=5, minutes=30)).date()
    if day.isoformat() in c["days"]:
        return c["days"][day.isoformat()], "planned for this day"
    w = DAYS[day.weekday()]
    if w in c["weekdays"]:
        return c["weekdays"][w], f"every {w}"
    return c["default"], "the default"


def steps(m, only=None):
    t = open(os.path.join(ROOT, M[m]["steps"]), encoding="utf8").read()
    for n, title, body in re.findall(r"^## Step (\d+)\. (.*?)\n(.*?)(?=^## |\Z)", t, re.S | re.M):
        if only and n != str(only):
            continue
        print(f"\n{n}. {title}")
        for a in re.findall(r"^### (.+)$", body, re.M):
            print("   " + a)


def results():
    log = open(os.path.join(ROOT, "channel/memory/log.md"), encoding="utf8").read().splitlines()
    of = {}
    for ln in log:
        m = re.search(r"youtube\.com/(?:shorts/|watch\?v=)([\w-]{11})", ln)
        if m:
            of[m.group(1)] = "3d" if "method: 3d" in ln else "2d"
    print("videos logged:", {k: sum(v == k for v in of.values()) for k in M})
    p = os.path.join(ROOT, "stats/latest.json")
    if not os.path.exists(p):
        print("no stats/latest.json yet: the weekly review makes it")
        return
    g = {}
    for v in json.load(open(p, encoding="utf8"))["videos"]:
        g.setdefault(of.get(v["youtube_id"], "2d"), []).append(v.get("views") or 0)
    for k, v in g.items():
        print(f"{M[k]['name']}: {len(v)} videos, median {statistics.median(v):.0f} views")


def main(a):
    c = load()
    if not a:
        m, why = choose()
        print(f"METHOD {m}  ({M[m]['name']}, {why})\nroot    docs/idea-root.md  (the same for both)")
        for k in ("steps", "styles", "map", "ladder", "checks", "skill"):
            print(f"{k:8}{M[m][k]}")
        if m == "3d":
            print(f"post    {'yes, at the slot time' if c['post_3d'] else 'no: send it to the owner'}")
            from . import queue3d
            print("slot a  " + (queue3d.notice("a") or ": ".join(queue3d.due("a"))))
    elif a[0] == "plan":
        key, val = a[1].lower(), a[2].lower()
        if val not in ("2d", "3d", "clear"):
            sys.exit("choose 2d, 3d or clear")
        if key == "default":
            c["default"] = "2d" if val == "clear" else val
        else:
            box = c["weekdays"] if key in DAYS else c["days"]
            if key not in DAYS:
                dt.date.fromisoformat(key)
            box.pop(key, None) if val == "clear" else box.__setitem__(key, val)
        json.dump(c, open(CFG, "w", encoding="utf8"), indent=1)
        print("saved", key, val)
    elif a[0] == "steps":
        steps(a[1], a[2] if len(a) > 2 else None)
    elif a[0] == "results":
        results()


if __name__ == "__main__":
    main(sys.argv[1:])
