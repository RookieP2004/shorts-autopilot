# 2026-12-01-a parlor kit: an 1880s New York parlor at night with a Christmas tree on a little revolving box.
# The same tree carries real candles (phase A), an Edison-style wiring blueprint (phase B: the whole room morphs into a
# navy blueprint with glowing grid lines and edges) and 80 red / white / blue bulbs (phase C, the tree spins).
# Used by the native-res world shot (w_world.py) and the stills (assets.py). Coordinates: Z up, camera looks +Y.
import math, random
import bpy

TREE = (0.0, 2.0)          # tree centre on the floor (x, y)
PED_H = 0.34               # the revolving pine box
RNG = random.Random(11)
MORPH = []                 # Value nodes of every blueprint-able material (keyed together)


def _bp_mix(m, line="#cfe8ff", navy="#0a2550", glow=1.0):
    """Wrap material m: Mix(original, blueprint emission) driven by a Value node (0 real -> 1 blueprint)."""
    nt = m.node_tree
    out = [n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"][0]
    src = out.inputs["Surface"].links[0].from_socket if out.inputs["Surface"].links else None
    if src is None:
        return
    N = nt.nodes.new
    geo = N("ShaderNodeNewGeometry")
    lw = N("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.35
    edge = N("ShaderNodeMapRange"); edge.inputs["From Min"].default_value = 0.55; edge.inputs["From Max"].default_value = 0.9
    nt.links.new(lw.outputs["Facing"], edge.inputs["Value"])
    # world grid lines every 0.5 m: line where |fract(p*2 + 0.75) - 0.5| < w
    sep = N("ShaderNodeSeparateXYZ"); nt.links.new(geo.outputs["Position"], sep.inputs["Vector"])
    acc = None
    for ax in ("X", "Y", "Z"):
        mul = N("ShaderNodeMath"); mul.operation = "MULTIPLY_ADD"; mul.inputs[1].default_value = 2.0
        mul.inputs[2].default_value = 0.75
        nt.links.new(sep.outputs[ax], mul.inputs[0])
        fr = N("ShaderNodeMath"); fr.operation = "FRACT"; nt.links.new(mul.outputs[0], fr.inputs[0])
        sub = N("ShaderNodeMath"); sub.operation = "SUBTRACT"; sub.inputs[1].default_value = 0.5
        nt.links.new(fr.outputs[0], sub.inputs[0])
        ab = N("ShaderNodeMath"); ab.operation = "ABSOLUTE"; nt.links.new(sub.outputs[0], ab.inputs[0])
        ln = N("ShaderNodeMapRange"); ln.inputs["From Min"].default_value = 0.012; ln.inputs["From Max"].default_value = 0.03
        ln.inputs["To Min"].default_value = 1.0; ln.inputs["To Max"].default_value = 0.0
        nt.links.new(ab.outputs[0], ln.inputs["Value"])
        if acc is None:
            acc = ln.outputs[0]
        else:
            mx = N("ShaderNodeMath"); mx.operation = "MAXIMUM"
            nt.links.new(acc, mx.inputs[0]); nt.links.new(ln.outputs[0], mx.inputs[1]); acc = mx.outputs[0]
    g = N("ShaderNodeMath"); g.operation = "MULTIPLY"; g.inputs[1].default_value = 0.55
    nt.links.new(acc, g.inputs[0])
    both = N("ShaderNodeMath"); both.operation = "MAXIMUM"
    nt.links.new(g.outputs[0], both.inputs[0]); nt.links.new(edge.outputs[0], both.inputs[1])
    col = N("ShaderNodeMix"); col.data_type = "RGBA"
    from autopilot.blendkit import hexrgb
    col.inputs[6].default_value = (*hexrgb(navy), 1); col.inputs[7].default_value = (*hexrgb(line), 1)
    nt.links.new(both.outputs[0], col.inputs[0])
    em = N("ShaderNodeEmission"); em.inputs["Strength"].default_value = 1.6 * glow
    nt.links.new(col.outputs[2], em.inputs["Color"])
    v = N("ShaderNodeValue"); v.outputs[0].default_value = 0.0; v.name = "bp_morph"
    mix = N("ShaderNodeMixShader")
    nt.links.new(v.outputs[0], mix.inputs[0])
    nt.links.new(src, mix.inputs[1]); nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    MORPH.append(v)


def blueprintify(skip=()):
    for m in list(bpy.data.materials):
        if m.use_nodes and m.name not in skip and not m.name.startswith("ved_") and m.name != "wire_mat":
            _bp_mix(m)


def morph_keys(keys):
    """keys = [(t, value)], value 0 real .. 1 blueprint; eased."""
    from autopilot import blendkit as bk
    for v in MORPH:
        for t, val in keys:
            v.outputs[0].default_value = val
            v.outputs[0].keyframe_insert("default_value", frame=int(round(t * bk.FPS)) + 1)


def value_keys(socket, keys):
    from autopilot import blendkit as bk
    for t, val in keys:
        socket.default_value = val
        socket.keyframe_insert("default_value", frame=int(round(t * bk.FPS)) + 1)


def energy_keys(light, keys):
    from autopilot import blendkit as bk
    for t, val in keys:
        light.data.energy = val
        light.data.keyframe_insert("energy", frame=int(round(t * bk.FPS)) + 1)


def wallpaper():
    """Deep green damask-ish stripes (procedural)."""
    m = bpy.data.materials.new("wallpaper"); m.use_nodes = True
    nt = m.node_tree; p = nt.nodes["Principled BSDF"]; p.inputs["Roughness"].default_value = 0.8
    w = nt.nodes.new("ShaderNodeTexWave"); w.inputs["Scale"].default_value = 9.0; w.inputs["Distortion"].default_value = 2.0
    w.bands_direction = "X"
    r = nt.nodes.new("ShaderNodeValToRGB")
    from autopilot.blendkit import hexrgb
    r.color_ramp.elements[0].color = (*hexrgb("#1f4a3a"), 1); r.color_ramp.elements[1].color = (*hexrgb("#2d6450"), 1)
    nt.links.new(w.outputs["Fac"], r.inputs["Fac"]); nt.links.new(r.outputs["Color"], p.inputs["Base Color"])
    return m


def tree_point(t, out=0.0):
    """A point on the tree's surface: t 0 (bottom) .. 1 (top), spiralling 4.5 turns."""
    h = PED_H + 0.22 + t * 1.72
    r = 0.92 * (1 - t) ** 1.05 + 0.06 + out
    a = t * 2 * math.pi * 4.5
    return (r * math.cos(a), r * math.sin(a), h)


def parlor(with_ved=False):
    from autopilot import blendkit as bk
    o = {}
    # --- room, closed on every side
    bk.plane(9, 9, (0, 0.5, 0), material=bk.wood("#8a5a30", "#5a3518", "floorboards", scale=10), name="floor")
    rug = bk.box((3.2, 2.4, 0.012), (0, 1.8, 0.006), material=bk.mat("rug", "#7a1f24", rough=0.9, noise_bump=0.2), bevel=0.004, name="rug")
    wp = wallpaper()
    bk.plane(9, 3.3, (0, 4.4, 1.65), rot=(90, 0, 0), material=wp, name="wall_back")
    bk.plane(9, 3.3, (-3.4, 0.5, 1.65), rot=(90, 0, 90), material=wp, name="wall_l")
    bk.plane(9, 3.3, (3.4, 0.5, 1.65), rot=(90, 0, 90), material=wp, name="wall_r")
    bk.plane(9, 3.3, (0, -4.0, 1.65), rot=(90, 0, 0), material=wp, name="wall_front")
    bk.plane(9, 9, (0, 0.5, 3.3), material=bk.mat("ceiling", "#d9ccb0", rough=0.9), name="ceiling")
    wain = bk.wood("#5e3a1c", "#3e240f", "wainscot", scale=3)
    bk.box((6.8, 0.06, 0.95), (0, 4.36, 0.475), material=wain, bevel=0.01, name="wainscot_back")
    bk.box((0.06, 8.6, 0.95), (-3.36, 0.5, 0.475), material=wain, bevel=0.01, name="wainscot_l")
    bk.box((0.06, 8.6, 0.95), (3.36, 0.5, 0.475), material=wain, bevel=0.01, name="wainscot_r")
    bk.box((6.8, 0.08, 0.06), (0, 4.34, 0.97), material=wain, bevel=0.01, name="rail")
    # window with a snowy night outside
    bk.box((1.3, 0.05, 1.7), (-1.9, 4.38, 1.75), material=bk.glow("#2a4a8a", 1.3, "night_window"), bevel=0.0, name="window")
    fr = bk.wood("#e8dcc0", "#cbbd9c", "window_frame", scale=2)
    for (sx, sz, x, z) in ((1.42, 0.07, -1.9, 2.62), (1.42, 0.07, -1.9, 0.88), (0.07, 1.8, -2.6, 1.75), (0.07, 1.8, -1.2, 1.75),
                           (0.05, 1.7, -1.9, 1.75), (1.3, 0.05, -1.9, 1.75)):
        bk.box((sx, 0.09, sz), (x, 4.33, z), material=fr, bevel=0.006)
    curtain = bk.mat("curtain", "#8c1c24", rough=0.85, noise_bump=0.3)
    for x in (-2.8, -1.0):
        bk.box((0.34, 0.1, 2.4), (x, 4.25, 1.75), material=curtain, bevel=0.05, name="curtain")
    # fireplace on the right wall
    marble = bk.mat("mantel", "#e9e1d2", rough=0.3, coat=0.4)
    bk.box((0.35, 1.7, 1.15), (3.2, 2.2, 0.575), material=marble, bevel=0.02, name="fireplace")
    bk.box((0.5, 1.95, 0.08), (3.15, 2.2, 1.19), material=marble, bevel=0.015, name="mantel_top")
    bk.box((0.06, 0.8, 0.6), (3.02, 2.2, 0.36), material=bk.mat("hearth", "#1a1210", rough=0.9), bevel=0.0, name="hearth")
    ember = bk.box((0.05, 0.6, 0.18), (3.0, 2.2, 0.16), material=bk.glow("#ff7a2a", 5.0, "embers"), bevel=0.0, name="embers")
    o["fire_light"] = bk.area_light((2.6, 2.2, 0.4), (0, 2.2, 0.4), 60, 0.5, "#ff8a3a", "fire_light")
    # side table + oil lamp, armchair silhouette
    bk.cylinder(0.32, 0.04, (-1.75, 2.6, 0.72), material=bk.wood("#6b4021", "#4a2a12", "table"), bevel=0.01)
    bk.cylinder(0.04, 0.7, (-1.75, 2.6, 0.36), material=bk.wood("#6b4021", "#4a2a12", "table_leg"), bevel=0.0)
    lamp = bk.lathe([(0.0, 0.0), (0.09, 0.01), (0.11, 0.08), (0.06, 0.14), (0.03, 0.2), (0.07, 0.26), (0.09, 0.36),
                     (0.05, 0.44), (0.0, 0.45)], 32, (-1.75, 2.6, 0.74), bk.mat("lamp_glass", "#ffd79a", rough=0.15,
                     emit="#ffb560", emit_strength=2.0), 1, "oil_lamp")
    o["lamp_light"] = bk.area_light((-1.75, 2.6, 1.2), (-1.75, 2.6, 0.0), 35, 0.3, "#ffb868", "lamp_light")
    chair = bk.mat("chair", "#5a1a22", rough=0.7, noise_bump=0.15)
    bk.box((0.8, 0.75, 0.42), (-2.45, 1.45, 0.3), material=chair, bevel=0.08)
    bk.box((0.8, 0.18, 0.75), (-2.45, 1.75, 0.8), material=chair, bevel=0.08)
    # bucket of water beside the tree
    tin = bk.metal("#9aa3a8", rough=0.35, name="bucket_tin")
    bucket = bk.lathe([(0.0, 0.0), (0.16, 0.0), (0.2, 0.3), (0.205, 0.31), (0.19, 0.31), (0.15, 0.02), (0.0, 0.02)], 40,
                      (0.95, 1.55, 0.0), tin, 1, "bucket")
    water = bk.cylinder(0.185, 0.01, (0.95, 1.55, 0.25), material=bk.mat("water", "#2a6a8a", rough=0.05, coat=1.0), bevel=0.0, name="water")
    handle = bk.torus(0.2, 0.008, (0.95, 1.55, 0.31), rot=(90, 0, 0), material=tin, name="bucket_handle")
    o["bucket"] = bucket
    # --- the tree on its revolving pine box (all parented to a spinning empty)
    root = bk.empty((TREE[0], TREE[1], 0), "tree_root")
    parts = []
    parts.append(bk.box((0.62, 0.62, PED_H), (TREE[0], TREE[1], PED_H / 2), material=bk.wood("#b07a45", "#80522a", "pedestal"),
                        bevel=0.015, name="pedestal"))
    parts.append(bk.cylinder(0.06, 0.3, (TREE[0], TREE[1], PED_H + 0.12), material=bk.wood("#5a3a20", "#3a2412", "trunk"), bevel=0.0))
    needles = bk.mat("needles", "#1e5a32", rough=0.75, noise_bump=0.6)
    tiers = [(0.0, 0.98, 0.62), (0.22, 0.8, 0.55), (0.42, 0.62, 0.5), (0.6, 0.44, 0.44), (0.76, 0.27, 0.38)]
    for i, (t0, r, h) in enumerate(tiers):
        z0 = PED_H + 0.2 + t0 * 1.72
        prof = [(0.0, 0.0), (r * 0.85, 0.02), (r, 0.06), (r * 0.7, h * 0.45), (r * 0.35, h * 0.8), (0.0, h)]
        tier = bk.lathe(prof, 40, (TREE[0], TREE[1], z0), needles, 1, f"tier{i}")
        d = tier.modifiers.new("needle_noise", "DISPLACE")
        tx = bpy.data.textures.new(f"nz{i}", "CLOUDS"); tx.noise_scale = 0.08
        d.texture = tx; d.strength = 0.07
        parts.append(tier)
    star = bk.sphere(0.07, (TREE[0], TREE[1], PED_H + 0.2 + 1.72 + 0.32), (1, 0.35, 1), bk.metal("#e6b84a", 0.2, "star"), name="star")
    parts.append(star)
    # candles (phase A)
    wax = bk.mat("wax", "#f3ead6", rough=0.5, sss=0.2)
    flame = bk.glow("#ffb347", 14.0, "flame")
    o["candles"] = []
    for k in range(18):
        t = 0.06 + 0.86 * k / 17
        x, y, z = tree_point(t, out=-0.05)
        c = bk.cylinder(0.014, 0.09, (TREE[0] + x, TREE[1] + y, z + 0.045), material=wax, verts=12, bevel=0.0, name=f"candle{k}")
        f = bk.sphere(0.016, (TREE[0] + x, TREE[1] + y, z + 0.115), (0.8, 0.8, 1.6), flame, seg=12, name=f"flame{k}")
        o["candles"] += [c, f]
        parts += [c, f]
    # bulbs (phase C) + their wire
    cols = ["#ff2a2a", "#fff6e0", "#2a6bff"]
    o["bulb_mats"] = []
    for ci, cc in enumerate(cols):
        m = bk.mat(f"bulb_{ci}", cc, rough=0.2, emit=cc, emit_strength=0.0, transmission=0.0)
        o["bulb_mats"].append(m)
    o["bulbs"] = []
    pts = []
    for k in range(80):
        t = 0.03 + 0.9 * k / 79
        x, y, z = tree_point(t, out=0.02)
        pts.append((TREE[0] + x, TREE[1] + y, z))
        b = bk.sphere(0.024, (TREE[0] + x, TREE[1] + y, z - 0.01), (0.8, 0.8, 1.25), o["bulb_mats"][k % 3], seg=16, name=f"bulb{k}")
        o["bulbs"].append(b); parts.append(b)
    cd = bpy.data.curves.new("wire", "CURVE"); cd.dimensions = "3D"; cd.bevel_depth = 0.004
    sp = cd.splines.new("POLY"); sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts):
        sp.points[i].co = (*p, 1)
    wire = bpy.data.objects.new("wire", cd); bpy.context.collection.objects.link(wire)
    wm = bk.mat("wire_mat", "#1a2a1a", rough=0.6, emit="#7fe8ff", emit_strength=0.0)
    wire.data.materials.append(wm)
    o["wire"], o["wire_mat"] = wire, wm
    parts.append(wire)
    for p in parts:
        p.parent = root
        p.location = (p.location[0] - TREE[0], p.location[1] - TREE[1], p.location[2])
    root.location = (TREE[0], TREE[1], 0)
    o["tree"] = root
    # --- room light: cool moonlight through the window, low warm fill, candle glow near the tree
    o["moon"] = bk.area_light((-1.9, 4.0, 2.0), (0.3, 1.2, 0.8), 120, 1.4, "#8fb0ff", "moon")
    o["fill"] = bk.area_light((1.6, -2.6, 2.6), (0, 2.0, 1.0), 140, 3.0, "#ffe2c0", "fill")
    o["candle_light"] = bk.area_light((-0.1, 1.2, 1.3), (0, 2.0, 1.0), 160, 1.2, "#ffaa55", "candle_light")
    o["bulb_r"] = bk.area_light((-0.8, 1.3, 1.1), (0, 2.0, 1.0), 0, 0.8, "#ff3a3a", "bulb_r")
    o["bulb_b"] = bk.area_light((0.8, 1.3, 1.4), (0, 2.0, 1.0), 0, 0.8, "#3a6aff", "bulb_b")
    o["bulb_w"] = bk.area_light((0.0, 1.0, 2.0), (0, 2.0, 1.0), 0, 1.0, "#fff0d0", "bulb_w")
    return o


def ved_standee(pose_tex_dir, loc, rot_z=0.0, head_seq=None, n_frames=0, pose="explain"):
    """Ved as the lit paper standee (characters/ved/ved3d.py). head_seq: folder of head_0001.png.. (lip-synced)."""
    import sys, os
    sys.path.insert(0, os.path.join(ROOT, "characters", "ved"))
    import ved3d
    obs = ved3d.build(pose, pose_tex_dir)
    if head_seq:
        for ob in obs:
            if ob.name.startswith("ved_head"):
                m = ob.data.materials[0]
                t = [n for n in m.node_tree.nodes if n.type == "TEX_IMAGE"][0]
                img = bpy.data.images.load(os.path.join(head_seq, "head_0001.png"))
                img.source = "SEQUENCE"
                t.image = img
                t.image_user.frame_duration = n_frames
                t.image_user.frame_start = 1
                t.image_user.frame_offset = 0
                t.image_user.use_auto_refresh = True
                t.image_user.use_cyclic = False
    root = bpy.data.objects.new("ved_root", None); bpy.context.scene.collection.objects.link(root)
    for ob in obs:
        ob.parent = root
    root.location = loc
    root.rotation_euler = (0, 0, math.radians(rot_z))
    return root, obs
