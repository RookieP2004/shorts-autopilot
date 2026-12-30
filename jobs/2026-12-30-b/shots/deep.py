"""World 2: the deep, told in living light (style lemo:firefly-pointillism, engine written for this job in numpy).
Everything is the same kind of soft point: Lena (amber, her own colour in every shot), the light-makers (a yellow-green
family), the drifting marine snow, the drowned city and the face in the temple. Depth is size and blur: every point
carries a fractional blur level and is splatted between two of five blur levels (sigma 1.0 / 2.1 / 4.8 / 10.5 / 23 px,
rendered at 1, 1, 1/2, 1/4, 1/8 resolution), with a halo two levels up; 1 - exp(-x) tone, gamma 2.2; a 180-degree
shutter (three samples) turns fast flight into streaks. One change from the medium for this story: a very dim teal
water column from above (the sunlight she sank past), so the frame never reads as an empty black screen.
Shots s09-s22 (scenes 9-22 of timing.json)."""
import math

import cv2
import numpy as np
from PIL import Image, ImageDraw

from kit import FPS, TIMING, W, H, ease, ease_out, font

SIG = [1.0, 2.1, 4.8, 10.5, 23.0]
RES = [1, 1, 2, 4, 8]                     # downscale factors
GAIN = [1.0, 1.55, 2.7, 5.2, 10.0]
AMBER = np.array([1.0, 0.74, 0.34], np.float32)
GREEN = np.array([0.78, 1.0, 0.46], np.float32)
FIRE = np.array([0.86, 1.0, 0.40], np.float32)
SNOW = np.array([0.55, 0.78, 0.74], np.float32)
COLD = np.array([0.70, 0.86, 1.0], np.float32)
TITLE = np.array([1.0, 0.90, 0.58], np.float32)


# ------------------------------------------------------------------ splatting
def splat(groups, exposure=1.0, bg=1.0, sun=0.0):
    """groups: list of (pts [S,N,2] shutter samples, bright N, col 3 or Nx3, blur N in 0..4)"""
    acc = [np.zeros((H // r + 1, W // r + 1, 3), np.float32) for r in RES]
    for pts, br, col, bl in groups:
        S = pts.shape[0]
        col = np.broadcast_to(np.asarray(col, np.float32), (len(br), 3))
        bl = np.clip(bl, 0, 4)
        lo = np.floor(bl).astype(int)
        hi = np.minimum(lo + 1, 4)
        fr = bl - lo
        for k in range(S):
            p = pts[k]
            ok = (p[:, 0] > -40) & (p[:, 0] < W + 40) & (p[:, 1] > -40) & (p[:, 1] < H + 40)
            for lev, wt in ((lo, 1 - fr), (hi, fr), (np.minimum(lo + 2, 4), np.full_like(fr, 0.32))):
                e = (br * wt / S)[:, None] * col
                for L in range(5):
                    sel = ok & (lev == L)
                    if not sel.any():
                        continue
                    r = RES[L]
                    x = np.clip((p[sel, 0] / r).astype(int), 0, W // r)
                    y = np.clip((p[sel, 1] / r).astype(int), 0, H // r)
                    np.add.at(acc[L], (y, x), e[sel] * GAIN[L])
    img = np.zeros((H, W, 3), np.float32)
    for L in range(5):
        a = cv2.GaussianBlur(acc[L], (0, 0), SIG[L] / RES[L])
        img += cv2.resize(a, (W, H), interpolation=cv2.INTER_LINEAR)[:H, :W] if RES[L] > 1 else a[:H, :W]
    img = 1 - np.exp(-img * exposure * 1.9)
    img = img ** (1 / 2.2)
    return img


_BG = {}


def water(sun=0.0, t=0.0):
    """dim teal water column (display space, 0..1), brighter at the top; sun lifts it (scene 9 still sees the day)"""
    if "g" not in _BG:
        y = np.linspace(0, 1, H, dtype=np.float32)[:, None]
        x = np.linspace(-1, 1, W, dtype=np.float32)[None, :]
        _BG["g"] = (np.exp(-y * 1.5) * (1 - 0.2 * x * x)).astype(np.float32)
        rng = np.random.default_rng(3)
        _BG["n"] = cv2.GaussianBlur(rng.random((H // 8, W // 8)).astype(np.float32), (0, 0), 3)
        _BG["grain"] = rng.normal(0, 1, (H, W)).astype(np.float32)
    g = _BG["g"]
    base = np.array([0.06, 0.17, 0.21], np.float32)
    k = 0.95 + 0.7 * sun
    n = cv2.resize(np.roll(_BG["n"], int(t * 4), axis=1), (W, H))
    out = g[..., None] * base * k * (0.95 + 0.1 * n[..., None]) + np.array([0.012, 0.03, 0.035], np.float32)
    return out


_YY, _XX = np.mgrid[0:H, 0:W].astype(np.float32)


def aura(x, y, rx, ry, col, k):
    """the light the glowing things throw into the water around them (display space)"""
    g = np.exp(-(((_XX - x) / rx) ** 2 + ((_YY - y) / ry) ** 2))
    return g[..., None] * np.asarray(col, np.float32) * k


def compose(groups, t, sun=0.0, exposure=1.0, fade=1.0, auras=()):
    img = splat(groups, exposure)
    bg = water(sun, t)
    for au in auras:
        bg = bg + aura(*au)
    img = 1 - (1 - img) * (1 - bg)
    img = img * fade + _BG["grain"][..., None] * 0.006
    return np.clip(img * 255, 0, 255)


# ------------------------------------------------------------------ rigs: capsules -> fixed points
class Rig:
    """a figure as capsules; outline points (dense) and fill points (sparse) are bound to normalised local coordinates,
    so poses and scale never resample; outline points inside another part are dimmed (union silhouette)"""

    def __init__(self, n_parts, seed, outline_density=0.75, fill=0.25, design=None):
        self.rng = np.random.default_rng(seed)
        self.design = design
        self.cache = None
        self.od, self.fd = outline_density, fill

    def bind(self, caps):
        rng = self.rng
        self.parts = []
        for (a, b, r0, r1) in caps:
            L = float(np.hypot(*(np.subtract(b, a)))) + 1e-3
            per = 2 * L + math.pi * (r0 + r1)
            no = max(12, int(per * self.od))
            nf = max(6, int((L * (r0 + r1) + math.pi * r0 * r0 * 0.5) * self.fd * 0.02))
            self.parts.append((rng.random(no), rng.random(nf), rng.uniform(-1, 1, nf), rng.random(no + nf)))

    def points(self, caps):
        if self.cache is None:
            self.bind(caps)
            self.cache = True
        outs, fills, dims = [], [], []
        for k, ((a, b, r0, r1), (uo, af, bf, _)) in enumerate(zip(caps, self.parts)):
            a, b = np.asarray(a, np.float32), np.asarray(b, np.float32)
            d = b - a
            L = float(np.hypot(*d)) + 1e-3
            ux, uy = d / L
            nx, ny = -uy, ux
            per = 2 * L + math.pi * (r0 + r1)
            s = uo * per
            o = np.zeros((len(uo), 2), np.float32)
            # side 1: a->b at +normal
            m1 = s < L
            o[m1] = a + np.outer(s[m1], [ux, uy]) + np.outer(r0 + (r1 - r0) * s[m1] / L, [nx, ny])
            m2 = (s >= L) & (s < L + math.pi * r1)
            ang = (s[m2] - L) / max(r1, 1e-3)
            o[m2] = b + r1 * (np.outer(np.cos(ang), [nx, ny]) + np.outer(np.sin(ang), [ux, uy]))
            m3 = (s >= L + math.pi * r1) & (s < 2 * L + math.pi * r1)
            q = s[m3] - L - math.pi * r1
            o[m3] = b - np.outer(q, [ux, uy]) - np.outer(r1 + (r0 - r1) * q / L, [nx, ny])
            m4 = s >= 2 * L + math.pi * r1
            ang = (s[m4] - 2 * L - math.pi * r1) / max(r0, 1e-3)
            o[m4] = a - r0 * (np.outer(np.cos(ang), [nx, ny]) + np.outer(np.sin(ang), [ux, uy]))
            rr = r0 + (r1 - r0) * af
            f = a + np.outer(af * L, [ux, uy]) + np.outer(bf * rr * 0.9, [nx, ny])
            outs.append(o)
            fills.append(f)
        # occlusion: outline points inside another part dim to a few percent
        caps_np = [(np.asarray(a, np.float32), np.asarray(b, np.float32), r0, r1) for a, b, r0, r1 in caps]
        bright = []
        for k, o in enumerate(outs):
            ins = np.zeros(len(o), bool)
            for j, (a, b, r0, r1) in enumerate(caps_np):
                if j == k:
                    continue
                d = b - a
                L2 = float(d @ d) + 1e-6
                tt = np.clip(((o - a) @ d) / L2, 0, 1)
                pr = a + tt[:, None] * d
                ins |= np.hypot(*(o - pr).T) < (r0 + (r1 - r0) * tt) * 0.92
            bright.append(np.where(ins, 0.05, 1.0))
        P = np.concatenate(outs + fills)
        B = np.concatenate(bright + [np.full(len(f), 0.30) for f in fills])
        return P, B


def limb(start, ang, length):
    return np.asarray(start, np.float32) + length * np.array([math.sin(ang), math.cos(ang)], np.float32)


def mira_caps(p):
    """p: pose dict of angles (radians, 0 = pointing down, + = toward her front); body faces right at flip=False"""
    hip = np.zeros(2, np.float32)
    neck = np.array([4, -182], np.float32)
    caps = [(hip, neck, 36, 40)]                                       # torso
    caps.append(((-2, -6), (2, 64), 44, 50))                           # wrap
    hd = neck + np.array([8, -52], np.float32) + np.array(p.get("headoff", (0, 0)), np.float32)
    caps.append((hd, hd + np.array([1, 0], np.float32), 46, 46))       # head
    caps.append((hd + (-30, -24), hd + (-29, -24), 22, 22))            # bun
    br = hd + np.array([-40, -6], np.float32)
    for k in range(3):
        nb = br + np.array([-6 - 4 * math.sin(p.get("t", 0) * 2 + k), 22], np.float32)
        caps.append((br, nb, 10 - 2 * k, 9 - 2 * k))
        br = nb
    sh = np.array([4, -162], np.float32)
    for (a1, a2) in p.get("arms", [(0.3, 0.6), (0.6, 0.9)]):
        el = limb(sh, a1, 80)
        hn = limb(el, a2, 76)
        caps += [(sh, el, 16, 14), (el, hn, 13, 11)]
    for (a1, a2) in p.get("legs", [(0.05, -0.05), (-0.1, -0.15)]):
        kn = limb((0, 40), a1, 112)
        ft = limb(kn, a2, 110)
        caps += [((0, 40), kn, 19, 15), (kn, ft, 15, 11)]
    return caps


def place(P, x, y, s, a=0.0, flip=False):
    P = P.copy()
    if flip:
        P[:, 0] *= -1
    c, sn = math.cos(a), math.sin(a)
    X = P[:, 0] * c - P[:, 1] * sn
    Y = P[:, 0] * sn + P[:, 1] * c
    return np.stack([X * s + x, Y * s + y], -1)


MIRA = Rig(0, 7)
FACE = Rig(0, 8, outline_density=0.8, fill=0.2)


def mira_pts(pose, x, y, s, a, t, breath=1.0, flip=False):
    pose = {**pose, "t": t}
    P, B = MIRA.points(mira_caps(pose))
    rng = np.random.default_rng(5)
    ph = rng.random(len(B)) * 6.28
    br = B * (1 + 0.22 * np.sin(t * 2.2 + ph)) * breath
    spark = rng.random(len(B)) > 0.985
    br = br * np.where(spark, 3.0, 1.0)
    return place(P, x, y, s, a, flip), br * 2.1


POSES = {
    "sink":  {"arms": [(-2.6, -2.9), (-2.4, -2.6)], "legs": [(0.15, 0.0), (-0.2, -0.3)]},
    "curl":  {"arms": [(0.9, 1.9), (1.1, 2.1)], "legs": [(1.5, 0.1), (1.3, -0.1)], "headoff": (10, 18)},
    "reach": {"arms": [(1.8, 1.9), (0.5, 0.9)], "legs": [(0.2, -0.1), (-0.15, -0.35)]},
    "open":  {"arms": [(2.3, 2.5), (-2.3, -2.5)], "legs": [(0.3, 0.2), (-0.3, -0.2)]},
    "swim":  {"arms": [(2.9, 3.0), (2.6, 2.9)], "legs": [(0.2, 0.3), (-0.2, -0.5)]},
    "stand": {"arms": [(0.2, 0.3), (-0.15, -0.1)], "legs": [(0.05, 0.0), (-0.1, -0.05)]},
}


def blend_pose(a, b, k):
    A, B = POSES[a], POSES[b]
    out = {}
    for key in ("arms", "legs"):
        out[key] = [tuple(x + (y - x) * k for x, y in zip(pa, pb)) for pa, pb in zip(A[key], B[key])]
    ha, hb = np.array(A.get("headoff", (0, 0))), np.array(B.get("headoff", (0, 0)))
    out["headoff"] = tuple(ha + (hb - ha) * k)
    return out


# ------------------------------------------------------------------ creatures and the world
def snow(n, t, seed=1, speed=40, depth=(0.6, 3.6), bright=0.10, drift_up=True):
    """marine snow: dim points at random depth; drifting up past a sinking camera (or slowly down)"""
    rng = np.random.default_rng(seed)
    x0 = rng.random(n) * W
    y0 = rng.random(n) * H
    dp = rng.uniform(*depth, n)
    sp = speed * (0.4 + dp / 3)
    ph = rng.random(n) * 6.28

    def at(tt):
        y = (y0 - (sp * tt if drift_up else -sp * tt)) % (H + 80) - 40
        x = x0 + 18 * np.sin(tt * 0.5 + ph)
        return np.stack([x, y], -1)
    br = bright * (0.5 + rng.random(n)) * (1 + 0.3 * np.sin(t * 1.3 + ph))
    return at, br, dp


def shutter(fn, t, dt=1 / FPS * 0.5):
    return np.stack([fn(t - dt / 2), fn(t), fn(t + dt / 2)])


def jelly(cx, cy, s, t, seed):
    """a bell (arc) and four trailing tentacles, pulsing"""
    rng = np.random.default_rng(seed)
    pul = 1 + 0.12 * math.sin(t * 3 + seed)
    a = rng.random(220) * math.pi
    bell = np.stack([cx + 60 * s * pul * np.cos(math.pi + a), cy - 50 * s / pul * np.sin(a)], -1)
    rim = np.stack([cx + 60 * s * pul * np.cos(np.linspace(0, math.pi, 50) + math.pi) * 1.0,
                    cy + 4 * np.sin(np.linspace(0, 6, 50))], -1)
    tents = []
    for k in range(4):
        u = rng.random(60)
        xs = cx + (-36 + 24 * k) * s + 12 * s * np.sin(u * 7 - t * 3 + k)
        ys = cy + u * 170 * s
        tents.append(np.stack([xs, ys], -1))
    P = np.concatenate([bell, rim] + tents)
    B = np.concatenate([np.full(len(bell), 0.75), np.full(50, 1.0), np.full(240, 0.45)])
    return P, B


def fish(cx, cy, s, t, seed, heading=0.0):
    rng = np.random.default_rng(seed)
    u = rng.random(120) * 2 * math.pi
    body = np.stack([62 * np.cos(u), 22 * np.sin(u)], -1)
    v = rng.random(40)
    w = math.sin(t * 6 + seed) * 10
    tail = np.stack([-62 - 34 * v, (v * 26) * np.where(rng.random(40) > 0.5, 1, -1) + w * v], -1)
    eye = np.array([[40, -6]], np.float32)
    lure = np.stack([28 + 30 * np.linspace(0, 1, 14), -22 - 30 * np.sin(np.linspace(0, 1.6, 14))], -1)
    P = np.concatenate([body, tail, eye, lure])
    c, sn = math.cos(heading), math.sin(heading)
    P = np.stack([P[:, 0] * c - P[:, 1] * sn, P[:, 0] * sn + P[:, 1] * c], -1) * s + [cx, cy]
    B = np.concatenate([np.full(120, 0.6), np.full(40, 0.5), [4.0], np.full(14, 0.5)])
    B[-1] = 5.0
    return P, B


def school(n_j, n_f, t, seed, flow=0.0, spread=1.0, cx=W / 2, cy=H / 2):
    """the light-makers around her; flow > 0 streams them all one way (left to right)"""
    rng = np.random.default_rng(seed)
    out = []
    for k in range(n_j + n_f):
        bx = rng.uniform(-0.1, 1.1) * W
        by = rng.uniform(0.05, 0.95) * H
        dp = rng.uniform(0.2, 2.3)
        s = rng.uniform(0.45, 1.1) / (0.6 + dp * 0.35)
        x = cx + (bx - cx) * spread + flow * (180 + 120 * (3.4 - dp)) * t
        x = (x + 200) % (W + 400) - 200
        y = cy + (by - cy) * spread + 20 * math.sin(t * 0.8 + k)
        if k < n_j:
            P, B = jelly(x, y, s, t, seed + k)
        else:
            P, B = fish(x, y, s, t, seed + k, heading=0.15 * math.sin(t + k) if flow == 0 else 0.0)
        out.append((P, B, dp))
    return out


def text_pts(text, cx, cy, size, fontname="PlayfairDisplaySC-Bold.ttf", step=4):
    im = Image.new("L", (W, 400), 0)
    d = ImageDraw.Draw(im)
    f = font(fontname, size)
    tw = d.textlength(text, font=f)
    d.text(((W - tw) / 2, 100), text, font=f, fill=255)
    a = np.asarray(im)
    rng = np.random.default_rng(len(text))
    ys, xs = np.mgrid[0:400:step, 0:W:step]
    xs = xs + rng.uniform(-1, 1, xs.shape)
    ys = ys + rng.uniform(-1, 1, ys.shape)
    sel = a[np.clip(ys.astype(int), 0, 399), np.clip(xs.astype(int), 0, W - 1)] > 128
    P = np.stack([xs[sel] - W / 2 + cx, ys[sel] - 100 - size * 0.6 + cy], -1)
    return P


def city(t, cy=1350, scale=1.0, cx=W / 2, seed=3):
    """the drowned city: towers, domes and arches as dotted outlines, windows as single points"""
    rng = np.random.default_rng(seed)
    pts, br, dps = [], [], []
    xs = np.linspace(-160, W + 160, 11)
    for k, x in enumerate(xs):
        dp = 0.6 + 2.6 * rng.random()
        h = rng.uniform(260, 700) / (0.7 + dp * 0.25)
        w = rng.uniform(70, 140) / (0.7 + dp * 0.25)
        base = cy + 40 * dp
        n = int((2 * h + w) * 0.5)
        u = rng.random(n) * (2 * h + w)
        P = np.zeros((n, 2), np.float32)
        m1 = u < h
        P[m1] = np.stack([np.full(m1.sum(), x - w / 2), base - u[m1]], -1)
        m2 = (u >= h) & (u < h + w)
        P[m2] = np.stack([x - w / 2 + (u[m2] - h), np.full(m2.sum(), base - h)], -1)
        m3 = u >= h + w
        P[m3] = np.stack([np.full(m3.sum(), x + w / 2), base - (u[m3] - h - w)], -1)
        dome = rng.random(50) * math.pi
        D = np.stack([x + w / 2 * np.cos(math.pi + dome), base - h - w * 0.45 * np.sin(dome)], -1)
        win = np.stack([x + rng.uniform(-w / 3, w / 3, 10), base - rng.uniform(40, h - 30, 10)], -1)
        Q = np.concatenate([P, D, win])
        B = np.concatenate([np.full(len(P) + 50, 0.45), np.full(10, 2.2 * (0.6 + 0.4 * np.sin(t * 2 + k)))])
        Q = (Q - [cx, cy]) * scale + [cx, cy]
        pts.append(Q); br.append(B); dps.append(np.full(len(Q), dp))
    return np.concatenate(pts), np.concatenate(br), np.concatenate(dps)


def face_pts(cx, cy, s, t, jaw=0.0, eye=1.0):
    """the face of light in the temple: Lena's own profile (the same outline as her shadow puppet), in amber"""
    from shadow import rot as srot
    # profile facing right: crown, forehead, brow, nose tip, under-nose, upper lip, mouth line, lower lip, chin, jaw
    head = np.array([[-40, -250], [-34, -282], [-12, -300], [16, -302], [36, -292], [46, -276], [48, -262],
                     [52, -256], [66, -240], [56, -234], [55, -229], [60, -226]], np.float32)
    jaw_pts = np.array([[60, -226], [52, -222], [58, -217], [52, -210], [50, -202], [40, -192], [24, -190],
                        [14, -196], [8, -180], [-14, -180], [-20, -206], [-36, -226]], np.float32)
    poly = np.concatenate([head, jaw_pts])
    for _ in range(2):                                   # Chaikin: a smooth carved profile
        q0, q1 = poly, np.roll(poly, -1, 0)
        poly = np.stack([0.75 * q0 + 0.25 * q1, 0.25 * q0 + 0.75 * q1], 1).reshape(-1, 2)
    seg = np.diff(np.concatenate([poly, poly[:1]]), axis=0)
    ln = np.hypot(*seg.T)
    cum = np.concatenate([[0], np.cumsum(ln)])
    rng = np.random.default_rng(9)
    u = rng.random(1400) * cum[-1]
    idx = np.searchsorted(cum, u, side="right") - 1
    f = (u - cum[idx]) / np.maximum(ln[idx], 1e-6)
    P = poly[idx] + seg[idx] * f[:, None]
    # inner fill: sparse, inside the outline (rejection from the bbox)
    q = rng.uniform(poly.min(0), poly.max(0), (900, 2)).astype(np.float32)
    from matplotlib.path import Path
    inside = Path(poly).contains_points(q)
    Fp = q[inside]
    eye_c = np.array([38, -254], np.float32)
    ang = rng.random(40) * 6.28
    E = eye_c + np.stack([7 * np.cos(ang), 3.5 * eye * np.sin(ang)], -1)
    hair = rng.random(400)
    hr = np.sqrt(rng.random(400))
    hp = np.stack([-34 + 24 * hr * np.cos(hair * 6.28), -262 + 22 * hr * np.sin(hair * 6.28)], -1)
    P = np.concatenate([P, Fp, E, hp])
    B = np.concatenate([np.full(1400, 1.0), np.full(len(Fp), 0.25), np.full(40, 2.4 * eye), np.full(400, 0.35)])
    P = (P - [10, -240]) * s + [cx, cy]
    return P, B


def gather(P_target, t, t0, t1, seed, origin=None, swirl=1.2):
    """points fly from scattered positions (or origin) to their target with a swirl, per-point staggered"""
    rng = np.random.default_rng(seed)
    n = len(P_target)
    if origin is None:
        origin = np.stack([rng.uniform(-200, W + 200, n), rng.uniform(-200, H + 200, n)], -1)
    delay = rng.random(n) * 0.35
    k = np.clip((t - t0 - delay * (t1 - t0)) / ((t1 - t0) * 0.65), 0, 1)
    k = k * k * (3 - 2 * k)
    c = P_target.mean(0)
    P = origin + (P_target - origin) * k[:, None]
    a = (1 - k) * swirl
    d = P - c
    P = c + np.stack([d[:, 0] * np.cos(a) - d[:, 1] * np.sin(a), d[:, 0] * np.sin(a) + d[:, 1] * np.cos(a)], -1)
    return P, k


def env(scene, t):
    e = TIMING["scenes"][scene]["envelope"]
    k = int(t * FPS)
    return float(np.clip(e[min(len(e) - 1, k)] / (max(e) + 1e-6), 0, 1)) if e and 0 <= k < len(e) else 0.0


# ------------------------------------------------------------------ shots
def g_snow(t, n=1600, seed=1, speed=40, bright=0.09, cam_y=0.0):
    at, br, dp = snow(n, t, seed, max(speed, 55), depth=(0.3, 1.6), bright=bright * 0.55)
    fn = lambda tt: at(tt) + [0, cam_y]
    return (shutter(fn, t), br, SNOW, dp)


def g_mira(pose, x, y, s, a, t, breath=1.0, blur=0.25, flip=False, vel=(0, 0)):
    P, B = mira_pts(pose, x, y, s, a, t, breath, flip)
    dv = np.array(vel, np.float32) / FPS * 0.5
    return (np.stack([P - dv, P, P + dv]), B, AMBER, np.full(len(B), max(blur, 0.55)))


def s09(t, d):
    """'I sank past the sunlight, into the black.' Lena's amber points sink past us; the light column fades above"""
    k = t / d
    sun = 1.0 - 0.75 * ease(k)
    y = 700 + 380 * ease(k)
    return compose([g_snow(t, speed=120, bright=0.12),
                    g_mira(POSES["sink"], 560 + 20 * math.sin(t), y, 1.15, 0.35 + 0.1 * math.sin(t * 0.7), t,
                           blur=0.3, vel=(0, 60))], t, sun=sun,
                   auras=[(540, -200, 700, 900, (0.55, 0.8, 0.85), 0.30 * sun), (560, y - 130, 260, 330, AMBER, 0.12)])


def s10(t, d):
    """'My chest burned.' Close on her: the points pulse fast, breath-bubbles of light escape upward"""
    k = t / d
    rng = np.random.default_rng(4)
    nb = 90
    ph = rng.random(nb)
    bub = lambda tt: np.stack([620 + 60 * np.sin(ph * 30 + tt * 3) + rng.normal(0, 1, nb) * 0,
                               820 - ((tt * 260 + ph * 900) % 900)], -1)
    gb = (shutter(bub, t), np.full(nb, 0.7), COLD * 0.8 + AMBER * 0.2, np.full(nb, 1.4))
    pose = blend_pose("sink", "curl", ease(k))
    return compose([g_snow(t, n=900, speed=60, bright=0.07), gb,
                    g_mira(pose, 520, 1330, 2.2, 0.15, t, breath=1 + 0.45 * abs(math.sin(t * 9)), blur=0.35)],
                   t, sun=0.22, exposure=0.95, auras=[(560, 1050, 420, 520, AMBER, 0.16 * (1 + 0.4 * abs(math.sin(t * 9))))])


def s11(t, d):
    """'I counted my last heartbeats.' Curled small in the dark; each heartbeat is a dimming ripple through her"""
    k = t / d
    beat = sum(math.exp(-((t - b) / 0.07) ** 2) for b in (0.25, 0.95, 1.85))
    br = (1.0 - 0.55 * ease(k)) * (1 + 0.9 * beat)
    return compose([g_snow(t, n=1300, speed=25, bright=0.06),
                    g_mira(POSES["curl"], 540, 1050, 0.95 - 0.08 * k, 0.6 + 0.2 * k, t, breath=br, blur=0.5)],
                   t, sun=0.12, auras=[(540, 960, 300, 330, AMBER, 0.15 * br)])


def s12(t, d):
    """'Then the pearl went warm... and I could breathe.' The guiding light: the pearl in her hand is the brightest
    point of the film; on 'breathe' she brightens and opens out"""
    k = t / d
    op = ease(np.clip((t - 2.2) / 1.0, 0, 1))
    pose = blend_pose("curl", "open", op)
    x, y, s = 540, 1100, 1.25
    P, B = mira_pts(pose, x, y, s, 0.6 * (1 - op), t, 0.5 + 0.8 * op)
    glow = ease(np.clip((t - 0.2) / 1.6, 0, 1))
    hand = P[np.argmax(P[:, 0])] if op > 0.5 else np.array([x + 40 * s, y - 120 * s])
    pearl = np.repeat(np.array([[x + 30, y - 110]], np.float32), 30, 0) + np.random.default_rng(1).normal(0, 3, (30, 2))
    gp = (np.stack([pearl] * 3), np.full(30, 1.2 + 4 * glow), np.array([1.0, 0.92, 0.75], np.float32), np.full(30, 0.6 + 1.6 * glow))
    return compose([g_snow(t, n=1300, speed=20, bright=0.06),
                    (np.stack([P] * 3), B * 1.7, AMBER, np.full(len(B), 0.55)), gp], t, sun=0.1 + 0.1 * glow,
                   auras=[(x + 30, y - 110, 260 + 140 * glow, 260 + 140 * glow, (1.0, 0.85, 0.6), 0.10 + 0.22 * glow)])


def s13(t, d):
    """'And the dark... lit up.' A synchronous flash ripples out from the pearl: thousands of lights wake (focus pull)"""
    k = t / d
    sch = school(14, 22, t, 21, spread=1.0)
    groups = [g_snow(t, n=1500, speed=15, bright=0.08)]
    t0 = 1.2
    for P, B, dp in sch:
        dist = np.hypot(P.mean(0)[0] - 540, P.mean(0)[1] - 1100)
        on = np.clip((t - t0 - dist / 900) / 0.4, 0, 1)
        flash = 1 + 2.6 * math.exp(-((t - t0 - dist / 900 - 0.08) / 0.1) ** 2)
        blur = dp + (1 - on) * 1.5
        groups.append((np.stack([P] * 3), B * on * flash * 0.8, FIRE if len(P) < 300 else GREEN, np.full(len(B), blur)))
    groups.append(g_mira(POSES["open"], 540, 1100, 0.9, 0.0, t, breath=1.2, blur=0.3))
    return compose(groups, t, sun=0.1, exposure=1.0)


def s14(t, d):
    """'Down here, three of every four creatures make their own light.' The light-makers all around her; four of
    them gather in a row and three light up"""
    k = t / d
    sch = school(10, 16, t + 3, 21, spread=1.05)
    groups = [g_snow(t, n=1300, speed=15, bright=0.07)]
    for P, B, dp in sch:
        if P.mean(0)[1] < 860:
            continue
        groups.append((np.stack([P] * 3), B * 0.55, GREEN if len(P) > 300 else FIRE, np.full(len(B), dp + 0.6)))
    groups.append(g_mira(POSES["open"], 540, 1250, 0.55, 0.0, t, blur=1.2))
    for j in range(4):
        lit = j < 3
        on = ease(np.clip((t - 0.6 - j * 0.35) / 0.4, 0, 1))
        P, B = fish(240 + j * 200, 640, 1.05, t, 90 + j)
        groups.append((np.stack([P] * 3), B * (0.15 + (2.2 if lit else 0.0) * on), FIRE if lit else SNOW, np.full(len(B), 0.2)))
    tp = text_pts("3 IN 4 GLOW", W / 2, 470, 96)
    on = ease(np.clip((t - 1.6) / 0.6, 0, 1))
    groups.append((np.stack([tp] * 3), np.full(len(tp), 1.6 * on), TITLE, np.full(len(tp), 0.1)))
    return compose(groups, t, sun=0.12)


def s15(t, d):
    """'Cold light.' Macro on one jellyfish: its bell pulses, cold-edged"""
    P, B = jelly(540, 760, 4.2, t, 5)
    return compose([g_snow(t, n=1000, speed=12, bright=0.08), (np.stack([P] * 3), B * 3.4, GREEN, np.full(len(B), 0.6))],
                   t, sun=0.15, auras=[(540, 700, 380, 300, GREEN, 0.16 * (1 + 0.12 * math.sin(t * 3 + 5)))])


def s16(t, d):
    """'Chemistry, burning without fire.' A lantern fish's belly lights in pulses down its side; no flame anywhere"""
    k = t / d
    P, B = fish(540, 900, 5.0 + 0.5 * k, t, 33, heading=0.05 * math.sin(t))
    rng = np.random.default_rng(2)
    ph = (P[:, 0] - P[:, 0].min()) / 600
    wave = 0.4 + 1.4 * np.clip(np.sin(t * 5 - ph * 7), 0, 1)
    return compose([g_snow(t, n=1000, speed=12, bright=0.08), (np.stack([P] * 3), B * wave * 3.2, FIRE, np.full(len(B), 0.6))],
                   t, sun=0.15, auras=[(560, 900, 420, 220, FIRE, 0.16)])


def s17(t, d):
    """'And every one of them was swimming the same way.' The whole field streams left to right; Lena swims with it"""
    sch = school(10, 24, t, 41, flow=1.0)
    groups = [g_snow(t, n=1200, speed=10, bright=0.07)]
    for P, B, dp in sch:
        v = np.array([180 + 120 * (3.4 - dp), 0], np.float32) / FPS * 0.5
        groups.append((np.stack([P - v, P, P + v]), B * 0.7, GREEN if len(P) > 300 else FIRE, np.full(len(B), dp)))
    groups.append(g_mira(POSES["swim"], 470 + 40 * math.sin(t), 1080, 0.8, -1.45, t, blur=0.3, flip=False))
    return compose(groups, t, sun=0.1)


def s18(t, d):
    """'Toward a city at the bottom of the sea.' A fast pull-back: the lights settle into a drowned skyline"""
    k = ease(t / d)
    sc = 1.8 - 0.8 * ease_out(np.clip(t / (d * 0.8), 0, 1))
    P, B, dp = city(t, cy=1420, scale=sc)
    Pt, kk = gather(P, t, 0.0, 1.4, 12, swirl=0.4)
    groups = [g_snow(t, n=1200, speed=8, bright=0.07),
              (np.stack([Pt] * 3), B * (0.3 + 0.7 * kk), FIRE, dp * 0.8 + (1 - kk) * 1.2)]
    groups.append(g_mira(POSES["swim"], 540, 760, 0.38 * sc, -1.45, t, blur=0.4))
    return compose(groups, t, sun=0.08)


def s19(t, d):
    """'In its temple, a face of light was waiting.' Push through a temple arch; a large shape stirs in the dark"""
    k = ease(t / d)
    z = 1.0 + 0.5 * k
    rng = np.random.default_rng(6)
    u = rng.random(1500) * math.pi
    arch = np.stack([540 + 360 * np.cos(math.pi + u), 980 - 520 * np.sin(u)], -1)
    side = np.concatenate([np.stack([np.full(300, 180.0), 980 + rng.random(300) * 900], -1),
                           np.stack([np.full(300, 900.0), 980 + rng.random(300) * 900], -1)])
    A = np.concatenate([arch, side])
    A = (A - [540, 1100]) * z + [540, 1100]
    F, FB = face_pts(560, 1060, 3.0 * z, t, eye=0.0)
    stir = 0.05 + 0.25 * k
    groups = [g_snow(t, n=900, speed=6, bright=0.06),
              (np.stack([A] * 3), np.full(len(A), 0.5), FIRE, np.full(len(A), 0.6 + 0.6 * k)),
              (np.stack([F] * 3), FB * stir, AMBER, np.full(len(FB), 2.6 - 1.2 * k)),
              g_mira(POSES["stand"], 300, 1180 + 40 * k, 0.42 * z, 0.0, t, blur=0.4)]
    return compose(groups, t, sun=0.06)


def s20(t, d):
    """'It was my face.' The face gathers sharp (swirl), the same profile as hers, in her own amber; she looks up"""
    F, FB = face_pts(620, 860, 4.4, t, eye=1.0)
    P, kk = gather(F, t, 0.0, 1.2, 77, swirl=1.4)
    groups = [g_snow(t, n=900, speed=6, bright=0.06),
              (np.stack([P] * 3), FB * (0.4 + 1.5 * kk), AMBER, (1 - kk) * 2.5 + 0.5),
              g_mira(POSES["stand"], 230, 1200, 0.5, 0.0, t, blur=0.3)]
    return compose(groups, t, sun=0.06)


def s21(t, d):
    """The Deep: 'You're late, Lena.' The face's lips part with the voice; its eye is a burning point"""
    j = min(1, env(21, t) * 1.4)
    F, FB = face_pts(560, 960, 5.2 + 0.2 * t / d, t, jaw=j, eye=1.0)
    return compose([g_snow(t, n=900, speed=6, bright=0.06),
                    (np.stack([F] * 3), FB * 2.0, AMBER, np.full(len(FB), 0.55))], t, sun=0.06,
                   auras=[(560, 960, 380, 420, AMBER, 0.14 + 0.06 * j)])


def s22(t, d):
    """'We've waited a hundred years.' Pull back: the face over the tiny diver; the field gathers the end card"""
    k = ease(t / d)
    j = min(1, env(22, t) * 1.4)
    F, FB = face_pts(620, 900, 5.0 - 1.4 * k, t, jaw=j, eye=1.0)
    groups = [g_snow(t, n=900, speed=6, bright=0.06),
              (np.stack([F] * 3), FB * 1.9, AMBER, np.full(len(FB), 0.55)),
              g_mira(POSES["stand"], 230, 1200, 0.5, 0.0, t, blur=0.35)]
    tp = text_pts("PART 2 · TOMORROW", W / 2, 300, 70)
    rng = np.random.default_rng(3)
    origin = np.stack([rng.uniform(0, W, len(tp)), rng.uniform(0, 700, len(tp))], -1)
    P, kk = gather(tp, t, 0.3, 1.3, 4, origin=origin, swirl=0.3)
    groups.append((np.stack([P] * 3), (0.3 + 2.4 * kk), TITLE, (1 - kk) * 1.5))
    return compose(groups, t, sun=0.06)


FN = {f"s{i:02d}": f for i, f in zip(range(9, 23), [s09, s10, s11, s12, s13, s14, s15, s16, s17, s18, s19, s20, s21, s22])}
SHOTS = {k: int(k[1:]) for k in FN}


def frame(shot, t, d):
    return FN[shot](t, d)
