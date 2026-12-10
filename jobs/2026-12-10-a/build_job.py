"""2026-12-10-a: "Why a sprinter can't win a marathon" (big-question, explained as a versus: sprinter vs marathoner).
Teacher Ved runs a PE + biology class: the school running track (red lanes, starting blocks, FINISH arch, SPRINT vs
MARATHON board) and the biology classroom (chalkboard with the two fibre bundles drawn in chalk). Lane: human upgrades
(what makes a sprinter or an endurance runner, and how much of it is genes). Explains how the body works, tells no one
what to take or do.
Styles mixed: animated Blender shots (moving 3D: a skim down the lanes, inside the muscle bundle, a burst out of the
blocks, the fast fibres' glowing bands), Ved and two townspeople runners on Blender plates, a whole-scene thermal
treatment (the burst runs hot), RS-06 Bubbles (your fibre mix), hud chips, tags, a stamp, Blender prop cut-outs
(chicken drumstick and breast), the comic beat.
Facts (verified 2026-12-10):
- Fibre types: slow twitch (type I, red, oxidative, fatigue-resistant) vs fast twitch (type II, pale, powerful, tire fast);
  untrained men ~55% slow twitch (about half and half); elite distance runners ~79% slow twitch (1975 Elite Runners
  Study, Cooper Institute; Fink, Costill & Pollock 1977). Science Learning Hub: sprinters more fast, marathoners more slow.
- Champion sprinter biopsy (Trappe et al., J Appl Physiol 2015): 71% fast-twitch fibres (IIa 34%, IIx 24%, hybrids 13%).
- ACTN3 (Yang et al., Am J Hum Genet 2003): ~18% of healthy white people are XX and make no alpha-actinin-3, a protein
  found in fast fibres; 0 of 32 sprint Olympians (25 men, 7 women) were XX; 6% of elite sprint/power athletes vs 18% of
  controls. Varies by population (25% in Asian populations, <1% in an African Bantu population).
- Chicken: dark leg/thigh meat is myoglobin-rich slow-twitch muscle used for standing and walking; white breast meat is
  fast-twitch for short bursts of flapping.
Run after the assets exist: python jobs/2026-12-10-a/build_job.py
"""
import json, os, sys
sys.path.insert(0, os.getcwd())
from autopilot.stage import Stage

ID = "2026-12-10-a"
J = f"jobs/{ID}/"
A = J + "assets/"
SH = J + "shots/"
ST = {n: Stage(A + f"plate_{n}.json") for n in ("track_wide", "track_start", "track_finish", "class_wide", "class_board")}
OUT = {"dash": {"skin": "#8a5a3c", "build": "regular", "hair": ["#1d1a18", "short"],
                "top": ["#ff4d5e", "tshirt"], "bottom": ["#22243a", "shorts"], "shoes": "#ffffff"},
       "miles": {"skin": "#e0b48c", "build": "slim", "hair": ["#6b4226", "short"], "hat": ["cap", "#3fa9ff"],
                 "top": ["#3fa9ff", "tshirt"], "bottom": ["#2d2f45", "shorts"], "shoes": "#ffd25a"}}


def plate(name, blur=0, **k):
    return {"type": "image", "path": A + f"plate_{name}.png", "x": 0.5, "y": 0.5, "w": 1.0, "enter": "none", "blur": blur, **k}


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
    """A clear camera move that never stops (lesson 12-08/12-10: slow 5 s keys read as held frames in 2-3 s scenes)."""
    d = z1 - z0
    if abs(d) < 0.13:
        d = 0.13 if d >= 0 else -0.13
    z1 = z0 + d
    f2 = [f1[0] + (f1[0] - f0[0]) * 0.5, f1[1] + (f1[1] - f0[1]) * 0.5]
    return {"keys": [{"t": 0, "zoom": z0, "focus": list(f0)}, {"t": t, "zoom": round(z1, 3), "focus": list(f1)},
                     {"t": t * 2, "zoom": round(z1 + d * 0.5, 3), "focus": f2, "ease": "linear"}]}


def prop(name, x, y, w, at, **k):
    return {"type": "image", "path": A + f"{name}.png", "x": x, "y": y, "w": w, "at": at, "enter": "none",
            "keys": [{"t": 0, "y": y - 0.35, "rot": -12}, {"t": 0.45, "y": y, "rot": 0, "ease": "bounce"}], "sfx": "thud",
            "sfx_gain": 0.6, **k}


S = []
# 0. hook (moving 3D): skim down the lanes towards the FINISH arch; the versus on screen at frame 0
S.append({"pad": 0.14, "lead": 0.04, "say": "Swap a sprinter and a marathoner. *Both* lose.",
          "caption_y": 0.74,
          "layers": [shot("a_hook.py", 3.4),
                     txt("SPRINTER *VS* MARATHONER", 0.14, 104, enter="none")]})
# 1. track wide: the two runners at the start line, Ved walks in between them (profile walk)
S.append({"pad": 0.14, "lead": 0.04, "say": "Why? Look inside their *legs*.", "sfx": "whoosh",
          "caption_y": 0.76,
          "camera": cam(1.0, 1.08, (0.5, 0.5), (0.5, 0.52)),
          "layers": [plate("track_wide"),
                     person("track_wide", "miles", -2.0, -2.4, [["idle", 0], ["wave", 0.8]]),
                     person("track_wide", "dash", 1.4, -2.6, [["idle", 0], ["shrug", 0.9]]),
                     ved("track_wide", -0.2, -5.4, [["explain", 0], ["point", 1.3]],
                         walk=[[0.0, 2.6, -5.0], [1.1, -0.2, -5.4]])]})
# 2. classroom board (medium): Teacher Ved at the chalkboard
S.append({"pad": 0.14, "lead": 0.04, "say": "Muscle comes in two kinds of *fibre*.", "sfx": "pop",
          "caption_y": 0.76,
          "camera": cam(1.04, 1.12, (0.5, 0.48), (0.46, 0.46)),
          "layers": [plate("class_board"),
                     ved("class_board", -0.25, 3.0, [["welcome", 0], ["point", 1.0]], turn=[[0.0, 0], [0.9, -25], [1.9, 0]])]})
# 3. moving 3D: the cut end of a muscle bundle, red and pale fibres
S.append({"pad": 0.14, "lead": 0.04, "say": "Slow twitch: red, burns oxygen, never *tires*.", "sfx": "whoosh",
          "caption_y": 0.76,
          "layers": [shot("b_fibres.py", 3.4),
                     tag("SLOW TWITCH = RED", y=0.15, at=0.4)]})
# 4. whole-scene thermal: Dash bursts off the blocks, the heat flares; Ved (low angle) watches him go
S.append({"pad": 0.14, "lead": 0.04, "say": "Fast twitch: pale, explosive, empty in *seconds*.",
          "treat": "thermal", "transition": "zoomblur", "caption_y": 0.76,
          "camera": cam(1.0, 1.1, (0.5, 0.5), (0.42, 0.48)),
          "layers": [plate("track_start"),
                     person("track_start", "dash", 0.2, 1.6, [["idle", 0], ["cheer", 0.5]],
                            walk=[[0.0, 0.2, 1.6], [0.9, -0.4, 6.0], [1.6, -0.6, 12.0]]),
                     ved("track_start", 1.6, -1.2, [["surprised", 0], ["point", 1.2]], angle="low", angle_amount=0.16,
                         look_at=0.35),
                     tag("FAST TWITCH = PALE", y=0.15, at=0.5)]})
# 5. classroom wide: the chicken lesson; drumstick and breast drop onto the front desk
S.append({"pad": 0.14, "lead": 0.04, "say": "Like chicken: dark meat walks, white meat *bursts*.",
          "caption_y": 0.76,
          "camera": cam(1.02, 1.1, (0.5, 0.5), (0.5, 0.46)),
          "layers": [plate("class_wide"),
                     ved("class_wide", 0.6, 1.2, [["explain", 0], ["point", 1.4], ["smirk", 2.8]], look_at=0.4),
                     prop("drumstick", 0.26, 0.55, 0.13, 0.3),
                     prop("breast", 0.77, 0.6, 0.2, 1.5),
                     tag("DARK = SLOW", y=0.4, at=0.6, x=0.26),
                     tag("WHITE = FAST", y=0.5, at=1.8, x=0.75)]})
# 6. RS-06 Bubbles over the blurred track: your own mix
S.append({"pad": 0.14, "lead": 0.04, "say": "Most people are about half and *half*.",
          "caption_y": 0.8, "camera": cam(1.0, 1.1),
          "layers": [plate("track_wide", blur=16, keys=[{"t": 0, "scale": 1.1}, {"t": 2.4, "scale": 1.3}, {"t": 4.0, "scale": 1.42}]),
                     {"type": "look", "look": "RS-06", "x": 0.5, "y": 0.4, "w": 1.0, "h": 0.66, "at": 0.0, "sfx_gain": 0.5,
                      "backdrop": "dim",
                      "props": {"title": "YOUR LEGS", "items": [["SLOW", 55, "#ff5c78"], ["FAST", 45, "#f4e6d4"]],
                                "focus": 0, "suffix": "%"}}]})
# 7. under the FINISH arch: Miles jogs steadily past; Ved wide by the lane
S.append({"pad": 0.14, "lead": 0.04, "say": "Elite marathoners? Seventy-nine percent *slow*.",
          "caption_y": 0.76,
          "camera": cam(1.0, 1.08, (0.5, 0.5), (0.54, 0.5)),
          "layers": [plate("track_finish"),
                     person("track_finish", "miles", -2.4, 25.2, [["idle", 0], ["happy", 1.2]],
                            walk=[[0.0, -2.4, 25.2], [2.6, 0.6, 26.0]]),
                     ved("track_finish", 0.9, 22.8, [["explain", 0], ["think", 1.8]], turn=[[0.0, -20], [1.4, 0]]),
                     hud("elite distance runners", "blue", at=0.5, text="79% SLOW", y=0.17),
                     tag("ELITE RUNNERS STUDY, 1975", y=0.25, at=1.2)]})
# 8. moving 3D: out of the blocks at full speed; the champion sprinter's number
S.append({"pad": 0.14, "lead": 0.04, "say": "A champion sprinter? Seventy-one percent *fast*.",
          "caption_y": 0.76,
          "layers": [shot("c_dash.py", 3.2),
                     dict(hud("champion sprinter", "red", at=0.4, text="71% FAST", y=0.17), until=2.3, exit="fade"),
                     dict(tag("MUSCLE BIOPSY, 2015", y=0.25, at=1.1), until=2.3, exit="fade")]})
# 9. comic beat: side-eye cut-away in the classroom
S.append({"dur": 1.5, "captions": False,
          "layers": [plate("class_board", blur=8, keys=[{"t": 0, "scale": 1.15}, {"t": 1.6, "scale": 1.32}]),
                     dict(close_ved([["side_eye", 0]]), acting="none")],
          "beat": {"kind": "side_eye", "at": 0.1, "dur": 1.35, "who": "ved",
                   "text": "me after one flight of stairs: *100% white meat*", "text_y": 0.2, "sfx": "scratch"}})
# 10. moving 3D: the fast fibres' bands glow gold; the gene
S.append({"pad": 0.14, "lead": 0.04, "say": "Then there's a gene: A C T N 3.",
          "caption": "Then there's a gene: *ACTN3*.",
          "caption_y": 0.76,
          "layers": [shot("d_gene.py", 3.0),
                     tag("THE SPRINT GENE: ACTN3", y=0.15, at=0.3)]})
# 11. classroom board, over Ved's shoulder (back view): he writes the share
S.append({"pad": 0.14, "lead": 0.04, "say": "One in five people can't make its fast-fibre *protein*.",
          "caption_y": 0.8,
          "camera": cam(1.06, 1.0, (0.48, 0.46), (0.5, 0.5)),
          "layers": [plate("class_board"),
                     ved("class_board", -0.6, 3.1, [["point", 0], ["explain", 1.8]], view="back"),
                     dict(hud("no alpha-actinin-3", "gold", at=0.6, text="~1 IN 5", y=0.17), until=2.8, exit="fade")]})
# 12. track start: none of the sprint Olympians; Dash celebrates
S.append({"pad": 0.14, "lead": 0.04, "say": "Sprint Olympians lacking it in one study? *Zero*.",
          "caption_y": 0.76,
          "camera": cam(1.08, 1.0, (0.5, 0.48), (0.5, 0.5)),
          "layers": [plate("track_start"),
                     person("track_start", "dash", -1.4, 2.6, [["idle", 0], ["cheer", 1.2]], hops=[[1.3, 0.06, 0.4]]),
                     ved("track_start", 1.4, 1.6, [["crossed", 0], ["point", 1.0]], look_at=0.3),
                     {"type": "stamp", "text": "0 OF 32", "tone": "green", "angle": -7, "size": 84, "x": 0.5,
                      "y": 0.15, "at": 1.0, "sfx": "thud"},
                     tag("AM J HUM GENET, 2003", y=0.22, at=1.4)]})
# 13. classroom close-up: the honest bit
S.append({"pad": 0.14, "lead": 0.04, "say": "Training helps, but your mix starts in your *genes*.", "sfx": "whoosh",
          "caption_y": 0.66, "camera": cam(1.0, 1.1, (0.5, 0.45), (0.5, 0.42)),
          "layers": [plate("class_wide", blur=10, keys=[{"t": 0, "scale": 1.3}, {"t": 3.0, "scale": 1.5}]),
                     close_ved([["serious", 0], ["explain", 1.4]], calm=0.5),
                     tag("GENES + TRAINING", y=0.15, at=0.5)]})
# 14. payoff: back on the track, both runners, Ved crossed arms
S.append({"pad": 0.14, "lead": 0.04, "say": "Pick your race. Your legs already *did*.",
          "caption_y": 0.76, "min_dur": 2.6,
          "camera": cam(1.08, 1.0, (0.5, 0.48), (0.5, 0.5), t=3.4),
          "layers": [plate("track_wide"),
                     person("track_wide", "miles", -2.0, -2.4, [["idle", 0], ["happy", 1.0]]),
                     person("track_wide", "dash", 1.4, -2.6, [["idle", 0], ["cheer", 1.4]], hops=[[1.5, 0.05, 0.4]]),
                     ved("track_wide", -0.2, -5.4, [["crossed", 0], ["smirk", 1.8]]),
                     {"type": "stamp", "text": "PICK YOUR RACE", "tone": "gold", "angle": -6, "size": 74, "x": 0.5,
                      "y": 0.13, "at": 1.4, "sfx": "thud"}]})

SRC = ["https://www.cooperinstitute.org/blog/the-1975-elite-runners-study-how-are-elite-distance-runners-different-from-the-rest-of-us",
       "https://pmc.ncbi.nlm.nih.gov/articles/PMC4469925",
       "https://pmc.ncbi.nlm.nih.gov/articles/PMC1180686",
       "https://www.sciencelearn.org.nz/resources/1912-marathon-versus-sprint"]
job = {"id": ID, "title": "Why a sprinter can't win a marathon 🏃",
       "description": "Swap a world-class sprinter and a marathon champion, and both lose. The reason is inside their legs. "
                      "Muscle is made of two kinds of fibre: slow twitch (red, runs on oxygen, hardly tires) and fast "
                      "twitch (pale, explosive, worn out in seconds). Chicken shows it: dark leg meat stands and walks all "
                      "day, white breast meat powers short bursts of flapping. Most untrained people are roughly half and "
                      "half (about 55% slow); elite distance runners averaged about 79% slow twitch in the 1975 Elite "
                      "Runners Study, while a muscle biopsy of a champion sprinter found 71% fast twitch (J Appl Physiol, "
                      "2015). Genes play a part: about 18% of people (in the populations studied first; it varies around "
                      "the world) can't make alpha-actinin-3, a protein in fast fibres, and in a 2003 study none of 32 "
                      "sprint Olympians lacked it. Training makes both kinds of fibre stronger, but your starting mix "
                      "comes with you.\n\n"
                      "Sources: Cooper Institute, 1975 Elite Runners Study; Trappe et al., J Appl Physiol 2015; Yang et al., "
                      "Am J Hum Genet 2003; Science Learning Hub, Marathon versus sprint.",
       "tags": ["sprinter vs marathon runner", "fast twitch", "slow twitch", "muscle fibers", "ACTN3", "sprint gene",
                "human body", "running", "science", "explained"],
       "hashtags": ["#running", "#science"],
       "instagram": {"hashtags": ["#science", "#running", "#musclefibers", "#sprinting", "#explained"]},
       "meta": {"format": "big-question",
                "topic": "why a sprinter can't win a marathon: slow twitch (red, oxygen, tireless) vs fast twitch (pale, "
                         "explosive, seconds); chicken dark vs white meat; untrained ~55% slow, elite distance runners ~79% "
                         "slow (1975 Elite Runners Study), champion sprinter 71% fast (Trappe 2015); ACTN3: ~18% make no "
                         "alpha-actinin-3, 0 of 32 sprint Olympians (Yang 2003); training helps, the mix starts in genes",
                "hook": "versus",
                "idea_source": "viral-shaped (a famous sports question answered with one chicken analogy) + unique angle "
                               "(the fibre mix and the sprint gene as a versus); lane human upgrades",
                "lane": "human upgrades", "role": "teacher", "explain": "versus",
                "role_visual": "Teacher Ved runs a class: a school running track with starting blocks and two pupils "
                               "(Dash the sprinter, Miles the distance runner), and his biology classroom with the "
                               "MUSCLE FIBRES chalkboard (SLOW vs FAST bundles), desks and the chicken lesson",
                "styles": ["blender-3d", "track-plates", "classroom-plates", "muscle-interior", "treat:thermal", "RS-06",
                           "hud", "tag", "stamp", "props", "comic"],
                "characters": ["ved", "extra"],
                "overrides": "one-off: Ved speaks at 1.22x (job voice speed) to meet the 2.6 words/s bar",
                "sources": SRC,
                "humour": {"trend": "'me after one flight of stairs' self-own caption format (evergreen US meme caption, "
                                    "bent to the white-meat lesson); dry side-eye",
                           "beat": "side_eye", "scene": 9},
                "claims": [
                    {"claim": "untrained people are roughly half slow / half fast twitch (~55% slow)", "tag": "PROVEN", "source": SRC[0]},
                    {"claim": "elite distance runners averaged ~79% slow-twitch fibres", "tag": "PROVEN", "source": SRC[0]},
                    {"claim": "a champion sprinter's muscle was 71% fast-twitch", "tag": "PROVEN", "source": SRC[1]},
                    {"claim": "~18% of people (white populations studied) make no alpha-actinin-3; 0 of 32 sprint Olympians lacked it", "tag": "PROVEN", "source": SRC[2]},
                    {"claim": "fibre mix comes from genes plus training", "tag": "PROVEN", "source": SRC[3]}]},
       "thumbnail": {"title": "SPRINT *VS* MARATHON", "title_y": 0.2, "title_size": 140, "max_w": 0.95, "blur": 4,
                     "glow": "#ffd25a", "glow_x": 0.5, "glow_y": 0.5, "glow_strength": 1.0, "bg_saturation": 1.2,
                     "tint": ["#7a1f1f", "#ff8a5c"], "tint_amount": 0.15,
                     "bg": [{"type": "image", "path": A + "plate_track_wide.png", "x": 0.5, "y": 0.5, "w": 1.15, "enter": "none"}],
                     "fg": [{"type": "image", "path": A + "drumstick.png", "x": 0.25, "y": 0.6, "w": 0.32, "enter": "none"},
                            {"type": "character", "id": "ved", "pose": "surprised", "x": 0.68, "y": 0.95, "h": 0.95, "enter": "none",
                             "acting": "none", "talk": False, "ground": False, "allow_outside_safe": True}]},
       "privacy": "public", "speaker": "ved", "voice": {"speed": 1.22}, "assets_script": J + "assets.py", "scenes": S}
json.dump(job, open(J + "job.json", "w"), indent=1, ensure_ascii=False)
print("scenes", len(S))
