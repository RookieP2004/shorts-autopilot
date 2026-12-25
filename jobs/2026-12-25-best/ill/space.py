"""The Sun throws the 1859 storm at Earth, built on the process model (autopilot/process.py), one keyword at a time.

Look: "Engraved light" (docs/keyword-ladder.md) = a Victorian copperplate science plate (swell-cut hatching that wraps
the forms) lit from inside by modern emissive light, volumetric rays and a film grade. Atlas blend: Copperplate
Engraving + #221 Swell cut engraving + #25 Solar flux filaments + #6 Orbital backlight + Ambient Cosmos Odyssey.

Stages: builder (frame + geometry), the ten rungs (06 water shader has nothing to do in space, so this shot runs
1-5,7-10), and the style stage "engraving", bundled with 04 PBR materials because each relies on the other: the
engraving's line weight follows the shading PBR produces, and PBR's glints must sit on top of the lines.

  python3 space.py            final frame        python3 space.py ladder    one tile per step
  python3 space.py 5,2,7      any order, one at a time
"""
import os, sys
import numpy as np, cv2
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
from autopilot import process
from kit import W, H, noise, bloom, finish

YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)
SUN = (250.0, 330.0, 520.0)          # cx, cy, r (the Sun fills the top-left, partly off frame)
EARTH = (780.0, 1540.0, 125.0)
v3 = lambda *a: np.array(a, np.float32)


def sphere(cx, cy, r):
    dx, dy = (XX - cx) / r, (YY - cy) / r
    d2 = dx * dx + dy * dy
    return dx, dy, np.sqrt(np.clip(1 - d2, 0, 1)), d2, (d2 < 1).astype(np.float32)


def hatch(shade, spacing=7.0, angle=0.0, curve=None, width=0.5):
    """Engraving lines whose thickness grows with shade (0 light .. 1 dark). curve: a field that bends the lines."""
    a = np.deg2rad(angle)
    u = XX * np.cos(a) + YY * np.sin(a)
    if curve is not None:
        u = u + curve
    phase = np.abs(((u / spacing) % 1.0) - 0.5) * 2
    return np.clip((shade * (1 + width) - phase) * 3.0, 0, 1)


def sun_fill(b, d2):
    core = np.clip(1 - d2, 0, 1) ** 0.5
    return v3(1.0, 0.62, 0.18) * 1.05 + v3(0.5, 0.4, 0.2) * core[..., None] * 0.45 * b.p('key', 1.0)


# ---------- builder: the flat start (a plain disc, a plain dot, black space) and the shared geometry ----------
def build_base(b):
    sx, sy, sr = SUN; ex, ey, er = EARTH
    dx, dy, z, d2, ins = sphere(sx, sy, sr)
    edx, edy, ez, ed2, eins = sphere(ex, ey, er)
    ins = cv2.GaussianBlur(ins, (0, 0), 1.2); eins = cv2.GaussianBlur(eins, (0, 0), 1.0)
    b.layers.update(dict(z=z, d2=d2, ins=ins, edx=edx, edy=edy, ez=ez, ed2=ed2, eins=eins))
    img = np.zeros((H, W, 3), np.float32)
    img += ins[..., None] * sun_fill(b, d2)
    ocean = v3(0.08, 0.22, 0.55) + ez[..., None] * v3(0.06, 0.16, 0.3)
    b.img = img * (1 - eins[..., None]) + eins[..., None] * ocean


def space_mask(b):
    return ((1 - b.layers['ins']) * (1 - b.layers['eins']))[..., None]


# ---------- the rungs ----------
def r01_noise(b):        # the limb boils: nothing is a perfect circle
    n = cv2.resize(noise(240, 135, 5, 11), (W, H)); n2 = cv2.resize(noise(480, 270, 24, 12, octaves=3), (W, H))
    disp = ((n - 0.5) * 0.025 + (n2 - 0.5) * 0.018) * b.p('r01.amount', 1.0)
    d2 = b.layers['d2']
    new = cv2.GaussianBlur((d2 < (1 + disp) ** 2).astype(np.float32), (0, 0), 1.2)
    old = b.layers['ins']
    gain, lose = np.clip(new - old, 0, 1)[..., None], np.clip(old - new, 0, 1)[..., None]
    b.img = b.img * (1 - gain) + gain * sun_fill(b, np.minimum(d2, 0.999))
    b.img = b.img * (1 - lose)
    b.layers['ins'] = new


def r02_procedural(b):   # built piece by piece: limb darkening, sunspot groups, prominence loops, Earth's land and cloud
    sx, sy, sr = SUN; ins, z, eins = b.layers['ins'], b.layers['z'], b.layers['eins']
    b.img *= np.where(ins[..., None] > 0.5, (0.55 + 0.45 * z ** 0.6)[..., None], 1)
    for (u, v, s) in [(0.25, 0.35, 34), (0.33, 0.42, 22), (0.29, 0.46, 15), (-0.2, 0.15, 26), (-0.12, 0.2, 14)]:
        cx, cy = sx + u * sr, sy + v * sr
        m = np.exp(-(((XX - cx) / s) ** 2 + ((YY - cy) / (s * 0.8)) ** 2))
        pen = np.exp(-(((XX - cx) / (s * 2.1)) ** 2 + ((YY - cy) / (s * 1.7)) ** 2))
        b.img *= (1 - 0.85 * m[..., None]) * (1 - 0.35 * pen[..., None])
    loop = np.zeros((H, W), np.float32)
    for k, (ang, size) in enumerate([(52, 150), (60, 95), (45, 70)]):
        a = np.deg2rad(ang); bx, by = sx + np.cos(a) * sr * 0.98, sy + np.sin(a) * sr * 0.98
        s_ = np.linspace(0, np.pi, 160)
        px = bx + np.cos(a) * np.sin(s_) * size + np.cos(a + np.pi / 2) * np.cos(s_) * size * 0.45
        py = by + np.sin(a) * np.sin(s_) * size + np.sin(a + np.pi / 2) * np.cos(s_) * size * 0.45
        cv2.polylines(loop, [np.stack([px, py], 1).astype(np.int32)], False, 1.0, 12 - k * 4, cv2.LINE_AA)
    b.img += cv2.GaussianBlur(loop, (0, 0), 3)[..., None] * v3(1.0, 0.35, 0.12) * 0.9
    ln = cv2.resize(noise(90, 90, 3, 9), (W, H)); land = np.clip((ln - 0.55) * 12, 0, 1) * eins
    b.layers['land'] = land
    b.img = b.img * (1 - land[..., None] * 0.85) + land[..., None] * 0.85 * (v3(0.22, 0.42, 0.18) + (ln[..., None] - 0.55) * v3(0.4, 0.2, 0.0))
    cn = cv2.resize(noise(120, 120, 7, 21), (W, H)); cloud = np.clip((cn - 0.58) * 6, 0, 1) * eins
    b.img = b.img * (1 - cloud[..., None] * 0.7) + cloud[..., None] * 0.66


def r03_instanced(b):    # thousands of granules on the Sun and stars in space, each one varied
    ins = b.layers['ins'][..., None]
    gran = cv2.resize(noise(int(H / 9), int(W / 9), 60, 31, octaves=2), (W, H))[..., None]
    b.img = b.img * (1 - ins) + b.img * ins * (0.82 + 0.32 * gran)
    r = np.random.default_rng(2); stars = np.zeros((H, W), np.float32)
    ys, xs = r.integers(0, H, 2600), r.integers(0, W, 2600); stars[ys, xs] = r.uniform(0.2, 1.0, 2600) ** 2.2
    b.img += (cv2.GaussianBlur(stars, (0, 0), 0.7) * 3)[..., None] * space_mask(b) * v3(0.85, 0.9, 1.0)


def r04_pbr(b):          # physically based response: Earth's ocean is glossy (a sun glint + fresnel), land is rough
    sx, sy, sr = SUN; ex, ey, er = EARTH
    edx, edy, ez, eins, land = b.layers['edx'], b.layers['edy'], b.layers['ez'], b.layers['eins'], b.layers.get('land', 0)
    L = np.array([sx - ex, sy - ey, 900.0], np.float32); L /= np.linalg.norm(L)
    N = np.stack([edx, edy, ez], -1)
    Hv = L + v3(0, 0, 1); Hv /= np.linalg.norm(Hv)
    ndh = np.clip((N * Hv).sum(-1), 0, 1)
    rough = 0.18 + 0.6 * land                               # ocean glossy, land rough
    spec = ndh ** (2 / rough ** 2) * (1 - land * 0.9) * eins
    fres = (1 - ez) ** 5 * eins
    b.img += spec[..., None] * v3(1.0, 0.85, 0.6) * 1.6 * b.p('r04.amount', 1.0) + fres[..., None] * v3(0.3, 0.5, 0.9) * 0.5
    b.layers['glint'] = spec


def style_engraving(b):  # the style blend's surface: swell-cut lines that wrap each sphere, thicker in shadow
    sx, sy, sr = SUN; ex, ey, er = EARTH
    ins, z, eins = b.layers['ins'], b.layers['z'], b.layers['eins']
    lum = b.img.mean(axis=2)
    shade = (np.clip(1 - z, 0, 1) ** 1.4 * 0.9 + np.clip(0.9 - lum, 0, 1) * 0.5) * ins
    lines = hatch(shade, spacing=11.0, curve=np.sqrt((XX - sx) ** 2 + (YY - sy) ** 2) - XX, width=-0.1)
    b.img = b.img * (1 - lines[..., None] * 0.45) + lines[..., None] * 0.45 * v3(0.45, 0.12, 0.02)
    esh = np.clip(1.0 - lum * 1.6, 0, 1) * eins * (1 - np.clip(b.layers.get('glint', 0) * 3, 0, 1))   # no lines across the glint
    el = hatch(esh * 0.7, spacing=6.0, curve=np.sqrt((XX - ex) ** 2 + (YY - ey) ** 2) - XX, width=-0.1)
    b.img = b.img * (1 - el[..., None] * 0.35)


def r05_shadow(b):       # Earth's night side faces away from the Sun: a hard terminator with engraved cross-hatch
    sx, sy, sr = SUN; ex, ey, er = EARTH
    edx, edy, eins = b.layers['edx'], b.layers['edy'], b.layers['eins']
    ld = np.array([sx - ex, sy - ey], np.float32); ld /= np.linalg.norm(ld)
    lit = np.clip(edx * ld[0] + edy * ld[1] + 0.25, 0, 1) * eins
    night = np.clip(1 - lit * 2.2, 0, 1) * eins
    cross = hatch(night * 0.8, spacing=5.0, angle=60, width=-0.05)
    b.img *= 1 - (night * 0.8)[..., None]
    b.img = b.img * (1 - cross[..., None] * 0.3)


def r07_volumetric(b):   # rays stream from the Sun through the plasma, toward Earth
    sx, sy, sr = SUN; ex, ey, er = EARTH
    ang = np.arctan2(YY - sy, XX - sx)
    ray_n = np.interp((ang + np.pi) / (2 * np.pi) * 359, np.arange(360), noise(1, 360, 60, 41, octaves=2)[0])
    dist = np.sqrt((XX - sx) ** 2 + (YY - sy) ** 2) / sr
    vol = (ray_n ** 3) * np.clip(1 - (dist - 1) / 2.6, 0, 1) ** 1.5 * (dist > 1)
    toward = np.clip(np.cos(ang - np.arctan2(ey - sy, ex - sx)), 0, 1) ** 2
    b.img += (vol * (0.3 + toward))[..., None] * v3(1.0, 0.6, 0.3) * 0.4 * b.p('r07.amount', 1.0)


def r08_sky(b):          # space is never flat black: an indigo field lit by the Sun's spill, the corona, Earth's air rim
    sx, sy, sr = SUN
    dist = np.sqrt((XX - sx) ** 2 + (YY - sy) ** 2) / sr
    neb = cv2.resize(noise(48, 27, 4, 77), (W, H))
    sky = v3(0.012, 0.014, 0.04) + (neb ** 2)[..., None] * v3(0.05, 0.03, 0.09)
    sky = sky * (1 + np.clip(2.4 - dist, 0, 2)[..., None] * 0.8) + np.clip(2.0 - dist, 0, 1)[..., None] ** 2 * v3(0.12, 0.05, 0.02)
    b.img += sky * space_mask(b) * b.p('sky', 1.0)
    corona = np.clip(1 - (dist - 1) / 1.6, 0, 1) ** 2.2 * (dist > 0.98)
    b.img += corona[..., None] * v3(1.0, 0.55, 0.2) * 0.35
    rim = np.clip(1 - np.abs(np.sqrt(b.layers['ed2']) - 1.02) * 18, 0, 1)
    b.img += rim[..., None] * v3(0.3, 0.6, 1.0) * 0.9


def r09_particles(b, t=1.2):  # the coronal mass ejection: a bubble of plasma knots racing at Earth, and Earth's field
    sx, sy, sr = SUN; ex, ey, er = EARTH
    r = np.random.default_rng(int(t * 10) % 7 + 3)
    a0 = np.arctan2(ey - sy, ex - sx)
    start = np.array([sx + np.cos(a0) * sr * 0.95, sy + np.sin(a0) * sr * 0.95]); goal = np.array([ex, ey])
    front = b.p('front', 0.6)
    bulk = np.zeros((H, W), np.float32); part = np.zeros((H, W, 3), np.float32)
    for i in range(1800):
        phi = r.normal(0, 0.42); depth = r.beta(5, 1.6)
        p = start + np.array([np.cos(a0 + phi), np.sin(a0 + phi)]) * depth * front * np.linalg.norm(goal - start)
        cv2.circle(bulk, (int(p[0]), int(p[1])), int(12 + depth * 26), 0.08, -1, cv2.LINE_AA)
        if r.random() < 0.55:
            c = (1.0, 0.82, 0.5) if r.random() < 0.6 else (1.0, 0.45, 0.25); k = r.uniform(0.4, 1.0) * depth
            cv2.circle(part, (int(p[0]), int(p[1])), int(r.uniform(1, 3.5)), tuple(v * k for v in c), -1, cv2.LINE_AA)
            q = p - np.array([np.cos(a0 + phi), np.sin(a0 + phi)]) * r.uniform(6, 24) * depth
            cv2.line(part, (int(p[0]), int(p[1])), (int(q[0]), int(q[1])), tuple(v * k * 0.45 for v in c), 1, cv2.LINE_AA)
    bulk = cv2.GaussianBlur(np.clip(bulk, 0, 1), (0, 0), 22)
    b.img += bulk[..., None] * v3(1.0, 0.42, 0.18) * 1.6 + part * 0.9
    fld = np.zeros((H, W), np.float32); sun_side = np.sign(sx - ex)
    for Lr in [1.7, 2.4, 3.3, 4.5]:
        for side in (1, -1):
            th = np.linspace(0.08, np.pi - 0.08, 160); rr = Lr * np.sin(th) ** 2 * er
            k = 0.62 if side == sun_side else 1.25
            cv2.polylines(fld, [np.stack([ex + side * rr * np.sin(th) * k, ey - rr * np.cos(th)], 1).astype(np.int32)], False, 1.0, 2, cv2.LINE_AA)
    fld *= 1 - np.clip(b.layers['eins'] * 1.5, 0, 1)
    b.img += cv2.GaussianBlur(fld, (0, 0), 0.9)[..., None] * v3(0.45, 0.75, 1.0) * 0.5


def r10_grade(b):        # the movie look: bloom, highlight shoulder, grade, vignette, grain
    img = b.img * b.p('exposure', 1.0)
    lum = img.mean(axis=2, keepdims=True)
    img = lum + (img - lum) * b.p('saturation', 1.0)
    img = bloom(img, thresh=0.7, amt=1.0 * b.p('bloom', 1.0), radius=70)
    b.img = finish(img, seed=3, grain=0.02, vignette=0.5, lift=(0.01, 0.015, 0.05), warm=(1.05, 1.0, 0.93), contrast=1.12).astype(np.float32) / 255


STAGES = [
    process.Stage('builder', build_base, kind='builder', owns=('key',)),
    process.Stage('r01 noise displacement', r01_noise, rung=1, needs=('builder',), owns=('r01.amount',)),
    process.Stage('r02 procedural modeling', r02_procedural, rung=2, needs=('builder',)),
    process.Stage('r03 instanced detail', r03_instanced, rung=3, needs=('builder',)),
    process.Stage('r04 pbr materials', r04_pbr, rung=4, needs=('builder',), owns=('r04.amount',)),
    process.Stage('style engraving', style_engraving, kind='style', needs=('builder',)),
    process.Stage('r05 shadow mapping', r05_shadow, rung=5, needs=('builder',)),
    process.Stage('r07 volumetric light', r07_volumetric, rung=7, needs=('builder',), owns=('r07.amount',)),
    process.Stage('r08 sky lighting', r08_sky, rung=8, needs=('builder',), owns=('sky',)),
    process.Stage('r09 particle systems', r09_particles, rung=9, needs=('builder',), owns=('front',)),
    process.Stage('r10 bloom + colour grading', r10_grade, rung=10, owns=('exposure', 'saturation', 'bloom'), promise=('bloom', +1)),
]
BUNDLES = [('r04 pbr materials', 'style engraving')]
HOT_WORDS = ['volumetric light', 'particle systems', 'emission + bloom', 'pbr materials']


def make(order='1-5,7-10', tiles=None, log=print):
    board = process.Board(kind='emissive', hot_words=HOT_WORDS, params={'key': 1.0})
    seq = process.parse_order(order)
    if tiles is not None:   # the ladder sheet: one tile after every step
        orig = process.Stage.run
        def run_and_tile(self, b):
            orig(self, b)
            if b.img is not None:
                tiles.append((self.name, (np.clip(b.img, 0, 1) * 255).astype(np.uint8).copy()))
        process.Stage.run = run_and_tile
        try:
            return process.run_plan(STAGES, seq, board, bundles=BUNDLES, log=log)
        finally:
            process.Stage.run = orig
    return process.run_plan(STAGES, seq, board, bundles=BUNDLES, log=log)


if __name__ == '__main__':
    import kit
    here = os.path.dirname(os.path.abspath(__file__))
    arg = sys.argv[1] if len(sys.argv) > 1 else '1-5,7-10'
    if arg == 'ladder':
        tiles = []
        b = make(tiles=tiles)
        last = {}
        for name, im in tiles:      # keep the last version of each stage (after any correction)
            last[name] = im
        out = []
        for name, im in last.items():
            im = cv2.resize(im, (270, 480), interpolation=cv2.INTER_AREA)
            cv2.rectangle(im, (0, 0), (270, 30), (0, 0, 0), -1)
            cv2.putText(im, name.upper(), (8, 21), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (255, 255, 255), 1, cv2.LINE_AA)
            out.append(im)
        while len(out) % 6:
            out.append(np.zeros_like(out[0]))
        kit.save(np.vstack([np.hstack(out[i:i + 6]) for i in range(0, len(out), 6)]), os.path.join(here, 'space_ladder.png'))
        process.save_trace(b, os.path.join(here, 'space_trace.json'))
    else:
        b = make(arg)
        kit.save((np.clip(b.img, 0, 1) * 255).astype(np.uint8), os.path.join(here, 'space_frame_v1.png' if arg == '1-5,7-10' else f'space_{arg.replace(",", "_")}.png'))
        process.save_trace(b, os.path.join(here, 'space_trace.json'))
