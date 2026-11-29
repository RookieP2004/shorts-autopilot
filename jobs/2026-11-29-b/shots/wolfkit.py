# Shared builder for 2026-11-29-b ("What if you dropped 14 wolves into Yellowstone?"): our own stylised grey wolves and
# elk (rounded bodies, legs on hip/shoulder pivots for a trot), an autumn valley (golden grass, a meandering river with
# gravel banks, willow thickets that can grow, aspen groves, pines, snow-capped mountains), and Time-traveller Ved's
# overlook (a timber viewing deck above the valley, a brass time ring, a big pocket watch on a post).
# Exec'd by the shot scripts and assets.py (blendkit helpers already loaded). Built from primitives; original designs.
import math, random
import bpy


def par(child, parent):
    if parent.get("_fresh", True):                               # make sure the parent's world matrix is current once
        bpy.context.view_layer.update()
        parent["_fresh"] = False
    child.parent = parent
    child.matrix_parent_inverse = parent.matrix_world.inverted()
    return child


_M = {}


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


def quad(kind="wolf", s=1.0, name="q", seed=1, antlers=True):
    """A four-legged animal facing +X, root at the feet. Returns (root, torso, legs) with legs = [(pivot, phase)]."""
    rnd = random.Random(seed)
    if kind == "wolf":
        tone = rnd.choice(["#8a8a86", "#7b7a76", "#9a958c", "#5f5f5c"])
        body = M("w_body" + tone, tone, rough=0.9, noise_bump=0.5)
        belly = M("w_belly", "#d9d2c4", rough=0.9, noise_bump=0.4)
        dark = M("w_dark", "#3a3936", rough=0.8)
        L, R, Z = 0.55, 0.19, 0.62            # half body length, body radius, body height
        leg_h = 0.56
    else:
        tone = rnd.choice(["#8a5b36", "#7d5232", "#94643c"])
        body = M("e_body" + tone, tone, rough=0.9, noise_bump=0.5)
        belly = M("e_rump", "#e6cf9e", rough=0.9, noise_bump=0.3)
        dark = M("e_mane", "#4a3020", rough=0.9, noise_bump=0.5)
        L, R, Z = 0.85, 0.34, 1.22
        leg_h = 1.0
    hoof = M("hoof", "#2a2420", rough=0.6)
    root = empty((0, 0, 0), name)
    torso = empty((0, 0, 0), name + "_torso")
    par(torso, root)
    parts = []
    parts.append(sphere(1.0, (0, 0, Z * s), (L * s, R * s * 0.95, R * s), body, seg=36, name=name + "_b"))
    parts.append(sphere(1.0, (L * 0.62 * s, 0, (Z + 0.03) * s), (R * 1.15 * s, R * 1.02 * s, R * 1.15 * s),
                        dark if kind == "elk" else body, seg=28, name=name + "_ch"))
    parts.append(sphere(1.0, (-L * 0.78 * s, 0, (Z + 0.02) * s), (R * 0.75 * s, R * 0.85 * s, R * 0.85 * s),
                        belly if kind == "elk" else body, seg=24, name=name + "_rp"))
    parts.append(sphere(1.0, (0.05 * s, 0, (Z - R * 0.55) * s), (L * 0.8 * s, R * 0.7 * s, R * 0.45 * s), belly if kind == "wolf" else body,
                        seg=24, name=name + "_bl"))
    # neck + head
    if kind == "wolf":
        nk = sphere(1.0, (L * 0.95 * s, 0, (Z + 0.14) * s), (0.17 * s, 0.13 * s, 0.17 * s), body, seg=24, name=name + "_nk")
        nk.rotation_euler = (0, math.radians(-35), 0)
        hx, hz = (L + 0.26) * s, (Z + 0.26) * s
        parts += [nk, sphere(1.0, (hx, 0, hz), (0.15 * s, 0.12 * s, 0.12 * s), body, seg=28, name=name + "_hd")]
        sn = cone(0.075 * s, 0.26 * s, (hx + 0.2 * s, 0, hz - 0.03 * s), (0, 96, 0), body, name=name + "_sn")
        sn.scale = (0.75, 1.0, 1.0)
        parts.append(sn)
        parts.append(sphere(1.0, (hx + 0.16 * s, 0, hz - 0.075 * s), (0.1 * s, 0.045 * s, 0.03 * s), belly, seg=16, name=name + "_jaw"))
        parts.append(sphere(0.026 * s, (hx + 0.33 * s, 0, hz - 0.04 * s), 1, dark, seg=10, name=name + "_ns"))
        for sd in (1, -1):
            e = cone(0.06 * s, 0.16 * s, (hx - 0.04 * s, sd * 0.075 * s, hz + 0.14 * s), (sd * 10, -8, 0), body, name=name + f"_ear{sd}")
            e.scale = (0.6, 1.0, 1.0)
            parts.append(e)
            parts.append(sphere(0.016 * s, (hx + 0.09 * s, sd * 0.065 * s, hz + 0.03 * s), 1, M("w_eye", "#d9a536", rough=0.2), seg=10, name=name + f"_ey{sd}"))
        tl = sphere(1.0, (-(L + 0.22) * s, 0, (Z - 0.05) * s), (0.26 * s, 0.07 * s, 0.07 * s), body, seg=20, name=name + "_tl")
        tl.rotation_euler = (0, math.radians(32), 0)
        parts.append(tl)
        parts.append(sphere(1.0, (-(L + 0.42) * s, 0, (Z - 0.17) * s), (0.08 * s, 0.05 * s, 0.05 * s), dark, seg=12, name=name + "_tt"))
    else:
        nk = sphere(1.0, ((L + 0.12) * s, 0, (Z + 0.32) * s), (0.2 * s, 0.17 * s, 0.36 * s), dark, seg=24, name=name + "_nk")
        nk.rotation_euler = (0, math.radians(30), 0)
        parts.append(nk)
        hx, hz = (L + 0.34) * s, (Z + 0.62) * s
        hd = sphere(1.0, (hx, 0, hz), (0.26 * s, 0.12 * s, 0.13 * s), body, seg=24, name=name + "_hd")
        hd.rotation_euler = (0, math.radians(28), 0)
        parts.append(hd)
        parts.append(sphere(0.05 * s, (hx + 0.2 * s, 0, hz - 0.12 * s), 1, dark, seg=12, name=name + "_mz"))
        for sd in (1, -1):
            parts.append(cone(0.05 * s, 0.16 * s, (hx - 0.12 * s, sd * 0.12 * s, hz + 0.08 * s), (sd * 55, -20, 0), body, name=name + f"_ear{sd}"))
            parts.append(sphere(0.02 * s, (hx + 0.06 * s, sd * 0.09 * s, hz + 0.02 * s), 1, M("e_eye", "#1c1612", rough=0.2), seg=10, name=name + f"_ey{sd}"))
        if antlers:
            am = M("antler", "#e2d2b0", rough=0.6)
            for sd in (1, -1):
                bx, by, bz = hx - 0.1 * s, sd * 0.07 * s, hz + 0.1 * s
                beam = cylinder(0.022 * s, 0.75 * s, (bx - 0.12 * s, by + sd * 0.12 * s, bz + 0.32 * s), (sd * -20, -28, 0), am, verts=8, bevel=0, name=name + f"_bm{sd}")
                parts.append(beam)
                for k in range(3):
                    t = cylinder(0.015 * s, 0.28 * s, (bx - 0.02 * s - k * 0.09 * s, by + sd * (0.1 + k * 0.05) * s, bz + (0.2 + k * 0.18) * s),
                                 (sd * -10, 35, 0), am, verts=6, bevel=0, name=name + f"_tn{sd}{k}")
                    parts.append(t)
        parts.append(sphere(1.0, (-(L + 0.05) * s, 0, (Z + 0.12) * s), (0.06 * s, 0.05 * s, 0.08 * s), belly, seg=12, name=name + "_tl"))
    for p in parts:
        par(p, torso)
    legs = []
    # trot: diagonal pairs move together
    for fx, sd, ph in ((1, 1, 0.0), (1, -1, 0.5), (-1, 1, 0.5), (-1, -1, 0.0)):
        px = fx * L * 0.62 * s
        pz = (Z - 0.05) * s
        pv = empty((px, sd * R * 0.55 * s, pz), name + f"_leg{fx}{sd}")
        par(pv, torso)
        th = sphere(1.0, (px, sd * R * 0.55 * s, pz - 0.14 * s), (0.09 * s * (1.5 if kind == "elk" else 1), 0.07 * s * (1.4 if kind == "elk" else 1), 0.18 * s * (1.4 if kind == "elk" else 1)),
                    body, seg=16, name=name + f"_th{fx}{sd}")
        par(th, pv)
        lr = 0.035 if kind == "wolf" else 0.045
        lg = cylinder(lr * s, leg_h * 0.8 * s, (px, sd * R * 0.55 * s, (leg_h * 0.42) * s), (0, 0, 0),
                      M("w_leg", "#6d6b66") if kind == "wolf" else M("e_leg", "#5a3c26"), verts=10, bevel=0, name=name + f"_lg{fx}{sd}")
        par(lg, pv)
        ft = sphere(1.0, (px + 0.03 * s, sd * R * 0.55 * s, 0.03 * s), (0.055 * s, 0.045 * s, 0.035 * s), dark if kind == "wolf" else hoof, seg=12, name=name + f"_ft{fx}{sd}")
        par(ft, pv)
        legs.append((pv, ph))
    return root, torso, legs


def gait(torso, legs, t0, t1, period=0.5, swing=26, bob=0.03, s=1.0, phase=0.0):
    """Trot / walk between t0 and t1: diagonal legs swing together, the body bobs twice per stride."""
    n = max(4, int((t1 - t0) / period * 8))
    for i in range(n + 1):
        t = t0 + (t1 - t0) * i / n
        u = (t - t0) / period + phase
        for pv, ph in legs:
            key(pv, t, rot=(0, swing * math.sin(2 * math.pi * (u + ph)), 0), ease="LINEAR")
        key(torso, t, loc=(0, 0, bob * s * abs(math.sin(2 * math.pi * u))), ease="LINEAR")


def graze(torso, t0, t1, dip=8, period=2.2, phase=0.0):
    n = max(4, int((t1 - t0) / period * 6))
    for i in range(n + 1):
        t = t0 + (t1 - t0) * i / n
        key(torso, t, rot=(0, dip * (0.5 + 0.5 * math.sin(2 * math.pi * ((t - t0) / period + phase))), 0), ease="LINEAR")


def sky_sun(sun_rot=(52, -8, -40), energy=4.2, sky=(0.28, 0.5, 0.92)):
    world_color(sky, 0.9)
    sun = bpy.data.lights.new("sun", "SUN")
    sun.energy = energy
    sun.color = (1.0, 0.9, 0.76)
    sun.angle = math.radians(3)
    so = bpy.data.objects.new("sun", sun)
    bpy.context.scene.collection.objects.link(so)
    so.rotation_euler = tuple(math.radians(a) for a in sun_rot)
    return so


def hair_grass(area, count, seed=2, length=0.2, z=0.0, c0=(0.42, 0.36, 0.12), c1=(0.9, 0.78, 0.42), name="grass"):
    x0, x1, y0, y1 = area
    bpy.ops.mesh.primitive_plane_add(size=1, location=((x0 + x1) / 2, (y0 + y1) / 2, z + 0.002))
    pl = bpy.context.object
    pl.scale = (x1 - x0, y1 - y0, 1)
    bpy.ops.object.transform_apply(scale=True)
    pl.name = name
    pl.data.materials.append(M("ground", "#a88d4a", rough=0.95, noise_bump=0.8))
    wm = bpy.data.materials.new(name + "_hair")
    wm.use_nodes = True
    nt = wm.node_tree
    bs = nt.nodes.get("Principled BSDF")
    hi = nt.nodes.new("ShaderNodeHairInfo")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (*c0, 1)
    ramp.color_ramp.elements[1].color = (*c1, 1)
    nt.links.new(hi.outputs["Intercept"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = 0.7
    pl.data.materials.append(wm)
    mod = pl.modifiers.new("hair", "PARTICLE_SYSTEM")
    ps = mod.particle_system.settings
    ps.type = "HAIR"
    ps.count = int(count)
    ps.hair_length = length
    ps.material = 2
    ps.use_advanced_hair = True
    ps.factor_random = 0.08
    try:
        ps.radius_scale = 0.01
        ps.root_radius = 1.0
        ps.tip_radius = 0.3
    except Exception:
        pass
    ps.child_type = "NONE"
    mod.particle_system.seed = seed
    return pl


RIVER_OFF = 1.5


def river_x(y, amp=2.2, k=16.0, off=None):
    off = RIVER_OFF if off is None else off
    return off + amp * math.sin(y / k * 2 * math.pi) + 0.6 * math.sin(y / 5.3)


def strip(points, width, z, material, name):
    """A flat ribbon along (x, y) points."""
    verts, faces = [], []
    for i, (x, y) in enumerate(points):
        if i + 1 < len(points):
            dx, dy = points[i + 1][0] - x, points[i + 1][1] - y
        else:
            dx, dy = x - points[i - 1][0], y - points[i - 1][1]
        n = math.hypot(dx, dy) or 1
        nx, ny = -dy / n, dx / n
        w = width if not callable(width) else width(y)
        verts += [(x + nx * w / 2, y + ny * w / 2, z), (x - nx * w / 2, y - ny * w / 2, z)]
        if i:
            a = 2 * (i - 1)
            faces.append((a, a + 1, a + 3, a + 2))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.data.materials.append(material)
    return ob


def river(y0=-20, y1=90, width=2.4):
    pts = [(river_x(y), y) for y in [y0 + i * 0.5 for i in range(int((y1 - y0) / 0.5) + 1)]]
    strip(pts, width + 2.6, 0.01, M("gravel", "#b9a88c", rough=0.95, noise_bump=1.0), "bank")
    water = M("water", "#3f86b8", rough=0.04, coat=0.6)
    strip(pts, width, 0.03, water, "river")


def willow(loc, h=2.2, seed=1, name="wil"):
    """A willow thicket: a root empty with red-brown stems and soft yellow-green leaf clumps; scale the root to grow it."""
    rnd = random.Random(seed)
    root = empty(loc, name)
    stem = M("wil_stem", "#8a3d24", rough=0.8)
    leaves = [M("wil_l" + c, c, rough=0.85, sss=0.1) for c in ("#c9b23e", "#9fae3a", "#d6a13a")]
    x, y, z = loc
    for k in range(9):
        a = rnd.uniform(0, 2 * math.pi)
        tilt = rnd.uniform(6, 22)
        hh = h * rnd.uniform(0.7, 1.05)
        c = cylinder(0.025, hh, (x + math.cos(a) * 0.15, y + math.sin(a) * 0.15, z + hh / 2), (tilt * math.sin(a), -tilt * math.cos(a), 0),
                     stem, verts=6, bevel=0, name=name + f"_s{k}")
        par(c, root)
    for k in range(14):
        b = sphere(h * 0.15 * rnd.uniform(0.8, 1.2), (x + rnd.uniform(-0.55, 0.55), y + rnd.uniform(-0.55, 0.55), z + h * rnd.uniform(0.22, 0.95)),
                   (0.8, 0.8, 1.5), rnd.choice(leaves), seg=12, name=name + f"_l{k}")
        par(b, root)
    return root


def aspen(loc, h=6.0, seed=1, name="asp"):
    rnd = random.Random(seed)
    x, y, z = loc
    bark = M("asp_bark", "#ece8dc", rough=0.7, noise_bump=0.4)
    cylinder(0.12 * h / 6, h * 0.8, (x, y, z + h * 0.4), (rnd.uniform(-3, 3), rnd.uniform(-3, 3), 0), bark, verts=10, bevel=0, name=name + "_t")
    for k in range(3):
        c = rnd.choice(["#f2c230", "#e8a925", "#f5d55a"])
        sphere(h * 0.17 * rnd.uniform(0.8, 1.2), (x + rnd.uniform(-0.5, 0.5), y + rnd.uniform(-0.5, 0.5), z + h * (0.72 + 0.1 * k)),
               (1.0, 1.0, 1.3), M("asp_l" + c, c, rough=0.8, sss=0.1), seg=16, name=name + f"_c{k}")


def pine(loc, h=8.0, name="pine"):
    x, y, z = loc
    m = M("pine", "#2f5a3a", rough=0.85)
    cylinder(0.12, h * 0.3, (x, y, z + h * 0.15), (0, 0, 0), M("pine_t", "#5a3f2a"), verts=8, bevel=0, name=name + "_t")
    for k in range(3):
        cone(h * (0.26 - 0.06 * k), h * 0.42, (x, y, z + h * (0.38 + 0.2 * k)), (0, 0, 0), m, name=name + f"_c{k}")


def mountains(y=120, seed=4):
    rnd = random.Random(seed)
    rock = M("mtn", "#7e8ba3", rough=0.95)
    snow = M("snow", "#f4f6fa", rough=0.7)
    for k in range(11):
        x = -220 + k * 44 + rnd.uniform(-12, 12)
        hh = rnd.uniform(34, 58)
        r = rnd.uniform(60, 85)
        yy = y + rnd.uniform(0, 50)
        m = cone(r, hh, (x, yy, hh / 2 - 2), (0, 0, rnd.uniform(0, 40)), rock, name=f"mtn{k}")
        m.scale = (1.0, rnd.uniform(0.6, 0.9), 1.0)
        c = cone(r * 0.22, hh * 0.22, (x, yy, hh - 2 - hh * 0.11 + 0.4), (0, 0, 0), snow, name=f"snow{k}")
        c.scale = m.scale
    hill = M("hill", "#8f8a55", rough=0.95)
    for k in range(7):
        sphere(26, (rnd.uniform(-110, 110), y - 35 + rnd.uniform(-10, 10), -16), (2.2, 1.0, 0.85), hill, seg=24, name=f"hill{k}")


def valley(seed=3, grass_area=(-10, 10, -6, 24), n_grass=8000, willows_at=None, aspens=True, pines=True, wscale=1.0):
    """The Lamar-style valley in autumn. Returns the list of willow roots (scale them to grow)."""
    rnd = random.Random(seed)
    so = sky_sun()
    plane(500, 500, (0, 0, 0), material=M("ground", "#a88d4a", rough=0.95, noise_bump=0.8), name="groundplane")
    gx0, gx1, gy0, gy1 = grass_area
    dens = n_grass / max(1.0, (gx1 - gx0) * (gy1 - gy0))
    yy = gy0
    while yy < gy1:
        xr = river_x(yy + 1.0)
        for a, b in ((gx0, xr - 2.4), (xr + 2.4, gx1)):
            if b - a > 0.3:
                hair_grass((a, b, yy, yy + 2.0), int(dens * (b - a) * 2.0), seed=seed + int(yy * 3) + (a > xr), name=f"gr{yy:.0f}_{a > xr}")
        yy += 2.0
    river()
    mountains()
    ws = []
    for i, yy in enumerate(willows_at or []):
        for sd in (1, -1):
            x = river_x(yy) + sd * rnd.uniform(1.6, 2.2)
            r = willow((x, yy + rnd.uniform(-0.6, 0.6), 0), h=rnd.uniform(1.8, 2.6), seed=i * 7 + (sd > 0), name=f"wil{i}{sd}")
            r.scale = (wscale, wscale, wscale)
            ws.append(r)
    if aspens:
        for k in range(14):
            aspen((rnd.uniform(-26, -11), rnd.uniform(18, 46), 0), rnd.uniform(5, 8), seed=k, name=f"asp{k}")
    if pines:
        for k in range(40):
            side = -1 if k % 2 else 1
            pine((side * rnd.uniform(16, 60), rnd.uniform(40, 85), 0), rnd.uniform(6, 11), name=f"pine{k}")
    return ws


def time_ring(loc=(0, 0, 0), r=1.05, name="ring"):
    """Ved's brass time ring: a standing brass hoop on a base with a glowing rim and a clock dial behind its centre."""
    x, y, z = loc
    brass = metal("#d1a14a", 0.28, name="brass")
    torus(r, 0.07, (x, y, z + r + 0.12), (90, 0, 0), brass, name=name + "_hoop")
    torus(r - 0.12, 0.018, (x, y, z + r + 0.12), (90, 0, 0), glow("#7fe9ff", 5.0, name="ringglow"), name=name + "_glow")
    box((0.9, 0.5, 0.14), (x, y, z + 0.07), (0, 0, 0), wood("#6e4a2c", "#4a301c", name="ringbase"), bevel=0.03, name=name + "_base")
    for k in range(12):
        a = math.radians(k * 30)
        box((0.04, 0.02, 0.12 if k % 3 else 0.2), (x + math.sin(a) * (r - 0.26), y, z + r + 0.12 + math.cos(a) * (r - 0.26)),
            (0, -k * 30, 0), brass, bevel=0.005, name=name + f"_tk{k}")


def pocket_watch(loc=(0, 0, 0), r=0.16, rot=(70, 0, 20), name="watch"):
    brass = metal("#d9a441", 0.22, name="watchbrass")
    root = empty(loc, name)
    case = cylinder(r, r * 0.28, loc, (0, 0, 0), brass, verts=48, bevel=0.01, name=name + "_case")
    face = cylinder(r * 0.86, 0.005, (loc[0], loc[1], loc[2] + r * 0.15), (0, 0, 0), M("watchface", "#f6efe2", rough=0.4), verts=48, bevel=0, name=name + "_face")
    ink = M("watchink", "#1d2430", rough=0.4)
    parts = [case, face]
    for k in range(12):
        a = math.radians(k * 30)
        parts.append(box((0.008, 0.02, 0.004), (loc[0] + math.sin(a) * r * 0.7, loc[1] + math.cos(a) * r * 0.7, loc[2] + r * 0.16),
                         (0, 0, -k * 30), ink, bevel=0, name=name + f"_t{k}"))
    parts.append(box((0.006, r * 0.5, 0.004), (loc[0], loc[1] + r * 0.24, loc[2] + r * 0.17), (0, 0, 0), ink, bevel=0, name=name + "_hm"))
    parts.append(box((0.008, r * 0.35, 0.004), (loc[0] + r * 0.15, loc[1] + r * 0.05, loc[2] + r * 0.17), (0, 0, -70), ink, bevel=0, name=name + "_hh"))
    parts.append(torus(r * 0.2, 0.012, (loc[0], loc[1] + r * 1.12, loc[2]), (0, 0, 0), brass, name=name + "_bow"))
    parts.append(cylinder(r * 0.1, r * 0.2, (loc[0], loc[1] + r * 1.0, loc[2]), (90, 0, 0), brass, verts=16, bevel=0, name=name + "_crown"))
    for p in parts:
        par(p, root)
    root.rotation_euler = tuple(math.radians(a) for a in rot)
    return root


def overlook():
    """Time-traveller Ved's deck: plank deck at z=0 on the valley rim, railing, a brass time ring, a watch on a post,
    a trail sign; the valley 6 m below stretches away to the mountains."""
    rnd = random.Random(2)
    so = sky_sun(sun_rot=(50, -6, -48))
    # the valley below (z = -6)
    plane(500, 500, (0, 60, -6), material=M("ground", "#a88d4a", rough=0.95, noise_bump=0.8), name="valleyfloor")
    pts = [(river_x(y, amp=5, k=40, off=4), y) for y in [10 + i for i in range(120)]]
    strip(pts, 5.4, -5.97, M("gravel", "#b9a88c", rough=0.95, noise_bump=1.0), "bank")
    strip(pts, 3.0, -5.94, M("water", "#3f86b8", rough=0.04, coat=0.6), "river")
    for k in range(40):
        y = rnd.uniform(14, 80)
        x = river_x(y, amp=5, k=40, off=4) + rnd.choice([-1, 1]) * rnd.uniform(2.5, 4)
        willow((x, y, -6), h=rnd.uniform(1.8, 2.6), seed=k, name=f"vw{k}")
    for k in range(16):
        aspen((rnd.uniform(-40, -14), rnd.uniform(30, 70), -6), rnd.uniform(6, 9), seed=k, name=f"asp{k}")
    for k in range(50):
        side = -1 if k % 2 else 1
        pine((side * rnd.uniform(22, 80), rnd.uniform(50, 100), -6), rnd.uniform(7, 12), name=f"pine{k}")
    mountains(y=140)
    # rim of the cliff: a grassy ledge with rocks, the deck on top
    plane(16, 14, (0, -3.0, -0.02), material=M("ledge", "#8c7a45", rough=0.95, noise_bump=0.8), name="ledge")
    for i, ar in enumerate(((-8, -2.75, -9, 4), (2.75, 8, -9, 4), (-2.75, 2.75, -9, -2.2))):
        hair_grass(ar, int(160 * (ar[1] - ar[0]) * (ar[3] - ar[2])), seed=4 + i, length=0.2, z=-0.02, name=f"ledgegrass{i}")
    rockm = M("rock", "#8d8f93", rough=0.9, noise_bump=0.8)
    for k in range(10):
        sphere(rnd.uniform(0.3, 0.8), (rnd.choice([-1, 1]) * rnd.uniform(3.5, 7), rnd.uniform(1.5, 4), -0.1), (1.3, 1.0, 0.6), rockm, seg=16, name=f"rk{k}")
    deck = wood("#a8743f", "#7a4e2a", name="deck")
    for k in range(14):
        box((5.2, 0.28, 0.08), (0, -2.0 + k * 0.3, 0.04), (0, 0, 0), deck, bevel=0.01, name=f"plank{k}")
    rail = wood("#7a4e2a", "#5a3a20", name="rail")
    for k in range(7):
        box((0.12, 0.12, 1.1), (-2.5 + k * 0.833, 2.05, 0.55), (0, 0, 0), rail, bevel=0.01, name=f"rp{k}")
    box((5.2, 0.12, 0.1), (0, 2.05, 1.08), (0, 0, 0), rail, bevel=0.01, name="railtop")
    box((5.2, 0.06, 0.08), (0, 2.05, 0.6), (0, 0, 0), rail, bevel=0.01, name="railmid")
    time_ring((1.45, 1.2, 0.08), name="ring")
    # watch post and the big pocket watch on a little lectern
    box((0.16, 0.16, 1.0), (-1.6, 0.6, 0.5), (0, 0, 0), rail, bevel=0.01, name="lectern")
    box((0.55, 0.45, 0.06), (-1.6, 0.6, 1.02), (-12, 0, 0), deck, bevel=0.01, name="lectern_top")
    pocket_watch((-1.6, 0.6, 1.09), r=0.17, rot=(-12, 0, 15), name="watch")
    # trail sign
    box((0.1, 0.1, 1.6), (2.75, -1.2, 0.8), (0, 0, 0), rail, bevel=0.01, name="signpost")
    box((0.9, 0.06, 0.4), (2.75, -1.25, 1.4), (0, 0, 0), M("signwood", "#5b3b22", rough=0.7), bevel=0.02, name="sign")
    return so
