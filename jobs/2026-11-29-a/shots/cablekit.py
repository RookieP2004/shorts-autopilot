# Shared builder for 2026-11-29-a ("The internet isn't in space"): a sunlit shallow-to-deep seabed (sand, rocks, kelp,
# small fish), a subsea fibre cable (black polyethylene with a thin yellow marker stripe) with a repeater housing,
# light pulses travelling along it, a cut-open cable cross-section (sheath, steel armour wires, copper tube, gel tube,
# glowing glass fibres) and Magician Ved's seaside boardwalk (planks, railing, sea, lamppost, his table with a red cloth,
# a top hat and a deck of cards). Exec'd by the shot scripts and assets.py (blendkit helpers already loaded).
# Built from primitives and curves; original designs.
import math, random
import bpy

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


def tube(points, r, material, name="tube", res=6):
    """A smooth tube along a list of 3D points (Bezier curve with a round bevel)."""
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = r
    cu.bevel_resolution = res
    cu.resolution_u = 16
    sp = cu.splines.new("BEZIER")
    sp.bezier_points.add(len(points) - 1)
    for bp, p in zip(sp.bezier_points, points):
        bp.co = p
        bp.handle_left_type = bp.handle_right_type = "AUTO"
    cu.use_fill_caps = True
    o = bpy.data.objects.new(name, cu)
    bpy.context.scene.collection.objects.link(o)
    o.data.materials.append(material)
    return o


def cable_path(y0=-8, y1=60, amp=0.6, k=9.0, z=0.12, step=2.0):
    pts, y = [], y0
    while y <= y1:
        pts.append((amp * math.sin(y / k), y, z))
        y += step
    return pts


def cable_x(y, amp=0.6, k=9.0):
    return amp * math.sin(y / k)


def seabed(seed=3, area=(-14, 14, -10, 70), rocks=70, kelp=110, light=1.0, water="#2a8fb0"):
    """Bright shallow-sea look: teal water as the world, a warm sun shaft from above, sand floor, rocks and kelp."""
    rnd = random.Random(seed)
    world_color(water, 0.55 * light)
    sand = mat("sand", "#d9c08c", rough=0.9, noise_bump=0.35)
    plane(500, 500, (0, 30, 0), material=sand, name="sand")
    # gentle dunes
    for i in range(26):
        x, y = rnd.uniform(area[0], area[1]), rnd.uniform(area[2], area[3])
        s = sphere(rnd.uniform(1.5, 3.5), (x, y, -rnd.uniform(1.2, 2.6)), scale=(1.6, 2.4, 0.5), material=sand, seg=24)
    rockm = [M("rock1", "#6d7a7f", rough=0.8, noise_bump=0.4), M("rock2", "#8a8170", rough=0.85, noise_bump=0.4)]
    for i in range(rocks):
        x, y = rnd.uniform(area[0], area[1]), rnd.uniform(area[2], area[3])
        if abs(x - cable_x(y)) < 1.0:
            continue
        r = rnd.uniform(0.15, 0.6)
        sphere(r, (x, y, r * 0.25), scale=(1.0, rnd.uniform(0.7, 1.3), 0.55), material=rnd.choice(rockm), seg=16)
    kelpm = [M("kelp1", "#3f8f4a", rough=0.5, sss=0.2), M("kelp2", "#7aa83a", rough=0.5, sss=0.2),
             M("kelp3", "#c0703a", rough=0.5, sss=0.2)]
    for i in range(kelp):
        x, y = rnd.uniform(area[0], area[1]), rnd.uniform(area[2], area[3])
        if abs(x - cable_x(y)) < 1.2:
            continue
        h = rnd.uniform(0.6, 2.4)
        lean = rnd.uniform(-0.25, 0.25)
        w = rnd.uniform(0.06, 0.11)
        tube([(x, y, 0), (x + 0.15, y + 0.05, h * 0.35), (x - 0.1 + lean * 0.5, y + 0.05, h * 0.7), (x + lean, y + 0.1, h)],
             w, rnd.choice(kelpm), name="kelp", res=3)
    # light: warm sun from above (through the surface), cool fill, a back rim down the cable
    sun = bpy.data.lights.new("sun", "SUN")
    sun.energy = 3.2 * light
    sun.color = (1.0, 0.95, 0.82)
    sun.angle = math.radians(6)
    so = bpy.data.objects.new("sun", sun)
    bpy.context.scene.collection.objects.link(so)
    so.rotation_euler = (math.radians(25), math.radians(-15), 0)
    area_light((6, -6, 8), (0, 6, 0), 900 * light, 8, "#9fe3ff", "fill")


def fish(n=14, area=(-5, 5, 0, 30), zr=(1.0, 4.0), seed=5, dur=5.0, drift=2.5):
    rnd = random.Random(seed)
    cols = ["#f2b04a", "#e0702e", "#ffe27a", "#9fd3ff"]
    out = []
    for i in range(n):
        x, y, z = rnd.uniform(*area[:2]), rnd.uniform(*area[2:]), rnd.uniform(*zr)
        m = M("fish" + str(i % 4), cols[i % 4], rough=0.35, coat=0.4)
        b = sphere(0.12, (x, y, z), scale=(1.0, 0.4, 0.55), material=m, seg=16)
        t = cone(0.1, 0.14, (x - 0.15, y, z), (0, 90, 0), material=m)
        t.parent = b
        t.matrix_parent_inverse = b.matrix_world.inverted()
        d = rnd.choice([-1, 1]) * drift
        key(b, 0, loc=(x, y, z), rot=(0, 0, 0 if d > 0 else 180), ease="LINEAR")
        key(b, dur, loc=(x + d, y + rnd.uniform(-0.3, 0.3), z + rnd.uniform(-0.2, 0.2)), ease="LINEAR")
        out.append(b)
    return out


def cable(y0=-8, y1=60):
    sheath = M("sheath", "#16191e", rough=0.4, coat=0.4)
    stripe = M("stripe", "#f2c230", rough=0.4)
    pts = cable_path(y0, y1)
    c = tube(pts, 0.11, sheath, "cable")
    s = tube([(x, y, z + 0.104) for x, y, z in pts], 0.012, stripe, "stripe")
    return c


def repeater(y, name="repeater"):
    """A repeater housing: a fat steel capsule in the line (amplifies the light every ~50-100 km)."""
    x = cable_x(y)
    body = M("rep", "#b8c3cc", rough=0.25, metal=1.0)
    ang = math.degrees(math.atan2(0.6 / 9.0 * math.cos(y / 9.0), 1.0))
    cyl = cylinder(0.34, 1.6, (x, y, 0.34), (90, 0, -ang), material=body, bevel=0.06, name=name)
    for d in (-0.8, 0.8):
        cone(0.34, 0.5, (x, y + d * 1.0, 0.34), (90 if d > 0 else -90, 0, 0), material=body)
    band = M("repband", "#e0702e", rough=0.4)
    for d in (-0.45, 0.45):
        torus(0.345, 0.03, (x, y + d, 0.34), (90, 0, 0), material=band)
    return cyl


def pulses(y_from, y_to, t0, t1, n=6, gap=0.25, color="#7fe9ff", r=0.17, z=0.12):
    """Glowing rings that race along the cable: the light inside, shown on the outside (stylised)."""
    g = glow(color, 60.0, name="pulse")
    out = []
    for i in range(n):
        ring = torus(r, 0.04, (cable_x(y_from), y_from, z), (90, 0, 0), material=g, name="pulse")
        a = t0 + i * gap
        steps = 10
        for s in range(steps + 1):
            tt = a + (t1 - t0) * s / steps
            yy = y_from + (y_to - y_from) * s / steps
            key(ring, tt, loc=(cable_x(yy), yy, z), ease="LINEAR")
        key(ring, max(0, a - 0.01), scale=0.0, ease="LINEAR")
        key(ring, a + 0.05, scale=1.0, ease="LINEAR")
        out.append(ring)
    return out


def cross_section(loc=(0, 0, 0), length=1.6, fibers=8, glow_fibers=True):
    """A cut piece of cable lying along Y, cut face towards -Y: sheath, armour wires, copper, gel tube, fibres."""
    x, y, z = loc
    rot = (90, 0, 0)
    sheath = M("sheath2", "#1b1f26", rough=0.35, coat=0.5)
    steel = M("steel", "#c9d1d8", rough=0.2, metal=1.0)
    copper = M("copper", "#d8894a", rough=0.25, metal=1.0)
    gel = M("gel", "#f4e9c8", rough=0.3, transmission=0.4)
    inner = M("inner", "#e6e8ea", rough=0.5)
    cylinder(0.5, length, (x, y + length / 2, z), rot, material=sheath, verts=64, bevel=0.01, name="xs_sheath")
    cylinder(0.43, length + 0.04, (x, y + length / 2 - 0.02, z), rot, material=inner, verts=64, name="xs_inner")
    for i in range(22):
        a = 2 * math.pi * i / 22
        cylinder(0.04, length + 0.08, (x + 0.37 * math.cos(a), y + length / 2 - 0.04, z + 0.37 * math.sin(a)), rot,
                 material=steel, verts=16, name="xs_wire")
    cylinder(0.25, length + 0.12, (x, y + length / 2 - 0.06, z), rot, material=copper, verts=48, name="xs_copper")
    cylinder(0.19, length + 0.16, (x, y + length / 2 - 0.08, z), rot, material=gel, verts=48, name="xs_gel")
    cols = ["#7fe9ff", "#ff7fbf", "#9dff7f", "#ffe27a", "#b48cff", "#ff9a4a", "#7fb8ff", "#ffffff"]
    out = []
    for i in range(fibers):
        a = 2 * math.pi * i / fibers
        rr = 0.09 if i else 0.0
        m = glow(cols[i % len(cols)], 18.0 if glow_fibers else 0.5, name="fiber" + str(i))
        f = cylinder(0.026, length + 0.22, (x + rr * math.cos(a), y + length / 2 - 0.11, z + rr * math.sin(a)), rot,
                     material=m, verts=16, name="xs_fiber")
        out.append(f)
    return out


def garden_hose(loc=(0, 0, 0), length=1.6):
    x, y, z = loc
    g = M("hose", "#3aa24a", rough=0.4, coat=0.3)
    ins = M("hosein", "#1d5a26", rough=0.6)
    cylinder(0.5, length, (x, y + length / 2, z), (90, 0, 0), material=g, verts=64, bevel=0.01, name="hose")
    cylinder(0.38, length + 0.02, (x, y + length / 2, z), (90, 0, 0), material=ins, verts=64, name="hose_in")


def boardwalk():
    """Magician Ved's seaside boardwalk: plank deck, railing, bright sea and sky, a lamppost, his table."""
    world_hdri("studio", 0.5, backdrop="#8fcff5")
    sun = bpy.data.lights.new("sun", "SUN")
    sun.energy = 3.5
    sun.color = (1.0, 0.93, 0.8)
    sun.angle = math.radians(3)
    so = bpy.data.objects.new("sun", sun)
    bpy.context.scene.collection.objects.link(so)
    so.rotation_euler = (math.radians(52), math.radians(-28), math.radians(-30))
    area_light((-5, -6, 5), (0, 2, 1), 700, 6, "#ffe6c8", "key")
    planks = [wood("#b88a55", "#8a6034", name="plank1"), wood("#a87a48", "#7a5230", name="plank2")]
    for i in range(30):
        box((0.36, 14.0, 0.08), (-5.4 + i * 0.38, 3.0, -0.04), (0, 0, 0), material=planks[i % 2], bevel=0.01)
    sea = mat("sea", "#1f7fae", rough=0.35, coat=0.0, noise_bump=0.25)
    plane(200, 200, (0, 60, -0.8), material=sea, name="sea")
    # railing at the back edge of the deck
    rail = wood("#e9e2d2", "#cfc5b0", name="rail")
    for i in range(13):
        box((0.09, 0.09, 1.0), (-6 + i * 1.0, 9.6, 0.5), material=rail, bevel=0.01)
    box((12.4, 0.12, 0.1), (0, 9.6, 1.02), material=rail, bevel=0.02)
    box((12.4, 0.08, 0.08), (0, 9.6, 0.6), material=rail, bevel=0.02)
    # lamppost
    post = M("post", "#2a3f4f", rough=0.4, metal=0.6)
    cylinder(0.06, 3.4, (-2.6, 8.8, 1.7), material=post, verts=24)
    sphere(0.22, (-2.6, 8.8, 3.5), material=glow("#ffe9b0", 4.0, name="lampglow"))
    torus(0.12, 0.03, (-2.6, 8.8, 3.3), material=post)
    # distant headland + a far pier
    hill = M("hill", "#6fa86a", rough=0.9)
    sphere(14, (34, 120, -9), scale=(2.4, 1, 0.9), material=hill, seg=32)
    sphere(10, (-40, 130, -6), scale=(2.6, 1, 0.8), material=M("hill2", "#86b27a", rough=0.9), seg=32)
    # bunting along the railing
    cols = ["#d9534f", "#f2b04a", "#2e86c1", "#7aa83a"]
    for i in range(12):
        f = cone(0.12, 0.22, (-5.5 + i * 1.0, 9.5, 1.95), (180, 0, 0), material=M("flag" + str(i % 4), cols[i % 4]))
    tube([(-6, 9.5, 2.07), (0, 9.5, 1.95), (6, 9.5, 2.07)], 0.008, M("string", "#eeeeee"), "bunt")
    return magician_table((1.1, 2.2, 0))


def magician_table(loc=(0, 0, 0)):
    x, y, z = loc
    cloth = M("cloth", "#b3121b", rough=0.6, sss=0.05)
    gold = M("gold", "#e0b44a", rough=0.25, metal=1.0)
    parts = []
    parts.append(cylinder(0.55, 0.9, (x, y, 0.45), material=cloth, verts=64, bevel=0.02, name="table"))
    parts.append(torus(0.55, 0.02, (x, y, 0.88), material=gold, name="trim"))
    # top hat
    black = M("hat", "#121318", rough=0.35, coat=0.4)
    parts.append(cylinder(0.26, 0.02, (x - 0.15, y + 0.05, 0.91), material=black, verts=48, name="brim"))
    parts.append(cylinder(0.17, 0.36, (x - 0.15, y + 0.05, 1.09), material=black, verts=48, name="crown"))
    parts.append(cylinder(0.172, 0.06, (x - 0.15, y + 0.05, 0.95), material=M("band", "#b3121b"), verts=48, name="hatband"))
    # deck and a fanned spread of cards (cream backs with a red border)
    cardm = M("card", "#f7efe0", rough=0.5)
    back = M("cardback", "#c0392b", rough=0.5)
    parts.append(box((0.1, 0.15, 0.04), (x + 0.22, y - 0.15, 0.92), (0, 0, 15), material=back, bevel=0.004, name="deck"))
    for i in range(5):
        parts.append(box((0.1, 0.15, 0.003), (x + 0.05 + i * 0.05, y - 0.3, 0.902 + i * 0.001), (0, 0, -30 + i * 14),
                         material=cardm if i % 2 else back, bevel=0.001, name="fan"))
    return parts


def water_fog(color="#2a8fb0", near=4.0, far=38.0, skip=("pulse", "fiber", "lampglow")):
    """Underwater depth: every surface fades into the water colour with distance from the camera (no slow volumes)."""
    c = hexrgb(color) if isinstance(color, str) else color
    for m in bpy.data.materials:
        if not m.use_nodes or any(m.name.startswith(k) for k in skip):
            continue
        nt = m.node_tree
        out = next((n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"), None)
        if out is None or not out.inputs["Surface"].links:
            continue
        src = out.inputs["Surface"].links[0].from_socket
        cd = nt.nodes.new("ShaderNodeCameraData")
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.inputs["From Min"].default_value = near
        mr.inputs["From Max"].default_value = far
        em = nt.nodes.new("ShaderNodeEmission")
        em.inputs[0].default_value = (*c[:3], 1)
        em.inputs[1].default_value = 0.55
        mx = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(cd.outputs["View Distance"], mr.inputs["Value"])
        nt.links.new(mr.outputs["Result"], mx.inputs[0])
        nt.links.new(src, mx.inputs[1])
        nt.links.new(em.outputs[0], mx.inputs[2])
        nt.links.new(mx.outputs[0], out.inputs["Surface"])
