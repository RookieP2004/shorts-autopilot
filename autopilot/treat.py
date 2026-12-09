"""Whole-scene art-style treatments (owner, 2026-12-09: "use your hive brain... specific styles for specific things,
uniqueness and variety, feel new and active, not the same laggy one").

A scene can be finished in another art style while staying our world: Ved, the townspeople, the Blender sets and the
props are all still there, only the picture is printed, filmed or scanned differently. The treatment is applied to the
scene before transitions, so a `morph`/`luma` transition blends one art style into the next (the "live style change"
rule). Captions are drawn after it and stay clean.

job.json, per scene:  "treat": "newsreel"   or   "treat": {"type": "riso", "amount": 0.9, "ink": ["#ff48b0", "#0078bf"]}

Techniques learned from Lemo-Opuscar's style library (MIT code; their written guides are not copied); every filter
below is our own numpy/PIL code. `STYLES` says what each one is for (also used by autopilot/stylemap.py).
"""
import numpy as np
from PIL import Image, ImageFilter

STYLES = {
    "newsreel":   "1920s newsreel: sepia, grain, flicker, scratches, gate jitter. History, eras, 'back in 1923...'",
    "silent":     "silent-film black and white with heavy dust: a comic beat, a period joke, an old invention",
    "dither":     "1-bit dither in two inks: old computers, signals, space probes, a 'how it looked on screen' moment",
    "riso":       "risograph print, 2 inks slightly off-register: one big idea, a zine-like aside, a culture moment",
    "halftone":   "pop-art Ben-Day dots and bold colour: everyday objects, products, a punchline about stuff",
    "thermal":    "thermal camera: heat, energy, bodies, animals at night, 'where the heat goes'",
    "xray":       "security X-ray: what is inside, hidden contents, smuggling, body internals",
    "crt":        "CRT screen with scanlines: tech, hacking, early internet, a 'meanwhile on the screen'",
    "vhs":        "found-footage VHS: mystery, creepy places, 'nobody knows why', unexplained events",
    "tiltshift":  "tilt-shift miniature: cities, crowds, traffic, systems seen from above, scale",
    "woodcut":    "woodcut / engraving in two tones: folk tales, legends, old science plates, morals",
    "pixel":      "16-bit pixel art: games, nostalgia, 'if life were a game', levels and stats",
    "watercolor": "watercolour wash on paper: nature, travel, calm wonder, a gentle ending",
    "blueprint":  "blueprint lines on blue: how a thing is built, engineering, plans",
    "nightvision": "night-vision green: surveillance, the dark files, wildlife at night, raids",
    "toon":       "flat cel shading with bold outlines: comedy beats, exaggerated reactions, cartoon logic",
}

_PAPER = {}


def _arr(img):
    return np.asarray(img.convert("RGB"), dtype=np.float32) / 255.0


def _img(a, alpha=None):
    out = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8), "RGB").convert("RGBA")
    if alpha is not None:
        out.putalpha(alpha)
    return out


def _lum(a):
    return a[..., 0] * 0.299 + a[..., 1] * 0.587 + a[..., 2] * 0.114


def _rng(seed):
    return np.random.default_rng(seed & 0xFFFFFFFF)


def _hex(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255.0


def _paper(w, h, tone=(0.95, 0.92, 0.85), seed=3):
    key = (w, h, tone, seed)
    if key not in _PAPER:
        r = _rng(seed)
        n = r.standard_normal((h // 4 + 1, w // 4 + 1)).astype(np.float32)
        n = np.asarray(Image.fromarray(((n * 0.5 + 0.5).clip(0, 1) * 255).astype(np.uint8)).resize((w, h), Image.BILINEAR),
                       np.float32) / 255.0
        fine = r.random((h, w)).astype(np.float32)
        p = np.ones((h, w, 3), np.float32) * np.array(tone, np.float32)
        p *= (0.94 + 0.06 * n)[..., None] * (0.97 + 0.03 * fine)[..., None]
        _PAPER[key] = p
    return _PAPER[key]


def _edges(a, k=1.0):
    g = _lum(a)
    gx = np.abs(np.diff(g, axis=1, append=g[:, -1:]))
    gy = np.abs(np.diff(g, axis=0, append=g[-1:, :]))
    return np.clip((gx + gy) * 6.0 * k, 0, 1)


def _vignette(h, w, k=0.45):
    y, x = np.ogrid[:h, :w]
    d = ((x - w / 2) / (w / 2)) ** 2 + ((y - h / 2) / (h / 2)) ** 2
    return (1 - k * np.clip(d, 0, 1.6) / 1.6)[..., None]


def _grain(h, w, seed, amt):
    return _rng(seed).standard_normal((h, w, 1)).astype(np.float32) * amt


def _bayer(n=8):
    m = np.array([[0]])
    while m.shape[0] < n:
        m = np.block([[4 * m, 4 * m + 2], [4 * m + 3, 4 * m + 1]])
    return (m + 0.5) / m.size


def newsreel(a, f, o):
    h, w, _ = a.shape
    g = _lum(a)
    g = np.clip((g - 0.5) * 1.25 + 0.5, 0, 1)
    sep = np.stack([g * 1.06, g * 0.94, g * 0.76], -1) * (0.93 + 0.07 * np.sin(f * 2.1) * np.sin(f * 0.7))
    r = _rng(f * 7 + 1)
    for _ in range(r.integers(1, 4)):                    # vertical scratches that move
        x = int(r.integers(0, w)); sep[:, max(0, x - 1):x + 1] *= 1.18 if r.random() < 0.5 else 0.6
    for _ in range(int(r.integers(4, 14))):              # dust
        x, y, s = int(r.integers(0, w)), int(r.integers(0, h)), int(r.integers(2, 6))
        sep[max(0, y - s):y + s, max(0, x - s):x + s] *= 0.25
    sep = sep + _grain(h, w, f, 0.06)
    sep *= _vignette(h, w, 0.6)
    dy = int(r.integers(-3, 4)) if r.random() < 0.3 else 0  # gate weave
    return np.roll(sep, dy, axis=0)


def silent(a, f, o):
    g = _lum(a)
    g = np.clip((g - 0.5) * 1.5 + 0.52, 0, 1)
    out = newsreel(np.stack([g, g, g], -1), f, o)
    m = out.mean(-1, keepdims=True)
    return np.concatenate([m, m, m], -1)


def dither(a, f, o):
    h, w, _ = a.shape
    ink, paper = _hex(o.get("ink", "#10131c")), _hex(o.get("paper", "#e9e4d4"))
    s = int(o.get("cell", 3))
    small = np.asarray(Image.fromarray((_lum(a) * 255).astype(np.uint8)).resize((w // s, h // s), Image.BILINEAR),
                       np.float32) / 255.0
    b = _bayer(8)
    th = np.tile(b, (small.shape[0] // 8 + 1, small.shape[1] // 8 + 1))[:small.shape[0], :small.shape[1]]
    bit = (small > th).astype(np.float32)
    bit = np.asarray(Image.fromarray((bit * 255).astype(np.uint8)).resize((w, h), Image.NEAREST), np.float32) / 255.0
    return paper * bit[..., None] + ink * (1 - bit[..., None])


def _halftone_layer(v, cell, angle, h, w):
    yy, xx = np.mgrid[:h, :w].astype(np.float32)
    c, s = np.cos(angle), np.sin(angle)
    u, q = (xx * c + yy * s) / cell, (-xx * s + yy * c) / cell
    du, dq = u - np.floor(u) - 0.5, q - np.floor(q) - 0.5
    d = np.sqrt(du * du + dq * dq)
    return (d < np.sqrt(np.clip(v, 0, 1)) * 0.62).astype(np.float32)


def riso(a, f, o):
    h, w, _ = a.shape
    inks = [_hex(c) for c in o.get("ink", ["#ff48b0", "#0078bf", "#ffe800"])]
    paper = _paper(w, h, (0.96, 0.94, 0.88))
    g = 1 - _lum(a)
    warm = np.clip(a[..., 0] - a[..., 2] + 0.2, 0, 1)
    layers = [np.clip(g * 0.9 + warm * 0.3, 0, 1), np.clip(g * 1.1 - warm * 0.3, 0, 1), np.clip(warm * 0.8, 0, 1)]
    out = paper.copy()
    r = _rng(f // 6 + 11)
    for i, (ink, v) in enumerate(zip(inks, layers)):
        dot = _halftone_layer(v, 7.0, [0.26, 1.31, 0.79][i % 3], h, w)
        dx, dy = int(r.integers(-4, 5)), int(r.integers(-4, 5))
        dot = np.roll(np.roll(dot, dx, 1), dy, 0)
        out = out * (1 - dot[..., None] * (1 - ink) * 0.92)
    return out


def _boost(a, k):
    """Saturate colourful areas only: near-grey walls and skies stay clean (no rainbow bands after posterizing)."""
    m = a.mean(-1, keepdims=True)
    c = (a.max(-1, keepdims=True) - a.min(-1, keepdims=True))
    gain = 1 + (k - 1) * np.clip((c - 0.06) * 6, 0, 1)
    out = np.clip(m + (a - m) * gain, 0, 1)
    return np.where(c < 0.06, m, out)


def halftone(a, f, o):
    h, w, _ = a.shape
    sat = _boost(a, 1.8)
    q = np.round(sat * 3) / 3
    dots = _halftone_layer(1 - _lum(a), 9.0, 0.785, h, w)
    out = q * (1 - 0.35 * dots[..., None])
    e = _edges(a, 1.3)
    return out * (1 - e[..., None] * 0.95)


def thermal(a, f, o):
    heat = np.clip(0.55 * _lum(a) + 0.75 * (a[..., 0] - a[..., 2]) + 0.15 * (_lum(a) < 0.95), 0, 1)   # warm things hot, sky cold
    g = np.asarray(Image.fromarray((heat * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3)), np.float32) / 255
    g = np.clip(g + _grain(*g.shape, f, 0.015)[..., 0], 0, 1)
    stops = np.array([[0.02, 0.0, 0.08], [0.25, 0.0, 0.45], [0.75, 0.05, 0.45], [1.0, 0.45, 0.0], [1.0, 0.85, 0.1],
                      [1.0, 1.0, 0.9]], np.float32)
    x = g * (len(stops) - 1)
    i = np.clip(x.astype(int), 0, len(stops) - 2)
    t = (x - i)[..., None]
    return stops[i] * (1 - t) + stops[i + 1] * t


def xray(a, f, o):
    g = 1 - _lum(a)
    e = _edges(a, 1.6)
    v = np.clip(g * 0.65 + e * 0.9, 0, 1)
    out = np.stack([v * 0.35, v * 0.85, v * 1.0], -1) + np.array([0.0, 0.03, 0.07], np.float32)
    h, w = g.shape
    return out + _grain(h, w, f, 0.025)


def crt(a, f, o):
    h, w, _ = a.shape
    tint = _hex(o.get("tint", "#7dffb0")) if o.get("mono", True) else None
    out = a.copy()
    if tint is not None:
        out = _lum(a)[..., None] * tint * 1.15
    lines = (0.72 + 0.28 * (np.arange(h) % 4 < 2)).astype(np.float32)[:, None, None]
    out = out * lines
    glow = np.asarray(_img(out).filter(ImageFilter.GaussianBlur(6)).convert("RGB"), np.float32) / 255
    out = np.clip(out + glow * 0.35, 0, 1) * _vignette(h, w, 0.55) * (0.96 + 0.04 * np.sin(f * 1.7))
    return out


def vhs(a, f, o):
    h, w, _ = a.shape
    out = a.copy()
    out[..., 0] = np.roll(a[..., 0], 6, 1)
    out[..., 2] = np.roll(a[..., 2], -5, 1)
    m = out.mean(-1, keepdims=True)
    out = np.clip(m + (out - m) * 0.75, 0, 1) * 0.92 + 0.04
    r = _rng(f + 5)
    y0 = int((f * 23) % h)
    band = slice(y0, min(h, y0 + int(r.integers(10, 40))))
    out[band] = np.roll(out[band], int(r.integers(-30, 30)), 1) * 1.1
    out += _grain(h, w, f, 0.04)
    return np.asarray(_img(out).filter(ImageFilter.GaussianBlur(1.1)).convert("RGB"), np.float32) / 255


def tiltshift(a, f, o):
    h, w, _ = a.shape
    blur = np.asarray(_img(a).filter(ImageFilter.GaussianBlur(14)).convert("RGB"), np.float32) / 255
    c = float(o.get("focus", 0.55))
    y = np.linspace(0, 1, h)[:, None, None]
    k = np.clip((np.abs(y - c) - 0.12) / 0.25, 0, 1)
    out = a * (1 - k) + blur * k
    m = out.mean(-1, keepdims=True)
    return np.clip(np.clip(m + (out - m) * 1.45, 0, 1) * 1.04 - 0.02, 0, 1)


def woodcut(a, f, o):
    h, w, _ = a.shape
    ink, paper = _hex(o.get("ink", "#1a1410")), _paper(w, h, (0.93, 0.89, 0.8))
    g = _lum(a)
    lo, hi = np.percentile(g, 4), np.percentile(g, 97)          # dark rooms keep their detail
    g = np.clip((g - lo) / max(hi - lo, 1e-3), 0, 1)
    yy = np.arange(h)[:, None].astype(np.float32)
    hatch = (np.sin(yy * 0.9 + g * 9) * 0.5 + 0.5)
    dark = (g < 0.33) | ((g < 0.62) & (hatch > g * 1.4))
    e = _edges(a, 1.8) > 0.35
    m = (dark | e).astype(np.float32)[..., None]
    return paper * (1 - m) + ink * m


def pixel(a, f, o):
    h, w, _ = a.shape
    s = int(o.get("block", max(6, w // 90)))
    small = _img(a).convert("RGB").resize((w // s, h // s), Image.BILINEAR)
    small = small.quantize(colors=int(o.get("colors", 28)), method=Image.Quantize.MEDIANCUT).convert("RGB")
    return np.asarray(small.resize((w, h), Image.NEAREST), np.float32) / 255


def watercolor(a, f, o):
    h, w, _ = a.shape
    k = max(2, w // 360)                                   # paint at a lower resolution so strokes read at any size
    sm = _img(a).convert("RGB").resize((w // k, h // k), Image.BILINEAR).filter(ImageFilter.MedianFilter(7))
    sm = sm.filter(ImageFilter.ModeFilter(5)).resize((w, h), Image.BICUBIC).filter(ImageFilter.GaussianBlur(1.5))
    s = np.asarray(sm, np.float32) / 255
    m = s.mean(-1, keepdims=True)
    s = np.clip(m + (s - m) * 1.5, 0, 1)
    s = np.round(s * 6) / 6 * 0.55 + s * 0.45
    e = _edges(s, 1.1)
    bloom = np.asarray(_img(s).filter(ImageFilter.GaussianBlur(5)).convert("RGB"), np.float32) / 255   # pigment bleed
    paper = _paper(w, h, (0.97, 0.95, 0.9), 7)
    out = paper * (0.12 + 0.88 * (0.7 * s + 0.3 * bloom)) * (1 - e[..., None] * 0.55)
    return np.clip(out, 0, 1)


def blueprint(a, f, o):
    h, w, _ = a.shape
    base = np.array([0.05, 0.22, 0.47], np.float32)
    yy, xx = np.mgrid[:h, :w]
    grid = (((xx % 54) == 0) | ((yy % 54) == 0)).astype(np.float32) * 0.18
    e = _edges(a, 1.4)
    line = np.clip(e * 1.4 + grid, 0, 1)[..., None]
    return base * (1 - line) + np.array([0.86, 0.94, 1.0], np.float32) * line


def nightvision(a, f, o):
    h, w, _ = a.shape
    g = np.clip(_lum(a) * 1.6 + 0.05, 0, 1)
    out = g[..., None] * np.array([0.35, 1.0, 0.45], np.float32)
    out = out + _grain(h, w, f, 0.07) * np.array([0.3, 1.0, 0.4], np.float32)
    return out * _vignette(h, w, 0.8)


def toon(a, f, o):
    s = np.asarray(_img(a).convert("RGB").filter(ImageFilter.MedianFilter(5)), np.float32) / 255
    q = np.round(_boost(s, 1.35) * 4) / 4
    e = (_edges(s, 1.5) > 0.3).astype(np.float32)[..., None]
    return q * (1 - e) + np.array([0.08, 0.07, 0.1], np.float32) * e


FN = {"newsreel": newsreel, "silent": silent, "dither": dither, "riso": riso, "halftone": halftone, "thermal": thermal,
      "xray": xray, "crt": crt, "vhs": vhs, "tiltshift": tiltshift, "woodcut": woodcut, "pixel": pixel,
      "watercolor": watercolor, "blueprint": blueprint, "nightvision": nightvision, "toon": toon}
assert set(FN) == set(STYLES)


def spec(scene):
    t = scene.get("treat")
    if not t:
        return None
    return {"type": t} if isinstance(t, str) else dict(t)


def apply(img, scene, frame_no):
    """Finish a scene frame (RGBA) in the scene's art style. Returns the image unchanged when the scene has none."""
    o = spec(scene)
    if not o:
        return img
    fn = FN.get(o["type"])
    if fn is None:
        raise ValueError(f"unknown treat {o['type']!r}; known: {sorted(FN)}")
    a = _arr(img)
    out = fn(a, int(frame_no), o)
    amt = float(o.get("amount", 1.0))
    if amt < 1:
        out = a * (1 - amt) + out * amt
    return _img(out, img.getchannel("A") if img.mode == "RGBA" else None)
