# Shared builder for 2026-12-12-a ("How does a hand warmer get hot?"): late-night radio host Ved in his booth (ON AIR
# light, big microphone on a boom, mixing desk, LINE 1 caller screen, acoustic foam, a window onto a snowy city at night),
# a snowy street at dusk (bus shelter, street lamp, a bike with a rusty chain, shop fronts), and the inside of a hand
# warmer packet (iron grains, salt crystals, water drops, charcoal, the porous fabric wall, oxygen molecules, grains
# turning to rust). All brands, screens and signs are fictional. Exec'd by the shot scripts and assets.py (blendkit loaded).
import math, os, random
import bpy
from PIL import Image as _PI, ImageDraw as _PD, ImageFont as _PF

_KDIR = os.path.join(ROOT, "jobs/2026-12-12-a/assets")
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


# ------------------------------------------------------------------ textures (PIL, fictional)
def onair_tex():
    def d_(im, d):
        W, H = im.size
        d.rounded_rectangle([8, 8, W - 8, H - 8], radius=40, fill=(200, 20, 30), outline=(255, 120, 110), width=12)
        d.text((W / 2, H / 2 + 6), "ON AIR", font=_font("Anton-Regular.ttf", 200), fill=(255, 240, 230), anchor="mm")
    return _tex("onair", (900, 320), d_)


def caller_tex():
    def d_(im, d):
        W, H = im.size
        d.rectangle([0, 0, W, H], fill=(10, 18, 36))
        d.rectangle([8, 8, W - 8, H - 8], outline=(63, 169, 255), width=8)
        d.text((40, 70), "LINE 1", font=_font("Anton-Regular.ttf", 110), fill=(255, 210, 90), anchor="lm")
        d.text((40, 200), "CHICAGO", font=_font("Anton-Regular.ttf", 120), fill=(255, 255, 255), anchor="lm")
        d.text((40, 300), "-8 C / 18 F  SNOW", font=_font("Poppins-ExtraBold.ttf", 46), fill=(140, 220, 255), anchor="lm")
        d.ellipse([W - 110, 40, W - 50, 100], fill=(90, 214, 120))
    return _tex("caller", (760, 360), d_)


def city_tex():
    """Night city through the booth window: navy sky, snow dots, lit towers."""
    def d_(im, d):
        W, H = im.size
        for y in range(H):
            t = y / H
            d.line([(0, y), (W, y)], fill=(int(18 + 30 * t), int(28 + 40 * t), int(64 + 60 * t)))
        rnd = random.Random(4)
        x = 0
        while x < W:
            w = rnd.randint(60, 150)
            h = rnd.randint(int(H * 0.25), int(H * 0.8))
            c = rnd.choice([(30, 38, 66), (40, 46, 80), (26, 32, 58)])
            d.rectangle([x, H - h, x + w, H], fill=c)
            for wy in range(H - h + 20, H - 10, 34):
                for wx in range(x + 10, x + w - 14, 26):
                    if rnd.random() < 0.45:
                        d.rectangle([wx, wy, wx + 12, wy + 18], fill=rnd.choice([(255, 214, 140), (255, 190, 110), (230, 240, 255)]))
            x += w + rnd.randint(4, 20)
        for _ in range(420):
            sx, sy, r = rnd.randint(0, W), rnd.randint(0, H), rnd.choice([2, 3, 3, 4])
            d.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(240, 246, 255))
    return _tex("city", (1400, 800), d_)


def packet_tex():
    def d_(im, d):
        W, H = im.size
        d.rectangle([0, 0, W, H], fill=(214, 60, 20))
        d.rectangle([0, int(H * 0.62), W, H], fill=(255, 196, 70))
        for k in range(0, W, 46):
            d.line([(k, 0), (k + 60, int(H * 0.62))], fill=(244, 112, 58), width=10)
        d.text((W / 2, H * 0.2), "HEAT PACK", font=_font("Anton-Regular.ttf", 150), fill=(255, 255, 255), anchor="mm")
        d.text((W / 2, H * 0.42), "AIR ACTIVATED", font=_font("Poppins-ExtraBold.ttf", 60), fill=(255, 236, 210), anchor="mm")
        d.text((W / 2, H * 0.78), "UP TO 10 H", font=_font("Anton-Regular.ttf", 120), fill=(120, 40, 10), anchor="mm")
    return _tex("packet", (900, 640), d_)


def pores_tex():
    """The packet's inner fabric seen from inside: cream non-woven sheet with round micro-holes (alpha)."""
    def d_(im, d):
        W, H = im.size
        d.rectangle([0, 0, W, H], fill=(238, 228, 206, 255))
        rnd = random.Random(9)
        for _ in range(2600):
            x, y = rnd.randint(0, W), rnd.randint(0, H)
            c = rnd.randint(214, 236)
            d.line([(x, y), (x + rnd.randint(-30, 30), y + rnd.randint(-30, 30))], fill=(c, c - 8, c - 26, 255), width=2)
        for gy in range(40, H, 110):
            for gx in range(40 + (gy // 110 % 2) * 55, W, 110):
                d.ellipse([gx - 22, gy - 22, gx + 22, gy + 22], fill=(0, 0, 0, 0))
    return _tex("pores", (1024, 1024), d_, mode="RGBA", bg=(0, 0, 0, 0))


def shop_tex(word, col):
    def d_(im, d):
        W, H = im.size
        d.rectangle([0, 0, W, H], fill=col)
        d.text((W / 2, H / 2 + 4), word, font=_font("Anton-Regular.ttf", 120), fill=(255, 248, 230), anchor="mm")
    return _tex("shop_" + word.lower(), (900, 200), d_)


# ------------------------------------------------------------------ props
def packet(loc=(0, 0, 0), rot=(0, 0, 0), w=0.18, name="packet"):
    """A hand-warmer pouch: a soft orange pillow with the fictional HEAT PACK print on the front face."""
    h = w * 0.71
    x, y, z = loc
    body = box((w, w * 0.1, h), loc, rot=rot, material=M("pk_body", "#e85a28", rough=0.55), bevel=w * 0.04, name=name)
    face = plane(w * 0.96, h * 0.96, (0, -w * 0.052, 0), rot=(90, 0, 0),
                 material=mat("pk_face", "#ffffff", rough=0.5, image=packet_tex()), name=name + "_face")
    face.parent = body
    return body


def mic(loc=(0, 0, 0.78)):
    """A big broadcast microphone on a boom arm clamped to the desk."""
    x, y, z = loc
    dark = M("micd", "#1b1d24", rough=0.3, metal=0.6)
    grille = M("micg", "#9aa3b5", rough=0.35, metal=0.9, noise_bump=0.25)
    cylinder(0.03, 0.5, (x, y + 0.25, z + 0.25), material=dark)                                  # post
    cylinder(0.018, 0.8, (x, y - 0.05, z + 0.62), rot=(62, 0, 0), material=dark)                  # boom
    cylinder(0.018, 0.4, (x, y - 0.38, z + 0.55), rot=(-20, 0, 0), material=dark)                 # drop arm
    cylinder(0.06, 0.24, (x, y - 0.46, z + 0.36), rot=(-10, 0, 0), material=dark, bevel=0.02)     # body
    sphere(0.068, (x, y - 0.48, z + 0.5), scale=(1, 1, 1.25), material=grille, seg=32)             # grille
    torus(0.075, 0.012, (x, y - 0.465, z + 0.4), rot=(-10, 0, 0), material=M("micr", "#ff5c78", rough=0.3, coat=0.6))


def console(loc=(0.8, 2.15, 0.78)):
    x, y, z = loc
    box((1.05, 0.55, 0.1), (x, y, z + 0.05), rot=(-10, 0, 0), material=M("cons", "#2b3247", rough=0.35, coat=0.4), bevel=0.02)
    rnd = random.Random(2)
    for i in range(8):
        cx = x - 0.42 + i * 0.12
        box((0.02, 0.26, 0.01), (cx, y - 0.02, z + 0.11), rot=(-10, 0, 0), material=M("slot", "#11141c"), bevel=0)
        box((0.05, 0.035, 0.035), (cx, y - 0.1 + rnd.uniform(-0.08, 0.08), z + 0.125), rot=(-10, 0, 0),
            material=M("fader", "#f2f2f2", rough=0.3), bevel=0.005)
        sphere(0.016, (cx, y + 0.18, z + 0.15), material=M("led" + str(i % 3), ["#5ad690", "#ffd25a", "#ff5c5c"][i % 3],
               emit=["#5ad690", "#ffd25a", "#ff5c5c"][i % 3], emit_strength=6), seg=12)


def radio_booth(hdri=0.25):
    """The late-night radio booth: x -3..3, y -4..3, floor z 0, ceiling 2.9. Desk along the back wall (top z 0.78)."""
    world_hdri("studio", hdri, backdrop=None)
    world_color("#1c2238", 0.4)
    plane(8, 9, (0, -0.5, 0), material=M("carpet", "#3a3f5c", rough=0.9, noise_bump=0.3), name="floor")
    lathe([(0.0, 0.0), (1.6, 0.0), (1.6, 0.012), (0.0, 0.012)], segments=64, loc=(0.3, 0.2, 0.0),
          material=M("rug", "#a82a22", rough=0.9, noise_bump=0.2), subdiv=0, name="rug")
    wall = M("bwall", "#2c3550", rough=0.8)
    box((6.4, 0.2, 3.0), (0, 3.1, 1.5), material=wall, bevel=0, name="backwall_l")
    box((0.2, 7.4, 3.0), (-3.1, -0.5, 1.5), material=M("bwall2", "#263049", rough=0.8), bevel=0)
    box((0.2, 7.4, 3.0), (3.1, -0.5, 1.5), material=M("bwall3", "#2f3a55", rough=0.8), bevel=0)
    box((6.4, 0.2, 3.0), (0, -4.1, 1.5), material=wall, bevel=0)
    plane(6.4, 7.4, (0, -0.5, 2.95), rot=(180, 0, 0), material=M("bceil", "#202638", rough=0.9))
    # window onto the snowy night city (back wall, right of centre)
    box((2.3, 0.08, 1.45), (0.95, 2.99, 1.75), material=M("wframe", "#141824", rough=0.4, metal=0.4), bevel=0.02)
    plane(2.15, 1.3, (0.95, 2.94, 1.75), rot=(90, 0, 0), material=emit_image("city", city_tex(), 1.3), name="window")
    box((2.3, 0.25, 0.05), (0.95, 2.9, 1.02), material=M("sill", "#3a4058", rough=0.5), bevel=0.01)
    # acoustic foam: wedge tiles on the left wall and the back wall left of the window
    foam = M("foam", "#c8461e", rough=0.95, noise_bump=0.4)
    foam2 = M("foam2", "#1f6f9a", rough=0.95, noise_bump=0.4)
    for iy in range(5):
        for iz in range(4):
            box((0.08, 0.5, 0.5), (-2.98, -2.6 + iy * 0.62, 0.95 + iz * 0.55), rot=(0, 0, 0),
                material=foam if (iy + iz) % 2 == 0 else foam2, bevel=0.06)
    for ix in range(2):
        for iz in range(3):
            box((0.5, 0.08, 0.5), (-2.6 + ix * 0.62, 2.98, 1.0 + iz * 0.55), material=foam if (ix + iz) % 2 else foam2, bevel=0.06)
    # ON AIR light, glowing red, high on the back wall
    box((0.95, 0.12, 0.36), (-1.25, 2.95, 2.45), material=M("oabox", "#15161c", rough=0.3), bevel=0.03)
    plane(0.88, 0.3, (-1.25, 2.885, 2.45), rot=(90, 0, 0), material=emit_image("onair", onair_tex(), 4.0), name="onair")
    area_light((-1.25, 2.6, 2.4), (-1.25, 1.5, 1.2), 60, 0.6, "#ff3b30", "onair_glow")
    # desk along the back wall
    top = wood("#8a5a34", "#62401f", name="desk_wood")
    box((4.6, 0.95, 0.06), (-0.3, 2.3, 0.78), material=top, bevel=0.015, name="desk")
    for dx in (-2.45, 1.85):
        box((0.06, 0.85, 0.75), (dx, 2.3, 0.375), material=M("dleg", "#2b2f3c"), bevel=0.01, name="desk_leg")
    box((4.4, 0.05, 0.6), (-0.3, 2.74, 0.45), material=M("modesty", "#2b2f3c"), bevel=0)
    mic((-0.75, 2.35, 0.81))
    console((0.85, 2.2, 0.81))
    # caller screen on a stand
    box((0.78, 0.05, 0.42), (-1.85, 2.45, 1.12), rot=(0, 0, 14), material=M("bez", "#11151f", rough=0.3), bevel=0.02)
    plane(0.72, 0.36, (-1.844, 2.42, 1.12), rot=(90, 0, 14), material=emit_image("caller", caller_tex(), 1.5), name="caller")
    cylinder(0.025, 0.3, (-1.85, 2.5, 0.92), material=M("stand", "#5a6378", metal=0.6, rough=0.3))
    # headphones, a mug, the hand warmer packet on the desk
    torus(0.09, 0.016, (0.15, 2.1, 0.83), rot=(80, 0, 20), material=M("hp", "#202228", rough=0.4))
    lathe([(0.0, 0), (0.045, 0), (0.05, 0.11), (0.045, 0.11), (0.0, 0.11)], loc=(-0.2, 1.98, 0.81),
          material=M("mug", "#ffd25a", rough=0.3, coat=0.5), name="mug")
    packet((0.25, 1.95, 0.86), rot=(-75, 0, 18), w=0.16, name="desk_packet")
    # record shelf on the right wall
    box((0.3, 1.6, 0.04), (2.85, 0.6, 1.5), material=top, bevel=0.01)
    rnd = random.Random(5)
    for i in range(22):
        c = rnd.choice(["#ff5c78", "#3fa9ff", "#ffd25a", "#5ad690", "#f4efe2", "#9a6bff"])
        box((0.26, 0.02, 0.3), (2.85, -0.1 + i * 0.065, 1.67), rot=(rnd.uniform(-6, 6), 0, 0), material=M("rec" + c, c, rough=0.5), bevel=0.003)
    # lights: warm desk lamp from the left, cool window light, soft top, low warm fill on the floor
    area_light((-1.8, 0.6, 2.6), (-0.4, 2.2, 0.9), 650, 1.6, "#ffd8a8", "key")
    area_light((0.95, 2.6, 1.8), (0.4, 0.0, 1.0), 260, 1.8, "#9fc4ff", "win")
    area_light((0.3, -1.0, 2.85), (0.3, -1.0, 0.0), 500, 3.5, "#fff1dc", "top")
    area_light((2.0, -3.0, 1.6), (0.0, 1.5, 1.0), 220, 3.0, "#c9b8ff", "fill")
    # dressing: a tall speaker and a plant in the front-right corner, a second speaker left of the desk
    for (sx_, sy_) in ((2.55, -1.6), (-2.7, 1.6)):
        box((0.42, 0.4, 1.1), (sx_, sy_, 0.55), material=M("spk", "#1b1d24", rough=0.4), bevel=0.02)
        for zz, rr in ((0.85, 0.13), (0.42, 0.09)):
            cylinder(rr, 0.03, (sx_, sy_ - 0.2, zz), rot=(90, 0, 0), material=M("cone", "#3a3f4e", rough=0.6))
    lathe([(0.0, 0), (0.26, 0.0), (0.3, 0.45), (0.0, 0.45)], loc=(2.4, -0.4, 0), material=M("pot", "#ffd25a", rough=0.5))
    for k in range(7):
        a = k * 0.9
        sphere(0.28, (2.4 + 0.18 * math.cos(a), -0.4 + 0.18 * math.sin(a), 0.75 + 0.12 * (k % 3)), scale=(1, 1, 1.4),
               material=M("leaf", "#3f9f55", rough=0.6, noise_bump=0.3), seg=16)
    pendant = lathe([(0.0, 0.0), (0.22, 0.0), (0.12, 0.16), (0.02, 0.18), (0.0, 0.18)], loc=(0.3, -0.6, 2.45),
                    material=M("shade", "#ffd25a", rough=0.4, coat=0.4), name="pendant")
    sphere(0.06, (0.3, -0.6, 2.46), material=M("bulb", "#fff4d0", emit="#fff1c8", emit_strength=8), seg=16)
    cylinder(0.006, 0.4, (0.3, -0.6, 2.75), material=M("cord", "#111111"))


# ------------------------------------------------------------------ snowy street at dusk
def bike(loc=(2.6, 0.9, 0.0), rot=-8):
    x, y, z = loc
    frame_m = M("bframe", "#2f8fd6", rough=0.35, coat=0.6)
    tyre = M("tyre", "#1a1a1c", rough=0.7)
    rust = M("rust", "#a8461c", rough=0.85, noise_bump=0.5)
    r = math.radians(rot)
    def P(dx, dz):
        return (x + dx * math.cos(r), y + dx * math.sin(r), z + dz)
    for dx in (-0.52, 0.52):
        torus(0.33, 0.03, P(dx, 0.34), rot=(90, 0, rot), material=tyre)
        cylinder(0.012, 0.62, P(dx, 0.34), rot=(90, 0, rot), material=M("spoke", "#c8ccd4", metal=0.8, rough=0.3))
    cylinder(0.022, 0.72, P(0.0, 0.62), rot=(0, 90, rot), material=frame_m)               # top tube
    cylinder(0.022, 0.62, P(-0.22, 0.48), rot=(0, 45, rot), material=frame_m)
    cylinder(0.022, 0.62, P(0.2, 0.47), rot=(0, -35, rot), material=frame_m)
    cylinder(0.02, 0.56, P(-0.3, 0.36), rot=(0, 90, rot), material=frame_m)               # chain stay
    box((0.2, 0.06, 0.05), P(-0.18, 0.82), rot=(0, 0, rot), material=M("saddle", "#3a2a20", rough=0.5), bevel=0.02)
    cylinder(0.015, 0.4, P(0.45, 0.85), rot=(90, 0, rot), material=frame_m)               # bars
    # the rusty chain loop around the chainring and the rear sprocket
    torus(0.11, 0.022, P(0.0, 0.3), rot=(90, 0, rot), material=rust)
    for k in range(18):
        t = k / 17
        torus(0.022, 0.009, P(-0.52 + 0.52 * t, 0.36 + 0.08 * math.sin(t * math.pi) + 0.02), rot=(0, 0, rot), material=rust)
        torus(0.022, 0.009, P(-0.52 + 0.52 * t, 0.22 - 0.02), rot=(0, 0, rot), material=rust)


def sky_tex():
    def d_(im, d):
        W, H = im.size
        top, mid, low = (34, 52, 110), (92, 112, 178), (255, 178, 130)
        for y in range(H):
            t = y / H
            if t < 0.7:
                u = t / 0.7
                c = tuple(int(top[i] + (mid[i] - top[i]) * u) for i in range(3))
            else:
                u = (t - 0.7) / 0.3
                c = tuple(int(mid[i] + (low[i] - mid[i]) * u) for i in range(3))
            d.line([(0, y), (W, y)], fill=c)
    return _tex("sky", (256, 1024), d_)


def winter_street(hdri=0.3):
    world_color("#3a4f86", 0.8)
    plane(90, 40, (0, 13.0, 14.0), rot=(90, 0, 0), material=emit_image("sky", sky_tex(), 1.0), name="sky")
    snow = M("snow", "#f4f7fb", rough=0.7, noise_bump=0.35, sss=0.05)
    plane(60, 60, (0, 0, 0), material=snow, name="ground")
    plane(60, 3.4, (0, 3.6, 0.005), material=M("road", "#6d7484", rough=0.4, noise_bump=0.2), name="road")
    for k in range(-14, 15):
        box((1.4, 0.12, 0.01), (k * 2.6, 3.6, 0.012), material=M("lane", "#e8d27a", rough=0.6), bevel=0)
    box((60, 0.25, 0.14), (0, 1.85, 0.07), material=M("curb", "#c9cfd8", rough=0.6), bevel=0.02)
    rnd = random.Random(11)
    for k in range(40):                                                         # snow banks along the curb
        sphere(0.45, (-14 + k * 0.72 + rnd.uniform(-0.2, 0.2), 1.55, 0.0), scale=(1.4, 0.8, 0.5), material=snow, seg=20)
    # shop fronts across the road
    cols = ["#c8463a", "#2f8fd6", "#ffd25a", "#5ad690", "#9a6bff", "#ff8a5c", "#3fa9ff", "#e0703c"]
    words = ["BAKERY", "BOOKS", "DINER", "HARDWARE", "CAFE", "MARKET", "TOYS", "LAUNDRY"]
    for i in range(8):
        bx = -10.5 + i * 3.0
        h = 4.2 + (i % 3) * 0.9
        box((2.9, 2.0, h), (bx, 7.4, h / 2), material=M("fac" + str(i), cols[i], rough=0.7), bevel=0.02)
        box((2.95, 2.05, 0.22), (bx, 7.4, h + 0.08), material=snow, bevel=0.05)
        plane(2.2, 1.3, (bx, 6.38, 1.0), rot=(90, 0, 0),
              material=M("shopwin", "#ffd9a0", emit="#ffcf8a", emit_strength=2.2), name="shopwin")
        plane(2.3, 0.5, (bx, 6.37, 2.05), rot=(90, 0, 0), material=emit_image("shop" + str(i), shop_tex(words[i], (40, 44, 62)), 1.2))
        for wy in range(2):
            for wx in range(3):
                plane(0.45, 0.6, (bx - 0.85 + wx * 0.85, 6.38, 3.0 + wy * 1.0), rot=(90, 0, 0),
                      material=M("upwin", "#ffe2b0", emit="#ffd28a", emit_strength=1.6 if (i + wx + wy) % 3 else 0.2))
    # bus shelter on the near pavement
    glassm = M("shelter_glass", "#cfe6ff", rough=0.05, transmission=0.9, alpha=0.5)
    post = M("post", "#2b3247", rough=0.4, metal=0.5)
    sx, sy = -2.4, 1.0
    for dx in (-1.1, 1.1):
        for dy in (-0.45, 0.45):
            cylinder(0.04, 2.2, (sx + dx, sy + dy, 1.1), material=post)
    box((2.5, 1.1, 0.08), (sx, sy, 2.22), material=post, bevel=0.02)
    box((2.55, 1.15, 0.14), (sx, sy, 2.32), material=snow, bevel=0.05)
    plane(2.2, 1.9, (sx, sy + 0.45, 1.15), rot=(90, 0, 0), material=glassm)
    box((1.8, 0.35, 0.06), (sx, sy + 0.25, 0.48), material=wood("#a8743f", "#7a4e2a", name="bench"), bevel=0.01)
    plane(0.8, 1.2, (sx + 0.7, sy + 0.44, 1.2), rot=(90, 0, 0),
          material=emit_image("ad", shop_tex("WARM", (232, 92, 40)), 0.9))
    # street lamp
    lx, ly = 1.0, 1.4
    cylinder(0.06, 4.0, (lx, ly, 2.0), material=post)
    cylinder(0.03, 0.8, (lx - 0.35, ly, 3.95), rot=(0, 90, 0), material=post)
    sphere(0.16, (lx - 0.72, ly, 3.88), material=M("lamp", "#fff1c8", emit="#ffd28a", emit_strength=12), seg=24)
    area_light((lx - 0.72, ly, 3.7), (lx - 0.72, ly, 0), 900, 1.0, "#ffcf8a", "lamp_light")
    bike((2.7, 0.7, 0.0), rot=-6)
    cylinder(0.05, 1.0, (3.4, 0.9, 0.5), material=post)                         # post the bike leans on
    # falling snow (frozen in the still)
    for _ in range(260):
        sphere(rnd.uniform(0.012, 0.03), (rnd.uniform(-6, 7), rnd.uniform(-3, 6), rnd.uniform(0.3, 5.0)),
               material=M("flake", "#ffffff", emit="#ffffff", emit_strength=0.6), seg=8)
    # sky glow + lights: low cool dusk key, warm shop spill, soft fill
    area_light((-6, -6, 8), (0, 3, 0), 1800, 12, "#cfe0ff", "key")
    area_light((0, 6.0, 1.5), (0, 0, 0.8), 900, 10, "#ffc98a", "shops")
    area_light((5, -5, 3), (0, 2, 1), 700, 8, "#e8ecff", "fill")


# ------------------------------------------------------------------ inside the packet
GRAINS = []


def packet_inside(n_iron=260, seed=3, area=(-3.0, 3.0, -1.0, 4.0), rust_wave=None, dur=3.4, wall=True):
    """A warm-lit cave of iron grains (dark metal), salt cubes, water drops and charcoal lumps; the porous fabric wall
    at +Y. rust_wave = (t0, t1): rust shells grow on the grains in a wave from far (+Y) to near, plus a warm glow."""
    world_color("#3a2a24", 0.7)
    rnd = random.Random(seed)
    x0, x1, y0, y1 = area
    plane(30, 30, (0, 0, -0.05), material=M("bed", "#4a3b33", rough=0.9, noise_bump=0.5), name="bed")
    iron = M("iron", "#55575e", rough=0.45, metal=0.75, noise_bump=0.6)
    rustm = M("rustg", "#9a3208", rough=0.85, noise_bump=0.7, emit="#ff4a08", emit_strength=0.9)
    salt = M("salt", "#f4f6fb", rough=0.2, transmission=0.6, coat=0.6)
    water = M("water", "#cfe9ff", rough=0.02, transmission=0.95, ior=1.33, coat=1.0)
    coal = M("coal", "#141416", rough=0.9, noise_bump=0.8)
    verm = M("verm", "#c9a45a", rough=0.6, metal=0.3, noise_bump=0.3)
    GRAINS.clear()
    for i in range(n_iron):
        r = rnd.uniform(0.09, 0.2)
        loc = (rnd.uniform(x0, x1), rnd.uniform(y0, y1), r * 0.7 + rnd.uniform(-0.02, 0.06))
        g = sphere(r, loc, scale=(1 + rnd.uniform(-0.2, 0.25), 1 + rnd.uniform(-0.2, 0.25), 0.85), material=iron, seg=14)
        g.rotation_euler = (rnd.uniform(0, 3), rnd.uniform(0, 3), rnd.uniform(0, 3))
        GRAINS.append((g, r, loc))
    for i in range(int(n_iron * 0.09)):
        s = rnd.uniform(0.08, 0.14)
        box((s, s, s), (rnd.uniform(x0, x1), rnd.uniform(y0, y1), s * 0.9), rot=(rnd.uniform(0, 40), rnd.uniform(0, 40), rnd.uniform(0, 90)),
            material=salt, bevel=0.01)
    for i in range(int(n_iron * 0.08)):
        s = rnd.uniform(0.07, 0.13)
        sphere(s, (rnd.uniform(x0, x1), rnd.uniform(y0, y1), s * 1.4 + 0.12), scale=(1, 1, 0.85), material=water, seg=20)
    for i in range(int(n_iron * 0.07)):
        s = rnd.uniform(0.12, 0.22)
        box((s, s * 0.8, s * 0.6), (rnd.uniform(x0, x1), rnd.uniform(y0, y1), s * 0.35), rot=(rnd.uniform(0, 30), rnd.uniform(0, 30), rnd.uniform(0, 90)),
            material=coal, bevel=0.03)
    for i in range(int(n_iron * 0.06)):
        s = rnd.uniform(0.16, 0.26)
        box((s, s * 0.7, 0.025), (rnd.uniform(x0, x1), rnd.uniform(y0, y1), 0.2 + rnd.uniform(0, 0.1)),
            rot=(rnd.uniform(-30, 30), rnd.uniform(-30, 30), rnd.uniform(0, 90)), material=verm, bevel=0.005)
    if wall:
        # the porous fabric wall, lit from outside (cold blue daylight through the holes)
        plane(14, 5, (0, y1 + 0.6, 2.2), rot=(90, 0, 0), material=mat("fabric", "#ffffff", rough=0.8, image=pores_tex()), name="fabric")
        area_light((0, y1 + 3.0, 2.0), (0, y1, 1.5), 3500, 10, "#cfe6ff", "outside")
    plane(30, 30, (0, 0, 5.5), rot=(180, 0, 0), material=M("roof", "#5a4638", rough=0.9), name="roof")
    area_light((-2.5, -2.0, 3.5), (0, 1.5, 0), 900, 4, "#ffe0c0", "key")
    area_light((3, 0, 2.0), (0, 1.5, 0), 300, 4, "#ffb070", "fill")
    heat = None
    if rust_wave:
        t0, t1 = rust_wave
        for g, r, loc in GRAINS:
            frac = (y1 - loc[1]) / (y1 - y0)                       # far first
            t = t0 + (t1 - t0) * frac + rnd.uniform(-0.15, 0.15)
            sh = sphere(r * 1.07, loc, scale=tuple(g.scale), material=rustm, seg=14)
            sh.rotation_euler = g.rotation_euler
            if t <= -0.2:                                          # already rust when the shot starts
                continue_full = True
                key(sh, 0, scale=tuple(g.scale), ease="LINEAR")
                continue
            t = max(0.05, t)
            key(sh, 0, scale=(0.001, 0.001, 0.001), ease="LINEAR")
            key(sh, t, scale=(0.001, 0.001, 0.001), ease="LINEAR")
            key(sh, t + 0.35, scale=tuple(g.scale))
        heat = bpy.data.lights.new("heat", "POINT")
        heat.color = (1.0, 0.45, 0.15)
        heat.shadow_soft_size = 2.0
        ho = bpy.data.objects.new("heat", heat)
        bpy.context.scene.collection.objects.link(ho)
        ho.location = (0, (y0 + y1) / 2, 1.2)
        for t, e in ((0, 0.0), (t0, 50.0), (t1 + 0.4, 2600.0), (dur, 3200.0)):
            heat.energy = e
            heat.keyframe_insert("energy", frame=int(round(t * FPS)) + 1)
    return heat


def o2(loc, name="o2"):
    """An oxygen molecule: two pale-blue glowing balls, parented to the first."""
    m = M("o2m", "#1f6fff", rough=0.2, emit="#2f7fff", emit_strength=5.0, coat=0.6)
    a = sphere(0.07, loc, material=m, seg=16, name=name)
    b = sphere(0.07, (0.1, 0, 0), material=m, seg=16, name=name + "b")
    b.parent = a
    return a
