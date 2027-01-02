"""Story days (owner, permanent, 2026-12-28; rules in docs/story-days.md).

Wednesday: a new 2D story pilot (45-60 s) with narration and/or dialogue, mixing at least 2 art styles the channel has never used.
Judged the next day: if it does well its series runs daily to the end; if not, a new 3D pilot goes out on Thursday and is judged the
same way; if that is weak too, no more story until next Wednesday (owner 2027-01-02). Every series has its own narrator voice (never
Ved's, never another series') and its own cast voices, kept the same in every episode. An EXTRA video beside the daily explainer.
Series run 2-8 episodes. 3D films come from the night queue (autopilot/queue3d.py).

    python -m autopilot.story today [--date YYYY-MM-DD]       what this slot makes
    python -m autopilot.story styles [--n 30] [--find words]  art styles never used yet (atlas + skill styles)
    python -m autopilot.story seed                            rebuild the used-style ledger from every job
    python -m autopilot.story voices [<series>]               free narrator voices, or a series' locked voices
    python -m autopilot.story likeness <voice>                how close a voice sounds to Ved and the other narrators
    python -m autopilot.story pilot <job> --title T --logline L --styles a,b[,c] --planned N --narrator V
                                    [--cast "Name=voice,Name=voice"]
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


VED_VOICE = "bm_lewis"
EN_VOICES = ["af_alloy", "af_aoede", "af_bella", "af_heart", "af_jessica", "af_kore", "af_nicole", "af_nova", "af_river",
             "af_sarah", "af_sky", "am_adam", "am_echo", "am_eric", "am_fenrir", "am_liam", "am_michael", "am_onyx",
             "am_puck", "am_santa", "bf_alice", "bf_emma", "bf_isabella", "bf_lily", "bm_daniel", "bm_fable",
             "bm_george", "bm_lewis"]          # Kokoro v1.0 (Apache-2.0); blends "a:0.6,b:0.4" make new voices
MAX_LIKENESS = 0.60   # calibrated 2026-12-28: same voice ~0.87, a 70% Ved blend 0.82, two Kokoro voices ~0.2


def _voice_ok(v):
    parts = [p.split(":")[0] for p in v.split(",")]
    return all(p in EN_VOICES for p in parts) and VED_VOICE not in parts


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


NEW_FROM = dt.date(2027, 1, 4)    # owner 2027-01-02: Wednesday a 2D pilot; if it drops, Thursday a 3D pilot


def _day(job):
    try:
        return dt.date.fromisoformat(job[:10])
    except ValueError:
        return dt.date.min


def next_episode(db=None):
    """(series, n) of the running series, or of a pilot that just qualified; (None, None) if there is none."""
    db = db or series_db()
    s = next((x for x in db["series"] if x["id"] == db.get("running")), None)
    if not s:
        c = [x for x in db["series"] if x["status"] in ("pilot", "reserve") and x.get("qualified")]
        s = max(c, key=lambda x: x.get("score", 0)) if c else None
    return (s["id"], len(s["episodes"]) + 1) if s else (None, None)


def today(date=None):
    """The story slot (slot b, an extra video beside the daily explainer). Owner's schedule, 2027-01-02:
    a series that does well runs every day until its last episode, 2D or 3D, with no pause. Otherwise Wednesday brings a
    new 2D pilot; if it is judged weak, Thursday brings a new 3D pilot; if that is weak too, nothing until next Wednesday.
    -> (kind, detail). kind: PILOT | EPISODE | START (2D), PILOT3D | EPISODE3D | START3D (the 3D night queue), JUDGE, NONE."""
    d = date or dt.datetime.now(IST).date()
    db = series_db()
    if any(_day(e["job"]) == d for s in db["series"] for e in s["episodes"]):
        return "NONE", "today's story film is already made"
    suf = lambda s: "3D" if s.get("dim") == "3d" else ""
    run = db.get("running")
    if run:
        s = _find(db, run)
        if len(s["episodes"]) < s["planned"]:
            return "EPISODE" + suf(s), f"{s['id']} episode {len(s['episodes']) + 1} of {s['planned']}"
    pend = [s for s in db["series"] if s["status"] == "pilot" and s.get("qualified") is None]
    if pend:
        return "JUDGE", f"judge {', '.join(s['id'] for s in pend)} first (one stats call), then run `story today` again"
    cands = [s for s in db["series"] if s["status"] in ("pilot", "reserve") and s.get("qualified")]
    if cands and not (d.weekday() == 2 and all(s["status"] == "reserve" for s in cands)):
        best = max(cands, key=lambda s: s.get("score", 0))
        return "START" + suf(best), f"{best['id']} episode 2 of {best['planned']} (qualified: score {best.get('score', 0):.2f})"
    if d.weekday() == 2:
        return "PILOT", "a new 2D story pilot (narration and/or dialogue) with >= 2 never-used art styles (docs/story-days.md)"
    wed = d - dt.timedelta(days=(d.weekday() - 2) % 7)
    week = [s for s in db["series"] if _day(s["pilot_job"]) >= wed]
    if d >= NEW_FROM and d.weekday() in (3, 4, 5) and not any(s.get("qualified") or s.get("dim") == "3d" for s in week):
        return "PILOT3D", "Wednesday's 2D story did not do well: a new story, in 3D"
    return "NONE", "no story video today (only the daily explainer)"


def taken_narrators(db=None):
    db = db or series_db()
    return {s["narrator"]: s["id"] for s in db["series"] if s.get("narrator")}


def likeness(voice):
    """Speaker likeness (sherpa-onnx embeddings, scripts/voice_match.py) of a voice to Ved and every taken narrator."""
    import numpy as np
    sys.path.insert(0, os.path.join(ROOT, "scripts"))
    import voice_match
    from . import audio
    line = "The gates closed behind me, and for the first time, I was alone in the dark."
    emb = lambda v: voice_match.embed(audio.tts(line, v, 1.0), audio.SR)
    me = emb(voice)
    cos = lambda a, b: float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-9))
    out = {"ved": round(cos(me, emb(VED_VOICE)), 3)}
    for v, sid in taken_narrators().items():
        if v != voice:
            out[sid] = round(cos(me, emb(v)), 3)
    return out


def add_pilot(job, title, logline, styles, planned, narrator=None, cast=None, dim="2d"):
    if not MIN_EPS <= planned <= MAX_EPS:
        raise SystemExit(f"a series has {MIN_EPS}-{MAX_EPS} episodes")
    if len(styles) < 2:
        raise SystemExit("a pilot mixes at least 2 art styles")
    used = _load(USED, {})
    old = [s for s in styles if s in used] if dim == "2d" else []   # 3D has its own map and ledger (ved3d/atlas/used.json)
    if old:
        raise SystemExit(f"already used before: {', '.join(old)} (a pilot's styles must be new)")
    db = series_db()
    cast = cast or {}
    if not narrator and not cast:
        raise SystemExit("a story has a narrator, a cast with voices, or both")
    for who, v in ([("narrator", narrator)] if narrator else []) + list(cast.items()):
        if not _voice_ok(v):
            raise SystemExit(f"{who}: '{v}' is not a free English Kokoro voice (or blend); Ved's {VED_VOICE} is his alone")
    if narrator and narrator in taken_narrators(db):
        raise SystemExit(f"narrator {narrator} belongs to series {taken_narrators(db)[narrator]}: every series gets a new one")
    if len(set(cast.values())) < len(cast):
        raise SystemExit("two characters share a voice")
    sid = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")[:40] or job
    db["series"].append({"id": sid, "title": title, "logline": logline, "styles": styles, "planned": planned,
                         "narrator": narrator, "cast": cast, "dim": dim,
                         "status": "pilot", "pilot_job": job, "episodes": [{"n": 1, "job": job}],
                         "qualified": None, "score": 0.0})
    _save(SERIES, db)
    if dim == "2d":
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
    p.add_argument("--planned", type=int, required=True); p.add_argument("--narrator")
    p.add_argument("--cast", help='"Name=voice,Name=voice"')
    vo = sub.add_parser("voices"); vo.add_argument("series", nargs="?")
    lk = sub.add_parser("likeness"); lk.add_argument("voice")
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
        # split only at a comma that starts a new "Name=" (a blended voice "a:0.5,b:0.5" keeps its comma)
        cast = dict(x.split("=", 1) for x in re.split(r",\s*(?=[^,=:]+=)", a.cast or "") if "=" in x)
        print(add_pilot(a.job, a.title, a.logline, [x.strip() for x in a.styles.split(",") if x.strip()], a.planned,
                        a.narrator, {k.strip(): v.strip() for k, v in cast.items()}))
    elif a.cmd == "voices":
        db = series_db()
        if a.series:
            s = _find(db, a.series)
            print(json.dumps({"narrator": s.get("narrator"), "cast": s.get("cast", {})}, indent=1))
        else:
            t = taken_narrators(db)
            print("free narrators:", " ".join(v for v in EN_VOICES if v != VED_VOICE and v not in t))
            print("taken:", ", ".join(f"{v} ({sid})" for v, sid in t.items()) or "none", "| Ved:", VED_VOICE)
    elif a.cmd == "likeness":
        r = likeness(a.voice)
        bad = {k: v for k, v in r.items() if v >= MAX_LIKENESS}
        print(json.dumps(r), "->", "TOO CLOSE to " + ", ".join(bad) if bad else "distinct")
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
