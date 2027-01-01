"""World 3: the blood, under a bright-field microscope (Style Atlas lemo:microscope, 'Under the Microscope':
a round field stop, pale warm plasma, translucent red cells with pale centres, white cells stained lilac with purple
lobed nuclei, a thin depth of field, a slide that drifts as the stage is moved, faint chromatic fringes at the edge).
One continuous slide (global time g from the reveal) cut into six shots:
 s06 a lone white cell waits among the red cells (slow push: the fight starts later)
 s07 the last alcohol (amber specks) fades out of the plasma
 s08 the white cells wake: violet stain pulses ring out (Ved reports from beside the slide)
 s09 they pour signal specks (cytokines) into the blood
 s10 a flu virus drifts in and makes the same specks (same kind of signal)
 s11 the plasma clouds with signals: the ache and the fog (the cells stay sharp)
Illustrative: sizes and numbers exaggerated for clarity (plated in the edit)."""
import math

import cv2
import numpy as np

from kit import W, H, FPS, TIMING, hexc, noise, ease, ease_out, lerp, camera

T0 = TIMING["scenes"][6]["start"]
rng = np.random.default_rng(21)
N_RBC = 95
RBC = np.c_[rng.uniform(-200, W + 200, N_RBC), rng.uniform(-200, H + 200, N_RBC), rng.uniform(34, 50, N_RBC),
            rng.uniform(0, 6.28, N_RBC), rng.uniform(0.75, 1.25, N_RBC), rng.uniform(0.6, 1.0, N_RBC)]
WBC = [(W * 0.42, H * 0.46, 118, 1), (W * 0.78, H * 0.26, 96, 2), (W * 0.2, H * 0.74, 100, 3), (W * 0.7, H * 0.7, 90, 4),
       (W * 0.15, H * 0.2, 88, 5)]
ALC = np.c_[rng.uniform(0, W, 160), rng.uniform(0, H, 160), rng.uniform(0, 6.28, 160)]
PLASMA = None
FLOW = np.array([34.0, 14.0])            # px/s the slide drifts (the stage moving / the flow)


def _plasma():
    global PLASMA
    if PLASMA is None:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        base = np.zeros((H, W, 3), np.float32) + hexc("#f1e6d6")
        n = noise(H, W, 90, 22, 4)
        base += (n[..., None] - 0.5) * np.array([10, 14, 8], np.float32)
        r = np.sqrt((xx - W / 2) ** 2 + ((yy - H / 2) * 0.62) ** 2) / (W * 0.66)
        stop = np.clip((r - 0.92) / 0.08, 0, 1)                      # the field stop
        PLASMA = (base, stop.astype(np.float32), r.astype(np.float32))
    return PLASMA


def _rbc_sprite(rad):
    s = int(rad * 2 + 8)
    a = np.zeros((s, s), np.float32)
    col = np.zeros((s, s, 3), np.float32)
    yy, xx = np.mgrid[0:s, 0:s].astype(np.float32)
    d = np.sqrt((xx - s / 2) ** 2 + (yy - s / 2) ** 2) / rad
    a = np.clip((1 - d) * rad * 0.9, 0, 1)
    rim = np.exp(-((d - 0.82) / 0.16) ** 2)
    centre = np.exp(-(d / 0.42) ** 2)
    c = hexc("#d8656c") * (1 - 0.35 * centre[..., None]) + hexc("#f0c4bd") * 0.35 * centre[..., None]
    c = c * (1 - 0.18 * rim[..., None])
    return c, a * (0.88 - 0.25 * centre)


SPR = {}


def _paste(img, spr, alpha, x, y):
    h, w = alpha.shape
    x0, y0 = int(x - w / 2), int(y - h / 2)
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if xa >= xb or ya >= yb:
        return
    sa = alpha[ya - y0:yb - y0, xa - x0:xb - x0, None]
    img[ya:yb, xa:xb] = img[ya:yb, xa:xb] * (1 - sa) + spr[ya - y0:yb - y0, xa - x0:xb - x0] * sa


def _wbc(img, x, y, r, seed, g, wake, lit):
    """a neutrophil: wobbling lilac body with granules, a 3-4 lobed purple nucleus; wake pulses a stain ring"""
    n = 48
    ang = np.linspace(0, 6.283, n, endpoint=False)
    wob = 1 + 0.07 * np.sin(ang * 3 + g * 1.3 + seed) + 0.05 * np.sin(ang * 5 - g * 0.9 + seed * 2) + 0.04 * wake * np.sin(ang * 7 + g * 4)
    pts = np.c_[x + np.cos(ang) * r * wob, y + np.sin(ang) * r * wob].astype(np.int32)
    layer = img.copy()
    cv2.fillPoly(layer, [pts], hexc("#dccbe6").tolist(), cv2.LINE_AA)
    cv2.polylines(layer, [pts], True, hexc("#a88cc4").tolist(), 3, cv2.LINE_AA)
    rr = np.random.default_rng(seed)
    for _ in range(40):                                      # granules
        a, q = rr.uniform(0, 6.28), math.sqrt(rr.uniform(0, 0.8))
        cv2.circle(layer, (int(x + math.cos(a) * q * r * 0.85), int(y + math.sin(a) * q * r * 0.85)), 3,
                   hexc("#b79acb").tolist(), -1, cv2.LINE_AA)
    nuc = hexc("#5b3a8c") if lit < 0.5 else hexc("#4a2a86")
    lobes = 3 + seed % 2
    prev = None
    for k in range(lobes):
        a = k / lobes * 3.6 + seed + g * 0.15
        cx, cy = x + math.cos(a) * r * 0.32, y + math.sin(a) * r * 0.3
        cv2.ellipse(layer, (int(cx), int(cy)), (int(r * 0.26), int(r * 0.2)), math.degrees(a), 0, 360, nuc.tolist(), -1, cv2.LINE_AA)
        if prev is not None:
            cv2.line(layer, prev, (int(cx), int(cy)), nuc.tolist(), int(r * 0.08), cv2.LINE_AA)
        prev = (int(cx), int(cy))
    img[:] = img * 0.12 + layer * 0.88
    if wake > 0:                                              # stain pulses ringing out
        for p in range(3):
            ph = (g * 0.9 + p / 3) % 1
            rad = int(r * (1.1 + ph * 1.6))
            ring = img.copy()
            cv2.circle(ring, (int(x), int(y)), rad, hexc("#7a3fb0").tolist(), 7, cv2.LINE_AA)
            a = wake * (1 - ph) * 0.55
            img[:] = img * (1 - a) + ring * a


def _virus(img, x, y, r, g):
    cv2.circle(img, (int(x), int(y)), int(r), hexc("#3f7a64").tolist(), -1, cv2.LINE_AA)
    cv2.circle(img, (int(x), int(y)), int(r * 0.7), hexc("#5aa083").tolist(), -1, cv2.LINE_AA)
    for k in range(18):
        a = k / 18 * 6.283 + g * 0.3
        cv2.line(img, (int(x + math.cos(a) * r), int(y + math.sin(a) * r)),
                 (int(x + math.cos(a) * r * 1.35), int(y + math.sin(a) * r * 1.35)), hexc("#2e5c4a").tolist(), 6, cv2.LINE_AA)
        cv2.circle(img, (int(x + math.cos(a) * r * 1.38), int(y + math.sin(a) * r * 1.38)), 8, hexc("#c9a23a").tolist(), -1, cv2.LINE_AA)


def _specks(img, src, g, amount, seed, spread=520):
    """cytokine specks streaming out of a source"""
    if amount <= 0:
        return
    rr = np.random.default_rng(seed)
    n = int(70 * amount)
    for k in range(n):
        a = rr.uniform(0, 6.283)
        sp = rr.uniform(60, 180)
        ph = (g * sp / spread + rr.uniform(0, 1)) % 1
        d = src[2] * 1.05 + ph * spread
        x, y = src[0] + math.cos(a) * d, src[1] + math.sin(a) * d
        col = hexc("#3b3fb8") if k % 3 else hexc("#8a3fb8")
        cv2.circle(img, (int(x), int(y)), 6 if k % 4 else 8, col.tolist(), -1, cv2.LINE_AA)


def slide(g, wake=0.0, alc=0.0, sig=0.0, fog=0.0, virus=0.0, focus_cell=0):
    base, stop, r = _plasma()
    img = base.copy()
    off = FLOW * g
    for x, y, rad, a, sp, dep in RBC:                         # red cells drift with the flow
        px = (x + off[0] * sp + 200) % (W + 400) - 200
        py = (y + off[1] * sp + 200) % (H + 400) - 200
        key = int(rad)
        if key not in SPR:
            SPR[key] = _rbc_sprite(key)
        c, al = SPR[key]
        _paste(img, c, al * dep, px, py)
    if alc > 0:                                              # the last alcohol: amber specks
        for x, y, a in ALC:
            px = (x + off[0] * 1.6 + math.sin(g * 2 + a) * 10) % W
            py = (y + off[1] * 1.6 + math.cos(g * 2 + a) * 10) % H
            cv2.circle(img, (int(px), int(py)), 7, (hexc("#c98a2a") * 1.0).tolist(), -1, cv2.LINE_AA)
            cv2.circle(img, (int(px) + 9, int(py) - 4), 5, hexc("#a86a1a").tolist(), -1, cv2.LINE_AA)
        img = base * (1 - alc) + img * alc if alc < 1 else img
    for j, (x, y, rad, seed) in enumerate(WBC):
        px, py = x + off[0] * 0.25, y + off[1] * 0.25
        _specks(img, (px, py, rad), g, sig * (1.0 if j < 3 else 0.6), seed + 40)
    for j, (x, y, rad, seed) in enumerate(WBC):
        px, py = x + off[0] * 0.25, y + off[1] * 0.25
        _wbc(img, px, py, rad, seed, g, wake, wake)
    if virus > 0:
        vx, vy = lerp(W * 1.2, W * 0.72, ease_out(virus)), H * 0.48
        _specks(img, (vx, vy, 110), g, virus * 0.8, 99, 380)
        _virus(img, vx, vy, 110, g)
    if fog > 0:                                              # milky fog in the plasma, cells kept sharp beneath
        fn = noise(H, W, 260, 77, 3)
        drift = np.roll(fn, int(g * 30) % W, axis=1)
        a = (fog * (0.28 + 0.3 * drift))[..., None]
        img = img * (1 - a) + hexc("#f4efe8") * a
    # field stop, faint colour fringe near the edge, vignette
    fringe = np.clip((r - 0.8) / 0.12, 0, 1)
    img[..., 0] *= 1 + 0.05 * fringe
    img[..., 2] *= 1 - 0.05 * fringe
    img = img * (1 - 0.18 * np.clip(r - 0.55, 0, 1)[..., None])
    img = img * (1 - stop[..., None]) + hexc("#2a2530") * stop[..., None]
    img = img + np.random.default_rng(int(g * 30)).normal(0, 2.2, (H, W, 1)).astype(np.float32)
    return img


SHOTS = {"s06": 6, "s07": 7, "s08": 8, "s09": 9, "s10": 10, "s11": 11}


def frame(shot, t, dur):
    k = t / dur
    g = TIMING["scenes"][SHOTS[shot]]["start"] - T0 + t
    if shot == "s06":
        img = slide(g)
        z, fx, fy = lerp(1.45, 1.7, ease(k)), 0.42, 0.46
    elif shot == "s07":
        img = slide(g, alc=1 - ease(np.clip(t / (dur * 0.85), 0, 1)))
        z, fx, fy = lerp(1.05, 1.12, ease(k)), 0.5, 0.5
    elif shot == "s08":
        img = slide(g, wake=ease(np.clip(t / 0.6, 0, 1)))
        z, fx, fy = lerp(1.2, 1.3, ease(k)), lerp(0.36, 0.44, k), 0.42
    elif shot == "s09":
        img = slide(g, wake=1.0, sig=ease(np.clip(t / 1.2, 0, 1)))
        z, fx, fy = lerp(1.0, 1.08, ease(k)), 0.5, lerp(0.5, 0.46, k)
    elif shot == "s10":
        img = slide(g, wake=1.0, sig=1.0, virus=np.clip(t / 1.3, 0, 1))
        z, fx, fy = lerp(1.08, 1.16, ease(k)), lerp(0.55, 0.62, k), 0.48
    elif shot == "s11":
        img = slide(g, wake=1.0, sig=1.4, fog=ease(np.clip(t / 1.2, 0, 1)) * 0.38)
        z, fx, fy = lerp(1.14, 1.04, ease(k)), 0.5, 0.5
    else:
        raise KeyError(shot)
    return np.clip(camera(np.clip(img, 0, 255), z, fx, fy), 0, 255).astype(np.uint8)
