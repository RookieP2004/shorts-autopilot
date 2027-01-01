"""World 4: /versus split screen (house data format, Style Atlas 'versus'): the same moment lived twice, top and
bottom, with a counter in each half and the gap growing. Top: dark bourbon (warm amber studio); bottom: clear vodka
(cool steel studio). s12 the extra chemicals (congeners, drawn as little ring molecules) pour into each glass and the
counters climb to 37x vs 1x; s13 the next morning in each half: a storm cloud over the bourbon sun, a small cloud over
the vodka sun (Rohsenow/Howland et al. 2010, 95 drinkers)."""
import math

import cv2
import numpy as np
from PIL import Image, ImageDraw

from kit import W, H, hexc, noise, ease, ease_out, lerp, camera, font

SS = 2
GR = None


def _grain():
    global GR
    if GR is None:
        GR = ((noise(H, W, 2.5, 81, 2) - 0.5) * 10)[..., None].astype(np.float32)
    return GR


def _half_bg(top):
    h = H // 2
    yy, xx = np.mgrid[0:h, 0:W].astype(np.float32)
    cx, cy = W * 0.5, h * 0.55
    d = np.sqrt(((xx - cx) / W) ** 2 + ((yy - cy) / h) ** 2)
    a, b = (hexc("#8a4a1c"), hexc("#2a140a")) if top else (hexc("#5c7e9c"), hexc("#18222e"))
    k = np.clip(d / 0.75, 0, 1)[..., None]
    return a * (1 - k) + b * k


BG = np.concatenate([_half_bg(True), _half_bg(False)], axis=0)


def _glass(d, cx, by, liquid, lvl, slosh):
    S = SS
    P = lambda x, y: (int(x * S), int(y * S))
    gw, gh = 250, 330
    x0, x1 = cx - gw / 2, cx + gw / 2
    d.polygon([P(x0, by - gh), P(x1, by - gh), P(x1 - 18, by), P(x0 + 18, by)], fill=(235, 240, 245, 70))
    wy = by - 30 - (gh - 60) * lvl
    pts = [P(lerp(x0 + 14, x1 - 14, q), wy + math.sin(q * 6 + slosh) * 9) for q in np.linspace(0, 1, 20)]
    d.polygon(pts + [P(x1 - 30, by - 14), P(x0 + 30, by - 14)], fill=liquid)
    d.line([P(x0, by - gh), P(x0 + 18, by), P(x1 - 18, by), P(x1, by - gh)], fill=(245, 245, 250, 255), width=int(7 * S))
    d.rectangle([P(x0 + 18, by - 14), P(x1 - 18, by)], fill=(245, 245, 250, 200))
    d.line([P(x0 + 30, by - gh + 30), P(x0 + 44, by - 60)], fill=(255, 255, 255, 180), width=int(10 * S))
    return wy


def _molecule(d, x, y, r, col):
    S = SS
    pts = [(int((x + math.cos(a) * r) * S), int((y + math.sin(a) * r) * S)) for a in np.linspace(0, 6.283, 7)[:-1]]
    d.polygon(pts, outline=col, width=int(5 * S))
    d.ellipse([int((x + r - 6) * S), int((y - 6) * S), int((x + r + 6) * S), int((y + 6) * S)], fill=col)


def _sun(d, x, y, r, col):
    S = SS
    d.ellipse([int((x - r) * S), int((y - r) * S), int((x + r) * S), int((y + r) * S)], fill=col)


def _cloud(d, x, y, s, col):
    S = SS
    for dx, dy, r in ((-90, 10, 70), (-20, -30, 90), (70, 0, 75), (0, 30, 80)):
        d.ellipse([int((x + (dx - r) * s) * S), int((y + (dy - r) * s) * S), int((x + (dx + r) * s) * S), int((y + (dy + r) * s) * S)],
                  fill=col)


def frame(shot, t, dur):
    k = t / dur
    base = BG.copy()
    pil = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(pil)
    F = font("Anton-Regular.ttf", 96 * SS)
    Fs = font("Oswald.ttf", 44 * SS)
    halves = ((True, H * 0.25, "BOURBON", (200, 110, 30, 235), 37), (False, H * 0.75, "VODKA", (225, 236, 244, 120), 1))
    if shot == "s12":
        for top, cy, name, liq, n in halves:
            cx = W * 0.34
            wy = _glass(d, cx, cy + 250, liq, 0.72, t * 3)
            cnt = ease_out(np.clip((t - 0.5) / 2.6, 0, 1))
            shown = max(1, int(round(n * cnt))) if n > 1 else 1
            rr = np.random.default_rng(3 if top else 4)
            for m in range(shown):
                a0 = rr.uniform(0, 6.28)
                mx = cx + math.cos(a0 + t * 0.8) * rr.uniform(10, 85)
                my = lerp(wy + 30, cy + 215, rr.uniform(0, 1)) + math.sin(t * 2 + m) * 8
                _molecule(d, mx, my, 15, (255, 214, 120, 255) if top else (170, 225, 255, 255))
            d.text((int(W * 0.72 * SS), int((cy - 60) * SS)), f"{shown}x", font=font("Anton-Regular.ttf", 190 * SS),
                   fill=(255, 196, 90, 255) if top else (190, 225, 250, 255), anchor="mm")
            d.text((int(W * 0.72 * SS), int((cy + 90) * SS)), name, font=F, fill=(250, 244, 232, 255), anchor="mm")
            d.text((int(W * 0.72 * SS), int((cy + 175) * SS)), "extra chemicals", font=Fs, fill=(250, 244, 232, 200), anchor="mm")
        z, fx, fy = lerp(1.0, 1.06, ease(k)), 0.5, 0.5
    elif shot == "s13":
        for top, cy, name, liq, n in halves:
            cx = W * 0.5
            _sun(d, cx + 40, cy - 30, 120, (255, 208, 120, 255) if top else (255, 236, 170, 255))
            sc = lerp(0.6, 1.25, ease_out(np.clip(t / 1.5, 0, 1))) if top else 0.55
            cloud = (70, 56, 60, 255) if top else (235, 240, 246, 235)
            _cloud(d, cx - 40 + (1 - sc) * 100, cy - 40, sc * 1.6 if top else sc, cloud)
            if top:
                for r in range(22):
                    x = cx - 200 + (r * 37) % 400
                    y = cy + 60 + ((t * 420 + r * 53) % 110)
                    d.line([(int(x * SS), int(y * SS)), (int((x - 10) * SS), int((y + 34) * SS))], fill=(150, 170, 210, 220),
                           width=int(5 * SS))
            d.text((int(W * 0.5 * SS), int((cy + 250) * SS)), name + (" MORNING" if top else " MORNING"), font=F,
                   fill=(250, 244, 232, 255), anchor="mm")
        z, fx, fy = lerp(1.06, 1.0, ease(k)), 0.5, 0.5
    else:
        raise KeyError(shot)
    # divider with VS
    d.rectangle([0, int((H / 2 - 7) * SS), W * SS, int((H / 2 + 7) * SS)], fill=(250, 244, 232, 255))
    d.ellipse([int((W / 2 - 70) * SS), int((H / 2 - 70) * SS), int((W / 2 + 70) * SS), int((H / 2 + 70) * SS)],
              fill=(201, 38, 31, 255))
    d.text((int(W / 2 * SS), int(H / 2 * SS)), "VS", font=font("Anton-Regular.ttf", 80 * SS), fill=(250, 244, 232, 255), anchor="mm")
    ov = np.asarray(pil.resize((W, H), Image.LANCZOS)).astype(np.float32)
    a = ov[..., 3:4] / 255.0
    img = base * (1 - a) + ov[..., :3] * a + _grain()
    return np.clip(camera(np.clip(img, 0, 255), z, fx, fy), 0, 255).astype(np.uint8)


SHOTS = {"s12": 12, "s13": 13}
