"""2026-12-28-a: "Walking through a door makes you forget" (big-question; inventor Ved runs the doorway test).
Lane: mind and psychology. Explain mode: case file (the clue: Maya forgets the spoon one step into the kitchen; the
suspect: the doorway; the test: Ved's door rig; the reveal: event boundaries; the catch: a busy mind).
Built from the November reference builds jobs/2026-11-29-a / 2026-11-30-a (assets.py + build_job.py): dressed Blender
sets (the Christmas living room with a real doorway onto a tiled kitchen: lr_wide / lr_door / kit_wide / kit_back
plates; inventor Ved's workshop with the test door rig: ws_wide / ws_rig / ws_low), Blender cut-outs (spoon, door),
townsperson Maya acting the story, Ved in the sets.
Styles mixed: animated Blender shots (moving 3D: walking through the doorway into the kitchen; gliding through the test
door between two tables; the door swinging shut from inside the kitchen), plates with Ved and Maya, whole-scene
treatments (newsreel on the 2011 experiment, woodcut on the 'new chapter' beat), RS-13 Whiteboard, hud chips, a stamp,
the comic beat.
Facts (verified 2026-12-28):
- Radvansky, Krawietz & Tamplin (Notre Dame), Quarterly Journal of Experimental Psychology 2011: people carrying objects
  between tables forgot more (slower, less accurate) after walking through a doorway than after the same distance in one
  room; in virtual rooms and in real rooms with objects in boxes (Scientific American; BPS Research Digest).
- Explanation: the mind keeps "event models"; a doorway is an event boundary where the old one is filed away.
- McFadyen et al. (UCL / Bond), BMC Psychology 2021: in VR, doorways alone did not cause forgetting (29 people); with a
  demanding counting task added (45 people) the doorway effect appeared: it hits when working memory is busy.
Run after the assets exist: python jobs/2026-12-28-a/build_job.py
"""
import json, os, sys
sys.path.insert(0, os.getcwd())
from autopilot.stage import Stage

ID = "2026-12-28-a"
J = f"jobs/{ID}/"
A = J + "assets/"
SH = J + "shots/"
PL = ("lr_wide", "lr_door", "kit_wide", "kit_back", "ws_wide", "ws_rig", "ws_low")
ST = {n: Stage(A + f"plate_{n}.json") for n in PL if os.path.exists(A + f"plate_{n}.json")}
OUT = {"maya": {"skin": "#c98e62", "build": "slim", "hair": ["#2a1d17", "bun"],
                "top": ["#7a4fa0", "tshirt"], "bottom": ["#2f4a6a", "trousers"], "shoes": "#f6efe2"},
       "leo": {"skin": "#e3b48e", "build": "regular", "hair": ["#7a4a2a", "short"], "hat": ["cap", "#2f8a52"],
               "top": ["#f2b04a", "shirt"], "bottom": ["#3a3530", "trousers"], "shoes": "#3a2a20", "apron": "#5e3f2a"}}
GOG = {"wear": "goggles"}


def plate(name, blur=0, **k):
    return {"type": "image", "path": A + f"plate_{name}.png", "x": 0.5, "y": 0.5, "w": 1.0, "enter": "none", "blur": blur, **k}


def sprite(name, x, y, w, **k):
    return {"type": "image", "path": A + name + ".png", "x": x, "y": y, "w": w, "enter": k.pop("enter", "none"), **k}


def shot(script, dur, samples=10, res=0.42):
    return {"dur": dur, "type": "blender", "script": SH + script, "x": 0.5, "y": 0.5, "w": 1.0, "h": 1.0, "enter": "none",
            "fps": 15, "res": res, "samples": samples}


def txt(t, y, size=92, **k):
    return {"type": "text", "text": t, "font": "display", "x": 0.5, "y": y, "size": size, "max_w": 0.88,
            "stroke": "#0b0f12", "stroke_width": 7, **k}


def hud(label, tone, text, at=0.4, y=0.21, **k):
    return {"type": "hud", "label": label, "x": 0.5, "y": y, "at": at, "enter": "pop", "sfx": "click",
            "sfx_gain": 0.5, "tone": tone, "text": text, "indian": False, **k}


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


P = dict(pad=0.05, lead=0.03)
S = []
# 0. hook (moving 3D): walking from the living room through the doorway into the kitchen
S.append({**P, "say": "Walk through a *door*, and you *forget*. Scientists *tested* it.", "caption_y": 0.8,
          "layers": [shot("a_hook.py", 4.6), txt("DOORS MAKE YOU *FORGET*", 0.17, 116, enter="none")]})
# 1. living room wide: Maya gets up from the sofa and heads for the doorway
S.append({**P, "say": "Maya gets up for one thing: a *spoon*.", "transition": "auto", "sfx": "whoosh", "caption_y": 0.8,
          "camera": cam(1.0, 1.13, (0.45, 0.55), (0.4, 0.55), t=1.6),
          "layers": [plate("lr_wide"),
                     person("lr_wide", "maya", 0.3, 1.7, [["explain", 0], ["point", 0.9]],
                            walk=[[0.0, 0.3, 1.7], [1.8, -0.9, 2.75]]),
                     hud("Maya's mission", "gold", "ONE SPOON", at=0.5, y=0.21)]})
# 2. kitchen, looking back at the doorway: she walks in... and stops
S.append({**P, "say": "In the kitchen, the spoon is *gone*.", "transition": "auto", "caption_y": 0.8,
          "camera": cam(1.0, 1.13, (0.5, 0.55), (0.5, 0.52), t=1.3),
          "layers": [plate("kit_back"),
                     person("kit_back", "maya", -1.0, 3.0, [["idle", 0], ["shrug", 1.0]],
                            walk=[[0.0, -1.0, 3.0], [0.9, -1.2, 4.3]])]})
# 3. comic beat: side-eye cut-away
S.append({"dur": 1.2, "transition": "cut", "captions": False,
          "layers": [plate("lr_door", blur=10, keys=[{"t": 0, "scale": 1.2}, {"t": 1.6, "scale": 1.26}]),
                     dict(close_ved([["side_eye", 0]]), acting="none", y=0.98)],
          "beat": {"kind": "side_eye", "at": 0.1, "dur": 1.05, "who": "ved",
                   "text": "standing in the kitchen like a *loading screen*", "text_y": 0.2, "sfx": "scratch"}})
# 4. close-up in the workshop: inventor Ved (goggles) names the suspect
S.append({**P, "say": "You're not losing it. It's the *doorway*.", "transition": "auto", "sfx": "whoosh", "caption_y": 0.8,
          "camera": cam(1.04, 1.17, (0.5, 0.5), (0.5, 0.47), t=1.4),
          "layers": [plate("ws_rig", blur=10, keys=[{"t": 0, "scale": 1.08}, {"t": 2.5, "scale": 1.16}]),
                     dict(close_ved([["serious", 0], ["point", 0.9]]), x=0.6, y=0.98, h=1.04, look_at=0.25, rig_args=GOG)]})
# 5. newsreel, workshop wide: the 2011 experiment; Leo carries a box, Ved walks in
S.append({**P, "say": "In 2011, scientists ran a *test*.", "treat": "newsreel",
          "transition": "morph", "sfx": "whoosh", "caption_y": 0.8, "camera": cam(1.0, 1.13, (0.55, 0.56), (0.58, 0.54), t=1.2),
          "layers": [plate("ws_rig"),
                     hud("Notre Dame", "blue", "2011 STUDY", at=0.2, y=0.21)]})
# 5b. newsreel, workshop wide: people carry boxes; Leo holds one, Ved walks in
S.append({**P, "say": "People *carried* boxes between rooms.", "treat": "newsreel",
          "transition": "auto", "caption_y": 0.8, "camera": cam(1.0, 1.13, (0.5, 0.56), (0.5, 0.54), t=1.8),
          "layers": [plate("ws_wide"),
                     person("ws_wide", "leo", -0.6, 0.0, [["hold", 0], ["give", 2.0]]),
                     ved("ws_wide", 0.9, -0.6, [["explain", 0], ["point", 1.6]],
                         walk=[[0.0, 1.7, -0.6], [1.3, 0.9, -0.6]], look_at=0.35, rig_args=GOG)]})
# 6. moving 3D: through the test door
S.append({**P, "say": "After a door, they forgot *more*,", "transition": "zoomblur", "sfx": "whoosh", "caption_y": 0.8,
          "min_dur": 2.5, "layers": [shot("b_test.py", 4.4), hud("walk 1", "red", "THROUGH A DOOR", at=0.3, y=0.21)]})
# 7. low angle: Ved by the rig, same distance in one room
S.append({**P, "say": "than walking the same distance in *one room*.", "transition": "auto", "caption_y": 0.8,
          "camera": cam(1.0, 1.13, (0.5, 0.52), (0.46, 0.5), t=1.6),
          "layers": [plate("ws_low"),
                     ved("ws_low", 0.8, 0.0, [["explain", 0], ["point", 1.0]], angle="low", angle_amount=0.15,
                         look_at=0.4),
                     hud("walk 2", "green", "SAME DISTANCE", at=0.5, y=0.21)]})
# 8. RS-13 whiteboard: memory in chapters
S.append({**P, "say": "Why? Your brain saves life in *chapters*.", "transition": "zoom", "caption_y": 0.84, "pad": 0.3,
          "layers": [plate("ws_rig", blur=14, keys=[{"t": 0, "scale": 1.1}, {"t": 4.0, "scale": 1.18}]),
                     {"type": "look", "look": "RS-13", "x": 0.5, "y": 0.42, "w": 0.74, "h": 0.52, "at": 0.0, "sfx_gain": 0.5,
                      "keys": [{"t": 0, "scale": 1.0, "rot": -1.0}, {"t": 4.0, "scale": 1.05, "rot": 0.5}],
                      "props": {"title": "YOUR MEMORY", "steps": ["LIVING ROOM", "DOOR", "KITCHEN"], "key": 1}}]})
# 9. woodcut: Ved's back view at the test door
S.append({**P, "say": "A doorway says: *new chapter*.", "treat": "woodcut", "transition": "morph", "sfx": "whoosh",
          "caption_y": 0.8, "camera": cam(1.0, 1.13, (0.5, 0.52), (0.48, 0.5), t=1.4),
          "layers": [plate("ws_rig"),
                     ved("ws_rig", -0.4, -0.2, [["explain", 0], ["point", 0.7]], view="back",
                         turn=[[0, -20], [1.0, 15]])]})
# 10. moving 3D: the door swings shut on the living room
S.append({**P, "say": "And it files the old one *away*.", "transition": "morph", "sfx": "whoosh", "caption_y": 0.8,
          "min_dur": 2.5, "layers": [shot("c_shut.py", 4.0), hud("the old chapter", "gold", "FILED AWAY", at=0.15, y=0.21)]})
# 11. living room by the doorway: the catch (Ved medium with Maya)
S.append({**P, "say": "But a 2021 test found a *catch*.", "transition": "auto", "sfx": "whoosh", "caption_y": 0.8,
          "camera": cam(1.0, 1.13, (0.5, 0.55), (0.52, 0.53), t=1.4),
          "layers": [plate("lr_door"),
                     person("lr_door", "maya", -1.3, 2.6, [["idle", 0], ["surprised", 1.0]]),
                     ved("lr_door", 0.0, 1.1, [["think", 0], ["explain", 0.9]], look_at=0.3),
                     hud("UCL + Bond, VR", "blue", "2021 STUDY", at=0.3, y=0.24)]})
# 12. kitchen wide: a busy mind
S.append({**P, "say": "It shows up when your mind is *busy*.", "transition": "auto", "caption_y": 0.8,
          "camera": cam(1.0, 1.13, (0.5, 0.55), (0.48, 0.52), t=1.4),
          "layers": [plate("kit_wide"),
                     person("kit_wide", "maya", -1.7, 5.4, [["explain", 0], ["shrug", 1.2]]),
                     hud("doorway + busy mind", "red", "FORGET MORE", at=0.1, y=0.21)]})
# 13. payoff, living room wide: one thought through the door
S.append({**P, "say": "So carry *one* thought through the door. Not five.", "transition": "auto", "sfx": "whoosh",
          "caption_y": 0.8, "pad": 0.12, "camera": cam(1.0, 1.13, (0.45, 0.55), (0.42, 0.55), t=1.8),
          "layers": [plate("lr_wide"),
                     person("lr_wide", "maya", -0.6, 2.2, [["happy", 0], ["cheer", 1.6]], hops=[[1.7, 0.05]]),
                     ved("lr_wide", 0.3, 0.2, [["welcome", 0], ["point", 1.2], ["warm", 2.2]],
                         walk=[[0.0, 1.8, -0.2], [1.2, 0.3, 0.2]], look_at=0.3),
                     stamp("ONE THOUGHT", "green", at=1.1, y=0.27, size=78)]})

SRC = ["https://www.scientificamerican.com/article/why-walking-through-doorway-makes-you-forget/",
       "https://www.bps.org.uk/research-digest/how-walking-through-doorway-increases-forgetting",
       "https://www.ucl.ac.uk/news/2021/mar/analysis-its-not-just-doorways-make-us-forget-what-we-came-next-room",
       "https://pmc.ncbi.nlm.nih.gov/articles/PMC7938580"]
job = {"id": ID, "title": "Walking through a door makes you forget. Scientists tested it 🚪",
       "description": "Ever walked into the kitchen and forgotten why? It may be the door. In 2011, psychologist Gabriel "
                      "Radvansky's team at the University of Notre Dame had people carry objects between tables, in "
                      "virtual rooms and in real ones. After walking through a doorway they forgot more (slower, less "
                      "accurate answers) than after walking the same distance inside one room. The idea: your mind keeps "
                      "life in 'event models', like chapters, and a doorway is a boundary where the old chapter gets "
                      "filed away. In 2021 a team from UCL and Bond University found a catch: in virtual reality, "
                      "doorways alone didn't cause forgetting, but when people also had a hard counting task, the doorway "
                      "effect came back. So it hits hardest when your mind is busy: carry one thought through the door.\n\n"
                      "Sources: Radvansky, Krawietz & Tamplin, Quarterly Journal of Experimental Psychology (2011), via "
                      "Scientific American and the BPS Research Digest; McFadyen et al., BMC Psychology (2021), via UCL News.",
       "tags": ["doorway effect", "why do I forget why I walked into a room", "memory", "psychology", "brain",
                "forgetfulness", "event boundary", "science", "explained"],
       "hashtags": ["#psychology", "#memory"],
       "instagram": {"hashtags": ["#psychology", "#memory", "#brain", "#psychologyfacts", "#explained"]},
       "meta": {"format": "big-question",
                "topic": "the doorway effect: why you forget why you walked into a room; Radvansky et al. 2011 (Notre Dame, "
                         "QJEP): more forgetting after a doorway than the same distance in one room, virtual and real rooms; "
                         "event models / event boundaries; McFadyen et al. 2021 (BMC Psychology): in VR the effect appeared "
                         "only with a busy mind (counting task); payoff 'carry one thought through the door'",
                "hook": "contradiction",
                "idea_source": "viral-shaped (everyone has done it, one clear cause) + unique angle (the 2021 'busy mind' "
                               "catch few Shorts mention); ideas.md runner-up 2026-12-11; lane mind and psychology with a "
                               "concrete object at the centre (the doorway), review steer 2026-12-13",
                "lane": "mind and psychology", "role": "inventor", "explain": "case file",
                "role_visual": "Inventor Ved (goggles) in his workshop: pegboard of tools, a workbench with door blueprints, "
                               "a whiteboard, and his test rig, a free-standing red door between two tables with boxes",
                "overrides": "house teal/amber grade on for this video (contrast 0.96) so Ved's white shirt doesn't clip in close-ups (lesson 12-26)",
                "styles": ["blender-3d", "house-plates", "workshop-plates", "treat:newsreel", "treat:woodcut", "RS-13",
                           "hud", "stamp", "comic"],
                "characters": ["ved", "extra"],
                "sources": SRC,
                "humour": {"trend": "timeless dry reaction (no current US trend fit naturally): 'standing in the kitchen "
                                    "like a loading screen'", "beat": "side_eye", "scene": 3},
                "claims": [
                    {"claim": "people forgot more after walking through a doorway than the same distance in one room (Notre "
                              "Dame, 2011), in virtual and real rooms", "tag": "PROVEN", "source": SRC[0]},
                    {"claim": "explanation: the mind keeps event models and a doorway is an event boundary that files the "
                              "old one away", "tag": "THEORY", "source": SRC[0]},
                    {"claim": "2021 VR study: doorways alone didn't cause forgetting; with a hard counting task added, they "
                              "did", "tag": "PROVEN", "source": SRC[2]}]},
       "thumbnail": {"title": "DOORS *DELETE*", "title_y": 0.2, "title_size": 160, "max_w": 0.95, "blur": 14,
                     "glow": "#ffd27a", "glow_x": 0.5, "glow_y": 0.55, "glow_strength": 1.2, "bg_saturation": 1.25,
                     "tint": ["#2f4a6a", "#d9a27a"], "tint_amount": 0.2,
                     "bg": [plate("lr_wide")],
                     "fg": [sprite("door", 0.27, 0.6, 0.42),
                            {"type": "character", "id": "ved", "pose": "surprised", "x": 0.64, "y": 0.95, "h": 0.95,
                             "enter": "none", "acting": "none", "talk": False, "ground": False, "allow_outside_safe": True}]},
       "style_override": {"grade": {"enabled": True, "strength": 0.12, "contrast": 0.96}},
       "privacy": "public", "speaker": "ved", "assets_script": J + "assets.py", "scenes": S}
json.dump(job, open(J + "job.json", "w"), indent=1, ensure_ascii=False)
print("scenes", len(S))
