# Shared builder for 2026-12-10-a ("Why a sprinter can't win a marathon"): Teacher Ved runs a PE class at a bright school
# running track (red lanes, white lines, starting blocks, a FINISH arch, bleachers with coloured seats, a fictional
# SPRINT vs MARATHON scoreboard, floodlights, trees) and a sunny biology classroom (big chalkboard with drawn muscle
# fibres, wooden desks, windows, a clock, a leg-muscle poster), plus the inside of a muscle: a bundle of red (slow) and
# pale (fast) fibres. All boards, names and designs are fictional. Exec'd by shot scripts and assets.py (blendkit loaded).
import math, os, random
import bpy
from PIL import Image as _PI, ImageDraw as _PD, ImageFont as _PF, ImageFilter as _PFI

_KDIR = os.path.join(ROOT, "jobs/2026-12-10-a/assets")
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


def _tex(name, size, draw, bg=(20, 24, 40)):
    p = os.path.join(_KDIR, f"tex_{name}.png")
    if os.path.exists(p):
        return p
    os.makedirs(_KDIR, exist_ok=True)
    im = _PI.new("RGB", size, bg)
    draw(im, _PD.Draw(im))
    im.save(p)
    return p


# ------------------------------------------------------------------ textures (PIL, fictional)
LANES = 6
LANE_W = 1.22
TRACK_X = LANES * LANE_W / 2 + 0.4          # half width incl. kerb margin
TRACK_Y0, TRACK_Y1 = -14.0, 70.0


def track_tex():
    """Red-orange rubber with fine grain, white lane lines along the length (texture V = track Y)."""
    def d_(im, d):
        W, H = im.size
        rnd = random.Random(7)
        for _ in range(26000):
            x, y = rnd.randrange(W), rnd.randrange(H)
            v = rnd.randint(-18, 18)
            d.point((x, y), fill=(196 + v, 74 + v // 2, 52 + v // 3))
        im2 = im.filter(_PFI.GaussianBlur(0.6))
        im.paste(im2)
        d = _PD.Draw(im)
        total = 2 * TRACK_X
        for k in range(LANES + 1):
            xm = -LANES * LANE_W / 2 + k * LANE_W
            px = int((xm + TRACK_X) / total * W)
            d.rectangle([px - 3, 0, px + 3, H], fill=(246, 244, 238))
    return _tex("track", (512, 4096), d_, bg=(196, 74, 52))


def board_tex():
    def d_(im, d):
        W, H = im.size
        d.rounded_rectangle([10, 10, W - 10, H - 10], radius=40, fill=(14, 22, 44), outline=(255, 210, 90), width=14)
        d.text((W * 0.27, 150), "SPRINT", font=_font("Anton-Regular.ttf", 190), fill=(255, 120, 110), anchor="mm")
        d.text((W * 0.5, 150), "vs", font=_font("Poppins-ExtraBold.ttf", 90), fill=(255, 210, 90), anchor="mm")
        d.text((W * 0.74, 150), "MARATHON", font=_font("Anton-Regular.ttf", 170), fill=(110, 200, 255), anchor="mm")
        d.text((W * 0.27, 420), "9.58", font=_font("Anton-Regular.ttf", 240), fill=(255, 255, 255), anchor="mm")
        d.text((W * 0.74, 420), "2:00:35", font=_font("Anton-Regular.ttf", 200), fill=(255, 255, 255), anchor="mm")
        d.text((W * 0.27, 600), "100 M", font=_font("Poppins-ExtraBold.ttf", 66), fill=(235, 240, 255), anchor="mm")
        d.text((W * 0.74, 600), "42.2 KM", font=_font("Poppins-ExtraBold.ttf", 66), fill=(235, 240, 255), anchor="mm")
        d.line([(W / 2, 260), (W / 2, 640)], fill=(255, 210, 90), width=6)
    return _tex("board", (1800, 700), d_)


def banner_tex():
    def d_(im, d):
        W, H = im.size
        d.rectangle([0, 0, W, H], fill=(255, 255, 255))
        sq = H // 4
        for i in range(0, W, sq):
            for j in range(4):
                if (i // sq + j) % 2 == 0:
                    d.rectangle([i, j * sq, i + sq, j * sq + sq], fill=(24, 26, 36))
        d.rounded_rectangle([W * 0.25, 18, W * 0.75, H - 18], radius=24, fill=(240, 72, 60))
        d.text((W / 2, H / 2 + 4), "FINISH", font=_font("Anton-Regular.ttf", int(H * 0.62)), fill=(255, 255, 255), anchor="mm")
    return _tex("banner", (2000, 280), d_)


def chalk_tex():
    """Classroom chalkboard: a red slow fibre bundle and a pale fast one drawn in chalk, labels, a stick runner."""
    def d_(im, d):
        W, H = im.size
        rnd = random.Random(3)
        for _ in range(9000):                                  # chalk dust smudges
            x, y = rnd.randrange(W), rnd.randrange(H)
            v = rnd.randint(0, 14)
            d.point((x, y), fill=(34 + v, 72 + v, 58 + v))
        ch = (236, 240, 232)
        f = _font("Poppins-ExtraBold.ttf", 78)
        d.text((W / 2, 80), "MUSCLE FIBRES", font=f, fill=ch, anchor="mm")
        d.line([(W * 0.3, 128), (W * 0.7, 128)], fill=ch, width=5)
        # two bundles of circles (cross-sections)
        for cx, col, lab in ((W * 0.27, (240, 110, 110), "SLOW"), (W * 0.73, (250, 236, 214), "FAST")):
            d.ellipse([cx - 230, 200, cx + 230, 640], outline=ch, width=7)
            for k in range(26):
                a = rnd.random() * 6.283
                r = rnd.random() ** 0.5 * 170
                x, y = cx + r * math.cos(a), 420 + r * 1.0 * math.sin(a)
                d.ellipse([x - 30, y - 30, x + 30, y + 30], outline=col, width=6)
            d.text((cx, 720), lab, font=_font("Anton-Regular.ttf", 110), fill=col, anchor="mm")
        d.text((W / 2, 420), "vs", font=_font("Poppins-ExtraBold.ttf", 90), fill=(255, 214, 110), anchor="mm")
        d.text((W * 0.27, 830), "oxygen . all day", font=_font("Poppins-ExtraBold.ttf", 54), fill=ch, anchor="mm")
        d.text((W * 0.73, 830), "burst . 10 s", font=_font("Poppins-ExtraBold.ttf", 54), fill=ch, anchor="mm")
    return _tex("chalk", (2000, 900), d_, bg=(38, 78, 62))


def poster_tex():
    def d_(im, d):
        W, H = im.size
        d.rectangle([0, 0, W, H], fill=(250, 244, 228))
        d.text((W / 2, 70), "THE LEG", font=_font("Anton-Regular.ttf", 90), fill=(40, 50, 80), anchor="mm")
        # a simple stylised leg: thigh + calf shapes in muscle red
        d.rounded_rectangle([W * 0.36, 150, W * 0.64, 560], radius=90, fill=(214, 84, 84))
        d.rounded_rectangle([W * 0.39, 560, W * 0.6, 920], radius=70, fill=(196, 70, 74))
        d.rounded_rectangle([W * 0.36, 920, W * 0.72, 990], radius=30, fill=(240, 200, 170))
        for y in range(190, 900, 46):
            d.line([(W * 0.42, y), (W * 0.58, y + 20)], fill=(240, 140, 140), width=4)
        d.text((W / 2, 1060), "FIBRE TYPES", font=_font("Poppins-ExtraBold.ttf", 48), fill=(40, 50, 80), anchor="mm")
    return _tex("poster", (600, 1120), d_)


def clock_tex():
    def d_(im, d):
        W, H = im.size
        d.ellipse([4, 4, W - 4, H - 4], fill=(252, 250, 244), outline=(40, 44, 60), width=16)
        for k in range(12):
            a = k * math.pi / 6
            d.line([(W / 2 + 160 * math.sin(a), H / 2 - 160 * math.cos(a)), (W / 2 + 200 * math.sin(a), H / 2 - 200 * math.cos(a))],
                   fill=(40, 44, 60), width=10)
        d.line([(W / 2, H / 2), (W / 2 + 70, H / 2 - 90)], fill=(40, 44, 60), width=14)
        d.line([(W / 2, H / 2), (W / 2 - 20, H / 2 + 150)], fill=(40, 44, 60), width=9)
    return _tex("clock", (480, 480), d_)


# ------------------------------------------------------------------ the running track
def starting_block(x, y, name="block"):
    g = []
    base = M("blk_base", "#c9ced8", metal=0.7, rough=0.3)
    pad = M("blk_pad", "#2f6dff", rough=0.4, coat=0.4)
    g.append(box((0.12, 0.8, 0.05), (x, y - 0.4, 0.03), material=base, bevel=0.01, name=name))
    for k, (dy, h) in enumerate(((-0.15, 0.18), (-0.6, 0.24))):
        g.append(box((0.26, 0.06, h), (x, y + dy, h / 2 + 0.02), rot=(-35, 0, 0), material=pad, bevel=0.02))
    return g


def hurdle(x, y):
    w = M("hurdle_w", "#ffffff", rough=0.4)
    for s in (-1, 1):
        cylinder(0.025, 0.84, (x + s * 0.55, y, 0.42), material=M("hurdle_leg", "#c9ced8", metal=0.6, rough=0.3))
    box((1.16, 0.03, 0.14), (x, y, 0.8), material=w, bevel=0.01)
    box((0.38, 0.03, 0.14), (x, y, 0.8 + 0.0001), material=M("hurdle_r", "#f04a3c", rough=0.4), bevel=0.01)


def tree(x, y, s=1.0):
    cylinder(0.14 * s, 1.6 * s, (x, y, 0.8 * s), material=M("trunk", "#8a5a3c", rough=0.7))
    for dx, dz, r in ((0, 2.1, 1.0), (0.45, 1.75, 0.7), (-0.4, 1.8, 0.75)):
        sphere(r * s, (x + dx * s, y, dz * s), scale=(1, 1, 1.05), material=M("leaf", "#4fbf6a", rough=0.6, noise_bump=0.3), seg=32)


def track_stadium(hdri=0.4, blocks=True):
    world_hdri("studio", hdri, backdrop=(0.30, 0.60, 0.98))
    # sky dome tint + ground
    plane(400, 400, (0, 20, -0.02), material=M("grass", "#6cc65a", rough=0.8, noise_bump=0.15), name="ground")
    trk = mat("track", "#ffffff", rough=0.75, image=track_tex())
    plane(2 * TRACK_X, TRACK_Y1 - TRACK_Y0, (0, (TRACK_Y0 + TRACK_Y1) / 2, 0.0), material=trk, name="track")
    kerb = M("kerb", "#f6f4ee", rough=0.5)
    for s in (-1, 1):
        box((0.12, TRACK_Y1 - TRACK_Y0, 0.06), (s * (TRACK_X + 0.06), (TRACK_Y0 + TRACK_Y1) / 2, 0.03), material=kerb, bevel=0.01)
    # start + finish lines and lane numbers
    box((2 * TRACK_X - 0.8, 0.08, 0.004), (0, 0.0, 0.003), material=kerb, bevel=0)
    box((2 * TRACK_X - 0.8, 0.08, 0.004), (0, 30.0, 0.003), material=kerb, bevel=0)
    num = M("lane_num", "#ffffff", rough=0.5)
    for k in range(LANES):
        xm = -LANES * LANE_W / 2 + (k + 0.5) * LANE_W
        text3d(str(k + 1), 0.55, (xm, -1.1, 0.004), rot=(0, 0, 0), material=num, extrude=0.001, bevel=0)
        if blocks:
            starting_block(xm, 0.0, f"block{k}")
    for k in range(3):                                         # hurdles stacked off the track for detail
        hurdle(TRACK_X + 2.0, 6 + k * 0.4)
    # finish arch
    post = M("arch_post", "#2b3247", rough=0.35, coat=0.4)
    for s in (-1, 1):
        box((0.35, 0.35, 4.4), (s * (TRACK_X + 0.4), 30.0, 2.2), material=post, bevel=0.05)
    plane(2 * TRACK_X + 1.0, 1.0, (0, 29.9, 4.0), rot=(90, 0, 0), material=emit_image("banner", banner_tex(), 1.2), name="banner")
    box((2 * TRACK_X + 1.4, 0.3, 0.2), (0, 30.0, 4.6), material=post, bevel=0.03)
    # bleachers on the left: stepped concrete with coloured seats
    con = M("concrete", "#e6e1d6", rough=0.8)
    seat_cols = ["#ff5c78", "#3fa9ff", "#ffd25a", "#4fbf6a", "#ff9a3c"]
    for r in range(7):
        x = -(TRACK_X + 2.2 + r * 0.9)
        z = 0.25 + r * 0.55
        box((0.9, 60, z * 2), (x, 20, z), material=con, bevel=0.0)
        col = M("seat" + str(r % 5), seat_cols[r % 5], rough=0.35, coat=0.3)
        for k in range(-20, 64, 1):
            box((0.4, 0.42, 0.14), (x + 0.15, k * 0.6, z * 2 + 0.07), material=col, bevel=0.03)
    box((0.3, 60, 1.1), (-(TRACK_X + 1.6), 20, 0.55), material=M("wall_blue", "#2f6dff", rough=0.4), bevel=0.02)
    # scoreboard far end + floodlights
    box((9.6, 0.5, 4.0), (1.5, 74, 7.0), material=M("bezel", "#15172e", rough=0.3, metal=0.5), bevel=0.06)
    plane(9.2, 3.6, (1.5, 73.7, 7.0), rot=(90, 0, 0), material=emit_image("board", board_tex(), 1.5), name="board")
    for s in (-1, 1):
        cylinder(0.25, 6, (1.5 + s * 4.2, 74.2, 2.5), material=post)
    for (fx, fy) in ((-(TRACK_X + 9), 4), (-(TRACK_X + 9), 40), (TRACK_X + 8, 22), (TRACK_X + 8, 56)):
        cylinder(0.16, 16, (fx, fy, 8), material=M("pole", "#c9ced8", metal=0.6, rough=0.3))
        box((2.2, 0.4, 1.2), (fx, fy, 16.2), material=post, bevel=0.04)
        plane(2.0, 1.0, (fx, fy - 0.21, 16.2), rot=(90, 0, 0), material=M("flood", "#ffffff", emit="#fff6dc", emit_strength=6.0))
    # infield detail + trees beyond
    for (tx, ty, s) in ((TRACK_X + 4, 14, 1.2), (TRACK_X + 6, 34, 1.4), (TRACK_X + 5, 50, 1.3), (TRACK_X + 9, 26, 1.6),
                        (-2, 82, 2.0), (6, 84, 2.2), (-8, 80, 1.8), (12, 80, 1.7)):
        tree(tx, ty, s)
    for k in range(6):                                         # distant hills
        sphere(14, (-40 + k * 18, 130, -6), scale=(1.6, 0.6, 0.7), material=M("hill", "#8fcf8a", rough=0.9), seg=32)
    # sun: warm key from the left/back, cool sky fill
    sun = bpy.data.lights.new("sun", "SUN")
    sun.energy = 3.6
    sun.angle = math.radians(4)
    sun.color = (1.0, 0.95, 0.86)
    so = bpy.data.objects.new("sun", sun)
    bpy.context.scene.collection.objects.link(so)
    so.rotation_euler = (math.radians(52), math.radians(-28), math.radians(-35))
    area_light((6, -8, 6), (0, 6, 0.5), 1400, 10, "#cfe6ff", "fill")


# ------------------------------------------------------------------ the classroom
def desk(x, y, rot=0, name="sdesk"):
    top = wood("#c99a62", "#a8743f", name="desktop")
    leg = M("desk_leg", "#5a6378", metal=0.6, rough=0.3)
    g = [box((1.1, 0.6, 0.05), (x, y, 0.74), rot=(0, 0, rot), material=top, bevel=0.015, name=name)]
    for sx in (-0.48, 0.48):
        for sy in (-0.24, 0.24):
            g.append(cylinder(0.022, 0.72, (x + sx, y + sy, 0.36), material=leg))
    # chair
    seat = M("chair", "#3fa9ff", rough=0.35, coat=0.3)
    g.append(box((0.44, 0.42, 0.04), (x, y - 0.55, 0.45), material=seat, bevel=0.02))
    g.append(box((0.44, 0.04, 0.36), (x, y - 0.76, 0.66), rot=(-8, 0, 0), material=seat, bevel=0.02))
    for sx in (-0.18, 0.18):
        for sy in (-0.73, -0.37):
            g.append(cylinder(0.016, 0.45, (x + sx, y + sy, 0.22), material=leg))
    return g


def classroom():
    world_hdri("studio", 0.45, backdrop=(0.96, 0.92, 0.85))
    flr = wood("#c08a54", "#9a6538", name="floor", scale=3.0)
    plane(14, 16, (0, 2, 0), material=flr, name="cfloor")
    wall = M("cwall", "#f3e6cf", rough=0.8)
    wall2 = M("cwall2", "#e9d9bd", rough=0.8)
    box((14, 0.2, 4.2), (0, 6.0, 2.1), material=wall, bevel=0, name="backwall")
    box((0.2, 16, 4.2), (-4.6, 2, 2.1), material=wall2, bevel=0)
    box((0.2, 16, 4.2), (4.6, 2, 2.1), material=wall2, bevel=0)
    box((14, 0.1, 0.9), (0, 5.88, 0.45), material=M("dado", "#7fb8a8", rough=0.6), bevel=0)
    plane(14, 16, (0, 2, 4.2), rot=(180, 0, 0), material=M("cceil", "#fbf6ec", rough=0.8))
    # chalkboard with wooden frame + chalk tray
    frame = wood("#8a5a34", "#6c4226", name="bframe")
    box((5.2, 0.12, 2.3), (0, 5.88, 2.05), material=frame, bevel=0.03)
    plane(5.0, 2.1, (0, 5.81, 2.05), rot=(90, 0, 0), material=mat("chalk", "#ffffff", rough=0.9, image=chalk_tex()), name="board")
    box((5.0, 0.16, 0.06), (0, 5.74, 0.95), material=frame, bevel=0.01)
    for k, c in enumerate(("#ffffff", "#ffd25a", "#ff8a8a")):
        cylinder(0.015, 0.12, (-1.6 + k * 0.2, 5.72, 0.99), rot=(0, 90, 0), material=M("chalk" + str(k), c, rough=0.9))
    # poster + clock on the back wall
    plane(0.75, 1.4, (3.4, 5.89, 2.2), rot=(90, 0, 0), material=mat("poster", "#ffffff", rough=0.7, image=poster_tex()))
    plane(0.55, 0.55, (-3.3, 5.89, 3.2), rot=(90, 0, 0), material=mat("clock", "#ffffff", rough=0.5, image=clock_tex()))
    # windows on the left wall: bright light
    for k in range(3):
        y = -1.5 + k * 2.6
        plane(1.8, 2.0, (-4.48, y, 2.3), rot=(90, 0, 90), material=M("cwin", "#eef8ff", emit="#fff6e4", emit_strength=4.0))
        box((0.12, 1.9, 0.08), (-4.45, y, 1.25), material=M("sill", "#ffffff", rough=0.4), bevel=0.01)
    # teacher's desk (front right) + plant + globe
    tdesk = wood("#a8743f", "#7a4e2a", name="tdesk")
    box((1.8, 0.8, 0.8), (2.4, 4.4, 0.4), material=tdesk, bevel=0.03, name="tdesk")
    sphere(0.22, (2.9, 4.4, 1.15), material=M("globe", "#3fa9ff", rough=0.35, coat=0.4))
    cylinder(0.03, 0.15, (2.9, 4.4, 0.88), material=M("desk_leg", "#5a6378", metal=0.6, rough=0.3))
    for b, c in enumerate(("#ff5c78", "#ffd25a", "#4fbf6a")):
        box((0.3, 0.22, 0.06), (1.9, 4.4, 0.83 + b * 0.065), material=M("book" + str(b), c, rough=0.5), bevel=0.01)
    lathe([(0.0, 0), (0.26, 0.02), (0.3, 0.42), (0.24, 0.46), (0.0, 0.46)], loc=(-3.8, 5.2, 0), material=M("pot", "#ff8a5c", rough=0.5))
    sphere(0.55, (-3.8, 5.2, 1.05), scale=(1, 1, 1.3), material=M("leaf", "#4fbf6a", rough=0.6, noise_bump=0.3))
    # student desks in rows
    for r in range(3):
        for c in range(3):
            desk(-2.4 + c * 2.0, 2.4 - r * 1.8, name=f"sdesk{r}{c}")
    # lights
    area_light((-6, 1, 3.0), (0, 3, 1), 2600, 4, "#fff1dc", "key")
    area_light((3, -3, 3.5), (0, 4, 1.4), 900, 5, "#dfeeff", "fill")
    area_light((0, 3, 4.0), (0, 3, 0), 1200, 6, "#ffffff", "top")


# ------------------------------------------------------------------ inside the muscle
def fibre_bundle(n=34, length=30.0, seed=4, red_share=0.5, gold=False, sheath_on=True):
    """A bundle of long fibres along +Y inside a soft sheath: red = slow twitch, pale = fast twitch."""
    rnd = random.Random(seed)
    world_color("#e07a86", 0.8)
    sheath = mat("sheath", "#ffb3b0", rough=0.5, noise_bump=0.25, emit="#ff9a9a", emit_strength=0.25)
    if sheath_on:
        for k in range(0, int(length), 3):              # the sheath: soft rings wrapping the bundle (open towards the camera)
            torus(2.95, 0.22, (0, k + 0.2, 0), rot=(90, 0, 0), material=sheath)
    red = organic("#b8202e", name="slow")
    pale = organic("#f4d9c6", name="fast")
    stria = M("stria", "#ffe9a8", emit="#ffd25a", emit_strength=3.0) if gold else None
    placed = []
    tries = 0
    while len(placed) < n and tries < 4000:
        tries += 1
        a = rnd.random() * 6.283
        r = rnd.random() ** 0.6 * 2.6
        x, z = r * math.cos(a), r * math.sin(a)
        rad = 0.26 + rnd.random() * 0.1
        if any((x - px) ** 2 + (z - pz) ** 2 < (rad + pr + 0.04) ** 2 for px, pz, pr in placed):
            continue
        placed.append((x, z, rad))
        m = red if rnd.random() < red_share else pale
        cylinder(rad, length, (x, length / 2, z), rot=(90, 0, 0), material=m, verts=32, bevel=0, name="fibre")
        if gold and m is pale:
            for k in range(int(length / 0.9)):
                torus(rad + 0.004, 0.012, (x, 0.4 + k * 0.9, z), rot=(90, 0, 0), material=stria)
    area_light((-2.0, -1, 2.6), (0, 6, 0), 1100, 3, "#fff0e0", "key")
    area_light((2.2, 6, -2), (0, 6, 0), 700, 3, "#ffc4cc", "fill")
    area_light((0, -4, 0), (0, 6, 0), 500, 4, "#ffffff", "front")


# ------------------------------------------------------------------ props: chicken drumstick + breast (cooked)
def drumstick(loc=(0, 0, 0.3)):
    x, y, z = loc
    meat = mat("dark_meat", "#8a4a2a", rough=0.45, coat=0.4, noise_bump=0.25)
    bone = M("bone", "#f4ecdc", rough=0.4)
    sphere(0.42, (x, y, z), scale=(1.0, 1.0, 1.5), material=meat, seg=48)
    cone(0.3, 0.7, (x, y, z + 0.75), material=meat)
    cylinder(0.07, 0.6, (x, y, z + 1.25), material=bone)
    sphere(0.11, (x - 0.05, y, z + 1.56), material=bone, seg=24)
    sphere(0.11, (x + 0.06, y, z + 1.56), material=bone, seg=24)


def breast(loc=(0, 0, 0.3)):
    x, y, z = loc
    meat = mat("white_meat", "#f2dcc0", rough=0.5, coat=0.3, noise_bump=0.18)
    sear = mat("seared", "#d8a26a", rough=0.45, coat=0.4, noise_bump=0.2)
    sphere(0.6, (x, y, z), scale=(1.5, 0.9, 0.62), material=meat, seg=56)
    sphere(0.6, (x + 0.05, y - 0.02, z + 0.1), scale=(1.4, 0.82, 0.55), material=sear, seg=56)
