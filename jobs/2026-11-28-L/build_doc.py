"""Deep Dive 2026-11-28-L (16:9), documentary cut: "Why Can't Your Turkey Fly?".
Two birds, two fates: the farm turkey (domesticated in Mexico 2,000+ years ago, bred since 1929 into a bird that can't fly or
mate) and the wild turkey (down to ~30,000, brought back to ~7 million). Same Ved, same townspeople and outfits, same 3D
world; edited with the documentary toolkit (reference: jobs/2026-11-14-L/build_doc.py, helpers as in 2026-11-21-L).
Run: python jobs/2026-11-28-L/build_doc.py
"""
import json, os, random, sys
sys.path.insert(0, os.getcwd())
from autopilot.stage import Stage

random.seed(281)
ID = "2026-11-28-L"
J = f"jobs/{ID}/"
A = J + "assets/"
SRC = A if os.path.exists(A + "plate_desk_close.json") else "/tmp/pv28/"
LA = "jobs/2026-11-14-L/assets/"     # the town cafe (present day), same plates as the earlier Deep Dives
TA = "jobs/2026-11-26-a/assets/"     # wild / farm turkey cut-outs from the turkey Short
OWN = ("barn_wide", "barn_mid", "barn_low", "forest_wide", "forest_roost", "forest_ground", "village_wide", "village_pen",
       "farm1930", "desk_wide", "desk_close")
LAST = ("cafe_wide", "cafe_mid", "cafe_table")
ST = {n: Stage(SRC + f"plate_{n}.json") for n in OWN}
ST.update({n: Stage(LA + f"plate_{n}.json") for n in LAST})
HAS_FG = {"cafe_wide", "cafe_mid"}

OUT = {
    # the town (same people, same outfits as every Short)
    "seller": {"skin": "#c98e62", "build": "round", "hair": ["#1d1712", "short"], "hat": ["cap", "#2f6f8f"],
               "top": ["#e8e2d4", "shirt"], "apron": "#f6efe2", "bottom": ["#3a3e48", "trousers"]},
    "amina": {"skin": "#8d5a3b", "hat": ["headscarf", "#d9534f"], "top": ["#f2b04a", "dress"], "necklace": "#6fc3c0",
              "earrings": "#f2b04a", "bag": "#8a5a3c", "hair": ["#140f0c", "long"]},
    "tomas": {"skin": "#e2b48d", "hat": ["straw", "#e6c27a"], "top": ["#6fc3c0", "tshirt"], "bottom": ["#34425c", "shorts"], "build": "slim"},
    "omar": {"skin": "#a0694a", "hat": ["fez", "#b03a2e"], "top": ["#f6efe2", "vest"], "bottom": ["#5a4636", "trousers"], "build": "round"},
    "lena": {"skin": "#e6b996", "top": ["#9b59b6", "dress"], "hair": ["#6b4423", "bun"], "earrings": "#f2b04a"},
    "ravi": {"skin": "#b97a55", "top": ["#7c2533", "kurta"], "bottom": ["#efe3c8", "trousers"], "hair": ["#2a2320", "curly"]},
    # reconstructions (faceless)
    "keeper": {"skin": "#a8704a", "top": ["#efe3c8", "kurta"], "bottom": ["#c9a46a", "shorts"], "hair": ["#140f0c", "long"], "shoes": "#7a5232"},
    "keeper2": {"skin": "#9a6440", "hat": ["headscarf", "#b5533c"], "top": ["#e8dcc2", "dress"], "hair": ["#140f0c", "bun"], "shoes": "#7a5232"},
    "breeder": {"skin": "#ecc6a2", "hat": ["straw", "#d9b24a"], "top": ["#efe3c8", "shirt"], "bottom": ["#3f5f8f", "trousers"],
                "shoes": "#3a2a1e", "build": "regular"},
    "farmer": {"skin": "#d9a882", "hat": ["cap", "#3f6f3f"], "top": ["#3a6f9f", "shirt"], "bottom": ["#34383f", "trousers"], "build": "round"},
    "biologist": {"skin": "#e2b48d", "hat": ["cap", "#5a6a3a"], "top": ["#7a8a5a", "shirt"], "bottom": ["#5a4636", "trousers"], "build": "slim"},
    "franklin": {"skin": "#f0c8a8", "build": "round", "hair": ["#cfcfcf", "long"], "top": ["#6b4a2e", "jacket"],
                 "bottom": ["#6b4a2e", "trousers"], "shoes": "#1a1410"},
}


def _dir(name):
    return LA if name in LAST else SRC


def plate(name, blur=0, **k):
    return {"type": "image", "path": _dir(name) + f"plate_{name}.png", "x": 0.5, "y": 0.5, "w": 1.0, "enter": "none", "blur": blur, **k}


def fg(name):
    return {"type": "image", "path": _dir(name) + f"fg_{name}.png", "x": 0.5, "y": 0.5, "w": 1.0, "enter": "none"}


def sprite(name, x, y, w, **k):
    d = SRC if name == "roast_turkey" else TA
    return {"type": "image", "path": d + name + ".png", "x": x, "y": y, "w": w, "enter": k.pop("enter", "none"), **k}


def person(set_, who, wx, wy, acting, walk=None, hops=None, **k):
    st = ST[set_]
    p = st.place(wx, wy, "extra")
    L = {"type": "character", "id": "extra", "pose": acting[0][0], "x": p["x"], "y": p["y"], "h": p["h"], "enter": "none",
         "acting": acting, "talk": False, "rig_args": {"outfit": OUT[who]}, "_depth": wy, "allow_outside_safe": True}
    if walk:
        L["keys"] = st.walk(walk, p, "extra")
    if hops:
        L["hops"] = hops
    L.update(k)
    return L


def ved(set_, wx, wy, acting="auto", walk=None, **k):
    st = ST[set_]
    p = st.place(wx, wy, "ved")
    L = {"type": "character", "id": "ved", "pose": acting[0][0] if isinstance(acting, list) else "idle",
         "x": p["x"], "y": p["y"], "h": p["h"], "enter": "none", "acting": acting, "_depth": wy, "allow_outside_safe": True}
    if walk:
        L["keys"] = st.walk(walk, p, "ved")
    L.update(k)
    return L


def close_ved(acting="auto", x=0.27, **k):
    return {"type": "character", "id": "ved", "pose": acting[0][0] if isinstance(acting, list) else "idle",
            "x": x, "y": 0.86, "h": 1.2, "enter": "none", "acting": acting, "ground": False, "allow_outside_safe": True, **k}


def staged(set_, behind=(), front=(), top=()):
    out = [plate(set_)] + sorted(behind, key=lambda L: -L["_depth"])
    if set_ in HAS_FG:
        out.append(fg(set_))
    out += sorted(front, key=lambda L: -L["_depth"])
    out += list(top)
    for L in out:
        L.pop("_depth", None)
    return out


def talk(set_, acting="auto", x=0.27, top=(), zoom=(1.0, 1.04)):
    return [plate(set_, blur=9, keys=[{"t": 0, "scale": zoom[0] * 1.15}, {"t": 6, "scale": zoom[1] * 1.15}]),
            close_ved(acting, x=x)] + list(top)


def clean(layers):
    for L in layers:
        L.pop("_depth", None)
    return layers


S, CH, CUES = [], [], []


def chapter(title):
    CH.append({"scene": len(S), "title": title})


def cue(style, **k):
    CUES.append({"scene": len(S), "style": style, **k})


def scene(say, layers, **k):
    s = {"say": say, "layers": layers, **k}
    S.append(s)
    return s


def dtxt(t, x, y, size=70, font="serif", at=0.3, **k):
    return {"type": "text", "text": t, "font": font, "x": x, "y": y, "size": size, "max_w": k.pop("max_w", 0.6),
            "color": k.pop("color", "primary"), "highlight": k.pop("highlight", "accent"), "enter": k.pop("enter", "rise"),
            "enter_dur": k.pop("enter_dur", 0.7), "at": at, "shadow": True, "align": k.pop("align", "center"),
            "stroke": k.pop("stroke", "#120e0a"), "stroke_width": k.pop("stroke_width", 3), **k}


def hand(t, x, y, size=78, at=0.3, color="primary", **k):
    return dtxt(t, x, y, size, font="hand", at=at, color=color, **k)


def lower(title, sub, at=0.6, until=None, x=0.055, y=0.78):
    L = {"type": "lower_third", "title": title, "sub": sub, "x": x, "y": y, "at": at}
    if until:
        L.update(until=until, exit_dur=0.4)
    return L


def source(text, at=0.8, until=None):
    L = {"type": "tag", "text": text, "x": 0.965, "y": 0.84, "align": "right", "at": at}
    if until:
        L.update(until=until, exit_dur=0.3)
    return L


def photo(name, x, y, w, at, rot=0.0, caption=None, tone="sepia", **k):
    return {"type": "paper", "kind": "photo", "path": _dir(name) + f"plate_{name}.png", "tone": tone, "x": x, "y": y, "w": w,
            "rotate": rot, "at": at, "enter": "slam", "enter_dur": 0.35, "sfx": "paper", "tape": ["tl", "tr"],
            **({"caption": caption} if caption else {}), **k}


def doc(title, text, x, y, w, at, rot=0.0, **k):
    return {"type": "paper", "kind": "doc", "title": title, "text": text, "w": w, "x": x, "y": y, "rotate": rot, "at": at,
            "enter": "slam", "sfx": "paper", "tape": ["tl", "tr"], **k}


def clip(masthead, title, x, y, w, at, rot=0.0, stamp=None, **k):
    L = {"type": "paper", "kind": "clip", "masthead": masthead, "title": title, "w": w, "x": x, "y": y, "rotate": rot, "at": at,
         "enter": "slam", "sfx": "paper", **k}
    if stamp:
        L["stamp"] = stamp
    return L


def sticky(text, x, y, at, rot=-4, w=0.26, **k):
    return {"type": "paper", "kind": "note", "text": text, "paper": "#f6e27f", "font": "hand", "text_size": 0.11,
            "w": w, "x": x, "y": y, "rotate": rot, "at": at, "enter": "slam", "enter_dur": 0.3, "sfx": "paper", "tape": ["tc"], **k}


def mark(shape, at, **k):
    return {"type": "marker", "shape": shape, "at": at, "sfx": k.pop("sfx", "marker"), **k}


def chapter_card(num, title, under, music=None, **mk):
    chapter(title)
    if music:
        cue(music, **mk)
    S.append({"dur": 2.8, "transition": "dip", "transition_frames": 14, "captions": False,
              "layers": [dict(plate(under), blur_keys=[[0, 4], [1.2, 16]], pan=[0, 0, 0.05]),
                         {"type": "chapter", "num": num, "title": title, "at": 0.15}],
              "sfx": "hit", "camera": {"zoom": [1.02, 1.05], "focus": [0.5, 0.5]}})


def board_bg():
    return {"type": "image", "path": "jobs/2026-11-14-L/assets/doc/cork.png", "x": 0.5, "y": 0.5, "w": 1.04, "enter": "none",
            "pan": [0.01, 0, 0.03]}


def gag(under, text, rot=-4):
    """Dry sticky-note insert (the film's comic beats), 2.8 s, no voice."""
    S.append({"dur": 2.8, "captions": False, "transition": "cut",
              "layers": [plate(under, blur=10), sticky(text, 0.5, 0.45, 0.2, rot=rot, w=0.34)],
              "camera": {"zoom": [1.04, 1.08], "focus": [0.5, 0.45]}})


def shot(script, **k):
    return {"type": "blender", "script": script, "x": 0.5, "y": 0.5, "w": 1.0, "h": 1.0, "enter": "none",
            "fps": 15, "res": 0.45, "samples": 20, **k}


# =================================================================== cold open: the strongest visual first, the promise by 15 s
chapter("The bird that can't fly")
cue("wonder", key="D", scale="dorian", bpm=66)
scene("This is a wild turkey. It runs at twenty-five miles an hour... and flies at *fifty-five*.",
      [plate("forest_wide", pan=[-0.03, 0, 0.06]),
       sprite("wild_turkey", 0.0, 0.62, 0.22, at=0.0, sfx="whoosh",
              keys=[{"t": 0, "x": -0.12, "y": 0.66, "rot": -6}, {"t": 2.2, "x": 0.5, "y": 0.44, "rot": -10, "ease": "linear"},
                    {"t": 4.4, "x": 1.15, "y": 0.22, "rot": -12, "ease": "linear"}]),
       dtxt("wild turkey", 0.5, 0.17, 60, at=0.6, font="serif_i"),
       dtxt("up to *55 mph* in the air", 0.5, 0.27, 66, at=2.6, font="serif"),
       source("SOURCE: U.S. NATIONAL PARK SERVICE", at=2.8)],
      letterbox=0.11, letterbox_in=0.8, transition="cut", min_dur=5.0)
scene("This is the turkey on most American tables this week. It can't fly at all. It can't even have chicks without our help.",
      [plate("barn_low", pan=[0, 0, 0.05]),
       dtxt("farm turkey", 0.5, 0.17, 60, at=0.4, font="serif_i"),
       dtxt("can't fly. can't *breed* alone.", 0.5, 0.27, 62, at=4.4, font="serif", max_w=0.8)],
      letterbox=0.11, transition="cut")
scene("Same species. So in the next five minutes: how we built a bird that can't fly... and how we nearly lost the one that can.",
      talk("barn_wide", [["explain", 0], ["point", 2.6], ["serious", 5.6]], x=0.27,
           top=[dtxt("one bird we *built*", 0.7, 0.32, 66, at=2.8, font="serif_i"),
                dtxt("one bird we nearly *lost*", 0.7, 0.45, 66, at=5.4, font="serif_i", max_w=0.5)]),
      letterbox=0.11, transition="cut")
S.append({"dur": 3.4, "captions": False, "transition": "dip", "transition_frames": 16, "sfx": "hit", "sfx_at": 0.3,
          "bg": {"type": "solid", "colors": ["#0b0d10"]},
          "layers": [dict(plate("forest_wide"), blur_keys=[[0, 18]], opacity=0.55),
                     {"type": "shape", "shape": "rect", "x": 0.5, "y": 0.5, "w": 1.0, "h": 0.6, "color": "#07090b", "opacity": 0.55, "enter": "none"},
                     dtxt("TWO TURKEYS", 0.5, 0.45, 120, at=0.35, font="serif", enter_dur=1.2, max_w=0.9),
                     dtxt("ONE WE BUILT. ONE WE SAVED.", 0.5, 0.57, 30, at=1.2, font="cond", color="accent", max_w=0.8)],
          "camera": {"zoom": [1.0, 1.03], "focus": [0.5, 0.5]}, "letterbox": 0.11})

# =================================================================== 1. The first farmers
chapter_card(1, "The first farmers", "village_wide", "doc", key="D")
scene("The story starts in Mexico. More than two thousand years ago, people there began taming wild turkeys.",
      staged("village_wide",
             behind=[person("village_wide", "keeper2", -3.0, 5.0, [["idle", 0], ["give", 3.0]])],
             front=[person("village_wide", "keeper", -1.4, 2.0, [["idle", 0], ["point", 3.6]], walk=[(0, -3.6, 1.0), (2.6, -1.4, 2.0)])],
             top=[lower("South-central Mexico", "more than 2,000 years ago: the first domestic turkeys", at=1.0)]),
      look="archival", sfx="projector", transition="cut", camera={"zoom": [1.0, 1.06], "focus": [0.55, 0.5]})
scene("Penned birds became tame birds. Over generations, they were fed, kept and bred by people. Domesticated.",
      staged("village_pen",
             front=[person("village_pen", "keeper", -0.7, 2.6, [["give", 0.4], ["happy", 3.4]])],
             top=[hand("domesticated", 0.62, 0.15, 84, at=4.0, color="#f2d06a")]),
      look="archival", transition="cut", camera={"keys": [{"t": 0, "zoom": 1.0, "focus": [0.5, 0.55]}, {"t": 6, "zoom": 1.08, "focus": [0.6, 0.6]}]})
scene("How do we know? In twenty twelve, archaeologists reported turkey bones at the Maya city of El Mirador, in today's Guatemala, from around three hundred BC.",
      [board_bg(),
       photo("village_pen", 0.22, 0.36, 0.28, 0.3, rot=-4, caption="a Mexican turkey, kept"),
       clip("PLoS One, August 2012", "Earliest Mexican turkeys in the Maya region", 0.56, 0.4, 0.32, 2.2, rot=2, stamp="2012"),
       doc("EL MIRADOR, GUATEMALA", "Turkey bones, 300 BC to AD 100.\nA Mexican subspecies, far from its home.", 0.8, 0.66, 0.3, 5.6, rot=4),
       {"type": "string", "points": [[0.22, 0.5], [0.52, 0.26], [0.78, 0.56]], "at": 8.0, "sfx": "tape"},
       source("SOURCE: FLORIDA MUSEUM OF NATURAL HISTORY", at=2.6)],
      transition="paper", transition_frames=14,
      camera={"keys": [{"t": 0, "zoom": 1.0, "focus": [0.5, 0.5]}, {"t": 8.0, "zoom": 1.07, "focus": [0.62, 0.52]}]})
scene("Those birds weren't local. They'd been carried south from Mexico. Turkeys were worth trading, a thousand years earlier than anyone thought.",
      [board_bg(),
       photo("village_pen", 0.22, 0.36, 0.28, 0.0, rot=-4, enter="none", caption="a Mexican turkey, kept"),
       clip("PLoS One, August 2012", "Earliest Mexican turkeys in the Maya region", 0.56, 0.4, 0.32, 0.0, rot=2, stamp="2012", enter="none"),
       doc("EL MIRADOR, GUATEMALA", "Turkey bones, 300 BC to AD 100.\nA Mexican subspecies, far from its home.", 0.8, 0.66, 0.3, 0.0, rot=4, enter="none"),
       mark("circle", 1.0, box=[0.66, 0.6, 0.94, 0.76], color="#d9534f"),
       sticky("1,000 years earlier than thought", 0.3, 0.76, 5.0, rot=-3, w=0.26)],
      transition="cut", camera={"zoom": [1.07, 1.1], "focus": [0.6, 0.55]})
scene("Then, in the early fifteen hundreds, Spanish ships carried them across the Atlantic, to Europe. A Mexican bird went global.",
      [{"type": "image", "path": "jobs/2026-11-14-L/assets/doc/cork.png", "x": 0.5, "y": 0.5, "w": 1.04, "enter": "none", "opacity": 0.45},
       {"type": "timeline", "x0": 0.1, "x1": 0.9, "y": 0.78, "draw_dur": 1.6, "at": 0.2, "active": 2,
        "events": [{"pos": 0.0, "year": "2,000+ yrs ago", "label": "Mexico: first pens"}, {"pos": 0.28, "year": "300 BC", "label": "traded to the Maya"},
                   {"pos": 0.56, "year": "early 1500s", "label": "to Europe"}, {"pos": 0.78, "year": "1929", "label": "bred for size"},
                   {"pos": 0.97, "year": "today", "label": "30 lb birds"}]},
       sprite("wild_turkey", 0.5, 0.38, 0.24, enter="fade", at=1.2),
       source("SOURCE: UNIVERSITY OF YORK", at=2.0)],
      bg={"type": "solid", "colors": ["#120e0b"]}, transition="paper", transition_frames=14, camera={"zoom": [1.0, 1.04], "focus": [0.5, 0.5]})
gag("village_wide", "Born in Mexico.\nNamed after a country\nit never lived in.", rot=-4)

# =================================================================== 2. Bigger, faster, whiter
chapter_card(2, "Bigger, faster, whiter", "farm1930", "doc", key="A", scale="dorian")
scene("For centuries, a farm turkey still looked a lot like a wild one. Then, in the late nineteen-twenties, American breeders began choosing birds that grew fast, with huge breasts.",
      staged("farm1930",
             front=[person("farm1930", "breeder", 1.6, 2.1, [["idle", 0], ["point", 5.0], ["explain", 8.0]], walk=[(0, 0.2, 1.9), (3.0, 1.6, 2.1)])],
             top=[lower("A turkey farm, United States", "late 1920s: breeding for size begins", at=1.4, until=7.0)]),
      look="archival", sfx="projector", transition="cut", camera={"zoom": [1.0, 1.06], "focus": [0.55, 0.55]})
scene("The result was the Broad Breasted Bronze. In the nineteen-sixties, a *white* version took over. White feathers leave no dark specks on the skin, so the bird looks cleaner in the shop.",
      [board_bg(),
       photo("farm1930", 0.25, 0.38, 0.3, 0.3, rot=-3, caption="the Broad Breasted Bronze"),
       photo("barn_mid", 0.72, 0.42, 0.3, 4.0, rot=3, tone="bw", caption="the Broad Breasted White"),
       {"type": "string", "points": [[0.32, 0.5], [0.5, 0.42], [0.64, 0.5]], "at": 5.4, "sfx": "tape"},
       sticky("white = cleaner-looking skin", 0.5, 0.76, 8.0, rot=3, w=0.26),
       source("SOURCE: MODERN FARMER; WIKIPEDIA", at=1.0)],
      transition="paper", transition_frames=14, camera={"keys": [{"t": 0, "zoom": 1.0, "focus": [0.5, 0.5]}, {"t": 9, "zoom": 1.06, "focus": [0.62, 0.5]}]})
scene("And they kept getting bigger. In nineteen twenty-nine, an average turkey weighed about thirteen pounds. In the sixties, about seventeen. Today, about *thirty*.",
      [plate("barn_wide", blur=12, opacity=0.6),
       {"type": "shape", "shape": "rect", "x": 0.5, "y": 0.5, "w": 1.0, "h": 1.0, "color": "#07090b", "opacity": 0.45, "enter": "none"},
       {"type": "bignum", "text": "13 lb", "label": "1929", "x": 0.2, "y": 0.5, "size": 90, "tone": "cream", "at": 2.6},
       {"type": "bignum", "text": "17 lb", "label": "1960s", "x": 0.5, "y": 0.5, "size": 90, "tone": "cream", "at": 5.2},
       {"type": "bignum", "text": "30 lb", "label": "today", "x": 0.8, "y": 0.5, "size": 110, "tone": "gold", "at": 7.4, "sting": "slam"},
       source("SOURCE: AVMA (USDA DATA); POPULAR SCIENCE", at=3.0)],
      bg={"type": "solid", "colors": ["#0b0d10"]}, transition="cut",
      camera={"keys": [{"t": 0, "zoom": 1.0, "focus": [0.5, 0.5]}, {"t": 7.2, "zoom": 1.03, "focus": [0.6, 0.5]}, {"t": 7.6, "zoom": 1.1, "focus": [0.75, 0.5]}]})
scene("Today, more than ninety-nine percent of America's turkey breeding stock comes from a few strains of this one bird.",
      staged("barn_wide",
             front=[ved("barn_wide", 0.0, 1.4, [["explain", 0], ["point", 2.6]], walk=[(0, 0.0, 4.0), (2.2, 0.0, 1.4)])],
             top=[dtxt("*99%* of breeding stock", 0.5, 0.14, 76, at=3.2, font="serif"),
                  source("SOURCE: MODERN FARMER", at=3.6)]),
      transition="cut", camera={"zoom": [1.0, 1.05], "focus": [0.5, 0.55]})
scene("To farmers, that's efficiency: more meat, faster. To critics, it's a bird built for us, not for itself. But there's one thing almost nobody knows.",
      talk("barn_mid", [["shrug", 0], ["serious", 5.4]], x=0.73,
           top=[doc("FARMERS", "More meat, faster,\nfrom one reliable bird.", 0.3, 0.32, 0.28, 0.8, rot=-3),
                doc("CRITICS", "A bird bred for us,\nnot for itself.", 0.3, 0.62, 0.28, 3.2, rot=3)]),
      transition="cut")
cue("none")
scene("The males are so heavy in front... they can't mate with the hens.",
      staged("barn_low"),
      transition="cut", lead=1.0, pad=0.6, camera={"zoom": [1.0, 1.07], "focus": [0.5, 0.45]})
cue("tension", key="A", scale="minor", gain=1.2)
scene("So every chick on a commercial turkey farm starts the same way: by *artificial insemination*. The farm bird can't fly, and it can't breed without us.",
      [plate("barn_mid", pan=[0, 0, 0.05]),
       dtxt("every chick:", 0.5, 0.15, 60, at=0.6, font="serif_i"),
       dtxt("*artificial insemination*", 0.5, 0.26, 72, at=1.6, max_w=0.8),
       {"type": "stamp", "text": "BRED BY HAND", "x": 0.5, "y": 0.6, "tone": "red", "angle": -8, "size": 110, "at": 4.6, "sfx": "thud", "sting": "turn"},
       source("SOURCE: MODERN FARMER; WIKIPEDIA", at=2.0)],
      transition="cut", camera={"keys": [{"t": 0, "zoom": 1.0, "focus": [0.5, 0.5]}, {"t": 4.4, "zoom": 1.03, "focus": [0.5, 0.5]},
                                         {"t": 4.8, "zoom": 1.1, "focus": [0.5, 0.58]}]})
gag("barn_low", "Chest day.\nEvery day.\nSince 1929.", rot=4)

# =================================================================== 3. Down to 30,000
chapter_card(3, "Down to 30,000", "forest_wide", "tension", key="E", scale="minor")
scene("Meanwhile, out in the woods, the wild turkey was vanishing. By the nineteen-thirties it was gone from at least twenty states.",
      staged("forest_wide",
             front=[person("forest_wide", "biologist", 0.6, 1.0, [["idle", 0], ["sad", 4.4]], walk=[(0, 2.6, 0.4), (2.4, 0.6, 1.0)])],
             top=[dtxt("gone from *20+* states", 0.5, 0.14, 74, at=4.6, font="serif_i"),
                  source("SOURCE: HISTORY.COM", at=5.0)]),
      transition="cut", camera={"zoom": [1.0, 1.06], "focus": [0.5, 0.5]})
cue("none", gain=0.0)
scene("By some estimates, only about *thirty thousand* were left.",
      talk("forest_wide", [["serious", 0]], x=0.5),
      transition="cut", lead=0.9, pad=0.6, camera={"zoom": [1.0, 1.05], "focus": [0.5, 0.35]})
cue("tension", key="E", scale="minor")
scene("The first fix seemed obvious: raise turkeys on farms and set them free. It failed. The pen-raised birds acted like farm birds, and predators, hunters, disease and weather took them fast.",
      staged("forest_ground",
             front=[person("forest_ground", "biologist", -1.2, 2.6, [["give", 0.4], ["shrug", 6.0]])],
             top=[sprite("farm_turkey", 0.66, 0.6, 0.16, enter="fade", at=1.6),
                  mark("cross", 5.0, box=[0.58, 0.48, 0.74, 0.72], color="#d9534f"),
                  hand("farm birds don't make it", 0.62, 0.15, 74, at=5.4, color="#f2d06a"),
                  source("SOURCE: THE NATURE CONSERVANCY", at=6.0)]),
      transition="cut")
scene("What worked came in two parts. In nineteen thirty-seven, the Pittman-Robertson Act put a tax on hunting guns and ammunition, and the money paid for wildlife restoration.",
      [board_bg(),
       clip("U.S. Congress, 1937", "Federal Aid in Wildlife Restoration Act", 0.32, 0.4, 0.34, 0.6, rot=-2, stamp="1937"),
       doc("HOW IT PAID", "A tax on hunting guns and ammunition\n-> money for wildlife restoration.", 0.72, 0.46, 0.32, 4.4, rot=3),
       mark("underline", 8.0, box=[0.6, 0.53, 0.86, 0.53]),
       source("SOURCE: HISTORY.COM", at=1.0)],
      transition="paper", transition_frames=14, camera={"keys": [{"t": 0, "zoom": 1.0, "focus": [0.5, 0.5]}, {"t": 8, "zoom": 1.06, "focus": [0.6, 0.5]}]})
scene("And in the nineteen-fifties, biologists found the trick: catch *wild* turkeys with nets fired by rockets or cannons, and move them into empty forests.",
      staged("forest_wide",
             front=[person("forest_wide", "biologist", -0.4, 1.4, [["point", 0.6], ["cheer", 5.6]]),
                    ved("forest_wide", 1.6, 0.4, [["explain", 0], ["point", 3.0]])],
             top=[lower("Trap and transfer", "1950s onward: wild birds moved to empty forests", at=1.0, until=6.0),
                  hand("wild birds, not farm birds", 0.5, 0.14, 74, at=4.4, color="#f2d06a")]),
      transition="cut", camera={"zoom": [1.0, 1.05], "focus": [0.5, 0.5]})
cue("wonder", key="D", scale="dorian", gain=1.1)
scene("It worked. From about thirty thousand... to around *seven million* wild turkeys across North America.",
      [board_bg(),
       sticky("30,000", 0.25, 0.4, 0.3, rot=-4, w=0.24),
       mark("cross", 1.6, box=[0.15, 0.3, 0.35, 0.5], color="#d9534f"),
       {"type": "bignum", "to": 7000000, "from": 30000, "count_dur": 2.6, "indian": False, "label": "wild turkeys today",
        "x": 0.66, "y": 0.45, "size": 100, "tone": "gold", "at": 2.4, "sting": "reveal"},
       source("SOURCE: THE NATURE CONSERVANCY", at=3.0)],
      transition="paper", transition_frames=14,
      camera={"keys": [{"t": 0, "zoom": 1.0, "focus": [0.5, 0.5]}, {"t": 5.0, "zoom": 1.08, "focus": [0.6, 0.48]}]})
scene("Today they roost in trees again, and fly at fifty-five miles an hour. One of the biggest comebacks in American conservation.",
      [plate("forest_roost", pan=[0, -0.02, 0.06]),
       dtxt("back in the trees", 0.5, 0.86, 64, at=1.2, font="serif_i"),
       source("SOURCE: U.S. NATIONAL PARK SERVICE", at=2.0)],
      transition="cut", leak=[0.4, 2.4, 0.45], camera={"zoom": [1.0, 1.06], "focus": [0.4, 0.4]})
gag("forest_ground", "Population: 30,000.\nThen: 7 million.\nComeback of the century.", rot=3)

# =================================================================== 4. Franklin's bird
chapter_card(4, "Franklin's bird", "desk_wide", "doc", key="A", scale="minor")
scene("And one myth. You may have heard Benjamin Franklin wanted the turkey as America's national bird. He didn't. Not officially.",
      staged("desk_wide",
             front=[person("desk_wide", "franklin", -1.5, 1.0, [["idle", 0], ["shrug", 5.4]])],
             top=[lower("Benjamin Franklin", "Passy, near Paris, 1784", at=1.6, until=6.6)]),
      look="archival", sfx="projector", transition="cut", camera={"zoom": [1.0, 1.06], "focus": [0.5, 0.5]})
scene("In a private letter to his daughter in seventeen eighty-four, he mocked the bald eagle, and praised the turkey instead.",
      [dict(plate("desk_close"), blur_keys=[[0, 0], [3.0, 14]]),
       {"type": "shape", "shape": "rect", "x": 0.5, "y": 0.5, "w": 1.0, "h": 1.0, "color": "#07090b", "opacity": 0.5, "enter": "fade", "at": 3.0},
       dtxt("“...a much more respectable Bird... though a little vain & silly, a Bird of Courage.”",
            0.5, 0.42, 54, at=3.2, font="serif_i", max_w=0.74, enter_dur=1.4),
       dtxt("BENJAMIN FRANKLIN, LETTER TO HIS DAUGHTER, 1784", 0.5, 0.64, 26, at=4.4, font="cond", color="accent", max_w=0.8)],
      bg={"type": "solid", "colors": ["#0b0d10"]}, transition="dip", transition_frames=12, min_dur=8.0, pad=0.8)
scene("It was a joke between family, never a proposal. The eagle was already on the Great Seal.",
      talk("desk_wide", [["smirk", 0], ["explain", 2.4]], x=0.27,
           top=[sticky("Franklin: team turkey.\nOfficially: no.", 0.7, 0.4, 1.0, rot=4, w=0.3),
                source("SOURCE: THE FRANKLIN INSTITUTE", at=1.4)]),
      transition="cut")

# =================================================================== 5. Two turkeys
chapter_card(5, "Two turkeys", "cafe_table", "wonder", key="D", scale="dorian")
scene("So this Thanksgiving, there were really two turkeys. One we rebuilt for the table, over two thousand years, and mostly in the last hundred.",
      staged("cafe_mid",
             behind=[person("cafe_mid", "seller", 1.6, 2.6, [["idle", 0], ["give", 3.0]])],
             front=[person("cafe_mid", "amina", 1.4, 0.2, [["happy", 0]]),
                    ved("cafe_mid", -0.7, -0.6, [["explain", 0], ["point", 3.4]])],
             top=[sprite("roast_turkey", 0.615, 0.66, 0.12, enter="fade", at=1.0)]),
      transition="cut", camera={"zoom": [1.0, 1.05], "focus": [0.5, 0.5]})
scene("And one we nearly wiped out, then carried back, forest by forest.",
      staged("forest_wide",
             front=[ved("forest_wide", 0.2, 0.6, [["warm", 0], ["welcome", 2.0]])]),
      transition="cut", camera={"zoom": [1.04, 1.0], "focus": [0.5, 0.5]})
scene("Same species. One can't fly. The other hits fifty-five miles an hour.",
      [board_bg(),
       photo("barn_low", 0.28, 0.42, 0.34, 0.2, rot=-3, tone="bw", caption="the farm bird"),
       photo("forest_roost", 0.72, 0.42, 0.34, 2.2, rot=3, caption="the wild bird"),
       hand("can't fly", 0.28, 0.8, 76, at=1.0, color="#f6efe2"),
       hand("55 mph", 0.72, 0.8, 80, at=3.0, color="#f2d06a")],
      transition="cut", min_dur=5.0)
scene("We built one turkey. We *saved* the other.",
      [dict(plate("cafe_table"), blur=16, opacity=0.5),
       {"type": "shape", "shape": "rect", "x": 0.5, "y": 0.5, "w": 1.0, "h": 1.0, "color": "#07090b", "opacity": 0.55, "enter": "none"},
       dtxt("We built one turkey.", 0.5, 0.42, 84, at=0.2, font="serif"),
       dtxt("We *saved* the other.", 0.5, 0.56, 84, at=1.6, font="serif_i")],
      bg={"type": "solid", "colors": ["#0b0d10"]}, transition="dip", transition_frames=12, letterbox=0.11, min_dur=4.8, pad=1.2)
scene("If that changed how you see your Thanksgiving plate, subscribe. Every week, one big idea, made simple.",
      staged("cafe_mid",
             behind=[person("cafe_mid", "seller", 1.6, 2.6, [["wave", 0]])],
             front=[person("cafe_mid", "amina", 1.4, 0.2, [["wave", 0.4]]),
                    ved("cafe_mid", -0.7, -0.6, [["welcome", 0], ["warm", 2.0]])],
             top=[dtxt("THE EXPLAINER", 0.62, 0.14, 46, at=0.5, font="cond", color="accent"),
                  dtxt("one big idea, every week", 0.62, 0.23, 58, at=1.4, font="serif_i")]),
      transition="cut")

for s in S:
    clean(s["layers"])

SOURCES = [
    "https://www.nps.gov/articles/netn-species-spotlight-wild-turkey.htm",
    "https://www.york.ac.uk/news-and-events/features/turkey-domestication/",
    "https://www.floridamuseum.ufl.edu/science/earliest-use-of-mexican-turkeys-by-ancient-maya/",
    "https://modernfarmer.com/2014/11/turkeys-got-broad-white-breasts/",
    "https://en.wikipedia.org/wiki/Broad_Breasted_White",
    "https://www.avma.org/javma-news/2014-03-15/gaining-weight",
    "https://www.popsci.com/science/why-are-turkeys-so-big/",
    "https://www.history.com/articles/turkeys-great-depression-extinction",
    "https://blog.nature.org/2013/11/26/wild-turkey-restoration-the-greatest-conservation-success-story/",
    "https://www.fi.edu/en/science-and-education/benjamin-franklin/national-bird",
]
job = {
    "id": ID, "kind": "long",
    "title": "Why Can't Your Turkey Fly?",
    "description": ("A wild turkey can fly at 55 mph. The turkey on most Thanksgiving tables can't fly at all, and can't even breed "
                    "without our help. Professor Ved follows the two birds: the first tame turkeys in Mexico more than 2,000 years "
                    "ago, the Maya bones that show turkeys were traded, the late-1920s breeders who chose for size, the Broad Breasted "
                    "White (13 lb in 1929, about 30 lb today), and the wild turkey's crash to about 30,000 and its comeback to "
                    "around 7 million. Plus the truth about Ben Franklin and the turkey.\n\n"
                    "Sources: U.S. National Park Service (wild turkey facts); University of York and the Florida Museum of "
                    "Natural History (domestication, El Mirador, PLoS One 2012); Modern Farmer and Wikipedia (Broad Breasted "
                    "White); AVMA / USDA data and Popular Science (weights); History.com and The Nature Conservancy (restoration); "
                    "The Franklin Institute (Franklin's 1784 letter). Reconstructions are illustrations, not archival footage."),
    "tags": ["turkey", "thanksgiving", "wild turkey", "broad breasted white", "domestication", "animal history",
             "conservation", "benjamin franklin", "explained", "documentary"],
    "chapters": CH,
    "thumbnail": {
        "title": "CAN'T *FLY?*", "title_y": 0.15, "title_size": 190, "glow": "#f2b04a", "glow_x": 0.45, "glow_y": 0.58,
        "blur": 16, "glow_strength": 1.6, "bg_saturation": 1.7, "bg_brightness": 0.9, "tint": ["#2a5bd7", "#f08a24"], "tint_amount": 0.45,
        "bg": [plate("barn_wide")],
        "fg": [sprite("farm_turkey", 0.17, 0.7, 0.24, rot=-6),
               {"type": "character", "id": "ved", "pose": "surprised", "x": 0.47, "y": 1.2, "h": 1.7, "enter": "none",
                "acting": "none", "ground": False, "allow_outside_safe": True, "talk": False},
               sprite("wild_turkey", 0.82, 0.62, 0.3, rot=8)],
    },
    "privacy": "private",
    "speaker": "ved",
    "assets_script": J + "assets.py",
    "scenes": S,
    "music": {"cues": CUES},
    "meta": {
        "format": "deep-dive", "hook": "contradiction",
        "topic": "why farm turkeys can't fly: wild turkeys fly up to 55 mph; domesticated in Mexico 2,000+ years ago (El Mirador bones 300 BC-AD 100, PLoS One 2012); to Europe early 1500s; breeding for size from the late 1920s (Broad Breasted Bronze), Broad Breasted White from the 1960s (99% of US breeding stock); 13 lb (1929) -> 17 lb (1960s) -> ~30 lb; can't mate, artificial insemination; wild turkey down to ~30,000, pen-raised releases failed, Pittman-Robertson 1937, rocket/cannon nets 1950s, ~7 million today; Franklin's 1784 letter myth",
        "idea_source": "this week's best Short (2026-11-26-a, turkeys can't fly? wild ones hit 55 mph, 1,075 views) taken much deeper, two days after Thanksgiving",
        "characters": ["ved", "extra"], "sources": SOURCES,
        "overrides": "documentary cut (doc toolkit), treatment in TREATMENT.md; cold open: wild/farm turkey cut-outs over the new sets (the 11-26 Blender shots were framed for 9:16 and dropped)",
        "humour": {"trend": "dry handwritten sticky notes: 'Named after a country it never lived in', 'Chest day. Every day. Since 1929.', 'Comeback of the century'",
                   "beat": "sticky-note inserts", "scene": [i for i, s in enumerate(S) if s.get("dur") == 2.8 and not s.get("say") and len(s["layers"]) == 2]},
        "claims": [
            {"claim": "wild turkeys run up to 25 mph, fly up to 55 mph, roost in trees", "tag": "PROVEN", "source": SOURCES[0]},
            {"claim": "turkeys first domesticated in south-central Mexico, over 2,000 years ago; to Europe in the early 1500s", "tag": "PROVEN", "source": SOURCES[1]},
            {"claim": "Mexican turkey bones at El Mirador (Guatemala), 300 BC-AD 100, 1,000+ years earlier than thought (PLoS One, Aug 2012)", "tag": "PROVEN", "source": SOURCES[2]},
            {"claim": "breeding for fast growth and big breasts from the late 1920s (Broad Breasted Bronze); White developed/dominant from the 1960s; white pin feathers less visible", "tag": "PROVEN", "source": SOURCES[3]},
            {"claim": "more than 99% of US breeding stock tied to a few strains of Broad Breasted White; cannot mate naturally, hens artificially inseminated; flightless", "tag": "PROVEN", "source": SOURCES[4]},
            {"claim": "average turkey 13.2 lb in 1929, 17 lb in the 1960s, ~30 lb today", "tag": "PROVEN", "source": SOURCES[5]},
            {"claim": "wild turkey gone from at least 20 states by the 1930s, ~30,000 left; Pittman-Robertson Act 1937 taxed guns and ammunition; rocket/cannon nets from the 1950s", "tag": "PROVEN", "source": SOURCES[7]},
            {"claim": "pen-raised releases failed (predators, hunters, disease, weather); trap-and-transfer of wild birds worked; ~7 million today", "tag": "PROVEN", "source": SOURCES[8]},
            {"claim": "Franklin praised the turkey in a 1784 letter to his daughter; never proposed it for the Great Seal", "tag": "PROVEN", "source": SOURCES[9]},
        ],
    },
}
json.dump(job, open(J + "job.json", "w"), indent=1, ensure_ascii=False)
print("doc: scenes", len(S), "chapters", len(CH), "cues", len(CUES), "words", sum(len(s.get("say", "").split()) for s in S))
