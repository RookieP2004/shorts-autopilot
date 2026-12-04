"""2026-12-04-a: "Why do reindeer eyes turn blue in winter?" (big-question, number/shock hook). Lane: animals and nature.
Ved's role: news anchor ("Breaking from the Arctic"): a fictional ARCTIC NEWS 24 desk standing in the snow, a lower-third
banner, a blazer at the desk.
Explain mode: analogy demo (the tapetum's collagen fibres = pencils packed in a box; winter pressure squeezes the box).
Styles mixed: a NATIVE three.js 3D world (1080x1920, 30 fps, one moving camera) of the Arctic tundra at polar twilight with
a reindeer herd; the style morphs inside the picture: real twilight -> navy blueprint (a glowing ray bounces off the eye's
mirror; the magnified fibre bundle floats in mid-air, gold and loose, then squeezes tight and turns blue); a second stretch
of the same world morphs real -> violet "UV vision" where snow glows and lichen and a distant wolf turn dark. Ved as a lit
lip-synced standee in the snow. News-desk plates with Ved, RS-15 Ink Brush, a cream summer/winter card, hud, tags, the
comic beat.
Facts (verified 2026-12-04; sources in meta):
- Stokkan et al. 2013 (Proc. R. Soc. B 280: 20132451): the reindeer tapetum lucidum is golden in summer and deep blue in
  winter. In winter the pupils stay dilated, pressure in the eye rises, collagen fibres in the tapetum pack closer, which
  reflects blue and scatters light to more photoreceptors: more sensitive, less sharp.
- UCL (Glen Jeffery, 2022): the fibres sit in a hexagonal pattern "like pencils in a box"; summer: ~10x more water, the
  depth doubles; image fuzzier, "like misted glass".
- National Geographic (2022): ~70 N the sun stays below the horizon for more than 60 days; winter twilight is at least
  100,000 times fainter than summer daylight; reindeer see UV; lichen and wolf fur absorb UV and look dark on snow.
Run: python jobs/2026-12-04-a/build_job.py   (after world/timing.json exists it fills in the world offsets)
"""
import json, os, sys
sys.path.insert(0, os.getcwd())

ID = "2026-12-04-a"
J = f"jobs/{ID}/"
A = J + "assets/"
TIMING = J + "world/timing.json"
WORLD = A + "world.mp4"
WORLD_SCENES = [2, 3, 4, 5, 6, 12]   # scenes played from the one continuous native 3D world clip
offs = {}
if os.path.exists(TIMING):
    tm = json.load(open(TIMING))
    acc = 0.0
    for i in WORLD_SCENES:
        offs[i] = round(acc, 4)
        acc += tm["dur"][i]


def plate(name, blur=0, **k):
    return {"type": "image", "path": A + f"plate_{name}.png", "x": 0.5, "y": 0.5, "w": 1.0, "enter": "none", "blur": blur, **k}


def world(i, **k):
    return {"type": "video", "path": WORLD, "from": offs.get(i, 0.0), "x": 0.5, "y": 0.5, "w": 1.0, "h": 1.0, "enter": "none", **k}


def txt(t, y, size=92, **k):
    return {"type": "text", "text": t, "font": "display", "x": 0.5, "y": y, "size": size, "max_w": 0.88,
            "stroke": "#0b0f12", "stroke_width": 7, **k}


def hud(label, tone, at=0.4, y=0.13, **k):
    return {"type": "hud", "label": label, "x": 0.5, "y": y, "at": at, "enter": "pop", "sfx": "click",
            "sfx_gain": 0.5, "tone": tone, "indian": False, **k}


def tag(t, y=0.2, at=0.5, x=0.08, **k):
    return {"type": "tag", "text": t, "x": x, "y": y, "at": at, "size": 64, **k}


def close_ved(acting, **k):
    return {"type": "character", "id": "ved", "pose": acting[0][0], "x": 0.5, "y": 0.8, "h": 1.06, "enter": "none",
            "acting": acting, "ground": False, "allow_outside_safe": True, **k}


BLAZER = {"rig_args": {"wear": "blazer"}}


def eye(col, ring):
    return ("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 200 200'>"
            f"<circle cx='100' cy='100' r='92' fill='#1a1410' stroke='{ring}' stroke-width='8'/>"
            f"<circle cx='100' cy='100' r='70' fill='{col}'/>"
            "<ellipse cx='100' cy='100' rx='40' ry='26' fill='#06080c'/>"
            "<circle cx='76' cy='76' r='13' fill='#ffffff' opacity='0.85'/></svg>")


GOLD_EYE = eye("#e7b23c", "#f6d27a")
BLUE_EYE = eye("#2f7fff", "#9cc8ff")
CELLS = ("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 600 300'>"
         "<rect x='0' y='200' width='600' height='90' rx='20' fill='#1b2440' opacity='0.85'/>"
         + "".join(f"<rect x='{30 + i * 68}' y='{120 + (i % 2) * 6}' width='40' height='150' rx='18' fill='#e9e2d0' stroke='#9aa7c4' stroke-width='4'/>"
                   for i in range(8))
         + "</svg>")
GLOW = ("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 600 300'>"
        "<defs><radialGradient id='g'><stop offset='0' stop-color='#9cc8ff' stop-opacity='0.95'/>"
        "<stop offset='1' stop-color='#2f7fff' stop-opacity='0'/></radialGradient></defs>"
        "<ellipse cx='300' cy='170' rx='300' ry='120' fill='url(#g)'/>"
        + "".join(f"<line x1='300' y1='20' x2='{50 + i * 68}' y2='140' stroke='#bfe0ff' stroke-width='6' stroke-linecap='round' opacity='0.9'/>"
                  for i in range(8))
        + "<circle cx='300' cy='20' r='16' fill='#ffffff'/></svg>")
BANNER = ("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 600 150'>"
          "<rect x='0' y='10' width='190' height='70' rx='8' fill='#c0392b'/>"
          "<text x='95' y='60' font-family='Anton, sans-serif' font-size='42' text-anchor='middle' fill='#ffffff'>BREAKING</text>"
          "<rect x='190' y='10' width='410' height='70' rx='8' fill='#0d2a5a'/>"
          "<text x='212' y='60' font-family='Anton, sans-serif' font-size='40' fill='#ffffff'>ARCTIC NEWS 24</text>"
          "<rect x='0' y='86' width='600' height='52' rx='8' fill='#f6eedb'/>"
          "<text x='18' y='122' font-family='DM Sans, sans-serif' font-weight='bold' font-size='28' fill='#2b2118'>LIVE: REINDEER EYES CHANGE COLOUR</text></svg>")


def card():
    """Cream summer / winter card: the trade-off (plain ASCII)."""
    s = ("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 600 400'>"
         "<rect x='6' y='6' width='588' height='388' rx='24' fill='#f6eedb' stroke='#d6c29a' stroke-width='5'/>"
         "<line x1='300' y1='30' x2='300' y2='370' stroke='#d9cbb0' stroke-width='3'/>")
    for cx, lab, col, rows in ((150, "SUMMER", "#d9a020", [("SHARP", True), ("MORE LIGHT", False)]),
                               (450, "WINTER", "#2f7fff", [("SHARP", False), ("MORE LIGHT", True)])):
        s += (f"<text x='{cx}' y='72' font-family='Anton, sans-serif' font-size='44' text-anchor='middle' fill='{col}'>{lab}</text>"
              f"<circle cx='{cx}' cy='150' r='48' fill='#1a1410'/><circle cx='{cx}' cy='150' r='36' fill='{col}'/>"
              f"<ellipse cx='{cx}' cy='150' rx='20' ry='13' fill='#06080c'/>")
        for j, (r, ok) in enumerate(rows):
            y = 250 + j * 66
            mark = (f"<path d='M{cx - 120} {y - 8} l12 12 l24 -26' stroke='#2e9e5b' stroke-width='9' fill='none' stroke-linecap='round'/>"
                    if ok else
                    f"<path d='M{cx - 118} {y - 22} l24 24 M{cx - 94} {y - 22} l-24 24' stroke='#c0392b' stroke-width='9' stroke-linecap='round'/>")
            s += mark + f"<text x='{cx - 78}' y='{y + 10}' font-family='Anton, sans-serif' font-size='36' fill='#2b2118'>{r}</text>"
    return s + "</svg>"


S = []
# 0. hook at frame 0: the headline + gold eye, Ved at the ARCTIC NEWS 24 desk in the snow
S.append({"say": "Reindeer eyes change colour.", "lead": 0.12,
          "caption_y": 0.74,
          "camera": {"keys": [{"t": 0, "zoom": 1.0, "focus": [0.5, 0.5]}, {"t": 2.0, "zoom": 1.08, "focus": [0.5, 0.46]}]},
          "layers": [plate("desk", blur=6, keys=[{"t": 0, "scale": 1.06}, {"t": 2.2, "scale": 1.14}]),
                     dict(close_ved([["surprised", 0], ["explain", 0.9]], x=0.66, y=0.97, h=0.88), **BLAZER),
                     {"type": "image", "svg": GOLD_EYE, "x": 0.25, "y": 0.36, "w": 0.3, "enter": "none",
                      "keys": [{"t": 0, "scale": 1.0, "rot": -6}, {"t": 2.0, "scale": 1.08, "rot": 4}]},
                     txt("REINDEER EYES TURN *BLUE*", 0.14, 112, enter="none")]})
# 1. the swap: gold -> blue over the reindeer's head (no Ved: he comes and goes)
S.append({"say": "Gold in summer, *blue* in winter.",
          "caption_y": 0.74,
          "camera": {"keys": [{"t": 0, "zoom": 1.12, "focus": [0.42, 0.5]}, {"t": 2.2, "zoom": 1.0, "focus": [0.55, 0.5]}]},
          "layers": [plate("head", blur=2, keys=[{"t": 0, "scale": 1.12}, {"t": 2.4, "scale": 1.04}]),
                     {"type": "image", "svg": GOLD_EYE, "x": 0.3, "y": 0.3, "w": 0.36, "enter": "none",
                      "keys": [{"t": 0, "scale": 1.0, "opacity": 1}, {"t": 0.8, "scale": 0.95, "opacity": 1},
                               {"t": 1.05, "scale": 0.6, "opacity": 0}]},
                     {"type": "image", "svg": BLUE_EYE, "x": 0.3, "y": 0.3, "w": 0.36, "at": 0.9, "enter": "pop", "sfx": "pop",
                      "keys": [{"t": 0, "scale": 1.0}, {"t": 1.4, "scale": 1.1}]},
                     txt("REINDEER EYES TURN *BLUE*", 0.14, 112, enter="none")]})
# 2-6. the native 3D world: Arctic twilight -> blueprint mirror -> the fibre bundle squeezes and turns blue
S.append({"say": "Breaking: up here, the sun stays down for two months.",
          "caption_y": 0.76,
          "layers": [world(2), {"type": "image", "svg": BANNER, "x": 0.5, "y": 0.16, "w": 0.84, "at": 0.25, "enter": "none", "sfx": "swoosh_soft",
                                 "keys": [{"t": 0, "x": -0.5}, {"t": 0.35, "x": 0.5, "ease": "out"}, {"t": 3.2, "x": 0.49}]}]})
S.append({"say": "Twilight is a *hundred thousand* times dimmer than summer days.",
          "caption": "Twilight is *100,000x* dimmer than summer days.",
          "transition": "cut", "caption_y": 0.76,
          "layers": [world(3), hud("dimmer than summer daylight", "blue", at=0.3, y=0.14, suffix="x",
                                   steps=[[0.3, 1], [1.8, 100000]])]})
S.append({"say": "A *mirror* behind the retina bounces light back.",
          "transition": "cut", "caption_y": 0.76,
          "layers": [world(4, sfx="whoosh", sfx_gain=0.7), tag("THE EYE'S MIRROR", y=0.14, at=0.1, sfx="type", sfx_gain=0.6)]})
S.append({"say": "Its fibres sit like *pencils* in a box.",
          "transition": "cut", "caption_y": 0.76,
          "layers": [world(5, sfx="sweep", sfx_gain=0.8), tag("MAGNIFIED (ILLUSTRATIVE)", y=0.14, at=0.05)]})
S.append({"say": "In winter, pupils stay open, pressure rises, the pencils *squeeze*.",
          "transition": "cut", "caption_y": 0.76,
          "layers": [world(6), tag("PROVEN: STOKKAN 2013", y=0.14, at=0.5, sfx="hit", sfx_gain=0.7)]})
# 7. RS-15 ink brush: the one-word idea
S.append({"say": "Tighter fibres reflect *blue*",
          "caption_y": 0.8, "pad": 0.3,
          "layers": [plate("head", blur=14, keys=[{"t": 0, "scale": 1.18}, {"t": 3.0, "scale": 1.26}]),
                     {"type": "look", "look": "RS-15", "x": 0.5, "y": 0.42, "w": 0.94, "h": 0.66, "at": 0.0,
                      "props": {"word": "BLUE", "sub": "tighter = bluer", "seal": "R", "tone": "ink"}}]})
# 8. light spreads to more cells (pan across the retina)
S.append({"say": "and spread light to more cells.",
          "caption_y": 0.76,
          "camera": {"keys": [{"t": 0, "zoom": 1.06, "focus": [0.38, 0.5]}, {"t": 2.2, "zoom": 1.06, "focus": [0.62, 0.5]}]},
          "layers": [plate("head", blur=10, keys=[{"t": 0, "scale": 1.2}, {"t": 2.4, "scale": 1.26}]),
                     {"type": "image", "svg": CELLS, "x": 0.5, "y": 0.36, "w": 0.9, "enter": "none", "sfx": "chime", "sfx_gain": 0.6,
                      "keys": [{"t": 0, "scale": 0.96, "opacity": 0}, {"t": 0.3, "scale": 1.0, "opacity": 1}, {"t": 2.2, "scale": 1.05}]},
                     {"type": "image", "svg": GLOW, "x": 0.5, "y": 0.36, "w": 0.9, "at": 0.5, "enter": "none",
                      "keys": [{"t": 0, "scale": 0.3, "opacity": 0}, {"t": 1.2, "scale": 1.0, "opacity": 0.9}, {"t": 2.2, "scale": 1.08, "opacity": 0.8}]}]})
# 9. comic beat: Ved side-eye cut-away
S.append({"dur": 1.3, "captions": False,
          "layers": [plate("desk", blur=8, keys=[{"t": 0, "scale": 1.15}, {"t": 1.3, "scale": 1.2}]),
                     dict(close_ved([["side_eye", 0]]), acting="none")],
          "beat": {"kind": "side_eye", "at": 0.05, "dur": 1.0, "who": "ved",
                   "text": "reindeer in winter: 4K off, night mode *on*", "text_y": 0.2, "sfx": "scratch"}})
# 10. the cost: the picture itself goes blurry (pull back)
S.append({"say": "Cost: a blurrier picture.",
          "caption_y": 0.76,
          "camera": {"keys": [{"t": 0, "zoom": 1.14, "focus": [0.5, 0.45]}, {"t": 1.8, "zoom": 1.0, "focus": [0.5, 0.5]}]},
          "layers": [plate("wide", blur_keys=[[0, 0], [0.5, 0], [1.4, 14]], keys=[{"t": 0, "scale": 1.04}, {"t": 2.0, "scale": 1.1}])]})
# 11. the win: the trade-off card
S.append({"say": "Win: *way* more light.",
          "caption_y": 0.78,
          "camera": {"keys": [{"t": 0, "zoom": 1.0, "focus": [0.5, 0.5]}, {"t": 2.0, "zoom": 1.08, "focus": [0.5, 0.44]}]},
          "layers": [plate("wide", blur=8, keys=[{"t": 0, "scale": 1.05}, {"t": 2.4, "scale": 1.12}]),
                     close_ved([["explain", 0], ["point", 0.8]], x=0.72, y=0.98, h=0.78),
                     {"type": "image", "svg": card(), "x": 0.5, "y": 0.3, "w": 0.82, "enter": "none", "sfx": "paper",
                      "keys": [{"t": 0, "y": 0.6, "rot": -8, "opacity": 0}, {"t": 0.35, "y": 0.3, "rot": -1.5, "opacity": 1, "ease": "back"},
                               {"t": 2.4, "y": 0.29, "rot": -0.5}]}]})
# 12. the same world, second stretch: real -> violet UV vision; lichen and a wolf go dark; Ved's standee in the snow
S.append({"say": "Bonus: they see *ultraviolet*. Lichen and wolves go dark on snow.",
          "caption": "Bonus: they see *UV*. Lichen and wolves go dark on snow.",
          "caption_y": 0.76, "layers": [world(12, sfx="glitch", sfx_gain=0.5), tag("PROVEN: REINDEER SEE UV", y=0.14, at=0.3, sfx="type", sfx_gain=0.5),
                                        {"type": "image", "svg": "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 10 10'><rect width='10' height='10' fill='none'/></svg>",
                                         "x": 0.5, "y": 0.5, "w": 0.1, "at": 1.0, "enter": "none", "sfx": "whoosh", "sfx_gain": 0.6}]})
# 13-14. payoff that loops back to Rudolph
S.append({"say": "Rudolph never needed the nose.",
          "caption_y": 0.76,
          "camera": {"keys": [{"t": 0, "zoom": 1.0, "focus": [0.42, 0.5]}, {"t": 1.8, "zoom": 1.0, "focus": [0.58, 0.5]}]},
          "layers": [plate("wide", blur=3, keys=[{"t": 0, "scale": 1.08}, {"t": 2.0, "scale": 1.14}]),
                     close_ved([["smirk", 0], ["crossed", 0.9]], x=0.66, y=0.97, h=0.86),
                     {"type": "stamp", "text": "NOSE? NO.", "tone": "red", "angle": -8, "size": 84, "x": 0.5, "y": 0.18, "at": 0.3, "sfx": "thud"}]})
S.append({"say": "He needed the *eyes*.", "pad": 0.35,
          "caption_y": 0.76,
          "camera": {"keys": [{"t": 0, "zoom": 1.0, "focus": [0.5, 0.5]}, {"t": 1.6, "zoom": 1.14, "focus": [0.45, 0.46]}]},
          "layers": [plate("head", blur=0, keys=[{"t": 0, "scale": 1.1}, {"t": 1.8, "scale": 1.22}]),
                     txt("*EYES.*", 0.16, 150, enter="pop", at=0.05, sfx="hit")]})

SRC = ["https://discovery-pp.ucl.ac.uk/1424253/1/Proc._R._Soc._B-2013-Stokkan-.pdf",
       "https://www.sciencenews.org/blog/wild-things/reindeer-eyes-change-color-winter-darkness",
       "https://www.ucl.ac.uk/news/2022/jul/opinion-how-reindeer-eyes-transform-winter-give-them-twilight-vision",
       "https://www.nationalgeographic.com/animals/article/reindeer-eyes-color-change-season-uv",
       "https://royalsociety.org/news/2013/arctic-reindeer-eyesight-adaption"]
job = {"id": ID, "title": "Why do reindeer eyes turn blue in winter? 🦌",
       "description": "Arctic reindeer eyes change colour with the seasons: the mirror layer behind the retina (the tapetum "
                      "lucidum) is golden in summer and deep blue in winter. Around 70 degrees north the sun stays below the "
                      "horizon for about two months, and winter twilight is at least 100,000 times dimmer than summer "
                      "daylight. In the dark the reindeer's pupils stay wide open, pressure inside the eye rises and the "
                      "collagen fibres in the mirror, packed like pencils in a box, are squeezed closer together. Tighter "
                      "fibres reflect blue and scatter light onto more of the retina's cells: a blurrier picture, but far "
                      "more light caught. Reindeer can also see ultraviolet, so lichen and wolf fur, which absorb UV, look "
                      "dark against the bright snow.\n\n"
                      "Sources: Stokkan et al. 2013, Proc. R. Soc. B; Science News; UCL (Glen Jeffery); National Geographic; "
                      "The Royal Society.",
       "tags": ["reindeer", "reindeer eyes", "animal facts", "arctic", "tapetum lucidum", "night vision", "christmas",
                "biology", "explained", "science"],
       "hashtags": ["#animals", "#reindeer"],
       "instagram": {"hashtags": ["#animals", "#reindeer", "#animalfacts", "#arctic", "#explained"]},
       "meta": {"format": "big-question",
                "topic": "why reindeer eyes turn blue in winter: tapetum lucidum gold in summer, deep blue in winter "
                         "(Stokkan 2013); ~2 months of polar night, twilight >=100,000x dimmer than summer day; pupils stay "
                         "dilated, eye pressure rises, collagen fibres (hexagonal, 'pencils in a box') squeeze closer -> "
                         "reflect blue, scatter light to more cells: blurrier but more sensitive; bonus: UV vision makes "
                         "lichen and wolves look dark on snow",
                "hook": "number-shock",
                "idea_source": "unique (few Shorts explain the mechanism, not just the colour) + trending (Christmas season, "
                               "reindeer searches peak in December; US-calendar topics won last review) + viral-shaped "
                               "(a strange animal fact made simple with pencils in a box); lane animals and nature",
                "lane": "animals and nature", "role": "news anchor", "explain": "analogy demo (pencils in a box)",
                "role_visual": "Ved as a news anchor: a fictional ARCTIC NEWS 24 desk standing in the snow behind him at the "
                               "hook and the beat, a blazer at the desk, a 'BREAKING: ARCTIC NEWS 24' lower-third banner",
                "styles": ["native-3d-world", "style-morph (twilight tundra -> blueprint mirror + fibre bundle -> real -> violet UV)",
                           "ved-standee", "news-desk-plates", "RS-15", "cream-card", "hud", "lower-third", "tag", "comic"],
                "characters": ["ved"],
                "sources": SRC,
                "humour": {"trend": "no current US trend fit naturally; timeless dry side-eye with a phone 'night mode' "
                                    "caption (checked Know Your Meme Nov 2026: Jupiter Incident, Huss Huss Huss, Snow Leopard "
                                    "Paws - none fit an eye-mechanism beat without forcing)",
                           "beat": "side_eye", "scene": 9},
                "claims": [
                    {"claim": "reindeer tapetum is golden in summer, deep blue in winter", "tag": "PROVEN", "source": SRC[0]},
                    {"claim": "winter: pupils stay dilated, eye pressure rises, collagen fibres pack closer -> blue, more scatter", "tag": "PROVEN", "source": SRC[1]},
                    {"claim": "fibres hexagonal like pencils in a box; image fuzzier", "tag": "PROVEN", "source": SRC[2]},
                    {"claim": "sun below horizon ~60+ days at 70 N; twilight >=100,000x fainter than summer daylight", "tag": "PROVEN", "source": SRC[3]},
                    {"claim": "reindeer see UV; lichen and wolf fur absorb UV and look dark on snow", "tag": "PROVEN", "source": SRC[3]}]},
       "thumbnail": {"title": "EYES TURN *BLUE?*", "title_y": 0.2, "title_size": 140, "max_w": 0.95, "blur": 4,
                     "glow": "#7fb8ff", "glow_x": 0.5, "glow_y": 0.5, "glow_strength": 1.1, "bg_saturation": 1.2,
                     "tint": ["#0b1a3a", "#3a2a5a"], "tint_amount": 0.2,
                     "bg": [{"type": "image", "path": A + "plate_head.png", "x": 0.5, "y": 0.5, "w": 1.15, "enter": "none"}],
                     "fg": [{"type": "character", "id": "ved", "pose": "surprised", "x": 0.64, "y": 0.95, "h": 0.95, "enter": "none",
                             "acting": "none", "talk": False, "ground": False, "allow_outside_safe": True},
                            {"type": "image", "svg": BLUE_EYE, "x": 0.22, "y": 0.6, "w": 0.3, "enter": "none"}]},
       "privacy": "public", "speaker": "ved", "style_override": {"scene_pad": 0.0, "scene_lead": 0.0}, "scenes": S}
json.dump(job, open(J + "job.json", "w"), indent=1, ensure_ascii=False)
print("scenes", len(S), "world offsets", offs)
