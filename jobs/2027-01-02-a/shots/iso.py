"""World 3: an isometric picture-book diorama at dawn (Style Atlas lemo:iso-infographic / lemo:isometric-picture-book,
flat-graphic): a cut-away gym on Monday at six and, next door, last year's living room. True isometric projection
drawn with Pillow polygons: boxes shaded by face (light from the upper left), window light thrown across the floor,
soft corner occlusion, flat pictogram people (never rounded 3D figures) who walk in with a step cycle and run on the
treadmills. Shots: s02 Monday morning: the gym fills (visits up a third), s05 the camera travels next door to a grey
'old you' on the couch who fades into a stranger's outline."""
import math
from functools import lru_cache

import cv2
import numpy as np
from PIL import Image, ImageDraw

from kit import W, H, hexc, noise, ease, ease_out, lerp, camera, font

CW, CHh = 2500, 1920
S = 72
ROOMS = {"gym": (1760, 620), "flat": (640, 700)}
SHIRTS = ["#e0604a", "#2f8f8a", "#e8b43e", "#4f6fb3", "#b45a9a", "#5aa05a", "#e07a3a", "#3c4a6b", "#d94f6a", "#6bb0c9"]
SKIN = ["#f1c7a5", "#d9a27a", "#a86f4a", "#7a4e33", "#e8b896"]


def T(c, a=255):
    return tuple(int(v) for v in hexc(c)) + (a,)


def P(room, x, y, z=0.0):
    ox, oy = ROOMS[room]
    return (ox + (x - y) * 0.866 * S, oy + (x + y) * 0.5 * S - z * S)


def shade(c, k):
    v = hexc(c) * k
    return tuple(int(np.clip(q, 0, 255)) for q in v) + (255,)


def box(d, room, x, y, z, dx, dy, dz, col, top=None):
    p = lambda a, b, c: P(room, a, b, c)
    # top
    d.polygon([p(x, y, z + dz), p(x + dx, y, z + dz), p(x + dx, y + dy, z + dz), p(x, y + dy, z + dz)],
              fill=shade(top or col, 1.0))
    # +y face (front left)
    d.polygon([p(x, y + dy, z), p(x + dx, y + dy, z), p(x + dx, y + dy, z + dz), p(x, y + dy, z + dz)], fill=shade(col, 0.8))
    # +x face (front right)
    d.polygon([p(x + dx, y, z), p(x + dx, y + dy, z), p(x + dx, y + dy, z + dz), p(x + dx, y, z + dz)], fill=shade(col, 0.64))


def room_shell(d, room, floor, wall_l, wall_r, n=8, hgt=5):
    p = lambda a, b, c: P(room, a, b, c)
    # slab under the floor
    box(d, room, 0, 0, -0.5, n, n, 0.5, "#4b3f52", top=floor)
    # floor boards
    for i in range(1, n * 2):
        d.line([p(i / 2, 0, 0), p(i / 2, n, 0)], fill=shade(floor, 0.93), width=2)
    # back walls (cut-away): left wall on x=0, right wall on y=0
    d.polygon([p(0, 0, 0), p(0, n, 0), p(0, n, hgt), p(0, 0, hgt)], fill=shade(wall_l, 0.9))
    d.polygon([p(0, 0, 0), p(n, 0, 0), p(n, 0, hgt), p(0, 0, hgt)], fill=shade(wall_r, 1.0))
    # wall caps (the cut edge)
    d.polygon([p(0, 0, hgt), p(0, n, hgt), p(-0.3, n, hgt), p(-0.3, -0.3, hgt)], fill=shade("#f4ead6", 0.95))
    d.polygon([p(0, 0, hgt), p(n, 0, hgt), p(n, -0.3, hgt), p(-0.3, -0.3, hgt)], fill=shade("#f4ead6", 1.0))


def window_r(d, room, x0, x1, z0, z1, glass, frame_c="#f4ead6"):
    p = lambda a, c: P(room, a, 0, c)
    d.polygon([p(x0, z0), p(x1, z0), p(x1, z1), p(x0, z1)], fill=T(frame_c))
    e = 0.12
    d.polygon([p(x0 + e, z0 + e), p(x1 - e, z0 + e), p(x1 - e, z1 - e), p(x0 + e, z1 - e)], fill=T(glass))
    d.line([p((x0 + x1) / 2, z0), p((x0 + x1) / 2, z1)], fill=T(frame_c), width=6)


def window_l(d, room, y0, y1, z0, z1, glass, frame_c="#f4ead6"):
    p = lambda b, c: P(room, 0, b, c)
    d.polygon([p(y0, z0), p(y1, z0), p(y1, z1), p(y0, z1)], fill=T(frame_c))
    e = 0.12
    d.polygon([p(y0 + e, z0 + e), p(y1 - e, z0 + e), p(y1 - e, z1 - e), p(y0 + e, z1 - e)], fill=T(glass))


def wall_text(img, room, text, x, z, size, col, wall="r", w_units=2.4, fnt="Anton-Regular.ttf"):
    """print text onto a back wall (affine onto the isometric plane)"""
    tw, th = int(w_units * S * 2), int(size * 1.6)
    t = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    ImageDraw.Draw(t).text((tw / 2, th / 2), text, font=font(fnt, size), fill=T(col), anchor="mm")
    src = np.float32([[0, 0], [tw, 0], [0, th]])
    hz = th / (S * 2.0)
    if wall == "r":
        dst = np.float32([P(room, x, 0, z + hz / 2), P(room, x + w_units, 0, z + hz / 2), P(room, x, 0, z - hz / 2)])
    else:
        dst = np.float32([P(room, 0, x, z + hz / 2), P(room, 0, x + w_units, z + hz / 2), P(room, 0, x, z - hz / 2)])
    M = cv2.getAffineTransform(src, dst)
    arr = cv2.warpAffine(np.asarray(t).astype(np.float32), M, (CW, CHh))
    a = arr[..., 3:4] / 255
    return img * (1 - a) + arr[..., :3] * a


def person(d, room, x, y, t, shirt, skin, walk=0.0, run=0.0, sit=False, alpha=255, ghost=False):
    bx, by = P(room, x, y, 0)
    u = S / 72.0
    ph = t * (9.0 if run else 6.0)
    bob = (abs(math.sin(ph)) * 6 * u) if (walk or run) else 0
    sh = (0, 0, 0, int(55 * alpha / 255))
    d.ellipse([bx - 26 * u, by - 9 * u, bx + 26 * u, by + 9 * u], fill=sh)
    col = T(shirt, alpha) if not ghost else (150, 150, 150, alpha)
    sk = T(skin, alpha) if not ghost else (170, 170, 170, alpha)
    pants = (60, 66, 88, alpha) if not ghost else (120, 120, 120, alpha)
    if sit:
        hip = (bx, by - 50 * u)
        d.line([hip, (bx + 30 * u, by - 46 * u), (bx + 34 * u, by - 6 * u)], fill=pants, width=int(16 * u))
        top = (bx - 4 * u, by - 118 * u)
    else:
        sw = math.sin(ph) * (14 if (walk or run) else 0) * u
        hip = (bx, by - 62 * u - bob)
        d.line([hip, (bx - 8 * u + sw, by - 4 * u)], fill=pants, width=int(15 * u))
        d.line([hip, (bx + 8 * u - sw, by - 4 * u)], fill=pants, width=int(15 * u))
        top = (bx, by - 128 * u - bob)
    d.rounded_rectangle([top[0] - 21 * u, top[1], top[0] + 21 * u, hip[1] + 6 * u], int(14 * u), fill=col)
    arm = math.sin(ph + 1.5) * (16 if (walk or run) else 0) * u
    d.line([(top[0] - 16 * u, top[1] + 12 * u), (top[0] - 22 * u - arm, top[1] + 56 * u)], fill=sk, width=int(10 * u))
    d.line([(top[0] + 16 * u, top[1] + 12 * u), (top[0] + 22 * u + arm, top[1] + 56 * u)], fill=sk, width=int(10 * u))
    d.ellipse([top[0] - 19 * u, top[1] - 42 * u, top[0] + 19 * u, top[1] - 4 * u], fill=sk)
    if ghost:
        return


@lru_cache(None)
def sky():
    yy = np.linspace(0, 1, CHh)[:, None, None]
    img = hexc("#f6c9a8") * (1 - yy) + hexc("#7fa6b8") * yy + np.zeros((CHh, CW, 3), np.float32)
    img = img * (0.96 + 0.06 * noise(CHh, CW, 200, 2, 2)[..., None])
    return img


@lru_cache(None)
def static(kind):
    """the diorama without people: both rooms, furniture, window light"""
    base = sky().copy()
    # soft contact shadows under both floating dioramas
    yy, xx = np.ogrid[:CHh, :CW]
    for r, (ox, oy) in ROOMS.items():
        cy = oy + 4 * S + 60
        g = np.exp(-(((xx - ox) / 640.0) ** 2 + ((yy - cy) / 260.0) ** 2))
        base = base * (1 - 0.35 * g[..., None])
    im = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).convert("RGBA")
    d = ImageDraw.Draw(im)
    # far paper clouds
    for cx, cy, r in ((300, 240, 70), (380, 220, 90), (470, 250, 60), (1500, 170, 60), (1590, 150, 85), (1690, 180, 60),
                      (2250, 300, 70), (2330, 280, 90)):
        d.ellipse([cx - r, cy - r * 0.7, cx + r, cy + r * 0.7], fill=(255, 244, 232, 150))
    # gym
    room_shell(d, "gym", "#d9c3a0", "#e9dcc8", "#f1e6d2")
    window_r(d, "gym", 1.0, 3.6, 1.4, 4.0, "#ffd9a8")
    window_r(d, "gym", 4.4, 7.0, 1.4, 4.0, "#ffd9a8")
    window_l(d, "gym", 5.2, 6.8, 0.0, 3.2, "#3c4a6b", "#8a6a4a")        # the door
    # light thrown through the windows across the floor
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ld = ImageDraw.Draw(lay)
    for x0, x1 in ((1.0, 3.6), (4.4, 7.0)):
        ld.polygon([P("gym", x0, 0, 0), P("gym", x1, 0, 0), P("gym", x1 + 1.2, 4.0, 0), P("gym", x0 + 1.2, 4.0, 0)],
                   fill=(255, 226, 170, 70))
    im = Image.alpha_composite(im, lay)
    d = ImageDraw.Draw(im)
    # mats, rack, benches
    box(d, "gym", 4.2, 4.6, 0, 3.0, 1.6, 0.06, "#2f8f8a")
    box(d, "gym", 0.3, 0.3, 0, 0.7, 3.2, 1.6, "#3c4a6b", top="#56648a")
    for j in range(5):
        box(d, "gym", 0.35, 0.5 + j * 0.6, 1.62, 0.6, 0.35, 0.25, "#e0604a")
    # treadmills along the right wall
    for j, x in enumerate((1.4, 3.2, 5.0)):
        box(d, "gym", x, 0.6, 0, 1.2, 2.2, 0.25, "#2a2e3a", top="#3b4050")
        box(d, "gym", x, 0.5, 0.25, 1.2, 0.2, 1.5, "#2a2e3a", top="#4a5064")
    box(d, "gym", 5.2, 6.3, 0, 1.8, 0.6, 0.45, "#8a5a3a")
    # living room (last year): grey
    room_shell(d, "flat", "#bfae96", "#b9c3d6", "#c9bfd2")
    window_r(d, "flat", 2.2, 4.8, 1.6, 4.2, "#2b3550", "#9e978b")
    box(d, "flat", 1.0, 3.6, 0, 3.6, 1.6, 0.8, "#8a7f9c", top="#a497b6")      # couch seat
    box(d, "flat", 1.0, 3.2, 0, 3.6, 0.45, 1.7, "#766b8a", top="#a497b6")     # couch back
    box(d, "flat", 5.4, 1.2, 0, 1.6, 0.6, 1.0, "#5a5650")                    # TV stand
    box(d, "flat", 5.5, 1.3, 1.0, 1.4, 0.15, 0.9, "#1c1f26", top="#2a2e36")   # TV
    box(d, "flat", 2.2, 6.0, 0, 1.6, 1.0, 0.5, "#9e978b")                    # coffee table
    arr = np.asarray(im).astype(np.float32)[..., :3]
    arr = wall_text(arr, "gym", "MON 6:00", 1.3, 4.55, 64, "#e0604a", "r", 2.6)
    arr = wall_text(arr, "flat", "DEC", 5.6, 3.6, 60, "#8d887f", "r", 1.4)
    # soft occlusion in the wall corners
    arr = arr + (noise(CHh, CW, 2.5, 21, 2)[..., None] - 0.5) * 10
    return arr


GYM_PEOPLE = [  # (enter time, path waypoints in floor units, activity at the end)
    (0.0, [(2.0, 1.6)], "run"), (0.0, [(3.8, 1.6)], "run"), (0.0, [(1.6, 5.2)], "stand"),
    (0.2, [(0.5, 6.0), (2.8, 6.2), (5.0, 5.3)], "stand"), (0.6, [(0.5, 6.0), (2.0, 4.2), (5.6, 1.6)], "run"),
    (1.0, [(0.5, 6.0), (3.0, 7.0), (6.2, 5.0)], "stand"), (1.4, [(0.5, 6.0), (2.2, 3.6), (1.6, 2.2)], "stand"),
    (1.8, [(0.5, 6.0), (3.6, 5.6), (6.6, 6.8)], "stand"), (2.2, [(0.5, 6.0), (2.6, 5.4), (3.4, 4.4)], "stand"),
    (2.6, [(0.5, 6.0), (1.8, 6.8)], "stand"),
]


def _path_pos(pts, u):
    if len(pts) == 1:
        return pts[0], False
    L = [0]
    for a, b in zip(pts, pts[1:]):
        L.append(L[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    tgt = u * L[-1]
    for i in range(1, len(pts)):
        if tgt <= L[i]:
            r = (tgt - L[i - 1]) / max(1e-6, L[i] - L[i - 1])
            a, b = pts[i - 1], pts[i]
            return (a[0] + (b[0] - a[0]) * r, a[1] + (b[1] - a[1]) * r), u < 1
    return pts[-1], False


def frame(shot, t, d):
    k = t / d
    arr = static("all").copy()
    lay = Image.new("RGBA", (CW, CHh), (0, 0, 0, 0))
    dd = ImageDraw.Draw(lay)
    people = []
    for i, (t0, pts, act) in enumerate(GYM_PEOPLE):
        tg = t + (1.8 if shot == "s03" else 0.0)
        if shot in ("s02", "s03") and tg < t0:
            continue
        tl = (tg - t0) if shot in ("s02", "s03") else 10.0
        u = np.clip(tl / 1.6, 0, 1) if len(pts) > 1 else 1
        (x, y), moving = _path_pos(pts, ease(u) if len(pts) > 1 else 1)
        alpha = int(255 * np.clip(tl / 0.25, 0, 1)) if len(pts) > 1 else 255
        people.append((x + y, x, y, i, moving, act, alpha))
    # the ghost of last year on the couch (s05)
    if shot in ("s06", "s07"):
        ga = 255 if shot == "s06" else int(255 * lerp(1.0, 0.2, ease(np.clip((t - 0.15) / 1.3, 0, 1))))
        people.append((3.0 + 4.2, 3.0, 4.2, -1, False, "sit", ga))
    for _, x, y, i, moving, act, alpha in sorted(people):
        room = "flat" if i == -1 else "gym"
        if i == -1:
            person(dd, room, x, y, t, "#9a948a", "#b0aaa0", sit=True, alpha=alpha, ghost=True)
            continue
        run = (act == "run" and not moving)
        person(dd, room, x, y, t + i * 0.37, SHIRTS[i % len(SHIRTS)], SKIN[i % len(SKIN)], walk=moving, run=run, alpha=alpha)
    pa = np.asarray(lay).astype(np.float32)
    a = pa[..., 3:4] / 255
    arr = arr * (1 - a) + pa[..., :3] * a
    if shot in ("s06", "s07"):
        # the ghost's dashed outline, and the TV's cold glow
        gx, gy = P("flat", 3.0, 4.2, 0)
        ol = np.zeros((CHh, CW), np.uint8)
        for q in range(0, 360, 20):
            a0 = math.radians(q)
            cv2.ellipse(ol, (int(gx), int(gy - 75)), (48, 90), 0, q, q + 11, 255, 4, cv2.LINE_AA)
        ok = 0.0 if shot == "s06" else ease(np.clip((t - 0.4) / 1.0, 0, 1))
        arr = arr * (1 - (ol[..., None] / 255.0) * ok) + np.array([250, 245, 235], np.float32) * (ol[..., None] / 255.0) * ok
        tx, ty = P("flat", 5.9, 1.4, 1.5)
        yy, xx = np.ogrid[:CHh, :CW]
        glow = np.exp(-(((xx - tx) / 320.0) ** 2 + ((yy - ty) / 240.0) ** 2)) * (0.6 + 0.1 * math.sin(t * 13))
        arr = arr + glow[..., None] * np.array([20, 70, 130], np.float32)
        # camera travels from the gym next door to the couch
        if shot == "s06":                     # travel from the gym next door to the couch
            fx, fy, z = lerp(0.62, 0.28, ease(k)), lerp(0.40, 0.42, k), lerp(1.0, 1.08, ease(k))
        else:                                  # close on the ghost as he becomes an outline
            gxf, gyf = P("flat", 3.0, 4.2, 1.0)
            fx, fy, z = lerp(0.27, gxf / CW, ease(k)), lerp(0.42, gyf / CHh, ease(k)), lerp(1.12, 1.5, ease(k))
    elif shot == "s02":
        z = lerp(0.96, 1.04, ease(k))
        fx, fy = lerp(0.70, 0.71, k), lerp(0.40, 0.42, ease(k))
    else:
        z = lerp(1.1, 1.3, ease(k))
        fx, fy = lerp(0.71, 0.68, k), lerp(0.42, 0.45, ease(k))
    # camera() expects a frame-sized picture; crop a window around the focus first
    zz = z * 1.22
    out = camera(np.clip(arr, 0, 255), zz, fx, fy)
    return np.clip(out, 0, 255).astype(np.uint8)


SHOTS = {"s02": 2, "s03": 3, "s06": 6, "s07": 7}
