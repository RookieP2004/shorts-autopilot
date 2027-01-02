"""Shared helpers for 2027-01-02-a's shots: everything drawn in code (numpy + OpenCV + Pillow), 1080x1920, 30 fps.
Each world module exposes frame(shot, t) -> RGB uint8 array and SHOTS {name: (scene, extra handle)}; render_all.py
renders every shot to its scene length in ../timing.json plus a 0.5 s handle."""
import json
import math
import os
import subprocess

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
HERE = os.path.dirname(os.path.abspath(__file__))
JOB = os.path.dirname(HERE)
ROOT = os.path.dirname(os.path.dirname(JOB))
FONTS = os.path.join(ROOT, "fonts")
TIMING = json.load(open(os.path.join(JOB, "timing.json")))


def scene_frames(i, handle=0.5):
    return TIMING["scenes"][i]["frames"] + int(round(handle * FPS))


def hexc(h):
    h = h.lstrip("#")
    return np.array([int(h[k:k + 2], 16) for k in (0, 2, 4)], np.float32)


def ease(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def ease_out(x):
    x = np.clip(x, 0, 1)
    return 1 - (1 - x) ** 3


def lerp(a, b, k):
    return a + (b - a) * k


def noise(h, w, scale, seed, octaves=4):
    """fractal value noise in 0..1"""
    rng = np.random.default_rng(seed)
    out = np.zeros((h, w), np.float32)
    amp, tot = 1.0, 0.0
    s = scale
    for _ in range(octaves):
        g = rng.random((max(2, int(h / s) + 2), max(2, int(w / s) + 2))).astype(np.float32)
        out += amp * cv2.resize(g, (w, h), interpolation=cv2.INTER_CUBIC)
        tot += amp
        amp *= 0.5
        s /= 2
    return np.clip(out / tot, 0, 1)


def vgrad(h, w, stops):
    """vertical gradient: stops [(y 0..1, '#hex'), ...]"""
    ys = np.linspace(0, 1, h)
    out = np.zeros((h, 3), np.float32)
    pos = [s[0] for s in stops]
    cols = [hexc(s[1]) for s in stops]
    for c in range(3):
        out[:, c] = np.interp(ys, pos, [col[c] for col in cols])
    return np.repeat(out[:, None, :], w, axis=1)


def font(name, size):
    return ImageFont.truetype(os.path.join(FONTS, name), size)


def camera(img, zoom, fx=0.5, fy=0.5, rot=0.0):
    """zoom about the focus point (fx, fy) of img (H x W x C), output W x H; focus lands at frame centre"""
    h, w = img.shape[:2]
    cx, cy = fx * w, fy * h
    # keep the window inside the picture (no reflected borders): half the window in source pixels
    m = 1.0 + abs(math.sin(math.radians(rot))) * 0.6
    hw, hh = W / (2 * zoom) * m, H / (2 * zoom) * m
    cx = min(max(cx, hw), w - hw) if w > 2 * hw else w / 2
    cy = min(max(cy, hh), h - hh) if h > 2 * hh else h / 2
    M = cv2.getRotationMatrix2D((cx, cy), rot, zoom)
    M[0, 2] += W / 2 - cx
    M[1, 2] += H / 2 - cy
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def over(dst, src, a):
    """alpha-composite src (float or uint8 RGB) over dst with alpha a (0..1, HxW)"""
    a = a[..., None].astype(np.float32)
    return dst * (1 - a) + src.astype(np.float32) * a


def add_glow(img, x, y, r, col, strength=1.0):
    """additive soft glow (img float 0..255)"""
    h, w = img.shape[:2]
    yy, xx = np.ogrid[:h, :w]
    d2 = ((xx - x) ** 2 + (yy - y) ** 2) / float(r * r)
    g = np.exp(-d2 * 2.2) * strength
    return img + g[..., None] * hexc(col)[None, None, :]


def oil_paint(base, seed=1, sizes=(30, 18, 10, 6), mask=None, jitter=14.0):
    """Living-oil-paint strokes over a base picture: elongated strokes follow the picture's flow (perpendicular to the
    gradient), colour sampled from the base with a small value jitter; returns (rgb, alpha, height) where height is the
    impasto relief used for lighting. mask (HxW 0..1) limits where strokes start (a foreground layer)."""
    rng = np.random.default_rng(seed)
    h, w = base.shape[:2]
    b8 = np.clip(base, 0, 255).astype(np.uint8)
    lum = cv2.GaussianBlur(cv2.cvtColor(b8, cv2.COLOR_RGB2GRAY).astype(np.float32), (0, 0), 6)
    gx = cv2.Sobel(lum, cv2.CV_32F, 1, 0, ksize=5)
    gy = cv2.Sobel(lum, cv2.CV_32F, 0, 1, ksize=5)
    ang = (np.degrees(np.arctan2(gy, gx)) + 90.0)
    flat = np.hypot(gx, gy) < 2.0                       # flat areas: horizontal-ish strokes with a gentle wander
    wander = noise(h, w, 400, seed + 5, 2) * 60 - 30
    ang = np.where(flat, wander, ang)
    canvas = cv2.GaussianBlur(b8, (0, 0), 3).copy()
    alpha = np.zeros((h, w), np.uint8)
    height = np.full((h, w), 128, np.uint8)
    for s in sizes:
        step = max(3, int(s * 0.62))
        ys, xs = np.mgrid[0:h:step, 0:w:step]
        ys = (ys + rng.integers(0, step, ys.shape)).ravel()
        xs = (xs + rng.integers(0, step, xs.shape)).ravel()
        keep = (ys < h) & (xs < w)
        ys, xs = ys[keep], xs[keep]
        if mask is not None:
            keep = mask[ys, xs] > 0.5
            ys, xs = ys[keep], xs[keep]
        order = rng.permutation(len(ys))
        ys, xs = ys[order], xs[order]
        n = len(ys)
        cols = np.clip(base[ys, xs].astype(np.float32) + rng.normal(0, jitter, (n, 3)), 0, 255).astype(int)
        lns = (s * rng.uniform(1.1, 2.1, n)).astype(int)
        wds = np.maximum(2, (s * rng.uniform(0.28, 0.42, n)).astype(int))
        angs = ang[ys, xs] + rng.normal(0, 8, n)
        hvs = rng.integers(90, 200, n)
        for k in range(n):
            ctr = (int(xs[k]), int(ys[k])); ax = (int(lns[k]), int(wds[k])); a = float(angs[k])
            cv2.ellipse(canvas, ctr, ax, a, 0, 360, (int(cols[k, 0]), int(cols[k, 1]), int(cols[k, 2])), -1, cv2.LINE_AA)
            cv2.ellipse(alpha, ctr, ax, a, 0, 360, 255, -1, cv2.LINE_AA)
            cv2.ellipse(height, ctr, ax, a, 0, 360, int(hvs[k]), -1, cv2.LINE_AA)
    return canvas, alpha.astype(np.float32) / 255.0, height


def impasto(rgb, height, k=0.55):
    """light the paint relief from the upper left (a gentle emboss) plus canvas tooth"""
    hgt = cv2.GaussianBlur(height.astype(np.float32), (0, 0), 1.4)
    gx = cv2.Sobel(hgt, cv2.CV_32F, 1, 0, ksize=3)
    gy = cv2.Sobel(hgt, cv2.CV_32F, 0, 1, ksize=3)
    shade = np.clip(-(gx + gy) * 0.012 * k, -0.22, 0.22)
    out = rgb.astype(np.float32) * (1 + shade[..., None])
    return np.clip(out, 0, 255)


def canvas_tooth(h, w, seed=3, amt=10):
    n = noise(h, w, 3, seed, 2) - 0.5
    weave = (np.sin(np.arange(w)[None, :] * 1.9) + np.sin(np.arange(h)[:, None] * 1.9)) * 0.25
    return (n * 1.0 + weave * 0.4) * amt


class Writer:
    def __init__(self, path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        self.path = path
        self.tmp = path + ".part.mp4"
        self.p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                                   "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast",
                                   "-crf", "16", "-pix_fmt", "yuv420p", self.tmp], stdin=subprocess.PIPE)

    def add(self, img):
        self.p.stdin.write(np.clip(img, 0, 255).astype(np.uint8).tobytes())

    def close(self):
        self.p.stdin.close()
        if self.p.wait() != 0:
            raise RuntimeError("ffmpeg failed " + self.path)
        os.replace(self.tmp, self.path)
