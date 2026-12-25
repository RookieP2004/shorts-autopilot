"""Illustrated-2D kit for the 1859 Short: painted layers, real light on flat vector art, film finish.

Everything is drawn in code: SVG layers rasterised with rsvg-convert, light and texture done with OpenCV on uint8/float
images. Frames are 1080x1920.
"""
import os, subprocess, tempfile, hashlib
import numpy as np, cv2

W, H = 1080, 1920
VED = os.path.join(os.path.dirname(__file__), '..', '..', '..', 'characters', 'ved')
_CACHE = '/tmp/ill_cache'; os.makedirs(_CACHE, exist_ok=True)


def svg(src, w=W, h=H):
    """Rasterise an SVG string (or a file path) to an RGBA float image 0..1, cached."""
    data = open(src).read() if os.path.exists(str(src)) and len(str(src)) < 400 else src
    key = hashlib.md5((data + f'{w}x{h}').encode()).hexdigest()
    out = os.path.join(_CACHE, key + '.png')
    if not os.path.exists(out):
        with tempfile.NamedTemporaryFile('w', suffix='.svg', delete=False) as f:
            f.write(data)
        subprocess.run(['rsvg-convert', '-w', str(w), '-h', str(h), f.name, '-o', out], check=True)
        os.unlink(f.name)
    im = cv2.imread(out, cv2.IMREAD_UNCHANGED)
    if im.shape[2] == 3:
        im = np.dstack([im, np.full(im.shape[:2], 255, np.uint8)])
    return cv2.cvtColor(im, cv2.COLOR_BGRA2RGBA).astype(np.float32) / 255.0


def ved(pose='serious', height=2000, svg_text=None):
    """Ved's approved vector drawing at a pixel height (viewBox 600x1500)."""
    src = svg_text or open(os.path.join(VED, pose + '.svg')).read()
    return svg(src, int(height * 0.4), int(height))


def noise(h, w, scale, seed=0, octaves=4):
    """Smooth value noise 0..1 (resized random grids)."""
    r = np.random.default_rng(seed); acc = np.zeros((h, w), np.float32); amp = 1.0; tot = 0
    for o in range(octaves):
        s = max(2, int(scale * 2 ** o))
        g = r.random((max(2, h * s // max(h, w) + 2), s + 2)).astype(np.float32)
        acc += amp * cv2.resize(g, (w, h), interpolation=cv2.INTER_CUBIC); tot += amp; amp *= 0.5
    acc /= tot
    return np.clip((acc - acc.min()) / (np.ptp(acc) + 1e-6), 0, 1)


def over(dst, src, x=0, y=0, opacity=1.0):
    """Alpha-composite RGBA src onto RGB dst (float) at x, y (clipped)."""
    h, w = src.shape[:2]; H_, W_ = dst.shape[:2]
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W_, x + w), min(H_, y + h)
    if x0 >= x1 or y0 >= y1:
        return dst
    s = src[y0 - y:y1 - y, x0 - x:x1 - x]; a = s[..., 3:4] * opacity
    dst[y0:y1, x0:x1] = dst[y0:y1, x0:x1] * (1 - a) + s[..., :3] * a
    return dst


def add(dst, light):
    dst += light; return dst


def glow(color, r, w=W, h=H, cx=0, cy=0, power=2.0):
    """Radial light falloff, RGB float, centred at cx, cy with radius r."""
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / r
    f = np.clip(1 - d, 0, 1) ** power
    return f[..., None] * np.array(color, np.float32)[None, None]


def light_figure(fig, key_dir=(-1, 0.3), key=(1.0, 0.7, 0.45), key_amt=0.35, ambient=(0.55, 0.5, 0.62),
                 rim_dir=(1, -0.6), rim=(1.0, 0.35, 0.65), rim_amt=0.9, rim_w=9, shade_side=0.35):
    """Put flat vector art into a scene's light: ambient tint, a directional key gradient across the body,
    and a rim light on the edges that face the rim source."""
    rgb, a = fig[..., :3].copy(), fig[..., 3]
    h, w = a.shape
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    kd = np.array(key_dir, np.float32); kd /= np.linalg.norm(kd)
    g = ((xx / w - 0.5) * kd[0] + (yy / h - 0.5) * kd[1])          # -0.5..0.5, + toward the key
    g = np.clip(0.5 + g * 1.6, 0, 1)
    shade = (1 - shade_side) + shade_side * g
    rgb = rgb * np.array(ambient, np.float32) * shade[..., None]
    rgb += (g ** 2)[..., None] * np.array(key, np.float32) * key_amt * rgb.mean(axis=2, keepdims=True)
    # rim: edge band, shifted toward the rim direction
    a8 = (a * 255).astype(np.uint8)
    rd = np.array(rim_dir, np.float32); rd /= np.linalg.norm(rd)
    M = np.float32([[1, 0, -rd[0] * rim_w], [0, 1, -rd[1] * rim_w]])
    shifted = cv2.warpAffine(a8, M, (w, h)).astype(np.float32) / 255
    band = np.clip(a - shifted, 0, 1)
    band = cv2.GaussianBlur(band, (0, 0), rim_w * 0.35)
    rgb += band[..., None] * np.array(rim, np.float32) * rim_amt
    out = np.dstack([np.clip(rgb, 0, 4), a])
    return out


def bloom(img, thresh=0.75, amt=0.8, radius=40):
    small = cv2.resize(img, (img.shape[1] // 4, img.shape[0] // 4), interpolation=cv2.INTER_AREA)
    hi = np.clip(small - thresh, 0, None)
    b = cv2.GaussianBlur(hi, (0, 0), radius / 4) + cv2.GaussianBlur(hi, (0, 0), radius / 1.5) * 0.6
    return img + cv2.resize(b, (img.shape[1], img.shape[0]), interpolation=cv2.INTER_LINEAR) * amt


def finish(img, seed=0, grain=0.035, vignette=0.45, lift=(0.02, 0.025, 0.05), warm=(1.04, 1.0, 0.95), contrast=1.08):
    """Film finish: filmic tone curve, grade (lifted cool shadows, warm highlights), vignette, grain."""
    x = np.clip(img, 0, None)
    x = x / (1 + x * 0.35) * 1.35                                   # soft shoulder for highlights
    lum = x.mean(axis=2, keepdims=True)
    x = x * np.array(warm, np.float32) + (1 - np.clip(lum * 2, 0, 1)) * np.array(lift, np.float32)
    x = (x - 0.5) * contrast + 0.5
    h, w = x.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.sqrt(((xx - w / 2) / (w * 0.75)) ** 2 + ((yy - h / 2) / (h * 0.7)) ** 2)
    x *= (1 - vignette * np.clip(d - 0.35, 0, 1) ** 1.5)[..., None]
    r = np.random.default_rng(seed)
    g = r.normal(0, 1, (h // 2, w // 2)).astype(np.float32)
    g = cv2.resize(g, (w, h), interpolation=cv2.INTER_LINEAR)
    x += g[..., None] * grain
    return (np.clip(x, 0, 1) * 255).astype(np.uint8)


def save(img8, path):
    cv2.imwrite(path, cv2.cvtColor(img8, cv2.COLOR_RGB2BGR))
