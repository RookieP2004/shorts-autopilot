"""2026-12-15-a: "It's winter when Earth is CLOSEST to the Sun" (myth-bust; Ski-instructor Ved in a snowy ski village,
with a cut to an Australian beach in December). Explain mode: myth vs fact, with an experiment (the flashlight test).
Lane: cosmos and physics. Tie-in: the December solstice (21 Dec) and perihelion (3 Jan 2027) are days away.
Built from the November reference build jobs/2026-11-29-a (assets.py + build_job.py): two dressed Blender sets (the ski
village with wide / medium / low plates, Summer Bay beach), a Blender globe cut-out, townspeople (two skiers, two
beach-goers), Ved in the set.
Styles mixed: animated Blender shots (moving 3D: the orbit fly-in to Earth at its closest point, the tilted Earth with its
axis, the two-flashlight test on a grid), plates with Ved and townspeople, whole-scene treatments (watercolor on the
Australian beach, thermal on "less heat" with Ved, toon on the comic beat), RS-07 Chalk (hours of daylight), hud chip,
stamps, the comic beat.
Facts (verified 2026-12-15):
- Perihelion 3 Jan 2027 (~147.1 million km); aphelion early July (~152.1 million km): ~5 million km difference, ~3%
  (EarthSky; timeanddate; OpenStax Astronomy 4.2).
- Seasons are caused by the tilt of Earth's axis, ~23.4 degrees (timeanddate) / 23.5 (OpenStax); distance makes little
  difference (NASA Space Place: "just goes to prove that Earth's distance from the Sun is not the cause of the seasons").
- Opposite hemispheres have opposite seasons: southern summer during northern winter (NASA Space Place; EarthSky).
- Winter Sun low in the sky: "its rays spread out over a much wider area, becoming less effective at heating the ground";
  US winter days may have only 9 or 10 hours of sunshine, June up to ~15 hours (OpenStax Astronomy 4.2).
Run after the assets exist: python jobs/2026-12-15-a/build_job.py
"""
import json, os, sys
sys.path.insert(0, os.getcwd())
from autopilot.stage import Stage

ID = "2026-12-15-a"
J = f"jobs/{ID}/"
A = J + "assets/"
SH = J + "shots/"
ST = {n: Stage(A + f"plate_{n}.json") for n in ("ski_wide", "ski_med", "ski_low", "beach_wide")}
OUT = {"skier_red": {"skin": "#e0b48c", "build": "regular", "hair": ["#5a3a22", "long"], "hat": ["beret", "#2f8fd6"],
                     "top": ["#e8453c", "jacket"], "bottom": ["#2f3a55", "trousers"], "shoes": "#25262b"},
       "skier_green": {"skin": "#8d5a3b", "build": "slim", "hair": ["#1d1a18", "short"], "hat": ["cap", "#ffd25a"],
                       "top": ["#2f9e6a", "jacket"], "bottom": ["#3a3530", "trousers"], "shoes": "#222222"},
       "surfer": {"skin": "#c68a5e", "build": "regular", "hair": ["#2a2320", "curly"], "hat": ["straw", "#f2d27a"],
                  "top": ["#ff8a5c", "tshirt"], "bottom": ["#2f8fd6", "shorts"], "shoes": "#f6efe2"},
       "sunbather": {"skin": "#e8c09a", "build": "slim", "hair": ["#c9a45a", "bun"], "hat": ["cap", "#e8453c"],
                     "top": ["#ffd25a", "tshirt"], "bottom": ["#5ad690", "shorts"], "shoes": "#f6efe2"}}
SKI = {"wear": "goggles,scarf"}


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


def tag(t, y=0.21, at=0.2, x=0.5, size=60):
    return txt(t, y, size, enter="pop", at=at, x=x, stroke_width=5)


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
    """A clear camera move that never stops (lessons 12-08/12-10)."""
    d = z1 - z0
    if abs(d) < 0.13:
        d = 0.13 if d >= 0 else -0.13
    z1 = z0 + d
    f2 = [f1[0] + (f1[0] - f0[0]) * 0.5, f1[1] + (f1[1] - f0[1]) * 0.5]
    return {"keys": [{"t": 0, "zoom": z0, "focus": list(f0)}, {"t": t, "zoom": round(z1, 3), "focus": list(f1)},
                     {"t": t * 2, "zoom": round(z1 + d * 0.5, 3), "focus": f2, "ease": "linear"}]}


P = dict(pad=0.14, lead=0.04)
_sp = ST["ski_med"]
SKX, SKY = -1.6, -0.1
S = []
# 0. hook (moving 3D): fly down from the orbit to Earth at its closest point, axis leaning away from the Sun
S.append({**P, "say": "In January, Earth is the closest it gets to the *Sun*.", "caption_y": 0.74,
          "layers": [shot("a_orbit.py", 4.2),
                     txt("CLOSEST: *JANUARY*", 0.2, 104, enter="none")]})
# 1. ski village, medium: a skier shivers by the COLD thermometer
S.append({**P, "say": "So why is it *freezing*?", "sfx": "whoosh", "caption_y": 0.8, "min_dur": 1.9,
          "camera": cam(1.0, 1.1, (0.5, 0.5), (0.46, 0.5), t=1.6),
          "layers": [plate("ski_med"),
                     person("ski_med", "skier_red", SKX, SKY, [["sad", 0], ["shrug", 0.8]]),
                     txt("WHY SO *COLD?*", 0.17, 110, enter="pop", at=0.1)]})
# 2. ski village wide: Ski-instructor Ved walks in (goggles + scarf), two skiers wait
S.append({**P, "say": "Ski instructor Ved here.", "sfx": "whoosh", "caption_y": 0.8, "min_dur": 1.5,
          "camera": cam(1.0, 1.08, (0.5, 0.5), (0.5, 0.52), t=1.6),
          "layers": [plate("ski_wide"),
                     person("ski_wide", "skier_red", 1.1, -1.55, [["idle", 0], ["wave", 0.6]]),
                     person("ski_wide", "skier_green", 1.6, -0.85, [["idle", 0]]),
                     ved("ski_wide", -0.2, -2.65, [["welcome", 0]], walk=[[0.0, -1.6, -2.8], [1.0, -0.2, -2.65]],
                         rig_args=SKI, look_at=0.7)]})
# 3. ski wide, closer: the myth
S.append({**P, "say": "Most think winter means we're *farther* away.", "caption_y": 0.8,
          "camera": cam(1.0, 1.1, (0.5, 0.55), (0.48, 0.56)),
          "layers": [plate("ski_wide"),
                     person("ski_wide", "skier_red", 1.1, -1.55, [["idle", 0], ["point", 0.8]]),
                     person("ski_wide", "skier_green", 1.6, -0.85, [["idle", 0], ["shrug", 1.2]]),
                     ved("ski_wide", -0.2, -2.65, [["explain", 0], ["shrug", 1.2]], rig_args=SKI, look_at=0.7),
                     txt("MYTH: *FARTHER*", 0.24, 92, enter="pop", at=0.2)]})
# 4. ski low: Ved the hero (low angle), the real number
S.append({**P, "say": "Nope. We're about five million kilometers *closer*.", "transition": "auto", "sfx": "whoosh",
          "caption_y": 0.8, "camera": cam(1.04, 1.14, (0.5, 0.5), (0.5, 0.47)),
          "layers": [plate("ski_low"),
                     ved("ski_low", 0.85, -1.65, [["serious", 0], ["point", 1.0]], angle="low", angle_amount=0.16, look_at=0.35),
                     hud("closer in january", "blue", at=0.3, text="5,000,000 KM", y=0.62)]})
# 5. Summer Bay, Australia, in watercolour: summer in December
S.append({**P, "say": "And Australia? Beach weather, *right now*.", "treat": "watercolor", "transition": "morph",
          "caption_y": 0.8, "camera": cam(1.0, 1.12, (0.5, 0.5), (0.5, 0.48)),
          "layers": [plate("beach_wide"),
                     person("beach_wide", "surfer", -0.6, -3.15, [["happy", 0], ["wave", 0.8]]),
                     person("beach_wide", "sunbather", 0.7, -2.6, [["cheer", 0]], hops=[[0.5, 0.05, 0.4]]),
                     ]})
# 6. moving 3D: the tilt
S.append({**P, "say": "The real reason: Earth is *tilted*, about twenty-three degrees.", "transition": "auto",
          "sfx": "whoosh", "caption_y": 0.8,
          "layers": [shot("b_tilt.py", 4.2),
                     tag("23.4 DEGREES", y=0.17, at=0.6, size=72)]})
# 7. close-up Ved with the globe: north leans away
S.append({**P, "say": "In December, the north leans *away* from the Sun.", "transition": "auto", "caption_y": 0.8,
          "camera": cam(1.02, 1.14, (0.5, 0.45), (0.5, 0.42)),
          "layers": [plate("ski_med", blur=10),
                     dict(close_ved([["explain", 0], ["point", 1.1]]), x=0.73, y=0.9, h=1.02, look_at=0.25),
                     {"type": "image", "path": A + "globe.png", "x": 0.27, "y": 0.36, "w": 0.42, "at": 0.0, "enter": "pop",
                      "sfx": "click", "sfx_gain": 0.5,
                      "keys": [{"t": 0, "rot": -4}, {"t": 3.0, "rot": 3}]},
                     tag("NORTH LEANS *AWAY*", y=0.15, at=0.3, size=64)]})
# 8. moving 3D: the flashlight test
S.append({**P, "say": "So sunlight hits low, and spreads *thin*.", "transition": "auto", "sfx": "whoosh",
          "caption_y": 0.8, "min_dur": 2.9,
          "layers": [shot("c_torch.py", 4.2),
                     tag("STRAIGHT", y=0.16, at=0.1, x=0.28, size=60),
                     tag("*LOW ANGLE*", y=0.16, at=0.6, x=0.72, size=60)]})
# 9. thermal: the ski village, Ved seen from behind looking at the slope; same light, less heat
S.append({**P, "say": "Same light, more ground, less *heat*.", "treat": "thermal", "transition": "morph",
          "caption_y": 0.8, "camera": cam(1.0, 1.12, (0.5, 0.5), (0.52, 0.48)),
          "layers": [plate("ski_wide"),
                     person("ski_wide", "skier_green", 1.6, -0.85, [["sad", 0]]),
                     ved("ski_wide", -0.15, -3.25, [["think", 0], ["point", 1.0]], view="back", look_at=0.6)]})
# 10. RS-07 Chalk: hours of daylight
S.append({**P, "say": "And days are short: nine hours of sun, not *fifteen*.", "transition": "zoom", "caption_y": 0.84,
          "min_dur": 3.2, "camera": {"keys": [{"t": 0, "zoom": 1.0, "focus": [0.5, 0.45]}, {"t": 3.6, "zoom": 1.07, "focus": [0.5, 0.43], "ease": "linear"}]},
          "layers": [plate("ski_med", blur=16, keys=[{"t": 0, "scale": 1.1}, {"t": 3.4, "scale": 1.2}]),
                     {"type": "look", "look": "RS-07", "x": 0.5, "y": 0.4, "w": 0.84, "h": 0.56, "at": 0.0, "sfx_gain": 0.5,
                      "backdrop": "dim",
                      "props": {"title": "HOURS OF SUN (US)", "lines": ["JUNE: ~15 H", "@y:DEC: ~9 H"],
                                "answer": "LESS TIME TO WARM"}}]})
# 11. comic beat in toon
S.append({"dur": 1.7, "captions": False, "treat": "toon", "transition": "auto",
          "layers": [plate("ski_med", blur=6, keys=[{"t": 0, "scale": 1.15}, {"t": 1.8, "scale": 1.3}]),
                     dict(close_ved([["side_eye", 0]]), acting="none")],
          "beat": {"kind": "side_eye", "at": 0.1, "dur": 1.5, "who": "ved",
                   "text": "earth: tilt today, tilt tomorrow, *tilt forever*", "text_y": 0.2, "sfx": "scratch"}})
# 12. ski med: Ved close-ish beside the thermometer
S.append({**P, "say": "Less sunlight, fewer hours. That's *winter*.", "transition": "auto", "caption_y": 0.8,
          "camera": cam(1.0, 1.12, (0.5, 0.48), (0.48, 0.46)),
          "layers": [plate("ski_med", blur=8),
                     dict(close_ved([["explain", 0], ["crossed", 1.2]]), x=0.6, h=1.04, look_at=0.3)]})
# 13. payoff, wide: myth busted, the skiers cheer
S.append({**P, "say": "So it's not the distance. It's the *lean*.", "transition": "auto", "caption_y": 0.8,
          "min_dur": 2.6, "camera": cam(1.08, 1.0, (0.5, 0.5), (0.5, 0.5), t=3.0),
          "layers": [plate("ski_wide"),
                     person("ski_wide", "skier_red", 1.1, -1.55, [["happy", 0], ["cheer", 0.8]], hops=[[0.9, 0.05, 0.4]]),
                     person("ski_wide", "skier_green", 1.6, -0.85, [["cheer", 0]]),
                     ved("ski_wide", -0.2, -2.65, [["crossed", 0], ["smirk", 1.0]], rig_args=SKI),
                     {"type": "stamp", "text": "MYTH BUSTED", "tone": "green", "angle": -6, "size": 86, "x": 0.5,
                      "y": 0.17, "at": 0.6, "sfx": "thud"}]})

SRC = ["https://earthsky.org/tonight/earth-comes-closest-to-sun-every-year-in-early-january/",
       "https://timeanddate.com/astronomy/perihelion-aphelion-solstice.html",
       "https://spaceplace.nasa.gov/seasons/en",
       "https://www.timeanddate.com/astronomy/seasons-causes.html",
       "https://openstax.org/books/astronomy/pages/4-2-the-seasons"]
job = {"id": ID, "title": "It's winter when Earth is CLOSEST to the Sun ❄️",
       "description": "In early January Earth reaches perihelion, its closest point to the Sun all year: about 147 million "
                      "km away, roughly 5 million km closer than in early July. So distance can't be why it's cold. "
                      "The real reason is that Earth's axis is tilted about 23.4 degrees. In December the Northern "
                      "Hemisphere leans away from the Sun, so sunlight arrives at a low angle and spreads over more "
                      "ground (try a flashlight on a table: straight down it's a small bright spot, at an angle the same "
                      "light covers a big dim patch), and the days are short: in much of the US only about 9-10 hours of "
                      "sun, against up to ~15 in June. At the same time the Southern Hemisphere leans toward the Sun, "
                      "which is why Australia has its summer in December.\n\n"
                      "Sources: NASA Space Place, \"What causes the seasons?\"; OpenStax Astronomy 4.2 \"The Seasons\"; "
                      "EarthSky (perihelion 2027); timeanddate.com (perihelion, aphelion and the cause of seasons).",
       "tags": ["why is winter cold", "perihelion", "earth closest to sun", "seasons explained", "axial tilt",
                "winter solstice", "earth tilt", "astronomy", "science", "explained"],
       "hashtags": ["#space", "#science"],
       "instagram": {"hashtags": ["#science", "#space", "#wintersolstice", "#astronomy", "#explained"]},
       "meta": {"format": "myth-bust",
                "topic": "it's winter when Earth is closest to the Sun: perihelion 3 Jan 2027 (~147.1M km), ~5M km closer "
                         "than in July (~3%); seasons come from the ~23.4 degree tilt: in December the north leans away, "
                         "sunlight hits low and spreads thin (flashlight test) and days are short (~9-10 h vs ~15 h in "
                         "June, US); Australia has summer at the same time",
                "hook": "contradiction",
                "idea_source": "viral-shaped (a myth most people believe, busted with a flashlight) + trending (December "
                               "solstice 21 Dec, perihelion 3 Jan, first cold snaps) + unique angle (closest to the Sun AND "
                               "freezing, with Australia's beach as proof); ideas.md 'Why is Dec 21 the shortest day?'",
                "lane": "cosmos and physics", "role": "ski instructor", "explain": "myth vs fact + experiment (flashlight test)",
                "role_visual": "Ski-instructor Ved in goggles and a scarf at his SKI SCHOOL lodge in a snowy ski village "
                               "(ski rack, sleds, snowman, a COLD thermometer, snowy pines, a low winter sun); two skiers "
                               "are his class; a cut to Summer Bay, Australia, where beach-goers celebrate December",
                "styles": ["blender-3d", "ski-village-plates", "beach-plates", "treat:watercolor", "treat:thermal",
                           "treat:toon", "RS-07", "hud", "stamp", "props", "comic"],
                "characters": ["ved", "extra"],
                "overrides": "one-off: Ved speaks at 1.22x (job voice speed) to meet the 2.6 words/s bar",
                "sources": SRC,
                "humour": {"trend": "the rising US TikTok lip-sync line 'Panem today, Panem tomorrow, Panem forever' "
                                    "(Virlo, week of 8-14 Dec 2026), bent into a dry side-eye card about Earth's tilt",
                           "beat": "side_eye", "scene": 11},
                "claims": [
                    {"claim": "Earth is closest to the Sun in early January (perihelion 3 Jan 2027, ~147.1M km)", "tag": "PROVEN", "source": SRC[0]},
                    {"claim": "about 5 million km closer than at aphelion in early July (~152.1M km)", "tag": "PROVEN", "source": SRC[1]},
                    {"claim": "the seasons are caused by the ~23.4 degree tilt of Earth's axis, not distance", "tag": "PROVEN", "source": SRC[2]},
                    {"claim": "low winter Sun spreads its rays over a wider area, heating less", "tag": "PROVEN", "source": SRC[4]},
                    {"claim": "US winter days ~9-10 h of sunshine vs up to ~15 h in June", "tag": "PROVEN", "source": SRC[4]},
                    {"claim": "the Southern Hemisphere has summer in December", "tag": "PROVEN", "source": SRC[2]},
                    {"claim": "the orbit, Earth and the flashlight test are illustrative (not to scale)", "tag": "ILLUSTRATIVE", "source": ""}]},
       "thumbnail": {"title": "CLOSEST = *COLDEST?*", "title_y": 0.2, "title_size": 140, "max_w": 0.95, "blur": 4,
                     "glow": "#ffd25a", "glow_x": 0.5, "glow_y": 0.5, "glow_strength": 1.1, "bg_saturation": 1.2,
                     "tint": ["#1c3a6a", "#ffb070"], "tint_amount": 0.18,
                     "bg": [{"type": "image", "path": A + "plate_ski_wide.png", "x": 0.5, "y": 0.5, "w": 1.15, "enter": "none"}],
                     "fg": [{"type": "image", "path": A + "globe.png", "x": 0.28, "y": 0.58, "w": 0.46, "enter": "none"},
                            {"type": "character", "id": "ved", "pose": "surprised", "x": 0.7, "y": 0.95, "h": 0.95, "enter": "none",
                             "acting": "none", "talk": False, "ground": False, "allow_outside_safe": True,
                             "rig_args": SKI}]},
       "privacy": "public", "speaker": "ved", "voice": {"speed": 1.22}, "assets_script": J + "assets.py", "scenes": S}
json.dump(job, open(J + "job.json", "w"), indent=1, ensure_ascii=False)
print("scenes", len(S), "words", sum(len(s.get("say", "").split()) for s in S))
for i, s in enumerate(S):
    for L in s["layers"]:
        if L.get("type") == "character" and L.get("ground", True) is not False:
            print(i, L["id"], (L.get("rig_args", {}).get("outfit") or {}).get("top", [""])[0], round(L["x"], 3), round(L["y"], 3), round(L["h"], 3))
