"""World 1: a paper pop-up book (Style Atlas lemo:paper-popup, layered paper) - the story of a life told in chapters.
Seen from the front like a pop-up book on a desk: the back page stands as the backdrop, the front page is the floor, and
cut-paper pieces fold up from the gutter with real paper shading and cast shadows. Cream cartridge paper with tooth,
coral, teal, mustard and navy card. Everything drawn in code (numpy + OpenCV + Pillow), each paper piece a cached sprite
folded per frame. Shots: s00 hook (the JAN 1 calendar and the '+82%' search column pop up), s04 pages flip through
chapters, s05 a new page swings up and closes the grey old chapter, s13 the calendar's months tear away, s14 a row of
Monday calendars pops up and the camera pulls back to the open book (loops to the open)."""
import math
from functools import lru_cache

import cv2
import numpy as np
from PIL import Image, ImageDraw

from kit import W, H, hexc, noise, ease, ease_out, lerp, camera, font

PAL = {"desk": "#2a2230", "desk2": "#3b2f3f", "paper": "#f4ead6", "paper2": "#e9dcc2", "coral": "#e0604a",
       "teal": "#2f8f8a", "mustard": "#e8b43e", "navy": "#253456", "ink": "#1f2233", "sky": "#cfe3e6",
       "meadow": "#cfe2c0", "path": "#efe3c8", "white": "#fffaf0", "grey": "#a9a49b", "grey2": "#8d887f", "rose": "#f1b7a3"}
GUT = 0.50 * H            # the gutter line (back page above, floor page below)
FLOOR_FAR, FLOOR_NEAR = GUT, 0.90 * H


def C(k, a=255):
    return tuple(int(v) for v in hexc(PAL[k])) + (a,)


@lru_cache(None)
def _tooth():
    n = (noise(H, W, 2.2, 11, 2) - 0.5) * 26 + (noise(H, W, 7, 13, 2) - 0.5) * 18 + (noise(H, W, 3.5, 14, 2) - 0.5) * 34 + (noise(H, W, 60, 12, 3) - 0.5) * 12
    return n[..., None].astype(np.float32)


@lru_cache(None)
def _desk():
    yy = np.linspace(0, 1, H)[:, None, None]
    a, b = hexc(PAL["desk2"]), hexc(PAL["desk"])
    img = a * (1 - yy) + b * yy + np.zeros((H, W, 3), np.float32)
    grain = noise(H, W, 18, 5, 3)
    streak = cv2.resize(noise(40, W // 4, 3, 6, 2), (W, H))
    img = img * (0.9 + 0.12 * grain[..., None]) * (0.95 + 0.08 * streak[..., None])
    return img


def _book_shapes(open_k=1.0):
    """back page (quad) and floor page (quad) of the open book, in frame pixels"""
    top = lerp(GUT - 40, 0.10 * H, open_k)
    back = np.float32([[0.10 * W, top], [0.90 * W, top], [0.94 * W, GUT], [0.06 * W, GUT]])
    floor = np.float32([[0.06 * W, GUT], [0.94 * W, GUT], [1.02 * W, FLOOR_NEAR], [-0.02 * W, FLOOR_NEAR]])
    return back, floor


def _quad_fill(img, quad, col, shade=None):
    m = np.zeros((H, W), np.uint8)
    cv2.fillConvexPoly(m, quad.astype(np.int32), 255, cv2.LINE_AA)
    a = m.astype(np.float32)[..., None] / 255
    c = np.array(col[:3], np.float32)[None, None, :]
    if shade is not None:
        c = c * shade[..., None]
    return img * (1 - a) + c * a, a[..., 0]


@lru_cache(None)
def _floor_art():
    """the printed floor page: a meadow with a cream path running to the gutter and mown stripes"""
    img = np.zeros((H, W, 3), np.float32) + hexc(PAL["meadow"])
    yy = np.arange(H)[:, None].astype(np.float32)
    stripe = (np.sin((yy - GUT) / 38.0) > 0).astype(np.float32)
    img = img * (0.97 + 0.05 * stripe[..., None])
    m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m).polygon([(W * 0.46, GUT), (W * 0.54, GUT), (W * 0.74, H), (W * 0.26, H)], fill=255)
    pa = cv2.GaussianBlur(np.asarray(m).astype(np.float32) / 255, (0, 0), 1.2)[..., None]
    img = img * (1 - pa) + hexc(PAL["path"]) * pa
    return img, np.ones((H, W), np.float32)


@lru_cache(None)
def _page_shade():
    yy = np.linspace(0, 1, H)[:, None]
    d = np.abs(yy - GUT / H)
    s = 0.86 + 0.14 * np.clip(d / 0.12, 0, 1)             # darker near the gutter
    return np.repeat(s, W, axis=1).astype(np.float32)


def base(back_col="paper", open_k=1.0, back_art=None):
    img = _desk().copy()
    back, floor = _book_shapes(open_k)
    # book block under the pages (page edges)
    cover = back + np.float32([[-26, -26], [26, -26], [30, 0], [-30, 0]])
    img, _ = _quad_fill(img, cover, C("navy"))                                  # the hard cover behind the pages
    for k in range(5, 0, -1):                                                   # page stack edges under the floor page
        q = floor + np.float32([[-k * 4, 0], [k * 4, 0], [k * 4, k * 7], [-k * 4, k * 7]])
        img, _ = _quad_fill(img, q, C("paper2") if k % 2 else C("paper"))
    img, am = _quad_fill(img, back, C(back_col), _page_shade())
    img, fm = _quad_fill(img, floor, C("meadow"), _page_shade())
    fa = _floor_art()
    img = img * (1 - (fa[1] * fm)[..., None]) + fa[0] * (fa[1] * fm)[..., None]
    if back_art is not None:
        art, a = back_art
        a = a * am
        img = img * (1 - a[..., None]) + art * a[..., None]
    # gutter shadow
    g = np.exp(-((np.arange(H) - GUT) / 18.0) ** 2)[:, None] * 60
    img = img - g[..., None] * (np.maximum(am, fm)[..., None])
    return img


@lru_cache(None)
def sprite(kind, arg=""):
    """a paper piece as an RGBA float array (upright, base at the bottom row)"""
    S = 2
    if kind == "calendar":
        w, h = 380, 440
        im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle([0, 0, w * S - 1, h * S - 1], 18 * S, fill=C("white"), outline=C("navy"), width=5 * S)
        d.rounded_rectangle([0, 0, w * S - 1, 120 * S], 18 * S, fill=C("coral"))
        d.line([(30 * S, (h - 22) * S), ((w - 30) * S, (h - 22) * S)], fill=C("paper2"), width=4 * S)
        d.rectangle([0, 80 * S, w * S - 1, 120 * S], fill=C("coral"))
        for x in (90, 290):
            d.ellipse([(x - 14) * S, -10 * S, (x + 14) * S, 18 * S], fill=C("ink"))
        top, num = (arg.split("|") + [""])[:2]
        d.text((w / 2 * S, 64 * S), top, font=font("Anton-Regular.ttf", 76 * S), fill=C("paper"), anchor="mm")
        d.text((w / 2 * S, 285 * S), num, font=font("Anton-Regular.ttf", 250 * S if len(num) < 3 else 150 * S),
               fill=C("ink"), anchor="mm")
    elif kind == "search":
        w, h = 520, 120
        im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle([0, 0, w * S - 1, h * S - 1], 60 * S, fill=C("white"), outline=C("navy"), width=8 * S)
        d.ellipse([34 * S, 30 * S, 86 * S, 82 * S], outline=C("navy"), width=9 * S)
        d.line([78 * S, 76 * S, 100 * S, 98 * S], fill=C("navy"), width=11 * S)
        d.text((130 * S, 60 * S), "diet", font=font("Oswald.ttf", 66 * S), fill=C("ink"), anchor="lm")
        d.rectangle([250 * S, 30 * S, 256 * S, 90 * S], fill=C("coral"))
    elif kind == "column":
        w, h = 200, 700
        im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rectangle([0, 0, w * S - 1, h * S - 1], fill=C("teal"))
        for y in range(40, h, 70):
            d.line([0, y * S, w * S, y * S], fill=(255, 255, 255, 40), width=3 * S)
        d.polygon([(w * S // 2, -1), (w * S, 0), (0, 0)], fill=C("teal"))
    elif kind == "tag":
        w, h = 330, 150
        im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle([0, 0, w * S - 1, h * S - 1], 24 * S, fill=C("mustard"))
        d.text((w / 2 * S, h / 2 * S), arg, font=font("Anton-Regular.ttf", 112 * S), fill=C("ink"), anchor="mm")
    elif kind == "chapter":
        w, h = 560, 360
        im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        col = {"1": "teal", "2": "mustard", "3": "coral"}.get(arg[-1:], "navy")
        d.rounded_rectangle([0, 0, w * S - 1, h * S - 1], 26 * S, fill=C(col))
        d.rounded_rectangle([18 * S, 18 * S, (w - 18) * S, (h - 18) * S], 20 * S, outline=C("paper"), width=6 * S)
        d.text((w / 2 * S, 112 * S), "CHAPTER", font=font("Oswald.ttf", 64 * S), fill=C("paper"), anchor="mm")
        d.text((w / 2 * S, 235 * S), arg, font=font("Anton-Regular.ttf", 150 * S), fill=C("paper"), anchor="mm")
    elif kind == "couch":   # the grey old chapter: a couch, a remote, a cold mug
        w, h = 620, 330
        im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle([0, 80 * S, w * S, 270 * S], 50 * S, fill=C("grey"))
        d.rounded_rectangle([60 * S, 20 * S, (w - 60) * S, 170 * S], 40 * S, fill=C("grey2"))
        d.rounded_rectangle([90 * S, 150 * S, (w - 90) * S, 240 * S], 30 * S, fill=C("grey"))
        for x in (40, w - 70):
            d.rectangle([x * S, 260 * S, (x + 30) * S, h * S], fill=C("grey2"))
        d.rounded_rectangle([200 * S, 180 * S, 300 * S, 205 * S], 10 * S, fill=C("ink", 200))
    elif kind == "tree":
        w, h = 200, 420
        im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rectangle([88 * S, 250 * S, 112 * S, h * S], fill=C("navy"))
        col = C(arg or "teal")
        d.polygon([(100 * S, 0), (190 * S, 180 * S), (10 * S, 180 * S)], fill=col)
        d.polygon([(100 * S, 90 * S), (200 * S, 290 * S), (0, 290 * S)], fill=col)
        d.line([(100 * S, 20 * S), (100 * S, 280 * S)], fill=(255, 255, 255, 60), width=4 * S)
    elif kind == "cloud":
        w, h = 360, 150
        im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        for cx, cy, r in ((90, 95, 55), (170, 70, 70), (255, 92, 58), (180, 110, 60)):
            d.ellipse([(cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S], fill=C("white"))
        d.rectangle([40 * S, 110 * S, 320 * S, 150 * S], fill=C("white"))
    elif kind == "sun":
        w, h = 240, 240
        im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        for k in range(12):
            a = k * math.pi / 6
            d.polygon([(120 * S + math.cos(a) * 118 * S, 120 * S + math.sin(a) * 118 * S),
                       (120 * S + math.cos(a + 0.2) * 70 * S, 120 * S + math.sin(a + 0.2) * 70 * S),
                       (120 * S + math.cos(a - 0.2) * 70 * S, 120 * S + math.sin(a - 0.2) * 70 * S)], fill=C("mustard"))
        d.ellipse([45 * S, 45 * S, 195 * S, 195 * S], fill=C("mustard"))
    else:
        raise KeyError(kind)
    im = im.resize((im.width // S, im.height // S), Image.LANCZOS)
    a = np.asarray(im).astype(np.float32)
    # paper: tooth + a cut edge highlight on top
    n = (noise(a.shape[0], a.shape[1], 2.0, len(kind) + 7, 2) - 0.5) * 12
    a[..., :3] = np.clip(a[..., :3] + n[..., None], 0, 255)
    al = a[..., 3] / 255
    er = cv2.erode(al, np.ones((5, 5), np.uint8))
    edge = np.clip(al - er, 0, 1)
    a[..., :3] = a[..., :3] * (1 - 0.25 * edge[..., None])
    return a


def fold(img, spr, bx, by, up=1.0, scale=1.0, light=1.0, shadow=0.55, sway=0.0):
    """stand a paper sprite on the floor at base centre (bx, by): up 0 lies flat, 1 stands upright. Casts a soft
    shadow back onto the page behind it (the lamp is in front, a little left)."""
    up = float(np.clip(up, 0, 1))
    if up < 0.02:
        return img
    h0, w0 = spr.shape[:2]
    w = max(2, int(w0 * scale)); hh = max(2, int(h0 * scale * up))
    s = cv2.resize(spr, (w, hh), interpolation=cv2.INTER_AREA)
    # perspective: a standing piece leans back a touch; lying pieces are darker (less lamp)
    shade = (0.62 + 0.38 * up) * light
    rgb = s[..., :3] * shade
    a = s[..., 3] / 255
    x0, y0 = int(bx - w / 2 + sway * hh * 0.05), int(by - hh)
    # shadow
    if shadow > 0:
        sh = cv2.GaussianBlur(a, (0, 0), 6 + 10 * (1 - up))
        sx, sy = x0 + int(18 * scale), y0 - int(26 * scale * up)
        img = _blit_alpha(img, sh * shadow * up, sx, sy, (30, 20, 40))
    return _blit(img, rgb, a, x0, y0)


def _blit(img, rgb, a, x0, y0):
    h, w = a.shape
    X0, Y0 = max(0, x0), max(0, y0)
    X1, Y1 = min(W, x0 + w), min(H, y0 + h)
    if X1 <= X0 or Y1 <= Y0:
        return img
    sa = a[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0, None]
    img[Y0:Y1, X0:X1] = img[Y0:Y1, X0:X1] * (1 - sa) + rgb[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0] * sa
    return img


def _blit_alpha(img, a, x0, y0, col):
    rgb = np.zeros(a.shape + (3,), np.float32) + np.array(col, np.float32)
    return _blit(img, rgb, a, x0, y0)


def pop(t, t0, dur=0.45):
    """fold-up curve with a little paper overshoot"""
    k = np.clip((t - t0) / dur, 0, 1)
    return float(min(1.0, ease_out(k) * 1.06 - 0.06 * max(0.0, k - 0.8) / 0.2 * 1.0)) if k < 1 else 1.0


@lru_cache(None)
def back_art(kind):
    """artwork printed on the back page: 'sky' (dawn sky, hills), 'grey' (the old chapter), 'night'"""
    img = np.zeros((H, W, 3), np.float32)
    yy = np.linspace(0, 1, H)[:, None, None]
    if kind == "sky":
        img += hexc("#f6d9b8") * (1 - yy * 1.6).clip(0, 1) + hexc("#cfe3e6") * (yy * 1.6).clip(0, 1)
        pts = [(x, int(GUT - 90 - 60 * math.sin(x / W * 5.5))) for x in range(0, W + 40, 40)]
        m = Image.new("L", (W, H), 0)
        ImageDraw.Draw(m).polygon(pts + [(W, H), (0, H)], fill=255)
        hill = np.asarray(m).astype(np.float32)[..., None] / 255
        img = img * (1 - hill) + hexc("#8fc1a9") * hill
    elif kind == "grey":
        img += hexc("#cfcac0") * (1 - yy) + hexc("#b9b3a8") * yy
        m = Image.new("L", (W, H), 0)
        dd = ImageDraw.Draw(m)
        dd.rectangle([int(W * 0.62), int(H * 0.18), int(W * 0.82), int(H * 0.34)], fill=255)   # a window at night
        win = np.asarray(m).astype(np.float32)[..., None] / 255
        img = img * (1 - win) + hexc("#6f7480") * win
    elif kind == "teal":
        img += hexc("#bfe0dc") * (1 - yy) + hexc("#9dcdc7") * yy
    elif kind == "mustard":
        img += hexc("#f7e1a8") * (1 - yy) + hexc("#f0cf7f") * yy
    elif kind == "coral":
        img += hexc("#f6c6b8") * (1 - yy) + hexc("#eea693") * yy
    a = np.ones((H, W), np.float32)
    return img + _tooth() * 0.6, a


def _flip_page(img, k, art):
    """a page swinging about the gutter: k 0 = standing as backdrop, 1 = lying on the floor"""
    ang = k * math.pi
    c = math.cos(ang)
    back, floor = _book_shapes(1.0)
    if c >= 0:
        top_y = lerp(GUT, back[0, 1], c)
        q = np.float32([[lerp(0.06 * W, back[0, 0], c), top_y], [lerp(0.94 * W, back[1, 0], c), top_y],
                        [0.94 * W, GUT], [0.06 * W, GUT]])
    else:
        bot = lerp(GUT, FLOOR_NEAR, -c)
        q = np.float32([[0.06 * W, GUT], [0.94 * W, GUT], [lerp(0.94 * W, 1.02 * W, -c), bot],
                        [lerp(0.06 * W, -0.02 * W, -c), bot]])
    src = np.float32([[0, 0], [W, 0], [W, H * 0.5], [0, H * 0.5]])
    src_img = art[0][int(back[0, 1]):int(GUT)]
    src_img = cv2.resize(src_img, (W, int(H * 0.5)))
    M = cv2.getPerspectiveTransform(src if c >= 0 else src[[3, 2, 1, 0]], q)
    warped = cv2.warpPerspective(src_img, M, (W, H))
    m = cv2.warpPerspective(np.ones((int(H * 0.5), W), np.float32), M, (W, H))
    shade = 0.7 + 0.3 * abs(c)
    # shadow under the swinging page on the floor
    img = img - (cv2.GaussianBlur(m, (0, 0), 20) * 40 * (1 - abs(c)))[..., None]
    return img * (1 - m[..., None]) + warped * shade * m[..., None]


def _vignette():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt(((xx - W * 0.45) / W) ** 2 + ((yy - H * 0.42) / H) ** 2)
    return np.clip(1.08 - d * 0.75, 0.55, 1.08)[..., None]


VIG = None


def _finish(img, z, fx, fy, rot=0.0):
    global VIG
    if VIG is None:
        VIG = _vignette()
    img = img * VIG
    img = camera(np.clip(img, 0, 255), z, fx, fy, rot)
    return np.clip(img, 0, 255).astype(np.uint8)


def frame(shot, t, d):
    k = t / d
    fy_floor = 0.78 * H
    if shot == "s00":                       # hook: JAN 1 calendar up, the search column shoots up, +82%
        img = base("sky", back_art=back_art("sky"))
        img = fold(img, sprite("sun"), 0.78 * W, 0.30 * H, 1.0, 0.8, shadow=0.0)
        img = fold(img, sprite("cloud"), 0.22 * W + t * 14, 0.20 * H, 1.0, 0.7, shadow=0.25)
        img = fold(img, sprite("tree", "teal"), 0.14 * W, 0.62 * H, pop(t, 0.0), 0.7)
        img = fold(img, sprite("tree", "mustard"), 0.90 * W, 0.58 * H, 1.0, 0.5)
        img = fold(img, sprite("calendar", "JAN|1"), 0.33 * W, 0.70 * H, 1.0, 1.0, sway=math.sin(t * 2) * 0.2)
        col_k = 0.3 + 0.7 * ease_out(np.clip(t / 2.2, 0, 1))
        img = fold(img, sprite("column"), 0.72 * W, 0.74 * H, 0.08 + 0.92 * col_k, 1.0)
        img = fold(img, sprite("search"), 0.40 * W, 0.40 * H, pop(t, 0.1), 0.78, shadow=0.35)
        img = fold(img, sprite("tag", "+82%"), 0.72 * W, 0.74 * H - 700 * (0.08 + 0.92 * col_k) - 10, 1.0, 1.0)
        z, fx, fy = lerp(1.0, 1.12, ease(k)), lerp(0.52, 0.58, ease(k)), lerp(0.55, 0.47, ease(k))
    elif shot == "s04":                     # pages flip through the chapters of a life
        arts = ["teal", "mustard", "coral", "sky"]
        step = d / 3.2
        i = min(2, int(t / step))
        local = t - i * step
        cur = arts[i + 1]
        img = base(back_art=back_art(cur))
        img = fold(img, sprite("cloud"), (0.25 + 0.2 * i) * W, 0.22 * H, pop(local, 0.1, 0.35), 0.7, shadow=0.25)
        img = fold(img, sprite("tree", ["teal", "mustard", "teal"][i]), (0.16 if i % 2 else 0.84) * W, 0.62 * H,
                   pop(local, 0.15, 0.35), 0.6)
        img = fold(img, sprite("chapter", str(i + 1)), 0.5 * W, 0.70 * H, pop(local, 0.12, 0.35), 1.0)
        fk = np.clip(local / 0.32, 0, 1)
        if fk < 1:
            img = _flip_page(img, ease(fk), back_art(arts[i]))
        z = lerp(1.18, 1.0, ease(k))
        fx, fy = 0.5, lerp(0.5, 0.5, k)
    elif shot == "s05":                     # a new page swings up and closes the grey old chapter
        img = base(back_art=back_art("grey"))
        fk = ease(np.clip((t - 0.35) / 1.1, 0, 1))
        img = fold(img, sprite("couch"), 0.5 * W, 0.68 * H, 1.0 - fk, 1.0, light=0.85)
        img = fold(img, sprite("calendar", "DEC|31"), 0.2 * W, 0.62 * H, 1.0 - fk, 0.55, light=0.8)
        if fk > 0:
            img = _flip_page(img, 1 - fk, back_art("sky"))
        if fk >= 1:
            img = fold(img, sprite("calendar", "JAN|1"), 0.5 * W, 0.74 * H, pop(t, 1.45, 0.4), 0.9)
        z, fx, fy = lerp(1.04, 1.1, ease(k)), 0.5, lerp(0.46, 0.5, k)
    elif shot == "s13":                     # the calendar's months tear away: you don't need January
        img = base("sky", back_art=back_art("sky"))
        img = fold(img, sprite("sun"), 0.78 * W, 0.30 * H, 1.0, 0.8, shadow=0.0)
        months = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL"]
        n = len(months)
        per = (d - 0.8) / n
        i = int(np.clip(t / per, 0, n - 1))
        img = fold(img, sprite("calendar", months[min(n - 1, i + 1)] + "|1"), 0.5 * W, 0.76 * H, 1.0, 1.1)
        lk = np.clip((t - i * per) / per, 0, 1)
        if t < n * per:
            # the torn page flies up and away, turning
            spr = sprite("calendar", months[i] + "|1")
            hh, ww = spr.shape[:2]
            s = cv2.resize(spr, (int(ww * 1.1), int(hh * 1.1)))
            ang = lk * 35 * (1 if i % 2 else -1)
            M = cv2.getRotationMatrix2D((s.shape[1] / 2, s.shape[0] / 2), ang, 1 - 0.3 * lk)
            s = cv2.warpAffine(s, M, (s.shape[1], s.shape[0]))
            x0 = int(0.5 * W - s.shape[1] / 2 + lk * 380 * (1 if i % 2 else -1))
            y0 = int(0.76 * H - s.shape[0] - lk * 900)
            img = _blit(img, s[..., :3], s[..., 3] / 255 * (1 - lk ** 3), x0, y0)
        z, fx, fy = lerp(1.08, 1.0, ease(k)), 0.5, 0.52
    elif shot == "s14":                     # a row of Monday calendars pops up; pull back to the open book
        img = base("sky", back_art=back_art("sky"))
        img = fold(img, sprite("sun"), 0.78 * W, 0.30 * H, 1.0, 0.8, shadow=0.0)
        img = fold(img, sprite("cloud"), 0.30 * W + t * 14, 0.24 * H, 1.0, 0.8, shadow=0.25)
        img = fold(img, sprite("tree", "teal"), 0.14 * W, 0.62 * H, 1.0, 0.7)
        img = fold(img, sprite("tree", "mustard"), 0.88 * W, 0.60 * H, 1.0, 0.55)
        for j, x in enumerate((0.31, 0.48, 0.65, 0.81)):
            img = fold(img, sprite("calendar", "MON|" + str(4 + 7 * j)), x * W, 0.70 * H + (j % 2) * 30,
                       pop(t, 0.15 + j * 0.35, 0.4), 0.5)
        img = fold(img, sprite("calendar", "JAN|1"), 0.56 * W, 0.50 * H, pop(t, 1.9, 0.5), 0.55)
        z, fx, fy = lerp(1.2, 1.0, ease(k)), 0.5, lerp(0.56, 0.52, ease(k))
    else:
        raise KeyError(shot)
    img = img + _tooth() * 0.9
    return _finish(img, z, fx * W / W, fy)


SHOTS = {"s00": 0, "s04": 4, "s05": 5, "s13": 13, "s14": 14}
