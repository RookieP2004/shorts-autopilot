# Shared builder for 2026-12-13-a ("Does closing apps save battery?"): Judge Ved's courtroom (wood panels, raised bench
# with a gavel, witness stand, jury box, evidence table with a giant phone, the fictional COURT OF EVERYDAY MYTHS seal),
# a bedroom at night (bed, nightstand with a glowing phone, lamp, moonlit window), the phone's memory hall (shelves of
# paused app blocks under frost) and its storage warehouse (an app block hauled along a conveyor into a hot processor).
# All apps, icons, seals and signs are fictional. Exec'd by the shot scripts and assets.py (blendkit loaded).
import math, os, random
import bpy
from PIL import Image as _PI, ImageDraw as _PD, ImageFont as _PF

_KDIR = os.path.join(ROOT, "jobs/2026-12-13-a/assets")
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
    if path.lower().endswith(".png") and tex.image.channels == 4:
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        mix = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(tex.outputs["Alpha"], mix.inputs[0])
        nt.links.new(tr.outputs["BSDF"], mix.inputs[1])
        nt.links.new(em.outputs["Emission"], mix.inputs[2])
        nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    else:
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


# ------------------------------------------------------------------ textures (PIL, fictional)
APPS = [("cam", (255, 92, 120)), ("map", (90, 214, 144)), ("chat", (63, 169, 255)),
        ("music", (154, 107, 255)), ("play", (255, 138, 60)), ("mail", (255, 210, 90))]


def _glyph(d, kind, cx, cy, s, col=(255, 255, 255)):
    if kind == "cam":
        d.rounded_rectangle([cx - s, cy - s * 0.65, cx + s, cy + s * 0.7], radius=s * 0.2, outline=col, width=int(s * 0.16))
        d.ellipse([cx - s * 0.42, cy - s * 0.38, cx + s * 0.42, cy + s * 0.46], outline=col, width=int(s * 0.16))
    elif kind == "map":
        d.ellipse([cx - s * 0.6, cy - s * 0.95, cx + s * 0.6, cy + s * 0.25], fill=col)
        d.polygon([(cx - s * 0.5, cy - s * 0.1), (cx + s * 0.5, cy - s * 0.1), (cx, cy + s * 0.95)], fill=col)
        d.ellipse([cx - s * 0.22, cy - s * 0.57, cx + s * 0.22, cy - s * 0.13], fill=(0, 0, 0, 0) if False else (40, 120, 80))
    elif kind == "chat":
        d.rounded_rectangle([cx - s, cy - s * 0.75, cx + s, cy + s * 0.45], radius=s * 0.45, fill=col)
        d.polygon([(cx - s * 0.5, cy + s * 0.3), (cx - s * 0.1, cy + s * 0.3), (cx - s * 0.65, cy + s * 0.9)], fill=col)
    elif kind == "music":
        d.rectangle([cx - s * 0.35, cy - s * 0.85, cx - s * 0.2, cy + s * 0.55], fill=col)
        d.rectangle([cx + s * 0.55, cy - s * 0.95, cx + s * 0.7, cy + s * 0.4], fill=col)
        d.polygon([(cx - s * 0.35, cy - s * 0.85), (cx + s * 0.7, cy - s * 0.95), (cx + s * 0.7, cy - s * 0.6),
                   (cx - s * 0.35, cy - s * 0.5)], fill=col)
        d.ellipse([cx - s * 0.75, cy + s * 0.3, cx - s * 0.15, cy + s * 0.8], fill=col)
        d.ellipse([cx + s * 0.15, cy + s * 0.15, cx + s * 0.75, cy + s * 0.65], fill=col)
    elif kind == "play":
        d.polygon([(cx - s * 0.5, cy - s * 0.8), (cx + s * 0.8, cy), (cx - s * 0.5, cy + s * 0.8)], fill=col)
    elif kind == "mail":
        d.rectangle([cx - s, cy - s * 0.65, cx + s, cy + s * 0.65], outline=col, width=int(s * 0.16))
        d.line([(cx - s, cy - s * 0.65), (cx, cy + s * 0.1), (cx + s, cy - s * 0.65)], fill=col, width=int(s * 0.16))


def icon_tex(kind, col):
    def d_(im, d):
        W, H = im.size
        top = tuple(min(255, c + 40) for c in col)
        for y in range(H):
            t = y / H
            d.line([(0, y), (W, y)], fill=tuple(int(top[i] + (col[i] - top[i]) * t) for i in range(3)))
        _glyph(d, kind, W / 2, H / 2, W * 0.28)
    return _tex("icon_" + kind, (256, 256), d_)


def screen_tex():
    """A fictional home screen: dark gradient, a 4x5 grid of the made-up app icons, a clock, a battery bar."""
    def d_(im, d):
        W, H = im.size
        for y in range(H):
            t = y / H
            d.line([(0, y), (W, y)], fill=(int(30 + 40 * t), int(26 + 20 * t), int(80 + 70 * t)))
        d.text((W / 2, 150), "11:47", font=_font("Anton-Regular.ttf", 150), fill=(255, 255, 255), anchor="mm")
        d.rounded_rectangle([W - 150, 30, W - 60, 70], radius=8, outline=(255, 255, 255), width=5)
        d.rectangle([W - 142, 38, W - 112, 62], fill=(255, 92, 92))
        s, gap = 120, 64
        x0 = (W - (4 * s + 3 * gap)) / 2
        for r in range(5):
            for c in range(4):
                kind, col = APPS[(r * 4 + c) % len(APPS)]
                x, y = x0 + c * (s + gap), 330 + r * (s + 90)
                d.rounded_rectangle([x, y, x + s, y + s], radius=30, fill=col)
                _glyph(d, kind, x + s / 2, y + s / 2, s * 0.28)
    return _tex("screen", (720, 1520), d_)


def seal_tex():
    def d_(im, d):
        W, H = im.size
        d.ellipse([6, 6, W - 6, H - 6], fill=(196, 150, 60, 255))
        d.ellipse([40, 40, W - 40, H - 40], fill=(28, 46, 84, 255))
        d.ellipse([70, 70, W - 70, H - 70], outline=(230, 196, 110, 255), width=10)
        f = _font("Anton-Regular.ttf", 64)
        d.text((W / 2, H * 0.3), "COURT OF", font=f, fill=(240, 220, 160), anchor="mm")
        d.text((W / 2, H * 0.44), "EVERYDAY", font=f, fill=(240, 220, 160), anchor="mm")
        d.text((W / 2, H * 0.58), "MYTHS", font=_font("Anton-Regular.ttf", 96), fill=(255, 236, 180), anchor="mm")
        # scales of justice
        cx, cy = W / 2, H * 0.78
        d.line([(cx - 90, cy - 30), (cx + 90, cy - 30)], fill=(240, 220, 160), width=8)
        d.line([(cx, cy - 60), (cx, cy + 30)], fill=(240, 220, 160), width=8)
        for sx in (-90, 90):
            d.pieslice([cx + sx - 40, cy - 30, cx + sx + 40, cy + 30], 0, 180, fill=(240, 220, 160))
    return _tex("seal", (600, 600), d_, mode="RGBA", bg=(0, 0, 0, 0))


def plaque_tex(word, sub=None, col=(28, 46, 84)):
    def d_(im, d):
        W, H = im.size
        d.rectangle([0, 0, W, H], fill=col)
        d.rectangle([10, 10, W - 10, H - 10], outline=(214, 176, 90), width=8)
        d.text((W / 2, H / 2 - (24 if sub else 0)), word, font=_font("Anton-Regular.ttf", 110), fill=(255, 236, 190), anchor="mm")
        if sub:
            d.text((W / 2, H * 0.8), sub, font=_font("Poppins-ExtraBold.ttf", 34), fill=(214, 176, 90), anchor="mm")
    return _tex("plaque_" + word.lower().replace(" ", "_"), (900, 240), d_)


def moon_tex():
    def d_(im, d):
        W, H = im.size
        for y in range(H):
            t = y / H
            d.line([(0, y), (W, y)], fill=(int(16 + 30 * t), int(24 + 40 * t), int(64 + 70 * t)))
        rnd = random.Random(3)
        for _ in range(160):
            x, y, r = rnd.randint(0, W), rnd.randint(0, int(H * 0.7)), rnd.choice([1, 2, 2, 3])
            d.ellipse([x - r, y - r, x + r, y + r], fill=(230, 236, 255))
        d.ellipse([W * 0.62, H * 0.12, W * 0.62 + 120, H * 0.12 + 120], fill=(250, 244, 220))
        x = 0
        while x < W:
            w = rnd.randint(50, 120)
            h = rnd.randint(int(H * 0.12), int(H * 0.35))
            d.rectangle([x, H - h, x + w, H], fill=(20, 26, 48))
            for wy in range(H - h + 14, H - 8, 26):
                for wx in range(x + 8, x + w - 10, 20):
                    if rnd.random() < 0.3:
                        d.rectangle([wx, wy, wx + 8, wy + 12], fill=(255, 210, 130))
            x += w + rnd.randint(2, 12)
    return _tex("moon", (900, 1100), d_)


def poster_tex():
    def d_(im, d):
        W, H = im.size
        d.rectangle([0, 0, W, H], fill=(255, 210, 90))
        d.ellipse([W * 0.2, H * 0.18, W * 0.8, H * 0.18 + W * 0.6], fill=(255, 92, 120))
        d.text((W / 2, H * 0.78), "SPACE\nCAMP", font=_font("Anton-Regular.ttf", 120), fill=(28, 46, 84), anchor="mm", align="center")
    return _tex("poster", (500, 720), d_)


def circuit_tex():
    def d_(im, d):
        W, H = im.size
        d.rectangle([0, 0, W, H], fill=(14, 22, 44))
        rnd = random.Random(8)
        for _ in range(90):
            x, y = rnd.randrange(0, W, 32), rnd.randrange(0, H, 32)
            for _k in range(4):
                nx, ny = (x + rnd.choice([-1, 1]) * rnd.randint(1, 4) * 32, y) if rnd.random() < 0.5 else (x, y + rnd.choice([-1, 1]) * rnd.randint(1, 4) * 32)
                d.line([(x, y), (nx, ny)], fill=(40, 90, 150), width=4)
                x, y = nx, ny
            d.ellipse([x - 7, y - 7, x + 7, y + 7], fill=(90, 170, 255))
    return _tex("circuit", (1024, 1024), d_)


# ------------------------------------------------------------------ props
def app_block(kind, loc, size=0.42, face_rot=0.0, frost=False, name="app"):
    """A rounded app cube: coloured body with the icon on the face toward -Y (rotated about Z by face_rot).
    frost=True wraps it in a pale-blue frosted shell (a paused app)."""
    col = dict(APPS)[kind]
    hexcol = "#%02x%02x%02x" % col
    b = box((size, size, size), loc, rot=(0, 0, face_rot), material=M("app_" + kind, hexcol, rough=0.3, coat=0.7),
            bevel=size * 0.18, name=name)
    f = plane(size * 0.8, size * 0.8, (0, -size / 2 - 0.004, 0), rot=(90, 0, 0),
              material=_M.get("ic_" + kind) or _M.setdefault("ic_" + kind, mat("ic_" + kind, "#ffffff", rough=0.3, image=icon_tex(kind, col))),
              name=name + "_face")
    f.parent = b
    if frost:
        s = box((size * 1.16, size * 1.16, size * 1.16), (0, 0, 0), material=M("frost", "#dff0ff", rough=0.15, alpha=0.38,
                coat=0.8, emit="#bfe2ff", emit_strength=0.15), bevel=size * 0.22, name=name + "_frost")
        s.parent = b
    return b


def gavel(loc=(0, 0, 0), rot_z=0.0, name="gavel"):
    """A wooden gavel lying ready: returns the pivot empty (at the handle end) so a shot can swing it about X."""
    x, y, z = loc
    piv = empty((x, y, z), name=name + "_pivot")
    piv.rotation_euler = (0, 0, math.radians(rot_z))
    w = wood("#7a4a26", "#55311a", name="gavel_wood")
    handle = cylinder(0.022, 0.36, (0, 0.18, 0.0), rot=(90, 0, 0), material=w, name=name + "_handle")
    head = cylinder(0.055, 0.2, (0, 0.38, 0.0), rot=(0, 90, 0), material=w, bevel=0.01, name=name + "_head")
    for dx in (-0.085, 0.085):
        r = torus(0.052, 0.008, (dx, 0.38, 0), rot=(0, 90, 0), material=M("brass", "#d9a441", metal=1.0, rough=0.25), name=name + "_ring")
        r.parent = piv
    handle.parent = piv
    head.parent = piv
    return piv


def gavel_block(loc):
    lathe([(0.0, 0.0), (0.12, 0.0), (0.12, 0.04), (0.1, 0.05), (0.0, 0.05)], loc=loc,
          material=wood("#6a3e20", "#4a2a14", name="block_wood"), name="sound_block")


# ------------------------------------------------------------------ the courtroom
def courtroom(hdri=0.35, giant_phone=True):
    """x -4.2..4.2, y -5..4.2, floor z 0, ceiling 4.0. Bench at the back (top z 1.35, front face y 2.45), witness stand
    front-left of it, jury box on the right wall, evidence table front-centre-left (top z 0.78), railing at y -2.6."""
    world_hdri("studio", hdri, backdrop=None)
    world_color("#3a3328", 0.4)
    floorw = wood("#7a4a26", "#54321a", name="floor_wood", scale=3.0, rough=0.35)
    plane(9, 10, (0, -0.4, 0), material=floorw, name="floor")
    plane(1.5, 4.6, (0.3, -0.2, 0.006), material=M("runner", "#8f1f24", rough=0.9, noise_bump=0.2), name="runner")
    # walls: dark wood wainscot to 1.3 m, cream plaster above, crown moulding
    panel = wood("#6e4322", "#4c2c14", name="panel_wood", scale=4.0, rough=0.45)
    plaster = M("plaster", "#c9b48c", rough=0.85)
    for (sx, sy, sz, lx, ly) in ((8.6, 0.2, 4.0, 0, 4.3), (0.2, 9.6, 4.0, -4.3, -0.5), (0.2, 9.6, 4.0, 4.3, -0.5)):
        box((sx, sy, sz), (lx, ly, 2.0), material=plaster, bevel=0, name="wall")
    box((8.4, 0.08, 1.3), (0, 4.18, 0.65), material=panel, bevel=0.01, name="wains_b")
    box((0.08, 9.4, 1.3), (-4.18, -0.5, 0.65), material=panel, bevel=0.01, name="wains_l")
    box((0.08, 9.4, 1.3), (4.18, -0.5, 0.65), material=panel, bevel=0.01, name="wains_r")
    for k in range(-3, 4):                                              # raised panel strips on the back wainscot
        box((0.95, 0.04, 0.85), (k * 1.15, 4.12, 0.66), material=M("panel_in", "#7c4c27", rough=0.45), bevel=0.02)
    box((8.4, 0.14, 0.12), (0, 4.14, 1.32), material=M("rail_tr", "#4c2c14", rough=0.4), bevel=0.02)
    box((8.4, 0.2, 0.18), (0, 4.12, 3.88), material=M("crown", "#d9c9a8", rough=0.6), bevel=0.03)
    plane(8.6, 9.6, (0, -0.5, 4.0), rot=(180, 0, 0), material=M("ceil", "#b8a688", rough=0.9))
    # tall windows on the left wall with warm daylight
    for wy in (-2.6, 0.2, 2.6):
        box((0.1, 1.2, 2.2), (-4.17, wy, 2.45), material=M("winframe", "#3a2414", rough=0.4), bevel=0.02)
        plane(1.05, 2.05, (-4.11, wy, 2.45), rot=(90, 0, 90), material=M("winlight", "#fff3d6", emit="#fff0cc", emit_strength=1.6),
              name="window")
        area_light((-3.9, wy, 2.6), (0.5, wy + 0.5, 0.6), 450, 1.4, "#ffe7c0", "win")
    # the seal and two velvet drapes behind the bench
    plane(1.5, 1.5, (0, 4.05, 2.75), rot=(90, 0, 0), material=emit_image("seal", seal_tex(), 1.1), name="seal")
    for dx in (-1.6, 1.6):
        for k in range(6):
            cylinder(0.09, 2.9, (dx - 0.28 + k * 0.11, 4.02, 2.45), material=M("drape", "#8f1f24", rough=0.8, sss=0.05), verts=16)
    # the judge's bench on a platform
    box((3.6, 1.6, 0.3), (0, 3.25, 0.15), material=panel, bevel=0.02, name="platform")
    box((3.0, 0.75, 1.35), (0, 2.85, 0.675), material=panel, bevel=0.03, name="bench")
    box((3.2, 0.95, 0.07), (0, 2.85, 1.37), material=M("bench_top", "#4c2c14", rough=0.3, coat=0.5), bevel=0.02, name="bench_top")
    for dx in (-1.0, 0.0, 1.0):
        box((0.82, 0.04, 0.95), (dx, 2.46, 0.72), material=M("bench_panel", "#7c4c27", rough=0.45), bevel=0.02)
    plane(1.4, 0.37, (0, 2.435, 1.05), rot=(90, 0, 0), material=emit_image("plaque", plaque_tex("ORDER", "EVIDENCE DECIDES"), 0.9), name="plaque")
    box((0.9, 0.5, 1.5), (0, 3.55, 1.05), material=M("chair", "#5a1416", rough=0.6, sss=0.05), bevel=0.12, name="judge_chair")
    gavel_block((0.75, 2.75, 1.405))
    gv = gavel((0.45, 2.55, 1.45), rot_z=-25, name="gavel")
    # a brass desk lamp and a stack of files on the bench
    cylinder(0.08, 0.02, (-0.9, 2.8, 1.41), material=M("brass", "#d9a441", metal=1.0, rough=0.25))
    cylinder(0.012, 0.35, (-0.9, 2.8, 1.58), material=M("brass", "#d9a441", metal=1.0, rough=0.25))
    lathe([(0.0, 0.0), (0.22, 0.0), (0.14, 0.1), (0.0, 0.11)], loc=(-0.9, 2.72, 1.72), material=M("lampg", "#2f8f5a", rough=0.3, coat=0.6))
    for i in range(4):
        box((0.36, 0.26, 0.03), (-0.35, 2.85, 1.42 + i * 0.032), rot=(0, 0, i * 7 - 8),
            material=M("file" + str(i % 2), ["#f4efe2", "#e0c890"][i % 2], rough=0.7), bevel=0.003)
    # witness stand (front-left of the bench)
    box((1.0, 0.8, 1.05), (-2.5, 2.0, 0.53), material=panel, bevel=0.03, name="witness")
    box((1.1, 0.9, 0.06), (-2.5, 2.0, 1.07), material=M("bench_top", "#4c2c14", rough=0.3, coat=0.5), bevel=0.02)
    cylinder(0.012, 0.35, (-2.3, 1.8, 1.25), rot=(20, 0, 0), material=M("micm", "#1b1d24", metal=0.6, rough=0.3))
    sphere(0.035, (-2.3, 1.74, 1.42), material=M("micm", "#1b1d24", metal=0.6, rough=0.3), seg=16)
    # jury box on the right wall: low wall + two rows of chairs
    box((0.12, 3.2, 0.95), (2.75, 0.4, 0.48), material=panel, bevel=0.02, name="jury_wall")
    box((0.24, 3.3, 0.06), (2.75, 0.4, 0.98), material=M("bench_top", "#4c2c14", rough=0.3, coat=0.5), bevel=0.02)
    for row, (rx, rz) in enumerate(((3.25, 0.0), (3.8, 0.25))):
        if rz:
            box((0.6, 3.2, rz), (rx, 0.4, rz / 2), material=panel, bevel=0.01)
        for k in range(4):
            cy_ = -0.8 + k * 0.8
            box((0.45, 0.45, 0.08), (rx, cy_, rz + 0.48), material=M("seat", "#2f5a7a", rough=0.6), bevel=0.04)
            box((0.08, 0.45, 0.55), (rx + 0.22, cy_, rz + 0.78), material=M("seat", "#2f5a7a", rough=0.6), bevel=0.04)
    # evidence table front-centre-left with an EXHIBIT tent card and the giant phone on a stand
    top = wood("#8a5a34", "#62401f", name="table_wood")
    box((1.6, 0.8, 0.06), (-1.2, -0.7, 0.78), material=top, bevel=0.015, name="ev_table")
    for dx in (-0.72, 0.72):
        for dy in (-0.34, 0.34):
            cylinder(0.03, 0.76, (-1.2 + dx, -0.7 + dy, 0.38), material=M("tleg", "#4c2c14"), name="ev_leg")
    ph = None
    if giant_phone:
        box((0.5, 0.25, 0.04), (-1.15, -0.65, 0.83), material=M("stand", "#2b3247", rough=0.4, metal=0.5), bevel=0.01)
        ph, scr = phone((-1.15, -0.62, 1.2), rot=(-14, 0, 8), w=0.34, frame="#c9ccd4", screen_image=screen_tex(), name="giant_phone")
        tent = plane(0.36, 0.12, (-1.75, -0.95, 0.86), rot=(70, 0, 12), material=emit_image("exh", plaque_tex("EXHIBIT A"), 0.8))
    # the railing (the bar) and gallery pews either side of the aisle
    rail = M("rail", "#5a3418", rough=0.35, coat=0.4)
    for side in (-1, 1):
        box((3.0, 0.1, 0.08), (side * 2.6, -2.6, 0.92), material=rail, bevel=0.02)
        for k in range(9):
            cylinder(0.025, 0.88, (side * (1.2 + k * 0.33), -2.6, 0.45), material=rail, verts=12)
        for row in range(2):
            py = -3.4 - row * 0.9
            box((2.6, 0.45, 0.08), (side * 2.6, py, 0.46), material=top, bevel=0.02)
            box((2.6, 0.08, 0.5), (side * 2.6, py - 0.24, 0.75), material=top, bevel=0.02)
            for ex in (-1.2, 1.2):
                box((0.08, 0.5, 0.95), (side * 2.6 + ex, py - 0.02, 0.47), material=panel, bevel=0.02)
    # flags-free dressing: a coat stand and a plant by the jury box, pendant lights
    lathe([(0.0, 0), (0.24, 0.0), (0.28, 0.42), (0.0, 0.42)], loc=(3.6, 2.6, 0), material=M("pot", "#c8463a", rough=0.5))
    for k in range(7):
        a = k * 0.9
        sphere(0.26, (3.6 + 0.16 * math.cos(a), 2.6 + 0.16 * math.sin(a), 0.72 + 0.12 * (k % 3)), scale=(1, 1, 1.4),
               material=M("leaf", "#3f9f55", rough=0.6, noise_bump=0.3), seg=16)
    for (px, py) in ((-1.6, 0.6), (1.6, 0.6), (-1.6, -2.2), (1.6, -2.2)):
        cylinder(0.006, 0.9, (px, py, 3.55), material=M("cord", "#111111"))
        lathe([(0.0, 0.0), (0.26, 0.0), (0.14, 0.18), (0.02, 0.2), (0.0, 0.2)], loc=(px, py, 2.92),
              material=M("shade", "#2f5a3a", rough=0.4, coat=0.5))
        sphere(0.07, (px, py, 2.93), material=M("bulb", "#fff4d0", emit="#fff1c8", emit_strength=8), seg=16)
    # lights: warm key from the windows (above), soft top, warm bench spot, cool fill from the camera side
    area_light((0.0, -0.5, 3.9), (0, 0.5, 0), 650, 5.0, "#fff1dc", "top")
    spot_light((0.0, 0.8, 3.9), (0, 2.8, 1.4), power=1100, angle=45, color="#ffd8a0", name="bench_spot")
    area_light((2.5, -4.5, 2.4), (0, 1.0, 1.0), 500, 4.0, "#dfe6ff", "fill")
    return gv, ph


# ------------------------------------------------------------------ the bedroom at night
def bedroom(phone_on=True):
    """x -3..3, y -3..3, floor 0, ceiling 2.8. Bed against the back wall left of centre, nightstand right of it (top
    z 0.62) with the phone lying on it, window on the back wall right, poster on the left wall."""
    world_color("#1e2540", 0.5)
    plane(7, 7, (0, 0, 0), material=wood("#7a5a40", "#5a3e2a", name="bfloor", scale=3.0, rough=0.5), name="floor")
    lathe([(0.0, 0.0), (1.3, 0.0), (1.3, 0.01), (0.0, 0.01)], segments=64, loc=(-0.2, 0.6, 0.0),
          material=M("rug", "#3f6fb0", rough=0.95, noise_bump=0.3), subdiv=0, name="rug")
    wallm = M("bwall", "#5f6fa8", rough=0.85)
    box((6.4, 0.2, 2.9), (0, 3.1, 1.45), material=wallm, bevel=0)
    box((0.2, 6.4, 2.9), (-3.1, 0, 1.45), material=M("bwall2", "#55649c", rough=0.85), bevel=0)
    box((0.2, 6.4, 2.9), (3.1, 0, 1.45), material=M("bwall3", "#6878b0", rough=0.85), bevel=0)
    plane(6.4, 6.4, (0, 0, 2.85), rot=(180, 0, 0), material=M("bceil", "#3a4470", rough=0.9))
    # window with the moonlit city
    box((1.6, 0.1, 1.5), (1.7, 2.99, 1.65), material=M("wframe", "#f2f2f2", rough=0.5), bevel=0.02)
    plane(1.45, 1.35, (1.7, 2.93, 1.65), rot=(90, 0, 0), material=emit_image("moon", moon_tex(), 1.2), name="window")
    box((1.7, 0.2, 0.05), (1.7, 2.88, 0.88), material=M("sill", "#f2f2f2", rough=0.5), bevel=0.01)
    # bed
    box((1.7, 2.2, 0.32), (-0.9, 1.85, 0.2), material=wood("#a8743f", "#7a4e2a", name="bedframe"), bevel=0.03, name="bed")
    box((1.62, 2.1, 0.22), (-0.9, 1.85, 0.47), material=M("mattress", "#f4efe2", rough=0.8), bevel=0.08)
    box((1.68, 1.5, 0.12), (-0.9, 1.45, 0.6), material=M("duvet", "#ff8a5c", rough=0.85, noise_bump=0.2), bevel=0.06, name="duvet")
    for dx in (-0.45, 0.45):
        sphere(0.3, (-0.9 + dx, 2.62, 0.68), scale=(1.2, 0.6, 0.35), material=M("pillow", "#ffffff", rough=0.85), seg=24)
    box((1.8, 0.12, 1.1), (-0.9, 3.0, 0.55), material=wood("#8a5a34", "#62401f", name="headboard"), bevel=0.04)
    for k in range(15):
        t = k / 14
        sphere(0.035, (-2.2 + 3.0 * t, 3.0, 1.75 - 0.18 * math.sin(t * math.pi * 2) ** 2),
               material=M("fairy", "#ffd28a", emit="#ffc870", emit_strength=10), seg=10)
    # nightstand + lamp + the phone
    box((0.55, 0.5, 0.6), (0.4, 2.55, 0.3), material=wood("#c8955a", "#a06c3a", name="ns_wood"), bevel=0.03, name="nightstand")
    box((0.42, 0.02, 0.18), (0.4, 2.29, 0.38), material=M("drawer", "#a06c3a", rough=0.5), bevel=0.01)
    lathe([(0.0, 0.0), (0.1, 0.0), (0.06, 0.25), (0.0, 0.25)], loc=(0.55, 2.68, 0.6), material=M("lampbase", "#ffd25a", rough=0.3, coat=0.5))
    lathe([(0.0, 0.0), (0.2, 0.0), (0.13, 0.22), (0.0, 0.22)], loc=(0.55, 2.68, 0.85), material=M("lshade", "#fff0d0", rough=0.6,
          emit="#ffd8a0", emit_strength=2.5, sss=0.1))
    lamp = bpy.data.lights.new("lamp", "POINT")
    lamp.energy, lamp.color, lamp.shadow_soft_size = 220, (1.0, 0.78, 0.5), 0.25
    lo = bpy.data.objects.new("lamp", lamp)
    bpy.context.scene.collection.objects.link(lo)
    lo.location = (0.55, 2.68, 0.95)
    ph = scr = None
    if phone_on:
        ph, scr = phone((0.3, 2.45, 0.625), rot=(-90, 0, 12), w=0.075, frame="#2a2f3a", screen_image=screen_tex(), name="bed_phone")
    # dresser on the right wall, poster on the left wall, a chair with a hoodie
    box((0.5, 1.2, 0.9), (2.75, 0.4, 0.45), material=wood("#e8e0d0", "#c8beaa", name="dresser"), bevel=0.03)
    for k in range(3):
        box((0.02, 1.05, 0.22), (2.49, 0.4, 0.2 + k * 0.28), material=M("dknob", "#c8beaa", rough=0.5), bevel=0.01)
    plane(0.7, 1.0, (-2.99, 0.2, 1.6), rot=(90, 0, 90), material=mat("poster", "#ffffff", rough=0.6, image=poster_tex()))
    box((0.5, 0.5, 0.05), (2.2, -1.2, 0.45), material=M("chair", "#2b3247", rough=0.5), bevel=0.02)
    box((0.5, 0.05, 0.55), (2.2, -0.97, 0.72), material=M("chair", "#2b3247", rough=0.5), bevel=0.02)
    for dx in (-0.2, 0.2):
        for dy in (-0.2, 0.2):
            cylinder(0.02, 0.45, (2.2 + dx, -1.2 + dy, 0.22), material=M("chair", "#2b3247", rough=0.5))
    box((0.46, 0.2, 0.3), (2.2, -1.0, 0.62), rot=(10, 0, 4), material=M("hoodie", "#5ad690", rough=0.9), bevel=0.08)
    # lights: cool moonlight through the window, warm lamp, a soft lilac fill so nothing goes black
    area_light((1.7, 2.6, 1.8), (0.0, 0.0, 0.6), 420, 1.5, "#a8c4ff", "moonlight")
    area_light((0.0, -2.0, 2.7), (0, 1.0, 0), 380, 4.0, "#c9b8ff", "fill")
    area_light((-2.5, -2.5, 1.8), (0, 1.5, 0.8), 160, 3.0, "#ffd8b0", "warm_fill")
    return ph, scr


# ------------------------------------------------------------------ inside the phone: memory hall + storage
def memory_hall(length=16.0, seed=2):
    """A corridor along +Y (x -1.9..1.9) between two tall shelf racks full of frosted (paused) app blocks.
    Returns the list of blocks."""
    world_color("#0b1430", 0.6)
    plane(30, 40, (0, length / 2, 0), material=mat("hall_floor", "#ffffff", rough=0.35, image=circuit_tex()), name="floor")
    rnd = random.Random(seed)
    rack = M("rack", "#2b3a5e", rough=0.35, metal=0.6)
    blocks = []
    kinds = [k for k, _ in APPS]
    for side in (-1, 1):
        x = side * 1.75
        for lvl in range(5):
            z = 0.12 + lvl * 0.62
            box((0.7, length, 0.05), (x + side * 0.1, length / 2, z), material=rack, bevel=0.01)
            for k in range(int(length / 0.62)):
                y = 0.3 + k * 0.62
                if rnd.random() < 0.12:
                    continue
                b = app_block(rnd.choice(kinds), (x, y, z + 0.25), size=0.4, face_rot=-side * 90, frost=True, name=f"app_{side}_{lvl}_{k}")
                b.rotation_euler[1] = math.radians(rnd.uniform(-4, 4))
                blocks.append(b)
        for k in range(int(length / 2.5) + 1):
            box((0.08, 0.08, 3.2), (x + side * 0.42, k * 2.5, 1.6), material=rack, bevel=0.01)
    # glowing floor strips and a hanging sign
    for side in (-1, 1):
        box((0.06, length, 0.02), (side * 1.2, length / 2, 0.01), material=M("strip", "#3fa9ff", emit="#3fa9ff", emit_strength=6), bevel=0)
    sign = M("signm", "#9fd8ff", emit="#9fd8ff", emit_strength=5)
    box((2.8, 0.06, 0.62), (0, 7.0, 3.1), material=M("signbg", "#101a36", rough=0.4), bevel=0.02)
    text3d("MEMORY", 0.36, (0, 6.95, 3.18), material=sign, extrude=0.02)
    text3d("PAUSED APPS", 0.16, (0, 6.95, 2.9), material=M("signm2", "#ffd25a", emit="#ffd25a", emit_strength=4), extrude=0.01)
    plane(30, 40, (0, length / 2, 3.6), rot=(180, 0, 0), material=M("hall_ceil", "#0d1630", rough=0.9))
    plane(4.0, 3.6, (0, length + 0.3, 1.8), rot=(90, 0, 0), material=M("hall_end", "#2a4a8a", emit="#3a66b8", emit_strength=1.2))
    for k in range(6):
        area_light((0, 1.0 + k * 2.8, 3.4), (0, 1.0 + k * 2.8, 0), 260, 1.6, "#bfe0ff", f"hall{k}")
    area_light((0, -3, 2.0), (0, 4, 1.2), 400, 4, "#8fb8ff", "hall_fill")
    return blocks


def storage_and_cpu(dur=3.8):
    """Far end (y 7..14): the dark STORAGE warehouse with crates; a conveyor runs from y 12 to y 1.3; at the near end
    the processor chip (y 0, top z 0.3) whose core heats from blue to orange-red. Returns (conveyor y-range, chip core mat)."""
    world_color("#0b1226", 0.6)
    plane(40, 40, (0, 5, 0), material=mat("hall_floor", "#ffffff", rough=0.35, image=circuit_tex()), name="floor")
    rnd = random.Random(4)
    crate = M("crate", "#3a4870", rough=0.6)
    for k in range(60):
        x = rnd.choice([-1, 1]) * rnd.uniform(1.4, 4.5)
        y = rnd.uniform(7.0, 15.0)
        for h in range(rnd.randint(1, 4)):
            box((0.7, 0.7, 0.6), (x, y, 0.3 + h * 0.62), rot=(0, 0, rnd.uniform(-8, 8)), material=crate, bevel=0.03)
    box((5.0, 0.06, 0.8), (0, 15.5, 3.2), material=M("signbg", "#101a36", rough=0.4), bevel=0.02)
    text3d("STORAGE", 0.5, (0, 15.45, 3.2), material=M("ssign", "#ff8a5c", emit="#ff8a5c", emit_strength=5), extrude=0.02)
    # conveyor
    box((0.9, 11.2, 0.3), (0, 6.9, 0.15), material=M("conv", "#1b2236", rough=0.5, metal=0.4), bevel=0.02)
    box((0.8, 11.2, 0.02), (0, 6.9, 0.31), material=M("belt", "#2c2f38", rough=0.8, noise_bump=0.4), bevel=0)
    for k in range(23):
        cylinder(0.04, 0.95, (0, 1.4 + k * 0.5, 0.33), rot=(0, 90, 0), material=M("roller", "#8a93a8", metal=0.8, rough=0.3), verts=12)
    for side in (-1, 1):
        box((0.04, 11.2, 0.04), (side * 0.47, 6.9, 0.4), material=M("strip", "#3fa9ff", emit="#3fa9ff", emit_strength=4), bevel=0)
    # the processor chip
    box((2.4, 2.4, 0.22), (0, -0.4, 0.11), material=M("chip", "#1a1d24", rough=0.3, metal=0.5), bevel=0.04, name="chip")
    for side in range(4):
        for k in range(12):
            o = -1.05 + k * 0.19
            px, py = [(o, -1.68), (o, 0.88), (-1.28, o - 0.4), (1.28, o - 0.4)][side]
            box((0.07 if side < 2 else 0.24, 0.24 if side < 2 else 0.07, 0.04), (px, py, 0.04),
                material=M("pin", "#d9a441", metal=1.0, rough=0.25), bevel=0.005)
    core = mat("core", "#2a3a6a", rough=0.25, metal=0.3, emit="#3fa9ff", emit_strength=1.0)
    box((1.3, 1.3, 0.06), (0, -0.4, 0.25), material=core, bevel=0.02, name="core")
    text3d("CPU", 0.42, (0, -0.4, 0.3), rot=(0, 0, 0), material=M("cputxt", "#ffffff", rough=0.3), extrude=0.02)
    area_light((0, 4.0, 4.0), (0, 4.0, 0), 600, 8, "#9fb8ff", "top")
    area_light((-4, -4, 3), (0, 2, 0.5), 500, 5, "#c9d8ff", "fill")
    return core
