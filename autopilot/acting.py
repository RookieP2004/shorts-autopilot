"""Acting: the character changes gestures while he talks, easing smoothly between poses.

A character whose folder has a rig (characters/<id>/make.py exposing figure(arms=...), ARMS and BASES)
is drawn fresh every frame from interpolated arm positions, so pose changes are real motion,
not cuts or crossfades. Nothing wobbles frame to frame: the body only moves during a gesture change.

Layer options (job.json, type "character"):
  "acting": "auto"   (default) pick gestures at natural pauses in the speech, every ~1.6-2.8 s
  "acting": "none"   hold the layer's pose for the whole scene
  "acting": [["explain", 0.0], ["point", 1.4], ["crossed", 3.2]]   explicit gestures at scene times
Gesture names are the rig's BASES keys (idle, warm, serious, explain, point, think, welcome, surprised, crossed).
"""
import importlib.util
import math
import os
import random
import zlib

_RIGS = {}
TRANSITION = 0.42                     # seconds to move from one pose to the next
WEIGHTS = {"explain": 3.0, "warm": 2.0, "welcome": 1.2, "point": 1.2, "crossed": 1.0,
           "think": 0.6, "surprised": 0.45, "serious": 0.6, "idle": 0.8}


def rig(ch):
    """Load characters/<id>/make.py as a rig (cached), or None if it isn't one."""
    cid = ch["id"]
    if cid not in _RIGS:
        p = os.path.join(ch["dir"], "make.py")
        mod = None
        if os.path.exists(p):
            spec = importlib.util.spec_from_file_location(f"rig_{cid}", p)
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            if not all(hasattr(mod, a) for a in ("figure", "ARMS", "BASES")):
                mod = None
        _RIGS[cid] = mod
    return _RIGS[cid]


def base_of(pose, r):
    """'explain_talk' -> 'explain'; unknown -> 'idle'."""
    for b in sorted(r.BASES, key=len, reverse=True):
        if pose == b or pose.startswith(b + "_"):
            return b
    return "idle"


def track(ctx, scene_idx, L, r):
    """List of (start_time, gesture) for this layer in this scene."""
    key = (scene_idx, id(L))
    cache = ctx.__dict__.setdefault("_tracks", {})
    if key in cache:
        return cache[key]
    start = base_of(L.get("pose", "idle"), r)
    mode = L.get("acting", "auto")
    if isinstance(mode, list):
        tr = [(float(t), g) for g, t in mode]
        if not tr or tr[0][0] > 0:
            tr.insert(0, (0.0, start))
    elif mode == "none" or not ctx.job["scenes"][scene_idx].get("say"):
        tr = [(0.0, start)]
    else:
        tr = [(0.0, start)]
        env = ctx.env[scene_idx]
        lead, dur, fps = ctx.lead_of(scene_idx), ctx.dur[scene_idx], ctx.fps
        rng = random.Random(zlib.crc32(f"{ctx.job.get('id')}/{scene_idx}".encode()))
        pool = [g for g in WEIGHTS if g in r.BASES]
        last, cur = 0.0, start
        while True:
            lo, hi = last + 1.6, last + 2.8
            if lo > dur - 0.9:
                break
            hi = min(hi, dur - 0.9)
            # switch on the quietest moment in the window (a pause between words)
            best, best_e = lo, 9.0
            t = lo
            while t <= hi:
                k = int((t - lead) * fps)
                e = env[k] if 0 <= k < len(env) else 0.0
                if e < best_e:
                    best, best_e = t, e
                t += 1 / fps
            choices = [g for g in pool if g != cur and not (g == "surprised" and cur == "surprised")]
            w = [WEIGHTS[g] for g in choices]
            nxt = rng.choices(choices, weights=w)[0]
            tr.append((best, nxt))
            last, cur = best, nxt
    for b in getattr(ctx, "beats", [])[scene_idx] if scene_idx < len(getattr(ctx, "beats", [])) else []:
        if b["kind"] not in r.BASES or (b.get("who") and b["who"] != L.get("id")):
            continue
        a, e = b["at"], b["at"] + b["dur"]
        before = [g for ts, g in tr if ts <= a][-1]
        tr = [(ts, g) for ts, g in tr if ts == 0 or not (a - 0.6 < ts < e + 0.6)]
        tr += [(a, b["kind"]), (e, before)]
        tr.sort(key=lambda x: x[0])
    cache[key] = tr
    return tr


def _lerp(a, b, p):
    return (a[0] + (b[0] - a[0]) * p, a[1] + (b[1] - a[1]) * p)


def blend_arms(a_arms, b_arms, p):
    """Interpolate two arm configs (matched by side), easing p in 0..1."""
    ea = sorted(a_arms, key=lambda x: x[0][0])
    eb = sorted(b_arms, key=lambda x: x[0][0])
    out = []
    for (s1, e1, w1, k1, f1), (s2, e2, w2, k2, f2) in zip(ea, eb):
        out.append((_lerp(s1, s2, p), _lerp(e1, e2, p), _lerp(w1, w2, p),
                    k1 if p < 0.5 else k2, f1 if p < 0.5 else f2))
    order = a_arms if p < 0.5 else b_arms                 # keep the target's drawing order (who is on top)
    side = {round(x[0][0]) > 300: x for x in out}
    return [side[round(o[0][0]) > 300] for o in order]


def ease(p):
    p = max(0.0, min(1.0, p))
    return p * p * (3 - 2 * p)


def arms_at(r, tr, t):
    """(arms, gesture) at scene time t."""
    idx = 0
    for i, (ts, _) in enumerate(tr):
        if t >= ts:
            idx = i
    g = tr[idx][1]
    tgt = r.ARMS[r.BASES[g][0]]
    if idx > 0 and t - tr[idx][0] < TRANSITION:
        prev = r.ARMS[r.BASES[tr[idx - 1][1]][0]]
        return blend_arms(prev, tgt, ease((t - tr[idx][0]) / TRANSITION)), g
    return tgt, g


# ---------------------------------------------------------------------------------------------------------------
# A living body (owner, 2026-12-09: "make it fluid, versatile, from different angles, different moments, like he is a
# REAL person, not a 2D folded paper"). Everything is a smooth function of time, seeded per character and scene, so
# renders are repeatable. Real-person habits built in:
#  - breathing (chest and shoulders rise, ~3.6 s), weight moving from leg to leg every few seconds;
#  - the head turns to look around while he talks, the eyes move first and the head follows, the chest follows the head
#    a beat later (overlapping action), and he blinks when the head turns;
#  - small nods land on stressed words (from the voice), the head tilts on thinking/smirking, he leans in when he
#    speaks hard and leans back when surprised;
#  - gestures anticipate (a small dip before a move), overshoot a touch and settle, and the hands arrive after the elbows.
# A layer can steer it: "turn": [[t, yaw], ...] (deg, + = his face to the viewer's right), "look_at": x (0..1 screen),
# "alive": false (old stiff behaviour), "calm": 0.5 (less motion).
# ---------------------------------------------------------------------------------------------------------------
import math as _m


def _smooth(p):
    p = max(0.0, min(1.0, p))
    return p * p * (3 - 2 * p)


def _hold_track(rng, dur, lo, hi, values, weights, first=0.0):
    """[(t, value)] holds: a new value every lo..hi s."""
    out, t, cur = [(0.0, first)], 0.0, first
    while t < dur + 3:
        t += rng.uniform(lo, hi)
        choices = [v for v in values if v != cur] or values
        w = [weights[values.index(v)] for v in choices]
        cur = rng.choices(choices, weights=w)[0]
        out.append((t, cur))
    return out


def _track_value(tr, t, ease_s):
    """Value of a hold track at t, easing ease_s seconds into each new value."""
    v = tr[0][1]
    for i in range(1, len(tr)):
        t0, val = tr[i]
        if t < t0:
            break
        prev = tr[i - 1][1]
        v = prev + (val - prev) * _smooth((t - t0) / ease_s)
    return v


GESTURE_HEAD = {   # gesture -> (yaw bias, pitch, roll, lean)  (look side follows the rig's eye direction)
    "point": (-16, -3, -2, 0.2), "think": (12, -7, 6, -0.1), "surprised": (0, -5, 0, -0.5), "smirk": (6, 2, 4, 0.0),
    "side_eye": (10, 0, 3, 0.0), "deadpan": (0, 1, 0, 0.0), "welcome": (0, -2, 0, 0.3), "explain": (0, 0, 0, 0.35),
    "crossed": (-4, 2, -2, -0.2), "shrug": (0, -2, 7, 0.0), "warm": (0, 1, 2, 0.15), "serious": (0, 3, 0, 0.25),
}


def life(ctx, scene_idx, L, t, gesture, speaking):
    """Head / body motion for this frame: dict(yaw, pitch, roll, body_yaw, breath, weight, lean, look, blink)."""
    key = (scene_idx, id(L))
    cache = ctx.__dict__.setdefault("_life", {})
    st = cache.get(key)
    dur = ctx.dur[scene_idx]
    if st is None:
        rng = random.Random(zlib.crc32(f"{ctx.job.get('id')}/{scene_idx}/{L.get('id')}/life".encode()))
        st = {"phase": rng.uniform(0, 6.28), "yaw": _hold_track(rng, dur, 1.6, 3.4, [0, -8, 8, -15, 15, -22, 22],
                                                                [5, 3, 3, 2, 2, 1, 1]),
              "weight": _hold_track(rng, dur, 3.0, 6.0, [-0.85, -0.45, 0.45, 0.85], [1, 1, 1, 1], first=rng.choice([-0.6, 0.6])),
              "blinks": [], "nods": []}
        b = rng.uniform(0.4, 2.0)                               # blinks: 2.2-5.5 s apart, sometimes double
        while b < dur + 1:
            st["blinks"].append(b)
            if rng.random() < 0.15:
                st["blinks"].append(b + 0.28)
            b += rng.uniform(2.2, 5.5)
        env = ctx.env[scene_idx] if speaking else []
        lead, fps = ctx.lead_of(scene_idx), ctx.fps
        if len(env):                                            # nods on stressed words: strong local peaks of the voice
            srt = sorted(env)
            thr = srt[int(len(srt) * 0.82)] if srt else 1
            last = -9.0
            for k in range(2, len(env) - 2):
                if env[k] >= thr and env[k] == max(env[k - 2:k + 3]) and (k / fps) - last > 0.75:
                    last = k / fps
                    st["nods"].append(lead + last)
        for tt, _ in st["yaw"][1:]:                             # people blink when they turn their head
            if rng.random() < 0.55:
                st["blinks"].append(tt + 0.02)
        cache[key] = st
    calm = float(L.get("calm", 1.0))
    if L.get("turn"):                                           # directed head turns
        tr = [(float(a), float(b)) for a, b in L["turn"]]
        yaw = _track_value([(0.0, tr[0][1])] + tr, t, 0.35)
    elif L.get("look_at") is not None:
        yaw = max(-32, min(32, (float(L["look_at"]) - float(L.get("x", 0.5))) * 90))
    else:
        yaw = _track_value(st["yaw"], t, 0.32) * calm
    gy, gp, gr, gl = GESTURE_HEAD.get(gesture, (0, 0, 0, 0))
    yaw += gy
    # the eyes get there first: they look toward where the head is going 0.12 s ahead
    yaw_ahead = (_track_value(st["yaw"], t + 0.14, 0.32) * calm + gy) if not L.get("turn") else yaw
    look = (max(-8, min(8, (yaw_ahead - yaw) * 0.55)), 0)
    nod = sum(4.5 * _m.sin(_m.pi * min(1, max(0, (t - n) / 0.32))) for n in st["nods"] if 0 <= t - n < 0.32)
    breath = _m.sin(2 * _m.pi * t / 3.6 + st["phase"])
    pitch = gp + nod * calm + 0.8 * breath
    roll = gr + 1.6 * _m.sin(t * 0.9 + st["phase"]) * calm
    weight = _track_value(st["weight"], t, 0.9)
    body_yaw = 0.35 * (_track_value(st["yaw"], t - 0.18, 0.4) * calm + gy) if not L.get("turn") else 0.35 * yaw
    lean = gl * (1.0 if speaking else 0.5) + (0.12 * nod / 4.5)
    blink = any(0 <= t - b < 0.11 for b in st["blinks"])
    return dict(yaw=yaw, pitch=pitch, roll=roll, body_yaw=body_yaw, breath=breath * calm, weight=weight * calm,
                lean=max(-0.6, min(1.0, lean)), look=look, blink=blink)


def ease_gesture(p):
    """Anticipation dip, quick move, a small overshoot and settle."""
    p = max(0.0, min(1.0, p))
    if p < 0.16:
        return -0.05 * _m.sin(_m.pi * p / 0.16)
    q = (p - 0.16) / 0.84
    s = 1.25
    q -= 1
    return 1 + q * q * ((s + 1) * q + s)


def blend_arms_alive(a_arms, b_arms, p):
    """Like blend_arms, but the hands land after the elbows (overlapping action) on a human ease."""
    ea = sorted(a_arms, key=lambda x: x[0][0])
    eb = sorted(b_arms, key=lambda x: x[0][0])
    pe, pw = ease_gesture(p), ease_gesture(max(0.0, (p - 0.1) / 0.9))
    out = []
    for (s1, e1, w1, k1, f1), (s2, e2, w2, k2, f2) in zip(ea, eb):
        out.append((_lerp(s1, s2, ease(p)), _lerp(e1, e2, pe), _lerp(w1, w2, pw), k1 if p < 0.5 else k2, f1 if p < 0.5 else f2))
    order = a_arms if p < 0.5 else b_arms
    side = {round(x[0][0]) > 300: x for x in out}
    return [side[round(o[0][0]) > 300] for o in order]


def arms_alive(r, tr, t, breath=0.0):
    """(arms, gesture) with the living ease, plus a breath of drift in the hands so they are never frozen."""
    idx = 0
    for i, (ts, _) in enumerate(tr):
        if t >= ts:
            idx = i
    g = tr[idx][1]
    tgt = r.ARMS[r.BASES[g][0]]
    T = TRANSITION * 1.25
    if idx > 0 and t - tr[idx][0] < T:
        prev = r.ARMS[r.BASES[tr[idx - 1][1]][0]]
        arms = blend_arms_alive(prev, tgt, (t - tr[idx][0]) / T)
    else:
        arms = tgt
    d = 2.2 * breath
    arms = [(sh, (el[0], el[1] - d * 0.5), (wr[0] + 0.6 * _m.sin(t * 1.3 + sh[0]), wr[1] - d), k, f) for sh, el, wr, k, f in arms]
    return arms, g
