# Shared builder for 2026-11-29-c ("Can you spot the fake shop?"): Game-show-host Ved's quiz stage "SPOT THE FAKE"
# (glossy violet stage floor, a back wall framed by warm marquee bulbs, a giant screen with three fictional sneaker shops
# A / B / C, three contestant podiums with glowing rims and letters, light trusses with coloured spots, a host lectern),
# plus a toy "night market" of tiny pop-up web stores (box shop + striped awning + glowing SALE sign) on a lit blue grid.
# All shop names and designs are fictional. Exec'd by the shot scripts and assets.py (blendkit helpers already loaded).
import math, os, random
import bpy
from PIL import Image as _PI, ImageDraw as _PD, ImageFont as _PF

_KDIR = os.path.join(ROOT, "jobs/2026-11-29-c/assets")
_M = {}


def _font(name, size):
    return _PF.truetype(os.path.join(ROOT, "fonts", name), size)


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


def emit_image(name, path, strength=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != "OUTPUT_MATERIAL":
            nt.nodes.remove(n)
    out = [n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"][0]
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(path)
    tex.interpolation = "Cubic"
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = strength
    nt.links.new(tex.outputs["Color"], em.inputs["Color"])
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return m


# ------------------------------------------------------------------ textures (PIL, fictional)
def screen_tex():
    """The giant quiz screen: SPOT THE FAKE + three sneaker shop tiles A / B / C."""
    p = os.path.join(_KDIR, "tex_screen.png")
    if os.path.exists(p):
        return p
    os.makedirs(_KDIR, exist_ok=True)
    W, H = 1600, 900
    im = _PI.new("RGB", (W, H), (18, 20, 48))
    d = _PD.Draw(im)
    for y in range(H):
        f = y / H
        d.line([(0, y), (W, y)], fill=(int(22 + 30 * f), int(18 + 10 * f), int(60 + 40 * f)))
    d.text((W / 2, 92), "SPOT THE FAKE", font=_font("Anton-Regular.ttf", 120), fill=(255, 210, 90), anchor="mm")
    tiles = [("A", "KICKHOUSE", "$110", "CARD / PAYPAL", (63, 169, 255)),
             ("B", "SNKR OUTLET", "$22", "-80% EVERYTHING", (255, 92, 120)),
             ("C", "SOLE & CO", "$95", "CARD / PAYPAL", (90, 214, 150))]
    for i, (L, name, price, sub, col) in enumerate(tiles):
        x0 = 70 + i * 500
        d.rounded_rectangle([x0, 200, x0 + 460, 840], radius=36, fill=(246, 239, 226), outline=col, width=10)
        d.rounded_rectangle([x0 + 20, 220, x0 + 120, 320], radius=24, fill=col)
        d.text((x0 + 70, 268), L, font=_font("Anton-Regular.ttf", 76), fill=(255, 255, 255), anchor="mm")
        d.text((x0 + 140, 270), name, font=_font("Poppins-ExtraBold.ttf", 36), fill=(30, 30, 40), anchor="lm")
        # a simple sneaker drawing
        sx, sy = x0 + 230, 470
        d.rounded_rectangle([sx - 160, sy + 20, sx + 160, sy + 70], radius=24, fill=(255, 255, 255), outline=(60, 60, 70), width=6)
        d.polygon([(sx - 150, sy + 24), (sx - 120, sy - 70), (sx - 10, sy - 80), (sx + 40, sy - 20), (sx + 150, sy + 4),
                   (sx + 158, sy + 26)], fill=col, outline=(60, 60, 70))
        for k in range(4):
            d.line([(sx - 90 + k * 26, sy - 50), (sx - 70 + k * 26, sy - 20)], fill=(255, 255, 255), width=7)
        d.text((x0 + 230, 640), price, font=_font("Anton-Regular.ttf", 110), fill=(30, 30, 40), anchor="mm")
        d.text((x0 + 230, 760), sub, font=_font("Poppins-ExtraBold.ttf", 32), fill=col if i == 1 else (70, 74, 90), anchor="mm")
    im.save(p)
    return p


def sale_tex(i=0):
    p = os.path.join(_KDIR, f"tex_sale{i % 4}.png")
    if os.path.exists(p):
        return p
    os.makedirs(_KDIR, exist_ok=True)
    words = ["-80%", "SALE", "-90%", "DEAL"]
    cols = [(255, 70, 100), (255, 200, 60), (255, 110, 60), (255, 80, 200)]
    im = _PI.new("RGB", (512, 192), (20, 10, 20))
    d = _PD.Draw(im)
    d.rounded_rectangle([8, 8, 504, 184], radius=30, outline=cols[i % 4], width=12)
    d.text((256, 98), words[i % 4], font=_font("Anton-Regular.ttf", 130), fill=cols[i % 4], anchor="mm")
    im.save(p)
    return p


def stripe_tex(col):
    key = col.strip("#")
    p = os.path.join(_KDIR, f"tex_stripe_{key}.png")
    if os.path.exists(p):
        return p
    os.makedirs(_KDIR, exist_ok=True)
    im = _PI.new("RGB", (256, 64), (246, 239, 226))
    d = _PD.Draw(im)
    rgb = tuple(int(key[i:i + 2], 16) for i in (0, 2, 4))
    for k in range(0, 256, 64):
        d.rectangle([k, 0, k + 31, 63], fill=rgb)
    im.save(p)
    return p


# ------------------------------------------------------------------ the game-show stage
def stage(bulbs=True, hdri=0.25, screen_glow=1.4):
    world_hdri("studio", hdri, backdrop=None)
    world_color("#1a1640", 0.5)
    fl = floor("#3b2c78", rough=0.18, size=60, curve=False)
    # a lighter round stage disc with a gold rim
    cylinder(4.2, 0.12, (0, 1.6, 0.06), material=M("disc", "#4b3b9a", rough=0.15, coat=0.8), verts=96, bevel=0.02, name="disc")
    torus(4.2, 0.05, (0, 1.6, 0.12), material=M("disc_rim", "#ffd25a", emit="#ffcf5a", emit_strength=3.0), name="disc_rim")
    # back wall + giant screen
    box((40, 0.3, 20), (0, 6.2, 10), material=M("wall", "#2a2f7a", rough=0.6), bevel=0.02, name="wall")
    plane(40, 20, (0, -3.8, 8.6), material=M("ceil", "#0e1030", rough=0.9), name="ceil")
    for x in (-9.5, 9.5):
        box((0.3, 20, 20), (x, -3.8, 10), material=M("sidewall", "#1c1f55", rough=0.7), bevel=0.0)
        for z in range(5):
            box((0.05, 6, 0.06), (x - 0.18 * (1 if x > 0 else -1), 1.0, 1.0 + z * 1.4), material=M("strip", "#ff5fb0", emit="#ff5fb0", emit_strength=5.0), bevel=0)
    box((7.6, 0.2, 4.4), (0, 6.0, 3.1), material=M("bezel", "#15172e", rough=0.3, metal=0.6), bevel=0.04, name="bezel")
    plane(7.2, 4.05, (0, 5.88, 3.1), rot=(90, 0, 0), material=emit_image("screen_mat", screen_tex(), screen_glow), name="screen")
    if bulbs:
        bm = M("bulb", "#fff1c8", emit="#ffd48a", emit_strength=9.0)
        n = 0
        for k in range(17):                                         # top + bottom rows
            x = -4.2 + k * 8.4 / 16
            for z in (0.62, 5.62):
                sphere(0.07, (x, 5.85, z), material=bm, seg=16, name=f"b{n}"); n += 1
        for k in range(11):                                         # sides
            z = 0.62 + k * 5.0 / 10
            for x in (-4.2, 4.2):
                sphere(0.07, (x, 5.85, z), material=bm, seg=16, name=f"b{n}"); n += 1
    # trusses with coloured spots
    tm = M("truss", "#c9ced6", rough=0.3, metal=0.8)
    for x in (-6.2, 6.2):
        for dz in range(8):
            box((0.25, 0.25, 0.9), (x, 4.2, 0.45 + dz * 0.95), material=tm, bevel=0.01)
    box((12.6, 0.25, 0.25), (0, 4.2, 7.6), material=tm, bevel=0.01)
    for x, col in ((-4, "#ff4fa0"), (-1.3, "#46c8ff"), (1.3, "#ffd25a"), (4, "#8a5cff")):
        cylinder(0.16, 0.35, (x, 4.2, 7.3), rot=(90, 0, 0), material=M("can", "#202230", metal=0.6, rough=0.3))
        spot_light((x, 4.0, 7.2), (x * 0.4, 1.2, 0), 2200, 30, 0.4, 0.15, col, f"cspot{x}")
    # key / fill lighting (bright, a TV studio)
    area_light((-4.5, -5.0, 5.0), (0, 1.5, 1.0), 2600, 5, "#ffe6c8", "key")
    area_light((5.0, -3.5, 3.0), (0, 1.5, 1.0), 900, 5, "#c8d6ff", "fill")
    area_light((0, 3.5, 5.5), (0, 1.0, 1.0), 900, 3, "#ff9ad5", "rim")
    return fl


def podium(x, letter, col, y=2.7, name=None):
    nm = name or f"pod{letter}"
    base = cylinder(0.42, 1.0, (x, y, 0.5), material=M("pod_body", "#1d2050", rough=0.3, coat=0.6), verts=64, bevel=0.03, name=nm)
    torus(0.42, 0.035, (x, y, 0.95), material=M("podglow_" + letter, col, emit=col, emit_strength=6.0), name=nm + "_r1")
    torus(0.42, 0.035, (x, y, 0.08), material=M("podglow_" + letter, col, emit=col, emit_strength=6.0), name=nm + "_r2")
    cylinder(0.5, 0.06, (x, y, 1.03), material=M("podtop", "#22243a", rough=0.25, metal=0.4), verts=64, bevel=0.01, name=nm + "_top")
    text3d(letter, 0.55, (x, y - 0.45, 0.52), material=M("podL_" + letter, col, emit=col, emit_strength=6.0), extrude=0.04,
           name=nm + "_L")
    return base


def lectern(x=-2.6, y=0.2):
    box((0.9, 0.5, 1.05), (x, y, 0.53), material=M("lect", "#ffd25a", rough=0.3, metal=0.6), bevel=0.05, name="lectern")
    box((0.94, 0.06, 0.6), (x, y - 0.25, 0.6), material=M("lect_face", "#2a2f7a", rough=0.4), bevel=0.02)
    text3d("HOST", 0.22, (x, y - 0.3, 0.6), material=M("lect_q", "#ffd25a", emit="#ffd25a", emit_strength=4.0), extrude=0.02)
    cylinder(0.012, 0.35, (x + 0.25, y, 1.22), material=M("mic", "#20222c", metal=0.7, rough=0.3))
    sphere(0.035, (x + 0.25, y, 1.4), material=M("mic", "#20222c", metal=0.7, rough=0.3), seg=16)


def full_stage(podiums=True):
    fl = stage()
    if podiums:
        podium(-1.7, "A", "#3fa9ff")
        podium(0.0, "B", "#ff5c78")
        podium(1.7, "C", "#5ad696")
    lectern()
    return fl


# ------------------------------------------------------------------ the pop-up web stores
def grid_floor(extent=16, step=1.0):
    floor("#17246a", rough=0.35, size=80, curve=True)
    plane(80, 30, (0, 30, 6), rot=(90, 0, 0), material=M("sky", "#000000", emit="#3a2a8a", emit_strength=1.0), name="sky")
    gm = glow("#3fa9ff", 1.4, "grid")
    n = int(extent / step)
    for i in range(-n, n + 1):
        plane(extent * 2, 0.02, (0, i * step, 0.003), material=gm, name=f"gx{i}")
        plane(0.02, extent * 2, (i * step, 0, 0.003), material=gm, name=f"gy{i}")


def store(loc, seed=0, scale=1.0, name=None):
    """A tiny pop-up web shop: a box shop with a window, a striped awning and a glowing sign. Returns its root empty."""
    rnd = random.Random(seed)
    nm = name or f"st{seed}"
    root = empty(loc, nm)
    wall_c = rnd.choice(["#f1ece2", "#ffd9a8", "#cfe3ff", "#e8d2ff"])
    aw_c = rnd.choice(["#ff5c78", "#3fa9ff", "#ffb02e", "#5ad696"])
    parts = []
    parts.append(box((1.0, 0.8, 0.8), (0, 0, 0.4), material=M("sw_" + wall_c, wall_c, rough=0.6), bevel=0.03))
    parts.append(box((0.6, 0.02, 0.38), (0, -0.405, 0.36), material=M("win", "#ffe7a8", emit="#ffcf7a", emit_strength=2.5), bevel=0.005))
    for k in range(6):
        parts.append(box((1.1 / 6, 0.36, 0.04), (-0.55 + 1.1 / 12 + k * 1.1 / 6, -0.52, 0.78), (24, 0, 0),
                         material=M("aw_" + (aw_c if k % 2 == 0 else "white"), aw_c if k % 2 == 0 else "#f6efe2", rough=0.6), bevel=0.004))
    sg = plane(0.8, 0.3, (0, -0.41, 1.02), rot=(90, 0, 0), material=emit_image(f"sign{seed % 4}", sale_tex(seed), 3.0))
    parts.append(sg)
    parts.append(box((0.84, 0.04, 0.34), (0, -0.39, 1.02), material=M("signback", "#1a1020", rough=0.5), bevel=0.01))
    for o in parts:
        o.parent = root
        o.location = (o.location.x, o.location.y, o.location.z)
    root.scale = (scale, scale, scale)
    root.rotation_euler = (0, 0, math.radians(rnd.uniform(-8, 8)))
    return root, sg


def pop_store(root, t, dur=0.3, s=1.0):
    root.scale = (0.001, 0.001, 0.001)
    key(root, max(0.0, t - 0.01), scale=(0.001, 0.001, 0.001), ease="LINEAR")
    key(root, t + dur * 0.7, scale=(s * 1.15, s * 1.15, s * 1.15))
    key(root, t + dur, scale=(s, s, s))
