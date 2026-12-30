"""World 3: flat-vector space (Style Atlas explainer:kurzgesagt-cosmos, grammar of the /kurzgesagt skill: deep navy-purple
space, twinkling stars, flat bodies lit from one side with a dark crescent and a soft glow). Seen from above the North
Pole: Earth spins, the Moon arrives, the ocean bulge rises toward it, Earth's spin carries the bulge ahead, the Moon's
pull on it brakes the spin, and the Moon spirals outward. One continuous action (global time g) cut into six shots,
each with its own camera. Continents are invented shapes (no real map, no borders). Bulge exaggerated (plated)."""
import math

import cv2
import numpy as np

from kit import W, H, FPS, TIMING, hexc, noise, ease, ease_out, lerp, add_glow

T0 = TIMING["scenes"][5]["start"]
R_E, R_M = 230.0, 66.0
LIGHT = np.array([-1.0, 0.0])          # the Sun is off to the left


def _bg():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt(((xx - W * 0.45) / W) ** 2 + ((yy - H * 0.42) / H) ** 2)
    a, b = hexc("#34407e"), hexc("#1f2856")
    img = a[None, None, :] * (1 - np.clip(d / 0.7, 0, 1))[..., None] + b[None, None, :] * np.clip(d / 0.7, 0, 1)[..., None]
    neb = noise(H, W, 420, 31, 4)
    neb2 = noise(H, W, 300, 32, 4)
    img += (np.clip(neb - 0.5, 0, 1) * 2)[..., None] * hexc("#6a4a9a")[None, None, :] * 0.18
    img += (np.clip(neb2 - 0.55, 0, 1) * 2)[..., None] * hexc("#3a6ab8")[None, None, :] * 0.25
    return img


BG = _bg()
_rng = np.random.default_rng(9)
STARS = np.c_[_rng.uniform(0, W, 260), _rng.uniform(0, H, 260), _rng.uniform(1.0, 3.2, 260), _rng.uniform(0, 6.28, 260),
              _rng.uniform(0.4, 1.0, 260)]


def _tex(n=900):
    """Earth seen from above the North Pole: ocean, invented continents, an ice cap"""
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    r = np.sqrt((xx - n / 2) ** 2 + (yy - n / 2) ** 2) / (n / 2)
    land = noise(n, n, 260, 41, 4)
    img = np.zeros((n, n, 3), np.float32)
    img[:] = hexc("#2a8fd8")
    sh = (land > 0.5) & (land <= 0.56)
    img[sh] = hexc("#49b2e8")
    ld = land > 0.56
    img[ld] = hexc("#78c46a")
    dz = ld & (noise(n, n, 120, 42, 3) > 0.6) & (r > 0.55)
    img[dz] = hexc("#efc66a")
    img[r < 0.2 + 0.03 * (noise(n, n, 60, 43, 2) - 0.5)] = hexc("#f2f9ff")
    cl = noise(n, n, 140, 44, 4)
    cloud = np.clip((cl - 0.6) * 5, 0, 1) * 0.8
    img = img * (1 - cloud[..., None]) + 255 * cloud[..., None]
    a = (r <= 1.0).astype(np.float32)
    return np.dstack([img, a * 255]).astype(np.uint8)


TEX = _tex()


def _shade_disc(rgba, size, crescent_col="#1c2a6e", glow_col="#7fc8ff"):
    """flat two-tone light: lit from the left, a dark crescent on the right, a thin bright rim on the lit edge"""
    n = rgba.shape[0]
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    nx, ny = (xx - n / 2) / (n / 2), (yy - n / 2) / (n / 2)
    nz = np.sqrt(np.clip(1 - nx ** 2 - ny ** 2, 0, 1))
    lam = nx * LIGHT[0] * 0.85 + nz * 0.53
    lit = np.clip((lam - 0.12) / 0.06, 0, 1)
    rgb = rgba[..., :3].astype(np.float32)
    dark = rgb * 0.38 + hexc(crescent_col) * 0.62
    out = dark * (1 - lit[..., None]) + rgb * lit[..., None]
    rim = np.clip(1 - (1 - np.sqrt(nx ** 2 + ny ** 2)) / 0.05, 0, 1) * (nx < 0) * (rgba[..., 3] > 0)
    out = out * (1 - rim[..., None] * 0.6) + hexc("#ffffff") * rim[..., None] * 0.6
    return np.dstack([out, rgba[..., 3]])


def _moon_tex(n=400):
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    r = np.sqrt((xx - n / 2) ** 2 + (yy - n / 2) ** 2) / (n / 2)
    img = np.zeros((n, n, 3), np.float32)
    img[:] = hexc("#c9c4cf")
    mare = noise(n, n, 140, 51, 3) > 0.58
    img[mare] = hexc("#9d98ad")
    rng = np.random.default_rng(52)
    for _ in range(22):
        cx, cy, cr = rng.uniform(0.1, 0.9) * n, rng.uniform(0.1, 0.9) * n, rng.uniform(0.02, 0.09) * n
        cv2.circle(img, (int(cx), int(cy)), int(cr), tuple(float(c) for c in hexc("#8f8aa0")), -1, cv2.LINE_AA)
        cv2.circle(img, (int(cx - cr * 0.2), int(cy - cr * 0.2)), int(cr * 0.75), tuple(float(c) for c in hexc("#b5b0c2")), -1, cv2.LINE_AA)
    return np.dstack([img, (r <= 1) * 255.0]).astype(np.uint8)


MOON = _shade_disc(_moon_tex(), 0, "#2a2460")


def _paste(img, rgba, cx, cy, size):
    s = max(4, int(size))
    sp = cv2.resize(rgba, (s, s), interpolation=cv2.INTER_AREA if s < rgba.shape[0] else cv2.INTER_LINEAR).astype(np.float32)
    x0, y0 = int(round(cx - s / 2)), int(round(cy - s / 2))
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + s), min(H, y0 + s)
    if xa >= xb or ya >= yb:
        return img
    sub = sp[ya - y0:yb - y0, xa - x0:xb - x0]
    a = sub[..., 3:4] / 255.0
    img[ya:yb, xa:xb] = img[ya:yb, xa:xb] * (1 - a) + sub[..., :3] * a
    return img


def _arrow_arc(img, cx, cy, r, a0, a1, col, width, head=1.0):
    """an arc arrow from angle a0 to a1 (radians, screen: y down), rounded caps, a triangle head at a1"""
    n = 40
    pts = [(cx + r * math.cos(lerp(a0, a1, k / n)), cy + r * math.sin(lerp(a0, a1, k / n))) for k in range(n + 1)]
    pts = np.array(pts, np.int32).reshape(-1, 1, 2)
    c = tuple(float(v) for v in hexc(col))
    cv2.polylines(img, [pts], False, c, int(width), cv2.LINE_AA)
    ex, ey = pts[-1, 0]
    d = 1 if a1 > a0 else -1
    tx, ty = -math.sin(a1) * d, math.cos(a1) * d           # tangent
    hl = width * 2.4 * head
    p1 = (ex + tx * hl, ey + ty * hl)
    nx, ny = -ty, tx
    tri = np.array([p1, (ex + nx * hl * 0.6, ey + ny * hl * 0.6), (ex - nx * hl * 0.6, ey - ny * hl * 0.6)], np.int32)
    cv2.fillConvexPoly(img, tri, c, cv2.LINE_AA)


def _arrow(img, x0, y0, x1, y1, col, width):
    c = tuple(float(v) for v in hexc(col))
    cv2.line(img, (int(x0), int(y0)), (int(x1), int(y1)), c, int(width), cv2.LINE_AA)
    dx, dy = x1 - x0, y1 - y0
    l = math.hypot(dx, dy) + 1e-6
    dx, dy = dx / l, dy / l
    hl = width * 2.6
    tri = np.array([(x1 + dx * hl, y1 + dy * hl), (x1 - dy * hl * 0.65, y1 + dx * hl * 0.65), (x1 + dy * hl * 0.65, y1 - dx * hl * 0.65)], np.int32)
    cv2.fillConvexPoly(img, tri, c, cv2.LINE_AA)


# --- the action, in global seconds g from the start of scene 5 ------------------------------------------------------
def _starts():
    s = [TIMING["scenes"][i]["start"] - T0 for i in range(5, 12)]
    return s


S = _starts()        # g at the start of scenes 5..11


def state(g):
    spin = 0.0
    # spin speed (rad/s), slows during the brake
    def sp(x):
        return 1.1 if x < S[4] else lerp(1.1, 0.55, ease((x - S[4]) / (S[5] - S[4]))) if x < S[5] else 0.55
    n = int(g * 30) + 1
    spin = sum(sp(k / 30.0) for k in range(n)) / 30.0
    moon_in = ease_out((g - S[1]) / 0.9)
    base_ang = math.radians(-58) - 0.05 * g
    D = 640.0 + (270.0 * ease((g - S[5]) / (S[6] - S[5] + 0.5)) if g > S[5] else 0)
    m_ang = base_ang
    if g < S[1] + 0.9:
        m_ang = base_ang + (1 - moon_in) * 0.9
    bulge = ease((g - S[2] - 0.2) / 1.6) if g > S[2] else 0.0
    lead = math.radians(36) * ease((g - S[3] - 0.1) / 1.4) if g > S[3] else 0.0
    return dict(spin=spin, moon_in=moon_in, m_ang=m_ang, D=D, bulge=bulge, lead=lead)


CAMS = {  # shot: (zoom0, zoom1, focus0 (world x,y), focus1)
    "s05": (1.55, 1.38, (0, 0), (20, -20)),
    "s06": (1.02, 0.8, (120, -160), (200, -250)),
    "s07": (0.9, 1.0, (150, -180), (110, -140)),
    "s08": (1.25, 1.42, (0, -10), (-10, -30)),
    "s09": (1.08, 0.98, (90, -110), (130, -170)),
    "s10": (0.82, 0.64, (160, -220), (200, -300)),
}
SC = {"s05": 5, "s06": 6, "s07": 7, "s08": 8, "s09": 9, "s10": 10}


def frame(shot, t, dur):
    g = TIMING["scenes"][SC[shot]]["start"] - T0 + t
    k = ease(t / dur)
    z0, z1, f0, f1 = CAMS[shot]
    z = lerp(z0, z1, k)
    fx, fy = lerp(f0[0], f1[0], k), lerp(f0[1], f1[1], k)

    def P(wx, wy):
        return W / 2 + (wx - fx) * z, H * 0.46 + (wy - fy) * z

    st = state(g)
    img = BG.copy()
    # stars: slight parallax, twinkle
    for x, y, r, ph, br in STARS:
        sx = (x - fx * z * 0.06) % W
        sy = (y - fy * z * 0.06) % H
        tw = 0.55 + 0.45 * math.sin(g * 2.3 + ph)
        c = 255 * br * tw
        cv2.circle(img, (int(sx), int(sy)), max(1, int(r * 0.7)), (c, c, min(255, c * 1.05)), -1, cv2.LINE_AA)
    ex, ey = P(0, 0)
    mx, my = P(st["D"] * math.cos(st["m_ang"]), st["D"] * math.sin(st["m_ang"]))
    # orbit path (dashed), and the outward spiral trail in s10
    if st["moon_in"] > 0.01:
        rr = int(640 * z)
        for a in range(0, 360, 6):
            a0, a1 = math.radians(a), math.radians(a + 3)
            cv2.line(img, (int(ex + rr * math.cos(a0)), int(ey + rr * math.sin(a0))),
                     (int(ex + rr * math.cos(a1)), int(ey + rr * math.sin(a1))), (150, 150, 210), 2, cv2.LINE_AA)
    if st["D"] > 641:
        pts = []
        for q in np.linspace(0, 1, 60):
            gg = S[5] + q * (g - S[5])
            s2 = state(gg)
            pts.append(P(s2["D"] * math.cos(s2["m_ang"] + (1 - q) * 1.2), s2["D"] * math.sin(s2["m_ang"] + (1 - q) * 1.2)))
        cv2.polylines(img, [np.array(pts, np.int32).reshape(-1, 1, 2)], False, tuple(float(c) for c in hexc("#ffd36a")), 5, cv2.LINE_AA)
    # glow behind Earth
    img = add_glow(img, ex, ey, R_E * z * 1.6, "#3a7ae0", 0.45)
    # the ocean bulge (behind the disc), pointing at the Moon plus the lead angle
    if st["bulge"] > 0.005:
        ang = st["m_ang"] + st["lead"] * -1          # Earth spins counter-clockwise seen from the north: ahead = -angle
        a_ = R_E * z * (1 + 0.32 * st["bulge"])
        b_ = R_E * z * 1.0
        m = np.zeros((H, W), np.uint8)
        cv2.ellipse(m, (int(ex), int(ey)), (int(a_), int(b_)), math.degrees(ang), 0, 360, 255, -1, cv2.LINE_AA)
        mf = m.astype(np.float32) / 255
        yy, xx = np.ogrid[:H, :W]
        lit = np.clip(((xx - ex) * LIGHT[0] / (R_E * z) + 0.2) / 0.1, 0, 1)
        col = hexc("#58b6ff")[None, None, :] * lit[..., None] + hexc("#2a3f8e")[None, None, :] * (1 - lit[..., None])
        img = img * (1 - mf[..., None] * 0.9) + col * mf[..., None] * 0.9
    # Earth (rotating texture, then light)
    rot = cv2.getRotationMatrix2D((TEX.shape[1] / 2, TEX.shape[0] / 2), math.degrees(st["spin"]), 1.0)
    tex = cv2.warpAffine(TEX, rot, (TEX.shape[1], TEX.shape[0]), flags=cv2.INTER_LINEAR)
    img = _paste(img, _shade_disc(tex, 0), ex, ey, 2 * R_E * z)
    # Moon
    if st["moon_in"] > 0.01:
        img = add_glow(img, mx, my, R_M * z * 2.4, "#b9b0ff", 0.35 + (0.4 * math.exp(-((g - S[1] - 0.5) / 0.4) ** 2)))
        img = _paste(img, MOON, mx, my, 2 * R_M * z)
    # line Earth -> Moon in the bulge shots
    if S[2] <= g < S[5]:
        al = min(1, (g - S[2]) / 0.5)
        for q in np.linspace(0.0, 1, 26)[::2]:
            p0 = (int(lerp(ex, mx, q)), int(lerp(ey, my, q)))
            p1 = (int(lerp(ex, mx, q + 0.02)), int(lerp(ey, my, q + 0.02)))
            cv2.line(img, p0, p1, (220 * al, 220 * al, 255 * al), 3, cv2.LINE_AA)
    # spin arrows (s08 on), the brake (s09)
    if g >= S[3] - 0.1:
        al = min(1, (g - S[3] + 0.1) / 0.4)
        r = R_E * z * 1.48
        a0 = -0.4 - st["spin"] * 0.15
        _arrow_arc(img, ex, ey, r, a0 + 2.2, a0 + 2.2 - 1.2 * al, "#ffffff", 9 * z)
        _arrow_arc(img, ex, ey, r, a0 + 5.3, a0 + 5.3 - 1.2 * al, "#ffffff", 9 * z)
    if S[4] <= g < S[5] + 0.3:
        al = ease((g - S[4]) / 0.6)
        ang = st["m_ang"] - st["lead"]
        bx, by = ex + math.cos(ang) * R_E * z * 1.3, ey + math.sin(ang) * R_E * z * 1.3
        tx, ty = lerp(bx, mx, 0.42 * al), lerp(by, my, 0.42 * al)
        _arrow(img, bx, by, tx, ty, "#ff8a4a", 12 * z)
        img = add_glow(img, bx, by, 60 * z, "#ff6a3a", 0.5 * al)
    if g >= S[5]:   # the Moon is pushed forward along its orbit
        al = ease((g - S[5]) / 0.5)
        tang = st["m_ang"] - math.pi / 2
        _arrow(img, mx + math.cos(tang) * R_M * z * 1.3, my + math.sin(tang) * R_M * z * 1.3,
               mx + math.cos(tang) * R_M * z * (1.3 + 1.8 * al), my + math.sin(tang) * R_M * z * (1.3 + 1.8 * al), "#ffd36a", 11 * z)
    return np.clip(img, 0, 255).astype(np.uint8)


SHOTS = {"s05": 5, "s06": 6, "s07": 7, "s08": 8, "s09": 9, "s10": 10}
