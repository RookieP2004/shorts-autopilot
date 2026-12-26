# Shared builder for 2026-12-26-a ("Your gift card can be emptied before you open it"): CORNER MART, a small
# convenience store the day after Christmas: a tall gift-card wall (fictional cards in cardboard packs), a checkout
# counter with a till and a card terminal, shelf aisles of colourful goods, a glowing drinks cooler, a leftover tree and
# string lights. mart(night=True) is the same store after hours: lights off, one hard spot on the card wall, blue rim
# (the house night mood). Every brand, card and sign is fictional. Exec'd by the shot scripts and assets.py.
# Reuses the gift-card prop and texture helpers from 2026-12-17-a's kit (exec'd; textures regenerated here).
import math, os, random
exec(open(os.path.join(ROOT, "jobs/2026-12-17-a/shots/giftkit.py")).read())
_KDIR = os.path.join(ROOT, "jobs/2026-12-26-a/assets")


def martsign_tex():
    def d_(im, d):
        W, H = im.size
        d.rounded_rectangle([0, 0, W - 1, H - 1], radius=36, fill=(214, 52, 58))
        d.rounded_rectangle([14, 14, W - 15, H - 15], radius=26, outline=(255, 236, 190), width=8)
        d.text((W / 2, H * 0.5), "CORNER MART", font=_font("Anton-Regular.ttf", 200), fill=(255, 246, 226), anchor="mm")
    return _tex("martsign", (1300, 320), d_)


def back_tex(empty=True):
    """The back of a card: magnetic strip, a silver scratch panel and a small balance label."""
    def d_(im, d):
        W, H = im.size
        d.rectangle([0, 0, W, H], fill=(244, 240, 232))
        d.rectangle([0, 40, W, 120], fill=(30, 30, 36))
        d.rounded_rectangle([40, 170, W - 40, 250], radius=14, fill=(186, 190, 198))
        for k in range(18):
            x = 60 + k * 30
            d.line([(x, 180), (x + 20, 240)], fill=(206, 210, 216), width=6)
        d.text((40, 320), "BALANCE", font=_font("Oswald.ttf", 48), fill=(70, 70, 80), anchor="lm")
        d.text((W - 40, 320), "$0.00" if empty else "$50.00", font=_font("Anton-Regular.ttf", 92),
               fill=(214, 40, 48) if empty else (30, 130, 70), anchor="rm")
    return _tex("back0" if empty else "back50", (640, 404), d_)


def pack_tex(i):
    """The cardboard carrier a retail gift card hangs in (fictional)."""
    bg, fg = CARD_COLS[i % 6]

    def d_(im, d):
        W, H = im.size
        d.rectangle([0, 0, W, H], fill=(250, 248, 242))
        d.rectangle([0, 0, W, 150], fill=bg)
        d.ellipse([W / 2 - 34, 40, W / 2 + 34, 108], fill=(250, 248, 242))      # the peg hole
        d.text((W / 2, H - 70), "LOAD $10 - $500", font=_font("Oswald.ttf", 44), fill=(90, 90, 96), anchor="mm")
    return _tex(f"pack{i % 6}", (420, 640), d_)


def goods_tex(seed):
    """A shelf front of colourful boxes and cans (no words)."""
    rr = random.Random(seed)
    cols = [(226, 60, 66), (255, 207, 58), (63, 143, 224), (47, 138, 82), (240, 140, 50), (160, 90, 200), (250, 246, 236)]

    def d_(im, d):
        W, H = im.size
        d.rectangle([0, 0, W, H], fill=(236, 238, 240))
        x = 6
        while x < W - 20:
            w = rr.randint(38, 90)
            h = rr.randint(int(H * 0.55), int(H * 0.95))
            c = rr.choice(cols)
            d.rounded_rectangle([x, H - h, x + w - 6, H - 4], radius=6, fill=c)
            d.rectangle([x + 6, H - h + 14, x + w - 12, H - h + 30], fill=tuple(min(255, v + 50) for v in c))
            x += w
    return _tex(f"goods{seed}", (1024, 220), d_)


def mfloor_tex():
    def d_(im, d):
        W, H = im.size
        for y in range(0, H, 64):
            for x in range(0, W, 64):
                c = (70, 96, 120) if ((x + y) // 64) % 2 else (226, 220, 206)
                d.rectangle([x, y, x + 63, y + 63], fill=c)
    return _tex("mfloor", (2048, 2048), d_)


def ceil_tex():
    def d_(im, d):
        W, H = im.size
        d.rectangle([0, 0, W, H], fill=(214, 216, 218))
        for k in range(0, W, 128):
            d.line([(k, 0), (k, H)], fill=(160, 164, 170), width=6)
            d.line([(0, k), (W, k)], fill=(160, 164, 170), width=6)
    return _tex("ceil", (1024, 1024), d_)


def pack(loc, i, w=0.2, back=False, name="pk"):
    """A carded gift card hanging on a peg: backing card + the card on its face. Faces -Y."""
    x, y, z = loc
    h = w * 1.52
    b = plane(w, h, (x, y, z), rot=(90, 0, 0), material=M(f"pack{i % 6}", "#ffffff", rough=0.6, image=pack_tex(i)), name=name)
    c = gift_card((0, 0.0, 0), rot=(0, 0, 0), w=w * 0.84, i=i, name=name + "_c")
    c.parent = b
    c.location = (0, -h * 0.05, 0.004)
    return b, c


def shelf(x, y, length, rot_z=0, seed=1, levels=4, name="shelf"):
    g = []
    gm = M("gondola", "#e9ecef", rough=0.5)
    g.append(box((length, 0.5, 0.08), (x, y, 0.06), (0, 0, rot_z), material=gm, bevel=0.01, name=name + "_base"))
    g.append(box((length, 0.06, 1.7), (x, y, 0.9), (0, 0, rot_z), material=gm, bevel=0.01, name=name + "_back"))
    for k in range(levels):
        z = 0.25 + k * 0.42
        g.append(box((length, 0.45, 0.03), (x, y, z), (0, 0, rot_z), material=gm, bevel=0.005))
        dx, dy = -math.sin(math.radians(rot_z)) * -0.2, math.cos(math.radians(rot_z)) * -0.2
        g.append(plane(length * 0.98, 0.34, (x + dx * 0.5, y + dy * 0.5, z + 0.19), rot=(90, 0, rot_z),
                       material=M(f"goods{seed}{k}", "#ffffff", rough=0.45, image=goods_tex(seed * 10 + k))))
    return g


def card_wall(x=-0.9, y=2.2, empty_hero=False):
    """The gift-card wall: a tall white unit with a red GIFT CARDS header and 4 x 5 hanging packs. Faces -Y."""
    box((2.0, 0.12, 2.3), (x, y + 0.07, 1.25), material=M("cwall", "#dcd8d0", rough=0.6), bevel=0.02, name="cardwall")
    box((2.1, 0.5, 0.1), (x, y - 0.1, 0.05), material=M("cwbase", "#30343c", metal=0.5, rough=0.35), bevel=0.02)
    plane(1.7, 0.42, (x, y - 0.0, 2.2), rot=(90, 0, 0), material=emit_image("giftsign", giftsign_tex(), 0.9), name="giftsign")
    packs = []
    for r in range(4):
        for c in range(5):
            px, pz = x - 0.72 + c * 0.36, 1.7 - r * 0.42
            cylinder(0.008, 0.12, (px, y - 0.05, pz + 0.17), rot=(90, 0, 0), material=M("peg", "#b8bcc4", metal=0.9, rough=0.2))
            packs.append(pack((px, y - 0.02, pz), r * 5 + c, w=0.26, name=f"pk{r}{c}"))
    return packs


def till_counter(x=1.7, y=1.0):
    pnl = wood("#c27a44", "#8a4e26", name="ctr_wood", scale=4.0, rough=0.45)
    box((2.0, 0.8, 1.0), (x, y, 0.5), material=pnl, bevel=0.02, name="counter")
    box((2.1, 0.9, 0.05), (x, y, 1.02), material=M("ctop", "#2f3640", rough=0.3, coat=0.5), bevel=0.01, name="ctop")
    box((0.42, 0.36, 0.16), (x + 0.5, y + 0.1, 1.13), material=M("till", "#30384a", rough=0.4), bevel=0.02, name="till")
    box((0.34, 0.03, 0.2), (x + 0.5, y + 0.23, 1.33), rot=(-15, 0, 0),
        material=M("till_scr", "#7fe9c0", emit="#7fe9c0", emit_strength=1.4), bevel=0.01, name="till_scr")
    # card terminal on a short stand
    box((0.12, 0.2, 0.05), (x - 0.25, y - 0.2, 1.07), rot=(-25, 0, 0), material=M("term", "#1d2128", rough=0.35), bevel=0.01, name="term")
    box((0.09, 0.01, 0.06), (x - 0.25, y - 0.24, 1.1), rot=(-25, 0, 0),
        material=M("term_scr", "#6fd3ff", emit="#6fd3ff", emit_strength=1.6), bevel=0.003, name="term_scr")
    # candy rack in front
    box((0.5, 0.25, 0.4), (x - 0.7, y - 0.55, 0.2), material=M("candy", "#30343c", metal=0.4), bevel=0.02)
    plane(0.46, 0.32, (x - 0.7, y - 0.68, 0.24), rot=(90, 0, 0), material=M("goodsc", "#ffffff", image=goods_tex(77)))
    # back shelf with cigarettes-free goods + a small tree
    box((2.2, 0.35, 1.6), (x, y + 1.6, 1.2), material=M("bshelf", "#f1ece2", rough=0.5), bevel=0.02)
    for k in range(3):
        plane(2.1, 0.34, (x, y + 1.41, 0.75 + k * 0.45), rot=(90, 0, 0), material=M(f"goodsb{k}", "#ffffff", image=goods_tex(50 + k)))


def cooler(x0=-3.6, x1=0.4, y=3.85):
    n = 4
    w = (x1 - x0) / n
    for k in range(n):
        cx = x0 + w * (k + 0.5)
        box((w - 0.06, 0.6, 2.2), (cx, y, 1.1), material=M("cool_frame", "#d7dde3", metal=0.6, rough=0.3), bevel=0.02)
        plane(w - 0.2, 1.9, (cx, y - 0.31, 1.15), rot=(90, 0, 0),
              material=M(f"cool_in{k}", "#ffffff", emit="#e6f6ff", emit_strength=0.45, image=goods_tex(30 + k)))
        box((w - 0.16, 0.02, 1.95), (cx, y - 0.33, 1.15), material=M("cool_glass", "#ffffff", transmission=1.0, rough=0.03, alpha=0.25), bevel=0.005)


def mart(night=False, hdri=0.35, empty_hero=False):
    """CORNER MART. x -4..4, y -5..4.2, ceiling 3.2. Card wall centre (-0.9, 2.2) facing -Y (packs at x -1.62..-0.18,
    z 0.44..1.7). Counter (1.7, 1.0) top z 1.04, till at (2.2, 1.1), terminal (1.45, 0.8). Shelves along x=-3.4 and
    x=3.4. Cooler along the back wall x -3.6..0.4. Open floor for people: x -2.4..2.4, y -3.5..0.4."""
    if not night:
        world_hdri("studio", hdri, backdrop=None)
        world_color("#eef3f6", 0.45)
    else:
        world_color("#070b16", 0.05)
    plane(8.2, 9.4, (0, -0.4, 0), material=M("mfloor", "#ffffff", rough=0.3, coat=0.35, image=mfloor_tex()), name="floor")
    wall = M("mwall", "#f0dcb8", rough=0.85)
    box((8.0, 0.05, 0.22), (0, 4.19, 3.08), material=M("wstripe", "#2f8a72", rough=0.7), bevel=0)
    box((8.2, 0.2, 3.2), (0, 4.3, 1.6), material=wall, bevel=0, name="wall_b")
    box((0.2, 9.4, 3.2), (-4.1, -0.4, 1.6), material=wall, bevel=0, name="wall_l")
    box((0.2, 9.4, 3.2), (4.1, -0.4, 1.6), material=wall, bevel=0, name="wall_r")
    box((8.2, 0.2, 3.2), (0, -5.1, 1.6), material=wall, bevel=0, name="wall_f")
    plane(8.2, 9.4, (0, -0.4, 3.2), rot=(180, 0, 0), material=M("mceil", "#d9dcde", rough=0.9, image=ceil_tex()))
    box((8.0, 0.06, 0.5), (0, 4.18, 0.25), material=M("kick", "#d23a34", rough=0.5), bevel=0)
    if not night:
        for py in (-3.0, -1.0, 1.0, 3.0):
            for px in (-2.0, 2.0):
                box((1.4, 0.3, 0.04), (px, py, 3.17), material=M("fluo", "#ffffff", emit="#f4fbff", emit_strength=2.2), bevel=0.005)
    plane(2.6, 0.64, (1.7, 4.18, 2.75), rot=(90, 0, 0), material=emit_image("martsign", martsign_tex(), 0.9 if not night else 0.25), name="sign")
    cooler()
    packs = card_wall(empty_hero=empty_hero)
    till_counter()
    shelf(-3.55, 0.0, 3.0, rot_z=90, seed=1, name="shL")
    shelf(3.55, -1.4, 2.6, rot_z=-90, seed=2, name="shR")
    shelf(-2.55, -2.6, 1.8, rot_z=0, seed=3, name="shM")
    for k, (dx, col) in enumerate(((-1.95, "#e2313b"), (2.6, "#3f8fe0"))):      # snack end-cap bins
        box((0.6, 0.6, 0.7), (dx, -0.9 - 1.2 * k, 0.35), material=M("bin" + col, col, rough=0.4, coat=0.3), bevel=0.03)
        plane(0.56, 0.3, (dx, -1.21 - 1.2 * k, 0.5), rot=(90, 0, 0), material=M(f"goodsbin{k}", "#ffffff", image=goods_tex(90 + k)))
        for j in range(6):
            sphere(0.09, (dx - 0.2 + (j % 3) * 0.2, -0.9 - 1.2 * k + (j // 3) * 0.18 - 0.08, 0.76), scale=(1, 1, 0.6),
                   material=M(f"snack{j%3}", ["#ffcf3a", "#f08a32", "#8ad14a"][j % 3], rough=0.5), seg=12)
    string_lights(-3.8, 3.8, 4.1, 3.05, sag=0.25, n=30)
    tree((3.4, 2.9, 0), h=1.6, seed=5)
    for k, (px, py, col) in enumerate(((3.0, 2.5, "#e2313b"), (3.65, 2.35, "#ffcf3a"))):
        box((0.26, 0.26, 0.2), (px, py, 0.1), (0, 0, 15 * k), material=M("pres" + col, col, rough=0.4, coat=0.4), bevel=0.01)
    # a wire basket by the door
    box((0.5, 0.35, 0.25), (-2.2, -3.6, 0.13), material=M("basket", "#d23a34", rough=0.4), bevel=0.02)
    if not night:
        area_light((-2.5, -2.0, 3.0), (0, 1.5, 0.5), 520, 4.0, "#ffe6c8", "top")
        area_light((3.0, -4.6, 2.4), (0, 1.5, 1.0), 200, 4.0, "#cfe0ff", "fill")
        area_light((-0.9, 0.6, 2.4), (-0.9, 2.2, 1.2), 120, 2.0, "#ffe2b8", "wallkey")
    else:
        spot_light((-0.9, 0.2, 3.1), (-0.9, 2.2, 1.1), 2600, 40, blend=0.35, color="#fff1d8", name="night_spot")
        area_light((1.5, 3.9, 2.6), (-0.9, 2.0, 1.0), 260, 1.5, "#3fa9ff", "night_rim")
        area_light((-3.6, 3.4, 2.8), (0, 0, 0.8), 140, 1.5, "#7a5cff", "night_rim2")
        area_light((1.7, -1.4, 2.6), (1.7, 1.0, 1.0), 40, 2.5, "#6fb6ff", "night_fill")
    return packs
