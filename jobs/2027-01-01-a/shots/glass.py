"""World 2: inside the body, as a backlit stained-glass window (Style Atlas lemo:stained-glass, cathedral glass
grammar: pieces of coloured glass cut along the figure's outlines and a Voronoi of smaller pieces, dark lead cames,
uneven glass thickness, light streaming through from behind and blooming on the pale panes). Each frame a flat
'cartoon' design is drawn with palette indices, then cut into glass: piece = Voronoi cell x design region, so the
leading follows the figure like a real window. Shots: s03 rose-window clock strikes midnight, s04 the head window:
the gold water-saving hormone goes dark as the drink floods in, s05 the kidney window lets the blue water drain."""
import math

import cv2
import numpy as np
from PIL import Image, ImageDraw

from kit import W, H, hexc, noise, ease, ease_out, lerp, camera

PAL = ["#1b2a63", "#2b4ca6", "#e9b93a", "#b8322c", "#2f8a5a", "#6a3c8e", "#efe2b8", "#5aaae2", "#c9791f", "#6d6a72",
       "#8c3a2a", "#2b8f9a", "#f4efe0", "#3a2a5e"]
PV = np.array([hexc(c) for c in PAL], np.float32)
NB, DB, GOLD, RED, GREEN, PURP, CREAM, LBLUE, AMBER, GREY, KID, TEAL, WHITE, DPURP = range(14)


def _voronoi(n, seed):
    rng = np.random.default_rng(seed)
    img = np.ones((H, W), np.uint8)
    xs = rng.uniform(0, W, n).astype(int).clip(0, W - 1)
    ys = rng.uniform(0, H, n).astype(int).clip(0, H - 1)
    img[ys, xs] = 0
    _, lab = cv2.distanceTransformWithLabels(img, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_CCOMP)
    return lab.astype(np.int64)


VOR = _voronoi(2600, 11)
RIPPLE = (0.9 + 0.2 * noise(H, W, 14, 12, 3)).astype(np.float32)
STREAK = (0.94 + 0.12 * noise(H, W, 60, 13, 2)).astype(np.float32)


def _jit(lab):
    return ((lab * 2654435761) % 1009).astype(np.float32) / 1009.0


def glassify(idx, light_xy=(0.8, 0.1), glow=1.0, lit=None, bloom=0.8):
    """idx: H x W palette indices -> stained glass RGB uint8. lit: optional H x W extra light (0..1) on panes."""
    lab = VOR * 16 + idx.astype(np.int64)
    j = _jit(lab)
    base = PV[idx] * (0.78 + 0.42 * j)[..., None]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    lx, ly = light_xy
    dl = np.sqrt(((xx / W - lx) * 0.9) ** 2 + ((yy / H - ly) * 0.6) ** 2)
    back = (1.25 - 0.75 * np.clip(dl, 0, 1)) * glow
    img = base * (back * RIPPLE * STREAK)[..., None]
    if lit is not None:
        img = img * (1 + 0.8 * lit[..., None])
    # lead cames: where the piece changes
    e = np.zeros((H, W), np.uint8)
    e[:, 1:] |= (lab[:, 1:] != lab[:, :-1]).astype(np.uint8)
    e[1:, :] |= (lab[1:, :] != lab[:-1, :]).astype(np.uint8)
    reg = np.zeros((H, W), np.uint8)
    reg[:, 1:] |= (idx[:, 1:] != idx[:, :-1]).astype(np.uint8)
    reg[1:, :] |= (idx[1:, :] != idx[:-1, :]).astype(np.uint8)
    lead = cv2.dilate(e, np.ones((4, 4), np.uint8)) | cv2.dilate(reg, np.ones((8, 8), np.uint8))
    lf = cv2.GaussianBlur(lead.astype(np.float32), (0, 0), 1.1)
    hl = np.clip(cv2.GaussianBlur(lead.astype(np.float32), (0, 0), 2.2) - lf, 0, 1)      # a soft edge shine
    img = img * (1 - lf[..., None]) + hexc("#17141c")[None, None, :] * lf[..., None] + hl[..., None] * 38
    # bloom from the bright panes (quarter size)
    small = cv2.resize(img, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    br = np.clip(small - 200, 0, 255)
    bl = cv2.GaussianBlur(br, (0, 0), 9)
    img = img + cv2.resize(bl, (W, H)) * bloom
    return np.clip(img, 0, 255)


def _canvas(bg=NB):
    im = Image.new("L", (W, H), bg)
    return im, ImageDraw.Draw(im)


def _border(d):
    d.rectangle([0, 0, W, 70], fill=DPURP)
    d.rectangle([0, H - 70, W, H], fill=DPURP)
    d.rectangle([0, 0, 60, H], fill=DPURP)
    d.rectangle([W - 60, 0, W, H], fill=DPURP)
    for k in range(0, H, 140):
        d.ellipse([12, k + 30, 48, k + 66], fill=GOLD)
        d.ellipse([W - 48, k + 30, W - 12, k + 66], fill=GOLD)


def _clock(t, dur):
    im, d = _canvas(NB)
    rng = np.random.default_rng(3)
    for _ in range(40):                                   # stars in the night glass
        x, y = rng.uniform(80, W - 80), rng.uniform(80, H - 80)
        r = rng.uniform(8, 18)
        d.polygon([(x, y - r * 1.8), (x + r * 0.5, y), (x, y + r * 1.8), (x - r * 0.5, y)], fill=GOLD if rng.random() < 0.6 else CREAM)
    cx, cy, R = W / 2, H * 0.47, 430
    d.ellipse([cx - R - 40, cy - R - 40, cx + R + 40, cy + R + 40], fill=DPURP)
    d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=DB)
    for k in range(12):                                   # twelve petals (the rose window)
        a = k / 12 * 6.283
        px, py = cx + math.sin(a) * R * 0.7, cy - math.cos(a) * R * 0.7
        d.ellipse([px - 105, py - 105, px + 105, py + 105], fill=[RED, PURP][k % 2])
        mx, my = cx + math.sin(a) * R * 0.92, cy - math.cos(a) * R * 0.92
        d.ellipse([mx - 26, my - 26, mx + 26, my + 26], fill=GOLD if k else WHITE)
    d.ellipse([cx - 210, cy - 210, cx + 210, cy + 210], fill=CREAM)
    # hands sweep to midnight
    k = ease_out(min(1, t / (dur * 0.6)))
    am = lerp(-2.4, 0.0, k)                               # minute hand
    ah = lerp(-0.25, 0.0, k)
    for a, L, w in ((ah, 150, 34), (am, 200, 20)):
        ex, ey = cx + math.sin(a) * L, cy - math.cos(a) * L
        d.line([(cx, cy), (ex, ey)], fill=NB, width=w)
    d.ellipse([cx - 30, cy - 30, cx + 30, cy + 30], fill=GOLD)
    # a goblet pane below the rose (the drink)
    gx, gy = W / 2, H * 0.83
    d.polygon([(gx - 120, gy - 170), (gx + 120, gy - 170), (gx + 30, gy - 30), (gx - 30, gy - 30)], fill=AMBER)
    d.rectangle([gx - 12, gy - 30, gx + 12, gy + 60], fill=CREAM)
    d.rectangle([gx - 80, gy + 60, gx + 80, gy + 84], fill=CREAM)
    _border(d)
    strike = max(0.0, 1 - abs(t - dur * 0.62) / 0.35) if t > dur * 0.5 else 0.0
    return np.asarray(im), strike


def _head(t, dur):
    """a head in profile; the gold hormone pane at the base of the brain goes dark as amber drink rises"""
    im, d = _canvas(NB)
    _border(d)
    # head silhouette (facing left)
    hx, hy = W * 0.55, H * 0.42
    d.ellipse([hx - 330, hy - 360, hx + 300, hy + 300], fill=CREAM)
    d.polygon([(hx - 330, hy - 10), (hx - 420, hy + 110), (hx - 330, hy + 140), (hx - 340, hy + 230), (hx - 250, hy + 300),
               (hx - 60, hy + 320), (hx - 20, hy + 560), (hx + 260, hy + 560), (hx + 240, hy + 250)], fill=CREAM)
    # brain
    d.ellipse([hx - 250, hy - 300, hx + 240, hy + 60], fill=PURP)
    for k in range(5):
        y = hy - 240 + k * 60
        d.arc([hx - 230, y - 40, hx + 220, y + 60], 190, 350, fill=DPURP, width=14)
    # the hormone gland and its drops
    k_off = ease(np.clip((t - dur * 0.35) / (dur * 0.35), 0, 1))
    gl = GOLD if k_off < 0.5 else GREY
    d.ellipse([hx - 70, hy + 40, hx + 80, hy + 160], fill=gl)
    for n in range(6):
        y = hy + 180 + n * 80 + (t * 160) % 80 * (1 - k_off)
        if k_off > 0.5 and n > 1:
            continue
        d.ellipse([hx - 20, y - 24, hx + 30, y + 30], fill=GOLD if k_off < 0.5 else GREY)
    # amber drink rising from the bottom
    lvl = lerp(H * 0.995, H * 0.86, ease(np.clip(t / (dur * 0.5), 0, 1)))
    pts = [(x, lvl + math.sin(x / 70 + t * 4) * 22) for x in range(0, W + 40, 40)] + [(W, H), (0, H)]
    d.polygon(pts, fill=AMBER)
    _border(d)
    glow = np.zeros((H, W), np.float32)
    if k_off < 0.5:
        yy, xx = np.ogrid[:H, :W]
        glow = np.exp(-(((xx - hx) ** 2 + (yy - hy - 100) ** 2) / (150.0 ** 2))) * (1 - 2 * k_off) * 0.9
    return np.asarray(im), glow.astype(np.float32)


def _kidneys(t, dur):
    im, d = _canvas(NB)
    # spine-like column and two kidneys
    for k in range(7):
        d.rounded_rectangle([W / 2 - 50, 160 + k * 120, W / 2 + 50, 250 + k * 120], 20, fill=CREAM)
    for sgn in (-1, 1):
        cx, cy = W / 2 + sgn * 270, H * 0.36
        d.ellipse([cx - 170, cy - 250, cx + 170, cy + 250], fill=KID)
        d.ellipse([cx - sgn * 150 - 70, cy - 70, cx - sgn * 150 + 70, cy + 70], fill=NB)   # the notch
        d.ellipse([cx - 80, cy - 150, cx + 60, cy + 150], fill=RED)
        # ureter down to the bladder
        d.line([(cx - sgn * 100, cy + 60), (W / 2 + sgn * 90, H * 0.74)], fill=CREAM, width=34)
    # bladder
    d.ellipse([W / 2 - 230, H * 0.7, W / 2 + 230, H * 0.9], fill=CREAM)
    # blue water panes running down the tubes and out
    for n in range(10):
        ph = (t * 0.9 + n / 10) % 1
        for sgn in (-1, 1):
            x0, y0 = W / 2 + sgn * 170, H * 0.36 + 60
            x1, y1 = W / 2 + sgn * 90, H * 0.74
            x, y = lerp(x0, x1, ph), lerp(y0, y1, ph)
            d.ellipse([x - 26, y - 34, x + 26, y + 34], fill=LBLUE)
    fill_lv = ease(np.clip(t / (dur * 0.7), 0, 1))
    top = lerp(H * 0.9, H * 0.72, fill_lv)
    hw = 200 * math.sqrt(max(0.05, (H * 0.9 - top) / (H * 0.18)))
    d.chord([W / 2 - 215, H * 0.705, W / 2 + 215, H * 0.895], 0, 180, fill=LBLUE) if fill_lv > 0.55 else None
    d.ellipse([W / 2 - hw, min(top, H * 0.88), W / 2 + hw, H * 0.895], fill=LBLUE)
    # out of the bottom: drops leaving the frame
    for n in range(6):
        ph = (t * 1.4 + n / 6) % 1
        y = lerp(H * 0.9, H * 1.02, ph)
        d.ellipse([W / 2 - 22 + (n % 3 - 1) * 60, y - 30, W / 2 + 22 + (n % 3 - 1) * 60, y + 30], fill=LBLUE)
    _border(d)
    return np.asarray(im)


def frame(shot, t, dur):
    k = t / dur
    if shot == "s03":
        idx, strike = _clock(t, dur)
        img = glassify(idx, (lerp(0.2, 0.75, k), 0.15), 1.0 + 0.25 * strike)
        return np.clip(camera(img, lerp(1.0, 1.1, ease(k)), 0.5, lerp(0.5, 0.47, k)), 0, 255).astype(np.uint8)
    if shot == "s04":
        idx, glow = _head(t, dur)
        img = glassify(idx, (0.75, lerp(0.05, 0.2, k)), 1.0, lit=glow)
        return np.clip(camera(img, lerp(1.06, 1.14, ease(k)), lerp(0.55, 0.52, k), 0.5), 0, 255).astype(np.uint8)
    if shot == "s05":
        idx = _kidneys(t, dur)
        img = glassify(idx, (lerp(0.35, 0.65, k), 0.1), 1.08, bloom=2.2)
        return np.clip(camera(img, lerp(1.12, 1.04, ease(k)), 0.5, lerp(0.42, 0.55, ease(k))), 0, 255).astype(np.uint8)
    raise KeyError(shot)


SHOTS = {"s03": 3, "s04": 4, "s05": 5}
