# Shared builder for 2026-11-30-a ("How do you hold your breath for 29 minutes?"): Mission-control Ved runs DIVE CONTROL
# beside a bright indoor training pool (cream tiled deck, turquoise water, red/white/blue lane ropes, one freediver
# floating face down, a giant wall scoreboard reading the breath-hold time, a poolside mission-control desk with three
# glowing monitors and a DIVE CONTROL sign), plus a bright body-interior tunnel where a spleen squeezes out red blood
# cells. All screens, names and designs are fictional. Exec'd by the shot scripts and assets.py (blendkit loaded).
import math, os, random
import bpy
from PIL import Image as _PI, ImageDraw as _PD, ImageFont as _PF

_KDIR = os.path.join(ROOT, "jobs/2026-11-30-a/assets")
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


def _tex(name, size, draw):
    p = os.path.join(_KDIR, f"tex_{name}.png")
    if os.path.exists(p):
        return p
    os.makedirs(_KDIR, exist_ok=True)
    im = _PI.new("RGB", size, (20, 24, 40))
    draw(im, _PD.Draw(im))
    im.save(p)
    return p


# ------------------------------------------------------------------ textures (PIL, fictional)
def board_tex():
    def d_(im, d):
        W, H = im.size
        d.rounded_rectangle([10, 10, W - 10, H - 10], radius=40, fill=(14, 22, 44), outline=(255, 210, 90), width=14)
        d.text((W / 2, 120), "BREATH HOLD", font=_font("Anton-Regular.ttf", 120), fill=(255, 210, 90), anchor="mm")
        d.text((W / 2, 400), "29:03", font=_font("Anton-Regular.ttf", 380), fill=(120, 255, 200), anchor="mm")
        d.text((W / 2, 640), "ONE BREATH", font=_font("Poppins-ExtraBold.ttf", 70), fill=(235, 240, 255), anchor="mm")
    return _tex("board", (1600, 760), d_)


def tile_tex():
    """Pool floor: pale aqua tiles, darker grout, two dark-blue lane lines with T ends."""
    def d_(im, d):
        W, H = im.size
        d.rectangle([0, 0, W, H], fill=(150, 226, 234))
        for k in range(0, W, 32):
            d.line([(k, 0), (k, H)], fill=(118, 196, 210), width=3)
        for k in range(0, H, 32):
            d.line([(0, k), (W, k)], fill=(118, 196, 210), width=3)
        for x in (W * 0.25, W * 0.75):
            d.rectangle([x - 18, 60, x + 18, H - 60], fill=(30, 70, 150))
            d.rectangle([x - 60, 60, x + 60, 90], fill=(30, 70, 150))
    return _tex("tiles", (1024, 2048), d_)


def deck_tex():
    def d_(im, d):
        W, H = im.size
        d.rectangle([0, 0, W, H], fill=(236, 226, 206))
        for k in range(0, W, 64):
            d.line([(k, 0), (k, H)], fill=(212, 200, 178), width=3)
        for k in range(0, H, 64):
            d.line([(0, k), (W, k)], fill=(212, 200, 178), width=3)
    return _tex("deck", (1024, 1024), d_)


def mon_tex(kind):
    def d_(im, d):
        W, H = im.size
        d.rectangle([0, 0, W, H], fill=(10, 18, 36))
        d.rectangle([6, 6, W - 6, H - 6], outline=(63, 169, 255), width=6)
        if kind == "hr":
            d.text((24, 40), "HEART RATE", font=_font("Poppins-ExtraBold.ttf", 44), fill=(255, 120, 140), anchor="lm")
            pts, x = [], 20
            rnd = random.Random(3)
            while x < W - 20:
                pts += [(x, 230), (x + 30, 230), (x + 40, 150), (x + 52, 300), (x + 62, 230)]
                x += 140 + int(40 * x / W)
            d.line(pts, fill=(255, 92, 120), width=7)
            d.text((W - 24, 40), "54", font=_font("Anton-Regular.ttf", 70), fill=(255, 255, 255), anchor="rm")
        elif kind == "o2":
            d.text((24, 40), "OXYGEN", font=_font("Poppins-ExtraBold.ttf", 44), fill=(120, 255, 200), anchor="lm")
            for i in range(8):
                h = 40 + i * 22
                d.rectangle([40 + i * 58, 330 - h, 80 + i * 58, 330], fill=(90, 214, 150))
            d.text((W - 24, 40), "98%", font=_font("Anton-Regular.ttf", 70), fill=(255, 255, 255), anchor="rm")
        else:
            d.text((W / 2, 70), "T-MINUS", font=_font("Poppins-ExtraBold.ttf", 50), fill=(255, 210, 90), anchor="mm")
            d.text((W / 2, 230), "03", font=_font("Anton-Regular.ttf", 210), fill=(255, 255, 255), anchor="mm")
    return _tex("mon_" + kind, (560, 360), d_)


def sign_tex():
    def d_(im, d):
        W, H = im.size
        d.rounded_rectangle([6, 6, W - 6, H - 6], radius=30, fill=(18, 26, 60), outline=(63, 169, 255), width=10)
        d.text((W / 2, H / 2 + 4), "DIVE CONTROL", font=_font("Anton-Regular.ttf", 150), fill=(255, 255, 255), anchor="mm")
    return _tex("sign", (1400, 260), d_)


# ------------------------------------------------------------------ the pool hall
POOL = (-0.6, 6.4, 0.6, 15.0)            # x0, x1, y0, y1 of the water; deck at z=0 everywhere else
WATER_Z = -0.12


def diver(loc=(2.6, 6.0, WATER_Z), yaw=0.0, name="diver"):
    """A freediver floating face down along +Y: black suit, blue long fins, arms by the sides."""
    x, y, z = loc
    suit = M("suit", "#24406e", rough=0.35, coat=0.5)
    skin = M("skin_d", "#c98e62", rough=0.5, sss=0.1)
    fin = M("fin", "#2f7dff", rough=0.25, coat=0.6)
    parts = []
    parts.append(cylinder(0.2, 0.75, (x, y, z + 0.02), rot=(90, 0, 0), material=suit, bevel=0.06))       # torso
    parts.append(sphere(0.2, (x, y + 0.37, z + 0.02), scale=(1.0, 0.8, 0.85), material=suit))
    parts.append(sphere(0.2, (x, y - 0.37, z + 0.02), scale=(1.05, 0.8, 0.85), material=suit))
    parts.append(sphere(0.13, (x, y + 0.66, z - 0.02), material=skin))                                    # head (face in water)
    parts.append(sphere(0.135, (x, y + 0.69, z + 0.02), scale=(1, 1, 0.9), material=suit))                # hood
    for s in (-1, 1):
        parts.append(cylinder(0.06, 0.62, (x + s * 0.26, y + 0.05, z), rot=(90, 0, 0), material=suit, bevel=0.03))   # arms
        parts.append(cylinder(0.085, 0.85, (x + s * 0.1, y - 0.85, z), rot=(90, 0, 0), material=suit, bevel=0.04))   # legs
        parts.append(box((0.2, 0.62, 0.025), (x + s * 0.11, y - 1.55, z - 0.02), material=fin, bevel=0.01))         # fins
    return parts


def lane_rope(x, y0, y1, name="rope"):
    cols = [M("rope_r", "#ff4d5e", rough=0.3, coat=0.5), M("rope_w", "#f4f4f4", rough=0.3, coat=0.5),
            M("rope_b", "#2f6dff", rough=0.3, coat=0.5)]
    n = int((y1 - y0) / 0.24)
    for i in range(n):
        c = cols[0] if (i // 4) % 3 == 0 else (cols[1] if (i // 4) % 3 == 1 else cols[2])
        sphere(0.07, (x, y0 + i * 0.24, WATER_Z + 0.02), scale=(1, 1.5, 1), material=c, seg=14, name=f"{name}{i}")


def console(x=-2.8, y=1.2, rot=18):
    """DIVE CONTROL desk on the deck, angled towards the camera: dark desk, three monitors, a sign above."""
    g = []
    desk = M("desk", "#2b3247", rough=0.35, coat=0.4)
    trim = M("trim", "#3fa9ff", emit="#3fa9ff", emit_strength=4.0)
    r = math.radians(rot)
    def P(dx, dy, dz):                       # local -> world (rotated about Z)
        return (x + dx * math.cos(r) - dy * math.sin(r), y + dx * math.sin(r) + dy * math.cos(r), dz)
    g.append(box((2.6, 0.8, 0.95), P(0, 0, 0.475), rot=(0, 0, rot), material=desk, bevel=0.05, name="desk"))
    g.append(box((2.62, 0.04, 0.05), P(0, -0.41, 0.9), rot=(0, 0, rot), material=trim, bevel=0.0, name="desk_trim"))
    for i, k in enumerate(("hr", "tminus", "o2")):
        dx = (i - 1) * 0.86
        g.append(box((0.8, 0.06, 0.52), P(dx, 0.22, 1.3), rot=(-8, 0, rot), material=M("bez", "#11151f", rough=0.3), bevel=0.02))
        g.append(plane(0.74, 0.47, P(dx, 0.185, 1.3), rot=(82, 0, rot), material=emit_image(f"mon_{k}", mon_tex(k), 1.6)))
        g.append(cylinder(0.04, 0.3, P(dx, 0.26, 1.0), material=M("stand", "#5a6378", metal=0.6, rough=0.3)))
    # sign on two posts behind
    for s in (-1, 1):
        g.append(cylinder(0.04, 2.4, P(s * 1.1, 0.55, 1.2), material=M("stand", "#5a6378", metal=0.6, rough=0.3)))
    g.append(plane(2.5, 0.46, P(0, 0.54, 2.35), rot=(90, 0, rot), material=emit_image("sign", sign_tex(), 1.4), name="sign"))
    return g


def pool_hall(hdri=0.35, divers=True):
    world_hdri("studio", hdri, backdrop=None)
    world_color("#cfe8f4", 0.6)
    x0, x1, y0, y1 = POOL
    deck = mat("deck", "#ffffff", rough=0.4, image=deck_tex())
    # deck pieces around the water (z=0 top)
    box((14, 30, 0.4), (x0 - 7, 7, -0.2), material=deck, bevel=0.0, name="deck_l")
    box((6, 30, 0.4), (x1 + 3, 7, -0.2), material=deck, bevel=0.0, name="deck_r")
    box((x1 - x0, 12, 0.4), ((x0 + x1) / 2, y0 - 6, -0.2), material=deck, bevel=0.0, name="deck_f")
    box((x1 - x0, 4, 0.4), ((x0 + x1) / 2, y1 + 2, -0.2), material=deck, bevel=0.0, name="deck_b")
    edge = M("edge", "#f7f3ea", rough=0.3, coat=0.4)
    box((x1 - x0 + 0.3, 0.3, 0.12), ((x0 + x1) / 2, y0 - 0.05, -0.0), material=edge, bevel=0.03)
    box((0.3, y1 - y0, 0.12), (x0 - 0.05, (y0 + y1) / 2, 0.0), material=edge, bevel=0.03)
    # basin: tiled floor and walls
    tiles = mat("tiles", "#ffffff", rough=0.35, image=tile_tex())
    plane(x1 - x0, y1 - y0, ((x0 + x1) / 2, (y0 + y1) / 2, -1.9), material=tiles, name="pool_floor")
    wall = M("pwall", "#3cc2da", rough=0.35)
    box((0.1, y1 - y0, 1.9), (x0, (y0 + y1) / 2, -0.95), material=wall, bevel=0)
    box((0.1, y1 - y0, 1.9), (x1, (y0 + y1) / 2, -0.95), material=wall, bevel=0)
    box((x1 - x0, 0.1, 1.9), ((x0 + x1) / 2, y0, -0.95), material=wall, bevel=0)
    box((x1 - x0, 0.1, 1.9), ((x0 + x1) / 2, y1, -0.95), material=wall, bevel=0)
    # water: thin clear-turquoise slab with a gentle wave bump
    w = plane(x1 - x0, y1 - y0, ((x0 + x1) / 2, (y0 + y1) / 2, WATER_Z),
              material=mat("water", "#18b4d2", rough=0.05, alpha=0.72, coat=1.0, noise_bump=0.04), name="water")
    area_light(((x0 + x1) / 2, (y0 + y1) / 2, -0.6), ((x0 + x1) / 2, (y0 + y1) / 2, -1.9), 2500, 6, "#c8f6ff", "poolglow")
    lane_rope(2.0, y0 + 0.2, y1 - 0.2, "ropeA")
    lane_rope(4.6, y0 + 0.2, y1 - 0.2, "ropeB")
    if divers:
        diver((3.3, 6.2, WATER_Z))
    # hall: back wall with windows + scoreboard, right wall, high ceiling glow
    box((40, 0.4, 14), (0, 17.0, 7), material=M("hwall", "#f2ece0", rough=0.7), bevel=0, name="backwall")
    for k in range(-4, 5):
        plane(2.2, 3.2, (k * 3.2, 16.78, 9.2), rot=(90, 0, 0), material=M("win", "#e8f6ff", emit="#e8f6ff", emit_strength=3.0))
    box((8.4, 0.3, 4.1), (2.8, 16.7, 4.4), material=M("bezel", "#15172e", rough=0.3, metal=0.5), bevel=0.04)
    plane(8.0, 3.8, (2.8, 16.5, 4.4), rot=(90, 0, 0), material=emit_image("board", board_tex(), 1.5), name="board")
    plane(40, 40, (0, 4, 13.5), rot=(180, 0, 0), material=M("ceil", "#f4f1ea", rough=0.8), name="ceil")
    for k in range(4):
        plane(16, 1.2, (0, 2 + k * 4, 13.4), rot=(180, 0, 0), material=M("skylight", "#ffffff", emit="#eef8ff", emit_strength=4.0))
    box((40, 0.4, 14), (0, -9.0, 7), material=M("hwall4", "#eef3f2", rough=0.7), bevel=0, name="frontwall")
    for k in range(-4, 5):
        plane(2.2, 3.2, (k * 3.2, -8.78, 9.2), rot=(90, 0, 0), material=M("win", "#e8f6ff", emit="#e8f6ff", emit_strength=3.0))
    box((40, 0.05, 0.5), (0, -8.77, 1.4), material=M("stripe", "#2f6dff", rough=0.4), bevel=0)
    box((0.4, 40, 14), (9.5, 4, 7), material=M("hwall2", "#e9e1d0", rough=0.7), bevel=0)
    box((0.4, 40, 14), (-11, 4, 7), material=M("hwall3", "#e2eef0", rough=0.7), bevel=0)
    box((0.05, 40, 0.5), (9.27, 4, 1.4), material=M("stripe", "#2f6dff", rough=0.4), bevel=0)
    # plants and a lifeguard chair-ish stand on the deck for detail
    for (px, py) in ((-6.5, 9.0), (-6.5, 12.5), (7.4, 12.0)):
        lathe([(0.0, 0), (0.32, 0.02), (0.36, 0.5), (0.3, 0.55), (0.0, 0.55)], loc=(px, py, 0), material=M("pot", "#ff8a5c", rough=0.5))
        sphere(0.7, (px, py, 1.2), scale=(1, 1, 1.3), material=M("leaf", "#4fbf6a", rough=0.6, noise_bump=0.3))
    # lights: warm key from the windows (left, high), cool fill, top soft box
    area_light((-6, 2, 9), (2, 8, 0), 5200, 10, "#fff1dc", "key")
    area_light((7, -4, 5), (0, 6, 0), 1600, 8, "#cfe6ff", "fill")
    area_light((2, 8, 12), (2, 8, 0), 3000, 14, "#ffffff", "top")
    return w


# ------------------------------------------------------------------ inside the body: spleen + red blood cells
def rbc(loc, s=0.18, name="rbc"):
    prof = [(0.0, -0.10), (0.35, -0.17), (0.75, -0.26), (0.95, -0.18), (1.0, 0.0), (0.95, 0.18), (0.75, 0.26),
            (0.35, 0.17), (0.0, 0.10)]
    o = lathe([(r * s, z * s) for r, z in prof], segments=28, loc=loc, material=M("rbc", "#d8263a", rough=0.3, sss=0.25, coat=0.5),
              subdiv=1, name=name)
    return o


def body_tunnel():
    world_color("#ffd2d6", 0.8)
    wallm = mat("tunnel", "#ff9aa8", rough=0.5, noise_bump=0.35, emit="#ff8a9a", emit_strength=0.3)
    t = cylinder(4.0, 40, (0, 6, 0), rot=(90, 0, 0), material=wallm, verts=64, bevel=0, name="tunnel")
    for k in range(-3, 10):                                 # soft ring folds
        torus(3.95, 0.12, (0, k * 2.0, 0), rot=(90, 0, 0), material=wallm)
    area_light((-2.2, -1, 2.8), (0, 3, 0), 900, 3, "#fff0e0", "key")
    area_light((2.5, 4, -2), (0, 3, 0), 500, 3, "#ffc4cc", "fill")
    area_light((0, -3, 0), (0, 3, 0), 400, 5, "#ffffff", "front")
    return t


def spleen(loc=(0, 3.0, -0.3)):
    """A bean-shaped spleen (dark purple-red), with a vessel leaving it."""
    sp = sphere(1.0, loc, scale=(1.5, 0.75, 0.62), material=organic("#5e1530", name="spleen"), seg=64, name="spleen")
    sp.rotation_euler = (math.radians(8), 0, math.radians(-14))
    cylinder(0.22, 6, (loc[0] + 2.8, loc[1] + 0.3, loc[2] + 0.2), rot=(0, 90, 6),
             material=organic("#c23a4e", name="vessel"), verts=32, bevel=0)
    return sp
