"""2026-12-27-a: "Your fridge doesn't make cold. It's a heater." (big-question; diner-cook Ved settles a kitchen
argument). Lane: everyday mechanisms. Explain mode: debate (cook Sam opens the fridge to cool the hot kitchen; waitress
Dee says that makes it hotter; Ved settles it by looking inside the machine).
Built from the November reference builds jobs/2026-11-29-a / 2026-11-30-a (assets.py + build_job.py) and the 12-26-a
builder helpers: dressed Blender sets (the BLUE PLATE back kitchen: wide / fridge / open / low / prep plates; the
cutaway stage: wide / back plates), Blender cut-outs (a wall thermometer, a small fridge), townspeople (cook Sam,
waitress Dee), Ved in the set.
Styles mixed: animated Blender shots (moving 3D: a push into the fridge as its doors swing open; a glide along the
icy evaporator as blue refrigerant drops race and puff into gas; a rise along the glowing condenser on the back; a
pull back from the open fridge as the thermometer climbs), plates with Ved and the townspeople, whole-scene treatments
(woodcut on the debate, blueprint on the cutaway), RS-09 Word Beat, hud chips, a stamp, the comic beat.
Facts (verified 2026-12-27):
- A fridge moves heat from inside to outside; that's why the back feels warm. The refrigerant evaporates in the
  evaporator (cooling the food space), the compressor squeezes it and makes it hot, the condenser on the back releases
  the heat and the gas turns back to liquid; the expansion tube sprays it back into the evaporator (Danfoss, "How a
  refrigerator works").
- R-600a (isobutane), mainly used in household fridges and freezers, boils at -11.7 C (10.9 F) (Refrigerant HQ fact
  sheet; ORNL/DOE work on R600a domestic fridges).
- An open fridge does not cool the kitchen: it moves the room's heat around in a circle and its motor adds its own heat,
  so the room ends up warmer (University of Illinois Physics Van, "Open Refrigerator").
Run after the assets exist: python jobs/2026-12-27-a/build_job.py
"""
import json, os, sys
sys.path.insert(0, os.getcwd())
from autopilot.stage import Stage

ID = "2026-12-27-a"
J = f"jobs/{ID}/"
A = J + "assets/"
SH = J + "shots/"
PL = ("kit_wide", "kit_fridge", "kit_open", "kit_low", "kit_prep", "cut_wide", "cut_back")
ST = {n: Stage(A + f"plate_{n}.json") for n in PL if os.path.exists(A + f"plate_{n}.json")}
OUT = {"sam": {"skin": "#e3b48e", "build": "round", "hair": ["#7a4a2a", "short"], "hat": ["cap", "#f4f1ea"],
               "top": ["#f4f1ea", "shirt"], "bottom": ["#3a4a5a", "trousers"], "shoes": "#3a2a20", "apron": "#2f6a8a"},
       "dee": {"skin": "#a86b46", "build": "slim", "hair": ["#1d1612", "bun"],
               "top": ["#e2313b", "shirt"], "bottom": ["#34383f", "trousers"], "shoes": "#2b2b30", "apron": "#f4f1ea"}}
CAP = {"wear": "cap"}


def plate(name, blur=0, **k):
    return {"type": "image", "path": A + f"plate_{name}.png", "x": 0.5, "y": 0.5, "w": 1.0, "enter": "none", "blur": blur, **k}


def shot(script, dur, samples=10, res=0.42):
    return {"dur": dur, "type": "blender", "script": SH + script, "x": 0.5, "y": 0.5, "w": 1.0, "h": 1.0, "enter": "none",
            "fps": 15, "res": res, "samples": samples}


def txt(t, y, size=92, **k):
    return {"type": "text", "text": t, "font": "display", "x": 0.5, "y": y, "size": size, "max_w": 0.88,
            "stroke": "#0b0f12", "stroke_width": 7, **k}


def hud(label, tone, at=0.4, y=0.21, **k):
    return {"type": "hud", "label": label, "x": 0.5, "y": y, "at": at, "enter": "pop", "sfx": "click",
            "sfx_gain": 0.5, "tone": tone, "indian": False, **k}


def stamp(t, tone, at=0.8, y=0.2, size=80):
    return {"type": "stamp", "text": t, "tone": tone, "angle": -6, "size": size, "x": 0.5, "y": y, "at": at, "sfx": "thud"}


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


def person(set_, who, wx, wy, acting, walk=None, hops=None, **k):
    st = ST[set_]
    p = st.place(wx, wy, "extra")
    L = {"type": "character", "id": "extra", "pose": acting[0][0], "x": p["x"], "y": p["y"], "h": p["h"],
         "enter": "none", "acting": acting, "talk": False, "rig_args": {"outfit": OUT[who]}, "allow_outside_safe": True}
    if walk:
        L["keys"] = st.walk(walk, p, "extra")
    if hops:
        L["hops"] = hops
    L.update(k)
    return L


def close_ved(acting, **k):
    return {"type": "character", "id": "ved", "pose": acting[0][0], "x": 0.5, "y": 0.8, "h": 1.06, "enter": "none",
            "acting": acting, "ground": False, "allow_outside_safe": True, **k}


def cam(z0, z1, f0=(0.5, 0.5), f1=(0.5, 0.5), t=2.6):
    """A clear camera move that never stops (lessons 12-08/12-10); always zooming in (lesson 12-18)."""
    d = max(0.13, z1 - z0)
    z1 = z0 + d
    f2 = [f1[0] + (f1[0] - f0[0]) * 0.5, f1[1] + (f1[1] - f0[1]) * 0.5]
    return {"keys": [{"t": 0, "zoom": z0, "focus": list(f0)}, {"t": t, "zoom": round(z1, 3), "focus": list(f1)},
                     {"t": t * 2, "zoom": round(z1 + d * 0.5, 3), "focus": f2, "ease": "linear"}]}


P = dict(pad=0.1, lead=0.05)
S = []
# 0. hook (moving 3D): push into the fridge as both doors swing open
S.append({**P, "say": "Your fridge doesn't make *cold*. It's a *heater*.", "caption_y": 0.8, "min_dur": 3.0,
          "layers": [shot("a_hook.py", 4.6), txt("NOT COLD. *HEAT.*", 0.17, 120, enter="none")]})
# 1. wide: hot kitchen; cook Sam at the fridge, waitress Dee by the line; Ved (cook, cap) walks in
S.append({**P, "say": "It's ninety degrees back here, so Sam *opens* the fridge.", "transition": "auto", "sfx": "whoosh",
          "caption_y": 0.8, "camera": cam(1.0, 1.13, (0.55, 0.56), (0.55, 0.55), t=1.8),
          "layers": [plate("kit_wide"),
                     person("kit_wide", "sam", 1.5, 1.0, [["explain", 0], ["point", 1.2]]),
                     person("kit_wide", "dee", -0.9, 0.6, [["idle", 0], ["surprised", 1.4]]),
                     ved("kit_wide", 0.2, -1.5, [["welcome", 0], ["point", 1.4]],
                         walk=[[0.0, -2.0, -2.0], [1.2, 0.2, -1.5]], look_at=0.7, rig_args=CAP),
                     hud("the back kitchen", "red", at=0.4, y=0.21, text="90 DEGREES")]})
# 2. open fridge: Sam cools off in the doorway
S.append({**P, "say": "Cool the whole kitchen, *right*?", "transition": "auto", "caption_y": 0.8,
          "camera": cam(1.0, 1.13, (0.5, 0.55), (0.52, 0.52), t=1.4),
          "layers": [plate("kit_open"),
                     person("kit_open", "sam", 1.5, 1.1, [["happy", 0], ["cheer", 0.6]], hops=[[0.7, 0.04]])]})
# 3. woodcut, low: Dee shakes her head
S.append({**P, "say": "But Dee says that makes it *warmer*.", "treat": "woodcut", "transition": "morph", "sfx": "whoosh",
          "caption_y": 0.8, "camera": cam(1.0, 1.13, (0.5, 0.55), (0.48, 0.52), t=1.4),
          "layers": [plate("kit_low"),
                     person("kit_low", "dee", 0.2, -0.6, [["shrug", 0], ["point", 0.8]]),
                     hud("the debate", "blue", at=0.3, y=0.22, text="SAM vs DEE")]})
# 4. close-up: Ved settles it
S.append({**P, "say": "Let's settle it. Look *inside*.", "transition": "morph", "sfx": "whoosh", "caption_y": 0.8,
          "camera": cam(1.04, 1.17, (0.5, 0.5), (0.5, 0.47), t=1.4),
          "layers": [plate("kit_fridge", blur=10, keys=[{"t": 0, "scale": 1.08}, {"t": 2.5, "scale": 1.16}]),
                     dict(close_ved([["serious", 0], ["point", 0.8]]), x=0.62, y=0.98, h=1.04, look_at=0.2)]})
# 5. moving 3D: blue refrigerant races along the evaporator and puffs into gas
S.append({**P, "say": "Inside the walls, a cold liquid is *boiling*", "transition": "zoomblur", "sfx": "whoosh", "caption_y": 0.8,
          "min_dur": 2.6, "layers": [shot("b_loop.py", 4.6),
                                     hud("the evaporator", "blue", at=0.4, y=0.21, text="INSIDE")]})
# 6. blueprint cutaway: Ved's back view at the cut-open fridge
S.append({**P, "say": "Yes, at *eleven* degrees Fahrenheit.", "treat": "blueprint", "transition": "morph", "sfx": "whoosh",
          "caption_y": 0.8, "camera": cam(1.0, 1.13, (0.5, 0.52), (0.46, 0.5), t=1.4),
          "layers": [plate("cut_wide"),
                     dict(close_ved([["think", 0], ["point", 0.7]]), x=0.72, y=0.99, h=0.86, view="back"),
                     hud("R-600a boils at", "gold", at=0.3, y=0.22, text="11 F / -12 C")]})
# 7. cutaway, push to the shelves: boiling soaks up the food's heat
S.append({**P, "say": "Boiling soaks up heat from your food, like *sweat* on skin.", "transition": "auto", "caption_y": 0.8,
          "camera": cam(1.05, 1.2, (0.42, 0.52), (0.42, 0.5), t=1.6),
          "layers": [plate("cut_wide"),
                     {"type": "image", "path": A + "therm.png", "x": 0.78, "y": 0.36, "w": 0.16, "at": 0.3, "enter": "pop",
                      "sfx": "pop", "keys": [{"t": 0, "rot": -6}, {"t": 2.0, "rot": 4}]},
                     hud("heat goes", "red", at=0.5, y=0.21, text="INTO THE COIL")]})
# 8. moving 3D: up the glowing condenser on the back
S.append({**P, "say": "A pump squeezes and *heats* it, and the back coils", "transition": "zoomblur", "sfx": "whoosh", "sfx_gain": 0.5,
          "caption_y": 0.82, "min_dur": 2.6, "layers": [shot("c_coils.py", 4.6),
                                                       hud("compressor + condenser", "red", at=0.4, y=0.21, text="HOT", sfx_gain=0.2)]})
# 9. cutaway back plate: the heat goes out
S.append({**P, "say": "dump that heat into your *kitchen*.", "transition": "auto", "caption_y": 0.8,
          "camera": cam(1.0, 1.13, (0.5, 0.5), (0.5, 0.5), t=1.4),
          "layers": [plate("cut_back"),
                     dict(close_ved([["explain", 0], ["point", 0.6]]), x=0.62, y=0.99, h=1.0, look_at=0.0, angle="low", angle_amount=0.12),
                     hud("out the back", "red", at=0.3, y=0.21, text="HEAT OUT", sfx_gain=0.2)]})
# 10. RS-09 Word Beat: it moves heat
S.append({**P, "say": "It doesn't make cold. It *moves* heat.", "transition": "morph", "sfx": "whoosh", "caption_y": 0.8,
          "pad": 0.12,
          "layers": [{"type": "look", "look": "RS-09", "x": 0.5, "y": 0.5, "w": 1.0, "h": 1.0, "at": 0.0,
                      "sfx_gain": 0.3, "keys": [{"t": 0, "scale": 1.0, "rot": -1.5}, {"t": 3.0, "scale": 1.12, "rot": 1.5}],
                      "props": {"words": ["MAKE", "COLD?", "NO.", "MOVES", "HEAT"], "key": "HEAT", "palette": "house"}}]})
# 11. open fridge: Ved walks to the open doors (profile walk)
S.append({**P, "say": "So with the door open,", "transition": "morph", "sfx": "whoosh", "caption_y": 0.8,
          "camera": cam(1.0, 1.13, (0.5, 0.55), (0.55, 0.53), t=1.4),
          "layers": [plate("kit_open"),
                     ved("kit_open", 1.2, 0.6, [["explain", 0], ["point", 0.9]],
                         walk=[[0.0, 0.2, 0.2], [1.1, 1.2, 0.6]], look_at=0.8)]})
# 12. moving 3D: pull back from the open fridge; the thermometer climbs
S.append({**P, "say": "it moves the kitchen's heat right back into the *kitchen*.", "transition": "auto",
          "caption_y": 0.82, "min_dur": 2.7, "layers": [shot("d_open.py", 4.6),
                                                       hud("going up", "red", at=1.2, y=0.21, text="HOTTER", sfx_gain=0.2)]})
# 13. comic beat: deadpan close-up
S.append({"dur": 1.0, "captions": False, "transition": "auto",
          "layers": [plate("kit_fridge", blur=9, keys=[{"t": 0, "scale": 1.12}, {"t": 1.8, "scale": 1.25}]),
                     dict(close_ved([["deadpan", 0]]), acting="none", y=0.98, rig_args=CAP)],
          "beat": {"kind": "deadpan", "at": 0.1, "dur": 0.9, "who": "ved",
                   "text": "open fridge cooling the kitchen: you'll get it in *2027*", "text_y": 0.2,
                   "sfx": "scratch"}})
# 14. prep: Dee cheers by the thermometer; Ved points
S.append({**P, "say": "Plus the motor's own heat. So Dee *wins*.", "transition": "auto", "caption_y": 0.8,
          "camera": cam(1.0, 1.13, (0.5, 0.55), (0.48, 0.53), t=1.4),
          "layers": [plate("kit_prep"),
                     person("kit_prep", "dee", -1.4, 0.0, [["happy", 0], ["cheer", 0.7]], hops=[[0.8, 0.05]]),
                     ved("kit_prep", -0.7, 0.2, [["explain", 0], ["point", 0.6]], look_at=0.2),
                     stamp("DEE WINS", "green", at=0.9, y=0.2, size=80)]})
# 15. payoff, wide: Sam shuts the fridge, Ved smirks (loops to the hook)
S.append({**P, "say": "Close the door. Your fridge is a *heater*.", "transition": "auto", "caption_y": 0.8,
          "min_dur": 2.0, "pad": 0.12, "camera": cam(1.0, 1.13, (0.55, 0.55), (0.55, 0.55), t=1.4),
          "layers": [plate("kit_wide"),
                     person("kit_wide", "sam", 1.5, 1.0, [["sad", 0], ["shrug", 1.0]]),
                     person("kit_wide", "dee", -0.9, 0.6, [["cheer", 0], ["wave", 1.0]]),
                     ved("kit_wide", 0.2, -1.3, [["warm", 0], ["smirk", 0.9]], look_at=0.6, rig_args=CAP)]})

SRC = ["https://www.danfoss.com/en/about-danfoss/our-businesses/cooling/the-fridge-how-it-works",
       "https://refrigeranthq.com/r-600a-isobutane-refrigerant-fact-info-sheet/",
       "https://van.physics.illinois.edu/ask/listing/1790",
       "https://www.energy.gov/node/4830883"]
job = {"id": ID, "title": "Your fridge doesn't make cold. It's a heater 🧊",
       "description": "A fridge doesn't make cold: it moves heat. Inside the walls a refrigerant (in many home "
                      "fridges, isobutane, which boils at about 11 F / -12 C) evaporates and soaks up the heat from "
                      "your food. A compressor squeezes the gas until it's hot, and the coils on the back release that "
                      "heat into your kitchen. That's why the back of a fridge feels warm. So leaving the door open to "
                      "cool a hot kitchen backfires: the fridge just moves the room's heat in a circle, and its motor "
                      "adds heat of its own, so the room gets warmer.\n\n"
                      "Sources: Danfoss, 'How a refrigerator works'; Refrigerant HQ, R-600a fact sheet; University of "
                      "Illinois Physics Van, 'Open Refrigerator'; US DOE / ORNL, isobutane domestic refrigerators.\n"
                      "All art is our own original illustration; the diner is fictional.",
       "tags": ["how a fridge works", "refrigerator", "physics", "thermodynamics", "science explained",
                "everyday science", "refrigerant", "kitchen hacks", "explained", "heat pump"],
       "hashtags": ["#science", "#physics"],
       "instagram": {"hashtags": ["#science", "#physics", "#howthingswork", "#thermodynamics", "#explained"]},
       "meta": {"format": "big-question",
                "topic": "how a fridge works and why an open fridge heats the kitchen: a refrigerant (R-600a, boils "
                         "~11 F / -12 C) evaporates inside and soaks up the food's heat; the compressor squeezes it hot; "
                         "the back coils release the heat into the room; it moves heat, it doesn't make cold; with "
                         "the door open it moves kitchen heat back into the kitchen plus the motor's own heat, so the "
                         "room warms; payoff 'close the door, your fridge is a heater'",
                "hook": "contradiction",
                "idea_source": "viral-shaped (an everyday machine with a counter-intuitive truth: 'your fridge is a "
                               "heater') + unique angle (the open-door debate settled with the evidence) + timely (the "
                               "fridge stuffed with Christmas leftovers); runner-up in ideas.md since 2026-12-12; lane "
                               "everyday mechanisms",
                "lane": "everyday mechanisms", "role": "diner cook",
                "explain": "debate (cook Sam: an open fridge cools the kitchen; waitress Dee: it makes it hotter; Ved settles it inside the machine)",
                "role_visual": "Ved works the BLUE PLATE diner's back kitchen in a white cap (in 3 scenes), walks in "
                               "on his crew's argument at the steel fridge and settles it",
                "styles": ["blender-3d", "diner-plates", "cutaway-plates", "treat:woodcut", "treat:blueprint", "RS-09",
                           "hud", "stamp", "props", "comic"],
                "characters": ["ved", "extra"],
                "overrides": "Ved speaks at 1.3x (job voice speed) to meet the 2.6 words/s bar; the house teal/amber grade switched on (contrast 0.96) so Ved's white shirt doesn't clip in close-ups; music at 0.11 (house 0.14) so every line stays clear through the mix",
                "sources": SRC,
                "humour": {"trend": "the '2027 bird' meme (Dec 2026: an image you'll 'get' in 2027; the joke is the "
                                    "endless wait), redrawn as our own text card: the kitchen cooling down from the "
                                    "open fridge, 'you'll get it in 2027'", "beat": "deadpan", "scene": 13},
                "claims": [
                    {"claim": "a fridge moves heat from inside to outside; the back feels warm", "tag": "PROVEN", "source": SRC[0]},
                    {"claim": "evaporator cools, compressor makes it hot, condenser on the back releases heat", "tag": "PROVEN", "source": SRC[0]},
                    {"claim": "R-600a, used in household fridges, boils at -11.7 C (10.9 F)", "tag": "PROVEN", "source": SRC[1]},
                    {"claim": "an open fridge warms the room (moves heat in a circle + motor heat)", "tag": "PROVEN", "source": SRC[2]},
                    {"claim": "the diner, the cutaway fridge and its glowing drops are illustrations", "tag": "ILLUSTRATIVE", "source": ""}]},
       "thumbnail": {"title": "IT'S A *HEATER*", "title_y": 0.2, "title_size": 150, "max_w": 0.95, "blur": 4,
                     "glow": "#ffb070", "glow_x": 0.5, "glow_y": 0.55, "glow_strength": 1.0, "bg_saturation": 1.2,
                     "tint": ["#123a6a", "#ff7a30"], "tint_amount": 0.18,
                     "bg": [{"type": "image", "path": A + "plate_kit_open.png", "x": 0.5, "y": 0.5, "w": 1.15, "enter": "none"}],
                     "fg": [{"type": "character", "id": "ved", "pose": "surprised", "x": 0.66, "y": 0.95, "h": 0.95, "enter": "none",
                             "acting": "none", "talk": False, "ground": False, "allow_outside_safe": True},
                            {"type": "image", "path": A + "minifridge.png", "x": 0.28, "y": 0.6, "w": 0.46, "enter": "none"}]},
       "style_override": {"grade": {"enabled": True, "strength": 0.12, "contrast": 0.96}},
       "music": {"volume": 0.11}, "privacy": "public", "speaker": "ved", "voice": {"speed": 1.3}, "assets_script": J + "assets.py", "scenes": S}
json.dump(job, open(J + "job.json", "w"), indent=1, ensure_ascii=False)
print("scenes", len(S), "words", sum(len(s.get("say", "").split()) for s in S))
for i, s in enumerate(S):
    for L in s["layers"]:
        if L.get("type") == "character" and L.get("ground", True) is not False:
            print(i, L["id"], (L.get("rig_args", {}).get("outfit") or {}).get("top", [""])[0], round(L["x"], 3), round(L["y"], 3), round(L["h"], 3))
