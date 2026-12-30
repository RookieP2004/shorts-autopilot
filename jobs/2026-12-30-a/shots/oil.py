"""World 1: the coast in living oil paint (Style Atlas codeanim:living-oil-paint, blended with a painted-dusk palette).
Cretaceous version (hook: the sun races across a 23.5-hour sky; a sauropod herd on the waterline) and today's version
(landing: palms, a lighthouse, the Moon rising). Painted once per layer with oriented strokes + impasto light; the paint
"lives" by cross-fading two stroke passes; the sun, glitter, herd and Moon move per frame; the camera always moves."""
import os

import cv2
import numpy as np

from kit import (W, H, FPS, JOB, hexc, vgrad, noise, oil_paint, impasto, canvas_tooth, camera, over, add_glow, ease,
                 lerp, ease_out)

CACHE = os.path.join(JOB, "assets", "cache")
HZ = 0.585          # horizon (fraction of height)


def _sky(kind):
    if kind == "day":
        g = vgrad(H, W, [(0, "#4f86c9"), (0.3, "#8fb8e0"), (0.5, "#f3d9a8"), (HZ, "#ffe2a0")])
    elif kind == "dusk":
        g = vgrad(H, W, [(0, "#3b2c6b"), (0.22, "#7a3f86"), (0.4, "#e0687a"), (0.52, "#ff9e6a"), (HZ, "#ffd08a")])
    else:   # night (moonrise)
        g = vgrad(H, W, [(0, "#2a2a63"), (0.3, "#4a3d82"), (0.48, "#9a5a8c"), (HZ, "#e8957f")])
    cl = noise(H, W, 260, 11 if kind != "day" else 12, 4)
    band = np.exp(-((np.linspace(0, 1, H)[:, None] - 0.33) / 0.09) ** 2)
    cloud = np.clip((cl - 0.52) * 4.0, 0, 1) * band
    ccol = {"day": "#fff3e0", "dusk": "#ffb0a0", "night": "#c08ab8"}[kind]
    g = over(g, np.broadcast_to(hexc(ccol), g.shape), cloud * 0.75)
    g[int(HZ * H):] = g[int(HZ * H) - 1]
    return g


def _mid(kind):
    """sea + beach + far island, with alpha (sky shows above the horizon)"""
    hz = int(HZ * H)
    img = np.zeros((H, W, 3), np.float32)
    if kind == "day":
        sea = vgrad(H, W, [(HZ, "#d9b27e"), (0.63, "#4c8fb0"), (0.72, "#2f6a8e")])
        sand = vgrad(H, W, [(0.72, "#c9a77a"), (0.8, "#e3c08a"), (1.0, "#d6aa70")])
    else:
        sea = vgrad(H, W, [(HZ, "#ffb47a"), (0.62, "#a4587e"), (0.72, "#4a3a70")])
        sand = vgrad(H, W, [(0.72, "#8a5a6a"), (0.8, "#c9845f"), (1.0, "#9a5e4e")])
    img[:] = sea
    shore = (0.725 + 0.012 * np.sin(np.linspace(0, 7, W)) + 0.01 * (noise(1, W, 90, 4, 2)[0] - 0.5)) * H
    yy = np.arange(H)[:, None]
    sand_m = (yy > shore[None, :]).astype(np.float32)
    img = over(img, sand, sand_m)
    wet = np.exp(-((yy - shore[None, :] - 30) / 22.0) ** 2)
    img = over(img, img * 0.75 + hexc("#ffd6a0") * 0.25, wet * 0.6)
    a = (yy >= hz).astype(np.float32) * np.ones((1, W), np.float32)
    # far island (volcano in the Cretaceous, a headland with a lighthouse today)
    xs = np.arange(W)
    if kind == "day" or kind == "night":
        prof = hz - (70 * np.exp(-((xs - 820) / 170.0) ** 2) + 40 * np.exp(-((xs - 980) / 140.0) ** 2))
    else:
        prof = hz - (210 * np.clip(1 - np.abs(xs - 300) / 230.0, 0, 1) ** 1.3 + 25 * np.exp(-((xs - 470) / 120.0) ** 2))
    isl = (yy >= prof[None, :]) & (yy < hz + 4)
    icol = "#6b4a78" if kind != "day" else "#6f86a0"
    img[isl] = hexc(icol)
    a[isl] = 1
    if False:   # (plume removed)
        pl = noise(H, W, 120, 21, 3)
        cone = np.exp(-(((xs[None, :] - 300 - (hz - 210 - yy) * 0.35) / (40 + (hz - 210 - yy) * 0.25)) ** 2))
        pm = np.clip(cone * (yy < hz - 205) * (yy > hz - 620) * (pl * 1.4 - 0.2), 0, 1) * 0.55
        img = over(img, np.broadcast_to(hexc("#c98a9a"), img.shape), pm)
        a = np.maximum(a, pm)
    if kind != "dusk":   # lighthouse on the headland
        x0, y1 = 905, int(prof[905]) + 6
        cv2.rectangle(img, (x0 - 9, y1 - 70), (x0 + 9, y1), tuple(int(c) for c in hexc("#efe4d6")), -1)
        cv2.rectangle(img, (x0 - 9, y1 - 52), (x0 + 9, y1 - 40), tuple(int(c) for c in hexc("#c0453a")), -1)
        cv2.rectangle(img, (x0 - 12, y1 - 84), (x0 + 12, y1 - 70), tuple(int(c) for c in hexc("#3a3550")), -1)
        a[y1 - 86:y1 + 1, x0 - 13:x0 + 13] = 1
    return img, a


def _plants(kind):
    """foreground silhouettes, rim-lit: cycads and tree ferns (Cretaceous) or palms (today), left and right edges"""
    img = np.zeros((H, W, 3), np.float32)
    m = np.zeros((H, W), np.uint8)
    rng = np.random.default_rng(5 if kind == "dusk" else 6)
    dark = (60, 34, 52) if kind == "dusk" else ((40, 52, 60) if kind == "day" else (44, 30, 60))
    trunks = [(110, 1730, 1050, -0.12), (950, 1780, 1180, 0.1), (40, 1760, 1300, -0.04)]
    for bx, by, top, lean in trunks:
        pts = []
        for k in range(30):
            f = k / 29
            y = by - (by - top) * f
            x = bx + lean * (by - y) + 8 * np.sin(f * 3)
            pts.append((x, y))
        for k in range(29):
            w_ = int(lerp(30, 14, k / 29))
            cv2.line(m, tuple(int(v) for v in pts[k]), tuple(int(v) for v in pts[k + 1]), 255, w_, cv2.LINE_AA)
        tx, ty = pts[-1]
        n = 9 if kind == "dusk" else 8
        for j in range(n):
            ang = np.pi * (0.05 + 0.9 * j / (n - 1)) + rng.normal(0, 0.08)
            ln = rng.uniform(230, 330) if kind != "dusk" else rng.uniform(160, 250)
            fr = []
            for k in range(16):
                f = k / 15
                droop = (f ** 2) * (0.6 if kind != "dusk" else 0.25) * ln
                fr.append((tx - np.cos(ang) * ln * f, ty - np.sin(ang) * ln * f * 0.8 + droop))
            for k in range(15):
                wid = int(lerp(14, 3, k / 15))
                cv2.line(m, tuple(int(v) for v in fr[k]), tuple(int(v) for v in fr[k + 1]), 255, wid, cv2.LINE_AA)
                if kind != "dusk" or True:
                    px, py = fr[k]
                    dx, dy = fr[k + 1][0] - px, fr[k + 1][1] - py
                    nx, ny = -dy, dx
                    l = np.hypot(nx, ny) + 1e-6
                    for sgn in (-1, 1):
                        ll = (1 - k / 15) * (55 if kind != "dusk" else 38)
                        q = (int(px + sgn * nx / l * ll + dx * 0.6), int(py + sgn * ny / l * ll + dy * 0.6 + 12))
                        cv2.line(m, (int(px), int(py)), q, 255, 4, cv2.LINE_AA)
    mf = m.astype(np.float32) / 255
    img[:] = dark
    # rim light from the sun side (right) and a warm bounce
    sh = np.roll(mf, -5, axis=1)
    rim = np.clip(mf - sh, 0, 1)
    rcol = hexc("#ffb070") if kind != "day" else hexc("#ffe2b0")
    img = img + rim[..., None] * rcol * 0.9
    return img, mf


def _paint(name, base, mask=None, sizes=(30, 18, 10, 6), seed=1):
    os.makedirs(CACHE, exist_ok=True)
    p = os.path.join(CACHE, f"oil_{name}_{seed}.npz")
    if os.path.exists(p):
        z = np.load(p)
        return z["rgb"], z["a"]
    rgb, a, hgt = oil_paint(base, seed=seed, sizes=sizes, mask=mask)
    rgb = impasto(rgb, hgt, 0.22)
    rgb = np.clip(rgb + canvas_tooth(H, W, seed, 5)[..., None], 0, 255)
    if mask is not None:
        a = np.clip(a * 1.0, 0, 1) * np.clip(cv2.GaussianBlur(mask.astype(np.float32), (0, 0), 6) * 2.2, 0, 1)
    else:
        a = np.ones((H, W), np.float32)
    np.savez_compressed(p, rgb=rgb.astype(np.uint8), a=(a * 255).astype(np.uint8))
    return rgb.astype(np.uint8), (a * 255).astype(np.uint8)


_L = {}


def layers(kind):
    if kind in _L:
        return _L[kind]
    sky = _sky(kind)
    mid, ma = _mid(kind)
    pl, pm = _plants(kind)
    out = {}
    for seed in (1, 2):
        s_rgb, _ = _paint(f"sky_{kind}", sky, None, (72, 46, 26), seed)
        m_rgb, m_a = _paint(f"mid_{kind}", mid, ma, (44, 26, 14, 8), seed)
        p_rgb, p_a = _paint(f"pl_{kind}", pl, pm, (18, 10, 6), seed)
        out[seed] = (s_rgb, m_rgb, m_a, p_rgb, p_a)
    _L[kind] = out
    return out


def _boil(t):
    return 0.5 + 0.5 * np.sin(t * 2 * np.pi * 1.7)


def _mix(L, t, idx):
    k = _boil(t)
    a, b = L[1][idx].astype(np.float32), L[2][idx].astype(np.float32)
    return a * (1 - k) + b * k


def sauropod(img, x, y, s, phase, col=(52, 30, 46), rim=(255, 160, 100)):
    """a long-necked dinosaur silhouette walking right (generic, our own drawing); s = body length px"""
    m = np.zeros(img.shape[:2], np.uint8)
    bx, by = int(x), int(y - s * 0.42)
    cv2.ellipse(m, (bx, by), (int(s * 0.32), int(s * 0.17)), -4, 0, 360, 255, -1, cv2.LINE_AA)
    neck = [(bx + s * 0.22 + s * 0.42 * f, by - s * 0.05 - s * 0.55 * np.sin(f * 1.3) + s * 0.02 * np.sin(phase))
            for f in np.linspace(0, 1, 12)]
    for k in range(11):
        cv2.line(m, tuple(int(v) for v in neck[k]), tuple(int(v) for v in neck[k + 1]), 255,
                 int(lerp(s * 0.13, s * 0.05, k / 11)), cv2.LINE_AA)
    hx, hy = neck[-1]
    cv2.ellipse(m, (int(hx + s * 0.03), int(hy)), (int(s * 0.06), int(s * 0.03)), 8, 0, 360, 255, -1, cv2.LINE_AA)
    tail = [(bx - s * 0.25 - s * 0.55 * f, by - s * 0.02 + s * 0.12 * f + s * 0.03 * np.sin(phase + f * 3)) for f in np.linspace(0, 1, 12)]
    for k in range(11):
        cv2.line(m, tuple(int(v) for v in tail[k]), tuple(int(v) for v in tail[k + 1]), 255,
                 int(lerp(s * 0.12, s * 0.015, k / 11)), cv2.LINE_AA)
    for j, (lx, ph) in enumerate([(0.18, 0), (0.1, np.pi), (-0.16, np.pi), (-0.24, 0)]):
        sw = np.sin(phase + ph) * s * 0.06
        top = (int(bx + lx * s), int(by + s * 0.08))
        foot = (int(bx + lx * s + sw), int(y))
        cv2.line(m, top, foot, 255, int(s * 0.075), cv2.LINE_AA)
    mf = cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), 1.2)
    rimm = np.clip(mf - np.roll(mf, -4, axis=1), 0, 1)
    out = over(img, np.broadcast_to(np.array(col, np.float32), img.shape), mf * 0.96)
    return out + rimm[..., None] * np.array(rim, np.float32) * 0.8


def compose(kind, t, sun=None, herd=None, moon=None, zoom=1.04, focus=(0.5, 0.5)):
    """sun: (x, y frac); herd: list of (x frac, scale, phase); moon: (x, y frac, r px)"""
    L = layers(kind)
    img = _mix(L, t, 0)
    if sun is not None:
        sx, sy = sun[0] * W, sun[1] * H
        img = add_glow(img, sx, sy, 520, "#ff9a5a", 0.55)
        img = add_glow(img, sx, sy, 170, "#ffe0a0", 0.6 if kind == "day" else 0.9)
        cv2.circle(img, (int(sx), int(sy)), 62, (255, 238, 200), -1, cv2.LINE_AA)
    if moon is not None:
        mx, my, r = moon[0] * W, moon[1] * H, moon[2]
        img = add_glow(img, mx, my, r * 4, "#c8c8ff", 0.35)
        cv2.circle(img, (int(mx), int(my)), int(r), (244, 238, 228), -1, cv2.LINE_AA)
        for cx, cy, cr in [(-0.3, -0.2, 0.22), (0.25, 0.1, 0.16), (-0.05, 0.35, 0.12), (0.3, -0.35, 0.1)]:
            cv2.circle(img, (int(mx + cx * r), int(my + cy * r)), int(cr * r), (214, 206, 206), -1, cv2.LINE_AA)
    m_rgb = _mix(L, t, 1)
    m_a = _mix(L, t, 2) / 255.0
    img = over(img, m_rgb, m_a)
    if sun is not None or moon is not None:   # glitter path on the sea under the light
        lx = (sun or moon)[0] * W
        hz = int(HZ * H)
        rng = np.random.default_rng(int(t * FPS))
        for _ in range(140):
            yy = hz + int(rng.uniform(4, 0.13 * H) ** 1.0)
            spread = 18 + (yy - hz) * 0.5
            xx = int(lx + rng.normal(0, spread))
            ln = int(6 + (yy - hz) * 0.08)
            c = (255, 236, 190) if sun is not None else (230, 230, 255)
            cv2.line(img, (xx - ln, yy), (xx + ln, yy), c, 2, cv2.LINE_AA)
    if herd:
        for hx, sc, ph in herd:
            img = sauropod(img, hx * W, 0.722 * H + sc * 10, sc * 300, ph)
    p_rgb = _mix(L, t, 3)
    p_a = _mix(L, t, 4) / 255.0
    img = over(img, p_rgb, p_a)
    return camera(np.clip(img, 0, 255).astype(np.uint8), zoom, *focus)


def frame(shot, t, dur):
    k = t / dur
    if shot == "s00":   # hook: the sun races across a short Cretaceous sky
        ang = lerp(0.12, 0.92, ease(k * 0.95 + 0.02)) * np.pi
        sun = (0.5 - 0.42 * np.cos(ang), HZ - 0.36 * np.sin(ang))
        return compose("dusk", t, sun=sun, zoom=lerp(1.02, 1.1, ease(k)), focus=(0.5, lerp(0.5, 0.47, k)))
    if shot == "s01":   # the herd walks the waterline as the sun sets
        sun = (0.78, lerp(0.5, 0.56, k))
        herd = [(lerp(0.1, 0.32, k), 0.95, t * 4.2), (lerp(0.42, 0.62, k), 0.7, t * 4.2 + 1.3),
                (lerp(-0.12, 0.08, k), 0.55, t * 4.2 + 2.1)]
        return compose("dusk", t, sun=sun, herd=herd, zoom=lerp(1.12, 1.2, k), focus=(lerp(0.42, 0.5, k), 0.6))
    if shot == "s16":   # today: the sun touches the sea; Ved walks the sand (his contact shadow is drawn here)
        sun = (0.66, lerp(0.535, 0.575, k))
        img = compose("day", t, sun=sun, zoom=lerp(1.04, 1.1, ease(k)), focus=(lerp(0.52, 0.48, k), 0.52)).astype(np.float32) * 0.9
        q = ease(min(1.0, t / 2.2))                      # Ved's contact shadow on the sand (his feet path, job keys)
        fx_, fy_ = lerp(0.24, 0.36, q) * W, lerp(0.8625, 0.857, q) * H
        sh = np.zeros((H, W), np.float32)
        cv2.ellipse(sh, (int(fx_), int(fy_)), (int(0.085 * W), int(0.012 * H)), 0, 0, 360, 1.0, -1, cv2.LINE_AA)
        sh = cv2.GaussianBlur(sh, (0, 0), 7) * 0.55
        img = img * (1 - sh[..., None]) + np.array([70, 45, 40], np.float32) * sh[..., None]
        return np.clip(img, 0, 255).astype(np.uint8)
    if shot == "s17":   # moonrise: the loop back to the opening frame
        moon = (0.3, lerp(0.53, 0.42, ease_out(k)), 70)
        day = compose("day", t, moon=moon, zoom=lerp(1.1, 1.02, ease(k)), focus=(lerp(0.45, 0.5, k), lerp(0.47, 0.5, k))).astype(np.float32) * 0.9
        dusk = day * np.array([0.92, 0.72, 0.9], np.float32) + np.array([18, 4, 30], np.float32)   # twilight comes on
        q = ease(k) * 0.75
        return np.clip(day * (1 - q) + dusk * q, 0, 255).astype(np.uint8)
    raise KeyError(shot)


SHOTS = {"s00": 0, "s01": 1, "s16": 16, "s17": 17}
