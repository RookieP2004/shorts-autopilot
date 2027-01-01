"""2027-01-01-a: "Your hangover isn't thirst. It's your immune system" (myth-bust; field-reporter Ved, headset + press
badge). Lane: the body. Explain mode: myth vs fact (the myth 'it's dehydration, drink water' -> what alcohol does to the
water hormone -> the thirst -> the real fight: the immune alarm as alcohol runs out -> darker drinks -> the landing).
Built by docs/method.md: voice first (timing.py -> timing.json), shots rendered to it (shots/*.py, one module per
world), storyboard.jpg (checkpoint 1), rough cut (checkpoint 2), then this edit.
Styles (picked fresh from the Style Atlas for THIS topic; none among the main styles or formats of the last 7 jobs):
  - cpp:517 Sachplakat object poster -> the New Year's morning bedroom: one huge glass of water in flat colour fields
    (the myth is an object, so an object poster), JAN 1 calendar, party-hat leftovers; hook, comic beat and landing
  - lemo:stained-glass -> the body as a backlit cathedral window: the midnight rose-clock, the head with its gold
    water-hormone going dark, the kidneys draining blue glass (an old, 'sacred' body diagram for the mechanism)
  - lemo:microscope (bright-field) -> the blood: red cells, lilac white cells waking, cytokine specks, a flu virus
  - house /versus split screen -> bourbon vs vodka, 37x vs 1x, the two mornings
  - treat:silent (silent-film black and white) on the comic beat with Ved (Ved changes style with the world)
Facts (checked 2027-01-01):
- Mackus, Stock, Garssen, Scholey & Verster, Alcohol 121 (2024) 9-18, review of 13 studies: "water consumption was not
  effective to alleviate the alcohol hangover"; hangover and dehydration are "two co-occurring but independent
  consequences of alcohol consumption".
- Alcohol suppresses plasma vasopressin (antidiuretic hormone), so urine output rises (PubMed 7573805 and the review).
- van de Loo et al., J Clin Med (2020): hangover begins when blood alcohol approaches zero; Kim et al., Alcohol (2003):
  IL-10, IL-12 and IFN-gamma significantly increased during hangover; Kim 2017: IL-6, TNF-a, CRP tracked severity.
  Small samples; the link is a THEORY tag on screen in words ('the same kind a flu sets off').
- Howland, Rohsenow et al., ACER (2010; BU/Brown release 2009-12-18): bourbon has 37 times the congeners of vodka;
  95 healthy heavy drinkers; bourbon gave a worse hangover than vodka (performance about the same).
Usage: python jobs/2027-01-01-a/build_job.py --timing   (voice pass: no pictures)
       python jobs/2027-01-01-a/build_job.py            (the edit: every scene gets its rendered shot)
"""
import json, os, sys
sys.path.insert(0, os.getcwd())
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from script import LINES

ID = "2027-01-01-a"
J = f"jobs/{ID}/"
A = J + "assets/"
TIMING = "--timing" in sys.argv
P = dict(pad=0.06, lead=0.04)


def scenes_timing():
    S = []
    for k, (w, say, extra) in enumerate(LINES):
        if w == "beat":
            S.append({"dur": 1.0, "captions": False, "layers": [{"type": "rect", "x": 0.5, "y": 0.5, "w": 1, "h": 1, "color": "#222"}]})
        else:
            S.append({**P, "say": say, **extra, "layers": [{"type": "rect", "x": 0.5, "y": 0.5, "w": 1, "h": 1, "color": "#222"}]})
    return S


if TIMING:
    job = {"id": ID, "title": "timing pass", "speaker": "ved", "privacy": "private", "scenes": scenes_timing(),
           "meta": {}}
    json.dump(job, open(J + "job.json", "w"), indent=1, ensure_ascii=False)
    print("timing job:", len(job["scenes"]), "scenes")
    sys.exit()


# EDIT PART BELOW


def shot(name, **k):
    return {"type": "video", "path": A + f"shot_{name}.mp4", "x": 0.5, "y": 0.5, "w": 1.0, "h": 1.0, "enter": "none", **k}


def txt(t, y, size=104, **k):
    return {"type": "text", "text": t, "font": "display", "x": 0.5, "y": y, "size": size, "max_w": 0.88,
            "stroke": "#0b0f12", "stroke_width": 7, **k}


def hud(label, tone, text, at=0.35, y=0.13, **k):
    return {"type": "hud", "label": label, "x": 0.5, "y": y, "at": at, "enter": "pop", "sfx": "click",
            "sfx_gain": 0.45, "tone": tone, "text": text, "indian": False, **k}


REPORTER = {"wear": "headset,badge"}
LAY = {
    0: [shot("s00"), txt("NOT *THIRST*", 0.16, 130, enter="none")],
    1: [shot("s01"), hud("Mackus et al., Alcohol, 2024", "blue", "13 STUDIES", at=0.2, y=0.17)],
    2: [shot("s02")],
    3: [shot("s03")],
    4: [shot("s04"), hud("alcohol blocks vasopressin", "gold", "HORMONE: OFF", at=1.0, y=0.17)],
    5: [shot("s05")],
    6: [shot("s06"), hud("illustrated, not to scale", "blue", "NEXT MORNING", at=0.5, y=0.17)],
    7: [shot("s07"), hud("blood alcohol", "gold", "DOWN TO ZERO", at=0.05, y=0.17)],
    8: [shot("s08"),
        {"type": "character", "id": "ved", "pose": "explain", "x": 0.83, "y": 0.9, "h": 0.64, "enter": "none",
         "acting": [["explain", 0], ["point", 0.8]], "look_at": 0.35, "allow_outside_safe": True, "ground": False,
         "rig_args": REPORTER}],
    9: [shot("s09"), hud("Kim et al., Alcohol, 2003", "red", "CYTOKINES UP", at=0.6, y=0.17)],
    10: [shot("s10"), hud("illustrated: a flu virus", "red", "SAME ALARM", at=0.4, y=0.17)],
    11: [shot("s11")],
    12: [shot("s12")],
    13: [shot("s13"), hud("95 drinkers, ACER 2010", "red", "WORSE", at=0.4, y=0.17)],
    14: [shot("s14"),
         {"type": "character", "id": "ved", "pose": "side_eye", "x": 0.5, "y": 0.9, "h": 1.05, "enter": "none",
          "acting": "none", "ground": False, "allow_outside_safe": True}],
    15: [shot("s15")],
    16: [shot("s16"),
         {"type": "character", "id": "ved", "pose": "warm", "x": 0.3, "y": 0.66, "h": 0.5, "enter": "none",
          "acting": [["warm", 0]], "calm": True, "allow_outside_safe": True, "ground": True, "rim": ["#ffb35c", "#ff8a3d"], "rim_dim": 0.9,
          "keys": [{"t": 0, "x": 0.3, "y": 0.66, "scale": 1.0}, {"t": 2.4, "x": 0.46, "y": 0.66, "scale": 0.98, "walk": True}]}],
}
TRANS = {0: None, 3: "morph", 6: "zoomblur", 12: "whip", 14: "auto", 15: "auto"}
CAM = {  # job-level camera moves on top of the shots' own (director: push, pan, tilt)
    2: {"keys": [{"t": 0, "zoom": 1.0, "focus": [0.5, 0.5]}, {"t": 2.2, "zoom": 1.06, "focus": [0.5, 0.48]}]},
    9: {"keys": [{"t": 0, "zoom": 1.03, "focus": [0.53, 0.5]}, {"t": 2.9, "zoom": 1.05, "focus": [0.47, 0.5]}]},
    13: {"keys": [{"t": 0, "zoom": 1.02, "focus": [0.5, 0.53]}, {"t": 2.8, "zoom": 1.04, "focus": [0.5, 0.47]}]},
}
CAPY = {12: 0.405, 13: 0.6}  # clear of Ved's back and the split screen's own labels
SFX = {3: "whoosh", 6: "whoosh", 12: "whoosh", 15: "whoosh"}
S = []
for i, (w, say, extra) in enumerate(LINES):
    if w == "beat":
        S.append({"dur": 1.0, "transition": "auto", "captions": False, "layers": LAY[i], "treat": {"type": "silent", "amount": 0.75},
                  "beat": {"kind": "side_eye", "at": 0.1, "dur": 0.85, "who": "ved",
                           "text": "New year. Same *me*.", "text_y": 0.2, "sfx": "none"}})
        continue
    sc = {**P, "say": say, **extra, "caption_y": 0.8, "layers": LAY[i]}
    if i:
        sc["transition"] = TRANS.get(i, "auto")
    if i in SFX:
        sc["sfx"] = SFX[i]
    if i in CAM:
        sc["camera"] = CAM[i]
    if i in CAPY:
        sc["caption_y"] = CAPY[i]
    S.append(sc)

SRC = ["https://research-portal.uu.nl/ws/files/239164724/1-s2.0-S0741832924001009-main.pdf",
       "https://pubmed.ncbi.nlm.nih.gov/7573805/",
       "https://pubmed.ncbi.nlm.nih.gov/14693266/",
       "https://pmc.ncbi.nlm.nih.gov/articles/PMC7408936",
       "https://www.eurekalert.org/news-releases/679771"]
job = {"id": ID, "title": "Your hangover isn't thirst. It's your immune system 🤕",
       "description": "Why does a hangover feel like the flu? Alcohol switches off vasopressin, the hormone that tells "
                      "your kidneys to hold on to water, so you lose more water and wake up thirsty. But a 2024 review "
                      "of 13 studies (Mackus, Verster et al., Alcohol) found that drinking water did not ease the "
                      "hangover itself: thirst and hangover are two separate things. The hangover peaks as blood alcohol "
                      "falls back to zero, and studies have measured raised immune signals (cytokines such as IL-10, "
                      "IL-12 and interferon-gamma, Kim et al. 2003; IL-6 and CRP tracked how bad it felt, Kim et al. "
                      "2017) - the same kind of signals that make the flu feel awful. Darker drinks add more: bourbon "
                      "carries about 37 times the congeners (extra chemicals) of vodka, and in a study of 95 drinkers "
                      "it gave a worse hangover (Howland, Rohsenow et al., ACER 2010). The studies are small, and "
                      "the microscope scenes are illustrations. This video explains how the body works; it is not "
                      "medical advice.\n\n"
                      "Sources: Mackus et al., Alcohol (2024); Kim et al., Alcohol (2003); van de Loo et al., J Clin "
                      "Med (2020); Howland et al., Alcoholism: Clinical & Experimental Research (2010).",
       "tags": ["hangover", "new year", "immune system", "cytokines", "alcohol", "vasopressin", "kidneys",
                "bourbon vs vodka", "congeners", "human body", "science", "explained"],
       "hashtags": ["#science", "#hangover"],
       "instagram": {"hashtags": ["#science", "#hangover", "#humanbody", "#newyear", "#explained"]},
       "meta": {"format": "myth-bust",
                "topic": "a hangover isn't mainly dehydration: alcohol blocks vasopressin so kidneys lose water "
                         "(thirst); a 2024 review of 13 studies found water did not ease the hangover (Mackus 2024); "
                         "the hangover peaks as blood alcohol returns to zero, with raised immune cytokines (Kim 2003, "
                         "2017) like a flu; bourbon has ~37x vodka's congeners and gave a worse hangover in 95 drinkers "
                         "(Howland/Rohsenow 2010); payoff 'your body is still fighting last night'",
                "hook": "contradiction",
                "idea_source": "trending (New Year's Day: the most hungover morning of the year in the US) + "
                               "viral-shaped (everyone's own body; the myth 'just drink water' busted) + unique angle "
                               "(the immune alarm, not thirst); lane the body",
                "lane": "the body", "role": "field reporter", "explain": "myth vs fact",
                "role_visual": "Field-reporter Ved with a headset and press badge, reporting live from the microscope slide "
                               "where the immune 'fight' is happening; the thumbnail shows him in the same kit",
                "styles": ["sachplakat-object-poster", "stained-glass", "bright-field-microscope", "versus", "treat:silent",
                           "hud", "comic"],
                "characters": ["ved"],
                "no_cast": "a story inside one viewer's own body the morning after: a bedroom poster, a body window, a "
                           "microscope slide and a split screen; no town or townspeople (owner 2026-12-29: styles and "
                           "worlds chosen fresh for each video)",
                "sources": SRC,
                "humour": {"trend": "New Year's Day 'new year, new me' flipped to 'New year. Same me.' (the seasonal "
                                    "US phrase of the day, dry side-eye)", "beat": "side_eye", "scene": 14},
                "claims": [
                    {"claim": "alcohol suppresses vasopressin (antidiuretic hormone), so more water is lost in urine",
                     "tag": "PROVEN", "source": SRC[1]},
                    {"claim": "a 2024 review of 13 studies found drinking water was not effective to alleviate the hangover",
                     "tag": "PROVEN", "source": SRC[0]},
                    {"claim": "hangover begins as blood alcohol approaches zero; immune cytokines are raised during hangover",
                     "tag": "PROVEN", "source": SRC[2]},
                    {"claim": "these are the same kind of immune signals that make the flu feel bad; they help explain "
                              "hangover symptoms (small studies)", "tag": "THEORY", "source": SRC[3]},
                    {"claim": "bourbon has 37 times the congeners of vodka and caused a worse hangover in 95 drinkers",
                     "tag": "PROVEN", "source": SRC[4]}]},
       "thumbnail": {"title": "NOT *THIRST*", "title_y": 0.2, "title_size": 170, "max_w": 0.95, "blur": 8,
                     "glow": "#fff1c9", "glow_x": 0.5, "glow_y": 0.55, "glow_strength": 0.9, "bg_saturation": 1.1,
                     "tint": ["#1b3f82", "#efa13b"], "tint_amount": 0.12,
                     "bg": [{"type": "image", "path": A + "thumb_bg.png", "x": 0.5, "y": 0.5, "w": 1.0, "enter": "none"}],
                     "fg": [{"type": "character", "id": "ved", "pose": "surprised", "x": 0.64, "y": 0.95, "h": 0.95,
                             "enter": "none", "acting": "none", "talk": False, "ground": False,
                             "allow_outside_safe": True, "rig_args": REPORTER}]},
       "music": {"volume": 0.11}, "style_override": {"grade": {"enabled": True, "strength": 0.1, "contrast": 0.97}},
       "privacy": "public", "speaker": "ved", "scenes": S}
json.dump(job, open(J + "job.json", "w"), indent=1, ensure_ascii=False)
print("scenes", len(S))
