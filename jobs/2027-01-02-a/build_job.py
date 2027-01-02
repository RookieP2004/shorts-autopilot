"""2027-01-02-a: "Searches for 'diet' jump 82% on Jan 1. And every Monday" (big-question; coach Ved at half-time,
chalkboard play + lanyard). Lane: mind and psychology. Explain mode: case file (clue 1 the January spike -> clue 2 the
Monday spike -> clue 3 the gym crowd -> the reveal: the brain files life in chapters -> the evidence a year on -> the
landing: every Monday is a small January).
Built by docs/method.md: voice first (timing.py -> timing.json), shots rendered to it (shots/*.py, one module per
world), storyboard.jpg (checkpoint 1), rough cut (checkpoint 2), then this edit.
Styles (picked fresh from the Style Atlas for THIS topic; none among the main styles or formats of the last 7 jobs):
  - lemo:paper-popup (layered paper): the life story as a pop-up book: the JAN 1 calendar and the +82% search column,
    pages flipping through chapters, a new page folding the grey old chapter flat, months tearing away, a row of Monday
    calendars (chapters are the idea, so a book whose pages are chapters)
  - lemo:chalkboard (painted): the coach's half-time board in a locker room: the Monday spike, the X-to-O play
    'FRESH START EFFECT', 1,000 chalk dots, START vs QUIT bars (Ved's role is a coach, so the numbers are his play)
  - lemo:iso-infographic / isometric-picture-book (flat-graphic): a floating isometric diorama at dawn: the gym filling on
    Monday at six, and next door last year's grey living room where the 'old you' fades to a stranger's outline
  - the comic beat: Ved's side-eye over the out-of-focus board with a silent-film-free dry card
Facts (checked 2027-01-02):
- Dai, Milkman & Riis, "The Fresh Start Effect", Management Science 60(10) 2014: Google searches for "diet" (US,
  2004-2012) were 82.1% higher at the start of a new year, 14.4% higher at the start of a week, 3.7% at a new month;
  university gym visits rose 33.4% at the start of a week, 47.1% at a new semester, 11.6% at a new year; temporal
  landmarks open "new mental accounting periods" that relegate past imperfections to a previous period.
- Oscarsson, Carlbring, Andersson & Rozental, PLoS ONE 15(12) e0234097 (2020): 1,066 people followed for a year;
  about 55% (54.7%) reported success at one year; approach-oriented goals 58.9% vs avoidance-oriented 47.1% (self-report).
Usage: python jobs/2027-01-02-a/build_job.py --timing   (voice pass: no pictures)
       python jobs/2027-01-02-a/build_job.py            (the edit: every scene gets its rendered shot)
"""
import json, os, sys
sys.path.insert(0, os.getcwd())
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from script import LINES

ID = "2027-01-02-a"
J = f"jobs/{ID}/"
A = J + "assets/"
TIMING = "--timing" in sys.argv
P = dict(pad=0.06, lead=0.04)


def scenes_timing():
    S = []
    for k, (w, say, extra) in enumerate(LINES):
        if w == "beat":
            S.append({"dur": 1.0, "min_dur": 1.0, "captions": False, "layers": [{"type": "rect", "x": 0.5, "y": 0.5, "w": 1, "h": 1, "color": "#222"}]})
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


def hud(label, tone, text, at=0.3, y=0.13, **k):
    return {"type": "hud", "label": label, "x": 0.5, "y": y, "at": at, "enter": "pop", "sfx": "click",
            "sfx_gain": 0.45, "tone": tone, "text": text, "indian": False, **k}


COACH = {"wear": "badge"}
LAY = {
    0: [shot("s00"), hud("Dai, Milkman & Riis, 2014", "blue", "SEARCH DATA", at=0.0, y=0.16, enter="none")],
    1: [shot("s01")],
    2: [shot("s02")],
    3: [shot("s03"), hud("Dai et al., 2014: gym visits", "gold", "+33% MONDAYS", at=0.2, y=0.16)],
    4: [shot("s04")],
    5: [shot("s05")],
    6: [shot("s06"),
        {"type": "character", "id": "ved", "pose": "idle", "x": 0.12, "y": 0.72, "h": 0.44, "enter": "none",
         "acting": [["idle", 0]], "look_at": 0.6, "allow_outside_safe": True, "ground": True,
         "keys": [{"t": 0, "x": 0.0, "y": 0.72, "scale": 1.0}, {"t": 2.2, "x": 0.16, "y": 0.72, "scale": 1.0, "walk": True}]},
        hud("illustration", "red", "LAST YEAR", at=0.3, y=0.16)],
    7: [shot("s07"),
        {"type": "character", "id": "ved", "pose": "point", "x": 0.14, "y": 0.74, "h": 0.5, "enter": "none",
         "acting": [["point", 0.1]], "look_at": 0.6, "calm": True, "allow_outside_safe": True, "ground": True}],
    8: [shot("s08"),
        {"type": "character", "id": "ved", "pose": "explain", "x": 0.2, "y": 0.86, "h": 0.66, "enter": "none",
         "acting": [["explain", 0], ["point", 1.1]], "look_at": 0.7, "allow_outside_safe": True, "ground": False,
         "rig_args": COACH, "rim": ["#ffd9a0", "#f2b36b"], "rim_dim": 0.42}],
    9: [shot("s09")],
    10: [shot("s10")],
    11: [shot("s11"),
         {"type": "character", "id": "ved", "pose": "idle", "view": "back", "x": 0.16, "y": 0.98, "h": 0.6,
          "enter": "none", "acting": "none", "allow_outside_safe": True, "ground": False, "rig_args": COACH, "rim": ["#ffd9a0", "#f2b36b"], "rim_dim": 0.55}],
    12: [shot("s12"),
         {"type": "character", "id": "ved", "pose": "side_eye", "x": 0.5, "y": 0.9, "h": 1.05, "enter": "none",
          "acting": "none", "ground": False, "allow_outside_safe": True, "rim": ["#ffd9a0", "#f2b36b"], "rim_dim": 0.78}],
    13: [shot("s13")],
    14: [shot("s14"),
         {"type": "character", "id": "ved", "pose": "warm", "x": 0.09, "y": 0.62, "h": 0.4, "enter": "none",
          "acting": [["warm", 0]], "calm": True, "allow_outside_safe": True, "ground": True,
          "rim": ["#ffd9a0", "#f2b36b"], "rim_dim": 0.9,
          "keys": [{"t": 0, "x": 0.04, "y": 0.62, "scale": 1.0}, {"t": 2.6, "x": 0.13, "y": 0.62, "scale": 0.98, "walk": True}]}],
}
TRANS = {1: "whip", 2: "zoomblur", 4: "zoomblur", 6: "whip", 8: "morph", 12: "auto", 13: "luma"}
CAM = {  # job-level camera moves on top of the shots' own (director: push, pan, tilt)
    1: {"keys": [{"t": 0, "zoom": 1.02, "focus": [0.52, 0.5]}, {"t": 2.2, "zoom": 1.04, "focus": [0.48, 0.5]}]},
    5: {"keys": [{"t": 0, "zoom": 1.03, "focus": [0.5, 0.53]}, {"t": 2.1, "zoom": 1.05, "focus": [0.5, 0.47]}]},
    9: {"keys": [{"t": 0, "zoom": 1.03, "focus": [0.53, 0.5]}, {"t": 2.9, "zoom": 1.05, "focus": [0.47, 0.5]}]},
    13: {"keys": [{"t": 0, "zoom": 1.06, "focus": [0.5, 0.5]}, {"t": 2.4, "zoom": 1.0, "focus": [0.5, 0.5]}]},
}
CAPY = {8: 0.68, 11: 0.78}
SFX = {2: "whoosh", 4: "boom", 6: "whoosh", 8: "whoosh", 13: "whoosh"}
S = []
for i, (w, say, extra) in enumerate(LINES):
    if w == "beat":
        S.append({"dur": 1.0, "min_dur": 1.0, "transition": "auto", "captions": False, "layers": LAY[i],
                  "treat": {"type": "toon", "amount": 0.7},
                  "beat": {"kind": "side_eye", "at": 0.1, "dur": 1.0, "who": "ved",
                           "text": "Me, quitting sugar. *Again.*", "text_y": 0.2, "sfx": "none"}})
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

SRC = ["https://faculty.wharton.upenn.edu/wp-content/uploads/2014/06/Dai_Fresh_Start_2014_Mgmt_Sci.pdf",
       "https://pubsonline.informs.org/doi/10.1287/mnsc.2014.1901",
       "https://pmc.ncbi.nlm.nih.gov/articles/PMC7725288",
       "https://knowledge.wharton.upenn.edu/article/need-fresh-start-heres-begin/"]
job = {"id": ID, "title": "Searches for 'diet' jump 82% on Jan 1. And every Monday 📅",
       "description": "Why does January 1st feel like a clean slate? Researchers at Wharton (Dai, Milkman & Riis, "
                      "Management Science 2014) found that US Google searches for \"diet\" were 82% higher at the start "
                      "of a new year - and 14% higher at the start of every week. University gym visits rose about a "
                      "third at the start of each week and 47% at a new semester. They call it the fresh start effect: "
                      "dates like New Year's Day, a Monday or a birthday open a new 'chapter' in how we account for "
                      "time, so last year's slips feel like they belong to an older self, and starting feels easier. "
                      "Does it last? In a study of 1,066 people who made New Year's resolutions (Oscarsson et al., "
                      "PLoS ONE 2020), about 55% said they had kept theirs a year later, and goals to START something "
                      "(approach goals, 59%) did better than goals to QUIT something (avoidance goals, 47%). Results "
                      "are self-reported. So you don't need January: every Monday is a small one.\n\n"
                      "Sources: Dai, Milkman & Riis, The Fresh Start Effect, Management Science (2014); Oscarsson, "
                      "Carlbring, Andersson & Rozental, PLoS ONE (2020).",
       "tags": ["fresh start effect", "new year's resolutions", "psychology", "habits", "motivation", "monday",
                "goals", "behavioral science", "katy milkman", "gym", "new year", "explained"],
       "hashtags": ["#psychology", "#newyearsresolution"],
       "instagram": {"hashtags": ["#psychology", "#newyearsresolution", "#habits", "#motivation", "#explained"]},
       "meta": {"format": "big-question",
                "topic": "the fresh start effect: US Google searches for 'diet' 82% higher at the start of a new year "
                         "and 14% higher every Monday; gym visits up a third at the start of each week (Dai, Milkman "
                         "& Riis 2014); dates open a new mental chapter so the old self's slips feel like someone "
                         "else's; a year on ~55% of 1,066 resolvers said they'd kept it, start-goals 59% vs "
                         "quit-goals 47% (Oscarsson 2020); payoff 'every Monday is a small January'",
                "hook": "number-shock",
                "idea_source": "trending (January 2: the week resolutions start, the most-searched moment for goals) + "
                               "viral-shaped (everyone's own January; a famous number made easy) + unique angle "
                               "(Mondays are small New Years); lane mind and psychology",
                "lane": "mind and psychology", "role": "coach", "explain": "case file",
                "role_visual": "Coach Ved at half-time in a locker room, lanyard on, in front of his chalkboard play "
                               "'FRESH START EFFECT' (X old you -> O new you across the JAN 1 line) and his START vs "
                               "QUIT bars",
                "styles": ["paper-popup-book", "chalkboard", "isometric-diorama", "treat:toon", "hud", "comic"],
                "characters": ["ved"],
                "no_cast": "a story about the viewer's own calendar told in three made-for-this-video worlds (a pop-up "
                           "book, a coach's chalkboard, an isometric gym); the isometric gym has its own flat "
                           "pictogram crowd; no town (owner 2026-12-29: styles and worlds chosen fresh for each video)",
                "sources": SRC,
                "humour": {"trend": "the January 'quitting sugar (again)' relapse joke, dry side-eye; timeless, no "
                                    "meme images", "beat": "side_eye", "scene": 12},
                "claims": [
                    {"claim": "US Google searches for 'diet' were 82.1% higher at the start of a new year and 14.4% "
                              "higher at the start of a week (2004-2012)", "tag": "PROVEN", "source": SRC[0]},
                    {"claim": "university gym visits rose 33.4% at the start of a week", "tag": "PROVEN", "source": SRC[0]},
                    {"claim": "temporal landmarks open new mental accounting periods, so past imperfections feel like "
                              "a previous self's", "tag": "THEORY", "source": SRC[3]},
                    {"claim": "about 55% of 1,066 resolvers reported success a year later; approach goals 58.9% vs "
                              "avoidance goals 47.1% (self-report)", "tag": "PROVEN", "source": SRC[2]}]},
       "thumbnail": {"title": "EVERY *MONDAY*", "title_y": 0.2, "title_size": 160, "max_w": 0.95, "blur": 8,
                     "glow": "#fff1c9", "glow_x": 0.5, "glow_y": 0.55, "glow_strength": 0.9, "bg_saturation": 1.1,
                     "tint": ["#253456", "#e8b43e"], "tint_amount": 0.12,
                     "bg": [{"type": "image", "path": A + "thumb_bg.png", "x": 0.5, "y": 0.5, "w": 1.0, "enter": "none"}],
                     "fg": [{"type": "character", "id": "ved", "pose": "surprised", "x": 0.64, "y": 0.95, "h": 0.95,
                             "enter": "none", "acting": "none", "talk": False, "ground": False,
                             "allow_outside_safe": True, "rig_args": COACH}]},
       "music": {"volume": 0.11}, "style_override": {"grade": {"enabled": True, "strength": 0.1, "contrast": 0.97}},
       "privacy": "public", "speaker": "ved", "scenes": S}
json.dump(job, open(J + "job.json", "w"), indent=1, ensure_ascii=False)
print("scenes", len(S))
