# Shared builder for 2026-12-16-a ("Are you still you? The Ship of Theseus"): a sunny ancient-Greek harbour (a stone
# pier running out into a bright sea, bollards, rope coils, crates, amphorae, a SHIP TOURS board, whitewashed houses,
# cypress trees and a small columned temple on a green hill), the hero's galley moored on the right (a lapstrake hull
# built plank by plank, so planks can be old weathered grey or new honey wood, a mast with a striped sail, oars, a
# painted eye on the bow) and, for Hobbes's twist, a second galley rebuilt from the old grey planks on the left.
# Also a bright blood-vessel tunnel with red blood cells. All designs are original and fictional.
# Exec'd by the shot scripts and assets.py (blendkit helpers already loaded).
import math, os, random
import bpy
from PIL import Image as _PI, ImageDraw as _PD

_KDIR = os.path.join(ROOT, "jobs/2026-12-16-a/assets")
_M = {}
SEA_Z = -0.45
SHIP_A = (4.0, 4.5)        # x, y centre of the hero galley (right of the pier)
SHIP_B = (-4.2, 4.5)       # Hobbes's rebuilt galley (left of the pier)


def M(name, color, **k):
    m = _M.get(name)
    try:
        if m is not None:
            m.name
            return m
    except ReferenceError:
        pass
    m = mat(name, color, **k)
    _M[name] = m
    return m


def W_(name, c, d, **k):
    m = _M.get(name)
    try:
        if m is not None:
            m.name
            return m
    except ReferenceError:
        pass
    m = wood(c, d, name=name, **k)
    _M[name] = m
    return m


def old_wood():
    return W_("oldwood", "#8e8a82", "#5c5853", rough=0.85)


def new_wood():
    return W_("newwood", "#e0a85e", "#b97a38", rough=0.45)


def tube(points, r, material, name="tube", res=6):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = r
    cu.bevel_resolution = res
    cu.resolution_u = 16
    sp = cu.splines.new("BEZIER")
    sp.bezier_points.add(len(points) - 1)
    for bp, p in zip(sp.bezier_points, points):
        bp.co = p
        bp.handle_left_type = bp.handle_right_type = "AUTO"
    cu.use_fill_caps = True
    o = bpy.data.objects.new(name, cu)
    bpy.context.scene.collection.objects.link(o)
    o.data.materials.append(material)
    return o


def _tex(name, size, draw):
    p = os.path.join(_KDIR, f"tex_{name}.png")
    if os.path.exists(p):
        return p
    os.makedirs(_KDIR, exist_ok=True)
    im = _PI.new("RGB", size, (200, 190, 170))
    draw(im, _PD.Draw(im))
    im.save(p)
    return p


def pier_tex():
    def d(im, dr):
        rnd = random.Random(4)
        w, h = im.size
        s = 100
        for j in range(h // s + 1):
            off = (s // 2) if j % 2 else 0
            for i in range(-1, w // s + 2):
                v = rnd.randint(-14, 14)
                c = (224 + v, 210 + v, 182 + v)
                x0, y0 = i * s + off, j * s
                dr.rectangle([x0 + 3, y0 + 3, x0 + s - 3, y0 + s - 3], fill=c)
                for _ in range(5):
                    px, py = x0 + rnd.randint(8, s - 8), y0 + rnd.randint(8, s - 8)
                    dr.ellipse([px, py, px + 3, py + 3], fill=(c[0] - 25, c[1] - 25, c[2] - 25))
            dr.line([0, j * s, w, j * s], fill=(150, 138, 118), width=5)
    return _tex("pier", (340, 2400), d)


def sign_tex():
    def d(im, dr):
        from PIL import ImageFont
        dr.rectangle([0, 0, 900, 360], fill=(22, 52, 92))
        dr.rectangle([14, 14, 886, 346], outline=(236, 200, 110), width=10)
        f = None
        for p in ("fonts/Anton-Regular.ttf", "fonts/anton.ttf"):
            fp = os.path.join(ROOT, p)
            if os.path.exists(fp):
                f = ImageFont.truetype(fp, 150)
                break
        if f is None:
            import glob
            c = glob.glob(os.path.join(ROOT, "fonts", "*.ttf"))
            f = ImageFont.truetype(c[0], 140) if c else ImageFont.load_default()
        dr.text((450, 180), "SHIP TOURS", font=f, fill=(250, 240, 220), anchor="mm")
    return _tex("sign", (900, 360), d)


# ------------------------------------------------------------------ the galley
N_STRAKE, K_SEG = 7, 12


def _hw(i, y, L):
    B = 1.55 * (0.32 + 0.68 * ((i + 1) / N_STRAKE) ** 0.6)
    Li = L - 0.12 * (N_STRAKE - 1 - i)
    u = max(0.0, 1.0 - (y / Li) ** 2)
    return B * math.sqrt(u), Li


def _z(i, y, L):
    return SEA_Z - 0.2 + i * 0.25 + 0.7 * (y / L) ** 4 * (0.3 + i / N_STRAKE)


def plank_slots(L=5.2):
    """Every plank of the hull: (side, strake, seg, centre, rot_deg, length)."""
    out = []
    for i in range(N_STRAKE):
        _, Li = _hw(i, 0, L)
        ys = [-Li + 2 * Li * k / K_SEG for k in range(K_SEG + 1)]
        for side in (-1, 1):
            for k in range(K_SEG):
                y0, y1 = ys[k], ys[k + 1]
                x0, x1 = side * _hw(i, y0, L)[0], side * _hw(i, y1, L)[0]
                z0, z1 = _z(i, y0, L), _z(i, y1, L)
                dx, dy, dz = x1 - x0, y1 - y0, z1 - z0
                h = math.hypot(dx, dy)
                ln = math.sqrt(dx * dx + dy * dy + dz * dz)
                rx = math.degrees(math.atan2(dz, h))
                rz = math.degrees(math.atan2(-dx, dy))
                c = ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)
                out.append((side, i, k, c, (rx, 0, rz), ln + 0.03))
    return out


def plank(c, rot, ln, material, name):
    return box((0.07, ln, 0.265), c, rot, material=material, bevel=0.012, name=name)


def galley(loc=SHIP_A, new_frac=0.55, seed=2, name="A", planks=True, sail="#f3e6c8", stripe="#c0392b", listing=0.0):
    """A small ancient galley along +Y. Returns (root empty, dict slot -> plank object)."""
    x0, y0 = loc
    L = 5.2
    root = empty((x0, y0, 0), name=f"ship{name}")
    rnd = random.Random(seed)
    parts = []
    objs = {}
    if planks:
        for (side, i, k, c, rot, ln) in plank_slots(L):
            new = rnd.random() < new_frac
            o = plank(c, rot, ln, new_wood() if new else old_wood(), f"pl{name}_{side}_{i}_{k}")
            o.parent = root
            objs[(side, i, k)] = o
    dark = M("hold", "#3a2a1e", rough=0.9)
    inner = sphere(1.0, (0, 0, SEA_Z + 0.85), scale=(1.0, L * 0.88, 0.6), material=dark, seg=40, name=f"inner{name}")
    inner.parent = root
    deckm = M("deckflat", "#a8794a", rough=0.8)
    deck = cylinder(1.0, 0.08, (0, 0, _z(N_STRAKE - 1, 0, L) + 0.05), material=deckm, verts=48, name=f"deck{name}")
    deck.scale = (1.22, L * 0.86, 1)
    deck.parent = root
    trim = M("trim" + name, "#1d3f66" if name == "A" else "#4a4a4a", rough=0.5)
    # gunwale rails along the top strake
    for side in (-1, 1):
        pts = []
        for k in range(13):
            y = -L * 0.98 + 2 * L * 0.98 * k / 12
            pts.append((side * _hw(N_STRAKE - 1, y, L)[0], y, _z(N_STRAKE - 1, y, L) + 0.14))
        r = tube(pts, 0.06, trim, f"gun{name}{side}")
        r.parent = root
    # stern post curling up and a ram at the bow
    post = W_("post" + name, "#8a5a2c" if name == "A" else "#5d564e", "#5a3a1e" if name == "A" else "#3e3a35")
    zt = _z(N_STRAKE - 1, -L, L)
    s = tube([(0, -L * 0.95, SEA_Z - 0.2), (0, -L - 0.4, zt), (0, -L - 0.2, zt + 1.1), (0, -L + 0.3, zt + 1.5)], 0.12, post,
             f"stern{name}")
    s.parent = root
    zb = _z(N_STRAKE - 1, L, L)
    b = tube([(0, L * 0.95, SEA_Z - 0.3), (0, L + 0.3, zb - 0.2), (0, L + 0.5, zb + 0.6)], 0.11, post, f"bow{name}")
    b.parent = root
    ram = cone(0.18, 0.9, (0, L + 0.55, SEA_Z - 0.1), (-90, 0, 0), material=M("bronze", "#b5803a", rough=0.3, metal=0.9),
               name=f"ram{name}")
    ram.parent = root
    # painted eyes on the bow
    for side in (-1, 1):
        yy = L * 0.78
        xx = side * (_hw(N_STRAKE - 2, yy, L)[0] + 0.05)
        e = sphere(0.2, (xx, yy, _z(N_STRAKE - 2, yy, L)), scale=(0.25, 1.0, 0.62), material=M("eyew", "#f4efe4", rough=0.4),
                   name=f"eye{name}{side}")
        e.parent = root
        p = sphere(0.1, (xx + side * 0.04, yy + 0.04, _z(N_STRAKE - 2, yy, L)), scale=(0.3, 1, 1),
                   material=M("eyek", "#141414", rough=0.3), name=f"pupil{name}{side}")
        p.parent = root
    # mast, yard, sail
    mastm = W_("mast", "#a0703c", "#6e4a26")
    zd = _z(N_STRAKE - 1, 0, L)
    m = cylinder(0.09, 6.0, (0, 0.4, zd + 3.0), material=mastm, verts=20, name=f"mast{name}")
    m.parent = root
    yard = cylinder(0.06, 4.0, (0, 0.35, zd + 5.5), (0, 90, 0), material=mastm, verts=16, name=f"yard{name}")
    yard.parent = root
    sm = M("sail" + name, sail, rough=0.85, sss=0.05)
    sl = box((3.4, 0.03, 2.7), (0, 0.28, zd + 4.1), material=sm, bevel=0, name=f"sail{name}")
    sl.parent = root
    for j in range(3):
        st = box((3.42, 0.035, 0.24), (0, 0.27, zd + 3.2 + j * 0.8), material=M("stripe" + name, stripe, rough=0.8),
                 bevel=0, name=f"stripe{name}{j}")
        st.parent = root
    rope = M("rig", "#5a4630", rough=0.9)
    for (ry, rz) in ((L + 0.4, zb + 0.5), (-L + 0.2, zt + 1.3)):
        t = tube([(0, 0.4, zd + 6.0), (0, (0.4 + ry) / 2, (zd + 6.0 + rz) / 2 + 0.1), (0, ry, rz)], 0.015, rope, f"rig{name}")
        t.parent = root
    # oars
    oarm = W_("oar" + name, "#c79a62", "#8c6338")
    for side in ((1,) if x0 > 0 else (-1,)):          # no oars on the side moored to the pier
        for k in range(7):
            y = -2.6 + k * 0.85
            xs = side * _hw(N_STRAKE - 2, y, L)[0]
            zs = _z(N_STRAKE - 2, y, L)
            o = cylinder(0.035, 3.0, (xs + side * 1.0, y, zs - 0.45), (0, side * 62, 0), material=oarm, verts=10,
                         name=f"oar{name}{side}{k}")
            o.parent = root
    root.rotation_euler = (0, math.radians(listing), 0)
    return root, objs


# ------------------------------------------------------------------ the harbour
def lightrig(sun_energy=3.6):
    world_hdri("studio", 0.55, backdrop="#8ccbf0")
    sun = bpy.data.lights.new("sun", "SUN")
    sun.energy = sun_energy
    sun.color = (1.0, 0.92, 0.78)
    sun.angle = math.radians(3)
    so = bpy.data.objects.new("sun", sun)
    bpy.context.scene.collection.objects.link(so)
    so.rotation_euler = (math.radians(50), math.radians(-25), math.radians(-35))
    area_light((-5, -7, 6), (0, 3, 1), 800, 6, "#ffe6c8", "key")
    area_light((6, -6, 4), (2, 4, 1), 350, 5, "#d8ecff", "fill")


def amphora(loc, s=1.0, color="#c4683a", name="amph"):
    prof = [(0.0, 0.0), (0.06, 0.0), (0.12, 0.08), (0.2, 0.3), (0.22, 0.45), (0.17, 0.6), (0.08, 0.7), (0.07, 0.82),
            (0.1, 0.86), (0.0, 0.86)]
    o = lathe([(r * s, z * s) for r, z in prof], 40, loc, material=M("terra" + color, color, rough=0.75), name=name)
    return o


def crate(loc, s=0.55, rz=0):
    cm = W_("crate", "#b38550", "#7d5830", rough=0.7)
    return box((s, s, s), (loc[0], loc[1], s / 2), (0, 0, rz), material=cm, bevel=0.02, name="crate")


def bollard(loc):
    bm = M("bollard", "#2f3236", rough=0.45, metal=0.4)
    cylinder(0.13, 0.5, (loc[0], loc[1], 0.25), material=bm, verts=24, name="bollard")
    sphere(0.16, (loc[0], loc[1], 0.52), scale=(1, 1, 0.6), material=bm, name="bollardtop")


def coil(loc):
    rm = M("ropec", "#c9a46a", rough=0.9)
    for j in range(3):
        torus(0.22 - j * 0.04, 0.035, (loc[0], loc[1], 0.04 + j * 0.06), material=rm, name="coil")


def temple(loc, s=1.0):
    x, y, z = loc
    mm = M("marble", "#f3eee2", rough=0.5)
    box((5.6 * s, 3.2 * s, 0.5 * s), (x, y, z + 0.25 * s), material=mm, bevel=0.02, name="temple")
    for k in range(6):
        cylinder(0.2 * s, 2.6 * s, (x - 2.3 * s + k * 0.92 * s, y - 1.2 * s, z + 1.8 * s), material=mm, verts=20)
        cylinder(0.2 * s, 2.6 * s, (x - 2.3 * s + k * 0.92 * s, y + 1.2 * s, z + 1.8 * s), material=mm, verts=20)
    box((5.8 * s, 3.4 * s, 0.4 * s), (x, y, z + 3.3 * s), material=mm, bevel=0.02)
    ped = cylinder(1.0, 3.4 * s, (x, y, z + 3.5 * s), (90, 0, 0), material=M("roof", "#c8664a", rough=0.6), verts=3, bevel=0)
    ped.scale = (3.0 * s, 0.55 * s, 1)
    ped.rotation_euler = (math.radians(90), 0, math.radians(0))
    ped.location = (x, y, z + 3.95 * s)
    return ped


def house(loc, w=2.2, d=2.0, h=2.0, roof="#c8664a"):
    x, y, z = loc
    box((w, d, h), (x, y, z + h / 2), material=M("white", "#f7f3ea", rough=0.7), bevel=0.04)
    box((w + 0.15, d + 0.15, 0.18), (x, y, z + h + 0.09), material=M("roof" + roof, roof, rough=0.6), bevel=0.02)
    box((0.5, 0.05, 0.7), (x - w * 0.22, y - d / 2 - 0.01, z + h * 0.55), material=M("shut", "#2e86c1", rough=0.5), bevel=0)
    box((0.55, 0.05, 1.1), (x + w * 0.2, y - d / 2 - 0.01, z + 0.55), material=M("door", "#2e86c1", rough=0.5), bevel=0)


def cypress(loc, h=3.2):
    cone(0.55, h, (loc[0], loc[1], loc[2] + h / 2 + 0.2), material=M("cyp", "#2f5e36", rough=0.9))
    cylinder(0.08, 0.4, (loc[0], loc[1], loc[2] + 0.2), material=M("trunk", "#5a3d26", rough=0.9), verts=10)


def clouds():
    cm = M("cloud", "#ffffff", rough=1.0, emit="#ffffff", emit_strength=0.35)
    rnd = random.Random(11)
    for (cx, cz) in ((-26, 30), (8, 36), (30, 26), (-6, 44)):
        for k in range(5):
            sphere(rnd.uniform(3.0, 5.0), (cx + k * 3.2 - 6, 140, cz + rnd.uniform(-1.2, 1.2)), scale=(1.4, 0.6, 0.62),
                   material=cm, seg=24)


def harbour(ship_a=True, ship_b=False, new_frac=0.55, b_new=0.0):
    lightrig()
    sea = mat("sea", "#1c86b8", rough=0.25, coat=0.3, noise_bump=0.3)
    plane(300, 300, (0, 80, SEA_Z), material=sea, name="sea")
    # the stone pier, top at z = 0
    stone = mat("pier", "#e2d4b8", rough=0.8, image=pier_tex())
    pier = box((3.4, 24.0, 1.2), (0, 3.0, -0.6), material=M("pierside", "#cbbd9e", rough=0.85), bevel=0.03, name="pier")
    top = plane(3.4, 24.0, (0, 3.0, 0.002), material=stone, name="piertop")
    for side in (-1, 1):
        box((0.16, 24.0, 0.12), (side * 1.66, 3.0, 0.06), material=M("curb", "#bfb193", rough=0.8), bevel=0.02)
    for y in (-3.0, 1.0, 5.0, 9.0):
        bollard((1.45, y)); bollard((-1.45, y + 2.0))
    coil((1.3, -1.6)); coil((-1.25, 3.2))
    crate((-1.2, -2.4), 0.55, 12); crate((-1.25, -1.75), 0.45, -8)
    crate((1.25, 7.2), 0.5, 20)
    amphora((-1.35, 0.6, 0), 1.0); amphora((-1.05, 0.95, 0), 0.9, "#b55a30"); amphora((-1.4, 1.35, 0), 0.8, "#d07a46")
    amphora((1.35, 9.6, 0), 0.85, "#b55a30")
    # SHIP TOURS board on posts at the right edge (beside the gangplank), facing the camera
    sb = mat("signimg", "#ffffff", rough=0.5, image=sign_tex())
    for dx in (-0.55, 0.55):
        cylinder(0.04, 1.5, (1.05 + dx, 4.2, 0.75), material=M("signpost", "#6e4a26"), verts=12, name="signpost")
    board = box((1.44, 0.06, 0.6), (1.05, 4.2, 1.45), material=M("signback", "#16345c", rough=0.5), bevel=0, name="signboard")
    plane(1.4, 0.56, (1.05, 4.165, 1.45), (90, 0, 0), material=sb, name="signface")
    # far shore: hills, whitewashed houses, cypresses and a temple on the hill
    hill = M("hill", "#7fae63", rough=0.95)
    sphere(18, (-30, 70, -10), scale=(2.2, 1, 0.75), material=hill, seg=40)
    sphere(14, (26, 78, -8), scale=(2.6, 1, 0.7), material=M("hill2", "#93b874", rough=0.95), seg=40)
    sphere(10, (-4, 92, -5), scale=(3.0, 1, 0.8), material=M("hill3", "#a9c48a", rough=0.95), seg=40)
    temple((-13, 70, 2.2), 1.4)
    clouds()
    for (hx, hy, hz) in ((-14, 60, 0.0), (-10, 62, 0.4), (10, 58, 0.0), (14, 61, 0.6), (19, 63, 1.0), (-18, 63, 1.3)):
        house((hx, hy, hz + SEA_Z), 2.6, 2.2, 2.2)
    for (cx, cy, cz) in ((-12, 57, 0), (12, 56, 0), (-20, 62, 2.4), (21, 60, 1.6), (6, 64, 0.5)):
        cypress((cx, cy, cz + SEA_Z), 3.6)
    # gangplank to the hero ship
    box((1.35, 0.7, 0.06), (2.25, 4.2, 0.12), (0, -6, 0), material=W_("gang", "#a87a48", "#7a5230"), bevel=0.01,
        name="gang")
    A = B = None
    if ship_a:
        A = galley(SHIP_A, new_frac=new_frac, seed=2, name="A")
    if ship_b:
        B = galley(SHIP_B, new_frac=b_new, seed=9, name="B", sail="#cfc6b4", stripe="#6b665d", listing=-2.0)
    return A, B


# ------------------------------------------------------------------ body interior
def rbc(loc, s=0.18, name="rbc", color="#d8233a"):
    m = _M.get("rbc" + color)
    if m is None:
        m = _M["rbc" + color] = organic(color, name="rbc" + color)
    c = torus(s * 0.7, s * 0.36, loc, material=m, name=name)       # a doughnut-ish disc with the dimple
    return c


def body_tunnel():
    world_color("#ffd2d6", 0.8)
    wallm = mat("tunnel", "#ff9aa8", rough=0.5, noise_bump=0.35, emit="#ff8a9a", emit_strength=0.3)
    t = cylinder(4.0, 60, (0, 12, 0), rot=(90, 0, 0), material=wallm, verts=64, bevel=0, name="tunnel")
    for k in range(-3, 20):
        torus(3.95, 0.12, (0, k * 2.0, 0), rot=(90, 0, 0), material=wallm)
    area_light((-2.2, -1, 2.8), (0, 3, 0), 900, 3, "#fff0e0", "key")
    area_light((2.5, 4, -2), (0, 3, 0), 500, 3, "#ffc4cc", "fill")
    area_light((0, -3, 0), (0, 3, 0), 400, 5, "#ffffff", "front")
    return t


def brain(loc=(0, 0, 0.5), s=0.5):
    """Two hemispheres covered in winding gyri (tubes walked over the surface) and a stem: a soft pink brain."""
    pink = organic("#ef9cad", name="brainm")
    deep = organic("#c9687e", name="brainmd")
    rnd = random.Random(21)
    parts = []
    for side in (-1, 1):
        cx = loc[0] + side * s * 0.47
        ax, ay, az = s * 0.46, s * 0.9, s * 0.6
        h = sphere(1.0, (cx, loc[1], loc[2]), scale=(ax * 0.97, ay * 0.97, az * 0.97), material=deep, seg=64, name="hemi")
        parts.append(h)

        def proj(p):
            x, y, z = (p[0] - cx) / ax, (p[1] - loc[1]) / ay, (p[2] - loc[2]) / az
            n = math.sqrt(x * x + y * y + z * z) or 1
            return (cx + x / n * ax, loc[1] + y / n * ay, loc[2] + z / n * az)
        for w in range(120):
            u, v = rnd.uniform(0, 2 * math.pi), rnd.uniform(-1, 1)
            p = proj((cx + math.cos(u) * ax, loc[1] + v * ay, loc[2] + math.sin(u) * az))
            dx, dy, dz = rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1)
            pts = [p]
            for k in range(7):
                dx += rnd.uniform(-0.6, 0.6); dy += rnd.uniform(-0.6, 0.6); dz += rnd.uniform(-0.6, 0.6)
                n = math.sqrt(dx * dx + dy * dy + dz * dz) or 1
                st = s * 0.11
                p = proj((p[0] + dx / n * st, p[1] + dy / n * st, p[2] + dz / n * st))
                pts.append(p)
            tube(pts, s * 0.075, pink, "gyrus", res=4)
    cylinder(s * 0.14, s * 0.6, (loc[0], loc[1] + s * 0.35, loc[2] - s * 0.55), (20, 0, 0), material=deep, verts=24)
    return parts
