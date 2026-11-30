"""2026-11-30-a: "How do you hold your breath for 29 minutes?" (big-question with a countdown, played as a mission
countdown; Mission-control Ved runs DIVE CONTROL beside a bright indoor training pool). Lane: human upgrades (the body's
built-in diving upgrades, plus the one that's a cheat). Medical rule: explains how the body works, never tells anyone
to try it.
Styles mixed: animated Blender shots (moving 3D: a crane over the pool to the floating diver and the 29:03 scoreboard;
a skim over the water to his face; inside a body tunnel, the spleen squeezes out red blood cells), Ved at the DIVE
CONTROL desk (headset) and on the pool deck with townspeople, the Reelsmith RS-05 Blueprint (blood shift), hud chips
that tick, a countdown tracker, honesty/source tags, stamps, the comic beat.
Facts (verified 2026-11-30):
- Vitomir Maricic (Croatia) held his breath underwater for 29 min 3 s on 14 June 2025, a Guinness World Record
  ("longest time breath held voluntarily underwater"), after breathing pure oxygen (Guinness allows up to 30 min of
  100% oxygen first); previous record Budimir Sobat 24:37 (2021).
- Diving reflex: chilling and wetting the face while holding the breath slows the human heart 10-25%; blood vessels in
  the limbs, skin and gut constrict and blood shifts to the head and torso; the spleen contracts and releases extra red
  blood cells (Wikipedia, Diving reflex; NCBI StatPearls).
- Bajau "sea nomads": spleens ~50% larger than neighbouring Saluan people, linked to gene PDE10A (Ilardo et al., Cell 2018;
  UC Berkeley news).
- Without pure oxygen (AIDA static apnea), the men's record is 11 min 35 s (Stephane Mifsud, 2009).
Run after the assets exist: python jobs/2026-11-30-a/build_job.py
"""
import json, os, sys
sys.path.insert(0, os.getcwd())
from autopilot.stage import Stage

ID = "2026-11-30-a"
J = f"jobs/{ID}/"
A = J + "assets/"
SH = J + "shots/"
ST = {n: Stage(A + f"plate_{n}.json") for n in ("pw_wide", "pw_desk", "pw_low")}
OUT = {"guard": {"skin": "#8a5a3c", "build": "regular", "hat": ["cap", "#ff5c78"],
                 "top": ["#ff5c78", "shirt"], "bottom": ["#2d2f45", "trousers"], "shoes": "#222222"},
       "coach": {"skin": "#e0b48c", "build": "regular", "hat": ["cap", "#3fa9ff"],
                 "top": ["#3fa9ff", "shirt"], "bottom": ["#3a3f55", "trousers"], "shoes": "#222222"}}
HOST = {"wear": "headset"}


def plate(name, blur=0, **k):
    return {"type": "image", "path": A + f"plate_{name}.png", "x": 0.5, "y": 0.5, "w": 1.0, "enter": "none", "blur": blur, **k}


def fg(name, **k):
    return {"type": "image", "path": A + f"fg_{name}.png", "x": 0.5, "y": 0.5, "w": 1.0, "enter": "none", **k}


def shot(script, dur, samples=10, res=0.42):
    return {"dur": dur, "type": "blender", "script": SH + script, "x": 0.5, "y": 0.5, "w": 1.0, "h": 1.0, "enter": "none",
            "fps": 15, "res": res, "samples": samples}


def txt(t, y, size=92, **k):
    return {"type": "text", "text": t, "font": "display", "x": 0.5, "y": y, "size": size, "max_w": 0.88,
            "stroke": "#0b0f12", "stroke_width": 7, **k}


def hud(label, tone, at=0.4, y=0.13, **k):
    return {"type": "hud", "label": label, "x": 0.5, "y": y, "at": at, "enter": "pop", "sfx": "click",
            "sfx_gain": 0.5, "tone": tone, "indian": False, **k}


def tag(t, y=0.21, at=0.6, x=0.5):
    return {"type": "tag", "text": t, "x": x, "y": y, "at": at, "size": 50}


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


def person(set_, who, wx, wy, acting, hops=None, **k):
    st = ST[set_]
    p = st.place(wx, wy, "extra")
    L = {"type": "character", "id": "extra", "pose": acting[0][0], "x": p["x"], "y": p["y"], "h": p["h"],
         "enter": "none", "acting": acting, "talk": False, "rig_args": {"outfit": OUT[who]}, "allow_outside_safe": True}
    if hops:
        L["hops"] = hops
    L.update(k)
    return L


def close_ved(acting, **k):
    return {"type": "character", "id": "ved", "pose": acting[0][0], "x": 0.5, "y": 0.8, "h": 1.06, "enter": "none",
            "acting": acting, "ground": False, "allow_outside_safe": True, **k}


def tracker(done, at=0.2):
    return {"type": "tracker", "n": 3, "done": done, "x": 0.5, "y": 0.22, "at": at, "size": 1.0, "enter": "pop", "sfx": "tick"}


S = []
# 0. hook (moving 3D): crane over the pool to the floating diver; the 29:03 scoreboard; number on screen at frame 0
S.append({"say": "This man held his breath for *twenty-nine* minutes. Here's how.",
          "caption_y": 0.74,
          "layers": [shot("a_hook.py", 4.0),
                     txt("*29* MINUTES", 0.13, 120, enter="none"),
                     tag("ONE BREATH. GUINNESS, 2025", y=0.22, at=0.9, x=0.42)]})
# 1. DIVE CONTROL desk: Ved in a headset in front of the desk calls the countdown
S.append({"say": "Dive Control: countdown is *go*.",
          "transition": "slide_left", "caption_y": 0.8,
          "camera": {"keys": [{"t": 0, "zoom": 1.0, "focus": [0.5, 0.5]}, {"t": 2.6, "zoom": 1.08, "focus": [0.52, 0.48]}]},
          "layers": [plate("pw_desk"),
                     ved("pw_desk", -2.35, -0.6, [["welcome", 0], ["point", 1.2]], rig_args=HOST)]})
# 1b. wide deck: Ved strides in; T-minus three
S.append({"say": "T-minus *three*: the dive reflex.",
          "transition": "cut", "sfx": "whoosh", "caption_y": 0.8,
          "camera": {"keys": [{"t": 0, "zoom": 1.06, "focus": [0.5, 0.5]}, {"t": 2.6, "zoom": 1.0, "focus": [0.5, 0.5]}]},
          "layers": [plate("pw_wide"),
                     person("pw_wide", "guard", -1.6, 0.5, [["idle", 0], ["wave", 1.0]]),
                     ved("pw_wide", -0.6, -3.6, [["explain", 0], ["point", 1.4]], walk=[[0.0, -2.1, -3.0], [1.0, -0.6, -3.6]]),
                     tracker([0.5], at=0.2),
                     txt("T-MINUS *3*", 0.12, 110, enter="pop", at=0.3)]})
# 2. moving 3D: skim over the cold water to the diver's face; heart rate ticks down
S.append({"say": "Cold water on your face slows your heart by up to a *quarter*.",
          "transition": "cut", "sfx": "splash", "caption_y": 0.76,
          "layers": [shot("b_skim.py", 4.0),
                     hud("heart rate", "blue", at=0.3, steps=[[0.3, 72], [1.6, 64], [2.8, 56]], suffix=" BPM"),
                     tag("PROVEN: THE DIVE REFLEX", y=0.23, at=1.2)]})
# 3. RS-05 Blueprint: the blood shift
S.append({"say": "Blood leaves your arms and legs to guard your brain and *heart*.",
          "transition": "cut", "caption_y": 0.8, "pad": 0.3,
          "layers": [plate("pw_wide", blur=16, keys=[{"t": 0, "scale": 1.1}, {"t": 4.0, "scale": 1.16}]),
                     {"type": "look", "look": "RS-05", "x": 0.5, "y": 0.4, "w": 1.0, "h": 0.68, "at": 0.0, "sfx_gain": 0.5,
                      "backdrop": "dim",
                      "props": {"title": "BLOOD SHIFT", "sheet": "DIVE CONTROL / SHEET 3",
                                "parts": [{"label": "FACE", "shape": "circle", "note": "cold water = trigger"},
                                          {"label": "ARMS + LEGS", "shape": "box", "note": "vessels squeeze shut"},
                                          {"label": "BRAIN + HEART", "shape": "gear", "note": "keep the oxygen"}]}}]})
# 4. moving 3D: inside the body, the spleen squeezes out red blood cells
S.append({"say": "T-minus *two*: your spleen squeezes out spare red blood cells.",
          "transition": "zoom", "sfx": "whoosh", "caption_y": 0.78,
          "layers": [shot("c_spleen.py", 4.2),
                     txt("T-MINUS *2*", 0.1, 100, enter="pop", at=0.0),
                     tag("SPLEEN: YOUR SPARE TANK", y=0.2, at=1.6)]})
# 5. pool deck (low): Ved with the coach; the sea-nomad spleen number
S.append({"say": "Sea nomads who dive all day evolved spleens *fifty percent* bigger.",
          "transition": "cut", "caption_y": 0.76,
          "camera": {"keys": [{"t": 0, "zoom": 1.06, "focus": [0.45, 0.5]}, {"t": 4.2, "zoom": 1.12, "focus": [0.55, 0.5]}]},
          "layers": [plate("pw_low"),
                     close_ved([["explain", 0], ["point", 1.8], ["surprised", 3.0]], x=0.7, y=0.99, h=0.72),
                     hud("Bajau spleens", "green", at=0.6, text="+50%"),
                     tag("SOURCE: CELL, 2018", y=0.21, at=1.4)]})
# 6. comic beat: side-eye cut-away at the desk
S.append({"dur": 1.7, "transition": "cut", "captions": False,
          "layers": [plate("pw_desk", blur=8, keys=[{"t": 0, "scale": 1.15}]),
                     dict(close_ved([["side_eye", 0]], rig_args=HOST), acting="none")],
          "beat": {"kind": "side_eye", "at": 0.1, "dur": 1.5, "who": "ved",
                   "text": "your spleen, finally in its *main character* era", "text_y": 0.2, "sfx": "scratch"}})
# 7. DIVE CONTROL: the cheat
S.append({"say": "T-minus *one*: the cheat. He breathed pure oxygen first.",
          "transition": "cut", "sfx": "whoosh", "caption_y": 0.76,
          "camera": {"keys": [{"t": 0, "zoom": 1.1, "focus": [0.5, 0.48]}, {"t": 3.6, "zoom": 1.0, "focus": [0.5, 0.5]}]},
          "layers": [plate("pw_desk"),
                     ved("pw_desk", -2.35, -0.6, [["serious", 0], ["point", 1.6], ["smirk", 2.8]], rig_args=HOST),
                     {"type": "stamp", "text": "THE CHEAT: PURE O2", "tone": "red", "angle": -7, "size": 64, "x": 0.5,
                      "y": 0.16, "at": 1.0, "sfx": "thud"}]})
# 8. wide deck: without oxygen
S.append({"say": "Without it, the record is eleven and a half *minutes*.",
          "transition": "cut", "caption_y": 0.76,
          "camera": {"keys": [{"t": 0, "zoom": 1.0, "focus": [0.5, 0.5]}, {"t": 3.6, "zoom": 1.07, "focus": [0.45, 0.5]}]},
          "layers": [plate("pw_wide"),
                     person("pw_wide", "guard", -1.6, 0.5, [["idle", 0], ["shrug", 1.6]]),
                     ved("pw_wide", -0.6, -3.6, [["explain", 0], ["think", 2.0]], walk=[[0.0, -2.1, -3.0], [1.0, -0.6, -3.6]]),
                     hud("record without oxygen", "blue", at=0.5, text="11:35"),
                     tag("AIDA RECORD, 2009", y=0.21, at=1.2)]})
# 9. payoff: back on the deck, the countdown ends
S.append({"say": "Not a superpower. Three upgrades, *stacked*.",
          "transition": "cut", "caption_y": 0.76, "pad": 0.5, "min_dur": 3.0,
          "camera": {"keys": [{"t": 0, "zoom": 1.08, "focus": [0.5, 0.48]}, {"t": 3.2, "zoom": 1.0, "focus": [0.5, 0.5]}]},
          "layers": [plate("pw_wide"),
                     person("pw_wide", "guard", -1.6, 0.5, [["idle", 0], ["cheer", 1.4]], hops=[[1.5, 0.05, 0.4]]),
                     ved("pw_wide", -0.4, -3.7, [["crossed", 0], ["smirk", 1.6]]),
                     tracker([0.2, 0.5, 0.8], at=0.0),
                     {"type": "stamp", "text": "3 UPGRADES", "tone": "green", "angle": -6, "size": 74, "x": 0.5,
                      "y": 0.12, "at": 1.2, "sfx": "thud"}]})

SRC = ["https://www.guinnessworldrecords.com/news/2025/9/freediver-holds-breath-underwater-for-almost-half-an-hour-to-smash-iconic-record",
       "https://en.wikipedia.org/wiki/Diving_reflex",
       "https://news.berkeley.edu/2018/04/19/enlarged-spleen-key-to-diving-endurance-of-sea-nomads/",
       "https://en.wikipedia.org/wiki/Static_apnea"]
job = {"id": ID, "title": "How do you hold your breath for 29 minutes? 🫁",
       "description": "In June 2025 Croatian freediver Vitomir Maricic held his breath underwater for 29 minutes 3 seconds, "
                      "a Guinness World Record. Three upgrades made it possible. The dive reflex: cold water on the face "
                      "slows the heart by roughly 10-25% and pulls blood from the arms and legs towards the brain and heart. "
                      "The spleen squeeze: the spleen contracts and releases extra red blood cells, a spare oxygen tank. The "
                      "Bajau 'sea nomads', who dive for hours a day, evolved spleens about 50% larger (Cell, 2018). And the "
                      "cheat: breathing pure oxygen before the attempt, which Guinness allows. Without it, the static apnea "
                      "record is 11 minutes 35 seconds. This is an explainer about the body, not a challenge: breath-holding "
                      "can make you black out without warning, so never practise it alone or in water.\n\n"
                      "Sources: Guinness World Records (Sept 2025); Ilardo et al., Cell 2018 (via UC Berkeley); diving reflex "
                      "and static apnea records (Wikipedia, AIDA).",
       "tags": ["breath hold", "freediving", "world record", "dive reflex", "spleen", "human body", "Bajau", "how long can humans hold their breath",
                "science", "explained"],
       "hashtags": ["#freediving", "#science"],
       "instagram": {"hashtags": ["#science", "#freediving", "#humanbody", "#worldrecord", "#explained"]},
       "meta": {"format": "big-question",
                "topic": "how a human holds his breath 29 minutes: Maricic 29:03 (Guinness, June 2025) after pure oxygen; "
                         "dive reflex (cold face water slows heart 10-25%, blood shifts from limbs to brain/heart); spleen "
                         "contracts and releases red blood cells; Bajau spleens ~50% bigger (Cell 2018, PDE10A); no-oxygen "
                         "record 11:35 (Mifsud 2009)",
                "hook": "number-shock",
                "idea_source": "viral-shaped (an 'impossible' 29-minute breath made simple in three steps) + unique angle "
                               "(played as a mission countdown); lane human upgrades; countdown hook (insights' experiment)",
                "lane": "human upgrades", "role": "mission control", "explain": "countdown list",
                "role_visual": "Mission-control Ved in a headset at his own DIVE CONTROL desk beside a training pool: three "
                               "glowing monitors (heart rate, T-MINUS 03, oxygen), a DIVE CONTROL sign, the 29:03 scoreboard, "
                               "and a T-minus 3-2-1 countdown",
                "styles": ["blender-3d", "pool-hall", "body-interior", "RS-05", "hud", "tracker", "tag", "stamp", "comic"],
                "characters": ["ved", "extra"],
                "sources": SRC,
                "humour": {"trend": "'___ era' slang ('main character era'), still common in US TikTok captions; timeless-leaning "
                                    "dry card, since no rising format fit the body topic",
                           "beat": "side_eye", "scene": 7},
                "claims": [
                    {"claim": "Vitomir Maricic held his breath underwater 29 min 3 s (Guinness, 2025) after breathing pure oxygen", "tag": "PROVEN", "source": SRC[0]},
                    {"claim": "cold water on the face slows the heart 10-25% and shifts blood from the limbs to the core", "tag": "PROVEN", "source": SRC[1]},
                    {"claim": "the spleen contracts and releases extra red blood cells", "tag": "PROVEN", "source": SRC[1]},
                    {"claim": "Bajau spleens are about 50% larger than their neighbours'", "tag": "PROVEN", "source": SRC[2]},
                    {"claim": "the no-oxygen static apnea record is 11:35", "tag": "PROVEN", "source": SRC[3]}]},
       "thumbnail": {"title": "29 MIN, *ONE* BREATH", "title_y": 0.2, "title_size": 150, "max_w": 0.95, "blur": 4,
                     "glow": "#7fe6f0", "glow_x": 0.5, "glow_y": 0.5, "glow_strength": 1.1, "bg_saturation": 1.2,
                     "tint": ["#0f3d6e", "#18b4d2"], "tint_amount": 0.2,
                     "bg": [{"type": "image", "path": A + "plate_pw_wide.png", "x": 0.5, "y": 0.5, "w": 1.15, "enter": "none"}],
                     "fg": [{"type": "image", "path": A + "spleen.png", "x": 0.28, "y": 0.62, "w": 0.5, "enter": "none"},
                            {"type": "character", "id": "ved", "pose": "surprised", "x": 0.7, "y": 0.95, "h": 0.95, "enter": "none",
                             "acting": "none", "talk": False, "ground": False, "allow_outside_safe": True}]},
       "privacy": "public", "speaker": "ved", "assets_script": J + "assets.py", "scenes": S}
json.dump(job, open(J + "job.json", "w"), indent=1, ensure_ascii=False)
print("scenes", len(S))
