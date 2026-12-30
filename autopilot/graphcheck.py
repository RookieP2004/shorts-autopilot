"""The graphics checklist (owner, 2026-12-25: "not only adding the art style is good, adding it properly is the best
thing ... check the motion, the texture, the lighting, everything needed according to the graphic ... also according to
the hot words and buzzwords that suit this Short best, and the other graphical things like lighting, saturation, colour
hue, colour grading, texture: what improves and what decreases the graphical quality").

`python -m autopilot graphcheck jobs/<id>/job.json jobs/<id>/out/final.mp4 [--plan jobs/<id>/plan.json]`

For every shot it builds a checklist from three places and measures what it can from the frames:

1. The style's own needs: its light kind (physical 3D, layered paper, painted, emissive, film, flat graphic, dream) sets
   targets for exposure, contrast, saturation, grain or paper texture, bloom, vignette, depth of field, warm-key /
   cool-shadow grading and motion energy. The style comes from the production plan (plan.json, `autopilot plan`), else
   from the scene itself (blender plate, look, treat, night look).
2. The Short's hot words: the words the plan attached to the chosen styles (Soft shadows, Emission + bloom, Film grain,
   Particle system, Depth of field, Push in, Tilt-shift ...). Each one is measured when a frame can show it (bloom halo,
   grain, particles, defocus, camera move) or becomes an eye question on the sheet.
3. Picture quality for every shot, whatever the style: clipped highlights, crushed shadows, washed-out or neon-burnt
   colour, colour cast, grade jumps between shots, softness, noise, banding, compression blocks, flat "plastic" CG with
   no texture, static stretches, stutter, and whether Ved sits in the light of his set (not pasted on: matching
   brightness and saturation, a contact shadow under his feet).

Writes jobs/<id>/out/graphcheck.json and out/graphcheck.jpg (every shot, its frame, each check green / amber / red) and
prints a `graphics:` line. The run opens the sheet with Read, fixes every red, and answers qa.json's graphics question.
What raises or lowers picture quality, item by item, is in docs/graphics-checklist.md.
"""
import json
import math
import os
import subprocess

import cv2
import numpy as np

W, H, FPS = 270, 480, 10

# targets per light kind: mean luma, min contrast (p95-p5), saturation mean range, texture/grain, bloom, vignette
KIND = {
    "physical-3d":   dict(luma=(0.30, 0.68), contrast=0.42, sat=(0.18, 0.62), texture=(4.0, None), grain=None,
                          bloom=None, vignette=None, warm_key=True, dof=True, motion=(1.2, 14)),
    "layered-paper": dict(luma=(0.40, 0.80), contrast=0.32, sat=(0.15, 0.58), texture=(5.0, None), grain=(1.2, None),
                          bloom=False, vignette=None, warm_key=None, dof=None, motion=(0.8, 12)),
    "painted":       dict(luma=(0.30, 0.78), contrast=0.34, sat=(0.15, 0.62), texture=(6.0, None), grain=None,
                          bloom=None, vignette=None, warm_key=True, dof=None, motion=(0.8, 12)),
    "emissive":      dict(luma=(0.05, 0.38), contrast=0.45, sat=(0.20, 0.85), texture=(2.0, None), grain=None,
                          bloom=True, vignette=None, warm_key=None, dof=None, motion=(1.2, 16)),
    "film-archival": dict(luma=(0.22, 0.66), contrast=0.40, sat=(0.0, 0.30), texture=(3.0, None), grain=(1.5, None),
                          bloom=None, vignette=True, warm_key=None, dof=None, motion=(0.8, 14)),
    "flat-graphic":  dict(luma=(0.25, 0.85), contrast=0.35, sat=(0.22, 0.85), texture=(0.0, None), grain=(None, 2.5),
                          bloom=False, vignette=None, warm_key=None, dof=None, motion=(1.0, 16)),
    "dream":         dict(luma=(0.45, 0.88), contrast=0.20, sat=(0.10, 0.52), texture=(0.0, None), grain=None,
                          bloom=True, vignette=None, warm_key=None, dof=None, motion=(0.6, 10)),
}
TREAT_KIND = {"newsreel": "film-archival", "silent": "film-archival", "vhs": "film-archival", "crt": "emissive",
              "dither": "flat-graphic", "pixel": "flat-graphic", "riso": "layered-paper", "halftone": "layered-paper",
              "woodcut": "layered-paper", "watercolor": "painted", "thermal": "emissive", "xray": "emissive",
              "nightvision": "emissive", "toon": "flat-graphic", "blueprint": "flat-graphic", "tiltshift": "physical-3d"}

# hot words a frame can show, and how
MEASURABLE = {
    "emission + bloom": "bloom", "bloom": "bloom", "neon glow": "bloom", "emissive": "bloom", "backlight halo": "bloom",
    "film grain": "grain", "paper grain": "texture", "fibres": "texture", "brush strokes": "texture",
    "procedural textures": "texture", "displacement mapping": "texture", "knitted world": "texture",
    "particle system": "particles", "dust": "particles",
    "depth of field": "dof", "bokeh": "dof", "rack focus": "dof", "tilt-shift": "dof", "tiny world": "dof",
    "change focus": "dof",
    "vignette": "vignette", "chiaroscuro": "contrast_hi", "night": "dark", "golden hour": "warm",
    "sunset": "warm", "candlelight": "warm", "firelight": "warm", "blue hour": "cool", "underwater": "cool",
    "push in": "zoom", "pull back": "zoom", "dolly zoom": "zoom", "pan": "pan", "track": "pan", "whip pan": "pan",
    "fly through": "zoom", "orbit": "pan", "handheld": "shake", "locked": "still_cam", "locked off": "still_cam",
}
EYES = {
    "soft shadows": "Are shadow edges soft (no hard aliased edges) and do objects sit on contact shadows?",
    "ambient occlusion": "Do creases, corners and contact points darken softly, so objects feel grounded?",
    "planar reflection": "Is there a clean, slightly blurred reflection on the floor or water?",
    "volumetric lighting": "Can you see light shafts or haze in the air, behind the subject?",
    "god rays": "Can you see light shafts breaking through, behind the subject?",
    "fractal trees": "Do branching trees or veins have fine, natural branching (not copies)?",
    "alpha masking": "Do masked reveals have clean edges (no fringes, no hard pixel steps)?",
    "flow map": "Does water, smoke or texture flow smoothly in one believable direction?",
    "rim light": "Does the hero (and Ved) have a thin bright edge separating him from the background?",
    "subsurface scattering": "Do skin, wax, leaves or marble glow softly where light passes through?",
    "caustics": "Are there dancing light patterns where light passes through water or glass?",
    "squash and stretch": "Do bouncing things squash on impact and stretch in flight?",
    "anticipation": "Does each big move start with a small wind-up the other way?",
    "overshoot": "Do things overshoot their stop a little and settle?",
    "follow-through": "Do loose parts (hair, coat tails, cloth, tails) keep moving after the body stops?",
    "match cut": "Does the shape or position carry across the cut, so the eye stays put?",
    "morph": "Does one look melt into the next without a flash, jump or dark frame?",
}


def _read(video):
    cmd = ["ffmpeg", "-loglevel", "error", "-i", video, "-vf", f"fps={FPS},scale={W}:{H}", "-f", "rawvideo",
           "-pix_fmt", "bgr24", "-"]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)


def _full(video, t):
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", f"{t:.2f}", "-i", video, "-frames:v", "1",
                          "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True).stdout
    probe = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                            "-of", "csv=p=0", video], capture_output=True, text=True).stdout.strip().split(",")
    w, h = int(probe[0]), int(probe[1])
    return np.frombuffer(raw[: w * h * 3], np.uint8).reshape(h, w, 3) if len(raw) >= w * h * 3 else None


def shots_from_cuts(fr):
    d = [0.0] + [float(np.mean(cv2.absdiff(fr[i], fr[i - 1]))) for i in range(1, len(fr))]
    med = np.median(d) + 1e-3
    cuts = [0] + [i for i in range(1, len(d)) if d[i] > max(28, 6 * med)] + [len(fr)]
    out = []
    for a, b in zip(cuts, cuts[1:]):
        if b - a >= 3:
            out.append((a / FPS, b / FPS))
    return out


# ---------------------------------------------------------------- frame measures

def measure(img):
    """One frame (BGR uint8) -> picture-quality numbers."""
    f = img.astype(np.float32) / 255
    lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB).astype(np.float32)
    L, A, B = lab[..., 0] / 255, lab[..., 1] - 128, lab[..., 2] - 128
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    S, Hh = hsv[..., 1] / 255, hsv[..., 0].astype(np.float32) * 2
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    g = gray.astype(np.float32)
    lap = cv2.Laplacian(gray, cv2.CV_32F)
    loc_sd = cv2.GaussianBlur((g - cv2.GaussianBlur(g, (0, 0), 1.2)) ** 2, (0, 0), 3) ** 0.5
    edges = cv2.Canny(gray, 60, 150) > 0
    flat = (loc_sd < 6) & ~cv2.dilate(edges.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool)
    hp = g - cv2.GaussianBlur(g, (0, 0), 1.0)                 # finest detail: grain / noise
    mid = cv2.GaussianBlur(g, (0, 0), 1.5) - cv2.GaussianBlur(g, (0, 0), 4)   # paper, brush, fabric scale
    lo, hi = np.percentile(L, [5, 95])
    bright = L > np.percentile(L, 90)
    dark = L < np.percentile(L, 25)
    hist = np.histogram(Hh[S > 0.15], bins=18, range=(0, 360))[0].astype(np.float32)
    p = hist / max(1, hist.sum())
    ent = float(-(p[p > 0] * np.log2(p[p > 0])).sum()) if hist.sum() else 0.0
    # bloom: very bright cores with a soft halo around them
    core = (L > 0.93).astype(np.uint8)
    bloom = 0.0
    if core.sum() > 20:
        ring = cv2.dilate(core, np.ones((9, 9), np.uint8)) - core
        far = cv2.dilate(core, np.ones((25, 25), np.uint8)) - cv2.dilate(core, np.ones((13, 13), np.uint8))
        if ring.sum() and far.sum():
            bloom = float(L[ring > 0].mean() / max(0.05, L[far > 0].mean()))
    h3, w3 = L.shape[0] // 3, L.shape[1] // 3
    centre = L[h3:2 * h3, w3:2 * w3].mean()
    corners = np.mean([L[:h3 // 2, :w3 // 2].mean(), L[:h3 // 2, -w3 // 2:].mean(),
                       L[-h3 // 2:, :w3 // 2].mean(), L[-h3 // 2:, -w3 // 2:].mean()])
    top = float(np.var(lap[: L.shape[0] // 3]))
    middle = float(np.var(lap[L.shape[0] // 3: 2 * L.shape[0] // 3]))
    # banding: smooth areas made of a few flat steps
    dx = np.abs(np.diff(g, axis=1))[:, :-0 or None]
    fm = flat[:, 1:]
    band = 0.0
    if fm.sum() > 2000:
        z = (dx[fm] == 0).mean()
        st = ((dx[fm] >= 1) & (dx[fm] <= 3)).mean()
        band = float(z * min(1.0, st * 25)) if z > 0.80 else 0.0
    return {
        "luma": float(L.mean()), "contrast": float(hi - lo), "clip_hi": float((L > 0.985).mean()),
        "crush": float((L < 0.02).mean()), "sat": float(S.mean()), "sat_p95": float(np.percentile(S, 95)),
        "burnt": float(((S > 0.92) & (hsv[..., 2] > 200)).mean()), "hue_entropy": ent,
        "cast_a": float(A[(L > 0.25) & (L < 0.75)].mean()) if ((L > 0.25) & (L < 0.75)).any() else 0.0,
        "cast_b": float(B[(L > 0.25) & (L < 0.75)].mean()) if ((L > 0.25) & (L < 0.75)).any() else 0.0,
        "warm_split": float(B[bright].mean() - B[dark].mean()),   # >0: warm highlights, cool shadows
        "sharp": float(np.var(lap)), "grain": float(hp[flat].std()) if flat.sum() > 500 else 0.0,
        "texture": float(np.abs(mid[~edges]).mean()), "bloom": bloom, "vignette": float(corners / max(0.02, centre)),
        "dof": float(middle / max(1.0, top)), "banding": band,
    }


def blockiness(full):
    """JPEG/H.264 8x8 blocks: edge energy on block borders vs inside."""
    g = cv2.cvtColor(full, cv2.COLOR_BGR2GRAY).astype(np.float32)
    d = np.abs(np.diff(g, axis=1))
    on = d[:, 7::8].mean()
    off = np.delete(d, np.s_[7::8], axis=1).mean()
    return float(on / max(0.5, off))


def motion(fr):
    if len(fr) < 2:
        return {"energy": 0.0, "static_s": 0.0, "dupes": 0.0, "cam": 0.0, "zoom": 0.0, "shake": 0.0, "particles": 0.0}
    d = np.array([float(np.mean(cv2.absdiff(fr[i], fr[i - 1]))) for i in range(1, len(fr))])
    run, best = 0, 0
    for v in d:
        run = run + 1 if v < 0.25 else 0
        best = max(best, run)
    shifts, zooms = [], []
    for i in range(1, len(fr)):
        a = cv2.cvtColor(fr[i - 1], cv2.COLOR_BGR2GRAY).astype(np.float32)
        b = cv2.cvtColor(fr[i], cv2.COLOR_BGR2GRAY).astype(np.float32)
        (sx, sy), _ = cv2.phaseCorrelate(a, b)
        shifts.append(math.hypot(sx, sy))
        ca = a[H // 4: 3 * H // 4, W // 4: 3 * W // 4]
        cb = cv2.resize(b, None, fx=1.02, fy=1.02)[H // 4: 3 * H // 4 + 0, W // 4: 3 * W // 4]
        cb = cb[: ca.shape[0], : ca.shape[1]]
        zooms.append(float(np.mean(np.abs(ca - cb)) < np.mean(np.abs(ca - b[H // 4: 3 * H // 4, W // 4: 3 * W // 4]))))
    sh = np.array(shifts)
    # particles: many small bright blobs that move
    diff = cv2.absdiff(fr[-1], fr[-2]).max(axis=2)
    n, _, stats, _ = cv2.connectedComponentsWithStats((diff > 40).astype(np.uint8))
    small = int(((stats[1:, 4] >= 2) & (stats[1:, 4] <= 30)).sum()) if n > 1 else 0
    return {"energy": float(d.mean()), "static_s": best / FPS, "dupes": float((d < 0.05).mean()),
            "cam": float(np.median(sh)), "zoom": float(np.mean(zooms)), "shake": float(np.std(np.diff(sh))) if len(sh) > 2 else 0.0,
            "particles": float(small)}


def ved_fit(img, box):
    """Is Ved lit like his set? box = (x0, y0, x1, y1) in 0..1. Compares him with the set around him."""
    h, w = img.shape[:2]
    x0, y0, x1, y1 = int(box[0] * w), int(box[1] * h), int(box[2] * w), int(box[3] * h)
    x0, x1, y0, y1 = max(0, x0), min(w, x1), max(0, y0), min(h, y1)
    if x1 - x0 < 8 or y1 - y0 < 16:
        return None
    lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB).astype(np.float32)
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV).astype(np.float32)
    inner = (slice(y0 + (y1 - y0) // 6, y1 - (y1 - y0) // 6), slice(x0 + (x1 - x0) // 4, x1 - (x1 - x0) // 4))
    pad = int(0.08 * w)
    around = np.zeros(img.shape[:2], bool)
    around[max(0, y0 - pad): min(h, y1 + pad), max(0, x0 - pad): min(w, x1 + pad)] = True
    around[y0:y1, x0:x1] = False
    if around.sum() < 50:
        return None
    feet = lab[min(h - 1, y1 - 2): min(h, y1 + int(0.02 * h)), x0:x1, 0]
    beside = lab[min(h - 1, y1 - 2): min(h, y1 + int(0.02 * h)), max(0, x0 - pad): x0, 0]
    return {"luma_gap": float((lab[inner][..., 0].mean() - lab[around][..., 0].mean()) / 255),
            "sat_gap": float((hsv[inner][..., 1].mean() - hsv[around][..., 1].mean()) / 255),
            "contact_shadow": float((beside.mean() - feet.mean()) / 255) if feet.size and beside.size else 0.0}


# ---------------------------------------------------------------- the checklist

def _style_for_scene(scene, plan_beat=None):
    if plan_beat:
        return plan_beat.get("light", {}).get("kind"), plan_beat
    tr = scene.get("treat")
    if isinstance(tr, dict):                       # {"type": "riso", "amount": 0.22} as well as "riso"
        tr = tr.get("type")
    if tr in TREAT_KIND:
        return TREAT_KIND[tr], None
    types = [l.get("type") for l in scene.get("layers", [])]
    if scene.get("look") == "night":
        return "emissive", None
    if "look" in types and "blender" not in types:
        return "flat-graphic", None
    return "physical-3d", None


def _ved_box(scene):
    for l in scene.get("layers", []):
        if l.get("type") == "character" and l.get("id") == "ved":
            h = float(l.get("h", 0.4))
            x, y = float(l.get("x", 0.5)), float(l.get("y", 0.68))
            # the renderer places a character by its centre: feet at y + 0.485 h (scene.py ground shadow), head at y - 0.5 h
            return (x - h * 0.22, max(0.0, y - h * 0.5), x + h * 0.22, min(1.0, y + h * 0.485))
    return None


def _mark(ok, warn=False):
    return "pass" if ok else ("warn" if warn else "fail")


def check_shot(fr, full, kind, hot_words, ved_box, prev=None):
    """fr: the shot's low-res frames; full: one full-size frame. Returns (items, numbers)."""
    T = KIND.get(kind, KIND["physical-3d"])
    picks = [fr[len(fr) // 4], fr[len(fr) // 2], fr[3 * len(fr) // 4]] if len(fr) >= 4 else list(fr)
    ms = [measure(p) for p in picks]
    m = {k: float(np.mean([x[k] for x in ms])) for k in ms[0]}
    mo = motion(fr)
    items = []
    add = lambda group, name, status, value, want: items.append(
        {"group": group, "check": name, "status": status, "value": value, "want": want})
    # 1. the style's own needs
    lo, hi = T["luma"]
    add("style", "exposure for this light", _mark(lo <= m["luma"] <= hi, abs(m["luma"] - (lo + hi) / 2) < (hi - lo)),
        round(m["luma"], 2), f"{lo}-{hi}")
    add("style", "contrast (light shapes the shot)", _mark(m["contrast"] >= T["contrast"], m["contrast"] >= T["contrast"] * 0.8),
        round(m["contrast"], 2), f">= {T['contrast']}")
    slo, shi = T["sat"]
    add("style", "saturation for this style", _mark(slo <= m["sat"] <= shi, slo * 0.8 <= m["sat"] <= shi * 1.15),
        round(m["sat"], 2), f"{slo}-{shi}")
    tlo, _ = T["texture"]
    if tlo:
        add("style", "surface texture (not plastic)", _mark(m["texture"] >= tlo, m["texture"] >= tlo * 0.75),
            round(m["texture"], 1), f">= {tlo}")
    if T["grain"]:
        glo, ghi = T["grain"]
        ok = (glo is None or m["grain"] >= glo) and (ghi is None or m["grain"] <= ghi)
        add("style", "grain / noise for this style", _mark(ok, True), round(m["grain"], 2),
            f">= {glo}" if glo else f"<= {ghi}")
    if T["bloom"] is True:
        add("style", "glow around bright parts (bloom)", _mark(m["bloom"] >= 1.12, m["bloom"] >= 1.05), round(m["bloom"], 2), ">= 1.12")
    if T["vignette"]:
        add("style", "darker corners (vignette)", _mark(m["vignette"] <= 0.88, m["vignette"] <= 0.95), round(m["vignette"], 2), "<= 0.88")
    if T["warm_key"]:                                     # amber when shadows are as warm as the light: flat, not wrong
        add("style", "warm key / cool shadows grade", _mark(m["warm_split"] >= 2.0, m["warm_split"] >= -25),
            round(m["warm_split"], 1), ">= 2 (Lab b*)")
    mlo, mhi = T["motion"]
    add("style", "motion energy for this style", _mark(mlo <= mo["energy"] <= mhi, mo["energy"] >= mlo * 0.6),
        round(mo["energy"], 2), f"{mlo}-{mhi}")
    # 2. the Short's hot words
    eyes = []
    for wd in hot_words:
        key = MEASURABLE.get(wd.lower())
        if key == "bloom":
            add("hot word", wd, _mark(m["bloom"] >= 1.10, m["bloom"] >= 1.04), round(m["bloom"], 2), "halo >= 1.10")
        elif key == "grain":
            add("hot word", wd, _mark(m["grain"] >= 1.2, m["grain"] >= 0.8), round(m["grain"], 2), ">= 1.2")
        elif key == "texture":
            add("hot word", wd, _mark(m["texture"] >= 5.0, m["texture"] >= 3.5), round(m["texture"], 1), ">= 5")
        elif key == "particles":
            add("hot word", wd, _mark(mo["particles"] >= 12, mo["particles"] >= 5), int(mo["particles"]), ">= 12 moving specks")
        elif key == "dof":
            add("hot word", wd, _mark(m["dof"] >= 1.6, m["dof"] >= 1.2), round(m["dof"], 2), "sharp subject / soft back >= 1.6")
        elif key == "vignette":
            add("hot word", wd, _mark(m["vignette"] <= 0.88, m["vignette"] <= 0.95), round(m["vignette"], 2), "<= 0.88")
        elif key == "contrast_hi":
            add("hot word", wd, _mark(m["contrast"] >= 0.7, m["contrast"] >= 0.55), round(m["contrast"], 2), ">= 0.7")
        elif key == "dark":
            add("hot word", wd, _mark(m["luma"] <= 0.32, m["luma"] <= 0.42), round(m["luma"], 2), "<= 0.32")
        elif key == "warm":
            add("hot word", wd, _mark(m["cast_b"] >= 6, m["cast_b"] >= 2), round(m["cast_b"], 1), "b* >= 6")
        elif key == "cool":
            add("hot word", wd, _mark(m["cast_b"] <= -4, m["cast_b"] <= 0), round(m["cast_b"], 1), "b* <= -4")
        elif key in ("zoom", "pan"):
            moving = mo["cam"] >= 0.15 or mo["zoom"] >= 0.5
            add("hot word", wd, _mark(moving, mo["energy"] >= 1.0), round(mo["cam"], 2), "camera moves")
        elif key == "shake":
            add("hot word", wd, _mark(mo["shake"] >= 0.15, True), round(mo["shake"], 2), "small irregular shake")
        elif key == "still_cam":
            add("hot word", wd, _mark(mo["cam"] < 0.15, mo["cam"] < 0.4), round(mo["cam"], 2), "camera still")
        elif wd.lower() in EYES:
            eyes.append(f"{wd}: {EYES[wd.lower()]}")
        else:
            eyes.append(f"{wd}: is it visible in this shot, and done well?")
    # 3. picture quality, any style
    add("quality", "no blown highlights", _mark(m["clip_hi"] <= 0.03, m["clip_hi"] <= 0.06), round(m["clip_hi"], 3), "<= 3% of frame")
    crush_max = 0.30 if kind == "emissive" else 0.06
    add("quality", "no crushed shadows", _mark(m["crush"] <= crush_max, m["crush"] <= crush_max * 1.6), round(m["crush"], 3), f"<= {crush_max:.0%}")
    add("quality", "colour not burnt / neon-clipped", _mark(m["burnt"] <= 0.04, m["burnt"] <= 0.08), round(m["burnt"], 3), "<= 4% of frame")
    if kind not in ("film-archival",):
        add("quality", "colour not washed out", _mark(m["sat_p95"] >= 0.35, m["sat_p95"] >= 0.25), round(m["sat_p95"], 2), "p95 sat >= 0.35")
        cast = math.hypot(m["cast_a"], m["cast_b"])
        meant = any(MEASURABLE.get(w.lower()) in ("warm", "cool") for w in hot_words) or kind in ("emissive", "dream")
        add("quality", "no accidental colour cast", _mark(cast <= (40 if meant else 22), cast <= (55 if meant else 40)),
            round(cast, 1), f"<= {40 if meant else 22} (Lab a*b* in midtones)")
    add("quality", "colour harmony (not a rainbow mess)", _mark(m["hue_entropy"] <= 3.4, m["hue_entropy"] <= 3.8),
        round(m["hue_entropy"], 2), "hue spread <= 3.4 bits")
    sharp_min = 15 if kind in ("dream",) else 40
    add("quality", "sharp enough (not soft / upscaled)", _mark(m["sharp"] >= sharp_min, m["sharp"] >= sharp_min * 0.6),
        round(m["sharp"], 0), f">= {sharp_min}")
    if not (T["grain"] and T["grain"][0]):
        add("quality", "no muddy noise", _mark(m["grain"] <= 3.0, m["grain"] <= 4.5), round(m["grain"], 2), "<= 3")
    add("quality", "no colour banding", _mark(m["banding"] <= 0.25, m["banding"] <= 0.45), round(m["banding"], 2), "<= 0.25")
    if full is not None:
        b = blockiness(full)
        add("quality", "no compression blocks", _mark(b <= 1.25, b <= 1.45), round(b, 2), "<= 1.25")
    add("quality", "nothing frozen for long", _mark(mo["static_s"] <= 1.2, mo["static_s"] <= 1.8), round(mo["static_s"], 1), "<= 1.2 s")
    add("quality", "smooth motion (no stutter)", _mark(mo["dupes"] <= 0.25 or mo["energy"] < 0.3, mo["dupes"] <= 0.4),
        round(mo["dupes"], 2), "<= 25% repeated frames")
    if prev is not None:                                  # only within the same kind of look; a style jump may jolt
        jump = math.hypot(m["cast_a"] - prev["cast_a"], m["cast_b"] - prev["cast_b"])
        same = prev.get("_kind") == kind
        add("quality", "grade continues from the last shot", _mark(jump <= 14 or not same, jump <= 22 or not same),
            round(jump, 1), "<= 14 within the same look")
    m["_kind"] = kind
    if ved_box:
        vf = ved_fit(picks[len(picks) // 2], ved_box)
        if vf:
            add("Ved", "Ved as bright as his set", _mark(abs(vf["luma_gap"]) <= 0.18, abs(vf["luma_gap"]) <= 0.28),
                round(vf["luma_gap"], 2), "within 0.18")
            add("Ved", "Ved's colour as rich as his set", _mark(abs(vf["sat_gap"]) <= 0.22, abs(vf["sat_gap"]) <= 0.32),
                round(vf["sat_gap"], 2), "within 0.22")
            if ved_box[3] < 0.97:
                add("Ved", "contact shadow under his feet", _mark(vf["contact_shadow"] >= 0.03, vf["contact_shadow"] >= 0.0),
                    round(vf["contact_shadow"], 3), ">= 0.03 darker")
    return items, eyes, m


def run(job_path, video, plan_path=None, out_dir=None):
    job = json.load(open(job_path))
    jd = os.path.dirname(job_path)
    out_dir = out_dir or os.path.join(jd, "out")
    os.makedirs(out_dir, exist_ok=True)
    plan = json.load(open(plan_path)) if plan_path and os.path.exists(plan_path) else None
    if not plan and os.path.exists(os.path.join(jd, "plan.json")):
        plan = json.load(open(os.path.join(jd, "plan.json")))
    fr = _read(video)
    scenes = job["scenes"]
    rj = os.path.join(out_dir, "render.json")
    starts = json.load(open(rj)).get("scene_starts") if os.path.exists(rj) else None
    if starts and len(starts) == len(scenes):
        ends = starts[1:] + [len(fr) / FPS]
        spans = list(zip(starts, ends))
        mapped = list(range(len(scenes)))
    else:                                               # no timing: find the cuts and give shots to scenes in order
        spans = shots_from_cuts(fr)
        mapped = [min(len(scenes) - 1, int(i * len(scenes) / max(1, len(spans)))) for i in range(len(spans))]
    beats = (plan or {}).get("beats") or []
    hot_all = (plan or {}).get("hot_words") or []
    report, prev = [], None
    for n, ((a, b), si) in enumerate(zip(spans, mapped)):
        seg = fr[int(a * FPS): max(int(a * FPS) + 1, int(b * FPS))]
        if len(seg) < 2:
            continue
        beat = beats[min(len(beats) - 1, int(si * len(beats) / len(scenes)))] if beats else None
        kind, _ = _style_for_scene(scenes[si], beat)
        kind = kind or "physical-3d"
        if not beat:                                      # a dark look over space or night: judge it as emissive
            mid = cv2.cvtColor(seg[len(seg) // 2], cv2.COLOR_BGR2LAB)[..., 0] / 255
            if mid.mean() < 0.22 and (mid < 0.05).mean() > 0.25:
                kind = "emissive"
        words = list(dict.fromkeys((beat or {}).get("light", {}).get("techniques", []) + (beat or {}).get("hot_words", [])
                                   + scenes[si].get("hot_words", [])
                                   + ([w for w in hot_all if w] if not beat else [])))
        full = _full(video, (a + b) / 2)
        items, eyes, m = check_shot(seg, full, kind, words, _ved_box(scenes[si]), prev)
        prev = m
        report.append({"shot": n, "scene": si, "start": round(a, 2), "end": round(b, 2), "kind": kind,
                       "style": (beat or {}).get("style", {}).get("name") if beat else scenes[si].get("treat") or "house",
                       "items": items, "eyes": eyes})
    fails = sum(1 for r in report for it in r["items"] if it["status"] == "fail")
    warns = sum(1 for r in report for it in r["items"] if it["status"] == "warn")
    total = sum(len(r["items"]) for r in report)
    res = {"shots": report, "fails": fails, "warns": warns, "checks": total, "pass": fails == 0}
    with open(os.path.join(out_dir, "graphcheck.json"), "w") as f:
        json.dump(res, f, indent=1)
    sheet(video, report, os.path.join(out_dir, "graphcheck.jpg"))
    return res


def sheet(video, report, path, cols=3):
    from PIL import Image, ImageDraw, ImageFont
    try:
        font = ImageFont.truetype("fonts/Manrope-Variable.ttf", 15)
        bold = ImageFont.truetype("fonts/Manrope-Variable.ttf", 18)
    except OSError:
        font = bold = ImageFont.load_default()
    tw, th = 216, 384
    rowh = max(th, 26 + 19 * max((len(r["items"]) + len(r["eyes"]) for r in report), default=1))
    cw = tw + 430
    rows = math.ceil(len(report) / cols)
    img = Image.new("RGB", (cols * cw, rows * (rowh + 16) + 10), (16, 18, 22))
    d = ImageDraw.Draw(img)
    colr = {"pass": (95, 212, 166), "warn": (240, 190, 80), "fail": (255, 96, 80)}
    for k, r in enumerate(report):
        x, y = (k % cols) * cw + 8, (k // cols) * (rowh + 16) + 8
        f = _full(video, (r["start"] + r["end"]) / 2)
        if f is not None:
            img.paste(Image.fromarray(cv2.cvtColor(cv2.resize(f, (tw, th)), cv2.COLOR_BGR2RGB)), (x, y))
        tx = x + tw + 10
        d.text((tx, y), f"shot {r['shot']}  {r['start']:.1f}-{r['end']:.1f}s  {r['kind']}", fill=(242, 237, 228), font=bold)
        yy = y + 24
        for it in r["items"]:
            d.ellipse((tx, yy + 4, tx + 10, yy + 14), fill=colr[it["status"]])
            d.text((tx + 16, yy), f"{it['group'][:7]:7s} {it['check'][:34]}: {it['value']} ({it['want']})"[:62],
                   fill=(225, 225, 225), font=font)
            yy += 19
        for e in r["eyes"]:
            d.text((tx, yy), ("eye  " + e)[:64], fill=(170, 190, 255), font=font)
            yy += 19
    img.save(path, quality=85)
    return path


def line(res):
    worst = {}
    for r in res["shots"]:
        for it in r["items"]:
            if it["status"] == "fail":
                worst[it["check"]] = worst.get(it["check"], 0) + 1
    top = ", ".join(f"{k} x{v}" for k, v in sorted(worst.items(), key=lambda x: -x[1])[:3])
    return (f"graphics: {'PASS' if res['pass'] else 'FIX'}  {res['checks'] - res['fails'] - res['warns']}/{res['checks']} "
            f"checks green, {res['warns']} amber, {res['fails']} red" + (f"; most red: {top}" if top else ""))


def main(argv):
    import argparse
    ap = argparse.ArgumentParser(prog="autopilot graphcheck")
    ap.add_argument("job")
    ap.add_argument("video")
    ap.add_argument("--plan")
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    res = run(a.job, a.video, a.plan, a.out)
    print(line(res))
    print(f"sheet: {os.path.join(a.out or os.path.join(os.path.dirname(a.job), 'out'), 'graphcheck.jpg')}")
    return 0 if res["pass"] else 4
