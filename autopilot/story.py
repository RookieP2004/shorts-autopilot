"""Story days (owner, permanent, 2026-12-28; rules in docs/story-days.md).

Wednesday: a new wordless story pilot (45-60 s) that mixes at least 2 art styles the channel has never used.
Saturday: the next episode of the running series; when no series is running, episode 2 of the best pilot (or reserve)
whose engagement beat the channel's median; when none qualifies, the normal explainer. Series run 2-8 episodes.

    python -m autopilot.story today [--date YYYY-MM-DD]       what this slot makes
    python -m autopilot.story styles [--n 30] [--find words]  art styles never used yet (atlas + skill styles)
    python -m autopilot.story seed                            rebuild the used-style ledger from every job
    python -m autopilot.story pilot <job> --title T --logline L --styles a,b[,c] --planned N
    python -m autopilot.story episode <series> <job>
    python -m autopilot.story posted <job> <youtube_id>
    python -m autopilot.story judge <series> --views V --likes L [--avg-pct P] --median-views M --median-lpk K
    python -m autopilot.story status
"""
import argparse, datetime as dt, glob, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIR = os.path.join(ROOT, "channel", "story")
SERIES = os.path.join(DIR, "series.json")
USED = os.path.join(DIR, "styles_used.json")
ATLAS = os.path.join(ROOT, "channel", "atlas", "style_atlas.json")
IST = dt.timezone(dt.timedelta(hours=5, minutes=30))
MIN_EPS, MAX_EPS = 2, 8

# art styles from skills that are not in the atlas (whole-film looks); ids "skill:<name>"
SKILL_STYLES = {
    "kurzgesagt": "flat-vector space, glowing planets, rounded tags", "vox": "paper collage, halftone cut-outs, red yarn",
    "vox-explainer": "torn paper, halftone, condensed type, motion on twos", "low-poly": "PS1/N64 low poly, wobbly vertices, dither",
    "ps2": "PS2-era game scene, fog, interlace, HUD", "sims": "2004 life-sim, cut-away house, plumbob", "roblox": "blocky plastic game people",
    "minecraft": "voxel blocks building themselves", "stick-figure": "bright cartoon world with stick people",
    "dan-koe": "black-and-white hairline line art, one dot", "minimalistic-graphics": "minimal white line art on black",
    "locked-horizon": "one curved horizon, worlds hard-cut around a tiny traveller", "isometric": "miniature isometric diorama, day to night",
    "whiteboard-animation": "hand-drawn whiteboard draw-on", "pixelfx": "pixel-art sprite effects and characters",
    "breakdown": "3D exploded view with leader lines", "map-route": "white 3D city map with a drawing route",
    "zack-d-films": "clean 3D 'what happens when' cartoon", "manim": "exact mathematical animation",
    "bang-motion": "kinetic type and GSAP motion graphics", "title-sequence-3d": "cinematic 3D title world, neon and rain",
    "milestone-reveal": "thousands of points gathering into a shape",
}


def _load(p, default):
    try:
        with open(p) as f:
            return json.load(f)
    except (OSError, ValueError):
        return default


def _save(p, d):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w") as f:
        json.dump(d, f, indent=1, ensure_ascii=False)
        f.write("\n")


def series_db():
    return _load(SERIES, {"running": None, "series": []})


def all_styles():
    a = _load(ATLAS, {"styles": []})["styles"]
    out = [{"id": s["id"], "name": s.get("name", s["id"]), "text": s.get("text", ""), "dim": s.get("dim", ""),
            "light": s.get("light", ""), "mood": s.get("mood", ""), "status": s.get("status", "")} for s in a]
    for k in _load(os.path.join(DIR, "draw_styles.json"), {"styles": []})["styles"]:   # code-drawing's painted styles
        out.append({"id": f"draw:{k}", "name": k.replace("_", " "), "text": "painted in code (/code-drawing)",
                    "dim": "2D", "light": "", "mood": "", "status": "skill"})
    for k, v in SKILL_STYLES.items():
        out.append({"id": f"skill:{k}", "name": k, "text": v, "dim": "", "light": "", "mood": "", "status": "skill"})
    return out


def _job_text(job_dir):
    parts = []
    for pat in ("job.json", "plan.json", "build_job*.py", "assets.py", "shots/*.py", "ill/*.py"):
        for p in glob.glob(os.path.join(job_dir, pat)):
            try:
                parts.append(open(p, errors="ignore").read())
            except OSError:
                pass
    return "\n".join(parts)


# styles the channel already shows through its own looks and treatments (engines vendored or treatments that match)
ALREADY_SEEN = {"lemo:ascii-crt": "RS-12 Terminal", "lemo:risograph": "RS-11 Riso engine", "lemo:ink-wash": "RS-15 Ink Brush",
                "lemo:whiteboard": "RS-13 Whiteboard", "lemo:silent-film": "RS-14 / treat silent", "lemo:newsreel": "treat newsreel",
                "lemo:blueprint": "treat blueprint", "lemo:watercolor": "treat watercolor", "lemo:woodcut": "treat woodcut",
                "lemo:thermal-camera": "treat thermal", "lemo:pixel-rpg": "treat pixel"}


def seed():
    """Mark every style that any job has used (public or demo), so a pilot's 'new' styles are really new."""
    styles = all_styles()
    used = _load(USED, {})
    for jd in sorted(glob.glob(os.path.join(ROOT, "jobs", "*"))):
        job = os.path.basename(jd)
        if job.startswith("_") or job == "example" or not os.path.isdir(jd):
            continue
        t = _job_text(jd)
        tl = t.lower()
        for s in styles:
            sid = s["id"]
            src, _, key = sid.partition(":")
            hit = False
            if src in ("house", "houselook"):
                hit = bool(re.search(rf'"(treat|look)":\s*"{re.escape(key)}"', t))
            elif src == "reelsmith":
                m = re.match(r"(RS-\d+)", s["name"]) or re.match(r"(RS-\d+)", key.upper())
                hit = bool(m and m.group(1) in t)
            elif src == "cpp":
                n = re.sub(r"\D", "", key)
                hit = bool(n) and bool(re.search(rf"(cpp[:#_ -]*{n}\b|#{n}\b|study-{n}\b)", tl))
            else:
                hit = key.lower() in tl or s["name"].lower() in tl
            if hit and sid not in used:
                used[sid] = {"first_used": job}
    for sid, why in ALREADY_SEEN.items():
        used.setdefault(sid, {"first_used": f"seen as {why}"})
    _save(USED, used)
    return used


def unused(n=30, find=None):
    used = _load(USED, {})
    out = [s for s in all_styles() if s["id"] not in used]
    if find:
        words = find.lower().split()
        out = [s for s in out if all(w in (s["name"] + " " + s["text"] + " " + s["mood"]).lower() for w in words)]
    return out[:n] if n else out


def mark_used(ids, job):
    used = _load(USED, {})
    for i in ids:
        used.setdefault(i, {"first_used": job})
    _save(USED, used)


def _find(db, sid):
    for s in db["series"]:
        if s["id"] == sid:
            return s
    raise SystemExit(f"no series {sid}")


def today(date=None):
    """-> (kind, detail). kind: PILOT | EPISODE | START | EXPLAINER."""
    d = date or dt.datetime.now(IST).date()
    wd = d.weekday()                                       # Mon 0 ... Wed 2 ... Sat 5
    db = series_db()
    if wd == 2:
        return "PILOT", "a new wordless story with >= 2 never-used art styles (docs/story-days.md)"
    if wd != 5:
        return "EXPLAINER", "a normal explainer Short"
    run = db.get("running")
    if run:
        s = _find(db, run)
        if len(s["episodes"]) < s["planned"]:
            return "EPISODE", f"{s['id']} episode {len(s['episodes']) + 1} of {s['planned']}"
    cands = [s for s in db["series"] if s["status"] in ("pilot", "reserve") and s.get("qualified")]
    if cands:
        best = max(cands, key=lambda s: s.get("score", 0))
        return "START", f"{best['id']} episode 2 of {best['planned']} (best qualified: score {best.get('score', 0):.2f})"
    return "EXPLAINER", "no story beat the channel median yet: make a normal explainer"


def add_pilot(job, title, logline, styles, planned):
    if not MIN_EPS <= planned <= MAX_EPS:
        raise SystemExit(f"a series has {MIN_EPS}-{MAX_EPS} episodes")
    if len(styles) < 2:
        raise SystemExit("a pilot mixes at least 2 art styles")
    used = _load(USED, {})
    old = [s for s in styles if s in used]
    if old:
        raise SystemExit(f"already used before: {', '.join(old)} (a pilot's styles must be new)")
    db = series_db()
    sid = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")[:40] or job
    db["series"].append({"id": sid, "title": title, "logline": logline, "styles": styles, "planned": planned,
                         "status": "pilot", "pilot_job": job, "episodes": [{"n": 1, "job": job}],
                         "qualified": None, "score": 0.0})
    _save(SERIES, db)
    mark_used(styles, job)
    return sid


def add_episode(sid, job):
    db = series_db()
    s = _find(db, sid)
    if db.get("running") not in (None, sid):
        raise SystemExit(f"{db['running']} is still running")
    s["episodes"].append({"n": len(s["episodes"]) + 1, "job": job})
    s["status"] = "running"
    db["running"] = sid
    if len(s["episodes"]) >= s["planned"]:
        s["status"], db["running"] = "ended", None
    for o in db["series"]:                                 # qualified pilots wait in reserve while a series runs
        if o is not s and o["status"] == "pilot" and o.get("qualified"):
            o["status"] = "reserve"
    _save(SERIES, db)
    return s


def posted(job, yt):
    db = series_db()
    for s in db["series"]:
        for e in s["episodes"]:
            if e["job"] == job:
                e["youtube_id"] = yt
                _save(SERIES, db)
                return s["id"]
    raise SystemExit(f"{job} is not a story episode")


def judge(sid, views, likes, median_views, median_lpk, avg_pct=None):
    """A pilot qualifies when it beats the channel's median Short on views and likes per 1,000 views, or gets 1.5x
    the median views. Score ranks qualified pilots against each other (views and likes against the median)."""
    db = series_db()
    s = _find(db, sid)
    lpk = 1000.0 * likes / views if views else 0.0
    q = (views >= median_views and lpk >= median_lpk) or views >= 1.5 * median_views
    score = views / max(1.0, median_views) + lpk / max(0.1, median_lpk) + ((avg_pct or 0) / 100.0)
    s.update({"qualified": bool(q), "score": round(score, 3),
              "stats": {"views": views, "likes": likes, "likes_per_1k": round(lpk, 2), "avg_view_pct": avg_pct,
                        "median_views": median_views, "median_lpk": median_lpk,
                        "judged": dt.datetime.now(IST).isoformat(timespec="minutes")}})
    if q and db.get("running") and s["status"] == "pilot":
        s["status"] = "reserve"
    if not q and s["status"] == "pilot":
        s["status"] = "dropped"
    _save(SERIES, db)
    return s


def main(argv=None):
    ap = argparse.ArgumentParser(prog="autopilot.story")
    sub = ap.add_subparsers(dest="cmd", required=True)
    t = sub.add_parser("today"); t.add_argument("--date")
    st = sub.add_parser("styles"); st.add_argument("--n", type=int, default=30); st.add_argument("--find")
    sub.add_parser("seed"); sub.add_parser("status")
    p = sub.add_parser("pilot"); p.add_argument("job"); p.add_argument("--title", required=True)
    p.add_argument("--logline", required=True); p.add_argument("--styles", required=True)
    p.add_argument("--planned", type=int, required=True)
    e = sub.add_parser("episode"); e.add_argument("series"); e.add_argument("job")
    po = sub.add_parser("posted"); po.add_argument("job"); po.add_argument("youtube_id")
    j = sub.add_parser("judge"); j.add_argument("series"); j.add_argument("--views", type=int, required=True)
    j.add_argument("--likes", type=int, required=True); j.add_argument("--avg-pct", type=float)
    j.add_argument("--median-views", type=float, required=True); j.add_argument("--median-lpk", type=float, required=True)
    a = ap.parse_args(argv)
    if a.cmd == "today":
        k, d = today(dt.date.fromisoformat(a.date) if a.date else None)
        print(f"{k}: {d}")
    elif a.cmd == "styles":
        rows = unused(a.n, a.find)
        print(f"{len(unused(0))} art styles never used; showing {len(rows)}")
        for s in rows:
            print(f"  {s['id']:40s} {s['name'][:38]:38s} {s['dim']:3s} {s['light'][:14]:14s} {s['text'][:70]}")
    elif a.cmd == "seed":
        u = seed()
        print(f"{len(u)} styles marked used; {len(unused(0))} never used")
    elif a.cmd == "status":
        db = series_db()
        print("running:", db.get("running"))
        for s in db["series"]:
            print(f"  {s['id']:30s} {s['status']:8s} eps {len(s['episodes'])}/{s['planned']} "
                  f"qualified={s.get('qualified')} score={s.get('score')} styles={','.join(s['styles'])}")
    elif a.cmd == "pilot":
        print(add_pilot(a.job, a.title, a.logline, [x.strip() for x in a.styles.split(",") if x.strip()], a.planned))
    elif a.cmd == "episode":
        s = add_episode(a.series, a.job)
        print(f"{s['id']}: episode {len(s['episodes'])}/{s['planned']} ({s['status']})")
    elif a.cmd == "posted":
        print(posted(a.job, a.youtube_id))
    elif a.cmd == "judge":
        s = judge(a.series, a.views, a.likes, a.median_views, a.median_lpk, a.avg_pct)
        print(f"{s['id']}: qualified={s['qualified']} score={s['score']} status={s['status']}")


if __name__ == "__main__":
    main()
