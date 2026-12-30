"""World 4: light painting (Style Atlas codeanim:light-painting): a long exposure on a mountain observatory. Star trails
grow as the exposure runs, a green laser draws itself from the dome to the Moon, the Apollo mirror glints back, and a
light-painted ruler shows the Moon one step farther each year. Drawn per frame in world coordinates (camera moves never
upscale a raster). s14 is the comic beat's soft background (Ved stays sharp in front of it)."""
import math

import cv2
import numpy as np

from kit import W, H, FPS, TIMING, hexc, vgrad, noise, ease, ease_out, lerp, add_glow

SKY = vgrad(H, W, [(0, "#232c62"), (0.45, "#2f3478"), (0.62, "#5a3f86"), (0.7, "#8a5a8e"), (1, "#3a3060")])
SKY += (noise(H, W, 400, 61, 3)[..., None] - 0.5) * 18
GROUND = vgrad(H, W, [(0, "#3a3366"), (1, "#2a2650")]) + (noise(H, W, 30, 66, 3)[..., None] - 0.5) * 14
MOON_XY, MOON_R = (790.0, 430.0), 95.0
DOME = (600.0, 1238.0)
POLE = (150.0, 120.0)
_rng = np.random.default_rng(7)
TRAILS = [(_rng.uniform(80, 1900), _rng.uniform(0, 6.283), _rng.uniform(1, 2.6),
           [(255, 255, 255), (190, 210, 255), (255, 220, 190), (170, 190, 255)][_rng.integers(0, 4)]) for _ in range(240)]


def _ridge():
    xs = np.arange(-400, W + 400)
    y = 1290 - 90 * np.exp(-((xs - 600) / 260.0) ** 2) - 40 * np.sin(xs / 140.0) - 25 * np.sin(xs / 53.0 + 1)
    return xs, y


RX, RY = _ridge()


def _t_global(shot, t):
    sc = SHOTS[shot]
    return TIMING["scenes"][sc]["start"] - TIMING["scenes"][11]["start"] + t


CAMS = {"s11": (1.0, 1.08, (560, 1050), (650, 820)),
        "s12": (0.92, 0.98, (650, 860), (680, 800)),
        "s13": (1.9, 2.15, (760, 470), (800, 450)),
        "s14": (2.15, 2.25, (800, 450), (805, 445))}


def frame(shot, t, dur):
    g = _t_global(shot, t)
    k = ease(t / dur)
    z0, z1, f0, f1 = CAMS[shot]
    z = lerp(z0, z1, k)
    fx, fy = lerp(f0[0], f1[0], k), lerp(f0[1], f1[1], k)

    def P(x, y):
        return W / 2 + (x - fx) * z, H / 2 + (y - fy) * z

    # sky: the gradient follows the camera loosely (it is far away)
    off = int(np.clip((fy - 900) * 0.25, -300, 300))
    if off >= 0:
        img = np.concatenate([SKY[off:], np.repeat(SKY[-1:], off, axis=0)], axis=0).copy()
    else:
        img = np.concatenate([np.repeat(SKY[:1], -off, axis=0), SKY[:H + off]], axis=0).copy()
    light = np.zeros((H, W, 3), np.float32)          # everything that glows goes here, then bloom
    # star trails: arcs about the pole, longer as the exposure runs
    px, py = P(*POLE)
    sweep = 6 + 9 * g                                   # degrees of arc
    for r, a0, wdt, col in TRAILS:
        rr = int(r * z)
        if rr < 4:
            continue
        a0d = math.degrees(a0)
        cv2.ellipse(light, (int(px), int(py)), (rr, rr), 0, a0d, a0d + sweep, tuple(c * 0.55 for c in col),
                    max(1, int(wdt * min(z, 1.6))), cv2.LINE_AA)
    # the Moon
    mx, my = P(*MOON_XY)
    mr = MOON_R * z
    img = add_glow(img, mx, my, mr * 3.2, "#9aa0ff", 0.4 / max(1.0, z * 0.8))
    cv2.circle(img, (int(mx), int(my)), int(mr), (236, 232, 226), -1, cv2.LINE_AA)
    rng = np.random.default_rng(4)
    for _ in range(9):
        cx, cy, cr = rng.uniform(-0.55, 0.55), rng.uniform(-0.55, 0.55), rng.uniform(0.08, 0.2)
        if cx * cx + cy * cy < 0.5:
            cv2.circle(img, (int(mx + cx * mr), int(my + cy * mr)), int(cr * mr), (206, 200, 204), -1, cv2.LINE_AA)
    # the mirror glint (Apollo retroreflector) on the Moon's face
    gx, gy = mx - 0.28 * mr, my + 0.18 * mr
    blink = 0.5 + 0.5 * math.sin(g * 9)
    glint = 0.25 + 0.75 * blink if g < TIMING["scenes"][12]["start"] - TIMING["scenes"][11]["start"] else 0.6
    # the laser
    t12 = TIMING["scenes"][12]["start"] - TIMING["scenes"][11]["start"]
    dx_, dy_ = P(DOME[0], DOME[1] - 30)
    if g > t12 - 0.1:
        prog = ease_out((g - t12 + 0.1) / 0.9)
        ex, ey = lerp(dx_, gx, prog), lerp(dy_, gy, prog)
        cv2.line(light, (int(dx_), int(dy_)), (int(ex), int(ey)), (90, 255, 140), max(2, int(5 * z)), cv2.LINE_AA)
        cv2.line(light, (int(dx_), int(dy_)), (int(ex), int(ey)), (220, 255, 230), max(1, int(2 * z)), cv2.LINE_AA)
        if prog >= 1:
            glint = 1.0
            q = ((g - t12 - 0.8) * 0.9) % 1.0             # pulses returning down the beam
            for j in range(3):
                qq = (q + j / 3) % 1
                cx_, cy_ = lerp(gx, dx_, qq), lerp(gy, dy_, qq)
                cv2.circle(light, (int(cx_), int(cy_)), max(3, int(7 * z)), (255, 255, 255), -1, cv2.LINE_AA)
    cv2.circle(light, (int(gx), int(gy)), max(3, int(6 * z * (0.6 + glint))), (200, 255, 210), -1, cv2.LINE_AA)
    light = add_glow(light, gx, gy, 40 * z, "#7aff9a", glint * 0.8)
    # s13 on: the light-painted ruler beside the Moon: last year's edge and this year's
    t13 = TIMING["scenes"][13]["start"] - TIMING["scenes"][11]["start"]
    if g > t13 - 0.2:
        a = ease((g - t13 + 0.2) / 0.8)
        ox = mx + mr * 1.25
        for j, (col, dd) in enumerate([((255, 210, 120), 0.0), ((120, 230, 255), 0.28 * a)]):
            x = ox + dd * mr
            cv2.line(light, (int(x), int(my - mr * 0.9)), (int(x), int(my + mr * 0.9)), col, max(2, int(3 * z)), cv2.LINE_AA)
        y = int(my + mr * 1.05)
        cv2.line(light, (int(ox), y), (int(ox + 0.28 * mr * a), y), (255, 255, 255), max(2, int(2.5 * z)), cv2.LINE_AA)
    # bloom
    light = light.astype(np.float32)
    sm = cv2.resize(light, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    bl = (cv2.resize(cv2.GaussianBlur(sm, (0, 0), 2.3), (W, H)) * 1.4
          + cv2.resize(cv2.GaussianBlur(sm, (0, 0), 7.5), (W, H)) * 0.9)
    img = img + light + bl
    # the mountain ridge + observatory (in front of the light, rim-lit by the laser glow)
    pts = [P(x, y) for x, y in zip(RX[::8], RY[::8])]
    poly = np.array(pts + [(W + 50, H + 50), (-50, H + 50)], np.int32)
    ridge = np.zeros((H, W), np.uint8)
    cv2.fillPoly(ridge, [poly], 255, cv2.LINE_AA)
    rm = ridge.astype(np.float32) / 255
    ground = GROUND
    img = img * (1 - rm[..., None]) + ground * rm[..., None]
    rim = np.clip(rm - np.roll(rm, 4, axis=0), 0, 1)
    img += rim[..., None] * hexc("#8a7ad0") * 0.8
    # dome
    cx, cy = P(*DOME)
    cv2.rectangle(img, (int(cx - 70 * z), int(cy - 20 * z)), (int(cx + 70 * z), int(cy + 60 * z)), (120, 118, 150), -1, cv2.LINE_AA)
    cv2.ellipse(img, (int(cx), int(cy - 20 * z)), (int(70 * z), int(62 * z)), 0, 180, 360, (176, 174, 200), -1, cv2.LINE_AA)
    cv2.line(img, (int(cx), int(cy - 82 * z)), (int(cx - 8 * z), int(cy - 20 * z)), (40, 40, 70), max(2, int(9 * z)), cv2.LINE_AA)
    if g > t12 - 0.1:
        img = add_glow(img, cx, cy - 40 * z, 120 * z, "#5aff8a", 0.35)
    for wx in (-40, 40):
        cv2.rectangle(img, (int(cx + wx * z - 8 * z), int(cy + 10 * z)), (int(cx + wx * z + 8 * z), int(cy + 26 * z)), (255, 210, 140), -1)
    img = np.clip(img, 0, 255)
    if shot == "s14":
        img = 0.8 * cv2.resize(cv2.GaussianBlur(cv2.resize(img.astype(np.float32), (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), 3.5), (W, H))
        img = np.clip(img + bl * 0.5 + add_glow(np.zeros_like(img), mx, my, mr * 2.2, "#c8ccff", 0.3), 0, 255)
    return img.astype(np.uint8)


SHOTS = {"s11": 11, "s12": 12, "s13": 13, "s14": 14}
