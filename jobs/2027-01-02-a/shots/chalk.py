"""World 2: the coach's chalkboard in a locker room at half-time (Style Atlas lemo:chalkboard, painted). A slate board
with the ghosts of old plays half erased, a wooden frame and chalk tray, steel lockers below, one warm lamp above.
Chalk is drawn stroke by stroke: every line and letter is revealed along its path with broken chalk grain and a little
dust. Shots: s01 the week chart with a spike on every Monday (+14%), s06 the coach's play 'FRESH START EFFECT'
(Ved medium in front), s07 1,000 chalk dots, 55% lit (a year later), s08 START vs QUIT bars (Ved's back view), s09 the
board out of focus behind the comic beat."""
import math
from functools import lru_cache

import cv2
import numpy as np
from PIL import Image, ImageDraw

from kit import W, H, hexc, noise, ease, ease_out, lerp, camera, font

CH = {"w": "#efeee6", "y": "#f2d46b", "p": "#f29a92", "b": "#93c8ee"}
BOARD_TOP, BOARD_BOT = 0.05 * H, 0.80 * H


@lru_cache(None)
def _grain():
    g = noise(H, W, 1.6, 31, 2)
    return np.clip((g - 0.28) * 2.2, 0, 1).astype(np.float32)


@lru_cache(None)
def _room():
    img = np.zeros((H, W, 3), np.float32)
    yy = np.linspace(0, 1, H)[:, None, None]
    img += hexc("#22363a") * (1 - yy) + hexc("#1b2b2e") * yy
    # slate texture and the ghosts of old plays, half erased
    n = noise(H, W, 30, 3, 4)
    img *= (0.84 + 0.32 * n[..., None])
    img += ((noise(H, W, 3.5, 43, 2) - 0.5) * 30 + (noise(H, W, 2.0, 41, 2) - 0.5) * 22 + (noise(H, W, 8, 42, 2) - 0.5) * 12)[..., None]   # slate grain
    ghost = np.zeros((H, W), np.uint8)
    rng = np.random.default_rng(4)
    for _ in range(26):
        x, y = rng.uniform(0.1, 0.9) * W, rng.uniform(0.1, 0.75) * H
        if rng.random() < 0.5:
            cv2.circle(ghost, (int(x), int(y)), int(rng.uniform(20, 40)), 255, 6)
        else:
            cv2.line(ghost, (int(x - 30), int(y - 30)), (int(x + 30), int(y + 30)), 255, 6)
            cv2.line(ghost, (int(x + 30), int(y - 30)), (int(x - 30), int(y + 30)), 255, 6)
        cv2.line(ghost, (int(x), int(y)), (int(x + rng.uniform(-200, 200)), int(y + rng.uniform(-200, 200))), 160, 5)
    smear = cv2.GaussianBlur(ghost.astype(np.float32) / 255, (0, 0), 9) * 0.22
    wipes = cv2.GaussianBlur((noise(H, W, 120, 9, 2) > 0.62).astype(np.float32), (0, 0), 40) * 0.08
    img += (smear + wipes)[..., None] * hexc("#dfe6df")
    # wooden frame and chalk tray
    wood = hexc("#7a5234") * (0.85 + 0.25 * noise(H, W, 6, 8, 3)[..., None])
    frame = np.zeros((H, W), np.float32)
    frame[:int(BOARD_TOP), :] = 1
    frame[:, :26] = 1
    frame[:, W - 26:] = 1
    frame[int(BOARD_BOT):int(BOARD_BOT) + 40, :] = 1
    img = img * (1 - frame[..., None]) + wood * frame[..., None]
    img[int(BOARD_BOT) + 40:int(BOARD_BOT) + 48] *= 0.5
    # lockers below
    y0 = int(BOARD_BOT) + 48
    lock = np.zeros((H - y0, W, 3), np.float32) + hexc("#3d4f6e")
    for x in range(0, W, 180):
        lock[:, x:x + 6] = hexc("#25324a")
        for yv in (40, 60, 80):
            lock[yv:yv + 6, x + 40:x + 120] = hexc("#2a3752")
        lock[150:170, x + 150:x + 158] = hexc("#c9ced6")
    lock *= (0.9 + 0.15 * noise(H - y0, W, 20, 10, 2)[..., None])
    img[y0:] = lock
    # the lamp: warm pool on the upper board, falloff to the edges
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt(((xx - W * 0.55) / W) ** 2 + ((yy - H * 0.22) / (H * 0.8)) ** 2)
    light = np.clip(1.25 - d * 1.1, 0.45, 1.25)[..., None]
    warm = np.array([1.06, 1.0, 0.9], np.float32)[None, None, :]
    return img * light * warm


@lru_cache(None)
def _slate_tooth():
    """extra slate pores and old chalk dust for the emptiest board (the week chart)"""
    return (((noise(H, W, 6.0, 61, 2) - 0.5) * 60)[..., None]).astype(np.float32)


class Board:
    """collects chalk strokes with their reveal times, then draws them at time t"""

    def __init__(self):
        self.items = []

    def line(self, pts, t0, dur, col="w", width=8):
        self.items.append(("line", [(float(x), float(y)) for x, y in pts], t0, dur, col, width))

    def text(self, s, x, y, size, t0, dur, col="w", fnt="PermanentMarker-Regular.ttf", anchor="mm"):
        self.items.append(("text", (s, x, y, size, fnt, anchor), t0, dur, col, 0))

    def dots(self, pts, t0, dur, col="w", r=6):
        self.items.append(("dots", pts, t0, dur, col, r))

    def draw(self, t):
        layers = {}
        for kind, data, t0, dur, col, width in self.items:
            k = np.clip((t - t0) / max(dur, 1e-3), 0, 1)
            if k <= 0:
                continue
            m = layers.setdefault(col, Image.new("L", (W, H), 0))
            d = ImageDraw.Draw(m)
            if kind == "line":
                seg = _partial(data, k)
                if len(seg) >= 2:
                    d.line(seg, fill=255, width=width, joint="curve")
            elif kind == "dots":
                n = int(len(data) * k)
                for x, y in data[:n]:
                    d.ellipse([x - width, y - width, x + width, y + width], fill=255)
            else:
                s, x, y, size, fnt, anchor = data
                tm = _text_mask(s, int(x), int(y), size, fnt, anchor)
                x0, x1 = tm[1], tm[2]
                wipe = np.clip((np.arange(W) - (x0 + (x1 - x0 + 40) * k - 20)) / -20.0, 0, 1)
                m.paste(Image.fromarray(np.maximum(np.asarray(m), (tm[0] * wipe[None, :]).astype(np.uint8))))
        return {c: np.asarray(m).astype(np.float32) / 255 for c, m in layers.items()}


@lru_cache(None)
def _text_mask(s, x, y, size, fnt, anchor):
    m = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(m)
    f = font(fnt, size)
    d.text((x, y), s, font=f, fill=255, anchor=anchor)
    bb = d.textbbox((x, y), s, font=f, anchor=anchor)
    return np.asarray(m).astype(np.float32), bb[0], bb[2]


def _partial(pts, k):
    if k >= 1:
        return pts
    L = [0.0]
    for a, b in zip(pts, pts[1:]):
        L.append(L[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    target = L[-1] * k
    out = [pts[0]]
    for i in range(1, len(pts)):
        if L[i] <= target:
            out.append(pts[i])
        else:
            r = (target - L[i - 1]) / max(1e-6, L[i] - L[i - 1])
            a, b = pts[i - 1], pts[i]
            out.append((a[0] + (b[0] - a[0]) * r, a[1] + (b[1] - a[1]) * r))
            break
    return out


def compose(board, t):
    img = _room().copy()
    g = _grain()
    for col, m in board.draw(t).items():
        a = np.clip(m * (0.45 + 0.6 * g), 0, 1) * 0.93
        halo = cv2.GaussianBlur(m, (0, 0), 5) * 0.12          # chalk dust around every stroke
        a = np.clip(a + halo, 0, 1)
        img = img * (1 - a[..., None]) + hexc(CH[col]) * a[..., None]
    return img


def _circle(cx, cy, r, a0=-2.4, sweep=6.6, wob=0.06):
    return [(cx + math.cos(a0 + sweep * q) * r * (1 + wob * math.sin(q * 9)),
             cy + math.sin(a0 + sweep * q) * r * 0.86 * (1 + wob * math.cos(q * 7))) for q in np.linspace(0, 1, 60)]


def _arrow(x0, y0, x1, y1, bend=60):
    pts = []
    for q in np.linspace(0, 1, 30):
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2 - bend
        x = (1 - q) ** 2 * x0 + 2 * (1 - q) * q * mx + q * q * x1
        y = (1 - q) ** 2 * y0 + 2 * (1 - q) * q * my + q * q * y1
        pts.append((x, y))
    a = math.atan2(y1 - pts[-3][1], x1 - pts[-3][0])
    head = [(x1 - 34 * math.cos(a - 0.5), y1 - 34 * math.sin(a - 0.5)), (x1, y1),
            (x1 - 34 * math.cos(a + 0.5), y1 - 34 * math.sin(a + 0.5))]
    return pts, head


@lru_cache(None)
def boards(shot):
    b = Board()
    if shot == "s01":                                  # searches for 'diet' across two weeks: a spike every Monday
        b.text("SEARCHES: \"DIET\"", W * 0.5, H * 0.12, 64, 0.0, 0.01, "w")
        x0, x1, yb = W * 0.1, W * 0.92, H * 0.56
        b.line([(x0, H * 0.2), (x0, yb), (x1, yb)], 0.0, 0.01, "w", 7)
        days = "MTWTFSSMTWTFSS"
        xs = np.linspace(x0 + 40, x1 - 30, len(days))
        for i, ch in enumerate(days):
            b.text(ch, xs[i], yb + 50, 44, 0.0, 0.01, "y" if ch == "M" and days[i - 1] != "T" or i in (0, 7) else "w")
        ys = [0.28 if i in (0, 7) else 0.42 + 0.03 * math.sin(i * 1.7) for i in range(len(days))]
        pts = [(xs[i], H * ys[i]) for i in range(len(days))]
        b.line(pts, 0.05, 1.2, "b", 9)
        b.line(_circle(xs[7], H * 0.28, 70), 1.2, 0.45, "p", 8)
        b.text("+14%", xs[7] + 10, H * 0.19, 92, 1.5, 0.35, "p")
        b.text("EVERY MONDAY", W * 0.5, H * 0.67, 76, 0.9, 0.5, "y")
    elif shot in ("s08", "s12"):                       # the coach's play: FRESH START EFFECT
        b.text("THE", W * 0.58, H * 0.13, 64, 0.0, 0.2, "w")
        b.text("FRESH START", W * 0.55, H * 0.19, 108, 0.15, 0.6, "y")
        b.text("EFFECT", W * 0.55, H * 0.27, 108, 0.6, 0.45, "y")
        b.line([(W * 0.22, H * 0.32), (W * 0.55, H * 0.33), (W * 0.88, H * 0.315)], 1.0, 0.3, "w", 9)
        # the play: X (old you) -> O (new you) across the date line
        b.line([(W * 0.66, H * 0.37), (W * 0.66, H * 0.53)], 0.2, 0.01, "w", 5)
        b.text("JAN 1", W * 0.66, H * 0.56, 46, 0.2, 0.01, "w")
        b.line([(W * 0.50, H * 0.40), (W * 0.58, H * 0.47)], 1.2, 0.12, "p", 9)
        b.line([(W * 0.58, H * 0.40), (W * 0.50, H * 0.47)], 1.32, 0.12, "p", 9)
        b.text("OLD YOU", W * 0.54, H * 0.51, 40, 1.4, 0.3, "p")
        b.line(_circle(W * 0.82, H * 0.435, 42), 1.5, 0.35, "b", 9)
        b.text("NEW YOU", W * 0.82, H * 0.51, 40, 1.8, 0.3, "b")
        pts, head = _arrow(W * 0.59, H * 0.40, W * 0.77, H * 0.41, 70)
        b.line(pts, 1.85, 0.4, "w", 7)
        b.line(head, 2.2, 0.1, "w", 7)
    elif shot in ("s09", "s10"):                       # 1,000 people followed for a year; 55% kept their goal
        now = shot == "s10"
        b.text("1,000 PEOPLE", W * 0.5, H * 0.115, 66, -9 if now else 0.0, 0.3, "w")
        cols, rows = 40, 25
        gx = np.linspace(W * 0.1, W * 0.9, cols)
        gy = np.linspace(H * 0.16, H * 0.5, rows)
        allp = [(float(x), float(y)) for y in gy for x in gx]
        b.dots(allp, -9 if now else 0.15, 1.6, "w", 5)
        if not now:
            b.text("FOR 1 YEAR", W * 0.5, H * 0.6, 96, 1.6, 0.5, "w")
            b.line(_arrow(W * 0.16, H * 0.67, W * 0.84, H * 0.67, 0)[0], 1.5, 0.9, "b", 7)
            b.line(_arrow(W * 0.16, H * 0.67, W * 0.84, H * 0.67, 0)[1], 2.4, 0.1, "b", 7)
        else:
            b.dots(allp[:550], 0.05, 0.8, "y", 7)
            b.text("55%", W * 0.36, H * 0.62, 170, 0.5, 0.35, "y")
            b.text("KEPT IT", W * 0.68, H * 0.6, 60, 0.8, 0.3, "y")
            b.text("1 YEAR LATER", W * 0.68, H * 0.645, 42, 1.0, 0.3, "w")
            b.text("Oscarsson et al., PLoS ONE, 2020", W * 0.5, H * 0.685, 34, 0.0, 0.01, "w")
    elif shot == "s11":                                # START 59% vs QUIT 47%
        yb = H * 0.54
        for i, (name, pct, col, t0) in enumerate((("START", 59, "y", 0.1), ("QUIT", 47, "p", 0.6))):
            cx = W * (0.32 + 0.38 * i)
            top = yb - H * 0.5 * pct / 100
            b.line([(cx - 110, yb), (cx - 110, top), (cx + 110, top), (cx + 110, yb)], t0, 0.5, col, 9)
            hatch = []
            for q in range(14):
                y = yb - (yb - top) * (q + 0.5) / 14
                hatch.append([(cx - 100, y + 20), (cx + 100, y - 20)])
            for q, hl in enumerate(hatch):
                b.line(hl, t0 + 0.4 + q * 0.04, 0.08, col, 5)
            b.text(f"{pct}%", cx, top - 60, 100, t0 + 0.8, 0.3, col)
            b.text(name, cx, yb + 60, 70, t0 + 0.1, 0.3, "w")
            b.text({"START": "running", "QUIT": "sugar"}[name], cx, yb + 125, 48, t0 + 0.5, 0.3, col)
        b.line([(W * 0.1, yb), (W * 0.9, yb)], 0.0, 0.2, "w", 7)
        b.text("GOALS LIKE...", W * 0.5, H * 0.115, 60, 0.0, 0.3, "w")
        b.text("self-reported, 1,066 people", W * 0.5, H * 0.68, 34, 0.0, 0.01, "w")
    return b


def frame(shot, t, d):
    k = t / d
    tt = t if shot != "s12" else 10.0
    img = compose(boards(shot), tt)
    if shot == "s01":
        img = img + _slate_tooth()
        z, fx, fy, rot = lerp(1.03, 1.08, ease(k)), lerp(0.47, 0.54, ease(k)), lerp(0.46, 0.44, ease(k)), 0.0
    elif shot == "s08":
        z, fx, fy, rot = lerp(1.02, 1.07, ease(k)), lerp(0.5, 0.53, ease(k)), 0.5, 0.0
    elif shot == "s09":
        z, fx, fy, rot = lerp(1.14, 1.04, ease(k)), 0.5, lerp(0.34, 0.42, ease(k)), 0.0
    elif shot == "s10":
        z, fx, fy, rot = lerp(1.02, 1.06, ease(k)), lerp(0.48, 0.5, ease(k)), lerp(0.47, 0.45, ease(k)), 0.0
    elif shot == "s11":
        z, fx, fy, rot = lerp(1.02, 1.05, ease(k)), lerp(0.48, 0.52, k), lerp(0.47, 0.45, ease(k)), lerp(-0.4, 0.3, k)
    elif shot == "s12":
        z, fx, fy, rot = lerp(1.15, 1.2, k), 0.55, 0.32, 0.0
        img = cv2.GaussianBlur(img, (0, 0), 14)
    else:
        raise KeyError(shot)
    img = img + (noise(H, W, 1.5, int(t * 30) % 7, 1)[..., None] - 0.5) * 6
    return np.clip(camera(np.clip(img, 0, 255), z, fx, fy, rot), 0, 255).astype(np.uint8)


SHOTS = {"s01": 1, "s08": 8, "s09": 9, "s10": 10, "s11": 11, "s12": 12}
