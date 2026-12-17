# Shared builder for 2026-12-17-a ("Gift cards: the coffee nobody drank"): the BEAN TOWN cafe at Christmas (counter
# with a till, espresso machine, pastry case, a gift-card rack, a decorated tree, string lights, snowy windows, cafe
# tables) and a home kitchen with an open junk drawer full of forgotten gift cards. Every brand, card and sign is
# fictional. Exec'd by the shot scripts and assets.py (blendkit loaded).
import math, os, random
import bpy
from PIL import Image as _PI, ImageDraw as _PD, ImageFont as _PF

_KDIR = os.path.join(ROOT, "jobs/2026-12-17-a/assets")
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


def _tex(name, size, draw, mode="RGB", bg=(20, 24, 40)):
    p = os.path.join(_KDIR, f"tex_{name}.png")
    if os.path.exists(p):
        return p
    os.makedirs(_KDIR, exist_ok=True)
    im = _PI.new(mode, size, bg)
    draw(im, _PD.Draw(im))
    im.save(p)
    return p


# ------------------------------------------------------------------ textures (PIL, all fictional)
CARD_COLS = [((176, 22, 34), (255, 214, 120)), ((18, 92, 62), (255, 236, 190)), ((22, 48, 120), (255, 210, 90)),
             ((222, 130, 20), (50, 30, 20)), ((104, 40, 130), (255, 230, 240)), ((24, 24, 30), (255, 200, 80))]
CARD_TXT = [("BEAN TOWN", "$50"), ("GREEN LEAF", "$25"), ("BOOK NOOK", "$20"), ("TACO STOP", "$15"),
            ("PLAYHOUSE", "$30"), ("GAME VAULT", "$40")]


def card_tex(i):
    bg, fg = CARD_COLS[i % 6]
    name, amt = CARD_TXT[i % 6]

    def d_(im, d):
        W, H = im.size
        d.rectangle([0, 0, W, H], fill=bg)
        for k in range(6):                                   # soft diagonal stripes
            x = -200 + k * 190
            d.polygon([(x, H), (x + 90, H), (x + 330, 0), (x + 240, 0)], fill=tuple(min(255, c + 18) for c in bg))
        d.text((40, 52), name, font=_font("Anton-Regular.ttf", 92), fill=fg, anchor="lm")
        d.text((W - 40, H - 70), amt, font=_font("Anton-Regular.ttf", 150), fill=fg, anchor="rm")
        d.text((40, H - 50), "GIFT CARD", font=_font("Oswald.ttf", 46), fill=fg, anchor="lm")
        cx, cy = W - 120, 95                                    # snowflake
        for a in range(6):
            r = math.radians(a * 60)
            d.line([(cx, cy), (cx + 52 * math.cos(r), cy + 52 * math.sin(r))], fill=fg, width=8)
    return _tex(f"card{i % 6}", (640, 404), d_)


def sign_tex():
    def d_(im, d):
        W, H = im.size
        d.rounded_rectangle([0, 0, W - 1, H - 1], radius=40, fill=(34, 62, 50))
        d.rounded_rectangle([14, 14, W - 15, H - 15], radius=30, outline=(255, 210, 90), width=8)
        d.text((W / 2, H * 0.42), "BEAN TOWN", font=_font("Anton-Regular.ttf", 190), fill=(255, 236, 190), anchor="mm")
        d.text((W / 2, H * 0.8), "COFFEE  ·  CAKES  ·  COCOA", font=_font("Oswald.ttf", 60), fill=(255, 150, 120), anchor="mm")
    return _tex("sign", (1200, 380), d_)


def menu_tex():
    def d_(im, d):
        W, H = im.size
        d.rectangle([0, 0, W, H], fill=(30, 32, 34))
        d.text((W / 2, 70), "MENU", font=_font("Anton-Regular.ttf", 90), fill=(255, 214, 120), anchor="mm")
        f = _font("Oswald.ttf", 52)
        for i, (a, b) in enumerate((("LATTE", "4.50"), ("COCOA", "3.75"), ("MOCHA", "5.00"), ("CAKE", "3.25"))):
            d.text((40, 170 + i * 82), a, font=f, fill=(240, 236, 226), anchor="lm")
            d.text((W - 40, 170 + i * 82), b, font=f, fill=(240, 236, 226), anchor="rm")
    return _tex("menu", (520, 500), d_)


def giftsign_tex():
    def d_(im, d):
        W, H = im.size
        d.rounded_rectangle([0, 0, W - 1, H - 1], radius=24, fill=(226, 60, 66))
        d.text((W / 2, H / 2), "GIFT CARDS", font=_font("Anton-Regular.ttf", 120), fill=(255, 246, 220), anchor="mm")
    return _tex("giftsign", (720, 180), d_)


def tile_tex():
    def d_(im, d):
        W, H = im.size
        d.rectangle([0, 0, W, H], fill=(214, 228, 236))
        for y in range(0, H, 64):
            off = 64 if (y // 64) % 2 else 0
            for x in range(-128, W, 128):
                d.rectangle([x + off + 3, y + 3, x + off + 125, y + 61], fill=(236, 244, 248))
    return _tex("tile", (1024, 1024), d_)


def floor_tex():
    def d_(im, d):
        W, H = im.size
        for y in range(0, H, 128):
            for x in range(0, W, 128):
                c = (196, 120, 82) if ((x + y) // 128) % 2 else (232, 210, 176)
                d.rectangle([x, y, x + 127, y + 127], fill=c)
    return _tex("floor", (1024, 1024), d_)


def card_mat(i):
    return M(f"cardface{i % 6}", "#ffffff", rough=0.5, coat=0.0, image=card_tex(i))


def gift_card(loc=(0, 0, 0), rot=(0, 0, 0), w=0.16, i=0, name="gcard"):
    """A gift card: a thin rounded slab with the printed face on top (local +z)."""
    h = w * 0.63
    base = box((w, h, w * 0.012), loc, rot, material=M("cardedge", "#f4f1ea", rough=0.4), bevel=w * 0.004, name=name)
    face = plane(w * 0.985, h * 0.98, (0, 0, w * 0.0065), material=card_mat(i), name=name + "_face")
    face.parent = base
    return base


def cup(loc=(0, 0, 0), s=1.0, sleeve="#c98a4e", name="cup"):
    """A paper takeaway cup with a lid and sleeve (z = bottom)."""
    x, y, z = loc
    c = lathe([(0.0, 0.0), (0.040 * s, 0.0), (0.052 * s, 0.13 * s), (0.0, 0.13 * s)], loc=(x, y, z),
              material=M("cupw", "#f6f2ea", rough=0.5), name=name)
    sl = lathe([(0.046 * s, 0.0), (0.050 * s, 0.05 * s), (0.051 * s, 0.05 * s), (0.047 * s, 0.0)], loc=(0, 0, 0.045 * s),
               material=M("sleeve" + sleeve, sleeve, rough=0.7))
    lid = lathe([(0.0, 0.0), (0.055 * s, 0.0), (0.054 * s, 0.008 * s), (0.044 * s, 0.013 * s), (0.0, 0.014 * s)],
                loc=(0, 0, 0.13 * s), material=M("lid", "#ffffff", rough=0.3))
    sl.parent = c
    lid.parent = c
    return c


def tree(loc=(0, 0, 0), h=2.0, seed=3, name="tree"):
    x, y, z = loc
    rnd = random.Random(seed)
    g = M("needles", "#2f7a46", rough=0.7, noise_bump=0.5)
    cylinder(0.06, 0.4, (x, y, z + 0.2), material=M("trunk", "#5a3a22"))
    lathe([(0.0, 0), (0.28, 0.0), (0.24, 0.28), (0.0, 0.28)], loc=(x, y, z), material=M("tpot", "#c8463a", rough=0.5))
    for k in range(4):
        r = 0.75 * (1 - k * 0.22)
        cone(r, h * 0.38, (x, y, z + 0.45 + k * h * 0.19 + h * 0.19), material=g, name=f"{name}_c{k}")
    cols = ["#e2313b", "#ffcf3a", "#f4f1ea", "#3f8fe0"]
    for k in range(26):
        t = rnd.random()
        zz = z + 0.55 + t * h * 0.75
        rr = 0.72 * (1 - t * 0.9) * 0.92
        a = rnd.uniform(-2.2, 0.9) - math.pi / 2
        col = cols[k % 4]
        sphere(0.045, (x + rr * math.cos(a), y + rr * math.sin(a), zz),
               material=M("bauble" + col, col, rough=0.15, metal=0.6, coat=0.5), seg=16)
    for k in range(40):
        t = rnd.random()
        zz = z + 0.5 + t * h * 0.8
        rr = 0.74 * (1 - t * 0.9) * 0.95
        a = rnd.uniform(-2.4, 1.0) - math.pi / 2
        sphere(0.016, (x + rr * math.cos(a), y + rr * math.sin(a), zz),
               material=M("tlight", "#ffe2a0", emit="#ffd27a", emit_strength=14), seg=8)
    sphere(0.09, (x, y, z + 0.45 + h * 0.98), scale=(1, 0.4, 1), material=M("star", "#ffd25a", emit="#ffcf3a", emit_strength=8), seg=16)


def string_lights(x0, x1, y, z, sag=0.18, n=22, name="sl"):
    cols = ["#ff6b6b", "#ffd25a", "#7fe9c0", "#8fc8ff"]
    for k in range(n):
        t = k / (n - 1)
        x = x0 + (x1 - x0) * t
        zz = z - sag * 4 * t * (1 - t)
        col = cols[k % 4]
        sphere(0.03, (x, y, zz), scale=(1, 1, 1.3), material=M("bulb" + col, col, emit=col, emit_strength=10), seg=10)


def chair(loc, rot_z=0):
    x, y, z = loc
    m = M("chairm", "#c8463a", rough=0.45, coat=0.3)
    s = box((0.42, 0.42, 0.05), (x, y, 0.46), (0, 0, rot_z), material=m, bevel=0.02)
    b = box((0.42, 0.05, 0.42), (x - 0.19 * math.sin(math.radians(rot_z)), y + 0.19 * math.cos(math.radians(rot_z)), 0.7),
            (0, 0, rot_z), material=m, bevel=0.02)
    for dx in (-0.17, 0.17):
        for dy in (-0.17, 0.17):
            cylinder(0.018, 0.46, (x + dx, y + dy, 0.23), material=M("chleg", "#30343c", metal=0.6, rough=0.3))


def cafe_table(loc, cups=1):
    x, y, _ = loc
    cylinder(0.38, 0.04, (x, y, 0.74), material=M("ttop", "#f4efe2", rough=0.25, coat=0.5), verts=40)
    cylinder(0.03, 0.72, (x, y, 0.37), material=M("chleg", "#30343c", metal=0.6, rough=0.3))
    cylinder(0.22, 0.03, (x, y, 0.015), material=M("chleg", "#30343c", metal=0.6, rough=0.3))
    for k in range(cups):
        cup((x - 0.1 + k * 0.2, y - 0.05, 0.76), s=0.9, sleeve=["#c98a4e", "#e2313b"][k % 2])


# ------------------------------------------------------------------ sets
def cafe(hdri=0.35, cups_on_counter=True, rack=True):
    """BEAN TOWN cafe. x -4..4, y -5..4, ceiling 3.3. Counter centre (0.6, 1.7) top z 1.04 (front face y 1.3);
    till at (1.75, 1.75); espresso machine (-0.5, 1.95); pastry case (0.55, 1.62). Gift-card rack (-1.95, 0.75).
    Tree (3.0, 2.5). Tables at (-2.3, -1.3) and (2.4, -1.6). Open floor for people: x -2..2.2, y -3.5..0.6."""
    world_hdri("studio", hdri, backdrop=None)
    world_color("#f3e6d2", 0.4)
    plane(8.2, 9.2, (0, -0.5, 0), material=M("cafe_floor", "#ffffff", rough=0.35, coat=0.3, image=floor_tex()), name="floor")
    wall = M("cafe_wall", "#2f6a54", rough=0.85)
    wall2 = M("cafe_wall2", "#f1e1c4", rough=0.85)
    box((8.2, 0.2, 3.3), (0, 4.1, 1.65), material=wall, bevel=0, name="wall_b")
    box((0.2, 9.2, 3.3), (-4.1, -0.5, 1.65), material=wall2, bevel=0, name="wall_l")
    box((0.2, 9.2, 3.3), (4.1, -0.5, 1.65), material=wall2, bevel=0, name="wall_r")
    box((8.2, 0.2, 3.3), (0, -5.1, 1.65), material=wall2, bevel=0, name="wall_f")
    pnl = wood("#8a5a34", "#5e3a20", name="cafe_panel", scale=4.0, rough=0.4)
    box((8.0, 0.06, 1.0), (0, 3.98, 0.5), material=pnl, bevel=0.01)
    plane(8.2, 9.2, (0, -0.5, 3.3), rot=(180, 0, 0), material=M("cafe_ceil", "#f4ede0", rough=0.9))
    for by in (-4.0, -2.6, -1.2, 0.2, 1.6, 3.0):
        box((8.0, 0.18, 0.22), (0, by, 3.19), material=pnl, bevel=0.01)
    # signs on the back wall
    plane(2.6, 0.82, (0.6, 3.98, 2.6), rot=(90, 0, 0), material=emit_image("sign", sign_tex(), 1.0), name="sign")
    plane(0.78, 0.75, (-0.9, 3.97, 1.65), rot=(90, 0, 0), material=emit_image("menu", menu_tex(), 0.9), name="menu")
    plane(0.78, 0.75, (2.1, 3.97, 1.65), rot=(90, 0, 0), material=emit_image("menu2", menu_tex(), 0.9), name="menu2")
    string_lights(-3.8, 3.8, 3.9, 3.15, sag=0.25, n=30)
    # wreath on the right wall
    torus(0.32, 0.09, (4.0, 0.6, 1.9), rot=(0, 90, 0), material=M("wreath", "#2f7a46", rough=0.7, noise_bump=0.6))
    for k in range(8):
        a = k * math.pi / 4
        sphere(0.04, (3.95, 0.6 + 0.32 * math.cos(a), 1.9 + 0.32 * math.sin(a)), material=M("berry", "#e2313b", rough=0.2), seg=12)
    box((0.04, 0.22, 0.12), (3.96, 0.6, 1.55), material=M("bow", "#e2313b", rough=0.4), bevel=0.02)
    # snowy windows on the left wall
    for wy in (-2.6, 0.2):
        box((0.12, 1.9, 1.9), (-4.05, wy, 1.65), material=M("wframe", "#f4f1ea", rough=0.4), bevel=0.02)
        plane(1.75, 1.75, (-3.98, wy, 1.65), rot=(90, 0, 90), material=M("wlight", "#e8f2ff", emit="#e2eeff", emit_strength=1.7), name="window")
        box((0.25, 1.9, 0.08), (-3.92, wy, 0.72), material=M("snow", "#ffffff", rough=0.8, noise_bump=0.4), bevel=0.03)
        area_light((-3.7, wy, 1.8), (0.5, wy + 0.5, 0.5), 450, 1.8, "#e6f0ff", "win")
    # counter
    box((3.4, 0.8, 1.0), (0.6, 1.7, 0.5), material=pnl, bevel=0.02, name="counter")
    box((3.5, 0.9, 0.05), (0.6, 1.7, 1.02), material=M("ctop", "#f4efe2", rough=0.25, coat=0.6), bevel=0.01, name="ctop")
    grnd = random.Random(4)                                     # pine garland swags along the counter front
    for sw in range(4):
        xa = -1.1 + sw * 0.85
        for k in range(44):
            t = k / 43
            sphere(0.024, (xa + 0.85 * t, 1.27 + grnd.uniform(-0.01, 0.01), 0.98 - 0.16 * 4 * t * (1 - t) + grnd.uniform(-0.015, 0.015)),
                   material=M("garl", "#2a6b3e", rough=0.75, noise_bump=0.8), seg=8)
        sphere(0.03, (xa, 1.25, 0.99), material=M("berry", "#e2313b", rough=0.2), seg=10)
        box((0.07, 0.03, 0.05), (xa, 1.25, 1.0), material=M("bow", "#e2313b", rough=0.4), bevel=0.01)
    # till
    box((0.42, 0.36, 0.16), (1.75, 1.75, 1.13), material=M("till", "#30384a", rough=0.4), bevel=0.02, name="till")
    box((0.34, 0.03, 0.2), (1.75, 1.88, 1.33), rot=(-15, 0, 0), material=M("till_scr", "#7fe9c0", emit="#7fe9c0", emit_strength=1.4), bevel=0.01, name="till_scr")
    # espresso machine
    box((0.7, 0.45, 0.5), (-0.5, 1.95, 1.3), material=M("esp", "#c9ccd2", metal=0.9, rough=0.2), bevel=0.04)
    box((0.7, 0.45, 0.06), (-0.5, 1.95, 1.58), material=M("espt", "#e2313b", rough=0.3, coat=0.5), bevel=0.02)
    for dx in (-0.18, 0.18):
        cylinder(0.04, 0.08, (-0.5 + dx, 1.7, 1.18), material=M("esp", "#c9ccd2"))
    for k in range(4):
        cup((-0.95 + 0.0 * k, 2.0, 1.56 + 0.0 * k), s=0.8) if k == 0 else None
    # pastry case
    box((0.8, 0.5, 0.03), (0.55, 1.62, 1.06), material=M("pcb", "#f6efe0", rough=0.4), bevel=0.005)
    box((0.8, 0.5, 0.34), (0.55, 1.62, 1.23), material=M("pglass", "#ffffff", transmission=1.0, rough=0.03, alpha=0.35), bevel=0.01)
    for k in range(4):
        sphere(0.07, (0.3 + k * 0.17, 1.62, 1.12), scale=(1, 1, 0.55), material=M("cake" + str(k % 2), ["#c98a4e", "#f2c6d2"][k % 2], rough=0.6), seg=16)
    if cups_on_counter:
        for k in range(3):
            cup((1.15 + k * 0.12, 1.5, 1.045), s=0.85, sleeve=["#c98a4e", "#e2313b", "#2f7a46"][k])
    # shelves behind the counter with mugs and jars
    for k in range(2):
        box((1.4, 0.3, 0.04), (-2.0 + 4.6 * k, 3.82, 1.9), material=pnl, bevel=0.005)
        for j in range(4):
            col = ["#e2313b", "#f4f1ea", "#2f7a46", "#ffcf3a"][(j + k) % 4]
            cylinder(0.07, 0.14, (-2.45 + 4.6 * k + j * 0.3, 3.8, 1.99), material=M("mug" + col, col, rough=0.35))
    # gift-card rack: a stand with a pegboard and rows of cards
    if rack:
        RX, RY = -1.95, 0.75
        box((0.9, 0.08, 1.5), (RX, RY, 1.05), material=M("rack", "#f4f1ea", rough=0.4), bevel=0.02, name="rack")
        box((0.08, 0.08, 0.3), (RX, RY, 0.15), material=M("rackleg", "#30343c", metal=0.6))
        box((0.6, 0.5, 0.04), (RX, RY, 0.02), material=M("rackleg", "#30343c", metal=0.6))
        plane(0.84, 0.21, (RX, RY - 0.045, 1.9), rot=(90, 0, 0), material=emit_image("giftsign", giftsign_tex(), 0.9), name="giftsign")
        for r in range(3):
            for c in range(3):
                gift_card((RX - 0.28 + c * 0.28, RY - 0.06, 1.55 - r * 0.33), rot=(84, 0, 0), w=0.22, i=r * 3 + c, name=f"rk{r}{c}")
    tree((3.0, 2.5, 0), h=2.3)
    # presents under the tree
    for k, (px, py, col) in enumerate(((2.55, 2.0, "#e2313b"), (3.3, 1.9, "#ffcf3a"), (2.9, 1.75, "#3f8fe0"))):
        box((0.3, 0.3, 0.24), (px, py, 0.12), (0, 0, 15 * k), material=M("pres" + col, col, rough=0.4, coat=0.4), bevel=0.01)
        box((0.31, 0.05, 0.25), (px, py, 0.12), (0, 0, 15 * k), material=M("ribbon", "#f4f1ea", rough=0.3), bevel=0.005)
    cafe_table((-2.3, -1.3, 0), cups=2)
    chair((-2.85, -1.3, 0), rot_z=90)
    cafe_table((2.4, -1.6, 0), cups=1)
    chair((2.95, -1.6, 0), rot_z=-90)
    # plant + pendants
    lathe([(0.0, 0), (0.24, 0.0), (0.28, 0.45), (0.0, 0.45)], loc=(-3.4, 3.3, 0), material=M("pot2", "#ffffff", rough=0.4))
    for k in range(7):
        a = k * 0.9
        sphere(0.26, (-3.4 + 0.16 * math.cos(a), 3.3 + 0.16 * math.sin(a), 0.75 + 0.12 * (k % 3)), scale=(1, 1, 1.4),
               material=M("leaf", "#3f9f55", rough=0.6, noise_bump=0.3), seg=16)
    for px in (-0.4, 0.6, 1.6):
        cylinder(0.006, 0.7, (px, 1.7, 2.95), material=M("cord", "#111111"))
        lathe([(0.0, 0.0), (0.22, 0.0), (0.12, 0.18), (0.02, 0.2), (0.0, 0.2)], loc=(px, 1.7, 2.42),
              material=M("shade", "#ffcf3a", rough=0.35, coat=0.5))
        sphere(0.06, (px, 1.7, 2.43), material=M("pbulb", "#fff4d0", emit="#fff1c8", emit_strength=9), seg=16)
    area_light((0.3, 0.0, 3.2), (0, 0.8, 0), 750, 6.0, "#fff1dc", "top")
    area_light((2.6, -4.6, 2.2), (0, 1.5, 1.0), 420, 4.0, "#e4ecff", "fill")
    area_light((0.6, 1.0, 2.3), (0.6, 1.7, 1.0), 160, 2.0, "#ffd9a0", "counterlight")


def kitchen(hdri=0.35, drawer_cards=True):
    """A home kitchen. x -3.5..3.5, y -4..3, ceiling 2.9. Counter along the back wall (y 1.35..2.0, top z 0.92) with an
    open junk drawer: x -0.35..0.35, front at y ~0.95, contents at z ~0.78. Fridge at (2.6, 1.6). Window (-1.6, 2.98).
    Open floor for people: x -2.4..2.0, y -3.0..0.6."""
    world_hdri("studio", hdri, backdrop=None)
    world_color("#e8eef2", 0.45)
    plane(7.2, 7.2, (0, -0.5, 0), material=wood("#b88452", "#8a5a34", name="kit_floor", scale=3.0, rough=0.4), name="floor")
    tile = M("kit_tile", "#ffffff", rough=0.35, coat=0.3, image=tile_tex())
    wall = M("kit_wall", "#f3e9d6", rough=0.85)
    box((7.2, 0.2, 2.9), (0, 3.1, 1.45), material=wall, bevel=0, name="wall_b")
    plane(5.0, 0.62, (-0.4, 2.99, 1.23), rot=(90, 0, 0), material=tile, name="splash")
    box((0.2, 7.2, 2.9), (-3.6, -0.5, 1.45), material=M("kit_wall2", "#b9d8e8", rough=0.85), bevel=0, name="wall_l")
    box((0.2, 7.2, 2.9), (3.6, -0.5, 1.45), material=M("kit_wall2", "#b9d8e8", rough=0.85), bevel=0, name="wall_r")
    box((7.2, 0.2, 2.9), (0, -4.1, 1.45), material=wall, bevel=0, name="wall_f")
    plane(7.2, 7.2, (0, -0.5, 2.9), rot=(180, 0, 0), material=M("kit_ceil", "#f7f3ea", rough=0.9))
    cab = M("cab", "#2f6a8a", rough=0.4, coat=0.3)
    knob = M("knob", "#d9a441", metal=1.0, rough=0.25)
    top = M("ktop", "#f4efe2", rough=0.25, coat=0.6)
    # lower cabinets (left of drawer, drawer column, right)
    box((2.2, 0.62, 0.86), (-1.5, 1.68, 0.43), material=cab, bevel=0.01)
    box((1.6, 0.62, 0.86), (1.25, 1.68, 0.43), material=cab, bevel=0.01)
    box((0.8, 0.62, 0.58), (0.0, 1.68, 0.29), material=cab, bevel=0.01)       # under the drawer
    box((4.95, 0.7, 0.05), (-0.4, 1.66, 0.885), material=top, bevel=0.01, name="ktop")
    for x in (-2.2, -1.1, 0.7, 1.7):
        box((0.02, 0.02, 0.78), (x, 1.365, 0.44), material=M("seam", "#24546e"), bevel=0)
        cylinder(0.018, 0.12, (x + 0.12, 1.35, 0.72), rot=(0, 90, 0), material=knob)
    # the open junk drawer (pulled out ~0.45 m)
    dz = 0.62
    dm = M("drawer", "#e9dcc4", rough=0.6)
    box((0.7, 0.62, 0.02), (0.0, 1.06, dz), material=dm, bevel=0.003, name="drawer_bot")
    for sx in (-0.34, 0.34):
        box((0.02, 0.62, 0.2), (sx, 1.06, dz + 0.1), material=dm, bevel=0.003)
    box((0.7, 0.02, 0.2), (0.0, 1.37, dz + 0.1), material=dm, bevel=0.003)
    box((0.78, 0.03, 0.26), (0.0, 0.74, dz + 0.1), material=cab, bevel=0.01, name="drawer_front")
    cylinder(0.018, 0.16, (0.0, 0.715, dz + 0.16), rot=(0, 90, 0), material=knob)
    rnd = random.Random(11)
    if drawer_cards:
        for k in range(16):
            gift_card((-0.2 + 0.4 * ((k * 0.37) % 1), 0.86 + 0.38 * ((k * 0.61) % 1), dz + 0.025 + 0.007 * k),
                      rot=(rnd.uniform(-8, 8), rnd.uniform(-8, 8), rnd.uniform(-50, 50)), w=0.19, i=k, name=f"dc{k}")
    # other junk: batteries, rubber bands, a key, a pen, takeout menu
    for k in range(3):
        cylinder(0.012, 0.05, (-0.25 + k * 0.03, 1.28, dz + 0.03), rot=(0, 90, 20), material=M("batt", "#30343c", metal=0.4, rough=0.3))
    for k in range(3):
        torus(0.03, 0.005, (0.24 - k * 0.02, 0.88 + k * 0.03, dz + 0.02 + k * 0.004), material=M("rb" + str(k), ["#e2313b", "#ffcf3a", "#3f8fe0"][k], rough=0.6))
    cylinder(0.006, 0.15, (0.1, 1.3, dz + 0.04), rot=(0, 90, -30), material=M("pen", "#3f8fe0", rough=0.3))
    box((0.18, 0.24, 0.004), (-0.22, 0.92, dz + 0.016), rot=(0, 0, 25), material=M("menu_p", "#f6e7b0", rough=0.7))
    # upper cabinets, window, fridge, props
    for x in (-2.4, -1.5, 1.0, 1.9):
        box((0.86, 0.36, 0.72), (x, 2.82, 2.1), material=cab, bevel=0.01)
        cylinder(0.014, 0.1, (x, 2.62, 1.82), rot=(0, 90, 0), material=knob)
    box((1.3, 0.12, 1.0), (-0.3, 3.02, 1.95), material=M("wframe", "#f4f1ea", rough=0.4), bevel=0.02)
    plane(1.15, 0.85, (-0.3, 2.97, 1.95), rot=(90, 0, 0), material=M("wlight", "#e8f2ff", emit="#e2eeff", emit_strength=1.8), name="window")
    box((1.3, 0.25, 0.06), (-0.3, 2.92, 1.44), material=M("snow", "#ffffff", rough=0.8), bevel=0.02)
    area_light((-0.3, 2.6, 2.0), (0.0, 0.5, 0.6), 300, 1.2, "#e6f0ff", "win")
    box((0.85, 0.75, 1.9), (2.75, 1.6, 0.95), material=M("fridge", "#eef0f2", rough=0.25, coat=0.4), bevel=0.04)
    box((0.03, 0.02, 0.5), (2.45, 1.22, 1.3), material=M("handle", "#b0b6bd", metal=0.8, rough=0.2), bevel=0.005)
    for k, col in enumerate(("#e2313b", "#ffcf3a", "#3f8fe0")):
        box((0.12, 0.01, 0.09), (2.65 + 0.15 * k, 1.22, 1.55 - 0.1 * k), material=M("mag" + col, col, rough=0.5), bevel=0.003)
    cylinder(0.05, 0.11, (-1.6, 1.75, 0.97), material=M("mug#e2313b", "#e2313b", rough=0.35))
    lathe([(0.0, 0.0), (0.22, 0.0), (0.26, 0.1), (0.0, 0.1)], loc=(1.3, 1.8, 0.91), material=M("bowl", "#f4f1ea", rough=0.3))
    for k in range(4):
        sphere(0.06, (1.2 + 0.07 * k, 1.8 + 0.03 * (k % 2), 1.0), material=M("fruit" + str(k % 2), ["#e2313b", "#ffb020"][k % 2], rough=0.3), seg=16)
    lathe([(0.0, 0), (0.1, 0.0), (0.12, 0.18), (0.0, 0.18)], loc=(-2.3, 1.8, 0.91), material=M("pot3", "#c8463a", rough=0.5))
    for k in range(5):
        a = k * 1.25
        sphere(0.09, (-2.3 + 0.06 * math.cos(a), 1.8 + 0.06 * math.sin(a), 1.17 + 0.04 * (k % 2)), scale=(1, 1, 1.3),
               material=M("leaf", "#3f9f55", rough=0.6, noise_bump=0.3), seg=12)
    string_lights(-2.8, 2.2, 2.92, 2.72, sag=0.12, n=18)
    # wall clock, calendar, toaster, kettle, hanging utensils
    cylinder(0.22, 0.04, (1.45, 2.99, 2.55), rot=(90, 0, 0), material=M("clock", "#f4f1ea", rough=0.4))
    torus(0.22, 0.025, (1.45, 2.97, 2.55), rot=(90, 0, 0), material=M("clockr", "#e2313b", rough=0.3))
    box((0.02, 0.01, 0.15), (1.45, 2.96, 2.61), material=M("hand", "#222222"), bevel=0)
    box((0.11, 0.01, 0.02), (1.49, 2.96, 2.55), material=M("hand", "#222222"), bevel=0)
    box((0.42, 0.01, 0.5), (-2.75, 2.99, 1.95), material=M("cal", "#f4f1ea", rough=0.6), bevel=0)
    box((0.42, 0.012, 0.12), (-2.75, 2.985, 2.14), material=M("calh", "#e2313b", rough=0.6), bevel=0)
    for r in range(3):
        for c in range(4):
            box((0.06, 0.012, 0.06), (-2.9 + c * 0.1, 2.985, 2.0 - r * 0.09), material=M("calc", "#d8d0c0"), bevel=0)
    box((0.3, 0.2, 0.2), (0.85, 1.8, 1.01), material=M("toaster", "#c9ccd2", metal=0.9, rough=0.2), bevel=0.04)
    lathe([(0.0, 0.0), (0.11, 0.0), (0.12, 0.12), (0.07, 0.24), (0.0, 0.25)], loc=(-0.95, 1.8, 0.91), material=M("kettle", "#e2313b", rough=0.3, coat=0.5))
    cylinder(0.008, 1.2, (-0.3, 2.95, 1.6), rot=(0, 90, 0), material=M("rail", "#b0b6bd", metal=0.8))
    for k in range(5):
        box((0.04, 0.01, 0.28), (-0.75 + k * 0.22, 2.94, 1.45), material=M("utn" + str(k % 2), ["#30343c", "#c98a4e"][k % 2], rough=0.4), bevel=0.005)
    cylinder(0.006, 0.5, (0.0, 0.6, 2.65), material=M("cord", "#111111"))
    lathe([(0.0, 0.0), (0.24, 0.0), (0.12, 0.18), (0.02, 0.2), (0.0, 0.2)], loc=(0.0, 0.6, 2.2), material=M("shade", "#ffcf3a", rough=0.35, coat=0.5))
    sphere(0.06, (0.0, 0.6, 2.21), material=M("pbulb", "#fff4d0", emit="#fff1c8", emit_strength=9), seg=16)
    area_light((0.0, -0.5, 2.8), (0, 1.0, 0.5), 650, 5.0, "#fff1dc", "top")
    area_light((2.2, -3.6, 2.0), (0, 1.2, 0.8), 380, 4.0, "#e4ecff", "fill")
    area_light((0.0, 0.6, 1.6), (0.0, 1.05, 0.6), 60, 0.8, "#ffe6c0", "drawerlight")
