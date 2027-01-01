"""World 1: the morning after, as a Sachplakat object poster (Style Atlas cpp:517: the early-1900s German 'object
poster' - one object, huge, in flat bold colour fields, no clutter, crisp edges, lithograph paper). New Year's morning:
a low sun in the window, a bedside table, one glass of water. Drawn with PIL at 2x and reduced (anti-aliased), printed
on lithograph paper (grain + slight ink mottle), then a moving camera. Shots: s00 hook (push in on the glass),
s01 thirteen study sheets fan out, s02 the glass drains and a red stroke crosses it, s15 the glass refills from a jug,
s16 wide room for Ved's walk (pull back, loops to the open)."""
import math

import cv2
import numpy as np
from PIL import Image, ImageDraw

from kit import W, H, hexc, noise, ease, ease_out, lerp, camera

SS = 2
PAL = {"bg": "#e6ad5e", "bg2": "#d99a4c", "wall": "#efc079", "sun": "#fff1c9", "table": "#1c1b24", "table_top": "#2e2c3a",
       "glass": "#2d63b8", "glass_dk": "#1b3f82", "water": "#3f86d8", "hi": "#fbf6ea", "red": "#c9261f", "paper": "#f6ecd6",
       "ink": "#1c1b24", "bed": "#c54b2e", "bed2": "#a83c25", "sheet": "#f7efdd", "win": "#f8e2b0"}
GRAIN = None


def C(k):
    return tuple(int(v) for v in hexc(PAL[k]))


def _grain():
    global GRAIN
    if GRAIN is None:
        g = (noise(H, W, 2.5, 71, 2) - 0.5) * 16 + (noise(H, W, 180, 72, 3) - 0.5) * 14
        GRAIN = g[..., None].astype(np.float32)
    return GRAIN


def _finish(pil, zoom, fx, fy):
    a = np.asarray(pil.resize((W, H), Image.LANCZOS)).astype(np.float32)
    a = a + _grain()
    a = camera(np.clip(a, 0, 255), zoom, fx, fy)
    return np.clip(a, 0, 255).astype(np.uint8)


def _room(d, sun_t, wide=False):
    """flat poster room: wall, window with the low New Year's sun, rays"""
    S = SS
    d.rectangle([0, 0, W * S, H * S], fill=C("bg"))
    # window
    wx0, wy0, wx1, wy1 = int(W * 0.52 * S), int(H * 0.08 * S), int(W * 0.94 * S), int(H * 0.44 * S)
    d.rectangle([wx0, wy0, wx1, wy1], fill=C("win"))
    sx, sy = lerp(W * 0.78, W * 0.74, sun_t) * S, lerp(H * 0.36, H * 0.31, sun_t) * S
    r = W * 0.1 * S
    d.ellipse([sx - r, sy - r, sx + r, sy + r], fill=C("sun"))
    d.rectangle([wx0, wy0, wx1, wy1], outline=C("ink"), width=int(16 * S))
    d.line([((wx0 + wx1) // 2, wy0), ((wx0 + wx1) // 2, wy1)], fill=C("ink"), width=int(12 * S))
    d.line([(wx0, (wy0 + wy1) // 2), (wx1, (wy0 + wy1) // 2)], fill=C("ink"), width=int(12 * S))
    # sun shaft on the wall (flat lighter field)
    d.polygon([(wx0, wy1), (wx1, wy1), (int(W * 0.66 * S), H * S), (int(-W * 0.1 * S), H * S)], fill=C("wall"))
    _calendar(d, W * 0.06, H * (0.37 if not wide else 0.2), 1.0 if not wide else 0.8)
    if wide:
        # the bed's edge on the left
        d.rectangle([-10, int(H * 0.62 * S), int(W * 0.34 * S), H * S], fill=C("bed"))
        d.rectangle([-10, int(H * 0.60 * S), int(W * 0.36 * S), int(H * 0.645 * S)], fill=C("sheet"))
        d.rectangle([-10, int(H * 0.70 * S), int(W * 0.34 * S), int(H * 0.72 * S)], fill=C("bed2"))
        # floor
        d.rectangle([0, int(H * 0.86 * S), W * S, H * S], fill=C("bg2"))


def _calendar(d, x, y, s=1.0):
    S = SS
    from kit import font
    P = lambda a, b: (int((x + a * s) * S), int((y + b * s) * S))
    d.rectangle([P(10, 12), P(230, 262)], fill=C("bg2"))
    d.rectangle([P(0, 0), P(220, 250)], fill=C("paper"))
    d.rectangle([P(0, 0), P(220, 64)], fill=C("red"))
    d.text(P(110, 34), "JAN", font=font("Anton-Regular.ttf", int(44 * s * S)), fill=C("paper"), anchor="mm")
    d.text(P(110, 160), "1", font=font("Anton-Regular.ttf", int(150 * s * S)), fill=C("ink"), anchor="mm")


def _party(d, cx, top_y, t):
    """a fallen party hat and confetti on the table: last night's leftovers"""
    S = SS
    P = lambda a, b: (int(a * S), int(b * S))
    hx, hy = cx + 200, top_y - 4
    d.polygon([P(hx - 110, hy), P(hx + 40, hy - 40), P(hx + 30, hy + 2)], fill=C("red"))
    d.polygon([P(hx - 70, hy - 11), P(hx + 36, hy - 38), P(hx + 34, hy - 24), P(hx - 40, hy - 4)], fill=C("sun"))
    d.ellipse([P(hx + 26, hy - 56), P(hx + 62, hy - 20)], fill=C("hi"))
    rng = np.random.default_rng(5)
    for k in range(26):
        x = cx - 300 + rng.uniform(0, 600)
        y = top_y - 6 + rng.uniform(-4, 6)
        col = [C("red"), C("glass"), C("hi"), C("sun")][k % 4]
        d.rectangle([P(x, y - 6), P(x + 14, y + 2)], fill=col)
    # a streamer curling over the edge
    pts = [P(cx - 250 + q * 60, top_y + 30 + math.sin(q * 1.7 + t * 0.8) * 26 + q * 24) for q in range(6)]
    d.line(pts, fill=C("glass"), width=int(10 * S))


def _table(d, cx, top_y, w):
    S = SS
    d.rectangle([int((cx - w / 2) * S), int(top_y * S), int((cx + w / 2) * S), int((top_y + 26) * S)], fill=C("table_top"))
    d.rectangle([int((cx - w / 2 + 24) * S), int((top_y + 26) * S), int((cx + w / 2 - 24) * S), int(H * 1.0 * S)], fill=C("table"))
    d.line([(int((cx - w / 2 + 50) * S), int((top_y + 110) * S)), (int((cx + w / 2 - 50) * S), int((top_y + 110) * S))],
           fill=C("table_top"), width=int(8 * S))
    kx = int(cx * S)
    d.ellipse([kx - 14 * S, int((top_y + 150) * S), kx + 14 * S, int((top_y + 178) * S)], fill=C("bg2"))


def _glass(d, cx, base_y, gw, gh, level, wob=0.0, xcut=0.0):
    """a tall tumbler: flat glass body, water block with a wavy top, one white highlight stripe"""
    S = SS
    top_w, bot_w = gw, gw * 0.82
    P = lambda x, y: (int(x * S), int(y * S))
    x0t, x1t = cx - top_w / 2, cx + top_w / 2
    x0b, x1b = cx - bot_w / 2, cx + bot_w / 2
    ty = base_y - gh
    d.polygon([P(x0t, ty), P(x1t, ty), P(x1b, base_y), P(x0b, base_y)], fill=C("glass_dk"))
    inset = 14
    d.polygon([P(x0t + inset, ty + 6), P(x1t - inset, ty + 6), P(x1b - inset, base_y - 22), P(x0b + inset, base_y - 22)],
              fill=C("glass"))
    if level > 0.01:
        wy = base_y - 22 - (gh - 40) * level
        k = (wy - ty) / gh
        xl = lerp(x0t, x0b, k) + inset
        xr = lerp(x1t, x1b, k) - inset
        pts = []
        for q in np.linspace(0, 1, 24):
            x = lerp(xl, xr, q)
            pts.append(P(x, wy + math.sin(q * 6.28 * 1.5 + wob) * 7 * (1 if level < 0.99 else 0.6)))
        pts += [P(x1b - inset, base_y - 22), P(x0b + inset, base_y - 22)]
        d.polygon(pts, fill=C("water"))
        d.line(pts[:24], fill=C("hi"), width=int(5 * S))
    # highlight stripe
    d.polygon([P(x0t + 26, ty + 30), P(x0t + 54, ty + 30), P(x0b + 50, base_y - 60), P(x0b + 26, base_y - 60)], fill=C("hi"))
    d.ellipse([P(cx - top_w / 2, ty - 18), P(cx + top_w / 2, ty + 18)], outline=C("ink"), width=int(8 * S))
    if xcut > 0:
        L = 1.35 * max(gw, gh)
        for sgn, k0 in ((1, 0.0), (-1, 0.5)):
            k = np.clip((xcut - k0) / 0.5, 0, 1)
            if k <= 0:
                continue
            ax, ay = cx - sgn * gw * 0.75, ty - 30
            bx, by = cx + sgn * gw * 0.75, base_y + 20
            ex, ey = lerp(ax, bx, ease_out(k)), lerp(ay, by, ease_out(k))
            d.line([P(ax, ay), P(ex, ey)], fill=C("red"), width=int(44 * S))


def _sheet(d, cx, cy, ang, s=1.0, n=0):
    S = SS
    w, h = 300 * s, 400 * s
    c, si = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    def R(x, y):
        return (int((cx + x * c - y * si) * S), int((cy + x * si + y * c) * S))
    d.polygon([R(-w / 2 + 10, -h / 2 + 14), R(w / 2 + 10, -h / 2 + 14), R(w / 2 + 10, h / 2 + 14), R(-w / 2 + 10, h / 2 + 14)],
              fill=C("bg2"))
    d.polygon([R(-w / 2, -h / 2), R(w / 2, -h / 2), R(w / 2, h / 2), R(-w / 2, h / 2)], fill=C("paper"))
    for k in range(7):
        y = -h / 2 + 70 + k * 44
        x1 = w / 2 - 40 - (90 if k in (0, 6) else (k * 17) % 50)
        d.line([R(-w / 2 + 36, y), R(x1, y)], fill=C("ink") if k == 0 else (120, 110, 100), width=int((10 if k == 0 else 6) * S))
    # a tiny flat bar chart on every sheet
    for k in range(3):
        bh = (30 + ((n * 7 + k * 13) % 40)) * s
        x0 = -w / 2 + 40 + k * 46
        d.polygon([R(x0, h / 2 - 40 - bh), R(x0 + 30, h / 2 - 40 - bh), R(x0 + 30, h / 2 - 40), R(x0, h / 2 - 40)],
                  fill=C("glass"))


def frame(shot, t, dur):
    k = t / dur
    pil = Image.new("RGB", (W * SS, H * SS))
    d = ImageDraw.Draw(pil)
    wob = t * 3.0
    if shot == "s00":
        _room(d, k)
        _table(d, W * 0.42, H * 0.66, 620)
        _party(d, W * 0.42, H * 0.66, t)
        _glass(d, W * 0.42, H * 0.66, 300, 520, 0.82, wob)
        return _finish(pil, lerp(1.0, 1.12, ease(k)), 0.44, lerp(0.52, 0.5, k))
    if shot == "s01":
        _room(d, 0.5)
        _table(d, W * 0.42, H * 0.66, 620)
        _party(d, W * 0.42, H * 0.66, t)
        _glass(d, W * 0.42, H * 0.66, 300, 520, 0.82, wob)
        for n in range(13):
            a = ease_out(np.clip((t - 0.05 - n * 0.085) / 0.35, 0, 1))
            if a <= 0:
                continue
            fan = (n - 6) * 9.0
            cx = lerp(W * 1.4, W * 0.5 + (n - 6) * 26, a)
            cy = lerp(H * 0.2, H * 0.47 + abs(n - 6) * 9, a)
            _sheet(d, cx, cy, lerp(40, fan, a), 0.95, n)
        return _finish(pil, lerp(1.04, 1.1, ease(k)), 0.5, 0.5)
    if shot == "s02":
        _room(d, 0.7)
        _table(d, W * 0.42, H * 0.66, 620)
        _party(d, W * 0.42, H * 0.66, t)
        lvl = lerp(0.82, 0.0, ease(np.clip((t - 0.1) / 1.2, 0, 1)))
        _glass(d, W * 0.42, H * 0.66, 300, 520, lvl, wob * 2, xcut=np.clip((t - 1.15) / 0.55, 0, 1))
        return _finish(pil, lerp(1.12, 1.18, ease(k)), 0.44, 0.5)
    if shot == "s15":
        _room(d, 0.2)
        _table(d, W * 0.42, H * 0.66, 620)
        _party(d, W * 0.42, H * 0.66, t)
        fill = ease(np.clip((t - 0.15) / 1.6, 0, 1))
        _glass(d, W * 0.42, H * 0.66, 300, 520, lerp(0.05, 0.85, fill), wob * 2)
        # the jug's flat stream from the top right
        S = SS
        if fill < 0.98:
            jx, jy = W * 0.6, H * 0.2
            d.polygon([(int(jx * S), int(jy * S)), (int((jx + 260) * S), int((jy - 70) * S)),
                       (int((jx + 300) * S), int((jy + 160) * S)), (int((jx + 60) * S), int((jy + 120) * S))], fill=C("hi"))
            d.polygon([(int(jx * S), int(jy * S)), (int((jx + 60) * S), int((jy + 120) * S)), (int((jx - 40) * S), int((jy + 60) * S))],
                      fill=C("hi"))
            d.line([(int((jx - 30) * S), int((jy + 50) * S)), (int(W * 0.45 * S), int(H * 0.5 * S))], fill=C("water"),
                   width=int(26 * S))
        return _finish(pil, lerp(1.0, 1.08, ease(k)), 0.46, 0.46)
    if shot == "s16":
        _room(d, lerp(0.0, 0.3, k), wide=True)
        _table(d, W * 0.72, H * 0.7, 380)
        _glass(d, W * 0.72, H * 0.7, 160, 280, 0.85, wob)
        return _finish(pil, lerp(1.1, 1.0, ease(k)) + 0.0, 0.52, 0.52)
    if shot == "s14":   # the comic beat's backdrop: the hook's poster, still pushing
        _room(d, 0.5)
        _table(d, W * 0.42, H * 0.66, 620)
        _party(d, W * 0.42, H * 0.66, t)
        _glass(d, W * 0.42, H * 0.66, 300, 520, 0.82, wob)
        return _finish(pil, lerp(1.18, 1.24, k), 0.4, 0.5)
    raise KeyError(shot)


SHOTS = {"s00": 0, "s01": 1, "s02": 2, "s14": 14, "s15": 15, "s16": 16}
