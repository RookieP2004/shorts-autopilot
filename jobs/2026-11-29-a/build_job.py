"""2026-11-29-a: "The internet isn't in space. It's under the sea" (myth-bust; Magician Ved on a seaside boardwalk reveals
the trick). Explain mode: scale zoom (ocean -> sea floor -> the cable -> cut open -> the glass core).
Lane: tech and the internet. US tie-in: Cyber Monday (30 Nov 2026) traffic rides the same cables.
Styles mixed: animated Blender shots (moving 3D: a dive to the sea floor onto the cable, a low tracking shot along it with
light pulses and a repeater, a push into a cut cable beside a garden hose), Ved's boardwalk plates (3D set, Magician Ved +
two tourists), a Reelsmith RS-06 Bubbles (cables vs satellites), hud chip + eqbar, stamps, the comic beat.
Facts (verified 2026-11-29):
- ~99% of international internet traffic goes through submarine cables; 500+ commercial cables, ~1.7 million km;
  roughly the width of a garden hose; 150-200 incidents a year, ~80% from human activity (ship anchors, fishing
  trawlers) (ITU / UN Geneva, Feb 2026).
- Light in glass fibre travels at ~200,000 km/s (about 2/3 of c) (High Performance Browser Networking, Grigorik);
  New York-London ~5,600 km -> ~0.028 s one way.
- Fibres: glass strands about as thin as a human hair (125-micron cladding); repeaters boost the light every ~50-100 km
  (Hackaday 2023, Kentik).
Run after the assets exist: python jobs/2026-11-29-a/build_job.py
"""
import json, os, sys
sys.path.insert(0, os.getcwd())
from autopilot.stage import Stage

ID = "2026-11-29-a"
J = f"jobs/{ID}/"
A = J + "assets/"
SH = J + "shots/"
ST = {n: Stage(A + f"plate_{n}.json") for n in ("board_wide", "board_table", "board_low")}
OUT = {"tourist": {"skin": "#e0b48c", "build": "regular", "hat": ["straw", "#f2d27a"],
                   "top": ["#e0702e", "tshirt"], "bottom": ["#2f5a7a", "shorts"], "shoes": "#f6efe2", "bag": "#8a5a3c"},
       "kid": {"skin": "#8d5a3b", "build": "slim", "hat": ["cap", "#2e86c1"],
               "top": ["#7aa83a", "tshirt"], "bottom": ["#3a3530", "shorts"], "shoes": "#d9534f"}}


def plate(name, blur=0, **k):
    return {"type": "image", "path": A + f"plate_{name}.png", "x": 0.5, "y": 0.5, "w": 1.0, "enter": "none", "blur": blur, **k}


def sprite(name, x, y, w, **k):
    return {"type": "image", "path": A + name + ".png", "x": x, "y": y, "w": w, "enter": k.pop("enter", "none"), **k}


def shot(script, dur, samples=16, res=0.45):
    return {"dur": dur, "type": "blender", "script": SH + script, "x": 0.5, "y": 0.5, "w": 1.0, "h": 1.0, "enter": "none",
            "fps": 15, "res": res, "samples": samples}


def txt(t, y, size=92, **k):
    return {"type": "text", "text": t, "font": "display", "x": 0.5, "y": y, "size": size, "max_w": 0.88,
            "stroke": "#0b0f12", "stroke_width": 7, **k}


def hud(label, text, tone, at=0.4, y=0.13):
    return {"type": "hud", "label": label, "text": text, "x": 0.5, "y": y, "at": at, "enter": "pop", "sfx": "click", "sfx_gain": 0.5, "tone": tone}


def ved(set_, wx, wy, acting, walk=None, hops=None, **k):
    st = ST[set_]
    p = st.place(wx, wy, "ved")
    L = {"type": "character", "id": "ved", "pose": acting[0][0], "x": p["x"], "y": p["y"], "h": p["h"], "enter": "none",
         "acting": acting, "allow_outside_safe": True}
    if walk:
        L["keys"] = st.walk(walk, p, "ved")
    if hops:
        L["hops"] = hops
    L.update(k)
    return L


def person(set_, who, wx, wy, acting, walk=None, **k):
    st = ST[set_]
    p = st.place(wx, wy, "extra")
    L = {"type": "character", "id": "extra", "pose": acting[0][0], "x": p["x"], "y": p["y"], "h": p["h"],
         "enter": "none", "acting": acting, "talk": False, "rig_args": {"outfit": OUT[who]}, "allow_outside_safe": True}
    if walk:
        L["keys"] = st.walk(walk, p, "extra")
    L.update(k)
    return L


def close_ved(acting, **k):
    return {"type": "character", "id": "ved", "pose": acting[0][0], "x": 0.5, "y": 0.8, "h": 1.06, "enter": "none",
            "acting": acting, "ground": False, "allow_outside_safe": True, **k}


MAGIC = {"wear": "blazer"}
BG6 = J + "out/shots/s03_l00/0050.png"
if not os.path.exists(BG6):
    BG6 = A + "plate_board_low.png"
S = []
# 0. hook (moving 3D): dive from open water onto the cable on the sea floor; the myth on screen at frame 0
S.append({"say": "The internet isn't in space. It's on the *ocean floor*.",
          "layers": [shot("a_dive.py", 4.4),
                     txt("MYTH: IT'S *SATELLITES*", 0.15, 104, enter="none")]})
# 1. boardwalk wide: Magician Ved at his table, two tourists watching
S.append({"say": "Watch. I send this card to London. No satellite.",
          "transition": "slide_left", "caption_y": 0.72,
          "camera": {"keys": [{"t": 0, "zoom": 1.0, "focus": [0.5, 0.5]}, {"t": 3.0, "zoom": 1.07, "focus": [0.52, 0.5]}]},
          "layers": [plate("board_wide"),
                     person("board_wide", "tourist", -1.5, 1.2, [["idle", 0], ["surprised", 2.0]]),
                     person("board_wide", "kid", 1.7, 0.6, [["idle", 0], ["point", 1.6]]),
                     ved("board_wide", 0.2, 2.9, [["welcome", 0], ["explain", 1.1], ["point", 2.2]], rig_args=MAGIC)]})
# 2. RS-06 bubbles: cables vs satellites
S.append({"say": "About *ninety-nine percent* of data between continents runs through cables.",
          "transition": "zoom", "caption_y": 0.8, "pad": 0.3,
          "layers": [plate("board_low", blur=14, keys=[{"t": 0, "scale": 1.1}, {"t": 4.5, "scale": 1.18}]),
                     {"type": "look", "look": "RS-06", "x": 0.5, "y": 0.42, "w": 0.92, "h": 0.62, "at": 0.0, "sfx_gain": 0.5,
                      "props": {"title": "BETWEEN CONTINENTS", "items": [["CABLES", 99, "#6fc3c0"], ["SPACE", 1, "#b98ce0"]],
                                "focus": 0, "suffix": "%", "backdrop": "dim"}}]})
# 3. moving 3D: along the sea floor, pulses race past, a repeater
S.append({"say": "Over *five hundred* cables, lying on the sea floor.",
          "transition": "cut", "sfx": "whoosh", "caption_y": 0.74,
          "layers": [shot("b_cable.py", 3.8), hud("total length", "1.7 MILLION KM", "blue", at=0.9)]})
# 4. moving 3D: scale zoom into a cut cable beside a garden hose
S.append({"say": "Each one? About as thick as a *garden hose*.",
          "transition": "cut", "sfx": "whoosh", "caption_y": 0.78,
          "layers": [shot("c_xsec.py", 4.2),
                     txt("CABLE", 0.2, 84, enter="pop", at=0.2, until=2.3, x=0.36),
                     txt("*HOSE*", 0.2, 84, enter="pop", at=0.5, until=2.3, x=0.74)]})
# 5. table close: Ved with the card, the glass threads
S.append({"say": "Inside: glass threads thin as a hair, carrying *light*.",
          "transition": "cut", "caption_y": 0.72, "pad": 0.3,
          "camera": {"keys": [{"t": 0, "zoom": 1.0, "focus": [0.5, 0.5]}, {"t": 3.4, "zoom": 1.08, "focus": [0.5, 0.5]}]},
          "layers": [{"type": "image", "path": J + "out/shots/s04_l00/0040.png", "x": 0.5, "y": 0.5, "w": 1.0, "enter": "none",
                      "blur": 3, "keys": [{"t": 0, "scale": 1.05}, {"t": 3.8, "scale": 1.15}]},
                     {"type": "character", "id": "ved", "pose": "explain", "x": 0.7, "y": 0.84, "h": 0.84, "enter": "none",
                      "acting": [["explain", 0], ["point", 1.6]], "ground": False, "allow_outside_safe": True,
                      "keys": [{"t": 0, "x": 1.25}, {"t": 0.7, "x": 0.7, "walk": True}]},
                     hud("what's inside", "GLASS + LIGHT", "blue", at=0.5, y=0.12)]})
# 6. the speed: eqbar over the blurred sea floor
S.append({"say": "New York to London? About *three hundredths* of a second.",
          "transition": "cut", "sfx": "whoosh", "caption_y": 0.74, "pad": 0.2,
          "layers": [{"type": "image", "path": BG6, "x": 0.5, "y": 0.5, "w": 1.0, "enter": "none",
                      "blur": 10, "keys": [{"t": 0, "scale": 1.15}, {"t": 4.2, "scale": 1.25}]},
                     hud("NEW YORK -> LONDON", "5,600 KM", "blue", at=0.1, y=0.13),
                     {"type": "eqbar", "x": 0.5, "y": 0.22, "at": 0.4, "tone": "gold",
                      "keys": [[0.0, "5,600 km ÷ 200,000 km/s"], [1.6, "= *0.028* seconds"]]}]})
# 7. comic beat: side-eye cut-away
S.append({"dur": 1.6, "transition": "cut", "captions": False,
          "layers": [plate("board_table", blur=10, keys=[{"t": 0, "scale": 1.2}]),
                     dict(close_ved([["side_eye", 0]]), acting="none")],
          "beat": {"kind": "side_eye", "at": 0.1, "dur": 1.45, "who": "ved",
                   "text": "in this town everyone blames satellites. *except me*", "text_y": 0.2, "sfx": "scratch"}})
# 8. low angle: the real danger
S.append({"say": "Biggest danger? Not sharks. Ship *anchors* and fishing nets.",
          "transition": "cut", "sfx": "whoosh", "caption_y": 0.72,
          "camera": {"keys": [{"t": 0, "zoom": 1.1, "focus": [0.42, 0.5]}, {"t": 3.4, "zoom": 1.1, "focus": [0.58, 0.5]}]},
          "layers": [plate("board_low", keys=[{"t": 0, "scale": 1.0}, {"t": 3.6, "scale": 1.05}]),
                     ved("board_low", 0.6, 2.6, [["serious", 0], ["shrug", 1.4]]),
                     {"type": "stamp", "text": "~80% ANCHORS + NETS", "tone": "red", "angle": -7, "size": 64, "x": 0.5,
                      "y": 0.18, "at": 1.6, "sfx": "thud"}]})
# 9. payoff, wide: the trick revealed
S.append({"say": "So the trick? No magic. Just *light in a hose*.",
          "transition": "cut", "caption_y": 0.72, "pad": 0.5,
          "camera": {"keys": [{"t": 0, "zoom": 1.08, "focus": [0.5, 0.5]}, {"t": 4.0, "zoom": 1.0, "focus": [0.5, 0.5]}]},
          "layers": [plate("board_wide"),
                     person("board_wide", "tourist", -1.5, 1.2, [["happy", 0], ["cheer", 1.8]], hops=[[1.9, 0.08, 0.4]]),
                     person("board_wide", "kid", 1.7, 0.6, [["cheer", 0]]),
                     ved("board_wide", 0.2, 2.9, [["explain", 0], ["smirk", 1.9]], rig_args=MAGIC),
                     {"type": "stamp", "text": "MYTH BUSTED", "tone": "green", "angle": -6, "size": 80, "x": 0.5, "y": 0.2,
                      "at": 1.9, "sfx": "thud"}]})

SRC = ["https://www.ungeneva.org/en/news-media/news/2026/02/115416/invisible-highways-vast-network-undersea-cables-powering-our",
       "https://hpbn.co/primer-on-latency-and-bandwidth/",
       "https://hackaday.com/2023/08/08/under-the-sea-optical-repeaters-for-submarine-cables",
       "https://subtelforum.com/new-submarine-cable-rules-take-effect-nov-26/"]
job = {"id": ID, "title": "The internet isn't in space. It's under the sea 🌊",
       "description": "When your video loads from another continent, it almost certainly didn't come from a satellite. "
                      "About 99% of international internet traffic runs through submarine cables: more than 500 of them, "
                      "about 1.7 million km in total, each roughly as thick as a garden hose. Inside, glass fibres about as "
                      "thin as a hair carry pulses of light at around 200,000 km/s, so New York to London (~5,600 km) takes "
                      "about 0.028 seconds; repeaters on the sea floor boost the light along the way. The biggest danger "
                      "isn't sharks: about 80% of the 150-200 cable faults a year come from human activity like ship "
                      "anchors and fishing trawlers. Every Cyber Monday click from another continent rides these cables too.\n\n"
                      "Sources: ITU / UN Geneva, \"Invisible highways\" (2026); Ilya Grigorik, High Performance Browser "
                      "Networking (latency primer); Hackaday, \"Under the sea: optical repeaters for submarine cables\" (2023).",
       "tags": ["undersea cables", "submarine cable", "how the internet works", "internet", "fiber optics",
                "satellites", "myth busted", "science", "explained"],
       "hashtags": ["#internet", "#technology"],
       "instagram": {"hashtags": ["#technology", "#internet", "#fiberoptic", "#techfacts", "#explained"]},
       "meta": {"format": "myth-bust",
                "topic": "the internet runs under the sea, not through space: ~99% of intercontinental traffic via submarine "
                         "cables (500+, ~1.7 million km, garden-hose thick); glass fibres thin as a hair carry light at "
                         "~200,000 km/s (NY-London ~5,600 km = ~0.028 s); repeaters; ~80% of 150-200 faults/yr from anchors "
                         "and fishing, not sharks",
                "hook": "myth-bust",
                "idea_source": "viral-shaped + believed myth (most people picture satellites) + trending (FCC cable rules, "
                               "cable sabotage stories, Cyber Monday 30 Nov); lane tech and the internet (ideas.md: 'How does "
                               "a message cross the ocean in 0.1 s?')",
                "lane": "tech and the internet", "role": "magician", "explain": "scale zoom",
                "role_visual": "Magician Ved (blazer) at his street-magic table on a seaside boardwalk: round table with a red "
                               "cloth and gold trim, a top hat, a deck and a fanned spread of cards; two tourists watch the "
                               "trick and cheer at the reveal",
                "styles": ["blender-3d", "boardwalk", "RS-06", "hud", "eqbar", "stamp", "comic"],
                "characters": ["ved", "extra"],
                "sources": SRC,
                "humour": {"trend": "the rising US TikTok format 'In this town everybody ___ except me' (Virlo, week of "
                                    "23-29 Nov 2026), bent into a dry card", "beat": "side_eye", "scene": 7},
                "claims": [
                    {"claim": "~99% of international internet traffic goes through submarine cables", "tag": "PROVEN", "source": SRC[0]},
                    {"claim": "over 500 commercial cables, ~1.7 million km, roughly the width of a garden hose", "tag": "PROVEN", "source": SRC[0]},
                    {"claim": "light in fibre ~200,000 km/s; NY-London ~5,600 km -> ~0.028 s one way", "tag": "PROVEN", "source": SRC[1]},
                    {"claim": "glass fibres about as thin as a hair; repeaters boost the light along the way", "tag": "PROVEN", "source": SRC[2]},
                    {"claim": "150-200 incidents a year, ~80% from human activity (ship anchors, fishing trawlers)", "tag": "PROVEN", "source": SRC[0]}]},
       "thumbnail": {"title": "NOT *SPACE*", "title_y": 0.2, "title_size": 170, "max_w": 0.95, "blur": 14,
                     "glow": "#7fe9ff", "glow_x": 0.5, "glow_y": 0.5, "glow_strength": 1.2, "bg_saturation": 1.3,
                     "tint": ["#0f3b5a", "#2a8fb0"], "tint_amount": 0.22,
                     "bg": [{"type": "image", "path": J + "out/shots/s00_l00/0060.png", "x": 0.5, "y": 0.5, "w": 1.0,
                             "enter": "none"}],
                     "fg": [sprite("xsec", 0.28, 0.6, 0.48),
                            {"type": "character", "id": "ved", "pose": "surprised", "x": 0.64, "y": 0.95, "h": 0.95, "enter": "none",
                             "acting": "none", "talk": False, "ground": False, "allow_outside_safe": True}]},
       "privacy": "public", "speaker": "ved", "assets_script": J + "assets.py", "scenes": S}
json.dump(job, open(J + "job.json", "w"), indent=1, ensure_ascii=False)
print("scenes", len(S))
