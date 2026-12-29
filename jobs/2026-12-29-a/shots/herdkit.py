# Shared builder for 2026-12-29-a ("Reindeer eyes turn blue every winter"): a reindeer herders' camp on the Arctic
# tundra in two seasons (polar-night winter: deep blue twilight, snow, warm hut windows and a lantern; summer: golden
# low midnight sun on brown-green tundra), our own stylised reindeer (rounded bodies, white necks, big antlers, eyes that
# shine gold or blue), and the inside of the eye (a lit cave of rod cells in front of the tapetum mirror: a lattice of
# collagen fibres that squeezes together and turns from gold to blue; glowing light rays).
# Every design is our own original art; signs are fictional. Exec'd by the shot scripts and assets.py (blendkit loaded).
import math, os, random
import bpy

_keep = {k: globals()[k] for k in ("W", "H", "FPS", "DUR", "SAMPLES") if k in globals()}
exec(compile(open(os.path.join(ROOT, "jobs/2026-12-15-a/shots/seasonkit.py")).read(), "seasonkit", "exec"), globals())
exec(compile(open(os.path.join(ROOT, "jobs/2026-11-29-b/shots/wolfkit.py")).read(), "wolfkit", "exec"), globals())
globals().update(_keep)
_KDIR = os.path.join(ROOT, "jobs/2026-12-29-a/assets")

EYE = {"winter": ("#3a7bff", "#6fb0ff"), "summer": ("#e0a020", "#ffd060")}


def drop_cams():
    for o in list(bpy.data.objects):
        if o.type == "CAMERA" or o.name.startswith("cam_target"):
            bpy.data.objects.remove(o)


def herd_mats(season="winter", glow=2.5):
    """Pre-register reindeer colours under the names wolfkit's elk uses, so quad('elk') draws a reindeer."""
    for tone in ("#8a5b36", "#7d5232", "#94643c"):
        _M["e_body" + tone] = mat("e_body" + tone, {"#8a5b36": "#7a6a5c", "#7d5232": "#6b5a4c", "#94643c": "#86786a"}[tone],
                                  rough=0.9, noise_bump=0.5)
    _M["e_mane"] = mat("e_mane", "#c9bdab", rough=0.95, noise_bump=0.6)
    _M["e_rump"] = mat("e_rump", "#f2ece2", rough=0.9, noise_bump=0.3)
    _M["e_leg"] = mat("e_leg", "#4a3e36", rough=0.85)
    _M["antler"] = mat("antler", "#d9c7a4", rough=0.55)
    if glow > 8:          # cut-outs: keep the eye's colour readable (gold vs blue) instead of blooming to white
        glow = 2.6
    c, e = EYE[season]
    _M["e_eye"] = mat("e_eye", c, rough=0.1, emit=e, emit_strength=glow)


def reindeer(x, y, yaw=0, s=0.72, seed=1, name="rd"):
    root, torso, legs = quad("elk", s=s, name=name, seed=seed, antlers=True)
    # bigger, swept-back reindeer antlers + a brow tine
    am = _M["antler"]
    L, Z = 0.85, 1.22
    hx, hz = (L + 0.34) * s, (Z + 0.62) * s
    for sd in (1, -1):
        b = cylinder(0.02 * s, 0.55 * s, (hx - 0.32 * s, sd * 0.3 * s, hz + 0.62 * s), (sd * -35, -55, 0), am, verts=8, bevel=0,
                     name=name + f"_x{sd}")
        par(b, torso)
        t = cylinder(0.014 * s, 0.22 * s, (hx + 0.02 * s, sd * 0.1 * s, hz + 0.2 * s), (sd * -10, 60, 0), am, verts=6, bevel=0,
                     name=name + f"_br{sd}")
        par(t, torso)
    for o in list(torso.children_recursive):
        if any(t in o.name for t in ("_bm", "_tn", "_x", "_br")):
            o.scale = (1.7, 1.7, 1.0)
        if o.name.startswith(name + "_ch"):
            o.scale = tuple(v * 0.82 for v in o.scale)
    for sd in (1, -1):   # eyeshine: a bigger glowing eye on each side of the head
        ey = sphere(0.034 * s, (hx + 0.07 * s, sd * 0.1 * s, hz + 0.03 * s), 1, _M["e_eye"], seg=14, name=name + f"_shine{sd}")
        par(ey, torso)
    root.location = (x, y, 0)
    root.rotation_euler = (0, 0, math.radians(yaw))
    return root, torso, legs


def birch(x, y, h=3.0, snow=True, seed=1):
    rnd = random.Random(seed)
    bark = M("birch", "#ece6da", rough=0.7, noise_bump=0.6)
    cylinder(0.06 * h / 3, h, (x, y, h / 2), (rnd.uniform(-4, 4), rnd.uniform(-4, 4), 0), bark, verts=10, bevel=0)
    for k in range(5):
        z = h * (0.45 + k * 0.11)
        a = rnd.uniform(0, 360)
        br = cylinder(0.018, h * 0.32, (x + 0.18 * math.cos(math.radians(a)), y + 0.18 * math.sin(math.radians(a)), z),
                      (rnd.uniform(35, 55), 0, a), M("twig", "#5a4636", rough=0.8), verts=6, bevel=0)
    if not snow:
        leaf = M("birchleaf", "#7f9a3a", rough=0.7)
        for k in range(6):
            sphere(h * 0.16, (x + rnd.uniform(-0.35, 0.35), y + rnd.uniform(-0.35, 0.35), h * rnd.uniform(0.75, 1.02)),
                   scale=(1, 1, 0.8), material=leaf, seg=16)
    for k in range(4):   # dark bark marks
        cylinder(0.064 * h / 3, 0.05, (x, y, h * rnd.uniform(0.15, 0.8)), material=M("birchmark", "#2a2622", rough=0.8), verts=10, bevel=0)


def hut(x, y, winter=True):
    logw = wood("#8a5a34", "#5e3a1e", name="hutlogs", scale=3)
    box((3.6, 2.8, 2.3), (x, y, 1.15), material=logw, bevel=0.04)
    for k in range(7):
        cylinder(0.08, 3.7, (x, y - 1.42, 0.16 + k * 0.31), (0, 90, 0), logw, verts=12, bevel=0)
    roofc = "#3a3f4a"
    for s_ in (-1, 1):
        box((2.1, 3.2, 0.18), (x + s_ * 0.9, y, 2.85), (0, s_ * 34, 0), material=M("hutroof", roofc, rough=0.6), bevel=0.03)
        if winter:
            box((2.05, 3.25, 0.14), (x + s_ * 0.88, y - 0.02, 3.02), (0, s_ * 34, 0),
                material=M("snow", "#f4f7fb", rough=0.7, noise_bump=0.3, sss=0.05), bevel=0.05)
    win = M("hutwin", "#ffd9a0", emit="#ffbe6a", emit_strength=6.0 if winter else 0.6)
    for dx in (-1.0, 1.0):
        plane(0.8, 0.7, (x + dx, y - 1.51, 1.35), rot=(90, 0, 0), material=win)
        box((0.95, 0.1, 0.1), (x + dx, y - 1.55, 0.95), material=M("hutframe", "#f0e6d2", rough=0.5), bevel=0.01)
    box((0.9, 0.08, 1.75), (x, y - 1.46, 0.88), material=M("hutdoor", "#2f6a8a", rough=0.5), bevel=0.02)
    cylinder(0.12, 0.9, (x + 0.9, y + 0.5, 3.4), material=M("pipe", "#2a2a2e", rough=0.4, metal=0.6), verts=12)


def woodpile(x, y, winter=True):
    w = M("logend", "#b88a5a", rough=0.8, noise_bump=0.5)
    for r in range(3):
        for k in range(5 - r):
            cylinder(0.12, 1.4, (x, y + (k - (4 - r) / 2) * 0.25, 0.13 + r * 0.22), (0, 90, 90), w, verts=12, bevel=0)
    if winter:
        box((1.5, 1.2, 0.12), (x, y, 0.85), material=M("snow", "#f4f7fb", rough=0.7, noise_bump=0.3, sss=0.05), bevel=0.05)


def storehouse(x, y, winter=True):
    logw = wood("#8a5a34", "#5e3a1e", name="hutlogs", scale=3)
    for dx in (-0.7, 0.7):
        for dy in (-0.6, 0.6):
            cylinder(0.08, 1.2, (x + dx, y + dy, 0.6), material=logw, verts=10, bevel=0)
    box((1.9, 1.7, 1.3), (x, y, 1.85), material=logw, bevel=0.03)
    for s_ in (-1, 1):
        box((1.2, 2.0, 0.12), (x + s_ * 0.5, y, 2.78), (0, s_ * 34, 0),
            material=M("snow", "#f4f7fb", rough=0.7, noise_bump=0.3, sss=0.05) if winter else M("hutroof", "#3a3f4a", rough=0.6), bevel=0.03)


def lantern_post(x, y, on=True):
    cylinder(0.05, 1.9, (x, y, 0.95), material=M("lpost", "#3a2a20", rough=0.6), verts=10)
    box((0.5, 0.06, 0.06), (x + 0.2, y, 1.88), material=M("lpost", "#3a2a20", rough=0.6), bevel=0.01)
    lg = M("lglass", "#ffe2a8", emit="#ffb85a", emit_strength=14.0 if on else 0.5)
    cylinder(0.11, 0.26, (x + 0.42, y, 1.66), material=lg, verts=16)
    cylinder(0.14, 0.04, (x + 0.42, y, 1.81), material=M("lcap", "#2a2a2e", metal=0.6, rough=0.3), verts=16)
    if on:
        l = bpy.data.lights.new("lantern", "POINT")
        l.energy = 260
        l.color = (1.0, 0.72, 0.42)
        l.shadow_soft_size = 0.15
        o = bpy.data.objects.new("lantern", l)
        bpy.context.scene.collection.objects.link(o)
        o.location = (x + 0.42, y, 1.62)


def sled(x, y, yaw=20):
    w = wood("#a8743f", "#7a4e2a", name="sledwood")
    r = empty((x, y, 0), "sled")
    for sd in (-0.32, 0.32):
        box((1.8, 0.06, 0.06), (x, y + sd, 0.06), material=M("runner", "#2a2a2e", metal=0.5, rough=0.3), bevel=0.01)
    box((1.6, 0.8, 0.07), (x, y, 0.32), material=w, bevel=0.02)
    for dx in (-0.6, 0.0, 0.6):
        for sd in (-0.32, 0.32):
            box((0.05, 0.05, 0.27), (x + dx, y + sd, 0.18), material=w, bevel=0.005)
    box((0.7, 0.6, 0.35), (x - 0.3, y, 0.55), (0, 0, 8), material=M("sack", "#b4492f", rough=0.85, noise_bump=0.5), bevel=0.08)


def lichen_patch(x, y, r=0.5, seed=1, uv=False):
    rnd = random.Random(seed)
    m = M("lichen_uv" if uv else "lichen", "#0d0d12" if uv else "#c8ccb0", rough=0.95, noise_bump=0.9)
    for k in range(int(70 * r / 0.5)):
        a, d = rnd.uniform(0, 6.283), r * math.sqrt(rnd.random())
        sphere(rnd.uniform(0.03, 0.06), (x + d * math.cos(a), y + d * math.sin(a), rnd.uniform(0.01, 0.06)), scale=(1, 1, 1.3), material=m, seg=8)


def camp(season="winter", uv=False):
    """The herders' camp. Open floor for people at y -2..3, x -2.5..2.5; the hut at y 6, reindeer around a corral."""
    win = season == "winter"
    herd_mats(season, glow=2.2 if win else 1.4)
    if win:
        world_color("#1d3466", 0.55)
        sky = emit_image("sky_polar", sky_tex((22, 40, 92), (214, 120, 150), sun=None, name="sky_polar"), 1.0)
        ground = M("snow_uv" if uv else "snow", "#dfe6ff" if uv else "#f4f7fb", rough=0.7, noise_bump=0.3, sss=0.05,
                   emit="#c8d0ff" if uv else None, emit_strength=0.25 if uv else 0.0)
    else:
        world_color("#8fb0d8", 0.8)
        sky = emit_image("sky_mid2", sky_tex((92, 150, 222), (255, 190, 110), sun=None, name="sky_mid2"), 1.0)
        ground = M("tundra", "#7f9c46", rough=0.95, noise_bump=0.8)
    plane(220, 140, (0, 46, 60), rot=(90, 0, 0), material=sky, name="sky")
    plane(200, 200, (0, 0, 0), material=ground, name="ground")
    rnd = random.Random(5)
    hill = ground if win else M("tundra2", "#5f8a4a", rough=0.95, noise_bump=0.6)
    for k in range(9):
        sphere(10, (-40 + k * 10 + rnd.uniform(-3, 3), 34 + rnd.uniform(-3, 4), -7.6), scale=(1.8, 1.0, 1.0), material=hill, seg=32)
    if not win:   # summer: heather and moss tufts
        for k in range(160):
            sphere(rnd.uniform(0.04, 0.09), (rnd.uniform(-9, 9), rnd.uniform(-3, 16), 0.02), scale=(1.3, 1.3, 0.6),
                   material=M("heath" + str(k % 3), ["#7a5060", "#5e7a36", "#8a7e44"][k % 3], rough=0.9), seg=10)
    for (px, py, ph, sd) in [(-4.6, 3.6, 3.2, 1), (-6.0, 8.0, 3.8, 2), (5.0, 3.0, 3.0, 3), (6.4, 8.5, 3.6, 4),
                             (-8.5, 13, 4.0, 5), (9.0, 13.5, 3.8, 6), (-2.8, 13.0, 3.4, 7), (3.4, 14.0, 3.6, 8)]:
        birch(px, py, ph, snow=win, seed=sd)
    hut(0.9, 7.0, winter=win)
    lantern_post(1.9, 4.4, on=win)
    sled(2.6, 3.6, 20)
    # corral fence on the left
    fence = wood("#8a5a3c", "#6e4524", name="fence")
    for k in range(8):
        box((0.09, 0.09, 1.0), (-3.4 - k * 0.55, 5.0 + k * 0.5, 0.5), material=fence, bevel=0.01)
    for z in (0.45, 0.85):
        box((0.05, 5.6, 0.06), (-5.3, 6.75, z), (0, 0, 48), material=fence, bevel=0.005)
    woodpile(2.9, 6.0, win)
    storehouse(-1.6, 9.5, win)
    for (bx, by, bh, sd) in [(2.0, 3.3, 3.0, 12), (-2.6, 1.2, 3.6, 13), (2.7, 1.6, 3.2, 14)]:
        birch(bx, by, bh, snow=win, seed=sd)
    if win:
        sn = M("snow", "#f4f7fb", rough=0.7, noise_bump=0.3, sss=0.05)
        rnd3 = random.Random(9)
        for k in range(12):
            sphere(rnd3.uniform(0.3, 0.7), (rnd3.choice((-1, 1)) * rnd3.uniform(2.8, 5.5), rnd3.uniform(-3.5, 2.0), -0.15),
                   scale=(1.6, 1.0, 0.5), material=sn, seg=24)
    # the herd (stays out of the people floor)
    herd = []
    for i, (hx, hy, yaw) in enumerate([(-3.6, 7.0, 20), (-5.0, 9.0, -150), (-2.2, 9.6, 170), (3.8, 9.0, -20),
                                       (5.4, 6.0, 200), (-6.5, 6.5, 40), (-2.9, 4.9, -30), (-4.4, 5.4, 160)]):
        herd.append(reindeer(hx, hy, yaw, s=0.72, seed=i + 1, name=f"rd{i}"))
    for k in range(6):
        lichen_patch(rnd.uniform(-5, 5), rnd.uniform(1.0, 6.0), 0.35, seed=40 + k, uv=uv)
    if win:
        for _ in range(110):
            sphere(rnd.uniform(0.01, 0.02), (rnd.uniform(-5, 5), rnd.uniform(-2, 7), rnd.uniform(0.4, 4.0)),
                   material=M("flake", "#ffffff", emit="#ffffff", emit_strength=0.6), seg=8)
        # polar-night light: a cool moonlit key, pink horizon glow, warm lantern + windows
        sun = bpy.data.lights.new("moon", "SUN")
        sun.energy = 1.1
        sun.color = (0.62, 0.74, 1.0)
        sun.angle = math.radians(3)
        so = bpy.data.objects.new("moon", sun)
        bpy.context.scene.collection.objects.link(so)
        so.rotation_euler = (math.radians(-62), 0, math.radians(-30))
        area_light((4, -6, 5), (0, 2, 1), 1000, 10, "#9fb4ff", "fill")
        area_light((-5, -5, 3), (0, 2, 1), 380, 6, "#ffb48a", "warmfill")
    else:
        sun = bpy.data.lights.new("sun", "SUN")
        sun.energy = 4.6
        sun.color = (1.0, 0.78, 0.5)
        sun.angle = math.radians(2)
        so = bpy.data.objects.new("sun", sun)
        bpy.context.scene.collection.objects.link(so)
        so.rotation_euler = (math.radians(-68), 0, math.radians(-35))
        area_light((4, -6, 5), (0, 2, 1), 1200, 10, "#dfe8ff", "fill")
        area_light((-5, -5, 3), (0, 2, 1), 500, 6, "#ffd8b0", "warmfill")
    return herd


# ------------------------------------------------------------------ inside the eye (illustrative)
def eye_inside(season="summer", spacing=0.34):
    """A lit cave seen from inside the eye: a row of rod cells (front, y 0..3), behind them the tapetum lattice: rows
    of collagen fibres running along X at y 3.6..5.2. Returns the fibre objects (for squeezing)."""
    world_color("#2b4c8e", 0.6)
    back = M("eyeback", "#2c2346", rough=0.8, emit="#3a2a66", emit_strength=0.25)
    plane(80, 40, (0, 9, 6), rot=(90, 0, 0), material=back, name="eyeback")
    plane(80, 80, (0, 0, -0.6), material=M("eyefloor", "#4a2a4e", rough=0.6, emit="#3a2050", emit_strength=0.2), name="eyefloor")
    plane(80, 80, (0, 0, 7.5), material=M("eyeceil", "#352a58", rough=0.7, emit="#2a2050", emit_strength=0.3), name="eyeceil")
    rod = M("rod", "#e6a0b8", rough=0.35, sss=0.25, emit="#d080a8", emit_strength=0.35)
    rnd = random.Random(2)
    rods = []
    for i in range(-7, 8):
        for j in range(2):
            x = i * 0.95 + (0.47 if j % 2 else 0) + rnd.uniform(-0.08, 0.08)
            y = 1.2 + j * 1.1
            h = rnd.uniform(3.6, 4.4)
            c = cylinder(0.11, h, (x, y, h / 2 - 0.5), material=rod, verts=16, bevel=0)
            sphere(0.14, (x, y, h - 0.5), material=rod, seg=16)
            rods.append(c)
    col = "#e6b030" if season == "summer" else "#2f6cff"
    fib = M("fibre_" + season, col, rough=0.18, metal=0.5, coat=0.6, emit=col, emit_strength=0.9)
    fibres = []
    for r in range(5):
        for k in range(14):
            z = -0.2 + k * spacing + (spacing / 2 if r % 2 else 0)
            f = cylinder(0.12, 30, (0, 3.8 + r * spacing * 0.9, z), (0, 90, 0), fib, verts=16, bevel=0)
            fibres.append((f, r, k))
    for x, z, c in ((-5, 6, "#ffd8a8"), (5, 5, "#a8c8ff")):
        area_light((x, -4, z), (0, 3, 2), 900, 6, c)
    return fibres, rods


def ray(p0, p1, color="#fff2c0", r=0.05, strength=18.0, name="ray"):
    """A glowing beam from p0 to p1 (a thin emissive cylinder). Returns it (scale z 0->1 to grow it)."""
    dx, dy, dz = (p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2])
    L = math.sqrt(dx * dx + dy * dy + dz * dz)
    m = M("ray" + color, color, emit=color, emit_strength=strength)
    c = cylinder(r, L, (0, 0, L / 2), material=m, verts=10, bevel=0, name=name)
    bpy.context.view_layer.update()
    for v in c.data.vertices:
        v.co.z += L / 2 - c.location.z if False else 0
    piv = empty(p0, name + "_piv")
    c.location = (0, 0, L / 2)
    c.parent = piv
    yaw = math.atan2(dy, dx)
    pitch = math.acos(max(-1, min(1, dz / L)))
    piv.rotation_euler = (0, pitch, yaw)
    return piv
