"""2026-12-08-a: "To run on sunlight, you'd need a tennis court of skin" (build-it: the solar-powered human).
Lane: bio-engineering what-ifs. Ved's role: museum curator (a gallery with spotlit plinths, exhibit labels, a blazer).
Explain mode: countdown list (3 reasons it fails, counted down to the biggest), then the animal that cheats.
Styles: scene3d gallery + scene3d tennis court + scene3d shoreline, RS-05 Blueprint, RS-07 Chalk, hud, stamp, tag, comic.
Facts (verified 2026-12-08):
- If a typical adult woman's skin photosynthesised like a leaf, it would meet ~1% of her daily energy; she'd need about a
  tennis court's worth of skin (Lindsay Turnbull, Oxford plant ecologist, in Live Science).
- Chloroplasts depend on hundreds of proteins encoded in the plant cell's own genome; "you'd have to put those genes in the
  host's genome" (Chris Howe, in National Geographic). "At that point, the person's a tree." (Christina Agapakis, same).
- Elysia chlorotica eats the alga Vaucheria litorea, stores millions of its plastids in its gut lining and can then live on
  photosynthesis for six to eight months without eating; > 2 inches long (Rutgers).
Run: python jobs/2026-12-08-a/build_job.py
"""
import json, os, sys
sys.path.insert(0, os.getcwd())
ID = "2026-12-08-a"
J = f"jobs/{ID}/"
SRC = ["https://www.livescience.com/what-if-humans-had-green-skin-photosynthesis.html",
       "https://www.nationalgeographic.com/science/article/will-we-ever-photosynthesise-like-plants",
       "https://www.rutgers.edu/news/solar-powered-sea-slugs-shed-light-search-perpetual-green-energy"]


def txt(t, y, size=100, **k):
    return {"type": "text", "text": t, "font": "display", "x": 0.5, "y": y, "size": size, "max_w": 0.88,
            "stroke": "#1a1410", "stroke_width": 7, **k}


def tag(t, y=0.2, at=0.3, x=0.08, **k):
    return {"type": "tag", "text": t, "x": x, "y": y, "at": at, "size": 60, **k}


def ved(acting, x=0.5, y=0.97, h=0.55, wear=None, **k):
    d = {"type": "character", "id": "ved", "pose": acting[0][0], "x": x, "y": y, "h": h, "enter": "none",
         "acting": acting, "allow_outside_safe": True, **k}
    if wear:
        d["rig_args"] = {"wear": wear}
    return d


def close_ved(acting, wear=None, **k):
    return ved(acting, x=0.5, y=0.8, h=1.06, ground=False, wear=wear, **k)


GREEN = "#3f9a4a"


def gallery(cam, extra=None):
    """Museum gallery: warm walls, a dark floor, three spotlit plinths (leaf, green statue, sea slug), light pools."""
    objs = [{"shape": "plane", "w": 40, "d": 40, "color": "#5b4a3e", "pos": [0, 0, 0]},
            {"shape": "box", "size": [24, 7, 0.3], "pos": [0, 3.5, 7], "color": "#e9dcc4"},       # back wall
            {"shape": "box", "size": [0.3, 7, 20], "pos": [-8, 3.5, 0], "color": "#dccdb2"},      # left wall
            {"shape": "box", "size": [0.3, 7, 20], "pos": [8, 3.5, 0], "color": "#dccdb2"},       # right wall
            {"shape": "box", "size": [24, 0.25, 0.4], "pos": [0, 0.12, 6.8], "color": "#8a5a34"},  # skirting
            {"shape": "box", "size": [16, 0.12, 0.2], "pos": [0, 2.2, 6.8], "color": "#b07a44"}]   # picture rail
    for x in (-3.2, 0, 3.2):
        objs += [{"shape": "cylinder", "r": 1.0, "h": 0.03, "pos": [x, 0.02, 3.5], "color": "#f6e7b8"},  # light pool
                 {"shape": "box", "size": [1.1, 1.1, 1.1], "pos": [x, 0.55, 3.5], "color": "#f6f1e6"},  # plinth
                 {"shape": "box", "size": [0.9, 0.35, 0.05], "pos": [x, 0.8, 2.93], "color": "#2a2420"},  # label
                 {"shape": "cone", "r": 0.35, "h": 0.5, "pos": [x, 5.4, 3.5], "rot": [180, 0, 0], "color": "#2a2420"}]
    # exhibit 1: a giant leaf; exhibit 2: a green human statue; exhibit 3: the sea slug
    objs += [{"shape": "box", "size": [0.9, 0.05, 0.55], "pos": [-3.2, 1.6, 3.5], "rot": [0, 30, 70], "color": GREEN,
              "spin": [0, 12, 0]},
             {"shape": "cylinder", "r": 0.03, "h": 0.5, "pos": [-3.2, 1.25, 3.5], "color": "#6b4a2e"},
             {"shape": "person", "pos": [0, 1.1, 3.5], "rot": [0, 180, 0], "color": GREEN, "legs": "#2f7a3a",
              "skin": "#5fb35a", "action": "idle"},
             {"shape": "sphere", "r": 0.3, "pos": [3.2, 1.3, 3.5], "scale": [2.2, 0.6, 1.0], "color": "#4fae4a",
              "spin": [0, 15, 0]},
             {"shape": "sphere", "r": 0.08, "pos": [3.75, 1.45, 3.5], "color": "#2f7a3a"}]
    return {"type": "scene3d", "enter": "none", "sky": ["#3a2f28", "#5b4a3e"],
            "fog": {"color": "#3a2f28", "near": 14, "far": 40, "max": 0.4}, "light": [0.3, -0.75, 0.6], "camera": cam,
            "objects": objs + (extra or [])}


def court(cam, skin=True):
    """A tennis court seen from the stands; a tiny green person in the middle; green skin panels slide in to cover it."""
    objs = [{"shape": "plane", "w": 34, "d": 80, "color": "#7fb069", "pos": [-23.5, 0, 0]},
            {"shape": "plane", "w": 34, "d": 80, "color": "#7fb069", "pos": [23.5, 0, 0]},
            {"shape": "plane", "w": 13, "d": 27, "color": "#7fb069", "pos": [0, 0, -26.5]},
            {"shape": "plane", "w": 13, "d": 27, "color": "#7fb069", "pos": [0, 0, 26.5]},
            {"shape": "plane", "w": 13, "d": 26, "color": "#3d6fa8", "pos": [0, 0.0, 0]}]
    for x in (-5.485, -4.115, 4.115, 5.485):
        objs.append({"shape": "box", "size": [0.08, 0.02, 23.77], "pos": [x, 0.07, 0], "color": "#ffffff"})
    for z in (-11.885, -6.4, 6.4, 11.885):
        w = 10.97 if abs(z) > 10 else 8.23
        objs.append({"shape": "box", "size": [w, 0.02, 0.08], "pos": [0, 0.07, z], "color": "#ffffff"})
    objs += [{"shape": "box", "size": [0.08, 0.02, 12.8], "pos": [0, 0.07, 0], "color": "#ffffff"},
             {"shape": "box", "size": [12.8, 0.9, 0.05], "pos": [0, 0.45, 0], "color": "#1f2a3d"},
             {"shape": "person", "pos": [1.5, 0, -2], "rot": [0, 200, 0], "color": GREEN, "legs": "#2f7a3a",
              "skin": "#5fb35a", "action": "wave"}]
    for i in range(10):
        objs.append({"shape": "tree", "pos": [-16 + i * 3.6, 0, 18 + (i % 2) * 2], "seed": i})
    if skin:   # green "skin" panels fly in and tile the whole court
        k = 0
        for zi, z in enumerate((-9, -3, 3, 9)):
            for xi, x in enumerate((-2.75, 2.75)):
                objs.append({"shape": "box", "size": [5.4, 0.04, 5.9], "pos": [x * 4, 6 + k, z], "color": "#4fae4a",
                             "move": {"to": [x, 0.12, z], "dur": 0.7, "at": 0.25 + 0.17 * k}})
                k += 1
    return {"type": "scene3d", "enter": "none", "sky": ["#8fc7ea", "#d9ecf5"],
            "fog": {"color": "#d9ecf5", "near": 30, "far": 90, "max": 0.5}, "light": [0.3, -0.7, 0.65], "camera": cam,
            "objects": objs}


def shore(cam, extra=None):
    """Low tide on a rocky shore: sand, shallow pools, rocks, brown algae, and a bright green leaf-shaped sea slug."""
    objs = [{"shape": "plane", "w": 60, "d": 30, "color": "#d8c08f", "pos": [0, 0, -8]},
            {"shape": "plane", "w": 60, "d": 30, "color": "#3d8fb0", "pos": [0, 0.0, 22]},
            {"shape": "cylinder", "r": 2.2, "h": 0.03, "pos": [0.5, 0.05, 1.5], "color": "#5aa6c4"}]
    for i, (x, z, r) in enumerate([(-2.5, 2.5, 0.7), (2.8, 3.0, 0.9), (-1.2, 5, 0.5), (3.5, 0.2, 0.4), (-3.8, 0, 0.6)]):
        objs.append({"shape": "sphere", "r": r, "pos": [x, r * 0.4, z], "scale": [1.3, 0.7, 1.0], "color": "#7a7068"})
    for i in range(7):   # algae strands
        objs.append({"shape": "cylinder", "r": 0.03, "h": 0.5, "pos": [-0.6 + i * 0.22, 0.25, 2.4],
                     "rot": [0, 0, (i - 3) * 9], "color": "#8a7a2e"})
    objs += [{"shape": "sphere", "r": 0.22, "pos": [0.3, 0.14, 1.4], "scale": [2.4, 0.5, 1.2], "color": "#4fd05a",
              "move": {"to": [0.0, 0.14, 1.9], "dur": 3.0, "at": 0}},
             {"shape": "sphere", "r": 0.06, "pos": [0.82, 0.22, 1.4], "color": "#2f7a3a",
              "move": {"to": [0.52, 0.22, 1.9], "dur": 3.0, "at": 0}}]
    return {"type": "scene3d", "enter": "none", "sky": ["#9fd0ea", "#e6f2f5"],
            "fog": {"color": "#e6f2f5", "near": 18, "far": 60, "max": 0.5}, "light": [0.3, -0.7, 0.65], "camera": cam,
            "objects": objs + (extra or [])}


S = []
# 0. hook at frame 0: the green statue on its plinth, Ved the curator beside it
S.append({"say": "To run on sunlight, you'd need a tennis court of skin.", "lead": 0.1, "caption_y": 0.74,
          "caption": "To run on sunlight, you'd need a *tennis court* of skin.",
          "layers": [gallery({"pos": [1.6, 1.9, -1.2], "target": [0, 1.5, 3.5], "fov": 46,
                              "move": {"to": [0.9, 1.7, 0.2], "dur": 3.4}}),
                     ved([["explain", 0], ["point", 1.6]], x=0.74, y=0.76, h=0.46, wear="blazer"),
                     txt("A TENNIS COURT *OF SKIN*", 0.16, 104, enter="none")]})
# 1. welcome to the exhibit (wide)
S.append({"say": "Welcome to the solar human exhibit.", "caption_y": 0.74, "transition": "whip",
          "layers": [gallery({"pos": [-4.5, 2.6, -6.5], "target": [0, 1.4, 3.5], "fov": 56,
                              "move": {"to": [-2.5, 2.4, -5.0], "dur": 2.4}}),
                     ved([["welcome", 0]], x=0.32, y=0.78, h=0.36),
                     tag("EXHIBIT: THE SOLAR HUMAN", y=0.16, at=0.0)]})
# 2. countdown promise
S.append({"say": "Three reasons it fails.", "min_dur": 2.1, "caption_y": 0.74, "transition": "cut",
          "layers": [gallery({"pos": [0, 1.6, -3.5], "target": [0, 1.3, 3.5], "fov": 50, "orbit": 8}),
                     txt("*3* REASONS IT FAILS", 0.16, 110, enter="pop", at=0.0, sfx="pop")]})
# 3. reason 3: chloroplasts (blueprint)
S.append({"say": "Three: your cells can't run chloroplasts, a plant's solar panels.",
          "caption": "Three: your cells can't run *chloroplasts*, a plant's solar panels.",
          "transition": "push", "caption_y": 0.8, "pad": 0.2,
          "layers": [gallery({"pos": [-3.2, 1.7, 1.6], "target": [-3.2, 1.5, 3.5], "fov": 44,
                              "move": {"to": [-3.0, 1.65, 2.2], "dur": 3.0}}),
                     {"type": "look", "look": "RS-05", "x": 0.5, "y": 0.4, "w": 0.94, "h": 0.62, "at": 0.0,
                      "props": {"title": "REASON 3: THE SOLAR PANEL", "sheet": "EXHIBIT 1",
                                "parts": [{"label": "CHLOROPLAST", "shape": "circle", "note": "turns light into sugar"},
                                          {"label": "PLANT GENES", "shape": "gear", "note": "keep it running"},
                                          {"label": "YOUR CELL", "shape": "box", "note": "has neither"}],
                                "backdrop": "dim"}}]})
# 4. the genes
S.append({"say": "They need plant genes to keep working. You don't have those.",
          "caption": "They need *plant genes* to keep working. You don't have those.",
          "transition": "whip", "caption_y": 0.74,
          "layers": [gallery({"pos": [-1.0, 1.9, -0.8], "target": [-3.2, 1.3, 3.5], "fov": 44,
                              "move": {"to": [-1.8, 1.8, -0.2], "dur": 3.0}}),
                     {"type": "optcard", "label": "plant cell", "text": "PLANT GENES", "tone": "green", "x": 0.28,
                      "y": 0.18, "w": 0.4, "at": 0.3, "verdict": "tick", "verdict_at": 0.9, "sfx": "pop"},
                     {"type": "optcard", "label": "your cell", "text": "PLANT GENES", "tone": "red", "x": 0.72,
                      "y": 0.18, "w": 0.4, "at": 1.3, "verdict": "cross", "verdict_at": 1.9, "sfx": "pop"}]})
# 5. reason 2: 1% (hud on the statue)
S.append({"say": "Two: green skin would make about one percent of your energy.",
          "caption": "Two: green skin would make about *one percent* of your energy.",
          "transition": "whip", "caption_y": 0.74,
          "layers": [gallery({"pos": [0.6, 1.4, -0.6], "target": [0, 1.7, 3.5], "fov": 46, "dolly": [1.0, 0.88]}),
                     {"type": "hud", "label": "OF YOUR DAILY ENERGY", "to": 1, "suffix": "%", "x": 0.5, "y": 0.15,
                      "at": 0.2, "count_dur": 0.9, "enter": "pop", "sfx": "click", "sfx_gain": 0.5, "tone": "green",
                      "indian": False, "sub": "ROUGH ESTIMATE, OXFORD ECOLOGIST"},
                     tag("THEORY: ESTIMATE", y=0.29, at=0.6)]})
# 6. reason 1: the maths (chalk)
S.append({"say": "One: to get all of it, you'd need a hundred times more skin.",
          "caption": "One: to get all of it, you'd need *100x* more skin.",
          "transition": "push", "caption_y": 0.8, "pad": 0.2,
          "layers": [gallery({"pos": [2.5, 2.2, -2.5], "target": [0, 1.4, 3.5], "fov": 50, "orbit": -10}),
                     {"type": "look", "look": "RS-07", "x": 0.5, "y": 0.4, "w": 0.94, "h": 0.62, "at": 0.0,
                      "props": {"title": "REASON 1: SURFACE", "lines": ["your skin: ~2 m2 -> ~1%",
                                                                         "@y:100% -> ~100x the skin"],
                                "answer": "~ A TENNIS COURT", "backdrop": "dim"}}]})
# 7. the tennis court
S.append({"say": "About a tennis court.", "min_dur": 2.4, "caption": "About a *tennis court*.",
          "transition": "zoomblur", "caption_y": 0.74,
          "layers": [court({"pos": [0, 9, -20], "target": [0, 0, 0], "fov": 50,
                            "move": {"to": [0, 24, -15], "dur": 2.4}}),
                     tag("THEORY: ESTIMATE", y=0.16, at=0.3, sfx="whoosh")]})
# 8. comic beat: the curator
S.append({"say": "", "dur": 0.1, "captions": False, "transition": "cut",
          "layers": [gallery({"pos": [0, 1.8, -1.6], "target": [0, 1.5, 3.5], "fov": 48,
                              "move": {"to": [0, 1.8, -2.4], "dur": 1.6}}),
                     close_ved([["serious", 0]])],
          "beat": {"kind": "deadpan", "at": 0.05, "text": "please do not water the exhibit", "text_y": 0.22}})
# 9. but one animal cheats
S.append({"say": "But one animal cheats.", "min_dur": 1.6, "caption": "But one animal *cheats*.",
          "transition": "whip", "caption_y": 0.74,
          "layers": [gallery({"pos": [4.6, 1.7, 0.6], "target": [3.2, 1.3, 3.5], "fov": 46,
                              "move": {"to": [4.0, 1.6, 1.4], "dur": 2.0}}),
                     ved([["point", 0]], x=0.26, y=0.8, h=0.44)]})
# 10. the sea slug on the shore
S.append({"say": "This sea slug eats algae and keeps their chloroplasts.",
          "caption": "This sea slug eats algae and *keeps* their chloroplasts.",
          "transition": "zoomblur", "caption_y": 0.74,
          "layers": [shore({"pos": [1.6, 1.3, -1.2], "target": [0.2, 0.1, 1.8], "fov": 44,
                            "move": {"to": [0.9, 0.8, -0.2], "dur": 3.2}}),
                     tag("PROVEN: ELYSIA CHLOROTICA", y=0.16, at=0.3)]})
# 11. months without food
S.append({"say": "Then it can skip meals for months.", "min_dur": 2.3, "caption": "Then it can skip meals for *months*.",
          "transition": "cut", "caption_y": 0.74,
          "layers": [shore({"pos": [-2.5, 2.5, -2.5], "target": [0.2, 0.1, 1.8], "fov": 50, "orbit": 12}),
                     {"type": "hud", "label": "MONTHS WITHOUT EATING", "to": 8, "suffix": "", "x": 0.5, "y": 0.15,
                      "at": 0.0, "count_dur": 1.0, "enter": "pop", "sfx": "click", "sfx_gain": 0.5, "tone": "green",
                      "indian": False, "sub": "UP TO, ON STOLEN SUNLIGHT (RUTGERS)"}]})
# 12. payoff part 1
S.append({"say": "So yes, you could run on sunlight.", "caption": "So yes, you *could* run on sunlight.",
          "transition": "whip", "caption_y": 0.74,
          "layers": [court({"pos": [0, 30, -6], "target": [0, 0, 0], "fov": 55, "orbit": 10}),
                     tag("SPECULATION", y=0.16, at=0.1)]})
# 13. payoff part 2 (loops back to the exhibit)
S.append({"say": "You'd just have to be a tree.", "min_dur": 2.2, "caption": "You'd just have to be a *tree*.",
          "caption_y": 0.78, "transition": "whip",
          "layers": [gallery({"pos": [-3.2, 1.8, -2.0], "target": [-3.2, 1.5, 3.5], "fov": 50,
                              "move": {"to": [-3.2, 1.8, -3.0], "dur": 2.6}}),
                     close_ved([["smirk", 0], ["explain", 0.8]]),
                     {"type": "stamp", "text": "BE A TREE", "tone": "green", "angle": -6, "size": 96, "x": 0.5,
                      "y": 0.16, "at": 0.7, "sfx": "thud"}]})

KINDS = [([1.0, 1.09], [0.5, 0.5], [0.5, 0.5]), ([1.08, 1.0], [0.5, 0.5], [0.5, 0.5]),
         ([1.05, 1.05], [0.46, 0.5], [0.54, 0.5]), ([1.05, 1.05], [0.5, 0.46], [0.5, 0.54])]
for _i, _sc in enumerate(S):
    if "camera" not in _sc:
        z, f0, f1 = KINDS[_i % 4]
        z1 = z[1] + (0.04 if z[0] == z[1] else 0)
        _sc["camera"] = {"keys": [{"t": 0, "zoom": z[0], "focus": f0}, {"t": 5.0, "zoom": z1, "focus": f1}]}

DESC = ("Could a human run on sunlight like a plant? An Oxford plant ecologist estimates that if an adult's skin "
        "photosynthesised like a leaf it would cover only about 1% of a day's energy, and you'd need roughly a tennis court "
        "of skin for the rest. Worse, chloroplasts depend on plant genes your cells don't have. But one animal cheats: the "
        "sea slug Elysia chlorotica eats algae, keeps their chloroplasts in its gut and can then live on sunlight for months."
        "\n\nSources: Live Science (what if humans had photosynthetic skin?); National Geographic (will we ever "
        "photosynthesise like plants?); Rutgers (solar-powered sea slugs).")
job = {"id": ID, "title": "To run on sunlight, you'd need a tennis court of skin ☀️", "description": DESC,
       "tags": ["photosynthesis", "could humans photosynthesize", "solar powered human", "sea slug", "Elysia chlorotica",
                "chloroplast", "biology", "what if", "explained", "science"],
       "hashtags": ["#biology", "#photosynthesis"],
       "instagram": {"hashtags": ["#science", "#photosynthesis", "#seaslug", "#biologyfacts", "#explained"]},
       "meta": {"format": "build-it", "topic": "could humans photosynthesise: countdown of 3 reasons it fails (chloroplasts "
                "need plant genes; green skin ~1% of daily energy; you'd need ~100x the skin, about a tennis court); twist: "
                "the sea slug Elysia chlorotica keeps algae chloroplasts and lives on sunlight for up to 6-8 months; payoff "
                "'you'd have to be a tree'",
                "hook": "countdown", "idea_source": "ideas.md wide-spread backlog (photosynthesis, tennis court of skin); "
                "viral-shaped (famous 'why can't we eat sunlight' question made easy) + unique (sea slug twist)",
                "lane": "bio-engineering what-ifs", "role": "museum curator", "explain": "countdown list",
                "role_visual": "Ved in a blazer in a museum gallery with spotlit plinths and exhibit labels (leaf, green "
                               "statue, sea slug)",
                "styles": ["scene3d gallery", "scene3d tennis court", "scene3d shoreline", "RS-05", "RS-07", "hud",
                           "optcard", "stamp", "tag", "comic"],
                "characters": ["ved"], "sources": SRC,
                "overrides": "one-off: Ved speaks at 1.22x (job voice speed) to meet the 2.6 words/s bar",
                "humour": {"trend": "timeless dry curator card ('please do not water the exhibit'); no rising US meme "
                                    "fit (Jupiter Incident, Huss Huss are off-topic)", "beat": "deadpan", "scene": 8},
                "claims": [{"claim": "chloroplasts depend on proteins from plant genes that human cells lack", "tag": "PROVEN",
                            "source": SRC[1]},
                           {"claim": "photosynthetic skin would give ~1% of an adult's daily energy", "tag": "THEORY",
                            "source": SRC[0]},
                           {"claim": "you'd need about a tennis court of skin", "tag": "THEORY", "source": SRC[0]},
                           {"claim": "Elysia chlorotica keeps algae chloroplasts and can live on photosynthesis 6-8 months",
                            "tag": "PROVEN", "source": SRC[2]},
                           {"claim": "a fully solar human would have to be tree-like", "tag": "SPECULATION",
                            "source": SRC[1]}]},
       "thumbnail": {"title": "SOLAR *HUMAN?*", "title_y": 0.16, "title_size": 150, "max_w": 0.95, "blur": 3,
                     "glow": "#7dff9a", "glow_x": 0.5, "glow_y": 0.6, "glow_strength": 1.0, "bg_saturation": 1.2,
                     "tint": ["#3a2f28", "#3f9a4a"], "tint_amount": 0.3,
                     "bg": [gallery({"pos": [0, 1.6, -3.5], "target": [0, 1.3, 3.5], "fov": 50})],
                     "fg": [dict(ved([["surprised", 0]], x=0.5, y=0.95, h=0.95, ground=False), acting="none", talk=False)]},
       "privacy": "public", "speaker": "ved", "voice": {"speed": 1.22}, "style_override": {"scene_pad": 0.0, "scene_lead": 0.0},
       "scenes": S}
json.dump(job, open(J + "job.json", "w"), indent=1, ensure_ascii=False)
print("scenes", len(S))
