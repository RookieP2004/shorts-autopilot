"""World 1: the sea above, told as a lamp-lit shadow play (style lemo:shadow-puppet, engine written for this job).
Translucent dyed-hide puppets pressed on a cotton screen, lit from behind by oil lamps. Per pixel:
image = tonemap(lamp light x hide transmission x cloth). Every piece is multiplied into a transmission canvas that
starts white, so carved holes glow and overlaps go dark. Puppets are jointed (rivets), tremble in the hand and move
on rods; mouths are hinged jaw pieces that open with the voice envelope (timing.json).
Shots s00-s08 (scenes 0-8 of timing.json)."""
import math

import cv2
import numpy as np
from PIL import Image, ImageDraw

from kit import FPS, TIMING, W, H, ease, ease_out, font, noise

RNG = np.random.default_rng(11)
INK = np.array([0.16, 0.10, 0.07], np.float32)

# ------------------------------------------------------------------ static textures
_CACHE = {}


def _tex():
    if not _CACHE:
        h2, w2 = int(H * 1.3), int(W * 1.3)
        yy, xx = np.mgrid[0:h2, 0:w2].astype(np.float32)
        weave = 0.5 + 0.25 * np.sin(xx * 1.7) * np.sin(yy * 1.7 + 0.6 * noise(h2, w2, 40, 2, 2) * 6)
        blot = noise(h2, w2, 260, 5, 3)
        speck = (RNG.random((h2, w2)) > 0.997).astype(np.float32)
        cloth = 0.88 + 0.08 * weave + 0.10 * (blot - 0.5) - 0.14 * speck
        _CACHE["cloth"] = cloth.astype(np.float32)
        hide = noise(H, W, 30, 9, 4) * 0.6 + noise(H, W, 6, 10, 2) * 0.4
        _CACHE["hide"] = hide.astype(np.float32)
        ys, xs = np.mgrid[0:H // 4, 0:W // 4].astype(np.float32)
        _CACHE["grid"] = (xs * 4, ys * 4)
        g = RNG.normal(0, 1, (H, W)).astype(np.float32)
        _CACHE["grain"] = cv2.GaussianBlur(g, (0, 0), 0.7)
    return _CACHE


# ------------------------------------------------------------------ camera
class Cam:
    def __init__(self, zoom=1.0, fx=W / 2, fy=H / 2, rot=0.0):
        self.z, self.fx, self.fy, self.rot = zoom, fx, fy, rot

    def __call__(self, p):
        p = np.asarray(p, np.float32)
        x, y = p[..., 0] - self.fx, p[..., 1] - self.fy
        if self.rot:
            c, s = math.cos(self.rot), math.sin(self.rot)
            x, y = x * c - y * s, x * s + y * c
        return np.stack([x * self.z + W / 2, y * self.z + H / 2], -1)


# ------------------------------------------------------------------ the transmission canvas
class Screen:
    def __init__(self, cam):
        self.cam = cam
        self.T = np.ones((H, W, 3), np.float32)
        self.add = np.zeros((H, W, 3), np.float32)     # additive warm light (lamp flames seen through holes, pearl)

    def piece(self, polys, dye, holes=None, blur=0.0, outline=2.2, alpha=1.0, hide=0.34, screen=False):
        """polys: list of Nx2 stage-space polygons (or screen-space if screen=True). holes(draw_fn) carves."""
        cam = (lambda p: np.asarray(p, np.float32)) if screen else self.cam
        sp = [cam(p) for p in polys]
        allp = np.concatenate(sp, 0)
        pad = int(4 + blur * 3 + outline * 2)
        x0, y0 = np.floor(allp.min(0)).astype(int) - pad
        x1, y1 = np.ceil(allp.max(0)).astype(int) + pad
        x0, y0, x1, y1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
        if x1 <= x0 or y1 <= y0:
            return
        o = np.array([x0, y0], np.float32)
        m = np.zeros((y1 - y0, x1 - x0), np.uint8)
        pts = [np.round((p - o) * 4).astype(np.int32) for p in sp]
        cv2.fillPoly(m, pts, 255, cv2.LINE_AA, shift=2)
        if holes:
            holes(_Carver(m, o, cam, self.cam.z if not screen else 1.0))
        mf = m.astype(np.float32) / 255 * alpha
        ln = None
        if outline:
            l8 = np.zeros_like(m)
            th = max(1, int(round(outline * (self.cam.z if not screen else 1) ** 0.5)))
            cv2.polylines(l8, pts, True, 255, th, cv2.LINE_AA, shift=2)
            ln = l8.astype(np.float32) / 255 * alpha
        if blur > 0.3:
            mf = cv2.GaussianBlur(mf, (0, 0), blur)
            if ln is not None:
                ln = cv2.GaussianBlur(ln, (0, 0), blur)
        hd = _tex()["hide"][y0:y1, x0:x1]
        tr = np.asarray(dye, np.float32)[None, None, :] * (1 - hide + hide * 1.6 * hd[..., None])
        tr = np.clip(tr, 0, 1)
        T = self.T[y0:y1, x0:x1]
        T *= 1 - mf[..., None] * (1 - tr)
        if ln is not None:
            T *= 1 - ln[..., None] * (1 - INK * 0.6)

    def line(self, pts, width, col=INK, blur=0.0, alpha=1.0):
        sp = self.cam(pts)
        m = np.zeros((H, W), np.uint8)
        cv2.polylines(m, [np.round(sp * 4).astype(np.int32)], False, 255, max(1, int(width * self.cam.z)), cv2.LINE_AA, shift=2)
        mf = m.astype(np.float32) / 255 * alpha
        if blur > 0.3:
            mf = cv2.GaussianBlur(mf, (0, 0), blur)
        self.T *= 1 - mf[..., None] * (1 - np.asarray(col, np.float32))

    def glow(self, p, r, col, k=1.0):
        x, y = self.cam(p)
        r = r * self.cam.z
        x0, x1 = int(max(0, x - 3 * r)), int(min(W, x + 3 * r))
        y0, y1 = int(max(0, y - 3 * r)), int(min(H, y + 3 * r))
        if x1 <= x0 or y1 <= y0:
            return
        yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
        g = np.exp(-((xx - x) ** 2 + (yy - y) ** 2) / (2 * r * r)) * k
        self.add[y0:y1, x0:x1] += g[..., None] * np.asarray(col, np.float32)


class _Carver:
    """draws holes (0) into a piece mask; coordinates in stage space"""

    def __init__(self, m, o, cam, z):
        self.m, self.o, self.cam, self.z = m, o, cam, z

    def _p(self, p):
        return np.round((self.cam(p) - self.o) * 4).astype(np.int32)

    def poly(self, p, val=0):
        cv2.fillPoly(self.m, [self._p(p)], val, cv2.LINE_AA, shift=2)

    def circle(self, c, r, val=0):
        q = self._p(np.array([c]))[0]
        cv2.circle(self.m, (int(q[0]), int(q[1])), max(1, int(r * self.z * 4)), val, -1, cv2.LINE_AA, shift=2)

    def ellipse(self, c, ax, ang, val=0):
        q = (self.cam(np.array([c]))[0] - self.o)
        cv2.ellipse(self.m, (int(q[0]), int(q[1])), (max(1, int(ax[0] * self.z)), max(1, int(ax[1] * self.z))),
                    ang, 0, 360, val, -1, cv2.LINE_AA)

    def arc(self, c, r, a0, a1, th, val=0):
        q = (self.cam(np.array([c]))[0] - self.o)
        cv2.ellipse(self.m, (int(q[0]), int(q[1])), (max(1, int(r * self.z)), max(1, int(r * self.z))), 0, a0, a1, val,
                    max(1, int(th * self.z)), cv2.LINE_AA)

    def crescents(self, x0, x1, y0, y1, r, val=0):
        """rows of crescents (scales, waves)"""
        row = 0
        y = y0
        while y < y1:
            x = x0 + (r if row % 2 else 0)
            while x < x1:
                self.arc((x, y), r * 0.8, 200, 340, max(1.5, r * 0.28), val)
                x += 2 * r
            y += r * 1.05
            row += 1

    def diamonds(self, x0, x1, y0, y1, s, val=0):
        for yy in np.arange(y0, y1, s):
            for xx in np.arange(x0 + (s / 2 if int((yy - y0) / s) % 2 else 0), x1, s):
                d = s * 0.36
                self.poly(np.array([[xx, yy - d], [xx + d, yy], [xx, yy + d], [xx - d, yy]]), val)

    def coins(self, pts, r, val=0):
        for c in pts:
            self.circle(c, r, val)
            q = r * 0.42
            self.poly(np.array([[c[0] - q, c[1] - q], [c[0] + q, c[1] - q], [c[0] + q, c[1] + q], [c[0] - q, c[1] + q]]), 255)


# ------------------------------------------------------------------ lamps, cloth, finish
def light(lamps, t):
    xs, ys = _tex()["grid"]
    L = np.zeros(xs.shape, np.float32)
    for k, (lx, ly, broad, hot, amp) in enumerate(lamps):
        fl = 1 + 0.03 * math.sin(t * 44 + k * 1.7) + 0.025 * math.sin(t * 7.1 + k * 3.1) + 0.015 * math.sin(t * 13.7 + k)
        d2 = (xs - lx) ** 2 + (ys - ly) ** 2
        L += amp * fl * (np.exp(-d2 / (2 * broad ** 2)) + 0.55 * np.exp(-d2 / (2 * hot ** 2)))
    L = cv2.resize(L, (W, H), interpolation=cv2.INTER_LINEAR)
    return L


def finish(scr, lamps, t, exposure=1.0, frame=True, audience=0.0, dark=0.0):
    tx = _tex()
    L = light(lamps, t) * (1 - dark)
    z = scr.cam.z
    c = scr.cam(np.array([[W / 2, H / 2]]))[0]
    M = np.array([[z, 0, c[0] - z * W * 0.65], [0, z, c[1] - z * H * 0.65]], np.float32)
    cloth = cv2.warpAffine(tx["cloth"], M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    warm = np.array([1.0, 0.80, 0.55], np.float32)
    hdr = exposure * 1.35 * (L * cloth)[..., None] * scr.T * warm[None, None, :] + scr.add
    img = 1 - np.exp(-hdr)
    small = cv2.resize(img, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    bl = cv2.GaussianBlur(np.clip(small - 0.62, 0, 1), (0, 0), 9)
    img = img + cv2.resize(bl, (W, H)) * np.array([1.0, 0.75, 0.45], np.float32) * 0.9
    if frame:
        img = draw_frame(img, scr.cam, audience)
    yy = (np.arange(H, dtype=np.float32)[:, None] - H / 2) / (H / 2)
    xx = (np.arange(W, dtype=np.float32)[None, :] - W / 2) / (W / 2)
    v = np.clip(1 - 0.38 * (xx ** 2 * 0.8 + yy ** 2 * 0.55), 0, 1)
    brown = np.array([0.20, 0.09, 0.04], np.float32)
    img = img * v[..., None] + brown * (1 - v[..., None]) * 0.35
    img = np.clip(img, 0, 1) ** (1 / 1.05)
    s = 1.08
    g = img.mean(2, keepdims=True)
    img = np.clip(g + (img - g) * s, 0, 1)
    img = img + tx["grain"][..., None] * 0.012
    return np.clip(img * 255, 0, 255)


def draw_frame(img, cam, audience):
    """the lacquered stage frame (lintel, pillars, ledge) in stage space; it moves with the camera"""
    o = img.copy()
    lac = np.array([0.30, 0.07, 0.04], np.float32)
    gold = np.array([0.85, 0.62, 0.30], np.float32)
    for (a, b) in [((-400, -400), (W + 400, 120)), ((-400, 1760), (W + 400, H + 600)),
                   ((-400, -400), (34, H + 600)), ((W - 34, -400), (W + 400, H + 600))]:
        p0, p1 = cam(np.array([a]))[0], cam(np.array([b]))[0]
        x0, y0 = int(max(0, p0[0])), int(max(0, p0[1]))
        x1, y1 = int(min(W, p1[0])), int(min(H, p1[1]))
        if x1 > x0 and y1 > y0:
            yy = np.linspace(0, 1, y1 - y0)[:, None, None]
            o[y0:y1, x0:x1] = lac * (0.75 + 0.35 * yy)
    for y in (112, 1768):
        p = cam(np.array([[0, y]]))[0]
        if 0 <= p[1] < H - 3:
            o[int(p[1]):int(p[1]) + max(2, int(3 * cam.z))] = gold
    if audience > 0:
        heads = [(140, 1880, 120), (420, 1905, 135), (700, 1870, 115), (960, 1900, 130)]
        m = np.zeros((H, W), np.uint8)
        for hx, hy, r in heads:
            q = cam(np.array([[hx, hy]]))[0]
            cv2.ellipse(m, (int(q[0]), int(q[1])), (int(r * cam.z), int(r * 1.2 * cam.z)), 0, 0, 360, 255, -1, cv2.LINE_AA)
        mf = cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), 6) * audience
        o = o * (1 - mf[..., None]) + np.array([0.05, 0.02, 0.01], np.float32) * mf[..., None]
    return o


# ------------------------------------------------------------------ geometry helpers
def rot(p, a, c=(0, 0)):
    p = np.asarray(p, np.float32) - c
    cs, sn = math.cos(a), math.sin(a)
    return np.stack([p[..., 0] * cs - p[..., 1] * sn, p[..., 0] * sn + p[..., 1] * cs], -1) + c


def tr(p, x, y, s=1.0, a=0.0, flip=False):
    p = np.asarray(p, np.float32).copy()
    if flip:
        p[..., 0] *= -1
    return rot(p * s, a) + np.array([x, y], np.float32)


def ell(cx, cy, rx, ry, n=40, a0=0, a1=2 * math.pi):
    t = np.linspace(a0, a1, n)
    return np.stack([cx + rx * np.cos(t), cy + ry * np.sin(t)], -1).astype(np.float32)


def capsule(a, b, r0, r1, n=10):
    a, b = np.asarray(a, np.float32), np.asarray(b, np.float32)
    d = b - a
    L = float(np.hypot(*d)) + 1e-6
    ang = math.atan2(d[1], d[0])
    t1 = np.linspace(-math.pi / 2, math.pi / 2, n)
    t0 = np.linspace(math.pi / 2, 3 * math.pi / 2, n)
    pb = np.stack([L + r1 * np.cos(t1), r1 * np.sin(t1)], -1)
    pa = np.stack([r0 * np.cos(t0), r0 * np.sin(t0)], -1)
    return rot(np.concatenate([pb, pa]), ang) + a


def tremor(t, seed, amp=2.5):
    return (amp * (math.sin(t * 2.3 + seed) * 0.6 + math.sin(t * 5.1 + seed * 2) * 0.4),
            amp * (math.sin(t * 1.7 + seed * 3) * 0.6 + math.sin(t * 4.3 + seed) * 0.4),
            0.02 * math.sin(t * 1.9 + seed))


def ik2(sh, hand, l1, l2, bend=1):
    sh, hand = np.asarray(sh, np.float32), np.asarray(hand, np.float32)
    d = hand - sh
    L = min(float(np.hypot(*d)), l1 + l2 - 1e-3)
    a = math.atan2(d[1], d[0])
    cos_e = (l1 * l1 + L * L - l2 * l2) / (2 * l1 * L)
    e = math.acos(max(-1, min(1, cos_e)))
    el = sh + l1 * np.array([math.cos(a - bend * e), math.sin(a - bend * e)], np.float32)
    hd = sh + (L) * np.array([math.cos(a), math.sin(a)], np.float32)
    return el, hd


# ------------------------------------------------------------------ puppets
DYE = {"jade": (0.16, 0.55, 0.36), "amber": (1.0, 0.50, 0.06), "hide": (0.92, 0.70, 0.45), "indigo": (0.16, 0.22, 0.62),
       "verm": (0.82, 0.14, 0.07), "ochre": (0.90, 0.52, 0.12), "brown": (0.30, 0.16, 0.08), "ink": (0.10, 0.06, 0.04),
       "sea": (0.14, 0.45, 0.58), "deep": (0.08, 0.22, 0.40), "malach": (0.20, 0.52, 0.28), "sail": (0.92, 0.72, 0.38)}


def lena(scr, x, y, s, t, pose, jaw=0.0, flip=False, blur=0.0, alpha=1.0, seed=1):
    """Lena: the hero (open-cut face, jade tunic, amber sash, dark braid). Faces right. pose dict:
    head (rad, + = down), tilt (body), hands [(dx,dy)...] relative to shoulder (stage px at s=1), legs 'stand'|'swim'|'kneel'|'fall'."""
    tx, ty, ta = tremor(t, seed)
    X = lambda p: tr(p, x + tx, y + ty, s, pose.get("tilt", 0) + ta, flip)
    kw = dict(blur=blur, alpha=alpha)
    legs = pose.get("legs", "stand")
    # legs (bare hide) behind the wrap
    if legs == "stand":
        L = [((0, 0), (-10, 120), (-14, 236)), ((12, 0), (24, 120), (26, 236))]
    elif legs == "kneel":
        L = [((0, 0), (70, 40), (10, 110)), ((12, 0), (60, 70), (-20, 120))]
    elif legs == "swim":
        k = math.sin(t * 6)
        L = [((0, 0), (-60, 90 + 20 * k), (-120, 170 + 30 * k)), ((12, 0), (-40, 110 - 20 * k), (-110, 200 - 30 * k))]
    else:  # fall
        k = math.sin(t * 3)
        L = [((0, 0), (-50, 100), (-60 + 20 * k, 200)), ((12, 0), (40, 90), (80 - 20 * k, 180))]
    for a, b, c in L:
        scr.piece([X(capsule(a, b, 20, 15)), X(capsule(b, c, 15, 11))], DYE["hide"], outline=2, **kw)
        foot = np.array(c) + np.array([16, 6])
        scr.piece([X(ell(foot[0], foot[1], 22, 9))], DYE["ink"], outline=0, **kw)
    # wrap skirt with crescent carving
    wrap = np.array([[-38, -12], [42, -12], [56, 70], [-50, 78]], np.float32)
    scr.piece([X(wrap)], DYE["indigo"], holes=lambda c: c.crescents(*_bb(X(wrap), 6), 9 * s), **kw)
    # torso (jade)
    torso = np.array([[-34, -6], [36, -6], [44, -120], [30, -176], [-24, -180], [-40, -120]], np.float32)
    scr.piece([X(torso)], DYE["jade"], holes=lambda c: c.diamonds(*_bb(X(torso), 14), 17 * s), **kw)
    # sash (amber) with a swinging tassel
    sash = np.array([[-40, -26], [46, -26], [46, -2], [-40, -2]], np.float32)
    scr.piece([X(sash)], DYE["amber"], **kw)
    sw = 0.35 * math.sin(t * 3.1 + seed) + pose.get("tilt", 0) * -0.8
    tas = capsule((-36, -14), (-36 - 60 * math.sin(sw), -14 + 60 * math.cos(sw)), 7, 4)
    scr.piece([X(tas)], DYE["amber"], **kw)
    # arms: hands targets relative to the shoulder
    sh = np.array([4, -160], np.float32)
    hands = pose.get("hands", [(30, 60), (60, 40)])
    for k, hnd in enumerate(hands):
        el, hd = ik2(sh, sh + np.array(hnd, np.float32), 78, 74, bend=-1 if k else 1)
        scr.piece([X(capsule(sh, el, 17, 14))], DYE["jade"] if k else DYE["malach"], **kw)
        scr.piece([X(capsule(el, hd, 13, 10))], DYE["hide"], **kw)
        scr.piece([X(ell(hd[0], hd[1], 13, 11))], DYE["hide"], **kw)
        _rivet(scr, X(np.array([el]))[0], s, alpha)
    _rivet(scr, X(np.array([sh]))[0], s, alpha)
    # head: neck pivot, nods with pose["head"]
    hn = np.array([6, -182], np.float32)
    ha = pose.get("head", 0.0)
    H_ = lambda p: X(rot(np.asarray(p, np.float32), ha, hn))
    head_back = np.array([[-36, -230], [-30, -268], [-6, -290], [24, -292], [44, -278], [52, -258], [56, -248],
                          [66, -236], [56, -230], [54, -222], [40, -214], [20, -196], [-6, -192], [-30, -204]], np.float32)
    scr.piece([H_(head_back)], DYE["hide"], holes=lambda c: (c.ellipse(H_(np.array([[38, -254]]))[0], (6 * s, 3.4 * s), 0),
                                                              c.poly(H_(np.array([[0, -262], [26, -264], [30, -240],
                                                                                    [24, -214], [2, -208], [-12, -226]])))),
              outline=2.4, **kw)
    # jaw: lower lip and chin on a rivet under the ear
    jp = np.array([4, -222], np.float32)
    jaw_pts = np.array([[20, -226], [56, -228], [58, -220], [50, -214], [42, -206], [22, -198], [6, -206]], np.float32)
    jaw_pts = rot(jaw_pts, jaw * 0.32, jp)
    scr.piece([H_(jaw_pts)], DYE["hide"], outline=2.4, **kw)
    # hair: bun + braid (ink) as a spring chain
    scr.piece([H_(ell(-26, -270, 26, 24))], DYE["ink"], outline=0, **kw)
    prev = np.array([-40, -256], np.float32)
    for k in range(5):
        a = math.pi / 2 + 0.5 + 0.25 * math.sin(t * 2.2 - k * 0.7 + seed) + pose.get("braid", 0)
        nx = prev + 22 * np.array([math.cos(a), math.sin(a)], np.float32)
        scr.piece([H_(ell((prev[0] + nx[0]) / 2, (prev[1] + nx[1]) / 2, 11 - k, 13 - k))], DYE["ink"], outline=0, **kw)
        prev = nx
    _rivet(scr, H_(np.array([hn]))[0], s, alpha)
    return X(np.array([sh]))[0], [X(np.array([sh + np.array(hnd, np.float32)]))[0] for hnd in hands]


def brannoc(scr, x, y, s, t, pose, jaw=0.0, flip=True, blur=0.0, alpha=1.0, seed=4, knife=None):
    """Captain Brannoc: antagonist, solid face, vermilion coat with coin holes, ochre sleeves, wide hat, beard.
    Faces left by default (flip). knife: None or blade angle (rad) held in the front hand."""
    tx, ty, ta = tremor(t, seed, 3.0)
    X = lambda p: tr(p, x + tx, y + ty, s, pose.get("tilt", 0) + ta, flip)
    kw = dict(blur=blur, alpha=alpha)
    for a, b in [((-8, 0), (-14, 240)), ((18, 0), (26, 240))]:
        scr.piece([X(capsule(a, b, 26, 20))], DYE["brown"], **kw)
        scr.piece([X(ell(b[0] + 18, b[1] + 6, 30, 12))], DYE["ink"], outline=0, **kw)
    coat = np.array([[-62, -10], [66, -10], [78, 120], [-70, 126], [-58, -150], [-40, -214], [44, -214], [62, -150]], np.float32)
    coat = np.array([[-70, 126], [-62, -150], [-44, -216], [46, -216], [66, -150], [80, 122]], np.float32)
    scr.piece([X(coat)], DYE["verm"], holes=lambda c: c.coins([X(np.array([[xx, yy]]))[0] for yy in range(-180, 110, 36)
                                                                for xx in range(-40, 60, 34)], 8.5 * s), **kw)
    belt = np.array([[-66, -20], [70, -20], [70, 4], [-66, 4]], np.float32)
    scr.piece([X(belt)], DYE["ink"], **kw)
    sh = np.array([10, -196], np.float32)
    hands = pose.get("hands", [(40, 120), (70, 80)])
    hd_front = None
    for k, hnd in enumerate(hands):
        el, hd = ik2(sh, sh + np.array(hnd, np.float32), 96, 92, bend=1 if k else -1)
        scr.piece([X(capsule(sh, el, 26, 22))], DYE["ochre"], **kw)
        scr.piece([X(capsule(el, hd, 21, 16))], DYE["ochre"], **kw)
        scr.piece([X(ell(hd[0], hd[1], 18, 16))], DYE["brown"], **kw)
        _rivet(scr, X(np.array([el]))[0], s * 1.3, alpha)
        hd_front = hd
    if knife is not None and hd_front is not None:
        a = knife
        base = hd_front
        blade = np.array([[0, -6], [120, -10], [150, 0], [120, 8], [0, 6]], np.float32)
        blade = rot(blade, a) + base
        scr.piece([X(blade)], DYE["ink"], holes=lambda c: c.poly(X(rot(np.array([[20, -2], [100, -3], [100, 2], [20, 2]],
                                                                                  np.float32), a) + base)), **kw)
    hn = np.array([14, -218], np.float32)
    ha = pose.get("head", 0.0)
    H_ = lambda p: X(rot((np.asarray(p, np.float32) - hn) * 1.35 + hn, ha, hn))
    head = np.array([[-40, -250], [-34, -300], [10, -322], [52, -310], [62, -292], [76, -276], [62, -268],
                     [62, -256], [50, -250], [20, -228], [-20, -224]], np.float32)
    scr.piece([H_(head)], DYE["brown"], holes=lambda c: c.circle(H_(np.array([[42, -292]]))[0], 4.5 * s), outline=2.6, **kw)
    jp = np.array([0, -258], np.float32)
    beard = np.array([[10, -262], [58, -262], [62, -250], [56, -220], [30, -186], [0, -196], [-20, -226]], np.float32)
    beard = rot(beard, jaw * 0.28, jp)
    scr.piece([H_(beard)], DYE["ink"], holes=lambda c: c.crescents(*_bb(H_(beard), 10), 7 * s), **kw)
    hat = np.array([[-80, -310], [110, -318], [100, -300], [-74, -296]], np.float32)
    crown = np.array([[-40, -306], [-30, -360], [20, -380], [60, -350], [70, -312]], np.float32)
    scr.piece([H_(crown)], DYE["ink"], holes=lambda c: c.diamonds(*_bb(H_(crown), 14), 18 * s), **kw)
    scr.piece([H_(hat)], DYE["ink"], **kw)
    _rivet(scr, H_(np.array([hn]))[0], s * 1.3, alpha)
    return X(np.array([sh + np.array(hands[-1], np.float32)]))[0]


def crewman(scr, x, y, s, t, seed, hat=True, lean=0.0, alpha=1.0, dye="malach"):
    tx, ty, ta = tremor(t, seed, 2)
    X = lambda p: tr(p, x + tx, y + ty, s, lean + ta + 0.08 * math.sin(t * 2.5 + seed))
    body = np.array([[-40, 0], [40, 0], [34, -170], [-30, -172]], np.float32)
    scr.piece([X(capsule((-10, 0), (-12, 150), 18, 14)), X(capsule((12, 0), (16, 150), 18, 14))], DYE["brown"], alpha=alpha)
    scr.piece([X(body)], DYE[dye], holes=lambda c: c.crescents(*_bb(X(body), 8), 10 * s), alpha=alpha)
    scr.piece([X(ell(4, -200, 30, 32))], DYE["brown"], alpha=alpha)
    if hat:
        scr.piece([X(np.array([[-36, -222], [44, -222], [6, -262]], np.float32))], DYE["ochre"], alpha=alpha)
    a = -0.6 + 0.5 * math.sin(t * 3 + seed)
    scr.piece([X(capsule((6, -150), (6 + 110 * math.cos(a), -150 + 110 * math.sin(a)), 14, 11))], DYE["ochre"], alpha=alpha)


def _rivet(scr, p, s, alpha):
    scr.piece([_ring(p, 5.5 * s)], DYE["ink"], outline=0, alpha=alpha)


def _ring(p, r):
    return ell(p[0], p[1], r, r, 14)


def _bb(sp, pad):
    """stage bbox from stage-space points (for carving patterns)"""
    return sp[:, 0].min() - pad, sp[:, 0].max() + pad, sp[:, 1].min() - pad, sp[:, 1].max() + pad


# ------------------------------------------------------------------ scenery
def sea(scr, t, top=1180, lift=0.0, dye="sea", blur=0.0, bottom=1780):
    """a carved wave strip (rows of crescents), held on rods; lift raises it off the cloth (reveals below)"""
    xs = np.linspace(-200, W + 200, 60)
    for layer, (off, amp, sp, d) in enumerate([(0, 16, 1.3, dye), (54, 12, -1.0, "deep")]):
        y0 = top + off - lift
        edge = np.stack([xs, y0 + amp * np.sin(xs / 70 + t * sp * 1.4 + layer)], -1)
        poly = np.concatenate([edge, [[W + 200, bottom + 400], [-200, bottom + 400]]]).astype(np.float32)
        scr.piece([poly], DYE[d], blur=blur,
                  holes=lambda c, y0=y0: c.crescents(-180 + (t * 30 * sp) % 40, W + 180, y0 + 24, y0 + 200, 15))


def sun(scr, cx, cy, r, t, alpha=1.0):
    pts = []
    for k in range(14):
        a = k / 14 * 2 * math.pi + t * 0.15
        base1, base2 = a - 0.16, a + 0.16
        pts = [[cx + r * math.cos(base1), cy + r * math.sin(base1)],
               [cx + (r * 1.55) * math.cos(a + 0.12), cy + (r * 1.55) * math.sin(a + 0.12)],
               [cx + (r * 1.42) * math.cos(a + 0.24), cy + (r * 1.42) * math.sin(a + 0.24)],
               [cx + r * math.cos(base2), cy + r * math.sin(base2)]]
        scr.piece([np.array(pts, np.float32)], DYE["ochre"], alpha=alpha)
    scr.piece([ell(cx, cy, r, r)], DYE["amber"], holes=lambda c: [c.arc((cx, cy), r * f, 0, 360, 4) for f in (0.45, 0.75)],
              alpha=alpha)


def cloud(scr, cx, cy, s, alpha=1.0):
    lobes = [ell(cx + dx * s, cy + dy * s, r * s, r * 0.8 * s) for dx, dy, r in ((-70, 10, 46), (0, -14, 60), (72, 8, 44))]
    lobes.append(np.array([[cx - 120 * s, cy + 30 * s], [cx + 120 * s, cy + 30 * s], [cx + 100 * s, cy + 46 * s], [cx - 100 * s, cy + 46 * s]], np.float32))
    scr.piece(lobes, DYE["sail"], holes=lambda c: [c.arc((cx + dx * s, cy + dy * s), r * 0.55 * s, 160, 380, 5 * s)
                                                   for dx, dy, r in ((-70, 10, 46), (0, -14, 60), (72, 8, 44))], alpha=alpha)


def boat(scr, x, y, s, t, sail=True):
    """the Gull: carved hull with crescent strakes, mast, sail with a diamond lattice, rigging lines"""
    bob = 6 * math.sin(t * 1.6)
    ang = 0.025 * math.sin(t * 1.3)
    X = lambda p: tr(p, x, y + bob, s, ang)
    hull = np.array([[-330, -40], [360, -60], [300, 40], [240, 70], [-250, 70], [-300, 30]], np.float32)
    if sail:
        scr.line(X(np.array([[10, -40], [10, -620]], np.float32)), 9 * s)
        sl = np.array([[20, -600], [240, -520], [250, -110], [20, -90]], np.float32)
        scr.piece([X(sl)], DYE["sail"], holes=lambda c: c.diamonds(*_bb(X(sl), -16), 34 * s))
        sl2 = np.array([[0, -560], [-220, -150], [0, -120]], np.float32)
        scr.piece([X(sl2)], DYE["ochre"], holes=lambda c: c.crescents(*_bb(X(sl2), -10), 16 * s))
        for a, b in [((10, -620), (360, -60)), ((10, -620), (-330, -40))]:
            scr.line(X(np.array([a, b], np.float32)), 2.5 * s)
        flag = np.array([[10, -620], [80, -600 + 8 * math.sin(t * 5)], [10, -580]], np.float32)
        scr.piece([X(flag)], DYE["verm"])
    scr.piece([X(hull)], DYE["brown"], holes=lambda c: [c.crescents(-260 * s + x, 280 * s + x, y + bob - 20 * s, y + bob + 50 * s, 13 * s)])
    rail = np.array([[-320, -50], [350, -70], [352, -58], [-318, -38]], np.float32)
    scr.piece([X(rail)], DYE["ink"])
    return X


def harbour(scr, x0, t, y=1180):
    scr.cam_shift = y - 1180
    wall = np.array([[x0, 1180], [x0 + 330, 1180], [x0 + 330, 1240], [x0, 1240]], np.float32)
    scr.piece([np.array([[x0 - 200, 1060], [x0 + 300, 1060], [x0 + 300, 1182], [x0 - 200, 1182]], np.float32)], DYE["ochre"],
              holes=lambda c: [c.poly(np.array([[bx, by], [bx + 40, by], [bx + 40, by + 22], [bx, by + 22]], np.float32))
                               for by in range(1066, 1176, 30) for bx in range(int(x0 - 190 + (by // 30 % 2) * 25),
                                                                                  int(x0 + 290), 52)])
    lamp_x = x0 + 230
    scr.line(np.array([[lamp_x, 1060], [lamp_x, 900]], np.float32), 6)
    scr.piece([np.array([[lamp_x - 22, 900], [lamp_x + 22, 900], [lamp_x + 16, 850], [lamp_x - 16, 850]], np.float32)],
              DYE["amber"], holes=lambda c: c.circle((lamp_x, 876), 8))
    scr.glow((lamp_x, 876), 20, (1.0, 0.7, 0.3), 0.5)


def plaque(scr, cx, cy, w, h, text, size, t, sub=None):
    """a title puppet: dark hide plaque with the letters cut out (they glow), carried on two rods"""
    rect = np.array([[cx - w / 2, cy - h / 2], [cx + w / 2, cy - h / 2], [cx + w / 2, cy + h / 2], [cx - w / 2, cy + h / 2]],
                    np.float32)

    def cut(c):
        im = Image.new("L", (int(w), int(h)), 0)
        d = ImageDraw.Draw(im)
        f = font("PlayfairDisplaySC-Bold.ttf", size)
        tw = d.textlength(text, font=f)
        yy = h * (0.18 if sub else 0.26)
        d.text(((w - tw) / 2, yy), text, font=f, fill=255)
        if sub:
            f2 = font("PlayfairDisplaySC-Bold.ttf", int(size * 0.5))
            tw2 = d.textlength(sub, font=f2)
            d.text(((w - tw2) / 2, h * 0.62), sub, font=f2, fill=255)
        d.rectangle([8, 8, w - 9, h - 9], outline=255, width=3)
        a = np.asarray(im, np.float32) / 255
        # map into the piece mask (screen space)
        p0 = scr.cam(np.array([[cx - w / 2, cy - h / 2]]))[0] - c.o
        z = scr.cam.z
        big = cv2.resize(a, (max(1, int(w * z)), max(1, int(h * z))))
        x0, y0 = int(p0[0]), int(p0[1])
        hh, ww = c.m.shape
        xa, ya, xb, yb = max(0, x0), max(0, y0), min(ww, x0 + big.shape[1]), min(hh, y0 + big.shape[0])
        if xb > xa and yb > ya:
            sub_ = big[ya - y0:yb - y0, xa - x0:xb - x0]
            c.m[ya:yb, xa:xb] = (c.m[ya:yb, xa:xb].astype(np.float32) * (1 - sub_)).astype(np.uint8)

    for rx in (cx - w * 0.3, cx + w * 0.3):
        scr.line(np.array([[rx, cy + h / 2], [rx + 12, cy + h / 2 + 260]], np.float32), 3, col=(0.35, 0.28, 0.22), blur=1.2)
    scr.piece([rect], (0.24, 0.10, 0.06), holes=cut, outline=3)


# ------------------------------------------------------------------ voice helpers
def env(scene, t):
    """voice loudness 0..1 at scene time t (timing.json envelope)"""
    e = TIMING["scenes"][scene]["envelope"]
    if not e:
        return 0.0
    k = int(t * FPS)
    return float(np.clip(e[min(len(e) - 1, k)] / (max(e) + 1e-6), 0, 1)) if 0 <= k < len(e) else 0.0


def jaw_of(scene, t):
    v = env(scene, t)
    return min(1.0, v * 1.3) ** 0.8


LAMPS_DAY = [(300, 520, 560, 140, 1.0), (820, 700, 620, 160, 0.95), (540, 1300, 700, 200, 0.7)]


# ------------------------------------------------------------------ shots
def s00(t, d):
    """hook: the knife against the rope, pressed big and blurred onto the cloth; the Gull far behind"""
    k = ease(t / d)
    cam = Cam(1.0 + 0.10 * k, W / 2, H / 2 - 40 * k)
    scr = Screen(cam)
    cloud(scr, 260 + 20 * t, 430, 1.0)
    sun(scr, 800, 470, 70, t)
    boat(scr, 520, 1130, 0.62, t)
    sea(scr, t, top=1190)
    # the rope from the rail down into the water, swaying
    sway = 10 * math.sin(t * 1.7)
    rope = np.array([[700, 1095], [690 + sway, 1250], [670 + sway * 1.5, 1500], [660, 1760]], np.float32)
    scr.line(rope, 7)
    # the knife hand comes in from off-screen: huge and soft, then snaps sharp on the rope
    a = ease_out(np.clip((t - 0.15) / 0.9, 0, 1))
    blur = 14 * (1 - a) + 0.5
    sc = 2.4 - 0.9 * a
    hx, hy = 1250 - 480 * a, 1330 + 30 * math.sin(t * 3)
    X = lambda p: tr(p, hx, hy, sc, -0.25)
    blade = np.array([[0, -10], [-230, -14], [-280, 0], [-230, 12], [0, 10]], np.float32)
    scr.piece([X(blade)], DYE["ink"], blur=blur, holes=lambda c: c.poly(X(np.array([[-40, -3], [-190, -4], [-190, 3], [-40, 3]], np.float32))))
    scr.piece([X(capsule((0, 0), (60, 4), 26, 26))], DYE["hide"], blur=blur)
    scr.piece([X(capsule((60, 4), (330, 40), 44, 54))], DYE["verm"], blur=blur,
              holes=lambda c: c.coins([X(np.array([[xx, 20]]))[0] for xx in (130, 200, 270)], 11 * sc))
    lamps = [(l[0], l[1], l[2], l[3], l[4] * (0.85 + 0.15 * a)) for l in LAMPS_DAY]
    return finish(scr, lamps, t, audience=0.6 * (1 - k))


def s01(t, d):
    """the Gull leaves the harbour; Mira small at the bow in her amber sash; the title plaque is pressed on; on the
    harbour wall (left, behind) a net-mender walks by: Ved's cameo, added in the edit as an ink figure"""
    k = ease(t / d)
    cam = Cam(1.0, W / 2 + 40 * k, H / 2)
    scr = Screen(cam)
    cloud(scr, 700 + 15 * t, 420, 0.8)
    harbour(scr, -60, t)
    Xb = boat(scr, 600, 1260, 0.82, t)
    p = Xb(np.array([[230, -60]], np.float32))[0]
    lena(scr, p[0], p[1] - 236 * 0.62, 0.62, t, {"head": 0.05, "hands": [(40, 70), (70, 50)]})
    for j, xx in enumerate((-230, -90)):
        q = Xb(np.array([[xx, -50]], np.float32))[0]
        crewman(scr, q[0], q[1] - 150 * 0.62, 0.62, t, seed=j + 2, hat=j != 1)
    sea(scr, t, top=1300)
    a = ease_out(np.clip((t - 0.1) / 0.5, 0, 1))
    plaque(scr, W / 2, 330 + 60 * (1 - a), 820, 220, "THE DROWNED LIGHT", 62, t, sub="PART ONE")
    return finish(scr, LAMPS_DAY, t)


def s02(t, d):
    """'And never, ever lucky.' Medium: Mira's head drops over an empty basket; the crew laugh behind her"""
    k = ease(t / d)
    cam = Cam(1.55 - 0.08 * k, 560, 1080)
    scr = Screen(cam)
    Xb = boat(scr, 540, 1260, 0.9, t, sail=False)
    for j, xx in enumerate((-250, -120)):
        q = Xb(np.array([[xx, -50]], np.float32))[0]
        crewman(scr, q[0], q[1] - 110, 0.62, t * 1.8, seed=j + 5, lean=-0.25 + 0.12 * math.sin(t * 8 + j))
    q = Xb(np.array([[120, -50]], np.float32))[0]
    lena(scr, q[0], q[1] - 70, 0.62, t, {"head": 0.25 + 0.15 * k, "tilt": 0.05, "hands": [(40, 110), (80, 95)]})
    basket = np.array([[q[0] + 50, q[1] - 40], [q[0] + 140, q[1] - 40], [q[0] + 128, q[1] + 10], [q[0] + 62, q[1] + 10]], np.float32)
    scr.piece([basket], DYE["ochre"], holes=lambda c: c.diamonds(q[0] + 52, q[0] + 138, q[1] - 36, q[1] + 6, 14))
    sea(scr, t, top=1270)
    return finish(scr, LAMPS_DAY, t)


def s03(t, d):
    """'Nobody on that boat expected me to find anything.' Strip lift-off: the sea strip rises and Mira dives down
    through it on her rope into the carved world under the water (seaweed, oyster rocks)"""
    k = ease(t / d)
    cam = Cam(1.0, W / 2, H / 2 + 120 * k)
    scr = Screen(cam)
    # under the water: a pale sea wash, seaweed and oyster rocks (revealed by the lifting strip)
    scr.piece([np.array([[-200, 700], [W + 200, 700], [W + 200, 2400], [-200, 2400]], np.float32)], (0.55, 0.80, 0.85), outline=0, hide=0.3)
    for j, sx in enumerate((150, 330, 760, 930)):
        sw = 20 * math.sin(t * 1.5 + j)
        frond = np.array([[sx - 18, 1760], [sx + 18, 1760], [sx + 30 + sw, 1460], [sx + sw * 1.6, 1300], [sx - 24 + sw, 1460]], np.float32)
        scr.piece([frond], DYE["malach"], holes=lambda c, sx=sx, sw=sw: [c.ellipse((sx + sw * (1 - (yy - 1300) / 460), yy), (5, 14), 0)
                                                                        for yy in range(1330, 1740, 34)])
    rocks = np.array([[0, 1700], [240, 1640], [520, 1680], [820, 1630], [W, 1690], [W, 1780], [0, 1780]], np.float32)
    scr.piece([rocks], DYE["brown"], holes=lambda c: c.crescents(10, W - 10, 1680, 1770, 16))
    # boat on top, the sea strip lifting
    Xb = boat(scr, 540, 560 - 40 * k, 0.55, t)
    lift = 520 * ease(np.clip(t / (d * 0.6), 0, 1))
    sea(scr, t, top=620 + 0 * lift, lift=0, bottom=700)
    # the diver going down with her rope
    dy = 760 + 620 * k
    rp = Xb(np.array([[220, -60]], np.float32))[0]
    scr.line(np.array([rp, [rp[0] + 10, (rp[1] + dy) / 2], [560, dy - 230]], np.float32), 6)
    lena(scr, 560, dy, 0.78, t, {"tilt": math.pi * 0.92, "head": -0.2, "hands": [(0, -150), (30, -140)], "legs": "swim"})
    for j in range(6):
        by = dy - 300 - ((t * 140 + j * 90) % 500)
        scr.piece([ell(560 + 30 * math.sin(j * 2 + t * 3), by, 9, 9)], DYE["sail"], outline=1.5)
    lamps = [(300, 420, 560, 140, 1.0), (820, 600, 620, 160, 0.9), (540, 1400, 700, 200, 0.55)]
    return finish(scr, lamps, t, exposure=0.95)


def s04(t, d):
    """'Then my hand closed on something warm.' Close on a carved oyster opening; the moon pearl is a hole of pure
    light and a new lamp flares behind it"""
    k = ease(t / d)
    cam = Cam(1.6 + 0.25 * k, 560, 1180)
    scr = Screen(cam)
    rocks = np.array([[200, 1300], [500, 1240], [800, 1290], [900, 1420], [180, 1420]], np.float32)
    scr.piece([rocks], DYE["brown"], holes=lambda c: c.crescents(220, 880, 1290, 1410, 13))
    op = ease_out(np.clip((t - 0.2) / 1.0, 0, 1))
    shell_lo = ell(560, 1250, 110, 40, 30, 0, math.pi)
    scr.piece([np.concatenate([shell_lo, [[450, 1250]]])], DYE["ochre"], holes=lambda c: c.crescents(460, 660, 1260, 1288, 9))
    top = rot(np.concatenate([ell(560, 1250, 110, 46, 30, math.pi, 2 * math.pi), [[670, 1250]]]), -0.55 * op, (450, 1250))
    # the pearl: a carved hole (light through), and the lamp that flares behind it
    scr.piece([ell(560, 1236, 34, 34)], (0.15, 0.1, 0.08), holes=lambda c: c.circle((560, 1236), 24), outline=0)
    scr.piece([top], DYE["ochre"], holes=lambda c: c.crescents(460, 660, 1180, 1244, 9))
    # her hand closing over it
    hx = 760 - 160 * ease(np.clip((t - 0.9) / 0.9, 0, 1))
    scr.piece([capsule((hx + 260, 1150), (hx, 1215), 30, 26)], DYE["hide"])
    scr.piece([ell(hx - 10, 1222, 34, 26)], DYE["hide"])
    for j in range(3):
        f = j * 0.6
        scr.piece([capsule((hx - 30, 1212 + j * 14), (hx - 60 - 10 * (1 - op), 1226 + j * 16), 9, 7)], DYE["hide"])
    flare = ease_out(np.clip((t - 0.4) / 0.6, 0, 1)) * (1 + 0.15 * math.sin(t * 9))
    scr.glow((560, 1236), 26, (1.0, 0.86, 0.6), 0.9 * flare)
    lamps = [(300, 420, 560, 140, 0.7), (820, 600, 620, 160, 0.6), (560, 1236, 220, 50, 1.6 * flare)]
    return finish(scr, lamps, t, exposure=1.0)


def s05(t, d):
    """Brannoc: 'Hand it up, girl.' He leans over the rail, the rope in one fist, the other hand out; his jaw moves"""
    k = ease(t / d)
    cam = Cam(1.35 + 0.08 * k, 560, 900)
    scr = Screen(cam)
    cloud(scr, 300 + 10 * t, 420, 0.9)
    Xb = boat(scr, 520, 1240, 0.95, t, sail=False)
    q = Xb(np.array([[80, -60]], np.float32))[0]
    j = jaw_of(5, t)
    hand = brannoc(scr, q[0] + 40, q[1] - 250, 0.95, t, {"tilt": -0.12, "head": 0.18, "hands": [(-40, 150), (-150, 90 + 10 * math.sin(t * 3))]}, jaw=j)
    scr.line(np.array([[q[0] - 10, q[1] - 120], [q[0] - 60, q[1] + 200], [q[0] - 90, q[1] + 600]], np.float32), 7)
    sea(scr, t, top=1260)
    return finish(scr, LAMPS_DAY, t)


def s06(t, d):
    """Mira: 'I found it. It's mine.' At the waterline by the hull, the pearl held to her chest; head up (resolve)"""
    k = ease(t / d)
    cam = Cam(1.5 - 0.06 * k, 520, 1080)
    scr = Screen(cam)
    hull = np.array([[-100, 820], [1180, 800], [1180, 1010], [-100, 1030]], np.float32)
    scr.piece([hull], DYE["brown"], holes=lambda c: c.crescents(-80, 1160, 850, 1000, 16))
    j = jaw_of(6, t)
    up = ease_out(np.clip(t / 0.8, 0, 1))
    lena(scr, 520, 1290 - 30 * up, 0.75, t, {"head": -0.12 * up, "tilt": -0.04, "hands": [(40, 40), (70, 30)]}, jaw=j)
    scr.glow((520 + 60 * 0.75, 1290 - 30 * up - 125 * 0.75), 18, (1.0, 0.85, 0.55), 0.5)
    sea(scr, t, top=1300, dye="sea")
    return finish(scr, LAMPS_DAY, t)


def s07(t, d):
    """Brannoc: 'Then keep it... down there.' The knife rises into the lamp; a crash zoom on 'down there'"""
    k = ease(t / d)
    hit = ease_out(np.clip((t - 1.45) / 0.18, 0, 1))
    cam = Cam(1.45 + 0.35 * hit, 520, 860 - 30 * hit)
    scr = Screen(cam)
    Xb = boat(scr, 520, 1240, 0.95, t, sail=False)
    q = Xb(np.array([[80, -60]], np.float32))[0]
    j = jaw_of(7, t)
    rise = ease_out(np.clip(t / 1.2, 0, 1))
    brannoc(scr, q[0] + 40, q[1] - 250, 0.95, t, {"tilt": -0.05, "head": 0.1, "hands": [(-40, 150), (-60 - 40 * rise, 40 - 200 * rise)]},
            jaw=j, knife=-1.9 + 0.7 * rise)
    scr.line(np.array([[q[0] - 10, q[1] - 120], [q[0] - 60, q[1] + 200], [q[0] - 90, q[1] + 600]], np.float32), 7)
    sea(scr, t, top=1260)
    lamps = [(l[0], l[1], l[2], l[3], l[4] * (1 - 0.35 * hit)) for l in LAMPS_DAY]
    return finish(scr, lamps, t)


def s08(t, d):
    """'One cut. And the ocean took me.' The rope parts (piece swap) on the first beat; Mira falls away from the
    cloth toward the lamp: she grows, blurs and the lamps go out one by one (into the deep world)"""
    k = t / d
    cam = Cam(1.0 + 0.1 * ease(k), W / 2, 900 + 200 * ease(k))
    scr = Screen(cam)
    Xb = boat(scr, 520, 600, 0.55, t)
    sea(scr, t, top=680, bottom=2400, dye="deep")
    cut = t > 0.12
    rp = Xb(np.array([[220, -60]], np.float32))[0]
    if not cut:
        scr.line(np.array([rp, [rp[0] + 5, 1000], [540, 1250]], np.float32), 6)
    else:
        f = ease_out(np.clip((t - 0.12) / 0.5, 0, 1))
        scr.line(np.array([rp, [rp[0] + 5 + 40 * f, 900 - 60 * f]], np.float32), 6)
        scr.line(np.array([[560, 1000 + 60 * f], [540, 1250 + 120 * f]], np.float32), 6)
    fall = ease(np.clip((t - 0.4) / (d - 0.6), 0, 1))
    s = 0.5 + 1.1 * fall
    lena(scr, 540 + 30 * math.sin(t * 2), 1350 + 380 * fall, s, t, {"tilt": 0.4 + 1.6 * fall, "head": -0.3,
                                                                  "hands": [(-60, -150), (60, -140)], "legs": "fall"},
         blur=1 + 18 * fall, alpha=1 - 0.5 * fall)
    dark = ease(np.clip((t - 1.5) / (d - 1.5), 0, 1))
    lamps = [(300, 420, 560, 140, 1.0 * (1 - dark * 0.9)), (820, 600, 620, 160, 0.95 * (1 - min(1, dark * 1.6))),
             (540, 1400, 700, 200, 0.7 * (1 - min(1, dark * 2.2)))]
    return finish(scr, lamps, t, dark=0.55 * dark)


FN = {f"s{i:02d}": f for i, f in enumerate([s00, s01, s02, s03, s04, s05, s06, s07, s08])}
SHOTS = {k: int(k[1:]) for k in FN}


def frame(shot, t, d):
    return FN[shot](t, d)
