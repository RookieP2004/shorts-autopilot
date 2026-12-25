"""2026-12-25-a: "You're doing half a million mph on your sofa. Why can't you feel it?" (big-question, number-shock;
fellow-friend Ved at home on Christmas Day). Lane: cosmos and physics. Explain mode: case file (the case of the missing
speed: three clues, a suspect, the reveal).
Built from the November reference builds jobs/2026-11-28-b and 2026-11-30-a (assets.py + build_job.py) and the November
living room (2026-11-13-b / 11-18-b helpers): dressed Blender sets (a Christmas living room: wide / sofa / low / table
plates; an airliner cabin at cruise: wide / tray plates), Blender cut-outs (the orrery), townspeople (cousin Mia, uncle
Ray, a flight attendant), Ved in the sets.
Styles mixed: animated Blender shots (moving 3D: a crane down through the living room; Earth lapping the sun on a brass
orrery; a glide down an airliner aisle to a cola that never ripples while clouds stream past), plates with Ved and
townspeople, whole-scene treatments (woodcut on Galileo 1632, dither on "Earth never brakes"), RS-20 Scale Zoom
(spin -> orbit -> galaxy), hud chips, stamps, the comic beat. All art is our own.
Facts (verified 2026-12-25):
- Earth's rotation ~1,000 mph at the equator (1,670 km/h); orbit ~67,000 mph (107,000 km/h) (Space.com; Live Science).
- The Sun (with us) circles the Milky Way at ~828,000 km/h = ~514,000 mph, once per ~230 million years (NASA StarChild).
- We feel acceleration (changes in speed or direction), not steady motion; on a cruising plane you don't feel its
  speed (Space.com; NRAO; Live Science).
- Galileo's ship: Dialogue Concerning the Two Chief World Systems (1632): below decks on a smoothly moving ship, flies,
  fish and dripping water behave exactly as in port (Wikipedia, Galileo's ship).
- The acceleration from Earth's spin at the equator is ~0.03 m/s^2, about 0.3% of gravity (Live Science).
Run after the assets exist: python jobs/2026-12-25-a/build_job.py
"""
import json, os, sys
sys.path.insert(0, os.getcwd())
from autopilot.stage import Stage

ID = "2026-12-25-a"
J = f"jobs/{ID}/"
A = J + "assets/"
SH = J + "shots/"
PL = ("lr_wide", "lr_sofa", "lr_low", "lr_table", "cab_wide", "cab_tray")
ST = {n: Stage(A + f"plate_{n}.json") for n in PL if os.path.exists(A + f"plate_{n}.json")}
OUT = {"mia": {"skin": "#c68a5e", "build": "slim", "hair": ["#2a1d17", "bun"], "hat": ["beret", "#d23a34"],
               "top": ["#2f8a52", "jacket"], "bottom": ["#34383f", "trousers"], "shoes": "#2b2b30"},
       "ray": {"skin": "#e3b48e", "build": "round", "hair": ["#7a7a7a", "short"],
               "top": ["#d23a34", "shirt"], "bottom": ["#3a4a5a", "trousers"], "shoes": "#3a2a20"},
       "crew": {"skin": "#8a5a3c", "build": "regular", "hair": ["#1d1612", "bun"], "hat": ["cap", "#2f4f8a"],
                "top": ["#2f4f8a", "jacket"], "bottom": ["#2f4f8a", "skirt"], "shoes": "#1d1d22", "tie": "#d23a34"}}
SUN = {"wear": "sunglasses"}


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


P = dict(pad=0.14, lead=0.04)
S = []
# 0. hook (moving 3D): crane down through the Christmas living room to the sofa and the orrery
S.append({**P, "say": "On your sofa, you're flying at *half a million* miles an hour.", "caption_y": 0.8,
          "layers": [shot("a_hook.py", 4.6),
                     txt("514,000 *MPH*", 0.17, 120, enter="none"),
                     hud("your sofa, through the galaxy", "gold", at=1.3, y=0.27, text="RIGHT NOW")]})
# 1. wide: friend Ved strolls in (sunglasses); cousin Mia and uncle Ray turn
S.append({**P, "say": "So why can't you feel it? Let's crack the *case*.", "transition": "auto", "sfx": "whoosh",
          "caption_y": 0.8, "camera": cam(1.0, 1.13, (0.5, 0.56), (0.5, 0.55), t=1.8),
          "layers": [plate("lr_wide"),
                     person("lr_wide", "mia", -0.5, -0.4, [["idle", 0], ["surprised", 1.0]]),
                     person("lr_wide", "ray", 1.6, -0.4, [["idle", 0], ["shrug", 1.2]]),
                     ved("lr_wide", 1.0, -2.2, [["welcome", 0], ["point", 1.3]],
                         walk=[[0.0, 2.3, -2.6], [1.1, 1.0, -2.2]], look_at=0.3, rig_args=SUN),
                     hud("the case of the", "blue", at=0.4, y=0.21, text="MISSING SPEED", size=0.8)]})
# 2. sofa medium: clue one, the spin
S.append({**P, "say": "Clue one: Earth's spin, up to a thousand *miles an hour*.", "transition": "auto", "caption_y": 0.8,
          "camera": cam(1.0, 1.13, (0.45, 0.55), (0.42, 0.53), t=1.4),
          "layers": [plate("lr_sofa"),
                     dict(close_ved([["explain", 0], ["point", 1.1]]), x=0.3, y=0.98, h=0.78, look_at=0.7),
                     hud("clue 1: the spin", "blue", at=0.3, y=0.21, text="1,000 MPH")]})
# 3. moving 3D: Earth laps the sun on the orrery
S.append({**P, "say": "Clue two: it laps the Sun at *sixty-seven thousand*.", "transition": "auto", "sfx": "whoosh",
          "caption_y": 0.8, "layers": [shot("b_orrery.py", 4.6), hud("clue 2: the lap", "gold", at=0.4, y=0.21, text="67,000 MPH")]})
# 4. RS-20 scale zoom: spin -> orbit -> galaxy (over the blurred room)
S.append({**P, "say": "Clue three: the Sun drags us round the *galaxy*.", "transition": "morph", "sfx": "whoosh",
          "caption_y": 0.82, "pad": 0.5,
          "layers": [plate("lr_wide", blur=16, keys=[{"t": 0, "scale": 1.1}, {"t": 3.5, "scale": 1.18}]),
                     {"type": "look", "look": "RS-20", "x": 0.5, "y": 0.42, "w": 0.86, "h": 0.6, "at": 0.0,
                      "props": {"title": "CLUE 3", "steps": [["EARTH", "1,000 MPH", "#4f9be8"],
                                                               ["SUN", "67,000 MPH", "#ffcf3a"],
                                                               ["GALAXY", "514,000 MPH", "#c08aff"]]}}]})
# 5. wide: the suspect (uncle Ray blames gravity); Ved shakes it off
S.append({**P, "say": "Suspect one: gravity? *Nope*.", "transition": "auto", "sfx": "whoosh", "caption_y": 0.8,
          "min_dur": 1.8, "camera": cam(1.0, 1.13, (0.55, 0.55), (0.58, 0.53), t=1.4),
          "layers": [plate("lr_wide"),
                     person("lr_wide", "ray", 1.6, -0.4, [["point", 0], ["shrug", 1.0]]),
                     ved("lr_wide", 0.6, -1.6, [["think", 0], ["crossed", 0.9]], look_at=0.75),
                     stamp("NOT IT", "red", at=0.5, y=0.21, size=90)]})
# 6. woodcut low angle: Galileo, 1632
S.append({**P, "say": "Galileo cracked it in *1632*.", "treat": "woodcut", "transition": "morph", "sfx": "whoosh",
          "caption_y": 0.8, "min_dur": 2.0, "camera": cam(1.04, 1.17, (0.5, 0.5), (0.5, 0.47), t=1.4),
          "layers": [plate("lr_low"),
                     dict(close_ved([["explain", 0], ["point", 0.8]]), x=0.42, y=0.94, h=1.0, angle="low",
                          angle_amount=0.15, look_at=0.75),
                     hud("Galileo's ship, 1632", "gold", at=0.4, y=0.21, text="THE REVEAL")]})
# 7. moving 3D: a smooth flight, the cola never ripples
S.append({**P, "say": "On a smooth flight, your soda sits perfectly *still*.", "transition": "morph", "sfx": "whoosh",
          "caption_y": 0.82, "layers": [shot("c_soda.py", 4.6), hud("cruising at", "blue", at=0.5, y=0.21, text="~550 MPH")]})
# 8. comic beat: side-eye close-up in the cabin
S.append({"dur": 1.7, "captions": False, "transition": "auto",
          "layers": [plate("cab_tray", blur=9, keys=[{"t": 0, "scale": 1.12}, {"t": 1.8, "scale": 1.25}]),
                     dict(close_ved([["side_eye", 0]]), acting="none")],
          "beat": {"kind": "side_eye", "at": 0.1, "dur": 1.5, "who": "ved",
                   "text": "me explaining this at Christmas dinner: *nobody asked*", "text_y": 0.2, "sfx": "scratch"}})
# 9. cabin wide: Ved walks down the aisle toward us; the flight attendant behind
S.append({**P, "say": "You can't feel *speed*.", "transition": "auto", "sfx": "whoosh", "caption_y": 0.8, "min_dur": 1.6,
          "camera": cam(1.0, 1.13, (0.5, 0.55), (0.5, 0.53), t=1.4),
          "layers": [plate("cab_wide"),
                     person("cab_wide", "crew", 0.28, 2.4, [["idle", 0], ["wave", 0.6]]),
                     ved("cab_wide", -0.2, -0.3, [["explain", 0], ["serious", 0.9]], walk=[[0.0, -0.2, 1.6], [1.2, -0.2, -0.3]])]})
# 10. cabin wide, closer: only changes in speed
S.append({**P, "say": "Only *changes* in speed.", "transition": "auto", "caption_y": 0.8, "min_dur": 1.6,
          "camera": cam(1.08, 1.21, (0.5, 0.52), (0.5, 0.5), t=1.4),
          "layers": [plate("cab_wide"),
                     person("cab_wide", "crew", 0.28, 2.4, [["idle", 0], ["point", 0.4]]),
                     ved("cab_wide", -0.2, -0.5, [["point", 0], ["explain", 0.8]]),
                     hud("what your body feels", "green", at=0.3, y=0.21, text="CHANGE")]})
# 11. cabin tray medium: brakes, bumps, turns (Ved hops on 'bumps')
S.append({**P, "say": "Brakes, bumps, turns: *those* you feel.", "transition": "auto", "caption_y": 0.8,
          "camera": cam(1.0, 1.13, (0.5, 0.55), (0.52, 0.52), t=1.4),
          "layers": [plate("cab_tray"),
                     dict(close_ved([["surprised", 0], ["point", 1.2]]), x=0.3, y=0.99, h=0.82, hops=[[0.55, 0.04]], look_at=0.7),
                     stamp("YOU FEEL THESE", "gold", at=0.5, y=0.2, size=72)]})
# 12. dither, sofa medium: Earth never brakes (Ved calm, serious)
S.append({**P, "say": "Earth never *brakes*.", "treat": "dither", "transition": "morph", "sfx": "whoosh",
          "caption_y": 0.8, "min_dur": 1.6, "camera": cam(1.0, 1.13, (0.5, 0.55), (0.5, 0.53), t=1.4),
          "layers": [plate("lr_sofa"),
                     dict(close_ved([["serious", 0]]), x=0.32, y=0.98, h=0.8, calm=0.7, look_at=0.5)]})
# 13. table close: its turns are gentle (back view at the orrery)
S.append({**P, "say": "And its turns are too *gentle*.", "transition": "morph", "sfx": "whoosh", "caption_y": 0.8,
          "camera": cam(1.0, 1.13, (0.5, 0.5), (0.52, 0.48), t=1.4),
          "layers": [plate("lr_table"),
                     hud("spin's pull vs gravity", "blue", at=0.4, y=0.21, text="0.3%")]})
# 14. payoff, wide: the family cheers
S.append({**P, "say": "Merry Christmas from a sofa doing *half a million*.", "transition": "auto", "caption_y": 0.8,
          "min_dur": 2.4, "pad": 0.35, "camera": cam(1.0, 1.13, (0.5, 0.55), (0.5, 0.55), t=1.4),
          "layers": [plate("lr_wide"),
                     person("lr_wide", "mia", -0.5, -0.4, [["idle", 0], ["cheer", 0.7]], hops=[[0.9, 0.05]]),
                     person("lr_wide", "ray", 1.6, -0.4, [["idle", 0], ["happy", 0.8]]),
                     ved("lr_wide", 1.0, -2.2, [["warm", 0], ["smirk", 1.4]], look_at=0.5)]})

SRC = ["https://www.space.com/astronomy/earth/why-cant-we-feel-the-earth-moving",
       "https://www.livescience.com/physics-mathematics/why-dont-we-feel-earth-spinning",
       "https://starchild.gsfc.nasa.gov/docs/StarChild/questions/question18.html",
       "https://en.wikipedia.org/wiki/Galileo%27s_ship",
       "https://public.nrao.edu/?p=17836"]
job = {"id": ID, "title": "You're doing 514,000 mph on your sofa. Why can't you feel it? 🛋️",
       "description": "Sitting still on your sofa, you're moving fast: Earth spins you at up to about 1,000 mph, it carries "
                      "you around the Sun at about 67,000 mph, and the Sun drags the whole solar system around the Milky "
                      "Way at about 514,000 mph (828,000 km/h). So why can't you feel any of it? Galileo worked it out "
                      "in 1632 with a ship: below deck on a ship gliding smoothly, flies, fish and dripping water behave "
                      "exactly as they do in port. It's the same on a smooth flight, where your drink sits still at "
                      "hundreds of miles an hour. Your body can't feel speed, only changes in speed: brakes, bumps and "
                      "turns. Earth never brakes, and the pull from its spin is only about 0.3% of gravity. Merry "
                      "Christmas from a very fast sofa.\n\n"
                      "Sources: Space.com, 'Why can't we feel the Earth moving?'; Live Science, 'Why don't we feel "
                      "Earth spinning?'; NASA StarChild (Sun's speed around the galaxy); Wikipedia, 'Galileo's ship'; "
                      "NRAO, 'Why can't we feel Earth's motion?'.\n"
                      "All art is our own original illustration.",
       "tags": ["why can't we feel the earth moving", "how fast is earth moving", "earth speed", "galileo", "relativity",
                "physics", "space", "christmas", "science", "explained"],
       "hashtags": ["#physics", "#space"],
       "instagram": {"hashtags": ["#science", "#physics", "#space", "#astronomy", "#explained"]},
       "meta": {"format": "big-question",
                "topic": "why you can't feel Earth's motion: spin ~1,000 mph, orbit ~67,000 mph, Sun around the Milky "
                         "Way ~514,000 mph (NASA); Galileo's ship (1632): steady motion can't be felt from inside; a "
                         "smooth flight's still drink; the body feels only changes in speed (brakes, bumps, turns); "
                         "Earth never brakes and its spin's pull is ~0.3% of gravity; payoff 'Merry Christmas from a "
                         "sofa doing half a million'",
                "hook": "number-shock",
                "idea_source": "viral-shaped (a mind-blowing speed made simple with one plane drink) + trending "
                               "(Christmas Day on the sofa) + a thing you feel in your own life (insights 12-20); "
                               "lane cosmos and physics",
                "lane": "cosmos and physics", "role": "fellow friend",
                "explain": "case file (the case of the missing speed: three clues, a suspect, the reveal)",
                "role_visual": "Friend Ved at home on Christmas Day: he strolls into his own living room in sunglasses "
                               "past the tree and the stockings, cousin Mia and uncle Ray on the rug, cocoa and cookies "
                               "on the coffee table with his brass orrery; then on a flight with them",
                "styles": ["blender-3d", "living-room-plates", "cabin-plates", "treat:woodcut", "treat:dither", "RS-20",
                           "hud", "stamp", "props", "comic"],
                "characters": ["ved", "extra"],
                "overrides": "Ved speaks at 1.22x (job voice speed) to meet the 2.6 words/s bar",
                "sources": SRC,
                "humour": {"trend": "the rising 'Doomsday interview' TikTok format (being obsessed with a topic nobody "
                                    "else cares about), redrawn as our own card: 'me explaining this at Christmas "
                                    "dinner: nobody asked' (no clip, no real person)", "beat": "side_eye", "scene": 8},
                "claims": [
                    {"claim": "Earth's spin carries you at up to ~1,000 mph; its orbit is ~67,000 mph", "tag": "PROVEN", "source": SRC[0]},
                    {"claim": "the Sun circles the Milky Way at ~828,000 km/h (~514,000 mph)", "tag": "PROVEN", "source": SRC[2]},
                    {"claim": "Galileo's 1632 ship: steady motion can't be detected from inside", "tag": "PROVEN", "source": SRC[3]},
                    {"claim": "we feel acceleration, not steady speed; a cruising plane feels still", "tag": "PROVEN", "source": SRC[0]},
                    {"claim": "Earth's spin pull at the equator ~0.03 m/s^2 (~0.3% of gravity)", "tag": "PROVEN", "source": SRC[1]},
                    {"claim": "the orrery and cabin shots are illustrations", "tag": "ILLUSTRATIVE", "source": ""}]},
       "thumbnail": {"title": "514,000 *MPH*", "title_y": 0.2, "title_size": 150, "max_w": 0.95, "blur": 4,
                     "glow": "#ffd7a0", "glow_x": 0.5, "glow_y": 0.55, "glow_strength": 1.0, "bg_saturation": 1.2,
                     "tint": ["#3a1c5a", "#ff8a4a"], "tint_amount": 0.18,
                     "bg": [{"type": "image", "path": A + "plate_lr_wide.png", "x": 0.5, "y": 0.5, "w": 1.15, "enter": "none"}],
                     "fg": [{"type": "character", "id": "ved", "pose": "surprised", "x": 0.66, "y": 0.95, "h": 0.95, "enter": "none",
                             "acting": "none", "talk": False, "ground": False, "allow_outside_safe": True},
                            {"type": "image", "path": A + "orrery.png", "x": 0.28, "y": 0.62, "w": 0.42, "enter": "none"}]},
       "privacy": "public", "speaker": "ved", "voice": {"speed": 1.22}, "assets_script": J + "assets.py", "scenes": S}
json.dump(job, open(J + "job.json", "w"), indent=1, ensure_ascii=False)
print("scenes", len(S), "words", sum(len(s.get("say", "").split()) for s in S))
for i, s in enumerate(S):
    for L in s["layers"]:
        if L.get("type") == "character" and L.get("ground", True) is not False:
            print(i, L["id"], (L.get("rig_args", {}).get("outfit") or {}).get("top", [""])[0], round(L["x"], 3), round(L["y"], 3), round(L["h"], 3))
