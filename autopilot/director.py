"""The director's checks, run on every render after the ears (learned from Lemo-Opuscar's directing method and
written our own way): does the film hook, can people read what is on screen, does the pace breathe, does the
camera move with variety, does sound carry at least two cuts, are there real silences before the turns, and are
there blank frames. Measured, never blocking: the result goes to out/director.json and one log line, and the
weekly review reads them.
"""
import json
import os
import re
import subprocess

import numpy as np


def _pcm(path, sr=16000):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"],
                       capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32)


def silences(x, sr=16000, win=0.05, min_len=0.35, drop_db=24):
    """Near-silences: stretches at least min_len long that sit drop_db under the film's median level."""
    k = int(win * sr)
    n = len(x) // k
    if n < 10:
        return []
    r = np.sqrt(np.mean(x[: n * k].reshape(n, k) ** 2, axis=1) + 1e-12)
    db = 20 * np.log10(r)
    ref = np.median(db[db > -80]) if np.any(db > -80) else -40
    q = db < ref - drop_db
    out, i = [], 0
    while i < n:
        if q[i]:
            j = i
            while j < n and q[j]:
                j += 1
            a, b = i * win, j * win
            if b - a >= min_len and a > 0.5 and b < n * win - 0.5:
                out.append((round(a, 2), round(b - a, 2)))
            i = j
        else:
            i += 1
    return out


def freezes(path, min_s=1.2):
    """Stretches where nothing on screen moves for min_s or longer (a still frame reads as a stall)."""
    r = subprocess.run(["ffmpeg", "-v", "info", "-i", path, "-vf", f"freezedetect=n=0.002:d={min_s}", "-an", "-f", "null", "-"],
                       capture_output=True, text=True)
    st = re.findall(r"freeze_start: ([\d.]+)", r.stderr)
    du = re.findall(r"freeze_duration: ([\d.]+)", r.stderr)
    return [(round(float(a), 2), round(float(b), 2)) for a, b in zip(st, du)]


def blackframes(path):
    # picture_black_ratio 0.998: a dark set (night look, a Cutaway dark bench) is not a blank frame
    r = subprocess.run(["ffmpeg", "-v", "info", "-i", path, "-vf", "blackdetect=d=0.08:pix_th=0.04:pic_th=0.998", "-an",
                        "-f", "null", "-"], capture_output=True, text=True)
    return [(round(float(a), 2), round(float(d), 2))
            for a, d in re.findall(r"black_start:([\d.]+).*?black_duration:([\d.]+)", r.stderr)]


def camera_moves(scenes):
    """The kinds of camera move the film uses: push, pull, pan, tilt, hold (2D has a camera too)."""
    kinds = []
    for s in scenes:
        keys = (s.get("camera") or {}).get("keys") or []
        if len(keys) < 2:
            kinds.append("hold")
            continue
        a, b = keys[0], keys[-1]
        dz = b.get("zoom", 1) - a.get("zoom", 1)
        fa, fb = a.get("focus", [.5, .5]), b.get("focus", [.5, .5])
        dx, dy = fb[0] - fa[0], fb[1] - fa[1]
        k = []
        if dz > 0.03:
            k.append("push")
        elif dz < -0.03:
            k.append("pull")
        if abs(dx) > 0.04:
            k.append("pan")
        if abs(dy) > 0.04:
            k.append("tilt")
        if len(keys) > 2 and any(abs(keys[i].get("zoom", 1) - keys[i - 1].get("zoom", 1)) > 0.12 for i in range(1, len(keys))):
            k.append("snap")
        kinds.append("+".join(k) or "hold")
    return kinds


TEXT_KEYS = ("text", "title", "label", "value", "headline")


def text_holds(ctx, fast=True):
    """Every on-screen text stays up long enough to read: letters/18 + 0.8 s in a Short (fast, few words),
    letters/15 + 1.5 s in a long video. Returns the ones that leave too soon."""
    rate, base = (18, 0.8) if fast else (15, 1.5)
    bad = []
    for i, s in enumerate(ctx.job["scenes"]):
        for L in s.get("layers", []):
            if L.get("type") == "look" and L.get("_frames_dir"):      # a look reports its own text boxes
                from .looks import texts
                at = L.get("at", 0.0)
                end = (L["at"] + L["dur"]) if "dur" in L else ctx.dur[i]
                first, last = {}, {}
                for fr in texts(L["_frames_dir"]):
                    for b in fr.get("boxes") or []:
                        if b.get("pass"):
                            continue
                        k = (b["id"], b["text"])
                        first.setdefault(k, fr["t"])
                        last[k] = fr["t"]
                for (bid, txt), t0 in first.items():
                    seen = min(last[(bid, txt)] + 0.1, end - at) - t0
                    need = len(txt.replace(" ", "")) / rate + base
                    if seen < need - 0.05:
                        bad.append({"scene": i, "type": f"look {L['look']}", "text": txt[:40], "seen": round(seen, 2),
                                    "need": round(need, 2)})
                continue
            txt = next((L[k] for k in TEXT_KEYS if isinstance(L.get(k), str)), None)
            if not txt or L.get("type") in ("caption", "captions") or L.get("readable") is False:
                continue
            at = L.get("at", 0.0)
            end = L["until"] if "until" in L else at + L["dur"] if "dur" in L else ctx.dur[i]
            seen = end - at - 0.35                       # minus the animation in
            need = len(txt.replace(" ", "")) / rate + base
            if seen < need - 0.05:
                bad.append({"scene": i, "type": L.get("type"), "text": txt[:40], "seen": round(seen, 2),
                            "need": round(need, 2)})
    return bad


def check(ctx, final_mp4, out_dir, log=print):
    long_form = ctx.W > ctx.H
    scenes = ctx.job["scenes"]
    rep = {}
    cues = getattr(ctx, "sfx_cues", []) or []
    first_voice = ctx.start[0] + ctx.lead_of(0) if scenes else 0
    first_fx = min([c[0] for c in cues], default=99)
    rep["hook"] = {"voice_s": round(first_voice, 2), "first_sound_s": round(first_fx, 2),
                   "ok": first_voice < 1.0 and min(first_fx, first_voice) < 3.0}
    durs = np.array(ctx.dur, float)
    cv = float(durs.std() / durs.mean()) if len(durs) > 1 else 0
    rep["pace"] = {"scene_cv": round(cv, 2), "breath_s": round(float(durs.max()), 2),
                   "ok": cv >= 0.25 and durs.max() >= 1.5 * np.median(durs)}
    kinds = camera_moves(scenes)
    distinct = sorted({p for k in kinds for p in k.split("+")} - {"hold"})
    want_moves = 4 if long_form else 3
    rep["camera"] = {"moves": distinct, "ok": len(distinct) >= want_moves}
    cuts = [ctx.start[i] for i in range(1, len(scenes))]
    sound_cuts = sum(1 for c in cuts if any(c - 0.5 <= t < c + 0.05 for t, *_ in cues))
    rep["sound_transitions"] = {"cuts": len(cuts), "carried_by_sound": sound_cuts, "ok": sound_cuts >= 2}
    try:
        x = _pcm(final_mp4)
        sil = silences(x)
    except Exception:
        sil = []
    want_sil = 2 if long_form else 1
    rep["silences"] = {"at": sil, "ok": len(sil) >= want_sil}
    bad = text_holds(ctx, fast=not long_form)
    rep["reading"] = {"too_short": bad, "ok": not bad}
    try:
        bl = blackframes(final_mp4)
    except Exception:
        bl = []
    dips = [ctx.start[i] for i, s in enumerate(scenes) if i and s.get("transition") in ("dip", "fade_black")]
    bl = [b for b in bl if not any(abs(b[0] - d) < 0.4 for d in dips)]      # a dip to black is meant
    rep["black_frames"] = {"spans": bl, "ok": not bl}
    try:                                                 # learned from Cutaway's verdict: nothing may stand still > 1.2 s
        fz = freezes(final_mp4)
    except Exception:
        fz = []
    rep["motion"] = {"frozen": fz, "ok": not fz}
    rep["stings"] = getattr(ctx, "stings", [])
    for v in rep.values():
        if isinstance(v, dict) and "ok" in v:
            v["ok"] = bool(v["ok"])
    rep["score"] = sum(1 for v in rep.values() if isinstance(v, dict) and v.get("ok"))
    rep["of"] = sum(1 for v in rep.values() if isinstance(v, dict) and "ok" in v)
    with open(os.path.join(out_dir, "director.json"), "w") as f:
        json.dump(rep, f, indent=2, default=lambda o: o.item() if hasattr(o, "item") else str(o))
    miss = [k for k, v in rep.items() if isinstance(v, dict) and v.get("ok") is False]
    log(f"director: {rep['score']}/{rep['of']}" + (f"; to look at: {', '.join(miss)}" if miss else "")
        + f"; {len(rep['stings'])} stings, {len(sil)} silences, camera {'/'.join(distinct) or 'hold'}")
    return rep


TEXTY = {"text", "hud", "optcard", "stamp", "dateline", "tipnum", "bignum", "dottext", "eqbar", "tracker", "lower_third",
         "card", "panel", "quote", "source", "chapter", "tiles", "clock", "nodes"}
MOVING_3D = {"video", "motion"}     # scene3d is NOT real 3D (owner 2026-12-09: block-built Shorts)


def dark_spans(path, min_s=1.2):
    """stretches where most of the picture is near-black (a mostly empty frame), not only pure black"""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", path, "-vf", f"blackdetect=d={min_s}:pix_th=0.10:pic_th=0.80",
                        "-an", "-f", "null", "-"], capture_output=True, text=True).stderr
    return [(float(a), float(b)) for a, b in re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", r)]


def smoothness(path):
    """share of frames identical to the one before (judder) and still stretches over 0.5 s, measured on small grey frames"""
    W, H = 135, 240
    p = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", path, "-vf", f"scale={W}:{H},format=gray", "-f", "rawvideo", "-"],
                       capture_output=True)
    a = np.frombuffer(p.stdout, np.uint8).reshape(-1, H, W).astype(np.float32)
    d = np.abs(np.diff(a, axis=0)).mean(axis=(1, 2))
    held = d < 0.25
    still, run = 0, 0
    for h in held:
        run = run + 1 if h else 0
        if run == 15:
            still += 1
    return {"held": float(held.mean()), "still": still}


def _is_set(L, sid):
    """A real set behind the scene: a Blender plate or shot, or a rendered 3D clip from this job's assets."""
    t, p = L.get("type"), str(L.get("path", ""))
    if t == "blender":
        return True
    if t in ("image", "video") and "/assets/" in p and float(L.get("w", 1)) >= 0.95:
        return "plate" in p.split("/")[-1] or t == "video"
    return False


def world_misses(ctx):
    """Owner, 2026-12-09 ("look back to your old work"): the December Shorts were built from scene3d boxes and bald
    mannequins instead of the Blender sets and 2D townspeople of the November Shorts. Hard rules:
    - scene3d is only for a small inset (crowd, map): never a full-frame set, and in at most 2 scenes;
    - at least 60% of scenes stand on a real set (Blender plate/shot or a rendered 3D clip from jobs/<id>/assets);
    - the townspeople (`character` id "extra") act in at least 2 scenes, unless meta.no_cast gives a reason."""
    scenes, sid = ctx.job["scenes"], ctx.job.get("id", "")
    miss = []
    s3 = [i for i, sc in enumerate(scenes) if any(L.get("type") == "scene3d" for L in sc.get("layers", []))]
    big = [i for i in s3 if any(L.get("type") == "scene3d" and float(L.get("w", 1)) * float(L.get("h", 1)) >= 0.4
                                for L in scenes[i].get("layers", []))]
    if big:
        miss.append(f"scene3d used as a full set in scene(s) {big}: build sets in Blender (assets.py plates) or the native"
                    " 3D world; scene3d is only a small inset for crowds or maps")
    elif len(s3) > 2:
        miss.append(f"scene3d in {len(s3)} scenes (max 2, small insets only)")
    real = sum(1 for sc in scenes if any(_is_set(L, sid) for L in sc.get("layers", [])))
    if scenes and real / len(scenes) < 0.6:
        miss.append(f"only {real}/{len(scenes)} scenes stand on a real set (need >= 60%: Blender plates/shots from assets.py"
                    " or rendered 3D clips; reference builds 2026-11-28-b, 2026-11-29-a, 2026-11-30-a)")
    cast = sum(1 for sc in scenes if any(L.get("type") == "character" and L.get("id") == "extra" for L in sc.get("layers", [])))
    if cast < 2 and not (ctx.job.get("meta", {}).get("no_cast") or "").strip():
        miss.append(f"townspeople in only {cast} scene(s) (need >= 2, `character` id \"extra\"; or meta.no_cast with a reason)")
    return miss


def style_mix_misses(ctx):
    """Owner, 2026-12-09: Ved and our 3D world are the base, and they change art style with the video: at least one scene
    is a whole-scene `treat` with Ved in it, and the Short mixes several styles (autopilot/stylemap.py)."""
    scenes = ctx.job["scenes"]
    tr = [i for i, sc in enumerate(scenes) if sc.get("treat")]
    if not tr:
        return ["no whole-scene art style: give at least one scene a `treat` (newsreel, woodcut, pixel, watercolor...) so"
                " Ved and the town change style with the story (`python -m autopilot styles --beats ...`)"]
    ved = any(L.get("type") == "character" and L.get("id", "ved") == "ved" for i in tr for L in scenes[i].get("layers", []))
    return [] if ved else [f"Ved is in none of the treated scenes {tr}: he changes style with the world"]


def ved_angle_misses(ctx):
    """Owner, 2026-12-09: Ved moves like a real person, seen from different angles and in different moments. Count the
    kinds of shot he appears in: wide / medium / close-up (by size), back view, profile walk, low or high camera angle."""
    kinds = set()
    for sc in ctx.job["scenes"]:
        for L in sc.get("layers", []):
            if L.get("type") != "character" or L.get("id", "ved") != "ved":
                continue
            h = float(L.get("h", 0.42))
            kinds.add("close" if h >= 1.0 else "medium" if h >= 0.62 else "wide")
            if L.get("view") in ("back", "side"):
                kinds.add(L["view"])
            if any(k.get("walk") for k in L.get("keys", [])):
                kinds.add("walk")
            if L.get("angle") in ("low", "high"):
                kinds.add(L["angle"])
    if kinds and len(kinds) < 3:
        return [f"Ved is seen in only {len(kinds)} kind(s) of shot ({', '.join(sorted(kinds))}): use at least 3 of wide, medium,"
                " close-up, walk, back view, low or high angle"]
    return []


def gate(ctx, log=print, final_mp4=None):
    """The showcase gate (owner, 2026-11-23: the bar is the 2026-11-22 Wi-Fi Short). Shorts only. Returns a list of misses;
    the run must fix them before posting (skill 3f/3g)."""
    job, scenes = ctx.job, ctx.job["scenes"]
    if ctx.W > ctx.H:
        return []
    miss = []
    total = float(sum(ctx.dur))
    want = int(total // 2.5)                                     # a new shot at least every 2.5 s (owner 2026-11-30: too slow)
    shots = len(scenes)
    if shots < want:
        miss.append(f"only {shots} shots in {total:.0f} s (need >= {want}: a new shot every 1.5-2.5 s)")
    worst, where = 0, None                                       # on-screen text load, captions not counted
    for i, sc in enumerate(scenes):
        spans = []
        for L in sc.get("layers", []):
            if L.get("type") in TEXTY or (L.get("type") == "look" and L.get("texts", True)):
                a = float(L.get("at", 0)); b = float(L.get("until", L.get("at", 0) + L.get("dur", ctx.dur[i])))
                spans.append((a, b))
        for a, _ in spans:
            n = sum(1 for x, y in spans if x <= a + 0.05 < y)
            if n > worst:
                worst, where = n, i
    if worst > 2:
        miss.append(f"{worst} text pieces on screen at once in scene {where} (max 2 besides the captions)")
    mov = 0.0
    for i, sc in enumerate(scenes):
        if any(L.get("type") in MOVING_3D or (L.get("type") == "blender" and float(L.get("dur", 0.034)) > 0.05)
               for L in sc.get("layers", [])):
            mov += ctx.dur[i]
    if mov < 8.0:
        miss.append(f"only {mov:.1f} s of real moving 3D (need >= 8 s: Cutaway / native 3D world / animated Blender / motion 3D;"
                    " scene3d blocks do not count)")
    if job.get("meta", {}).get("method") != "3d":             # 3D films have their own world and style checks (ved3d/docs, step 8)
        miss += world_misses(ctx)
        miss += style_mix_misses(ctx)
    miss += ved_angle_misses(ctx)
    m = job.get("meta", {})
    if m.get("role") and not (m.get("role_visual") or "").strip():
        miss.append(f"role '{m['role']}' is not shown: set meta.role_visual to the set, prop or wear piece that shows it")
    fam = set()                                                  # the owner's mix rules still apply under the bar
    for sc in scenes:
        if sc.get("treat"):                                      # a whole-scene art style is a style of its own
            tt = sc["treat"]
            fam.add("art style " + (tt if isinstance(tt, str) else tt.get("type", "?")))
        for L in sc.get("layers", []):
            t = L.get("type")
            if t == "video" or (t == "blender" and float(L.get("dur", 0.034)) > 0.05):
                fam.add("moving 3D")
            elif t == "character":
                fam.add("Ved in the world")
            elif t == "look":
                fam.add("look " + str(L.get("look", ""))[:5])
            elif t == "motion":
                fam.add("motion clip")
            elif t in ("hud", "eqbar", "crowd", "nodes", "tracker"):
                fam.add("data graphics")
            elif t in ("card", "panel", "optcard"):
                fam.add("cards")
            elif t == "image" and "photo" in str(L.get("path", "")).lower():
                fam.add("real photo")
            elif t in ("phone", "burst", "stamp", "dateline", "bignum", "tipnum", "dottext"):
                fam.add("case / device pieces")
    fam.discard("Ved in the world")
    if len(fam) < 3:
        miss.append(f"only {len(fam)} visual style(s) besides Ved ({', '.join(sorted(fam)) or 'none'}): mix at least 3")
    for k in ("lane", "role", "explain", "styles"):
        if not m.get(k):
            miss.append(f"meta.{k} missing: run `python -m autopilot variety` and record the choice")
    cap = {**ctx.style.get("captions", {}), **(job.get("style_override", {}).get("captions", {}))}
    if int(cap.get("words_per_chunk", 3)) > 2:
        miss.append("captions show more than 2 words at a time")
    words = sum(len(re.sub(r"[*]", "", sc.get("say", "")).split()) for sc in scenes)
    if total > 0 and words / total < 2.6:                        # the references speak ~2.8-3 words a second
        miss.append(f"pace {words / total:.2f} words/s (need >= 2.6: tighten the script, no slow lines)")
    from .scene import style_family
    hard = sum(1 for k in range(1, len(scenes)) if scenes[k].get("transition") == "cut"
               and style_family(scenes[k]) != style_family(scenes[k - 1]))
    if hard:
        miss.append(f"{hard} style change(s) on a hard cut: use 'auto' or morph / zoomblur / whip / luma / push")
    if final_mp4:
        try:
            sm = smoothness(final_mp4)
        except Exception:
            sm = None
        if sm and sm["held"] > 0.06:
            miss.append(f"judder: {sm['held'] * 100:.0f}% of frames repeat the previous one (max 6%; render 3D at 30 fps or let"
                        " smooth_to interpolate)")
        if sm and sm["still"]:
            miss.append(f"{sm['still']} stretch(es) over 0.5 s where nothing moves (keep the camera moving)")
        try:
            dk = [(a, b) for a, b in dark_spans(final_mp4) if b - a >= 1.2]
        except Exception:
            dk = []
        if dk:
            miss.append("mostly-black frames for " + ", ".join(f"{a:.1f}-{b:.1f} s" for a, b in dk)
                        + " (light the set or fill the frame; a dark beat may last < 1.2 s)")
    log("gate: PASS" if not miss else "gate: FAIL; " + " | ".join(miss))
    return miss
