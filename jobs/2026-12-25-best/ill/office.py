"""The 1859 telegraph office at night, painted in layers. frame(t, ...) returns one finished 1080x1920 frame."""
import numpy as np, cv2
from kit import W, H, svg, ved, noise, over, glow, light_figure, bloom, finish

# ---------- the aurora seen through the window (procedural curtains) ----------
def aurora(w, h, t, seed=3):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    u, v = xx / w, yy / h
    n1 = noise(64, 256, 6, seed)
    sway = cv2.resize(n1, (w, h))
    x = u * 3.0 + 0.25 * np.sin(v * 4 + t * 0.7) + sway * 0.8 + t * 0.05
    streak = 0.5 + 0.5 * np.sin(x * 9.0 + np.sin(x * 2.3) * 2)
    streak = streak ** 3
    band = np.clip(1 - np.abs(v - (0.55 + 0.12 * np.sin(u * 5 + t * 0.4))) * 2.0, 0, 1) ** 1.3
    curtain = streak * band
    green = np.array([0.25, 1.0, 0.55], np.float32); magenta = np.array([1.0, 0.18, 0.45], np.float32)
    mix = np.clip((v - 0.25) * 1.6, 0, 1)[..., None]                    # red-magenta on top, green below
    col = magenta * (1 - mix) + green * mix
    sky = np.dstack([0.05 + 0.25 * (1 - v) ** 2, 0.015 + 0.02 * v, 0.06 + 0.05 * v])
    stars = (np.random.default_rng(seed).random((h, w)) > 0.9985).astype(np.float32)
    stars = cv2.GaussianBlur(stars, (0, 0), 0.8) * 6
    return sky + curtain[..., None] * col * 1.6 + stars[..., None] * (1 - band[..., None]) * 0.6


WALL = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs>
 <linearGradient id="plank" x1="0" y1="0" x2="1" y2="0">
  <stop offset="0" stop-color="#3a2216"/><stop offset="0.5" stop-color="#4a2c1c"/><stop offset="1" stop-color="#341e13"/></linearGradient>
 <linearGradient id="wainscot" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2a1810"/><stop offset="1" stop-color="#1a0e08"/></linearGradient>
</defs>
<rect width="{W}" height="{H}" fill="#2c1a10"/>
{''.join(f'<rect x="{x}" y="0" width="118" height="{H}" fill="url(#plank)"/><rect x="{x+116}" y="0" width="4" height="{H}" fill="#140a05" opacity="0.8"/>' for x in range(-20, W, 120))}
<rect x="0" y="1180" width="{W}" height="16" fill="#5a3a24"/><rect x="0" y="1196" width="{W}" height="{H-1196}" fill="url(#wainscot)"/>
<!-- pigeonhole rack, left -->
<g transform="translate(40,560)">
 <rect width="300" height="360" rx="4" fill="#1e120a"/>
 {''.join(f'<rect x="{12+i*96}" y="{12+k*86}" width="84" height="74" fill="#120a05"/><rect x="{18+i*96}" y="{56+k*86}" width="70" height="26" fill="#d8c8a4" opacity="{0.85 if (i+k)%2==0 else 0}"/>' for i in range(3) for k in range(4))}
</g>
<!-- wall clock -->
<g transform="translate(250,300)"><circle r="92" fill="#6a4a20"/><circle r="80" fill="#efe4c8"/>
 {''.join(f'<rect x="-3" y="-74" width="6" height="14" fill="#2a1a0a" transform="rotate({k*30})"/>' for k in range(12))}
 <rect x="-5" y="-50" width="10" height="54" rx="4" fill="#1a1008" transform="rotate(-62)"/>
 <rect x="-3.5" y="-70" width="7" height="74" rx="3" fill="#1a1008" transform="rotate(2)"/><circle r="8" fill="#1a1008"/></g>
</svg>'''

WINDOW_FRAME = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<g fill="#1c1009">
 <rect x="600" y="150" width="440" height="34"/><rect x="600" y="930" width="440" height="40"/>
 <rect x="600" y="150" width="34" height="820"/><rect x="1006" y="150" width="34" height="820"/>
 <rect x="806" y="150" width="22" height="820"/><rect x="600" y="540" width="440" height="20"/>
</g>
<rect x="585" y="965" width="470" height="26" fill="#4a2e1c"/>
</svg>'''

DESK = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs>
 <linearGradient id="top" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4a2a16"/><stop offset="1" stop-color="#6a3c1e"/></linearGradient>
 <linearGradient id="front" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2a160a"/><stop offset="1" stop-color="#0e0603"/></linearGradient>
 <linearGradient id="brass" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffe09a"/><stop offset="0.45" stop-color="#c8902e"/><stop offset="1" stop-color="#6a4410"/></linearGradient>
 <linearGradient id="glass" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#5a7a74" stop-opacity="0.45"/><stop offset="0.25" stop-color="#c8e8e0" stop-opacity="0.5"/><stop offset="0.5" stop-color="#6a9a94" stop-opacity="0.4"/><stop offset="1" stop-color="#3a6a64" stop-opacity="0.6"/></linearGradient>
 <linearGradient id="acid" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4a8a6a"/><stop offset="1" stop-color="#1a4a3a"/></linearGradient>
 <linearGradient id="base" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8a5a30"/><stop offset="1" stop-color="#4a2a12"/></linearGradient>
</defs>
<path d="M0,1340 L{W},1300 L{W},1520 L0,1580 Z" fill="url(#top)"/>
<path d="M0,1580 L{W},1520 L{W},{H} L0,{H} Z" fill="url(#front)"/>
<path d="M0,1580 L{W},1520" stroke="#a06a3a" stroke-width="5" opacity="0.7"/>
<!-- battery jars on the desk, left back -->
{''.join(f"""<g transform="translate({60+i*92},1200)"><rect x="0" y="50" width="76" height="110" rx="8" fill="url(#acid)" opacity="0.85"/>
 <rect x="0" y="0" width="76" height="160" rx="10" fill="url(#glass)"/><rect x="10" y="-22" width="18" height="40" fill="#3a3a3e"/><rect x="48" y="-22" width="18" height="40" fill="#b8742e"/>
 <rect x="6" y="10" width="8" height="130" rx="4" fill="#ffffff" opacity="0.35"/></g>""" for i in range(3))}
<!-- the sounder, right back -->
<g transform="translate(760,1220)"><rect x="0" y="80" width="230" height="44" rx="6" fill="url(#base)"/>
 <rect x="30" y="20" width="56" height="64" rx="10" fill="#2a1a10"/><rect x="120" y="20" width="56" height="64" rx="10" fill="#2a1a10"/>
 <rect x="20" y="6" width="190" height="16" rx="5" fill="url(#brass)"/></g>
<!-- the telegraph key, foreground centre -->
<g transform="translate(330,1450)">
 <ellipse cx="200" cy="168" rx="250" ry="30" fill="#000" opacity="0.35"/>
 <rect x="-20" y="110" width="440" height="56" rx="10" fill="url(#base)"/>
 <rect x="-20" y="110" width="440" height="10" rx="5" fill="#b07a44" opacity="0.8"/>
 <rect x="20" y="60" width="44" height="58" rx="6" fill="url(#brass)"/>
 <rect x="300" y="78" width="36" height="40" rx="5" fill="url(#brass)"/>
 <g id="lever"><rect x="0" y="38" width="360" height="26" rx="12" fill="url(#brass)"/>
  <ellipse cx="340" cy="34" rx="64" ry="26" fill="#140c08"/><ellipse cx="340" cy="26" rx="60" ry="22" fill="#2e1e14"/><ellipse cx="330" cy="20" rx="30" ry="8" fill="#5a4030" opacity="0.7"/></g>
</g>
<!-- the oil lamp, left -->
<g transform="translate(120,1210)">
 <ellipse cx="60" cy="250" rx="80" ry="16" fill="#000" opacity="0.4"/>
 <path d="M10,250 C10,200 110,200 110,250 Z" fill="url(#brass)"/>
 <rect x="48" y="150" width="24" height="60" fill="url(#brass)"/>
</g>
<!-- wires -->
<path d="M106,1180 C180,1260 300,1300 360,1520" stroke="#1a100a" stroke-width="6" fill="none"/>
<path d="M650,1530 C720,1420 760,1200 820,1000" stroke="#1a100a" stroke-width="6" fill="none"/>
<!-- paper tape -->
<path d="M800,1350 C700,1380 620,1400 520,1385 C470,1378 440,1395 420,1420" stroke="#ece0c4" stroke-width="22" fill="none" opacity="0.95"/>
</svg>'''

LAMP_GLASS = (180, 1340)        # flame position, used for light
KEY_CONTACT = (670, 1500)       # where the spark jumps


def wood_texture(h, w, seed):
    n = noise(h // 4, w // 4, 3, seed)
    n = cv2.resize(n, (w, h))
    grain = 0.5 + 0.5 * np.sin((np.mgrid[0:h, 0:w][0] * 0.02 + n * 14))
    return 0.85 + 0.25 * grain[..., None]


_static = {}

def _layers():
    if _static:
        return _static
    wall = svg(WALL)[..., :3]
    wall *= wood_texture(H, W, 1)
    _static['wall'] = wall
    _static['frame'] = svg(WINDOW_FRAME)
    desk = svg(DESK)
    desk[..., :3] *= wood_texture(H, W, 4)
    _static['desk'] = desk
    return _static


def frame(t, pose='surprised', ved_y=330, ved_x=150, ved_h=2600, spark=1.0, lamp=1.0, lean=0.0, seed=0):
    L = _layers()
    img = L['wall'].copy()
    # window: aurora + its spill
    win = aurora(372, 750, t)
    img[184:934, 634:1006] = win[:, :372] if win.shape[1] >= 372 else img[184:934, 634:1006]
    spill = glow((0.55, 0.12, 0.3), 900, cx=820, cy=560, power=2.2) + glow((0.1, 0.4, 0.22), 700, cx=820, cy=860, power=2.4)
    img = img * (0.42 + spill * 0.9) + spill * 0.08
    img = over(img, L['frame'])
    # Ved, lit by the lamp (warm, low left) with the aurora as a magenta rim from the window (upper right)
    fig = ved(pose, ved_h)
    fig = light_figure(fig, key_dir=(-1, 0.5), key=(1.0, 0.62, 0.32), key_amt=0.9, ambient=(0.5, 0.42, 0.48),
                       rim_dir=(1, -0.5), rim=(1.0, 0.3, 0.6), rim_amt=1.1, rim_w=12, shade_side=0.5)
    # contact shadow of Ved on the wall (soft, offset right)
    sh = cv2.GaussianBlur(fig[..., 3], (0, 0), 30)
    shadow = np.zeros((H, W), np.float32)
    fh, fw = sh.shape; x0, y0 = ved_x + 120, ved_y + 40
    ys, xs = slice(max(0, y0), min(H, y0 + fh)), slice(max(0, x0), min(W, x0 + fw))
    shadow[ys, xs] = sh[ys.start - y0:ys.stop - y0, xs.start - x0:xs.stop - x0]
    img *= (1 - 0.55 * shadow)[..., None]
    img = over(img, fig, ved_x, ved_y)
    # desk and instruments
    img = over(img, L['desk'])
    # the lamp's flame and glass chimney, its warm light on everything
    lx, ly = LAMP_GLASS
    flick = lamp * (0.92 + 0.08 * np.sin(t * 23) * np.sin(t * 7.1))
    chimney = np.zeros((H, W, 3), np.float32)
    cv2.ellipse(chimney, (lx, ly - 10), (52, 120), 0, 0, 360, (1.0, 0.75, 0.4), -1)
    chimney = cv2.GaussianBlur(chimney, (0, 0), 10) * 0.18
    img += chimney * flick
    img += glow((1.0, 0.55, 0.22), 1000, cx=lx, cy=ly, power=2.4) * 0.3 * flick
    img += glow((1.0, 0.85, 0.5), 45, cx=lx, cy=ly, power=1.5) * 1.6 * flick
    # the spark at the key's contact: core, hot halo, and flying embers
    if spark > 0:
        sx, sy = KEY_CONTACT
        img += glow((0.75, 0.85, 1.0), 300, cx=sx, cy=sy, power=2.5) * 1.2 * spark
        img += glow((1.0, 1.0, 1.0), 40, cx=sx, cy=sy, power=1.2) * 3 * spark
        r = np.random.default_rng(int(t * 30) + 7)
        emb = np.zeros((H, W), np.float32)
        for _ in range(38):
            a = r.uniform(-np.pi, 0); d = r.uniform(30, 260) * spark
            x, y = int(sx + np.cos(a) * d), int(sy + np.sin(a) * d * 0.8)
            x2, y2 = int(x - np.cos(a) * 18), int(y - np.sin(a) * 14)
            cv2.line(emb, (x, y), (x2, y2), r.uniform(0.6, 1.0), 2, cv2.LINE_AA)
        emb = cv2.GaussianBlur(emb, (0, 0), 1.2)
        img += emb[..., None] * np.array([1.0, 0.85, 0.55], np.float32) * 2.2 * spark
    img = bloom(img, thresh=0.8, amt=0.9, radius=60)
    return finish(img, seed=seed, grain=0.016, vignette=0.6, lift=(0.015, 0.02, 0.05), warm=(1.03, 1.0, 0.96), contrast=1.1)


if __name__ == '__main__':
    import sys, kit
    kit.save(frame(1.3), sys.argv[1] if len(sys.argv) > 1 else '/tmp/ill_hook.png')
