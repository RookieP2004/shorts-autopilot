"""2026-12-06-a: "Why do crowds freeze when smoke fills the room?" (myth-bust: 'bystanders just don't care').
Lane: mind and psychology. Ved's role: mayor (sash, town-hall podium, the townspeople as the crowd).
Explain mode: analogy demo (a room of people who each use everyone else's face as their alarm).
Styles: scene3d town hall + scene3d waiting room (moving camera), smoke overlays, hud counter, RS-03 Balance, stamp, tag, comic.
Facts (verified 2026-12-06):
- Latane & Darley 1968: smoke pumped through a vent into a waiting room while students filled in a questionnaire.
  Alone: 75% reported the smoke quickly; with two passive (calm) others: 10%, even though smoke obscured the room and they
  coughed, rubbed their eyes and opened the window (Dimsdale, Yale Univ. Press; Wikipedia 'Bystander effect').
Run: python jobs/2026-12-06-a/build_job.py
"""
import json, os, sys
sys.path.insert(0, os.getcwd())
ID = "2026-12-06-a"
J = f"jobs/{ID}/"
SRC = ["https://yalebooks.yale.edu/?p=6721",
       "https://en.wikipedia.org/wiki/Bystander_effect",
       "https://www.simplypsychology.org/kitty-genovese.html"]


def txt(t, y, size=100, **k):
    return {"type": "text", "text": t, "font": "display", "x": 0.5, "y": y, "size": size, "max_w": 0.88,
            "stroke": "#1a1410", "stroke_width": 7, **k}


def tag(t, y=0.2, at=0.4, x=0.08, **k):
    return {"type": "tag", "text": t, "x": x, "y": y, "at": at, "size": 60, **k}


def ved(acting, x=0.5, y=0.97, h=0.55, wear=None, **k):
    d = {"type": "character", "id": "ved", "pose": acting[0][0], "x": x, "y": y, "h": h, "enter": "none",
         "acting": acting, "allow_outside_safe": True, **k}
    if wear:
        d["rig_args"] = {"wear": wear}
    return d


def close_ved(acting, wear=None, **k):
    return ved(acting, x=0.5, y=0.8, h=1.06, ground=False, wear=wear, **k)


SMOKE = ("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 600 600'><defs><radialGradient id='g'>"
         "<stop offset='0' stop-color='#7d838b' stop-opacity='0.95'/><stop offset='1' stop-color='#7d838b' stop-opacity='0'/>"
         "</radialGradient></defs>"
         "<circle cx='300' cy='330' r='250' fill='url(#g)'/><circle cx='170' cy='250' r='170' fill='url(#g)'/>"
         "<circle cx='430' cy='230' r='180' fill='url(#g)'/><circle cx='300' cy='140' r='150' fill='url(#g)'/></svg>")


def smoke(x, y, w, at=0.0, o=0.20, grow=1.5, rise=0.18, dur=3.0):
    return {"type": "image", "svg": SMOKE, "x": x, "y": y, "w": w, "at": at, "enter": "none", "blur": 10,
            "keys": [{"t": 0, "opacity": 0.0, "scale": 0.5, "y": y},
                     {"t": min(1.0, dur / 3), "opacity": min(0.9, o * 1.3), "scale": 0.5 + (grow - 0.5) * 0.4},
                     {"t": dur, "opacity": min(0.95, o * 1.9), "scale": grow, "y": y - rise}]}


def person(x, z, color, legs="#3a3e48", rot=180, **k):
    return {"shape": "person", "pos": [x, 0, z], "rot": [0, rot, 0], "color": color, "legs": legs, **k}


COLORS = ["#7c2533", "#3c6e70", "#d9a441", "#34425c", "#6b4f8a", "#4f7a3a", "#b5532f", "#2f5f8f"]


def hall(cam, extra=None, rows=((3, 5), (1.8, 6), (0.6, 7)), seed=0):
    """The town hall seen from the stage: rows of townspeople facing the podium, exit sign on the far wall."""
    objs = [{"shape": "plane", "w": 40, "d": 40, "color": "#b98a5a", "pos": [0, 0, 0]},
            {"shape": "box", "size": [26, 8, 0.4], "pos": [0, 4, 11], "color": "#e0d2ae"},
            {"shape": "box", "size": [0.4, 8, 24], "pos": [-11, 4, 2], "color": "#d6c59b"},
            {"shape": "box", "size": [0.4, 8, 24], "pos": [11, 4, 2], "color": "#d6c59b"},
            {"shape": "box", "size": [1.6, 0.6, 0.12], "pos": [6.5, 3.4, 10.7], "color": "#2e9e5b"},
            {"shape": "box", "size": [1.7, 2.4, 0.12], "pos": [6.5, 1.2, 10.7], "color": "#7a5a3a"},
            {"shape": "box", "size": [2.4, 2.6, 0.12], "pos": [-5, 4.2, 10.7], "color": "#a9d6e8"},
            {"shape": "box", "size": [2.4, 2.6, 0.12], "pos": [0, 4.2, 10.7], "color": "#a9d6e8"}]
    n = 0
    for z, cnt in rows:
        for i in range(cnt):
            x = (i - (cnt - 1) / 2) * 2.1 + (0.3 if int(z * 10) % 2 else -0.2)
            objs.append(person(x, z + 4.0, COLORS[(i + n + seed) % len(COLORS)], phase=(i * 0.7 + n)))
            n += 1
    return {"type": "scene3d", "enter": "none", "sky": ["#eadfc6", "#e6d8b8"],
            "fog": {"color": "#d8cfb8", "near": 16, "far": 60, "max": 0.5}, "light": [0.3, -0.7, 0.65], "camera": cam, "objects": objs + (extra or [])}


def room(cam, people, extra=None):
    """The 1968 waiting room: plain walls, a table with a questionnaire, a vent that smokes."""
    objs = [{"shape": "plane", "w": 20, "d": 20, "color": "#cbbd9c", "pos": [0, 0, 0]},
            {"shape": "box", "size": [12, 5, 0.3], "pos": [0, 2.5, 4], "color": "#e6dcc3"},
            {"shape": "box", "size": [0.3, 5, 10], "pos": [-6, 2.5, 0], "color": "#ddd1b4"},
            {"shape": "box", "size": [0.3, 5, 10], "pos": [6, 2.5, 0], "color": "#ddd1b4"},
            {"shape": "box", "size": [1.0, 0.55, 0.12], "pos": [2.2, 2.7, 3.8], "color": "#6b6f76"},
            {"shape": "box", "size": [1.7, 0.08, 0.9], "pos": [-2.2, 0.75, 2.4], "color": "#7a5a3a"},
            {"shape": "box", "size": [0.1, 0.75, 0.1], "pos": [-2.9, 0.37, 2.1], "color": "#5a3d29"},
            {"shape": "box", "size": [0.1, 0.75, 0.1], "pos": [-1.5, 0.37, 2.1], "color": "#5a3d29"},
            {"shape": "box", "size": [0.1, 0.75, 0.1], "pos": [-2.9, 0.37, 2.7], "color": "#5a3d29"},
            {"shape": "box", "size": [0.1, 0.75, 0.1], "pos": [-1.5, 0.37, 2.7], "color": "#5a3d29"},
            {"shape": "box", "size": [1.5, 2.2, 0.1], "pos": [-4.2, 1.1, 3.8], "color": "#7a5a3a"},
            {"shape": "box", "size": [1.6, 1.4, 0.1], "pos": [4.3, 2.2, 3.8], "color": "#a9d6e8"}]
    return {"type": "scene3d", "enter": "none", "sky": ["#e6dcc3", "#d8ccaa"],
            "fog": {"color": "#d8ccaa", "near": 10, "far": 40, "max": 0.4}, "light": [0.3, -0.7, 0.65], "camera": cam, "objects": objs + people + (extra or [])}


S = []
# 0. hook at frame 0: the hall full of still people, Ved the mayor in front, smoke rising behind
S.append({"say": "Smoke fills the room. Nobody moves.", "lead": 0.1, "caption_y": 0.74,
          "layers": [hall({"pos": [0, 2.0, -3.5], "target": [0, 1.5, 4], "fov": 52, "move": {"to": [0, 2.0, -7.0], "dur": 3.0}}),
                     smoke(0.5, 0.38, 1.5, o=0.35, dur=3.0),
                     ved([["surprised", 0], ["explain", 0.9]], x=0.5, y=0.7, h=0.44, wear="sash"),
                     txt("SMOKE. *NOBODY* MOVES.", 0.17, 100, enter="none")]})
# 1. the myth
S.append({"say": "Not because they don't care at all.", "min_dur": 2.1, "caption_y": 0.74, "transition": "whip",
          "layers": [hall({"pos": [-3, 1.6, -1], "target": [1, 1.5, 4.5], "fov": 46, "move": {"to": [-1.5, 1.6, -1.6], "dur": 2.4}}, seed=3),
                     smoke(0.5, 0.45, 1.5, o=0.30, dur=2.4),
                     txt("MYTH: THEY DON'T *CARE*", 0.17, 88, enter="none")]})
# 2. 1968 experiment: the waiting room with the vent
S.append({"say": "They pumped smoke into a waiting room.",
          "caption": "They pumped *smoke* into a waiting room.", "transition": "whip", "caption_y": 0.74,
          "layers": [room({"pos": [-3.2, 2.0, -5.5], "target": [0.5, 1.7, 2.5], "fov": 50, "move": {"to": [-1.6, 2.0, -4.6], "dur": 3.4}},
                          [person(-0.8, 1.2, "#d9a441", rot=170), person(1.6, 1.8, "#ffffff", legs="#3a3e48", rot=190)]),
                     smoke(0.78, 0.3, 0.9, at=0.5, o=0.38, grow=1.4, rise=0.0, dur=3.0),
                     tag("1968 EXPERIMENT", y=0.16, at=0.4)]})
# 3. alone: 75%
S.append({"say": "Alone, seventy-five percent reported it, fast.", "caption": "Alone, *75 percent* reported it, fast.",
          "caption_y": 0.74,
          "layers": [room({"pos": [-1.2, 1.8, -5.0], "target": [0.3, 1.5, 2.0], "fov": 46, "move": {"to": [-0.4, 1.8, -4.2], "dur": 2.6}},
                          [person(0.3, 0.9, "#d9a441", rot=165, action="point")]),
                     smoke(0.78, 0.3, 1.0, o=0.40, grow=1.6, rise=0.05, dur=2.6),
                     {"type": "hud", "label": "ALONE: REPORTED IT", "to": 75, "suffix": "%", "x": 0.5, "y": 0.14, "at": 0.3,
                      "count_dur": 1.3, "enter": "pop", "sfx": "click", "sfx_gain": 0.5, "tone": "green", "indian": False}]})
# 4. with two calm strangers
S.append({"say": "With two calm strangers?", "min_dur": 2.0, "caption_y": 0.74, "transition": "whip",
          "layers": [room({"pos": [0.5, 1.9, -5.6], "target": [0, 1.5, 2.2], "fov": 48, "move": {"to": [0.0, 1.9, -4.6], "dur": 1.9}},
                          [person(0.0, 0.9, "#d9a441", rot=180), person(-1.5, 1.7, "#3c6e70", rot=160), person(1.5, 1.7, "#7c2533", rot=200)]),
                     smoke(0.78, 0.3, 1.0, o=0.42, grow=1.7, rise=0.05, dur=1.9),
                     tag("2 CALM ACTORS", y=0.17, at=0.2, size=56)]})
# 5. only 10% (RS-03 Balance alone vs with others)
S.append({"say": "Only ten percent.", "caption": "Only *10 percent*.", "min_dur": 2.0, "caption_y": 0.8,
          "layers": [room({"pos": [0, 1.9, -5.2], "target": [0, 1.5, 2.2], "fov": 48, "orbit": 16},
                          [person(0.0, 0.9, "#d9a441", rot=180), person(-1.5, 1.7, "#3c6e70", rot=160), person(1.5, 1.7, "#7c2533", rot=200)]),
                     smoke(0.5, 0.35, 1.4, o=0.45, grow=1.9, rise=0.08, dur=3.0),
                     {"type": "look", "look": "RS-03", "x": 0.5, "y": 0.4, "w": 0.94, "h": 0.62, "at": 0.0,
                      "props": {"title": "WHO REPORTED THE SMOKE", "backdrop": "dim",
                                "left": {"label": "ALONE", "value": 75, "unit": "%"},
                                "right": {"label": "2 CALM OTHERS", "value": 10, "unit": "%"},
                                "verdict": "FROZEN ROOM"}}]})
# 6. they coughed, rubbed their eyes, even opened the window
S.append({"say": "They coughed, rubbed their eyes, even opened the window.", "caption_y": 0.74, "transition": "cut",
          "layers": [room({"pos": [1.8, 1.9, -4.4], "target": [0.8, 1.6, 2.5], "fov": 44, "move": {"to": [1.2, 1.9, -3.6], "dur": 3.4}},
                          [person(0.9, 1.2, "#d9a441", rot=170, action="point")]),
                     smoke(0.5, 0.42, 1.6, o=0.45, grow=2.0, rise=0.1, dur=3.4),
                     tag("THEY NOTICED. THEY WORRIED.", y=0.16, at=0.4, size=54)]})
# 7. comic beat: Ved side-eyes in front of the moving hall
S.append({"say": "", "dur": 0.1, "captions": False, "transition": "cut",
          "layers": [hall({"pos": [0, 2.0, -3.5], "target": [0, 1.5, 4], "fov": 52, "move": {"to": [0, 2.0, -6.0], "dur": 1.6}}, seed=2),
                     close_ved([["serious", 0]])],
          "beat": {"kind": "side_eye", "at": 0.05, "text": "everyone, checking if everyone else is panicking:", "text_y": 0.22}})
# 8. they were checking each other
S.append({"say": "They weren't calm. They were checking each other.", "caption": "They weren't calm. They were *checking each other*.",
          "caption_y": 0.74, "transition": "whip",
          "layers": [room({"pos": [0, 4.6, -4.2], "target": [0, 1.0, 1.4], "fov": 50, "orbit": 22},
                          [person(0.0, 0.8, "#d9a441", rot=200), person(-1.5, 1.6, "#3c6e70", rot=140), person(1.5, 1.6, "#7c2533", rot=220)]),
                     smoke(0.5, 0.35, 1.3, o=0.35, grow=1.5, rise=0.05, dur=3.0),
                     txt("READING THE *ROOM*", 0.14, 100, enter="none")]})
# 9. nobody looks scared, so it must be fine (cream card of three faces)
FACE = ("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 600 360'>"
        "<rect x='6' y='6' width='588' height='348' rx='24' fill='#f6eedb' stroke='#d6c29a' stroke-width='5'/>"
        + "".join(f"<circle cx='{cx}' cy='190' r='62' fill='#f3d3a8' stroke='#2b2118' stroke-width='6'/>"
                  f"<circle cx='{cx - 20}' cy='178' r='7' fill='#2b2118'/><circle cx='{cx + 20}' cy='178' r='7' fill='#2b2118'/>"
                  f"<line x1='{cx - 22}' y1='222' x2='{cx + 22}' y2='222' stroke='#2b2118' stroke-width='6' stroke-linecap='round'/>"
                  f"<rect x='{cx - 70}' y='34' width='140' height='54' rx='20' fill='#ffffff' stroke='#2b2118' stroke-width='4'/>"
                  f"<text x='{cx}' y='72' font-family='Anton, sans-serif' font-size='34' text-anchor='middle' fill='#c0392b'>FINE?</text>"
                  for cx in (110, 300, 490)) + "</svg>")
S.append({"say": "Nobody looks scared, so everyone decides it's fine.", "caption_y": 0.76, "transition": "push",
          "layers": [{"type": "image", "path": "assets/bg/study.svg", "x": 0.5, "y": 0.5, "w": 1.0, "enter": "none", "blur": 8},
                     {"type": "image", "svg": FACE, "x": 0.5, "y": 0.32, "w": 0.9, "at": 0.1, "enter": "pop", "sfx": "pop"},
                     ved([["point", 0], ["explain", 1.4]], x=0.5, y=0.99, h=0.5)]})
# 10. everyone is everyone else's evidence
S.append({"say": "Each person is everyone else's evidence.", "caption_y": 0.74, "transition": "whip",
          "layers": [hall({"pos": [0, 5.0, -2.5], "target": [0, 1.2, 4], "fov": 52, "orbit": -14, "dolly": [1.0, 0.8]}, seed=5),
                     smoke(0.5, 0.45, 1.6, o=0.25, dur=3.0),
                     {"type": "hud", "label": "PEOPLE WHO LOOK ALARMED", "to": 0, "from": 12, "suffix": "", "x": 0.5, "y": 0.14, "at": 0.4,
                      "count_dur": 1.5, "enter": "pop", "sfx": "click", "sfx_gain": 0.5, "tone": "red", "indian": False}]})
# 11. say it first
S.append({"say": "So when something feels wrong, say it *first*.", "caption_y": 0.76, "transition": "whip",
          "layers": [hall({"pos": [0, 1.9, -4.5], "target": [0, 1.6, 4], "fov": 50, "move": {"to": [0, 1.9, -3.2], "dur": 2.8}}, seed=1),
                     ved([["point", 0], ["explain", 1.2]], x=0.5, y=0.99, h=0.6),
                     {"type": "stamp", "text": "SAY IT FIRST", "tone": "green", "angle": -6, "size": 88, "x": 0.5, "y": 0.17,
                      "at": 0.5, "sfx": "thud"}]})
# 12. payoff
S.append({"say": "So be the smoke alarm.", "caption": "So be the *smoke alarm*.", "caption_y": 0.78, "transition": "whip",
          "camera": {"keys": [{"t": 0, "zoom": 1.08, "focus": [0.5, 0.5]}, {"t": 2.0, "zoom": 1.0, "focus": [0.5, 0.5]}]},
          "layers": [{"type": "image", "path": "assets/bg/study.svg", "x": 0.5, "y": 0.5, "w": 1.0, "enter": "none", "blur": 6},
                     close_ved([["smirk", 0], ["explain", 0.8]], wear="sash")]})

KINDS = [([1.0, 1.09], [0.5, 0.5], [0.5, 0.5]), ([1.08, 1.0], [0.5, 0.5], [0.5, 0.5]),
         ([1.05, 1.05], [0.46, 0.5], [0.54, 0.5]), ([1.05, 1.05], [0.5, 0.46], [0.5, 0.54])]
for _i, _sc in enumerate(S):
    if "camera" not in _sc:
        z, f0, f1 = KINDS[_i % 4]
        _sc["camera"] = {"keys": [{"t": 0, "zoom": z[0], "focus": f0}, {"t": 2.5, "zoom": z[1], "focus": f1}]}

DESC = ("In 1968 psychologists Bibb Latane and John Darley pumped smoke into a waiting room. Students alone reported it "
        "75% of the time; with two calm strangers who ignored it, only 10% did, even while coughing and rubbing their eyes. "
        "People weren't apathetic: each one was reading everyone else's calm as proof it was fine. If something feels "
        "wrong, be the first to say so.\n\nSources: Yale University Press (Dimsdale); Wikipedia: Bystander effect.")
job = {"id": ID, "title": "Why do crowds freeze when smoke fills the room? 🚨", "description": DESC,
       "tags": ["bystander effect", "psychology", "social psychology", "Latane and Darley", "smoke experiment", "crowd behavior",
                "pluralistic ignorance", "why people freeze", "explained", "science"],
       "hashtags": ["#psychology", "#bystandereffect"],
       "instagram": {"hashtags": ["#psychology", "#bystandereffect", "#socialpsychology", "#psychologyfacts", "#explained"]},
       "meta": {"format": "myth-bust", "topic": "bystander effect: Latane & Darley 1968 smoke-filled room; alone 75% reported, "
                "with two calm others 10%; people read each other's calm (pluralistic ignorance), not apathy",
                "hook": "myth-bust", "idea_source": "backlog-free: viral-shaped (a famous experiment made simple) + unique "
                "(the reason is not apathy); lane mind and psychology",
                "lane": "mind and psychology", "role": "mayor", "explain": "analogy demo",
                "role_visual": "Ved wears the mayor's sash in the town hall, facing the townspeople crowd",
                "styles": ["scene3d town hall", "scene3d waiting room", "smoke overlay", "RS-03", "hud", "stamp", "tag", "comic"],
                "characters": ["ved"], "sources": SRC,
                "overrides": "one-off: Ved speaks at 1.22x (job voice speed) to meet the 2.6 words/s bar",
                "humour": {"trend": "timeless dry reaction (no current meme fit)", "beat": "side_eye", "scene": 7},
                "claims": [{"claim": "1968 Latane & Darley: alone 75% reported smoke; with two passive others 10%", "tag": "PROVEN", "source": SRC[0]},
                           {"claim": "participants coughed, rubbed their eyes and opened the window", "tag": "PROVEN", "source": SRC[0]},
                           {"claim": "reason: each reads the others' calm as a sign it is fine (social proof / pluralistic ignorance)", "tag": "THEORY", "source": SRC[1]}]},
       "thumbnail": {"title": "WHY CROWDS *FREEZE*", "title_y": 0.16, "title_size": 150, "max_w": 0.95, "blur": 3,
                     "glow": "#f2b04a", "glow_x": 0.5, "glow_y": 0.6, "glow_strength": 1.1, "bg_saturation": 1.2,
                     "tint": ["#3a3e48", "#b5532f"], "tint_amount": 0.3,
                     "bg": [hall({"pos": [0, 2.0, -3.5], "target": [0, 1.5, 4], "fov": 52}), smoke(0.5, 0.4, 1.6, o=0.40, dur=0.1)],
                     "fg": [dict(ved([["surprised", 0]], x=0.5, y=0.95, h=0.95, ground=False, wear="sash"), acting="none", talk=False)]},
       "privacy": "public", "speaker": "ved", "voice": {"speed": 1.22}, "style_override": {"scene_pad": 0.0, "scene_lead": 0.0}, "scenes": S}
json.dump(job, open(J + "job.json", "w"), indent=1, ensure_ascii=False)
print("scenes", len(S))
