# Shared builder for 2026-12-14-a ("Your color printer may be signing every page"): Detective Ved's office (wood floor,
# green walls, blind-stripe light, desk with a banker's lamp, a corkboard case wall, a colour laser printer on a side
# table, filing cabinet, coat stand) and the QUICK COPY shop (checker floor, mint walls, a big office copier with its lid
# open, a second copier, counter with a till, shelves of paper reams, shop window). All money, brands, signs and screens
# are fictional ("NOT REAL MONEY"). Exec'd by the shot scripts and assets.py (blendkit loaded).
import math, os, random
import bpy
from PIL import Image as _PI, ImageDraw as _PD, ImageFont as _PF

_KDIR = os.path.join(ROOT, "jobs/2026-12-14-a/assets")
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


def kemit(m, t, v):
    """Keyframe a material's emission strength at time t (s)."""
    p = m.node_tree.nodes.get("Principled BSDF")
    inp = p.inputs["Emission Strength"] if p else [n for n in m.node_tree.nodes if n.type == "EMISSION"][0].inputs["Strength"]
    inp.default_value = v
    inp.keyframe_insert("default_value", frame=int(round(t * FPS)) + 1)


def klight(l, t, v):
    l.data.energy = v
    l.data.keyframe_insert("energy", frame=int(round(t * FPS)) + 1)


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
# the five "yellow 20s" that form the hidden ring pattern, as (u, v) in the bill texture (0..1, v from the top)
RINGS = [(0.60, 0.30), (0.665, 0.22), (0.70, 0.38), (0.765, 0.27), (0.735, 0.47)]


def bill_tex():
    """A cartoon play-money 'twenty': mint-green paper, guilloche lines, a lighthouse emblem, big 20s, the words
    NOT REAL MONEY across it, and little yellow 20s scattered (five of them in the ring pattern)."""
    def d_(im, d):
        W, H = im.size
        d.rectangle([0, 0, W, H], fill=(214, 232, 206))
        for k in range(0, W, 14):
            d.arc([k - 300, -200, k + 300, H + 200], 250, 290, fill=(186, 212, 180), width=2)
        d.rectangle([18, 18, W - 18, H - 18], outline=(58, 110, 78), width=10)
        d.rectangle([40, 40, W - 40, H - 40], outline=(96, 150, 110), width=3)
        # emblem: a little lighthouse in an oval
        cx, cy = int(W * 0.27), int(H * 0.5)
        d.ellipse([cx - 170, cy - 210, cx + 170, cy + 210], fill=(190, 220, 190), outline=(58, 110, 78), width=8)
        d.polygon([(cx - 45, cy + 140), (cx + 45, cy + 140), (cx + 24, cy - 90), (cx - 24, cy - 90)], fill=(58, 110, 78))
        for yy in (cy + 60, cy - 10):
            d.rectangle([cx - 38, yy, cx + 38, yy + 22], fill=(214, 232, 206))
        d.rectangle([cx - 34, cy - 140, cx + 34, cy - 90], fill=(240, 200, 90))
        d.polygon([(cx - 44, cy - 140), (cx + 44, cy - 140), (cx, cy - 185)], fill=(58, 110, 78))
        big = _font("Anton-Regular.ttf", 190)
        for (x, y) in ((110, 120), (W - 110, 120), (110, H - 130), (W - 110, H - 130)):
            d.text((x, y), "20", font=big, fill=(40, 90, 60), anchor="mm")
        d.text((W * 0.62, H * 0.13), "BANK OF NOWHERE", font=_font("PlayfairDisplaySC-Bold.ttf", 64), fill=(40, 90, 60), anchor="mm")
        d.text((W * 0.62, H * 0.86), "TWENTY  PLAY  DOLLARS", font=_font("PlayfairDisplaySC-Bold.ttf", 50), fill=(40, 90, 60),
               anchor="mm")
        # NOT REAL MONEY band
        d.rectangle([int(W * 0.46), int(H * 0.56), int(W * 0.9), int(H * 0.68)], fill=(226, 72, 77))
        d.text((W * 0.68, H * 0.62), "NOT REAL MONEY", font=_font("Anton-Regular.ttf", 66), fill=(255, 255, 255), anchor="mm")
        small = _font("Anton-Regular.ttf", 64)
        rnd = random.Random(7)
        spots = [(rnd.uniform(0.42, 0.95), rnd.uniform(0.2, 0.52)) for _ in range(5)] + RINGS
        for (u, v) in spots:
            d.text((u * W, v * H), "20", font=small, fill=(246, 196, 20), stroke_width=2, stroke_fill=(170, 120, 10), anchor="mm")
    return _tex("bill", (1600, 680), d_)


def letter_tex(dots=False):
    """A printed page: header bar and grey text lines (no real text). dots=True adds the faint yellow dot grid, drawn
    much bigger and brighter than real life (the shots say ENLARGED)."""
    def d_(im, d):
        W, H = im.size
        d.rectangle([0, 0, W, H], fill=(250, 249, 244))
        d.rectangle([90, 90, 520, 150], fill=(42, 60, 92))
        y = 230
        rnd = random.Random(3)
        while y < H - 140:
            d.rectangle([90, y, 90 + rnd.randint(500, W - 180), y + 18], fill=(150, 154, 162))
            y += 46 if rnd.random() > 0.12 else 92
        if dots:
            for gy in range(0, H, 260):
                for gx in range(0, W, 300):
                    for i in range(15):
                        for j in range(8):
                            if (i * 7 + j * 3 + gx // 300 + gy // 260) % 5 in (0, 2) or j == 0:
                                cx, cy = gx + 40 + i * 15, gy + 40 + j * 15
                                d.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=(246, 214, 60))
    return _tex("letter_dots" if dots else "letter", (1240, 1754), d_)


def screen_tex(kind):
    def d_(im, d):
        W, H = im.size
        if kind == "ready":
            d.rectangle([0, 0, W, H], fill=(18, 60, 52))
            d.text((W / 2, H * 0.42), "READY", font=_font("Anton-Regular.ttf", 150), fill=(120, 240, 180), anchor="mm")
            d.text((W / 2, H * 0.75), "PLACE ORIGINAL", font=_font("Oswald.ttf", 60), fill=(170, 230, 200), anchor="mm")
        else:
            d.rectangle([0, 0, W, H], fill=(120, 18, 26))
            d.ellipse([40, H / 2 - 80, 200, H / 2 + 80], outline=(255, 255, 255), width=16)
            d.line([(70, H / 2 - 55), (170, H / 2 + 55)], fill=(255, 255, 255), width=16)
            d.text((W * 0.6, H * 0.4), "CANNOT", font=_font("Anton-Regular.ttf", 120), fill=(255, 235, 235), anchor="mm")
            d.text((W * 0.6, H * 0.72), "COPY", font=_font("Anton-Regular.ttf", 120), fill=(255, 235, 235), anchor="mm")
    return _tex("screen_" + kind, (640, 360), d_)


def sign_tex():
    def d_(im, d):
        W, H = im.size
        d.rounded_rectangle([0, 0, W - 1, H - 1], radius=40, fill=(32, 58, 96))
        d.rounded_rectangle([14, 14, W - 15, H - 15], radius=30, outline=(255, 210, 90), width=8)
        d.text((W / 2, H * 0.43), "QUICK COPY", font=_font("Anton-Regular.ttf", 190), fill=(255, 236, 190), anchor="mm")
        d.text((W / 2, H * 0.8), "PRINT  ·  SCAN  ·  COPY", font=_font("Oswald.ttf", 64), fill=(140, 220, 210), anchor="mm")
    return _tex("sign", (1200, 360), d_)


def price_tex():
    def d_(im, d):
        W, H = im.size
        d.rectangle([0, 0, W, H], fill=(255, 246, 220))
        d.text((W / 2, 70), "PRICES", font=_font("Anton-Regular.ttf", 90), fill=(226, 72, 77), anchor="mm")
        f = _font("Oswald.ttf", 56)
        for i, (a, b) in enumerate((("B/W COPY", "10c"), ("COLOR", "50c"), ("SCAN", "FREE"))):
            d.text((40, 170 + i * 95), a, font=f, fill=(40, 50, 70), anchor="lm")
            d.text((W - 40, 170 + i * 95), b, font=f, fill=(40, 50, 70), anchor="rm")
    return _tex("prices", (520, 480), d_)


def cork_tex():
    """The case wall: cork with pinned cards (fictional), photos as plain shapes, red strings."""
    def d_(im, d):
        W, H = im.size
        rnd = random.Random(5)
        d.rectangle([0, 0, W, H], fill=(176, 128, 82))
        for _ in range(5000):
            x, y = rnd.randrange(W), rnd.randrange(H)
            c = rnd.choice([(150, 104, 62), (196, 150, 100), (160, 112, 70)])
            d.point((x, y), fill=c)
        d.rectangle([0, 0, W - 1, H - 1], outline=(92, 60, 34), width=26)
        f = _font("SpecialElite-Regular.ttf", 54)
        cards = [((150, 130), "CASE 014", (250, 246, 230)), ((560, 110), "FAKE $20", (255, 226, 120)),
                 ((260, 420), "COPY SHOP?", (250, 246, 230)), ((690, 400), "PRINTER?", (250, 246, 230)),
                 ((470, 640), "WHO? WHEN?", (190, 230, 255))]
        pins = []
        for (x, y), t, col in cards:
            w = 300
            d.rectangle([x, y, x + w, y + 130], fill=col, outline=(120, 110, 90), width=3)
            d.text((x + w / 2, y + 65), t, font=f, fill=(40, 40, 50), anchor="mm")
            pins.append((x + w / 2, y + 12))
        for a, b in ((0, 1), (1, 3), (0, 2), (2, 4), (3, 4)):
            d.line([pins[a], pins[b]], fill=(210, 40, 44), width=7)
        for p in pins:
            d.ellipse([p[0] - 14, p[1] - 14, p[0] + 14, p[1] + 14], fill=(226, 50, 50))
    return _tex("cork", (1100, 820), d_)


def checker_tex():
    def d_(im, d):
        W, H = im.size
        n = 12
        s = W // n
        for i in range(n):
            for j in range(n):
                d.rectangle([i * s, j * s, i * s + s, j * s + s], fill=(244, 236, 214) if (i + j) % 2 else (64, 128, 124))
    return _tex("checker", (1200, 1200), d_)


# ------------------------------------------------------------------ props
def copier(loc=(0, 0, 0), lid_open=True, screen="ready", name="copier"):
    """A floor-standing office copier (top z ~1.05). Returns dict: root, glass_z, screen planes, glass centre."""
    x, y, z = loc
    body = M("cop_body", "#e9ebee", rough=0.35, coat=0.3)
    grey = M("cop_grey", "#8b93a1", rough=0.4)
    dark = M("cop_dark", "#2b3140", rough=0.4)
    parts = []
    parts.append(box((1.05, 0.8, 0.62), (x, y, z + 0.33), material=body, bevel=0.03))            # cabinet
    for k in range(2):                                                                         # paper drawers
        parts.append(box((0.95, 0.03, 0.22), (x, y - 0.405, z + 0.18 + k * 0.26), material=M("cop_drawer", "#dfe2e8", rough=0.35), bevel=0.01))
        parts.append(box((0.3, 0.03, 0.04), (x, y - 0.43, z + 0.25 + k * 0.26), material=grey, bevel=0.01))
    parts.append(box((1.05, 0.8, 0.36), (x, y, z + 0.82), material=body, bevel=0.03))            # scanner body
    parts.append(box((0.6, 0.06, 0.06), (x - 0.1, y - 0.43, z + 0.7), material=dark, bevel=0.01))  # output slot
    parts.append(box((0.5, 0.36, 0.02), (x + 0.62, y, z + 0.72), rot=(0, -12, 0), material=grey, bevel=0.01))  # side tray
    gz = z + 1.0
    parts.append(box((0.78, 0.56, 0.012), (x - 0.06, y + 0.02, gz + 0.002), material=M("cop_glass", "#2c3a4a", rough=0.35), bevel=0.0))
    # control panel, tilted, front-right
    pan = box((0.34, 0.22, 0.05), (x + 0.38, y - 0.36, gz + 0.03), rot=(22, 0, 0), material=dark, bevel=0.01)
    parts.append(pan)
    scr = {}
    for kd in ("ready", "stop"):
        p = plane(0.22, 0.125, (x + 0.37, y - 0.37, gz + 0.06 + (0.001 if kd == "stop" else 0)), rot=(22, 0, 0),
                  material=emit_image("scr_" + kd + name, screen_tex(kd), 1.6), name=f"{name}_scr_{kd}")
        scr[kd] = p
        parts.append(p)
    if screen == "ready":
        scr["stop"].hide_render = True
    else:
        scr["ready"].hide_render = True
    for i in range(3):
        parts.append(cylinder(0.016, 0.012, (x + 0.29 + i * 0.05, y - 0.46, gz + 0.0), rot=(22, 0, 0),
                              material=M("btn" + str(i), ["#3ecf8e", "#ffd25a", "#e2484d"][i], rough=0.3), verts=16))
    # lid: hinged at the back edge
    hinge = empty((x - 0.06, y + 0.31, gz + 0.02), name + "_hinge")
    lid = box((0.84, 0.62, 0.06), (0, -0.31, 0.03), material=body, bevel=0.02, name=name + "_lid")
    lid.parent = hinge
    under = plane(0.78, 0.56, (0, -0.31, -0.002), rot=(180, 0, 0), material=M("lid_under", "#f4f5f7", rough=0.6))
    under.parent = hinge
    hinge.rotation_euler = (math.radians(-100 if lid_open else 0), 0, 0)
    parts.append(hinge)
    return {"root": None, "glass_z": gz + 0.01, "screen": scr, "glass": (x - 0.06, y + 0.02), "hinge": hinge}


def laser_printer(loc=(0, 0, 0), name="laser"):
    """A desktop colour laser printer (0.46 x 0.42 x 0.34) with an output tray at the front-top. Returns (root, tray_z)."""
    x, y, z = loc
    body = M("lp_body", "#f1f2f4", rough=0.35, coat=0.3)
    dark = M("lp_dark", "#30384a", rough=0.4)
    parts = [box((0.46, 0.42, 0.3), (x, y, z + 0.15), material=body, bevel=0.025),
             box((0.36, 0.3, 0.03), (x - 0.02, y - 0.02, z + 0.31), material=dark, bevel=0.01),
             box((0.3, 0.02, 0.04), (x - 0.02, y - 0.17, z + 0.29), material=dark, bevel=0.005),
             box((0.1, 0.05, 0.06), (x + 0.17, y - 0.19, z + 0.27), rot=(20, 0, 0), material=dark, bevel=0.008)]
    for i, c in enumerate(("#00b7eb", "#ff3fa4", "#ffd400", "#1b1b1b")):
        parts.append(box((0.035, 0.01, 0.02), (x - 0.15 + i * 0.045, y - 0.215, z + 0.08), material=M("ink" + c, c, rough=0.3), bevel=0.003))
    parts.append(sphere(0.008, (x + 0.2, y - 0.215, z + 0.2), material=M("lp_led", "#3dff8a", emit="#3dff8a", emit_strength=6), seg=12))
    return None, z + 0.33


def page(loc, rot=(0, 0, 0), dots=False, w=0.21, name="page"):
    return plane(w, w * 1.414, loc, rot, material=M("page_" + ("d" if dots else "p"), "#ffffff", rough=0.7,
                                                   image=letter_tex(dots)), name=name)


def magnifier(loc=(0, 0, 0), r=0.09, rot_z=0.0, name="mag"):
    x, y, z = loc
    rim = torus(r, r * 0.09, (0, 0, 0), material=M("mag_rim", "#d9a441", metal=1.0, rough=0.22))
    lens = cylinder(r * 0.97, 0.006, (0, 0, 0), material=M("mag_glass", "#d8ecff", rough=0.05, alpha=0.3, coat=1.0), verts=48)
    handle = cylinder(r * 0.16, r * 1.6, (r * 1.75, 0, 0), rot=(0, 90, 0), material=M("mag_handle", "#5a3418", rough=0.4, coat=0.5), verts=20)
    root = empty(loc, name)
    for p_ in (rim, lens, handle):
        p_.parent = root
    root.rotation_euler = (0, 0, math.radians(rot_z))
    return root


def bill(loc, rot=(0, 0, 0), w=0.156, bend=0.0, name="bill"):
    return banknote(bill_tex(), loc, rot, w, name, bend)


def ring_markers(bill_loc, w, h_ratio, z, t0=0.0, step=0.22, name="ring"):
    """Gold glowing rings around the five pattern 20s of a flat, unrotated bill centred at bill_loc."""
    h = w * h_ratio
    out = []
    for i, (u, v) in enumerate(RINGS):
        x = bill_loc[0] + (u - 0.5) * w
        y = bill_loc[1] + (0.5 - v) * h
        m = M(f"{name}_m{i}", "#ffcf3a", emit="#ffcf3a", emit_strength=0.0, rough=0.3)
        r = torus(w * 0.03, w * 0.0035, (x, y, z), material=m, name=f"{name}{i}")
        out.append((r, m))
    return out


# ------------------------------------------------------------------ sets
def office(hdri=0.3):
    """Detective Ved's office. x -3.5..3.5, y -4.5..3.5, floor z 0, ceiling 3.2. Desk centre (0.7, 1.5) top z 0.78;
    side table with the laser printer at (-1.9, 2.0) top z 0.72; corkboard on the back wall (y 3.45) centre x -0.3."""
    world_hdri("studio", hdri, backdrop=None)
    world_color("#2a2520", 0.35)
    plane(7.2, 8.4, (0, -0.5, 0), material=wood("#6b4426", "#4a2e18", name="off_floor", scale=3.0, rough=0.38), name="floor")
    plane(2.4, 1.6, (0.6, 0.9, 0.004), material=M("rug", "#5e2a36", rough=0.95, noise_bump=0.25), name="rug")
    wall = M("off_wall", "#3f5f52", rough=0.85)
    for (sx, sy, sz, lx, ly) in ((7.2, 0.2, 3.2, 0, 3.6), (0.2, 8.4, 3.2, -3.6, -0.5), (0.2, 8.4, 3.2, 3.6, -0.5)):
        box((sx, sy, sz), (lx, ly, 1.6), material=wall, bevel=0, name="wall")
    pnl = wood("#5a3a20", "#3e2614", name="off_panel", scale=4.0, rough=0.45)
    box((7.0, 0.06, 1.0), (0, 3.48, 0.5), material=pnl, bevel=0.01)
    box((0.06, 8.2, 1.0), (-3.48, -0.5, 0.5), material=pnl, bevel=0.01)
    box((0.06, 8.2, 1.0), (3.48, -0.5, 0.5), material=pnl, bevel=0.01)
    box((7.0, 0.1, 0.08), (0, 3.46, 1.02), material=M("off_rail", "#3e2614", rough=0.4), bevel=0.02)
    plane(7.2, 8.4, (0, -0.5, 3.2), rot=(180, 0, 0), material=M("off_ceil", "#cfc4ae", rough=0.9))
    # window on the left wall: warm late sun through blinds
    box((0.1, 1.6, 1.6), (-3.55, 1.0, 1.85), material=M("winframe", "#2a1a10", rough=0.4), bevel=0.02)
    plane(1.45, 1.45, (-3.49, 1.0, 1.85), rot=(90, 0, 90), material=M("winlight", "#ffe2b0", emit="#ffd9a0", emit_strength=2.2), name="window")
    for k in range(14):
        box((0.05, 1.5, 0.035), (-3.45, 1.0, 1.15 + k * 0.1), rot=(-25, 0, 0), material=M("slat", "#e8d8b8", rough=0.6), bevel=0.0)
    blinds((0.6, 1.6, 0.6), from_dir=(-1.0, -0.15, 0.55), dist=7.0, power=6500, color="#ffbf78", slats=46, gap=0.12, angle=30, size=8.0)
    # corkboard case wall
    box((2.3, 0.06, 1.72), (-0.3, 3.47, 1.95), material=M("cork_frame", "#3e2614", rough=0.4), bevel=0.02)
    plane(2.2, 1.64, (-0.3, 3.43, 1.95), rot=(90, 0, 0), material=M("cork", "#ffffff", rough=0.9, image=cork_tex()), name="cork")
    # desk + chair + lamp + papers
    top = wood("#7a4a26", "#54321a", name="desk_wood", scale=4.0, rough=0.3)
    box((1.9, 0.95, 0.06), (0.7, 1.5, 0.78), material=top, bevel=0.015, name="desk")
    for dx in (-0.85, 0.85):
        box((0.12, 0.85, 0.75), (0.7 + dx, 1.5, 0.375), material=pnl, bevel=0.01)
    box((1.6, 0.04, 0.5), (0.7, 1.95, 0.5), material=pnl, bevel=0.01)
    box((0.6, 0.55, 0.08), (0.7, 2.4, 0.48), material=M("chair", "#4a1e1a", rough=0.6, sss=0.05), bevel=0.04)
    box((0.6, 0.08, 0.75), (0.7, 2.66, 0.9), material=M("chair", "#4a1e1a", rough=0.6, sss=0.05), bevel=0.06)
    cylinder(0.08, 0.02, (1.35, 1.7, 0.82), material=M("brass", "#d9a441", metal=1.0, rough=0.25))
    cylinder(0.012, 0.32, (1.35, 1.7, 0.97), material=M("brass", "#d9a441", metal=1.0, rough=0.25))
    lathe([(0.0, 0.0), (0.2, 0.0), (0.13, 0.09), (0.0, 0.1)], loc=(1.35, 1.62, 1.1), material=M("lampg", "#2f8f5a", rough=0.3, coat=0.6))
    sphere(0.04, (1.35, 1.62, 1.1), material=M("bulb", "#fff4d0", emit="#fff1c8", emit_strength=10), seg=16)
    spot_light((1.35, 1.6, 1.08), (1.0, 1.35, 0.8), power=90, angle=70, color="#ffd8a0", name="lamp_spot")
    page((0.45, 1.4, 0.815), (0, 0, 8), dots=False, w=0.3, name="desk_page")
    box((0.34, 0.25, 0.03), (0.05, 1.6, 0.825), rot=(0, 0, -12), material=M("folder", "#e0c890", rough=0.7), bevel=0.004)
    magnifier((0.85, 1.25, 0.825), r=0.07, rot_z=-30, name="desk_mag")
    cylinder(0.045, 0.1, (1.6, 1.3, 0.86), material=M("mug", "#e2484d", rough=0.4))
    # side table with the colour laser printer
    box((0.8, 0.6, 0.05), (-1.9, 2.0, 0.72), material=top, bevel=0.01, name="side_table")
    for dx in (-0.35, 0.35):
        for dy in (-0.25, 0.25):
            cylinder(0.025, 0.7, (-1.9 + dx, 2.0 + dy, 0.35), material=M("tleg", "#3e2614"))
    lp, trayz = laser_printer((-1.9, 2.05, 0.745), name="office_printer")
    # filing cabinet + coat stand with a hat + plant
    box((0.55, 0.6, 1.3), (2.75, 2.8, 0.65), material=M("cab", "#6d7a84", rough=0.35, metal=0.4), bevel=0.02)
    for k in range(3):
        box((0.5, 0.02, 0.36), (2.75, 2.49, 0.25 + k * 0.42), material=M("cabd", "#7d8a94", rough=0.35, metal=0.4), bevel=0.01)
        box((0.14, 0.03, 0.03), (2.75, 2.47, 0.36 + k * 0.42), material=M("brass", "#d9a441", metal=1.0, rough=0.25), bevel=0.005)
    cylinder(0.025, 1.8, (-2.9, 3.0, 0.9), material=M("tleg", "#3e2614"))
    cylinder(0.25, 0.03, (-2.9, 3.0, 0.02), material=M("tleg", "#3e2614"))
    cylinder(0.17, 0.12, (-2.9, 3.0, 1.86), material=M("fedora", "#4a3a2a", rough=0.6))
    cylinder(0.25, 0.015, (-2.9, 3.0, 1.8), material=M("fedora", "#4a3a2a", rough=0.6))
    lathe([(0.0, 0), (0.22, 0.0), (0.26, 0.4), (0.0, 0.4)], loc=(3.0, 0.8, 0), material=M("pot", "#c8463a", rough=0.5))
    for k in range(7):
        a = k * 0.9
        sphere(0.24, (3.0 + 0.15 * math.cos(a), 0.8 + 0.15 * math.sin(a), 0.68 + 0.12 * (k % 3)), scale=(1, 1, 1.4),
               material=M("leaf", "#3f9f55", rough=0.6, noise_bump=0.3), seg=16)
    # ceiling pendant + lights
    cylinder(0.006, 0.8, (1.7, 0.0, 2.8), material=M("cord", "#111111"))
    lathe([(0.0, 0.0), (0.3, 0.0), (0.16, 0.2), (0.02, 0.22), (0.0, 0.22)], loc=(1.7, 0.0, 2.18), material=M("shade", "#2f5a3a", rough=0.4, coat=0.5))
    sphere(0.07, (1.7, 0.0, 2.19), material=M("bulb", "#fff4d0", emit="#fff1c8", emit_strength=8), seg=16)
    area_light((0.3, 0.2, 3.1), (0.3, 1.0, 0), 380, 4.0, "#ffe9cc", "top")
    area_light((2.6, -4.0, 2.2), (0, 1.5, 1.0), 420, 4.0, "#cfdcff", "fill")
    return lp, trayz


def copy_shop(hdri=0.4, lid_open=True, screen="ready"):
    """The QUICK COPY shop. x -4..4, y -5..4, ceiling 3.4. Copier A centre (-1.2, 2.4) (glass z ~1.01), copier B (1.0, 3.0),
    counter on the right (x 2.9, y -0.5..1.9), paper shelves on the back-right wall, window on the left wall."""
    world_hdri("studio", hdri, backdrop=None)
    world_color("#dfe8ee", 0.45)
    plane(8.2, 9.2, (0, -0.5, 0), material=M("shop_floor", "#ffffff", rough=0.3, coat=0.4, image=checker_tex()), name="floor")
    wall = M("shop_wall", "#a9dccd", rough=0.85)
    wall2 = M("shop_wall2", "#f3c59c", rough=0.85)
    box((8.2, 0.2, 3.4), (0, 4.1, 1.7), material=wall, bevel=0, name="wall_b")
    box((0.2, 9.2, 3.4), (-4.1, -0.5, 1.7), material=wall, bevel=0, name="wall_l")
    box((0.2, 9.2, 3.4), (4.1, -0.5, 1.7), material=wall2, bevel=0, name="wall_r")
    box((8.0, 0.06, 0.12), (0, 3.98, 0.06), material=M("skirt", "#ffffff", rough=0.4), bevel=0.01)
    plane(8.2, 9.2, (0, -0.5, 3.4), rot=(180, 0, 0), material=M("shop_ceil", "#f4f1ea", rough=0.9))
    # sign + price board on the back wall
    plane(2.4, 0.72, (1.3, 3.98, 2.75), rot=(90, 0, 0), material=emit_image("sign", sign_tex(), 1.0), name="sign")
    plane(0.62, 0.57, (2.6, 3.98, 1.9), rot=(90, 0, 0), material=emit_image("prices", price_tex(), 0.9), name="prices")
    # shop window on the left wall with daylight
    for wy in (-2.2, 0.6):
        box((0.12, 2.0, 2.0), (-4.05, wy, 1.6), material=M("wframe", "#2f5a7a", rough=0.4), bevel=0.02)
        plane(1.85, 1.85, (-3.98, wy, 1.6), rot=(90, 0, 90), material=M("wlight", "#e8f6ff", emit="#eaf6ff", emit_strength=1.8), name="window")
        area_light((-3.8, wy, 1.8), (0.5, wy + 0.5, 0.5), 520, 1.8, "#f0f6ff", "win")
    # copiers
    ca = copier((-1.2, 2.4, 0), lid_open=lid_open, screen=screen, name="copierA")
    copier((1.0, 3.1, 0), lid_open=False, screen="ready", name="copierB")
    # paper-ream shelves on the right wall
    sh = M("shelf", "#ffffff", rough=0.4)
    for k in range(3):
        box((0.45, 1.8, 0.04), (3.78, 2.5, 0.8 + k * 0.55), material=sh, bevel=0.005)
        for j in range(6):
            col = ["#ff8a8a", "#ffd25a", "#8fd3ff", "#9be59b", "#ffffff", "#c9a2ff"][(j + k) % 6]
            box((0.3, 0.24, 0.16), (3.75, 1.75 + j * 0.29, 0.9 + k * 0.55), material=M("ream" + col, col, rough=0.6), bevel=0.01)
    # counter with a till, a paper cutter and a bell
    box((0.8, 2.4, 1.0), (2.9, 0.2, 0.5), material=M("counter", "#2f5a7a", rough=0.4), bevel=0.02, name="counter")
    box((0.9, 2.5, 0.05), (2.9, 0.2, 1.02), material=M("ctop", "#f4efe2", rough=0.3, coat=0.5), bevel=0.01)
    box((0.35, 0.3, 0.18), (2.95, 0.9, 1.14), material=M("till", "#30384a", rough=0.4), bevel=0.02)
    box((0.3, 0.02, 0.14), (2.9, 0.75, 1.26), rot=(-20, 0, 0), material=M("till_scr", "#7fe9c0", emit="#7fe9c0", emit_strength=1.5), bevel=0.005)
    box((0.5, 0.4, 0.03), (2.9, -0.4, 1.06), material=M("cutter", "#dfe2e8", rough=0.4), bevel=0.005)
    lathe([(0.0, 0.0), (0.06, 0.0), (0.05, 0.05), (0.0, 0.07)], loc=(2.75, -0.95, 1.045), material=M("bell", "#d9a441", metal=1.0, rough=0.2))
    # plants + a bin + pendant lights
    for (px, py) in ((-3.4, 3.3), (3.4, -3.0)):
        lathe([(0.0, 0), (0.24, 0.0), (0.28, 0.45), (0.0, 0.45)], loc=(px, py, 0), material=M("pot2", "#ffffff", rough=0.4))
        for k in range(7):
            a = k * 0.9
            sphere(0.26, (px + 0.16 * math.cos(a), py + 0.16 * math.sin(a), 0.75 + 0.12 * (k % 3)), scale=(1, 1, 1.4),
                   material=M("leaf", "#3f9f55", rough=0.6, noise_bump=0.3), seg=16)
    cylinder(0.2, 0.5, (0.2, 2.6, 0.25), material=M("bin", "#ffd25a", rough=0.4), verts=32)
    # framed prints and a waiting bench with a stack of flyers
    for (fx, fz, col) in ((-2.9, 1.9, "#ff8a8a"), (-0.3, 1.75, "#8fd3ff")):
        box((0.8, 0.05, 0.6), (fx, 3.98, fz), material=M("pframe", "#2f5a7a", rough=0.4), bevel=0.01)
        plane(0.7, 0.5, (fx, 3.95, fz), rot=(90, 0, 0), material=M("print" + col, col, rough=0.6, noise_bump=0.4))
        sphere(0.12, (fx - 0.1, 3.93, fz + 0.03), scale=(1, 0.2, 1), material=M("psun", "#ffd25a", rough=0.5))
    box((1.6, 0.45, 0.08), (-3.6, -0.8, 0.45), rot=(0, 0, 90), material=M("bench", "#ff8a3c", rough=0.5), bevel=0.03)
    for dy in (-0.6, 0.6):
        box((0.4, 0.06, 0.45), (-3.6, -0.8 + dy, 0.22), material=M("benchleg", "#30384a"), bevel=0.01)
    for k in range(4):
        box((0.3, 0.22, 0.02), (-3.55, -1.1 + k * 0.05, 0.5 + k * 0.02), rot=(0, 0, 80 + k * 9),
            material=M("flyer" + str(k), ["#ffffff", "#ffd25a", "#8fd3ff", "#ff8a8a"][k], rough=0.6), bevel=0.002)
    for (px, py) in ((-2.4, 1.0), (0.0, 1.0), (-1.4, -2.0), (1.2, -2.0)):
        cylinder(0.006, 0.7, (px, py, 3.05), material=M("cord", "#111111"))
        lathe([(0.0, 0.0), (0.28, 0.0), (0.14, 0.2), (0.02, 0.22), (0.0, 0.22)], loc=(px, py, 2.48),
              material=M("shade2", "#ff8a3c", rough=0.4, coat=0.5))
        sphere(0.07, (px, py, 2.49), material=M("bulb", "#fff4d0", emit="#fff1c8", emit_strength=8), seg=16)
    area_light((0.0, 0.0, 3.3), (0, 0.8, 0), 700, 6.0, "#fff6ea", "top")
    area_light((2.6, -4.6, 2.2), (0, 1.5, 1.0), 450, 4.0, "#e4ecff", "fill")
    return ca


# ------------------------------------------------------------------ the hidden yellow dots (drawn ENLARGED)
def dots_tex():
    """Transparent overlay: blocks of 15 x 8 yellow dots (a fixed marker row plus a coded pattern), repeated over the page.
    Real dots are ~0.1 mm; these are drawn huge so they can be seen (the shots say ENLARGED)."""
    def d_(im, d):
        W, H = im.size
        for by in range(0, H - 300, 330):
            for bx in range(0, W - 500, 560):
                for i in range(15):
                    for j in range(8):
                        if j == 0 or (i * 5 + j * 3 + bx // 560 * 2 + by // 330) % 4 in (0, 3):
                            cx, cy = bx + 40 + i * 32, by + 40 + j * 32
                            d.ellipse([cx - 10, cy - 10, cx + 10, cy + 10], fill=(255, 176, 0, 255))
    return _tex("dots", (1240, 1754), d_, mode="RGBA", bg=(0, 0, 0, 0))


def emit_alpha(name, path, strength=0.0):
    """Emission from a transparent PNG (alpha cut-out), strength keyable with kemit()."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != "OUTPUT_MATERIAL":
            nt.nodes.remove(n)
    out = [n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"][0]
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(path)
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = strength
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    # visible only where the dot is AND the strength is up: alpha * clamp(strength)
    mth = nt.nodes.new("ShaderNodeMath")
    mth.operation = "MULTIPLY"
    mth.use_clamp = True
    val = nt.nodes.new("ShaderNodeValue")
    nt.links.new(tex.outputs["Color"], em.inputs["Color"])
    nt.links.new(tex.outputs["Alpha"], mth.inputs[0])
    nt.links.new(em.inputs["Strength"].links[0].from_socket if em.inputs["Strength"].links else val.outputs[0], mth.inputs[1])
    nt.links.new(mth.outputs[0], mix.inputs[0])
    nt.links.new(tr.outputs["BSDF"], mix.inputs[1])
    nt.links.new(em.outputs["Emission"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    m["_val"] = val.name
    return m


def kdots(m, t, v):
    """Keyframe the dots overlay: v 0 = invisible, 1 = fully shown (glow strength follows)."""
    nt = m.node_tree
    val = nt.nodes[m["_val"]]
    em = [n for n in nt.nodes if n.type == "EMISSION"][0]
    f = int(round(t * FPS)) + 1
    val.outputs[0].default_value = min(1.0, v)
    val.outputs[0].keyframe_insert("default_value", frame=f)
    em.inputs["Strength"].default_value = 1.3 * v
    em.inputs["Strength"].keyframe_insert("default_value", frame=f)


def dots_overlay(loc, rot, w, name="dots"):
    m = emit_alpha(name + "_m", dots_tex())
    o = plane(w, w * 1.414, loc, rot, material=m, name=name)
    return o, m
