# Shared builder for 2026-12-11-a ("Why did 2026 fly by?"): Captain Ved's flight deck (two seats, yokes, a centre
# pedestal with throttles, glowing displays incl. a fictional YEAR 2026 screen, an overhead switch panel, windows onto a
# bright sky over a cloud deck), the memory archive (the 11-28-b library re-dressed: packed colourful shelves on the
# "AGE 7" side, sparse grey shelves on the "AGE 40" side, ledger "MEMORIES 2026"), a long memory shelf for the dolly shot
# and the "life cake" (a year as a slice of your life). All designs, screens and names are fictional.
# Exec'd by shot scripts and assets.py (blendkit loaded).
import math, os, random
import bpy
from PIL import Image as _PI, ImageDraw as _PD, ImageFont as _PF, ImageFilter as _PFI

exec(open(os.path.join(ROOT, "jobs/2026-11-28-b/shots/emukit.py")).read())

_KDIR = os.path.join(ROOT, "jobs/2026-12-11-a/assets")


def _font(name, size):
    return _PF.truetype(os.path.join(ROOT, "fonts", name), size)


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


def _tex(name, size, draw, bg=(14, 20, 34)):
    p = os.path.join(_KDIR, f"tex_{name}.png")
    if os.path.exists(p):
        return p
    os.makedirs(_KDIR, exist_ok=True)
    im = _PI.new("RGB", size, bg)
    draw(im, _PD.Draw(im))
    im.save(p)
    return p


def _ctext(d, cx, y, t, f, fill):
    w = d.textlength(t, font=f)
    d.text((cx - w / 2, y), t, font=f, fill=fill)


# ------------------------------------------------------------------ textures
def year_tex():
    def d_(im, d):
        W, H = im.size
        d.rectangle([10, 10, W - 10, H - 10], outline=(70, 110, 160), width=6)
        _ctext(d, W / 2, 40, "YEAR", _font("Oswald.ttf", 70), (140, 200, 255))
        _ctext(d, W / 2, 120, "2026", _font("Anton-Regular.ttf", 230), (255, 210, 90))
        d.rounded_rectangle([70, 430, W - 70, 480], 12, outline=(140, 200, 255), width=5)
        d.rounded_rectangle([78, 438, 78 + int((W - 156) * 0.95), 472], 8, fill=(90, 220, 140))
        _ctext(d, W / 2, 500, "95% DONE", _font("Oswald.ttf", 56), (140, 200, 255))
    return _tex("year", (640, 600), d_)


def pfd_tex():
    def d_(im, d):
        W, H = im.size
        d.rectangle([0, 0, W, H // 2 + 20], fill=(52, 130, 220))
        d.rectangle([0, H // 2 + 20, W, H], fill=(150, 96, 50))
        d.line([(0, H // 2 + 20), (W, H // 2 + 20)], fill=(255, 255, 255), width=5)
        for k in (-2, -1, 1, 2):
            y = H // 2 + 20 + k * 60
            d.line([(W / 2 - 60, y), (W / 2 + 60, y)], fill=(255, 255, 255), width=4)
        d.polygon([(W / 2 - 120, H / 2 + 20), (W / 2 - 30, H / 2 + 20), (W / 2, H / 2 + 50), (W / 2 + 30, H / 2 + 20),
                   (W / 2 + 120, H / 2 + 20), (W / 2, H / 2 + 34)], fill=(255, 210, 90))
        d.rectangle([20, 60, 110, H - 60], fill=(20, 26, 40))
        d.rectangle([W - 110, 60, W - 20, H - 60], fill=(20, 26, 40))
        for k in range(8):
            d.line([(30, 90 + k * 55), (60, 90 + k * 55)], fill=(220, 230, 255), width=3)
            d.line([(W - 60, 90 + k * 55), (W - 30, 90 + k * 55)], fill=(220, 230, 255), width=3)
    return _tex("pfd", (480, 560), d_)


def nav_tex():
    def d_(im, d):
        W, H = im.size
        for r in (120, 220, 320):
            d.arc([W / 2 - r, H - 60 - r, W / 2 + r, H - 60 + r], 200, 340, fill=(90, 120, 170), width=3)
        d.line([(W / 2, H - 60), (W / 2 + 40, 160), (W / 2 - 30, 60)], fill=(255, 90, 220), width=6)
        d.polygon([(W / 2, H - 90), (W / 2 - 18, H - 50), (W / 2 + 18, H - 50)], fill=(255, 255, 255))
        for x, y in ((W / 2 + 40, 160), (W / 2 - 30, 60)):
            d.ellipse([x - 9, y - 9, x + 9, y + 9], outline=(90, 220, 255), width=4)
    return _tex("nav", (480, 560), d_)


def eng_tex():
    def d_(im, d):
        W, H = im.size
        for k, v in enumerate((0.82, 0.8)):
            cx, cy, r = 130 + k * 220, 170, 90
            d.arc([cx - r, cy - r, cx + r, cy + r], 135, 405, fill=(90, 110, 140), width=12)
            d.arc([cx - r, cy - r, cx + r, cy + r], 135, 135 + int(270 * v), fill=(90, 220, 140), width=12)
        for k in range(6):
            d.rectangle([60 + k * 65, 330, 100 + k * 65, 330 + 140], outline=(90, 110, 140), width=3)
            h = [100, 120, 80, 110, 95, 125][k]
            d.rectangle([64 + k * 65, 470 - h, 96 + k * 65, 466], fill=(90, 200, 255))
    return _tex("eng", (480, 560), d_)


def sign_tex(text, name):
    def d_(im, d):
        W, H = im.size
        d.rectangle([0, 0, W, H], fill=(46, 30, 20))
        d.rectangle([14, 14, W - 14, H - 14], outline=(217, 164, 65), width=10)
        _ctext(d, W / 2, 24, text, _font("Anton-Regular.ttf", 150), (245, 225, 180))
    return _tex(name, (560, 230), d_)


def ledger_tex():                     # re-dressed ledger (overrides emukit's 1932 file)
    def d_(im, d):
        W, H = im.size
        d.line([(512, 0), (512, 640)], fill=(190, 170, 140), width=6)
        d.text((70, 50), "MEMORIES", fill=(120, 40, 30), font=_font("Anton-Regular.ttf", 76))
        d.text((70, 150), "2026", fill=(120, 40, 30), font=_font("Anton-Regular.ttf", 76))
        rnd = random.Random(5)
        for k in range(6):
            y = 280 + k * 46
            d.line([(80, y), (80 + rnd.randint(200, 360), y)], fill=(60, 50, 40), width=5)
        d.text((600, 60), "new: 3", fill=(60, 50, 40), font=_font("Caveat.ttf", 90))
        for k in range(3):
            d.line([(600, 220 + k * 70), (900, 220 + k * 70)], fill=(60, 50, 40), width=5)
    return _tex("ledger2026", (1024, 640), d_, bg=(238, 226, 198))


def sky_tex():
    def d_(im, d):
        W, H = im.size
        for y in range(H):
            t = y / H
            c = (int(30 + 140 * t), int(95 + 120 * t), int(215 + 35 * t))
            d.line([(0, y), (W, y)], fill=c)
    return _tex("sky", (64, 512), d_)


# ------------------------------------------------------------------ cockpit
SEAT_X = 0.95


def seat(x, y, name):
    lea = M("leather", "#2b3a55", rough=0.55, coat=0.2)
    trim = M("seattrim", "#1a2233", rough=0.5)
    parts = [box((0.62, 0.6, 0.16), (x, y, 0.55), material=lea, bevel=0.06, name=name),
             box((0.6, 0.16, 0.85), (x, y + 0.34, 1.0), (-8, 0, 0), material=lea, bevel=0.07),
             box((0.36, 0.14, 0.22), (x, y + 0.38, 1.55), (-8, 0, 0), material=lea, bevel=0.06),
             box((0.5, 0.5, 0.45), (x, y, 0.24), material=trim, bevel=0.03)]
    for sx in (-0.33, 0.33):
        parts.append(box((0.08, 0.45, 0.06), (x + sx, y + 0.02, 0.78), material=trim, bevel=0.02))
    return parts


def yoke(x, y):
    m = M("yoke", "#3a4152", rough=0.4, metal=0.3)
    cylinder(0.04, 0.5, (x, y + 0.12, 0.55), (20, 0, 0), material=m, verts=16)
    box((0.42, 0.06, 0.06), (x, y, 0.85), material=m, bevel=0.02)
    for sx in (-0.21, 0.21):
        box((0.06, 0.06, 0.2), (x + sx, y, 0.92), material=m, bevel=0.025)


def cockpit(clouds=True, hdri=0.2):
    world_hdri("studio", hdri, backdrop=(0.55, 0.75, 0.98))
    # sky + cloud deck seen through the windows
    plane(900, 300, (0, 260, 40), (90, 0, 0), material=emit_image("skym", sky_tex(), 0.9), name="sky")
    if clouds:
        cm = mat("cloud_m", "#ffffff", rough=0.95, sss=0.2, emit="#ffffff", emit_strength=0.15)
        rnd = random.Random(11)
        for k in range(60):
            y = rnd.uniform(14, 160)
            x = rnd.uniform(-1, 1) * (8 + y * 0.9)
            z = rnd.uniform(-3.5, 0.5) + y * 0.015
            for j in range(4):
                sphere(rnd.uniform(1.6, 3.2) * (1 + y / 90), (x + rnd.uniform(-3, 3), y + rnd.uniform(-1.5, 1.5), z + rnd.uniform(-0.4, 0.8)),
                       (1.6, 1.0, 0.6), cm, seg=20, name=f"cl{k}_{j}")
        plane(900, 400, (0, 200, -5), material=M("deck", "#dfe9f7", rough=0.9, emit="#e8f0fb", emit_strength=0.25), name="deck")
        sun = bpy.data.lights.new("sun", "SUN")
        sun.energy = 3.2
        sun.color = (1.0, 0.92, 0.8)
        so = bpy.data.objects.new("sun", sun)
        bpy.context.scene.collection.objects.link(so)
        so.rotation_euler = (math.radians(55), 0, math.radians(200))
    shell = M("shell", "#b8c0cc", rough=0.6)
    shell2 = M("shell2", "#8f99a8", rough=0.6)
    dark = M("paneldark", "#222a38", rough=0.5)
    plane(3.6, 5.0, (0, 0.6, 0), material=M("carpet", "#4a5466", rough=0.95, noise_bump=0.4), name="cfloor")
    # side walls (lean in), ceiling sloping down to the windshield, rear bulkhead hidden behind camera
    for s in (-1, 1):
        box((0.12, 4.2, 2.2), (s * 1.75, 0.5, 1.1), (0, -s * 6, 0), material=shell2, bevel=0.02)
        box((0.4, 3.0, 0.5), (s * 1.5, 0.4, 0.95), material=shell, bevel=0.06)        # side consoles
        for k in range(4):
            box((0.22, 0.12, 0.05), (s * 1.42, -0.4 + k * 0.5, 1.21), material=dark, bevel=0.01)
    box((3.6, 3.2, 0.12), (0, 0.2, 2.35), material=M("ceilm", "#6f7888", rough=0.7), bevel=0.02, name="ceiling")
    for k in range(2):
        box((3.0, 0.05, 0.05), (0, -1.0 + k * 2.6, 2.28), material=M("ceilstrip", "#ffe9c4", emit="#ffe9c4", emit_strength=1.2), bevel=0.01)
    # overhead panel with switches and lit buttons
    op = box((1.3, 1.0, 0.06), (0, 0.9, 2.27), (0, 0, 0), material=dark, bevel=0.02, name="overhead")
    rnd = random.Random(3)
    for r in range(4):
        for c in range(7):
            col = rnd.choice(["#ffd25a", "#5fe0a0", "#ffffff", "#5fb8ff", "#ffffff"])
            y = 0.55 + r * 0.22
            z = 2.235
            box((0.07, 0.05, 0.03), (-0.45 + c * 0.15, y, z), (0, 0, 0),
                material=M("btn" + col, col, emit=col, emit_strength=2.0), bevel=0.008)
    # instrument panel + glareshield
    box((3.4, 0.5, 0.82), (0, 2.45, 0.78), material=dark, bevel=0.03, name="ipanel")
    box((3.4, 0.7, 0.12), (0, 2.3, 1.24), material=M("glare", "#151a24", rough=0.7), bevel=0.04, name="glare")
    for x in (-0.6, 0.6):
        box((0.35, 0.12, 0.08), (x, 2.0, 1.27), material=dark, bevel=0.015)
    scr = [(-1.38, pfd_tex(), "pfdL"), (-0.82, nav_tex(), "navL"), (0.62, eng_tex(), "eng"), (1.18, pfd_tex(), "pfdR")]
    for x, tx, nm in scr:
        plane(0.46, 0.54, (x, 2.195, 0.78), (90, 0, 0), material=emit_image(nm, tx, 1.3), name=nm)
        box((0.52, 0.04, 0.6), (x, 2.215, 0.78), material=M("bezel", "#0f131b", rough=0.4), bevel=0.01)
    plane(0.6, 0.56, (-0.12, 2.195, 0.78), (90, 0, 0), material=emit_image("year", year_tex(), 1.4), name="yearscr")
    box((0.66, 0.04, 0.62), (-0.12, 2.215, 0.78), material=M("bezel", "#0f131b"), bevel=0.01)
    # centre pedestal with thrust levers
    box((0.55, 1.3, 0.72), (0, 1.45, 0.36), material=dark, bevel=0.04, name="pedestal")
    for k, x in enumerate((-0.1, 0.1)):
        cylinder(0.018, 0.32, (x, 1.25, 0.86), (-30, 0, 0), material=M("lever", "#aab2c0", metal=0.8, rough=0.3), verts=12)
        box((0.09, 0.07, 0.06), (x, 1.17, 1.0), material=M("knob", "#e9edf2", rough=0.4), bevel=0.02)
    for k in range(3):
        box((0.12, 0.08, 0.02), (-0.15 + k * 0.15, 1.75, 0.73), material=M("btn#5fe0a0", "#5fe0a0", emit="#5fe0a0", emit_strength=2.0), bevel=0.005)
    # windshield frame: posts + top bar + sill; the windows themselves are open to the sky
    fr = M("frame", "#c4cad4", rough=0.5)
    box((3.6, 0.2, 0.12), (0, 2.62, 1.32), material=fr, bevel=0.03)
    box((3.6, 0.25, 0.16), (0, 2.5, 2.24), (-20, 0, 0), material=fr, bevel=0.03)
    for x in (-1.72, -0.08, 0.08, 1.72):
        box((0.14 if abs(x) > 1 else 0.06, 0.16, 1.0), (x, 2.58, 1.78), (-10, 0, 0), material=fr, bevel=0.02)
    for x in (-0.9, 0.9):
        box((0.1, 0.14, 0.95), (x, 2.56, 1.78), (-10, 0, x * 8), material=fr, bevel=0.02)
    # seats + yokes (seats far apart: a roomy cartoon flight deck)
    seat(-SEAT_X, 0.95, "seatL")
    seat(SEAT_X, 0.95, "seatR")
    yoke(-SEAT_X, 1.85)
    yoke(SEAT_X, 1.85)
    # a cup of coffee on the left side console + a logbook on the right
    cylinder(0.05, 0.11, (-1.45, 0.2, 1.255), material=M("cup", "#ffffff", rough=0.3), verts=20)
    box((0.26, 0.34, 0.03), (1.45, 0.0, 1.215), (0, 0, 8), material=M("logbook", "#8f2f2a", rough=0.6), bevel=0.008)
    # light: warm sun through the windows + soft cabin fill
    area_light((0, 4.0, 2.6), (0, 0.5, 1.0), 520, 3, "#ffe7c8", "win")
    area_light((-1.2, -1.8, 2.1), (0, 1.5, 1.0), 260, 2, "#fff4e6", "fill")
    area_light((1.2, -1.2, 1.2), (0, 1.5, 1.0), 140, 2, "#dfe8ff", "fill2")


# ------------------------------------------------------------------ memory archive (library re-dressed)
_orig_shelf = shelf_unit


def shelf_unit(x, y, rot_z=0, seed=1, w=2.2, h=3.4, name="shelf"):
    if name.startswith("shR"):
        return sparse_shelf(x, y, rot_z, seed, w, h, name)
    return _orig_shelf(x, y, rot_z, seed, w, h, name)


def sparse_shelf(x, y, rot_z=0, seed=1, w=2.2, h=3.4, name="shelf", grey=("#8a8f96", "#9aa0a7", "#7c8189")):
    """The adult years: the same grey volumes, lots of empty shelf."""
    rnd = random.Random(seed)
    wd = wood("#7a4b2a", "#52301a", "shelfwood", 5.0, 0.55)
    grp = empty((x, y, 0), name)
    parts = [box((w, 0.45, 0.08), (0, 0, h), material=wd, bevel=0.02),
             box((0.08, 0.45, h), (-w / 2, 0, h / 2), material=wd, bevel=0.01),
             box((0.08, 0.45, h), (w / 2, 0, h / 2), material=wd, bevel=0.01),
             box((w, 0.04, h), (0, 0.22, h / 2), material=M("shelfback", "#3b2416", rough=0.8), bevel=0)]
    for r in range(5):
        z0 = 0.1 + r * (h / 5)
        parts.append(box((w - 0.1, 0.42, 0.05), (0, 0, z0), material=wd, bevel=0.01))
        n = rnd.randint(2, 4)
        xx = -w / 2 + 0.15 + rnd.uniform(0, 0.6)
        for k in range(n):
            c = rnd.choice(grey)
            parts.append(box((0.09, 0.3, 0.5), (xx, -0.03, z0 + 0.275), material=M("grey" + c, c, rough=0.7), bevel=0.006))
            xx += 0.096
        if rnd.random() < 0.6:                  # one leaning volume
            parts.append(box((0.09, 0.3, 0.5), (xx + 0.12, -0.03, z0 + 0.26), (0, -22, 0), material=M("grey" + grey[0], grey[0], rough=0.7), bevel=0.006))
    for p_ in parts:
        p_.location = (p_.location.x + x, p_.location.y + y, p_.location.z)
    for p_ in parts:
        par(p_, grp)
    grp.rotation_euler = (0, 0, math.radians(rot_z))
    return grp


def memory_archive():
    led = library_set()
    # hanging signs over each side of the aisle, facing the camera
    for x, t, nm in ((-1.25, "AGE 7", "sign7"), (1.25, "AGE 40", "sign40")):
        plane(0.9, 0.37, (x, 1.0, 3.35), (90, 0, 0), material=mat(nm, "#ffffff", rough=0.6, image=sign_tex(t, nm)), name=nm)
        for sx in (-0.35, 0.35):
            cylinder(0.008, 0.6, (x + sx, 1.0, 3.84), material=M("lampcord", "#2a2420"), verts=6, bevel=0)
    return led


# ------------------------------------------------------------------ the long memory shelf (dolly shot)
def long_shelf():
    world_color((0.12, 0.09, 0.07), 0.3)
    plane(40, 20, (0, 2, 0), material=wood("#9a6a40", "#6e4526", "floorw", 8.0, 0.45), name="floor")
    box((30, 0.3, 6), (0, 0.9, 3), material=M("libwall", "#5a3a28", rough=0.9), bevel=0)
    full = [("shF%d" % k, -5.5 + k * 2.2) for k in range(3)]
    sparse = [("shS%d" % k, 1.1 + k * 2.2) for k in range(3)]
    for nm, x in full:
        g = _orig_shelf(x, 0.5, 0, 40 + int(x * 10), name=nm)
    for nm, x in sparse:
        sparse_shelf(x, 0.5, 0, 60 + int(x * 10), name=nm)
    # a few glowing "firsts" on the packed side
    rnd = random.Random(8)
    for k in range(9):
        c = rnd.choice(["#ffd25a", "#ff8a5c", "#5fe0a0", "#5fb8ff"])
        x = rnd.uniform(-6.4, -0.4)
        z0 = 0.1 + rnd.randint(0, 4) * 0.68
        box((0.1, 0.32, 0.5), (x, 0.25, z0 + 0.28), material=M("gl" + c, c, emit=c, emit_strength=1.6, rough=0.4), bevel=0.008)
    for x, t, nm in ((-3.3, "AGE 7", "sign7"), (3.3, "AGE 40", "sign40")):
        plane(1.3, 0.53, (x, 0.2, 3.75), (90, 0, 0), material=mat(nm, "#ffffff", rough=0.6, image=sign_tex(t, nm)), name=nm)
    for k in range(5):
        lamp(-6 + k * 3.0, -0.8, 3.9, name=f"lamp{k}", power=160)
    area_light((-3, -4, 4), (0, 0.5, 1.5), 900, 5, "#ffdcb0", "key")
    area_light((4, -4, 3), (0, 0.5, 1.5), 400, 5, "#c9d8ff", "fill")


# ------------------------------------------------------------------ the life cake
def wedge(r, h, a0, a1, z0, material, name, seg=24):
    vs = [(0, 0, z0), (0, 0, z0 + h)]
    for i in range(seg + 1):
        a = math.radians(a0 + (a1 - a0) * i / seg)
        vs.append((r * math.cos(a), r * math.sin(a), z0))
        vs.append((r * math.cos(a), r * math.sin(a), z0 + h))
    fs = []
    for i in range(seg):
        b = 2 + i * 2
        fs.append((0, b + 2, b))                      # bottom
        fs.append((1, b + 1, b + 3))                  # top
        fs.append((b, b + 2, b + 3, b + 1))           # rind
    fs.append((0, 2, 3, 1))
    last = 2 + seg * 2
    fs.append((0, 1, last + 1, last))
    me = bpy.data.meshes.new(name)
    me.from_pydata(vs, [], fs)
    me.update()
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    o.data.materials.append(material)
    mod = o.modifiers.new("bev", "BEVEL")
    mod.width = 0.02
    mod.segments = 3
    return o


def life_cake(n=5, hero=0, r=1.0):
    """Returns (slice root of the hero slice, list of slice roots). Each slice = sponge + frosting + filling stripe."""
    sponge = M("sponge", "#f1c886", rough=0.85, noise_bump=0.4)
    cream = M("cream", "#fff4ea", rough=0.5)
    jam = M("jam", "#d9466a", rough=0.4, coat=0.3)
    frost = M("frost", "#ff9db8", rough=0.4, coat=0.3)
    gold = M("goldfrost", "#ffb21e", rough=0.3, coat=0.4, emit="#ffb21e", emit_strength=1.4)
    gap = 1.2 if n <= 8 else 0.25
    roots = []
    for i in range(n):
        a0 = i * 360 / n + gap / 2
        a1 = (i + 1) * 360 / n - gap / 2
        root = empty((0, 0, 0), f"slice{i}")
        parts = [wedge(r, 0.28, a0, a1, 0.0, sponge, f"sp{i}a"), wedge(r, 0.06, a0, a1, 0.28, jam, f"jm{i}"),
                 wedge(r, 0.28, a0, a1, 0.34, sponge, f"sp{i}b"),
                 wedge(r * 1.01, 0.09, a0, a1, 0.62, gold if i == hero else frost, f"fr{i}")]
        for p_ in parts:
            p_.parent = root
        roots.append(root)
    return roots[hero], roots


def cake_stage():
    world_hdri("studio", 0.5, backdrop=(0.98, 0.9, 0.78))
    plane(40, 40, (0, 0, -0.06), material=M("table", "#f3e1c7", rough=0.7), name="table")
    cylinder(1.35, 0.06, (0, 0, -0.03), material=M("plate", "#ffffff", rough=0.25, coat=0.5), verts=64, bevel=0.02)
    area_light((-3, -3, 4), (0, 0, 0.3), 1100, 3, "#fff0dc", "key")
    area_light((3, 2, 2.5), (0, 0, 0.3), 500, 3, "#ffd6e0", "rim")
    area_light((0, -4, 1), (0, 0, 0.3), 300, 4, "#ffffff", "front")
