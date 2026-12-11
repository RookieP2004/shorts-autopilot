"""2026-12-11-a: "Why did 2026 fly by?" (big-question, explained as a scale zoom: one day -> one year -> one life).
Captain Ved flies the year: his flight deck (seats, yokes, YEAR 2026 screen, sky over a cloud deck) and the memory
archive (the November library re-dressed: AGE 7 shelves packed with colourful books, AGE 40 shelves with a few grey ones,
ledger MEMORIES 2026). Lane: mind and psychology. Explains how memory shapes felt time, tells no one what to do.
Styles mixed: animated Blender shots (moving 3D: the push to the windshield with the clouds streaming past, a dolly from
the packed to the sparse shelves, the life cake with the gold slice), Ved + townspeople (a librarian, a commuter, a
traveller) on Blender plates, whole-scene treatments (xray on the brain line, toon on the routine, pixel on the comic
beat), RS-04 Flipboard (20% -> 2%), hud chips, tags, stamps, Blender prop cut-outs (books, cake), the comic beat.
Facts (verified 2026-12-11):
- Looking back, the brain judges how long a stretch lasted by how many new memories it formed; routine (familiar) days
  are barely encoded, so they shrink in hindsight (Scientific American, "Why does time seem to speed up with age?";
  Wittmann & Lenhoff 2005: 499 people aged 14-94; older people felt the last decade passed faster).
- Childhood/youth is full of firsts, so those years are over-represented in memory (Claudia Hammond, Time Warped).
- Holiday paradox (Claudia Hammond): a good holiday whizzes by, yet feels long when you look back.
- Proportional theory (Paul Janet, 1877): a year at 10 is 1/10 of your life, at 50 1/50 (Psychology Today; a theory).
Run after the assets exist: python jobs/2026-12-11-a/build_job.py
"""
import json, os, sys
sys.path.insert(0, os.getcwd())
from autopilot.stage import Stage

ID = "2026-12-11-a"
J = f"jobs/{ID}/"
A = J + "assets/"
SH = J + "shots/"
ST = {n: Stage(A + f"plate_{n}.json") for n in ("ck_wide", "ck_dash", "ck_low", "lib_wide", "lib_desk", "lib_low")}
OUT = {"libby": {"skin": "#c68a5e", "build": "slim", "hair": ["#5a3a22", "bun"],
                 "top": ["#2f5a7a", "jacket"], "bottom": ["#3a3530", "skirt"], "shoes": "#25262b", "necklace": "#f2b04a"},
       "commuter": {"skin": "#e0b48c", "build": "regular", "hair": ["#2a2320", "short"], "hat": ["bowler", "#2a2a30"],
                    "top": ["#5a6378", "jacket"], "bottom": ["#3a3f4e", "trousers"], "shoes": "#1d1d22",
                    "tie": "#7c2533", "bag": "#8a5a3c"},
       "traveller": {"skin": "#8a5a3c", "build": "regular", "hair": ["#1d1a18", "curly"], "hat": ["cap", "#ff8a5c"],
                     "top": ["#ffd25a", "tshirt"], "bottom": ["#2f5a7a", "trousers"], "shoes": "#ffffff",
                     "bag": "#c8322b"}}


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


def tag(t, y=0.21, at=0.2, x=0.5):
    """A short label line (display type, centred: the doc 'tag' draws tiny and left-anchored on Shorts)."""
    return txt(t, y, 56, enter="pop", at=at, x=x, stroke_width=5)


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
    """A clear camera move that never stops (lesson 12-08/12-10)."""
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


HEADSET = {"wear": "headset"}
P = {}          # Stage positions (printed below, checked before the first render: lesson 12-10)

S = []
# 0. hook (moving 3D): push to the windshield, clouds streaming past; the question on screen at frame 0
S.append({"pad": 0.14, "lead": 0.04, "say": "This is your captain. Twenty twenty-six just *flew* by.",
          "caption": "This is your captain. *2026* just flew by.", "caption_y": 0.5,
          "layers": [shot("a_hook.py", 3.4),
                     txt("WHERE DID *2026* GO?", 0.14, 118, enter="none")]})
# 1. flight deck wide: Captain Ved walks in between the seats (profile walk), headset on
S.append({"pad": 0.14, "lead": 0.04, "say": "Here's why. Your brain keeps no clock for the *past*.", "sfx": "whoosh",
          "caption_y": 0.74, "camera": cam(1.0, 1.08, (0.5, 0.5), (0.5, 0.52)),
          "layers": [plate("ck_wide"),
                     ved("ck_wide", 0.55, 0.35, [["explain", 0], ["point", 1.6]],
                         walk=[[0.0, 1.5, 0.2], [1.1, 0.55, 0.35]], rig_args=HEADSET, look_at=0.45)]})
# 2. x-ray of the moment: Ved close-up over the dash, the whole scene in x-ray
S.append({"pad": 0.14, "lead": 0.04, "say": "Looking back, it just counts new *memories*.",
          "treat": "xray", "transition": "zoomblur", "caption_y": 0.66, "sfx": "pop",
          "camera": cam(1.0, 1.1, (0.5, 0.45), (0.5, 0.42)),
          "layers": [plate("ck_dash", blur=6, keys=[{"t": 0, "scale": 1.1}, {"t": 3.0, "scale": 1.25}]),
                     close_ved([["think", 0], ["explain", 1.2]], turn=[[0.0, -20], [1.0, 0]])]})
# 3. the memory archive, wide: Ved walks in, Libby shelves a book
S.append({"pad": 0.14, "lead": 0.04, "say": "Every new memory is a book on the *shelf*.", "transition": "morph",
          "caption_y": 0.76, "camera": cam(1.0, 1.08, (0.5, 0.5), (0.5, 0.48)),
          "layers": [plate("lib_wide"),
                     person("lib_wide", "libby", 0.75, 3.6, [["hold", 0], ["give", 1.4]]),
                     ved("lib_wide", -0.35, 1.0, [["welcome", 0], ["point", 1.4]],
                         walk=[[0.0, -1.0, -0.4], [1.2, -0.35, 1.0]], look_at=0.62)]})
# 4. moving 3D: the dolly along the AGE 7 shelves, packed and bright
S.append({"pad": 0.14, "lead": 0.04, "say": "A kid's year is packed with *firsts*.", "sfx": "whoosh",
          "caption_y": 0.76,
          "layers": [shot("b_shelf.py", 3.4),
                     dict(hud("age 7", "green", at=0.0, text="FULL SHELF", y=0.45), exit="fade")]})
# 5. desk close: three bright books drop onto the ledger, one per first
S.append({"pad": 0.14, "lead": 0.04, "say": "First school, first snow, first *pet*.",
          "caption_y": 0.76, "sfx": "pop",
          "layers": [shot("d_firsts.py", 3.0)]})
# 6. archive low angle: Ved (hero low angle) - lots of books, a long year
S.append({"pad": 0.14, "lead": 0.04, "say": "Lots of books, so the year feels *long*.",
          "caption_y": 0.76, "camera": cam(1.04, 1.12, (0.5, 0.5), (0.48, 0.46)),
          "layers": [plate("lib_low"),
                     ved("lib_low", 0.15, 1.4, [["explain", 0], ["warm", 1.4]], angle="low", angle_amount=0.16)]})
# 7. toon: the commuter walks the same route again and again past Ved
S.append({"pad": 0.14, "lead": 0.04, "say": "But adult life? Same commute, same desk, same *lunch*.",
          "treat": "toon", "transition": "morph", "caption_y": 0.76,
          "camera": cam(1.0, 1.08, (0.5, 0.5), (0.5, 0.5)),
          "layers": [plate("lib_wide"),
                     person("lib_wide", "commuter", -0.6, 3.2, [["idle", 0]],
                            walk=[[0.0, -0.6, 3.2], [1.1, 0.6, 3.2], [1.4, 0.6, 3.2], [2.5, -0.6, 3.2], [2.8, -0.6, 3.2],
                                  [3.9, 0.6, 3.2]]),
                     ved("lib_wide", 0.55, 0.6, [["crossed", 0], ["shrug", 2.0]], look_at=0.45),
                     dict(hud("routine", "blue", at=0.4, text="REPEAT x 365", y=0.36), exit="fade")]})
# 8. over Ved's shoulder (back view) at the sparse AGE 40 shelves: filed as one book
S.append({"pad": 0.14, "lead": 0.04, "say": "Your brain files it all as one *book*.",
          "transition": "auto", "caption_y": 0.8, "camera": cam(1.06, 1.0, (0.56, 0.46), (0.5, 0.5)),
          "layers": [plate("lib_wide"),
                     ved("lib_wide", 0.35, -0.4, [["point", 0], ["explain", 1.6]], view="back"),
                     {"type": "stamp", "text": "FILED: ONE BOOK", "tone": "red", "angle": -6, "size": 70, "x": 0.5,
                      "y": 0.36, "at": 0.2, "sfx": "thud"}]})
# 9. comic beat (pixel): side-eye cut-away
S.append({"dur": 1.5, "captions": False, "treat": "pixel",
          "layers": [plate("ck_dash", blur=8, keys=[{"t": 0, "scale": 1.15}, {"t": 1.6, "scale": 1.32}]),
                     dict(close_ved([["side_eye", 0]]), acting="none")],
          "beat": {"kind": "side_eye", "at": 0.1, "dur": 1.35, "who": "ved",
                   "text": "me in December: it was *March* yesterday", "text_y": 0.2, "sfx": "scratch"}})
# 10. moving 3D: the life cake at age five, the gold slice lifts out
S.append({"pad": 0.14, "lead": 0.04, "say": "Plus, at five, one year is a fifth of your *life*.",
          "caption_y": 0.78, "sfx": "whoosh",
          "layers": [shot("c_cake.py", 3.4),
                     dict(hud("age 5: one year", "gold", at=0.9, text="= 20% OF LIFE", y=0.14), until=3.0, exit="fade")]})
# 11. RS-04 flipboard: at fifty, 20% clacks down to 2%
S.append({"pad": 0.14, "lead": 0.04, "say": "At fifty? Just *two* percent.",
          "transition": "zoom", "caption_y": 0.78, "min_dur": 2.7,
          "camera": cam(1.0, 1.1),
          "layers": [plate("ck_wide", blur=16, keys=[{"t": 0, "scale": 1.1}, {"t": 2.4, "scale": 1.3}, {"t": 4.0, "scale": 1.42}]),
                     {"type": "look", "look": "RS-04", "x": 0.5, "y": 0.36, "w": 0.92, "h": 0.4, "at": 0.0,
                      "sfx_gain": 0.5, "backdrop": "dim",
                      "props": {"from": 20, "to": 2, "suffix": "%", "label": "AGE 50: ONE YEAR OF LIFE", "tone": "gold"}},
                     tag("THEORY: P. JANET, 1877", y=0.6, at=0.3)]})
# 12. flight deck low angle: the holiday paradox; Captain Ved from below (hero angle), the overhead panel above him
S.append({"pad": 0.14, "lead": 0.04, "say": "It's why a new trip flies by, but feels long looking *back*.",
          "caption_y": 0.74, "sfx": "whoosh", "camera": cam(1.0, 1.08, (0.5, 0.5), (0.46, 0.5)),
          "layers": [plate("ck_low"),
                     dict(close_ved([["explain", 0], ["point", 1.4], ["smirk", 3.0]]), x=0.6, y=0.84,
                          h=1.0, angle="low", angle_amount=0.15, look_at=0.3),
                     tag("THE HOLIDAY PARADOX", y=0.14, at=0.2)]})
# 13. payoff: flight deck wide, captain's announcement
S.append({"pad": 0.14, "lead": 0.04, "say": "Want a longer twenty twenty-seven? Fill it with *firsts*.",
          "caption": "Want a longer *2027?* Fill it with firsts.", "caption_y": 0.76, "min_dur": 2.8,
          "camera": cam(1.08, 1.0, (0.5, 0.5), (0.5, 0.5), t=3.4),
          "layers": [plate("ck_wide"),
                     person("ck_wide", "traveller", -0.45, 0.1, [["idle", 0], ["cheer", 1.4]], hops=[[1.5, 0.05, 0.4]]),
                     ved("ck_wide", 0.55, 0.35, [["crossed", 0], ["smirk", 1.8]], rig_args=HEADSET, look_at=0.2),
                     {"type": "stamp", "text": "MORE FIRSTS", "tone": "gold", "angle": -6, "size": 80, "x": 0.5,
                      "y": 0.14, "at": 1.4, "sfx": "thud"}]})

SRC = ["https://www.scientificamerican.com/article/why-does-time-seem-to-speed-up-with-age/",
       "https://www.themarginalian.org/2013/07/15/time-warped-claudia-hammond/",
       "https://www.psychologytoday.com/us/blog/out-of-the-darkness/201107/why-does-time-seem-to-pass-at-different-speeds"]
job = {"id": ID, "title": "Why did 2026 fly by so fast? ✈️",
       "description": "Your brain doesn't keep a clock for the past. When you look back, it judges how long a stretch "
                      "lasted by how many new memories it laid down. A kid's year is packed with firsts (first school, "
                      "first snow, first pet), so it fills the shelf and feels long. An adult's year is mostly routine, "
                      "and familiar days are barely stored, so in hindsight the whole year shrinks. Psychologist Claudia "
                      "Hammond calls one version of this the holiday paradox: a good trip whizzes by, yet feels long when "
                      "you look back. There's also an older idea, Paul Janet's proportional theory (1877): at five, one "
                      "year is a fifth of your life; at fifty, one fiftieth. In a 2005 survey of 499 people aged 14 to 94 "
                      "(Wittmann & Lenhoff), older people felt the last decade had passed faster.\n\n"
                      "Sources: Scientific American, \"Why does time seem to speed up with age?\"; Claudia Hammond, "
                      "Time Warped; Psychology Today, \"Why does time seem to pass at different speeds?\".",
       "tags": ["why time flies", "time perception", "why time goes faster as you get older", "holiday paradox",
                "memory", "psychology", "brain", "2026", "end of year", "explained"],
       "hashtags": ["#psychology", "#brain"],
       "instagram": {"hashtags": ["#psychology", "#timeflies", "#brainfacts", "#memory", "#explained"]},
       "meta": {"format": "big-question",
                "topic": "why the year flies by: looking back, the brain measures time by new memories; kids' years are "
                         "full of firsts (long), adult routine is barely stored (short); holiday paradox (Hammond); "
                         "proportional theory (Janet 1877): a year is 1/5 of life at 5, 1/50 at 50; Wittmann & Lenhoff "
                         "2005 (499 people, 14-94); payoff 'fill 2027 with firsts'",
                "hook": "question",
                "idea_source": "trending (end of year, 'where did 2026 go') + viral-shaped (a feeling everyone has, made "
                               "simple with a bookshelf); lane mind and psychology",
                "lane": "mind and psychology", "role": "pilot", "explain": "scale zoom",
                "role_visual": "Captain Ved (headset) on his flight deck: two seats, yokes, thrust levers, a YEAR 2026 "
                               "screen at 95%, sky over a cloud deck; he makes the captain's announcements",
                "styles": ["blender-3d", "cockpit-plates", "archive-plates", "memory-shelves", "treat:xray", "treat:toon", "treat:pixel",
                           "RS-04", "hud", "tag", "stamp", "props", "comic"],
                "characters": ["ved", "extra"],
                "overrides": "one-off: Ved speaks at 1.22x (job voice speed) to meet the 2.6 words/s bar",
                "sources": SRC,
                "humour": {"trend": "'me in December: it was March yesterday' end-of-year self-own caption (US year-end "
                                    "posts this week; this week's rising TikTok formats, e.g. 'Losing our baby faces "
                                    "together', didn't fit cleanly); dry side-eye",
                           "beat": "side_eye", "scene": 9},
                "claims": [
                    {"claim": "looking back, the brain judges elapsed time by how many new memories formed", "tag": "PROVEN (research consensus)", "source": SRC[0]},
                    {"claim": "childhood/youth full of firsts, over-represented in memory", "tag": "THEORY (well supported)", "source": SRC[1]},
                    {"claim": "holiday paradox: a trip flies by yet feels long looking back", "tag": "THEORY", "source": SRC[1]},
                    {"claim": "proportional theory: a year is 1/5 of life at 5, 1/50 at 50 (Janet 1877)", "tag": "THEORY", "source": SRC[2]},
                    {"claim": "499 people aged 14-94: older people felt the last decade passed faster", "tag": "PROVEN", "source": SRC[0]}]},
       "thumbnail": {"title": "WHERE DID *2026* GO?", "title_y": 0.2, "title_size": 140, "max_w": 0.95, "blur": 4,
                     "glow": "#ffd25a", "glow_x": 0.5, "glow_y": 0.5, "glow_strength": 1.0, "bg_saturation": 1.2,
                     "tint": ["#1c3f73", "#ff8a5c"], "tint_amount": 0.15,
                     "bg": [{"type": "image", "path": A + "plate_ck_wide.png", "x": 0.5, "y": 0.5, "w": 1.15, "enter": "none"}],
                     "fg": [{"type": "image", "path": A + "cake.png", "x": 0.27, "y": 0.62, "w": 0.4, "enter": "none"},
                            {"type": "character", "id": "ved", "pose": "surprised", "x": 0.68, "y": 0.95, "h": 0.95, "enter": "none",
                             "acting": "none", "talk": False, "ground": False, "allow_outside_safe": True,
                             "rig_args": HEADSET}]},
       "privacy": "public", "speaker": "ved", "voice": {"speed": 1.22}, "assets_script": J + "assets.py", "scenes": S}
json.dump(job, open(J + "job.json", "w"), indent=1, ensure_ascii=False)
print("scenes", len(S))
for i, s in enumerate(S):
    for L in s["layers"]:
        if L.get("type") == "character" and L.get("ground", True) is not False:
            print(i, L["id"], (L.get("rig_args", {}).get("outfit") or {}).get("top", [""])[0], L["x"], L["y"], L["h"])
