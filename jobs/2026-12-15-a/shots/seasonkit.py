# Shared builder for 2026-12-15-a ("It's winter when Earth is CLOSEST to the Sun"): Ski-instructor Ved's snowy ski
# village (wooden SKI SCHOOL lodge with warm windows and a snowy roof, snow-capped pines, ski rack, snowman, a big outdoor
# thermometer, sleds, mountains, a LOW winter sun near the horizon), a summer beach in Australia in December (palms,
# lifeguard tower, umbrellas, towels, surfboards, a little decorated Christmas tree on the sand, HIGH sun), the solar
# system (glowing Sun, tilted Earth with its axis, orbit ring, stars) and a flashlight-on-a-grid demo table.
# All signs are fictional; the Earth is a stylised globe (no real outlines). Exec'd by shot scripts and assets.py.
import math, os, random
import bpy
from PIL import Image as _PI, ImageDraw as _PD, ImageFont as _PF, ImageFilter as _PFI

_KDIR = os.path.join(ROOT, "jobs/2026-12-15-a/assets")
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


def _ctext(d, xy, text, font, fill):
    x, y = xy
    b = d.textbbox((0, 0), text, font=font)
    d.text((x - (b[2] - b[0]) / 2 - b[0], y - (b[3] - b[1]) / 2 - b[1]), text, font=font, fill=fill)


# ------------------------------------------------------------------ textures
def sign_tex(word, sub, bg=(122, 74, 40), fg=(255, 244, 222), name=None):
    def draw(im, d):
        w, h = im.size
        d.rounded_rectangle((10, 10, w - 10, h - 10), 30, outline=(255, 214, 120), width=10)
        _ctext(d, (w / 2, h * 0.42), word, _font("Anton-Regular.ttf", int(h * 0.42)), fg)
        if sub:
            _ctext(d, (w / 2, h * 0.8), sub, _font("Poppins-ExtraBold.ttf", int(h * 0.14)), (255, 214, 120))
    return _tex(name or ("sign_" + word.lower().replace(" ", "_")), (1024, 400), draw, bg=bg)


def thermo_tex():
    def draw(im, d):
        w, h = im.size
        d.ellipse((8, 8, w - 8, h - 8), fill=(250, 250, 246), outline=(40, 60, 90), width=14)
        cx, cy, r = w / 2, h / 2, w / 2 - 40
        for k in range(0, 13):
            a = math.radians(225 - k * 22.5)
            x0, y0 = cx + r * math.cos(a), cy - r * math.sin(a)
            x1, y1 = cx + (r - 34) * math.cos(a), cy - (r - 34) * math.sin(a)
            col = (60, 130, 220) if k < 5 else ((240, 170, 60) if k < 9 else (220, 70, 60))
            d.line((x0, y0, x1, y1), fill=col, width=12)
        a = math.radians(225 - 1.5 * 22.5)                      # needle deep in the cold blue
        d.line((cx, cy, cx + (r - 50) * math.cos(a), cy - (r - 50) * math.sin(a)), fill=(30, 40, 60), width=16)
        d.ellipse((cx - 22, cy - 22, cx + 22, cy + 22), fill=(30, 40, 60))
        _ctext(d, (cx, cy + r * 0.45), "COLD", _font("Anton-Regular.ttf", 90), (60, 130, 220))
    return _tex("thermo", (600, 600), draw, bg=(250, 250, 246))


def sky_tex(top, bottom, sun=None, name="sky"):
    """Vertical gradient; sun = (u, v, radius px) draws a soft glowing disc."""
    def draw(im, d):
        w, h = im.size
        for y in range(h):
            t = min(1.0, max(0.0, (y / (h - 1) - 0.5) / 0.5))
            d.line((0, y, w, y), fill=tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3)))
        if sun:
            u, v, r = sun
            glow = _PI.new("RGB", im.size, (0, 0, 0))
            gd = _PD.Draw(glow)
            gd.ellipse((u * w - r * 3, v * h - r * 3, u * w + r * 3, v * h + r * 3), fill=(255, 190, 110))
            glow = glow.filter(_PFI.GaussianBlur(r * 1.2))
            im.paste(_PI.blend(im, _PI.composite(glow, im, glow.convert("L")), 0.55))
            d2 = _PD.Draw(im)
            d2.ellipse((u * w - r, v * h - r, u * w + r, v * h + r), fill=(255, 246, 214))
    return _tex(name, (1024, 1024), draw)


def earth_tex():
    """A stylised globe: blue sea, soft green/sand blobs for land (no real outlines), white poles."""
    def draw(im, d):
        w, h = im.size
        rnd = random.Random(7)
        for y in range(h):
            t = y / h
            d.line((0, y, w, y), fill=(int(30 + 20 * t), int(110 + 30 * (1 - abs(t - 0.5))), int(200 - 20 * t)))
        land = _PI.new("L", im.size, 0)
        ld = _PD.Draw(land)
        for k in range(34):
            cx, cy = rnd.uniform(0, w), rnd.uniform(h * 0.18, h * 0.82)
            for j in range(9):
                rx, ry = rnd.uniform(25, 90), rnd.uniform(20, 70)
                ox, oy = rnd.uniform(-70, 70), rnd.uniform(-45, 45)
                for xx in (cx + ox, cx + ox - w, cx + ox + w):
                    ld.ellipse((xx - rx, cy + oy - ry, xx + rx, cy + oy + ry), fill=255)
        land = land.filter(_PFI.GaussianBlur(6)).point(lambda v: 255 if v > 120 else 0)
        green = _PI.new("RGB", im.size, (86, 170, 92))
        im.paste(green, (0, 0), land)
        sand = _PI.new("RGB", im.size, (214, 190, 120))
        band = _PI.new("L", im.size, 0)
        _PD.Draw(band).rectangle((0, h * 0.42, w, h * 0.58), fill=120)
        im.paste(sand, (0, 0), _PI.composite(band, _PI.new("L", im.size, 0), land))
        d2 = _PD.Draw(im)
        d2.rectangle((0, 0, w, h * 0.09), fill=(244, 248, 252))
        d2.rectangle((0, h * 0.91, w, h), fill=(244, 248, 252))
    return _tex("earth", (2048, 1024), draw)


def grid_tex():
    def draw(im, d):
        w, h = im.size
        for k in range(0, w + 1, 64):
            d.line((k, 0, k, h), fill=(150, 170, 200), width=3)
            d.line((0, k, w, k), fill=(150, 170, 200), width=3)
        for k in range(0, w + 1, 256):
            d.line((k, 0, k, h), fill=(90, 110, 150), width=6)
            d.line((0, k, w, k), fill=(90, 110, 150), width=6)
    return _tex("grid", (1024, 1024), draw, bg=(246, 244, 236))


def stars_tex():
    def draw(im, d):
        w, h = im.size
        rnd = random.Random(5)
        neb = _PI.new("RGB", im.size, (0, 0, 0))
        nd = _PD.Draw(neb)
        for k in range(26):
            x, y, r = rnd.uniform(0, w), rnd.uniform(0, h), rnd.uniform(120, 420)
            c = rnd.choice(((90, 60, 170), (40, 120, 170), (150, 70, 140), (60, 90, 190)))
            nd.ellipse((x - r, y - r * 0.6, x + r, y + r * 0.6), fill=c)
        neb = neb.filter(_PFI.GaussianBlur(140))
        im.paste(_PI.blend(im, neb, 0.55))
        d = _PD.Draw(im)
        for k in range(1400):
            x, y = rnd.uniform(0, w), rnd.uniform(0, h)
            r = rnd.choice((1, 1, 1, 2, 2, 3))
            c = rnd.randint(150, 255)
            d.ellipse((x - r, y - r, x + r, y + r), fill=(c, c, min(255, c + 20)))
    return _tex("stars", (2048, 2048), draw, bg=(44, 60, 122))


# ------------------------------------------------------------------ props
def pine_snow(x, y, h=4.0, name="pine"):
    m = M("pine", "#2f6a46", rough=0.85)
    sn = M("snow", "#f4f7fb", rough=0.7, noise_bump=0.3, sss=0.05)
    cylinder(0.1 * h / 4, h * 0.25, (x, y, h * 0.12), material=M("pine_t", "#5a3f2a"), verts=10, bevel=0)
    for k in range(3):
        r, d, z = h * (0.3 - 0.07 * k), h * 0.4, h * (0.34 + 0.19 * k)
        cone(r, d, (x, y, z), material=m)
        c = cone(r * 0.62, d * 0.42, (x, y, z + d * 0.3), material=sn)


def palm(x, y, h=5.0, lean=12, seed=1):
    rnd = random.Random(seed)
    trunk = M("palm_t", "#9a7448", rough=0.8, noise_bump=0.4)
    leaf = M("palm_l", "#3f9e4a", rough=0.6)
    segs = 9
    px, pz = x, 0.0
    for k in range(segs):
        a = math.radians(lean * k / segs)
        cylinder(0.16 - 0.006 * k, h / segs * 1.05, (px, y, pz + h / segs / 2), (0, a * 57.3 * 0.9, 0), trunk, verts=12, bevel=0)
        px += math.sin(a) * h / segs
        pz += math.cos(a) * h / segs
    for k in range(8):
        az = k * 45 + rnd.uniform(-10, 10)
        l = sphere(1.0, (px, y, pz), scale=(1.6, 0.28, 0.05), material=leaf, seg=20)
        l.rotation_euler = (0, math.radians(22), math.radians(az))
        bpy.context.view_layer.update()
        l.location = (px + 0.9 * math.cos(math.radians(az)), y + 0.9 * math.sin(math.radians(az)), pz - 0.25)
    for k in range(3):
        sphere(0.13, (px + 0.12 * math.cos(k * 2.1), y + 0.12 * math.sin(k * 2.1), pz - 0.2), material=M("coco", "#6a4a2a", rough=0.6), seg=14)


def umbrella(x, y, col1, col2, tilt=8):
    cylinder(0.03, 2.3, (x, y, 1.15), (tilt, 0, 0), M("pole", "#eeeeee", rough=0.3, metal=0.4), verts=10, bevel=0)
    cone(1.15, 0.45, (x, y + math.sin(math.radians(tilt)) * 1.1, 2.3), (tilt, 0, 0), M("umb_" + col1, col1, rough=0.5))
    torus(1.12, 0.04, (x, y + math.sin(math.radians(tilt)) * 1.1, 2.1), (tilt, 0, 0), M("umb_" + col2, col2, rough=0.5))


def snowman(x, y, s=1.0):
    sn = M("snowman", "#fbfdff", rough=0.6, sss=0.08)
    sphere(0.45 * s, (x, y, 0.4 * s), material=sn, seg=32)
    sphere(0.33 * s, (x, y, 1.02 * s), material=sn, seg=32)
    sphere(0.24 * s, (x, y, 1.5 * s), material=sn, seg=32)
    cone(0.05 * s, 0.32 * s, (x, y - 0.32 * s, 1.5 * s), (90, 0, 0), M("carrot", "#ff7a1a", rough=0.5))
    coal = M("coal", "#15161a", rough=0.5)
    for dx in (-0.08, 0.08):
        sphere(0.03 * s, (x + dx * s, y - 0.21 * s, 1.58 * s), material=coal, seg=10)
    for k in range(3):
        sphere(0.035 * s, (x, y - 0.32 * s, (0.9 + k * 0.13) * s), material=coal, seg=10)
    torus(0.22 * s, 0.05 * s, (x, y, 1.3 * s), material=M("scarf_r", "#d63a3a", rough=0.7))
    cylinder(0.17 * s, 0.25 * s, (x, y, 1.82 * s), material=M("hat_b", "#2a2d3a", rough=0.5))
    cylinder(0.26 * s, 0.03 * s, (x, y, 1.7 * s), material=M("hat_b", "#2a2d3a", rough=0.5))


def ski_rack(x, y):
    w = wood("#a8743f", "#7a4e2a", name="rackwood")
    for dx in (-0.9, 0.9):
        box((0.1, 0.1, 1.3), (x + dx, y, 0.65), material=w, bevel=0.01)
    box((2.0, 0.1, 0.1), (x, y, 1.25), material=w, bevel=0.01)
    cols = ["#e8453c", "#2f8fd6", "#ffd25a", "#5ad690", "#9a6bff", "#ff8a5c"]
    for k, c in enumerate(cols):
        sk = box((0.09, 0.03, 1.75), (x - 0.75 + k * 0.3, y - 0.08, 0.9), (0, -4 + (k % 2) * 8, 0), material=M("ski" + c, c, rough=0.3, coat=0.5), bevel=0.01)


def lodge(x=0.6, y=6.5):
    logw = wood("#9a6a3a", "#6e4524", name="logs", scale=3)
    sn = M("snow", "#f4f7fb", rough=0.7, noise_bump=0.3, sss=0.05)
    box((5.4, 3.4, 3.0), (x, y, 1.5), material=logw, bevel=0.04)
    for k in range(9):                                                    # log ridges
        cylinder(0.09, 5.5, (x, y - 1.72, 0.2 + k * 0.33), (0, 90, 0), logw, verts=12, bevel=0)
    for s in (-1, 1):                                                     # roof
        r = box((3.1, 3.9, 0.22), (x + s * 1.35, y, 3.75), (0, s * 32, 0), material=M("roof", "#8a2f2a", rough=0.6), bevel=0.03)
        box((3.05, 3.95, 0.16), (x + s * 1.32, y - 0.02, 3.95), (0, s * 32, 0), material=sn, bevel=0.05)
    box((0.5, 0.5, 1.4), (x + 1.6, y + 0.6, 4.4), material=M("chim", "#9a8e86", rough=0.8, noise_bump=0.4), bevel=0.02)
    win = M("lodgewin", "#ffd9a0", emit="#ffcf8a", emit_strength=3.0)
    for dx in (-1.7, 1.7):
        plane(1.1, 0.9, (x + dx, y - 1.81, 1.6), rot=(90, 0, 0), material=win)
        box((1.3, 0.12, 0.12), (x + dx, y - 1.84, 1.05), material=M("frame", "#f3ead8", rough=0.5), bevel=0.01)
        box((1.25, 0.25, 0.12), (x + dx, y - 1.9, 1.0), material=sn, bevel=0.04)
    box((1.1, 0.1, 2.0), (x, y - 1.76, 1.0), material=M("door", "#c8463a", rough=0.5), bevel=0.02)
    sphere(0.05, (x + 0.38, y - 1.84, 1.0), material=metal("#d9a441"), seg=10)
    plane(2.6, 1.0, (x, y - 1.95, 2.65), rot=(90, 0, 0), material=emit_image("ski_sign", sign_tex("SKI SCHOOL", "BEGINNERS WELCOME"), 1.1))
    box((2.75, 0.08, 1.12), (x, y - 1.9, 2.65), material=M("signwood", "#6e4524", rough=0.6), bevel=0.02)


def thermometer(x, y, h=2.2):
    cylinder(0.06, h, (x, y, h / 2), material=M("post", "#2b3247", rough=0.4, metal=0.5), verts=12)
    cylinder(0.42, 0.08, (x, y, h + 0.3), (90, 0, 0), M("rim", "#c9cfd8", metal=0.7, rough=0.3))
    plane(0.76, 0.76, (x, y - 0.045, h + 0.3), rot=(90, 0, 0), material=emit_image("thermo", thermo_tex(), 0.9))


def ski_village(sun_elev=12, sun_az=35):
    """Bright winter day, LOW sun. Open snow floor for people at y -2..3, x -2.5..2.5."""
    world_color("#6096dc", 0.7)
    sky = emit_image("sky_winter", sky_tex((96, 150, 220), (255, 200, 150), sun=None, name="sky_winter"), 1.0)
    plane(220, 140, (0, 46, 66), rot=(90, 0, 0), material=sky, name="sky")
    sn = M("snow", "#f4f7fb", rough=0.7, noise_bump=0.3, sss=0.05)
    plane(200, 200, (0, 0, 0), material=sn, name="ground")
    rnd = random.Random(3)
    for k in range(9):                                                    # soft snow hills
        sphere(9, (-36 + k * 9 + rnd.uniform(-3, 3), 26 + rnd.uniform(-3, 5), -6.5), scale=(1.6, 1.0, 1.0), material=sn, seg=32)
    rock = M("mtn", "#8a98b4", rough=0.95)
    for k in range(7):                                                    # distant mountains
        xx = -42 + k * 14 + rnd.uniform(-4, 4)
        hh = rnd.uniform(12, 18)
        c = cone(rnd.uniform(11, 15), hh, (xx, 40, hh / 2 - 1), material=rock)
        cone(c.data.vertices[0].co.length * 0.0 + 3.4, hh * 0.25, (xx, 40, hh - 1 - hh * 0.12), material=sn)
    for (px, py, ph) in [(-4.2, 3.0, 4.6), (-5.6, 6.5, 5.5), (4.6, 2.4, 4.2), (6.0, 7.0, 5.8), (-7.5, 11, 6.5),
                         (8.5, 12, 6.0), (-3.2, 12.5, 5.0), (3.5, 13.0, 5.4), (-9.5, 5.0, 5.0), (10, 5.5, 5.2)]:
        pine_snow(px, py, ph)
    lodge(0.6, 6.5)
    ski_rack(-2.6, 4.6)
    snowman(3.1, 3.4, 0.95)
    thermometer(-1.3, 4.4, 2.0)
    for k, c in enumerate(["#e8453c", "#2f8fd6"]):                         # sleds
        box((0.5, 1.1, 0.06), (2.0 + k * 0.7, 4.6 - k * 0.3, 0.1), (6, 0, 20 - k * 30), material=M("sled" + c, c, rough=0.35, coat=0.4), bevel=0.03)
    # bunting between lodge and a pole
    cylinder(0.05, 3.2, (-3.8, 4.8, 1.6), material=M("post", "#2b3247", rough=0.4, metal=0.5), verts=10)
    cols = ["#e8453c", "#ffd25a", "#2f8fd6", "#5ad690"]
    for k in range(9):
        t = k / 8
        xx = -3.8 + t * (5.4 - 1.9 + 3.8 * 0) + t * 1.9
        zz = 3.1 - math.sin(t * math.pi) * 0.45
        cone(0.12, 0.26, (xx - 0.0, 4.85 + t * 0.2, zz - 0.13), (180, 0, 0), M("flag" + cols[k % 4], cols[k % 4], rough=0.6))
    # snowflakes in the air (light)
    for _ in range(120):
        sphere(rnd.uniform(0.01, 0.022), (rnd.uniform(-5, 5), rnd.uniform(-2, 6), rnd.uniform(0.4, 4.0)),
               material=M("flake", "#ffffff", emit="#ffffff", emit_strength=0.5), seg=8)
    # LOW warm winter sun from the left + cool sky fill: long shadows
    sun = bpy.data.lights.new("sun", "SUN")
    sun.energy = 3.6
    sun.color = (1.0, 0.82, 0.62)
    sun.angle = math.radians(2)
    so = bpy.data.objects.new("sun", sun)
    bpy.context.scene.collection.objects.link(so)
    so.rotation_euler = (math.radians(-(90 - sun_elev)), 0, math.radians(sun_az))
    area_light((4, -6, 5), (0, 2, 1), 1400, 10, "#dfe8ff", "fill")
    area_light((-5, -5, 3), (0, 2, 1), 500, 6, "#ffd8b0", "warmfill")
    # foreground dressing
    rnd2 = random.Random(21)
    for k in range(10):
        sphere(rnd2.uniform(0.3, 0.6), (rnd2.choice((-1, 1)) * rnd2.uniform(2.6, 5.0), rnd2.uniform(-3.5, 1.5), -0.1),
               scale=(1.5, 1.0, 0.55), material=sn, seg=24)
    fence = wood("#8a5a3c", "#6e4524", name="fence")
    for k in range(7):
        box((0.1, 0.1, 0.9), (-5.2 + k * 0.0, -1.0 + k * 0.9, 0.45), material=fence, bevel=0.01)
        box((0.1, 0.1, 0.9), (5.4, -1.0 + k * 0.9, 0.45), material=fence, bevel=0.01)
    box((0.06, 5.6, 0.08), (-5.2, 1.7, 0.75), material=fence, bevel=0.01)
    box((0.06, 5.6, 0.08), (5.4, 1.7, 0.75), material=fence, bevel=0.01)


def beach_set():
    """Australia in December: bright, HIGH sun, open sand for people at y -2..3."""
    world_color("#287de1", 0.6)
    sky = emit_image("sky_summer", sky_tex((40, 125, 225), (175, 225, 250), name="sky_summer"), 1.0)
    plane(220, 140, (0, 60, 66), rot=(90, 0, 0), material=sky, name="sky")
    plane(200, 52, (0, -12, 0), material=M("sand", "#efd59a", rough=0.85, noise_bump=0.4), name="sand")
    plane(200, 48, (0, 38, 0.03), material=M("sea", "#1f9fd0", rough=0.3), name="sea")
    plane(200, 0.8, (0, 14.2, 0.035), material=M("foam", "#f6fbff", rough=0.4), name="foam")
    plane(200, 3, (0, 16.0, 0.034), material=M("shallow", "#4cc8d8", rough=0.25), name="shallow")
    # beach ball, cooler, sandcastle (foreground dressing)
    bb = sphere(0.28, (-1.6, 1.2, 0.28), material=M("ball", "#ffffff", rough=0.3, coat=0.6), seg=32)
    for k, c in enumerate(["#e8453c", "#2f8fd6", "#ffd25a"]):
        b = sphere(0.285, (-1.6, 1.2, 0.28), scale=(1, 0.35, 1), material=M("ball" + c, c, rough=0.3, coat=0.6), seg=32)
        b.rotation_euler = (0, 0, math.radians(k * 60))
    box((0.7, 0.45, 0.45), (2.3, 1.6, 0.23), material=M("cooler", "#2f8fd6", rough=0.35, coat=0.4), bevel=0.05)
    box((0.74, 0.49, 0.08), (2.3, 1.6, 0.48), material=M("cooler_lid", "#f6f4ee", rough=0.4), bevel=0.03)
    sandm = M("sandc", "#e2c27e", rough=0.9, noise_bump=0.5)
    for dx in (-0.25, 0.25):
        cylinder(0.18, 0.45, (3.4 + dx, -0.2, 0.22), material=sandm, verts=20)
        cone(0.2, 0.25, (3.4 + dx, -0.2, 0.57), material=sandm)
    cylinder(0.26, 0.6, (3.4, 0.0, 0.3), material=sandm, verts=20)
    for k in range(6):
        sphere(rnd_s := 0.25, (-4.5 + k * 1.8, -2.5 + (k % 2) * 0.8, -0.05), scale=(2.0, 1.2, 0.3), material=M("sand", "#efd59a"), seg=16)
    for (px, py, ph, ln, sd) in [(-4.8, 5.0, 5.4, 14, 1), (5.2, 6.5, 5.8, -16, 2), (-7.5, 10, 6.2, 10, 3), (8.5, 12, 6.0, -12, 4)]:
        palm(px, py, ph, ln, sd)
    # lifeguard tower
    w = wood("#e8d7b0", "#c9b07c", name="tower")
    for dx in (-0.7, 0.7):
        for dy in (-0.6, 0.6):
            box((0.12, 0.12, 2.4), (3.6 + dx, 9 + dy, 1.2), material=w, bevel=0.01)
    box((1.8, 1.6, 0.14), (3.6, 9, 2.45), material=w, bevel=0.02)
    box((1.8, 1.6, 1.1), (3.6, 9, 3.05), material=M("tower_hut", "#e8453c", rough=0.5), bevel=0.03)
    box((2.1, 1.9, 0.14), (3.6, 9, 3.7), material=M("tower_roof", "#f6f4ee", rough=0.5), bevel=0.03)
    umbrella(-2.4, 3.6, "#e8453c", "#f6f4ee")
    umbrella(2.6, 4.2, "#2f8fd6", "#ffd25a")
    for k, (c, x) in enumerate([("#ff8a5c", -2.0), ("#5ad690", 2.9)]):
        plane(0.9, 1.8, (x, 3.4 + k * 0.6, 0.01), rot=(0, 0, 12 - 24 * k), material=M("towel" + c, c, rough=0.8))
    for k, c in enumerate(["#ffd25a", "#e8453c", "#2f8fd6"]):            # surfboards stuck in the sand
        sb = sphere(1.0, (-4.0 + k * 0.55, 7.0, 1.0), scale=(0.24, 0.06, 1.0), material=M("surf" + c, c, rough=0.25, coat=0.8), seg=32)
        sb.rotation_euler = (0, math.radians(-8 + k * 8), 0)
    # little Christmas tree on the sand
    tm = M("xtree", "#2f7a46", rough=0.7)
    for k in range(3):
        cone(0.55 - 0.13 * k, 0.6, (0.9, 6.0, 0.45 + 0.35 * k), material=tm)
    cone(0.08, 0.16, (0.9, 6.0, 1.5), material=glow("#ffd25a", 4.0, "star_g"))
    rnd = random.Random(9)
    for k in range(14):
        a = rnd.uniform(0, 6.28)
        zz = rnd.uniform(0.3, 1.2)
        rr = 0.55 - (zz - 0.2) * 0.36
        sphere(0.05, (0.9 + rr * math.cos(a), 6.0 + rr * math.sin(a), zz), material=M("bauble" + str(k % 3), ["#e8453c", "#ffd25a", "#2f8fd6"][k % 3], rough=0.2, coat=0.8), seg=12)
    # sign
    cylinder(0.06, 2.4, (-1.0, 8.2, 1.2), material=wood("#8a5a3c", "#6e4524", name="signpost"), verts=10)
    plane(2.4, 0.95, (-1.0, 8.1, 2.5), rot=(90, 0, 0), material=emit_image("beach_sign", sign_tex("SUMMER BAY", "AUSTRALIA  -  DECEMBER", bg=(31, 120, 170), fg=(255, 255, 255)), 1.1))
    # HIGH sun
    sun = bpy.data.lights.new("sun", "SUN")
    sun.energy = 4.5
    sun.color = (1.0, 0.95, 0.85)
    sun.angle = math.radians(2)
    so = bpy.data.objects.new("sun", sun)
    bpy.context.scene.collection.objects.link(so)
    so.rotation_euler = (math.radians(22), 0, math.radians(-30))
    area_light((4, -6, 5), (0, 2, 1), 600, 10, "#e8f4ff", "fill")


# ------------------------------------------------------------------ space
TILT = 23.4


def space(sun_loc=(-9.0, 14.0, 0.0), sun_r=3.0):
    world_color("#03050d", 0.15)
    big = sphere(120, (0, 0, 0), material=emit_image("stars", stars_tex(), 1.0), seg=48, name="stardome")
    sun = sphere(sun_r, sun_loc, material=glow("#ffb347", 2.6, "sun_glow"), seg=64, name="sun_ball")
    halo = sphere(sun_r * 1.15, sun_loc, material=mat("sun_halo", "#ff8a2a", emit="#ff8a2a", emit_strength=1.2, alpha=0.3), seg=48)
    for o in (big, sun, halo):
        o.visible_shadow = False
    pl = bpy.data.lights.new("sunlight", "POINT")
    pl.energy = 0
    pl.shadow_soft_size = sun_r
    pl.color = (1.0, 0.93, 0.8)
    po = bpy.data.objects.new("sunlight", pl)
    bpy.context.scene.collection.objects.link(po)
    po.location = sun_loc
    return sun


def sunbeam(direction_deg_z=0.0, energy=4.0):
    """Parallel sunlight travelling along +X rotated by direction_deg_z (lights the Earth evenly)."""
    d = bpy.data.lights.new("sunbeam", "SUN")
    d.energy = energy
    d.color = (1.0, 0.95, 0.86)
    d.angle = math.radians(1)
    o = bpy.data.objects.new("sunbeam", d)
    bpy.context.scene.collection.objects.link(o)
    o.rotation_euler = (0, math.radians(-90), math.radians(direction_deg_z))   # -Z rotated onto +X
    return o


def earth(loc=(0, 0, 0), r=1.0, tilt=TILT, away=True):
    """Earth with its axis tilted by `tilt` degrees; the north pole leans AWAY from the Sun (Sun at -X) if away."""
    e = sphere(r, loc, material=mat("earth", "#ffffff", rough=0.55, image=earth_tex()), seg=64, name="earth")
    axis = cylinder(0.025 * r, r * 2.9, (0, 0, 0), material=glow("#ffd25a", 3.0, "axis_g"), verts=12, bevel=0, name="axis")
    np_ = cone(0.08 * r, 0.22 * r, (0, 0, r * 1.5), material=glow("#ffd25a", 3.0, "axis_g2"), name="northtip")
    root = empty(loc, "earth_root")
    for o in (e, axis, np_):
        o.parent = root
        if o is e:
            o.location = (0, 0, 0)
    root.rotation_euler = (0, math.radians(tilt if away else -tilt), 0)
    return root, e


def orbit_ring(center, rx, ry, z=0.0):
    t = torus(1.0, 0.006, center, material=glow("#6fb6ff", 2.0, "orbit_g"), name="orbit")
    t.scale = (rx, ry, 1.0)
    return t


# ------------------------------------------------------------------ flashlight demo table
def torch(name="torch"):
    body = cylinder(0.07, 0.42, (0, 0, 0.21), material=M("torch_b", "#e8453c", rough=0.3, coat=0.6), verts=24, name=name + "_body")
    head = cone(0.12, 0.16, (0, 0, -0.04), (180, 0, 0), M("torch_h", "#2b3247", rough=0.3, metal=0.6), name=name + "_head")
    lens = cylinder(0.11, 0.01, (0, 0, -0.12), material=glow("#fff4d0", 8.0, "lens_g"), verts=24, bevel=0, name=name + "_lens")
    root = empty((0, 0, 0), name)
    for o in (body, head, lens):
        o.parent = root
    sp = spot_light((0, 0, -0.13), (0, 0, -3), power=120, angle=22, blend=0.15, radius=0.02, color="#fff2cc", name=name + "_spot")
    sp.parent = root
    return root, sp


def demo_table():
    world_color("#1a2030", 0.25)
    w = wood("#a8743f", "#7a4e2a", name="tablewood")
    box((4.0, 3.0, 0.12), (0, 0, -0.06), material=w, bevel=0.02)
    plane(2.4, 2.4, (0, 0, 0.002), material=mat("grid", "#ffffff", rough=0.7, image=grid_tex()), name="grid")
    plane(30, 30, (0, 0, -1.2), material=M("room_floor", "#2a2f3e", rough=0.8))
    plane(30, 12, (0, 6, 4), rot=(90, 0, 0), material=M("room_wall", "#5a6c94", rough=0.9))
    area_light((-3, -3, 4), (0, 0, 0), 160, 4, "#9fb4d8", "room_fill")
