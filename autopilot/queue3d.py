"""The 3D night queue (owner, 2027-01-02): a 3D film renders on the owner's own PC, so it is prepared in the cloud the day before, the
owner is asked, it renders only after his yes (mostly while he sleeps), and the normal slot posts it at the normal time the next day.

  python3 -m autopilot.queue3d tomorrow [--date D]      what the evening run makes for the day after D (default: today)
  python3 -m autopilot.queue3d add <film> --kind ved|pilot|episode --for DAY [--series S --n N]
  python3 -m autopilot.queue3d prepared <film>          steps 1-4 and the stills are done; now ask him
  python3 -m autopilot.queue3d permit <film> --words "his own words"     only after he said yes in the chat
  python3 -m autopilot.queue3d ready <film>             rendered, edited, checked, pushed to the media3d branch
  python3 -m autopilot.queue3d due a|b [--date D]       DELIVER <film> | WAIT ... | NONE     (slots a and b ask this first)
  python3 -m autopilot.queue3d deliver <film> <slot id> brings the finished film into jobs/<slot id>/ for step 9
  python3 -m autopilot.queue3d posted <film> | drop <film> | status
States: new -> prepared -> permitted -> ready -> posted. Nothing may touch the owner's PC before `permitted`."""
import argparse
import datetime as dt
import json
import os
import shutil
import urllib.request

from . import method, story

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
Q = os.path.join(ROOT, "channel", "queue_3d.json")
IST = dt.timezone(dt.timedelta(hours=5, minutes=30))
MEDIA = "https://raw.githubusercontent.com/RookieP2004/shorts-autopilot/media3d/"
OPEN = ("new", "prepared", "permitted", "ready")


def load():
    return json.load(open(Q, encoding="utf8")) if os.path.exists(Q) else []


def save(q):
    json.dump(q, open(Q, "w", encoding="utf8"), indent=1, ensure_ascii=False)


def find(q, film):
    for f in q:
        if f["film"] == film:
            return f
    raise SystemExit(f"no 3D film {film} in the queue")


def waiting(q, kind, series=None, n=None):
    return next((f for f in q if f["kind"] == kind and f["state"] in OPEN and (series is None or f.get("series") == series)
                 and (n is None or f.get("n") == n)), None)


def _today():
    return dt.datetime.now(IST).date()


def tomorrow(day=None):
    """-> [(action, kind, detail)]: MAKE a film, or go on with one that is waiting (ASK / FINISH)."""
    t, q, out = (day or _today()) + dt.timedelta(days=1), load(), []
    want = []
    if method.choose(t)[0] == "3d":
        want.append(("ved", None, None, f"Ved explainer for {t}"))
    db = story.series_db()
    s = next((x for x in db["series"] if x["id"] == db.get("running")), None) or next(
        (x for x in db["series"] if x["status"] == "pilot" and x.get("qualified")), None)
    if s:
        n = len(s["episodes"]) + 1
        if waiting(q, "episode", s["id"], n) and waiting(q, "episode", s["id"], n)["state"] == "ready":
            n += 1                                             # today's episode is finished and goes out this evening
        if s.get("dim") == "3d" and n <= s["planned"]:
            want.append(("episode", s["id"], n, f"{s['id']} episode {n} of {s['planned']} for {t}"))
    elif t >= story.NEW_FROM and t.weekday() == 3:
        want.append(("pilot", None, None, f"3D story pilot for {t}; it goes out only if Wednesday's 2D pilot is dropped, else it is kept"))
    for kind, sid, n, text in want:
        f = waiting(q, kind, sid, n)
        if not f:
            out.append(("MAKE", kind, text))
        elif f["state"] == "ready":
            out.append(("READY", kind, f"{f['film']}: nothing to do, the slot posts it"))
        else:
            out.append(({"new": "FINISH PREPARING", "prepared": "ASK HIM", "permitted": "FINISH RENDERING"}[f["state"]], kind, f"{f['film']} ({text})"))
    return out


def due(slot, day=None):
    """What a daily slot does about 3D today. -> (word, film or reason)"""
    d, q = day or _today(), load()
    if slot == "a":
        m, why = method.choose(d)
        if m != "3d":
            return "NONE", f"2D today ({why})"
        f = waiting(q, "ved")
        if f and f["state"] == "ready":
            return "DELIVER", f["film"]
        return "NONE", "3D was planned but no film is rendered (he did not free the PC, or it is not finished): make today's Short in 2D as usual"
    k, text = story.today(d)
    if k not in ("PILOT3D", "EPISODE3D", "START3D"):
        return "NONE", f"{k}: {text}"
    f = waiting(q, "pilot") if k == "PILOT3D" else waiting(q, "episode", *story.next_episode())
    if f and f["state"] == "ready":
        return "DELIVER", f["film"]
    return "WAIT", f"{text}: not rendered yet, so no story film today. It goes out the day after he lets it render"


def notice(slot):
    w, x = due(slot)
    if w == "DELIVER":
        return (f"3D FILM READY: {x}. Do NOT make another video for slot {slot}. Run `python3 -m autopilot.queue3d deliver {x} <slot id>` "
                "and go straight to docs/method.md step 9 (upload, thumbnail, Reel, log with `| method: 3d`), then `queue3d posted`.")
    return ""


def deliver(film, slot_id):
    q = load()
    f = find(q, film)
    if f["state"] != "ready":
        raise SystemExit(f"{film} is {f['state']}, not ready")
    src, dst = os.path.join(ROOT, "jobs", film), os.path.join(ROOT, "jobs", slot_id)
    if os.path.exists(os.path.join(dst, "job.json")):
        raise SystemExit(f"jobs/{slot_id} already exists: this slot has a video")
    os.makedirs(os.path.join(dst, "out"), exist_ok=True)
    job = json.load(open(os.path.join(src, "job.json"), encoding="utf8"))
    job["id"] = slot_id
    job.setdefault("meta", {}).update(method="3d", film=film)
    for name, out in ((film + ".mp4", "final.mp4"), (film + "-thumb.jpg", "thumbnail.jpg")):
        with urllib.request.urlopen(MEDIA + name) as r, open(os.path.join(dst, "out", out), "wb") as w:
            shutil.copyfileobj(r, w)
    json.dump(job, open(os.path.join(dst, "job.json"), "w", encoding="utf8"), indent=1, ensure_ascii=False)
    if f["kind"] == "pilot":
        s = json.load(open(os.path.join(src, "story.json"), encoding="utf8"))
        print("series", story.add_pilot(slot_id, s["title"], s["logline"], s["styles"], s["planned"], s.get("narrator"), s.get("cast"), dim="3d"))
    elif f["kind"] == "episode":
        story.add_episode(f["series"], slot_id)
    print(f"jobs/{slot_id}/ has job.json, out/final.mp4 and out/thumbnail.jpg")


def main(argv=None):
    ap = argparse.ArgumentParser(prog="autopilot.queue3d")
    sub = ap.add_subparsers(dest="cmd", required=True)
    t = sub.add_parser("tomorrow"); t.add_argument("--date")
    a = sub.add_parser("add"); a.add_argument("film"); a.add_argument("--kind", choices=["ved", "pilot", "episode"], required=True)
    a.add_argument("--for", dest="day", required=True); a.add_argument("--series"); a.add_argument("--n", type=int)
    for c in ("prepared", "ready", "posted", "drop"):
        sub.add_parser(c).add_argument("film")
    p = sub.add_parser("permit"); p.add_argument("film"); p.add_argument("--words", required=True)
    u = sub.add_parser("due"); u.add_argument("slot", choices=["a", "b"]); u.add_argument("--date")
    d = sub.add_parser("deliver"); d.add_argument("film"); d.add_argument("slot_id")
    sub.add_parser("status")
    x = ap.parse_args(argv)
    day = dt.date.fromisoformat(x.date) if getattr(x, "date", None) else None
    if x.cmd == "tomorrow":
        r = tomorrow(day)
        print("\n".join(f"{i}: {k}: {s}" for i, k, s in r) or "NOTHING 3D FOR TOMORROW: stop quietly")
    elif x.cmd == "due":
        print(*due(x.slot, day), sep=": ")
    elif x.cmd == "deliver":
        deliver(x.film, x.slot_id)
    elif x.cmd == "status":
        for f in load():
            print(f"{f['film']:28}{f['kind']:9}{f['state']:11}for {f['day']}")
    else:
        q = load()
        if x.cmd == "add":
            if any(f["film"] == x.film for f in q):
                raise SystemExit("already in the queue")
            if x.kind == "episode" and not (x.series and x.n):
                raise SystemExit("an episode needs --series and --n")
            q.append({"film": x.film, "kind": x.kind, "day": x.day, "state": "new", **({"series": x.series, "n": x.n} if x.series else {})})
        else:
            f = find(q, x.film)
            need = {"prepared": ("new",), "permit": ("prepared", "permitted"), "ready": ("permitted",), "posted": ("ready",), "drop": OPEN}[x.cmd]
            if f["state"] not in need:
                raise SystemExit(f"{x.film} is '{f['state']}'; '{x.cmd}' needs {' or '.join(need)}")
            f["state"] = {"permit": "permitted", "drop": "dropped"}.get(x.cmd, x.cmd)
            f[x.cmd + "_at"] = dt.datetime.now(IST).isoformat(timespec="minutes")
            if x.cmd == "permit":
                f["his_words"] = x.words
        save(q)
        print("ok", x.cmd, x.film)


if __name__ == "__main__":
    main()
