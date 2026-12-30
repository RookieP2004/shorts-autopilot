"""2026-12-30-a: "A day used to be half an hour shorter. The Moon took it" (big-question; field-geologist Ved).
Lane: cosmos and physics. Explain mode: timeline (70 million years back -> the clue -> the culprit -> the proof ->
deeper time -> today). Built by docs/method.md: voice first (timing.py -> timing.json), shots rendered to it
(shots/*.py, one module per world), then this edit.
Styles (picked fresh from the Style Atlas, none among the main styles of the last 7 jobs):
  - codeanim:living-oil-paint  -> the Cretaceous coast at a racing sunset (hook) and today's coast (landing)
  - lemo:colored-pencil        -> a naturalist's coloured-pencil field journal: the fossil clam and its daily layers
  - explainer:kurzgesagt-cosmos (and the /kurzgesagt skill's grammar) -> flat-vector space: tides, bulge, brake, Moon away
  - codeanim:light-painting    -> long-exposure laser from an observatory to the Apollo mirrors
  - /graph (house data format) -> minimal white-on-ink line graph of the length of a day through deep time
  - treat:riso on the journal scene with Ved (Ved changes style with the world)
Facts (checked 2026-12-30):
- AGU press release / Paleoceanography and Paleoclimatology (de Winter et al., 2020): a rudist clam (Torreites
  sanchezi) from 70 million years ago grew daily growth layers; a year then had 372 days, so a day lasted ~23.5 hours.
- NASA (eclipse.gsfc.nasa.gov, Apollo laser ranging; JPL): Apollo 11, 14, 15 left retroreflectors; lasers bounced off
  them show the Moon receding ~3.8 cm (about 1.5 inches) a year.
- UW-Madison (Meyers & Malinverno, PNAS 2018): 1.4 billion years ago a day lasted just over 18 hours (18 h 41 min).
- Tidal friction: the Moon's pull raises ocean bulges; Earth's faster spin carries them ahead of the Moon; the Moon's pull
  on the bulge slows Earth's spin and the bulge's pull speeds the Moon up, lifting it to a higher orbit (angular
  momentum moves from Earth's spin to the Moon's orbit). Illustrated, bulge exaggerated.
Usage: python jobs/2026-12-30-a/build_job.py --timing   (voice pass: no pictures)
       python jobs/2026-12-30-a/build_job.py            (the edit: every scene gets its rendered shot)
"""
import json, os, sys
sys.path.insert(0, os.getcwd())
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from script import LINES

ID = "2026-12-30-a"
J = f"jobs/{ID}/"
A = J + "assets/"
TIMING = "--timing" in sys.argv
P = dict(pad=0.12, lead=0.04)


def scenes_timing():
    S = []
    for k, (w, say, extra) in enumerate(LINES):
        if w == "beat":
            S.append({"dur": 1.4, "captions": False, "layers": [{"type": "rect", "x": 0.5, "y": 0.5, "w": 1, "h": 1, "color": "#222"}]})
        else:
            S.append({**P, "say": say, **extra, "layers": [{"type": "rect", "x": 0.5, "y": 0.5, "w": 1, "h": 1, "color": "#222"}]})
    return S


if TIMING:
    job = {"id": ID, "title": "timing pass", "speaker": "ved", "privacy": "private", "scenes": scenes_timing(),
           "meta": {}}
    json.dump(job, open(J + "job.json", "w"), indent=1, ensure_ascii=False)
    print("timing job:", len(job["scenes"]), "scenes")
    sys.exit()


def shot(name, **k):
    return {"type": "video", "path": A + f"shot_{name}.mp4", "x": 0.5, "y": 0.5, "w": 1.0, "h": 1.0, "enter": "none", **k}


def txt(t, y, size=104, **k):
    return {"type": "text", "text": t, "font": "display", "x": 0.5, "y": y, "size": size, "max_w": 0.88,
            "stroke": "#0b0f12", "stroke_width": 7, **k}


def hud(label, tone, text, at=0.35, y=0.13, **k):
    return {"type": "hud", "label": label, "x": 0.5, "y": y, "at": at, "enter": "pop", "sfx": "click",
            "sfx_gain": 0.45, "tone": tone, "text": text, "indian": False, **k}


WEAR = {"wear": "cap"}
LAY = {
    0: [shot("s00"), txt("A DAY WAS HALF AN HOUR *SHORTER*", 0.15, 100, enter="none")],
    1: [shot("s01"), hud("Late Cretaceous, measured", "gold", "23.5-HOUR DAYS")],
    2: [shot("s02"), hud("the clue", "gold", "A FOSSIL CLAM", at=0.3)],
    3: [shot("s03"),
        {"type": "character", "id": "ved", "pose": "explain", "x": 0.19, "y": 0.97, "h": 0.68, "enter": "none",
         "acting": [["explain", 0], ["point", 0.7]], "look_at": 0.62, "allow_outside_safe": True, "ground": False,
         "rig_args": WEAR}],
    4: [shot("s04"), {"type": "counter", "from": 1, "to": 372, "count_dur": 1.7, "prefix": "", "suffix": " DAYS",
                      "size": 150, "x": 0.5, "y": 0.13, "at": 0.25, "color": "#c0392b", "sfx": "tick"}],
    5: [shot("s05")],
    6: [shot("s06")],
    7: [shot("s07"), hud("illustrated, bulge exaggerated", "blue", "OCEAN BULGE", at=0.5)],
    8: [shot("s08"), hud("Earth turns in 24 h, the Moon in 27 days", "blue", "PULLED AHEAD", at=0.6)],
    9: [shot("s09"), hud("the Moon's pull on the bulge", "red", "A BRAKE", at=0.5)],
    10: [shot("s10"), hud("the spin's energy goes to the Moon", "gold", "HIGHER ORBIT", at=0.15)],
    11: [shot("s11"), hud("Apollo 11, 14 and 15", "gold", "APOLLO MIRRORS", at=0.3)],
    12: [shot("s12")],
    13: [shot("s13"), hud("lunar laser ranging", "blue", "+3.8 CM A YEAR", at=0.4)],
    14: [shot("s14"),
         {"type": "character", "id": "ved", "pose": "side_eye", "x": 0.5, "y": 0.86, "h": 0.8, "enter": "none", "rim": ["#8a7ad0", "#9aa0ff"], "rim_dim": 0.8,
          "acting": "none", "ground": False, "allow_outside_safe": True}],
    15: [shot("s15")],
    16: [shot("s16"),
         {"type": "character", "id": "ved", "pose": "warm", "x": 0.24, "y": 0.62, "h": 0.5, "enter": "none",
          "acting": [["warm", 0]], "calm": True, "allow_outside_safe": True, "ground": True,
          "keys": [{"t": 0, "x": 0.24, "y": 0.62, "scale": 1.0}, {"t": 2.2, "x": 0.36, "y": 0.61, "scale": 0.97, "walk": True}]}],
    17: [shot("s17")],
}
TRANS = {0: None, 2: "auto", 5: "zoomblur", 11: "whip", 14: "auto", 15: "auto", 16: "morph"}
SFX = {2: "whoosh", 5: "whoosh", 11: "whoosh", 15: "whoosh", 16: "whoosh"}
CAM = {  # job-level camera moves on top of the shots' own moves (director: push, tilt, pan)
    2: {"keys": [{"t": 0, "zoom": 1.0, "focus": [0.5, 0.5]}, {"t": 2.4, "zoom": 1.06, "focus": [0.5, 0.48]}]},
    11: {"keys": [{"t": 0, "zoom": 1.02, "focus": [0.5, 0.53]}, {"t": 2.5, "zoom": 1.04, "focus": [0.5, 0.47]}]},
    15: {"keys": [{"t": 0, "zoom": 1.03, "focus": [0.53, 0.5]}, {"t": 3.2, "zoom": 1.05, "focus": [0.47, 0.5]}]},
}
S = []
for i, (w, say, extra) in enumerate(LINES):
    if w == "beat":
        S.append({"dur": 1.4, "transition": "auto", "captions": False, "layers": LAY[i],
                  "beat": {"kind": "side_eye", "at": 0.1, "dur": 1.0, "who": "ved",
                           "text": "The Moon, slowly leaving the *group chat*.", "text_y": 0.2, "sfx": "none"}})
        continue
    sc = {**P, "say": say, **extra, "caption_y": 0.8, "layers": LAY[i]}
    if i:
        sc["transition"] = TRANS.get(i, "auto")
    if i in SFX:
        sc["sfx"] = SFX[i]
    if i == 3:
        sc["treat"] = {"type": "halftone", "amount": 0.55}
    if i == 15:
        sc["caption_y"] = 0.76
    if i in CAM:
        sc["camera"] = CAM[i]
    S.append(sc)

SRC = ["https://news.agu.org/press-release/ancient-shell-shows-days-were-half-hour-shorter-70-million-years-ago/",
       "https://eclipse.gsfc.nasa.gov/help/ApolloLaser.html",
       "https://www.jpl.nasa.gov/news/apollo-11-experiment-continues-to-return-valuable-data/",
       "https://news.wisc.edu/thank-the-moon-for-earths-lengthening-day",
       "https://farside.ph.utexas.edu/teaching/celestial/Celestial/node54.html"]
job = {"id": ID, "title": "A day used to be 30 minutes shorter. The Moon took it 🌙",
       "description": "Seventy million years ago, when dinosaurs walked the coasts, a day on Earth lasted about 23.5 hours. "
                      "We know from a fossil rudist clam (Torreites sanchezi) that grew one thin layer of shell a day: "
                      "counting its layers shows 372 days in a year back then. Where did the time go? The Moon. Its "
                      "gravity raises a bulge in the oceans; Earth spins faster than the Moon orbits, so the bulge is "
                      "carried ahead of the Moon; the Moon's pull on that bulge acts like a brake on Earth's spin, and "
                      "the bulge's pull hands that energy to the Moon, lifting it into a higher orbit. Apollo astronauts "
                      "left mirrors on the Moon, and lasers bounced off them show it drifting about 3.8 cm (1.5 inches) "
                      "farther away every year. Further back, about 1.4 billion years ago, a day was just under 19 "
                      "hours. The space scenes are illustrations; the bulge is exaggerated.\n\n"
                      "Sources: de Winter et al., Paleoceanography and Paleoclimatology (2020), via AGU; NASA Goddard "
                      "and JPL on Apollo laser ranging; Meyers & Malinverno, PNAS (2018), via UW-Madison.",
       "tags": ["moon", "earth rotation", "length of a day", "tides", "tidal bulge", "dinosaurs", "fossil",
                "lunar laser ranging", "apollo", "space", "science", "explained"],
       "hashtags": ["#space", "#moon"],
       "instagram": {"hashtags": ["#space", "#moon", "#dinosaurs", "#astronomy", "#explained"]},
       "meta": {"format": "big-question",
                "topic": "why days were shorter: 70 million years ago a day lasted ~23.5 h (rudist clam with daily "
                         "growth layers, 372 days a year, de Winter 2020); the Moon's tidal bulge is carried ahead by "
                         "Earth's faster spin, the Moon's pull on it brakes the spin and pushes the Moon outward; Apollo "
                         "retroreflectors + lasers measure ~3.8 cm (1.5 in) a year; 1.4 billion years ago ~18.7 h "
                         "(Meyers & Malinverno 2018); payoff 'the Moon is still taking it'",
                "hook": "number-shock",
                "idea_source": "viral-shaped (dinosaurs had shorter days: a famous 'impossible' fact made easy with one "
                               "clam and one brake) + unique angle (the clam's daily layers as the proof, the laser as "
                               "the measurement); New Year's Eve week: the length of a day; lane cosmos and physics",
                "lane": "cosmos and physics", "role": "field geologist", "explain": "timeline",
                "role_visual": "Field-geologist Ved (field cap) at his coloured-pencil field journal with the fossil "
                               "clam he is studying; then his sly side-eye at the drifting Moon",
                "styles": ["living-oil-paint", "colored-pencil-journal", "kurzgesagt-flat-cosmos", "light-painting",
                           "graph", "treat:halftone", "counter", "hud", "comic"],
                "characters": ["ved"],
                "no_cast": "a lone-scientist timeline across 70 million years and space: no town or townspeople in "
                           "this story (owner 2026-12-29: styles and worlds chosen fresh for each video)",
                "sources": SRC,
                "humour": {"trend": "long-running US internet phrase 'leaving the group chat', bent to the Moon "
                                    "drifting away (no fresh trend fit naturally; dry and on-topic)",
                           "beat": "side_eye", "scene": 14},
                "claims": [
                    {"claim": "70 million years ago a day lasted about 23.5 hours; a year had 372 days (daily growth "
                              "layers in a rudist clam)", "tag": "PROVEN", "source": SRC[0]},
                    {"claim": "the Moon recedes about 3.8 cm (1.5 in) a year, measured with lasers bounced off Apollo "
                              "retroreflectors", "tag": "PROVEN", "source": SRC[1]},
                    {"claim": "1.4 billion years ago a day lasted just over 18 hours", "tag": "PROVEN", "source": SRC[3]},
                    {"claim": "tidal friction: the bulge carried ahead of the Moon brakes Earth's spin and pushes the "
                              "Moon outward", "tag": "PROVEN", "source": SRC[4]}]},
       "thumbnail": {"title": "SHORTER *DAYS?*", "title_y": 0.2, "title_size": 160, "max_w": 0.95, "blur": 10,
                     "glow": "#ffd08a", "glow_x": 0.5, "glow_y": 0.55, "glow_strength": 1.0, "bg_saturation": 1.15,
                     "tint": ["#3b2c6b", "#ff9e6a"], "tint_amount": 0.15,
                     "bg": [{"type": "image", "path": A + "thumb_bg.png", "x": 0.5, "y": 0.5, "w": 1.0, "enter": "none"}],
                     "fg": [{"type": "character", "id": "ved", "pose": "surprised", "x": 0.62, "y": 0.95, "h": 0.95,
                             "enter": "none", "acting": "none", "talk": False, "ground": False,
                             "allow_outside_safe": True, "rig_args": WEAR}]},
       "music": {"volume": 0.11}, "style_override": {"grade": {"enabled": True, "strength": 0.12, "contrast": 0.96}}, "privacy": "public", "speaker": "ved", "scenes": S}
json.dump(job, open(J + "job.json", "w"), indent=1, ensure_ascii=False)
print("scenes", len(S))
