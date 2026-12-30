"""World 2: a naturalist's coloured-pencil field journal (Style Atlas lemo:colored-pencil, our own code: hatching on paper
tooth, graphite outlines that draw themselves, handwritten notes). The fossil: a rudist clam (Torreites sanchezi, Late
Cretaceous, Oman), a cone-shaped shell with a lid, and a window into its wall where the daily growth layers show.
s02: the clam draws itself on the page. s03: wider page with room for Ved, notes appear. s04: macro on the layers,
a red pencil tick runs along them (the counter is a job layer)."""
import math
import os

import cv2
import numpy as np
from PIL import Image, ImageDraw

from kit import W, H, FPS, JOB, hexc, noise, ease, ease_out, lerp, camera, font

PW, PH = 1400, 2300          # the page is bigger than the frame: the camera travels over it
CX, TOPY, TIPY, HALF = 760, 700, 1650, 300     # the shell: rim centre x, rim y, tip y, rim half-width


def _paper():
    rng = np.random.default_rng(3)
    base = np.ones((PH, PW, 3), np.float32) * hexc("#f2e8d2")
    fib = noise(PH, PW, 3, 4, 2)
    blot = noise(PH, PW, 500, 5, 3)
    base *= (0.86 + 0.14 * fib)[..., None]
    base *= (0.95 + 0.06 * blot)[..., None]
    for y in range(140, PH, 64):                       # faint blue rules
        base[y:y + 2] = base[y:y + 2] * 0.9 + hexc("#9fb4d6") * 0.1
    base[:, 180:183] = base[:, 180:183] * 0.75 + hexc("#d0605a") * 0.25     # red margin
    tooth = (noise(PH, PW, 2, 7, 2) > 0.42).astype(np.float32) * 0.7 + 0.3
    return base, tooth


PAPER, TOOTH = _paper()


def _cone_mask():
    m = np.zeros((PH, PW), np.uint8)
    pts = []
    for k in range(41):
        f = k / 40
        y = TOPY + (TIPY - TOPY) * f
        w = HALF * (1 - f) ** 0.8 + 18 * (1 - f)
        wob = 10 * math.sin(f * 9)
        pts.append((CX - w + wob, y))
    for k in range(40, -1, -1):
        f = k / 40
        y = TOPY + (TIPY - TOPY) * f
        w = HALF * (1 - f) ** 0.8 + 18 * (1 - f)
        wob = 10 * math.sin(f * 9 + 1)
        pts.append((CX + w + wob * 0.6, y))
    cv2.fillPoly(m, [np.array(pts, np.int32)], 255, cv2.LINE_AA)
    return m, pts


CONE, CONE_PTS = _cone_mask()
LID = np.zeros((PH, PW), np.uint8)
cv2.ellipse(LID, (CX, TOPY - 6), (HALF + 26, 78), -3, 0, 360, 255, -1, cv2.LINE_AA)
WIN = np.zeros((PH, PW), np.uint8)       # the window into the shell wall (where the layers show)
WIN_BOX = (CX - 150, TOPY + 210, CX + 120, TOPY + 560)
cv2.rectangle(WIN, WIN_BOX[:2], WIN_BOX[2:], 255, -1)
WIN = cv2.bitwise_and(WIN, CONE)


def _hatch(mask, col, angle, spacing, width, seed, length=(40, 90), amount=0.8):
    """coloured-pencil hatching inside mask: short parallel strokes, broken by the paper's tooth"""
    rng = np.random.default_rng(seed)
    acc = np.zeros((PH, PW), np.float32)
    ys, xs = np.nonzero(mask[::spacing, ::spacing] > 128)
    ys, xs = ys * spacing, xs * spacing
    a = math.radians(angle)
    for y, x in zip(ys, xs):
        if rng.random() > 0.85:
            continue
        L = rng.uniform(*length) / 2
        aa = a + rng.normal(0, 0.06)
        dx, dy = math.cos(aa) * L, math.sin(aa) * L
        x0, y0 = x + rng.normal(0, spacing * 0.3), y + rng.normal(0, spacing * 0.3)
        cv2.line(acc, (int(x0 - dx), int(y0 - dy)), (int(x0 + dx), int(y0 + dy)), float(rng.uniform(0.5, 1.0)), width, cv2.LINE_AA)
    acc = np.clip(acc, 0, 1) * (mask.astype(np.float32) / 255) * TOOTH * amount
    return acc, hexc(col)


def _layers():
    p = os.path.join(JOB, "assets", "cache", "pencil_layers.npz")
    if os.path.exists(p):
        z = np.load(p)
        return [(z[f"a{k}"].astype(np.float32) / 255, z[f"c{k}"]) for k in range(int(z["n"]))]
    L = []
    L.append(_hatch(CONE, "#c99a5c", 62, 7, 2, 1, amount=0.75))        # ochre base
    L.append(_hatch(CONE, "#9a6a3c", 118, 9, 2, 2, amount=0.55))       # sienna cross-hatch
    shade = np.zeros((PH, PW), np.uint8)                               # shadow side (right)
    ramp = np.clip((np.arange(PW)[None, :] - (CX - 40)) / 260.0, 0, 1)
    sh = (CONE.astype(np.float32) * ramp).astype(np.uint8)
    a_, c_ = _hatch(CONE, "#5a4a6a", 70, 6, 2, 3, amount=0.65)
    L.append((a_ * ramp, c_))
    L.append(_hatch(LID, "#b89a74", 20, 7, 2, 4, amount=0.7))
    L.append(_hatch(LID, "#7a6a8a", 160, 10, 2, 5, amount=0.35))
    L.append(_hatch(WIN, "#efe2c4", 0, 5, 3, 6, length=(60, 120), amount=0.9))   # the cut window, pale
    # ribs: curved vertical graphite lines on the cone
    ribs = np.zeros((PH, PW), np.float32)
    for j in range(-6, 7):
        pts = []
        for k in range(30):
            f = k / 29
            y = TOPY + 40 + (TIPY - TOPY - 60) * f
            w = (HALF * (1 - f) ** 0.8) * (j / 7.0)
            pts.append((CX + w, y))
        cv2.polylines(ribs, [np.array(pts, np.int32)], False, 0.55, 2, cv2.LINE_AA)
    ribs *= (CONE > 0) * (WIN == 0) * TOOTH
    L.append((ribs, hexc("#4a3a3a")))
    # daily growth layers in the window: many fine lines, in seasonal bundles
    bands = np.zeros((PH, PW), np.float32)
    rng = np.random.default_rng(8)
    y = WIN_BOX[1] + 6
    k = 0
    while y < WIN_BOX[3]:
        season = 0.5 + 0.5 * math.sin(k / 14.0)
        th = 1 if rng.random() > 0.3 else 2
        col = 0.35 + 0.5 * season
        x0, x1 = WIN_BOX[0], WIN_BOX[2]
        pts = [(x, y + 4 * math.sin(x / 60.0 + k * 0.1)) for x in range(x0, x1, 12)]
        cv2.polylines(bands, [np.array(pts, np.int32)], False, col, th, cv2.LINE_AA)
        y += 3.2 + 2.2 * season
        k += 1
    bands *= (WIN > 0) * TOOTH
    L.append((bands, hexc("#6a4a3a")))
    os.makedirs(os.path.dirname(p), exist_ok=True)
    np.savez_compressed(p, n=len(L), **{f"a{k}": (a * 255).astype(np.uint8) for k, (a, _) in enumerate(L)},
                        **{f"c{k}": c for k, (_, c) in enumerate(L)})
    return L


LAY = None


def _outline(img, prog, seed=1):
    """graphite outline (two jittery passes) drawn up to prog (0..1) of its length"""
    rng = np.random.default_rng(seed)
    pts = CONE_PTS + [CONE_PTS[0]]
    n = len(pts)
    upto = int(n * prog)
    for pas in range(2):
        jit = rng.normal(0, 2.2, (n, 2))
        q = np.array([(p[0] + j[0], p[1] + j[1]) for p, j in zip(pts, jit)], np.int32)[:max(2, upto)]
        cv2.polylines(img, [q], False, (62, 52, 58), 3 if pas == 0 else 2, cv2.LINE_AA)
    if prog > 0.6:
        a = (prog - 0.6) / 0.4
        cv2.ellipse(img, (CX, TOPY - 6), (HALF + 26, 78), -3, 0, int(360 * a), (62, 52, 58), 3, cv2.LINE_AA)
        cv2.ellipse(img, (CX + 2, TOPY - 4), (HALF + 22, 72), -3, 0, int(360 * a), (90, 78, 80), 2, cv2.LINE_AA)
    if prog > 0.85:
        x0, y0, x1, y1 = WIN_BOX
        cv2.rectangle(img, (x0, y0), (x1, y1), (70, 60, 60), 2, cv2.LINE_AA)


def _notes(img, a):
    if a <= 0:
        return img
    pil = Image.fromarray(img)
    d = ImageDraw.Draw(pil)
    f = font("Caveat.ttf", 92)
    f2 = font("Caveat.ttf", 70)
    col = (70, 60, 120)
    d.text((240, 230), "Rudist clam", font=f, fill=col)
    d.text((240, 330), "Late Cretaceous, ~70 million yrs", font=f2, fill=col)
    if a > 0.5:
        d.text((WIN_BOX[0] - 40, WIN_BOX[3] + 30), "one layer a day!", font=f2, fill=(170, 60, 60))
    return np.array(pil)


def page(t, draw_prog, notes=0.0, tick=None):
    global LAY
    if LAY is None:
        LAY = _layers()
    img = PAPER.copy()
    # reveal mask: the pencil fills from the rim down, with a ragged edge
    yy = np.linspace(0, 1, PH)[:, None]
    rag = noise(PH, PW, 50, 9, 2) * 0.12
    for k, (a, c) in enumerate(LAY):
        start = 0.15 + 0.07 * k
        p = np.clip((draw_prog - start) / 0.55, 0, 1)
        if p <= 0:
            continue
        front = TOPY / PH - 0.05 + p * 0.55
        rev = np.clip((front - yy - rag) / 0.03, 0, 1) if p < 1 else 1.0
        aa = a * rev
        img = img * (1 - aa[..., None]) + c[None, None, :] * aa[..., None]
    out = np.clip(img, 0, 255).astype(np.uint8)
    _outline(out, min(1, draw_prog / 0.5))
    if tick is not None:          # red pencil ticks along the layers, up to y = tick
        x = WIN_BOX[2] + 8
        for y in range(WIN_BOX[1] + 8, int(tick), 11):
            cv2.line(out, (x, y), (x + 22, y - 3), (190, 50, 50), 3, cv2.LINE_AA)
        cv2.circle(out, (x + 30, int(tick)), 9, (190, 50, 50), -1, cv2.LINE_AA)
    out = _notes(out, notes)
    return out


def frame(shot, t, dur):
    k = t / dur
    if shot == "s02":       # the clam draws itself
        img = page(t, lerp(0.05, 1.0, ease_out(k * 1.15)), notes=0)
        return camera(img, lerp(0.95, 1.05, ease(k)), lerp(0.55, 0.54, k), lerp(0.47, 0.45, k), rot=lerp(-1.5, 0, k))
    if shot == "s03":       # room for Ved on the left; the notes appear
        img = page(t, 1.0, notes=ease(k * 2))
        return camera(img, lerp(0.93, 0.99, ease(k)), lerp(0.44, 0.45, k), lerp(0.42, 0.44, k))
    if shot == "s04":       # macro on the daily layers, a red tick runs down them
        y0, y1 = WIN_BOX[1] + 8, WIN_BOX[3] - 8
        tick = lerp(y0, y1, ease(min(1, k * 1.1)))
        img = page(t, 1.0, notes=0.4, tick=tick)
        fy = lerp((WIN_BOX[1] + 90) / PH, (WIN_BOX[3] - 90) / PH, ease(k))
        return camera(img, lerp(2.3, 2.5, k), (WIN_BOX[0] + WIN_BOX[2]) / 2 / PW + 0.02, fy)
    raise KeyError(shot)


SHOTS = {"s02": 2, "s03": 3, "s04": 4}
