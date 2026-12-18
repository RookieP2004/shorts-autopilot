"""2026-12-18-a: "Could a Narnia wardrobe be a real portal?" (fiction-made-real; Antique-dealer Ved sells an old wardrobe).
Lane: fiction made real (first Short in this lane). Explain mode: story (one wardrobe, a twist: the door fails, the clock
part is real). Trending: Netflix/Greta Gerwig's "Narnia: The Magician's Nephew" trailer (15 Dec 2026, theatres 12 Feb 2027).
Built from the November reference build jobs/2026-11-28-b (assets.py + build_job.py): dressed Blender sets (Ved's antique
shop: wide / wardrobe / low / clock-wall plates; a snowy pine forest with the wardrobe standing in it: wide / close),
a Blender cut-out (GPS satellite), townspeople (a customer, a grandpa), Ved in the sets.
Styles mixed: animated Blender shots (moving 3D: the wardrobe doors open on snow light; a ring-drawn wormhole whose throat
pinches shut before a ball of light gets through; two metal plates creeping together under a bell jar), plates with Ved
and townspeople, whole-scene treatments (blueprint on the Einstein line, woodcut in the snowy forest), RS-07 Chalk (the
GPS clock sum), hud chips, tags, a stamp, the comic beat. All art is our own (no film or book imagery).
Facts (verified 2026-12-18):
- Einstein and Rosen (1935): general relativity allows "bridges" between distant regions (wormholes); none has ever been
  observed (Scientific American Q&A: Hiscock, Visser).
- Such a bridge collapses "before any spaceship (or even a ray of light) could pass through" (Hiscock, SciAm).
- Holding one open needs exotic matter with negative energy density (Hiscock; Visser: "large amounts of negative mass").
- Small amounts of negative energy exist in the lab: the Casimir effect (two close metal plates in a vacuum are pushed
  together; measured by Lamoreaux 1997); Visser: "getting the large amounts needed... looks to be hopeless" (SciAm).
- GPS satellite clocks run ~45 us/day fast (weaker gravity) and ~7 us/day slow (speed): net +38 microseconds a day;
  uncorrected that is ~10 km of error a day (Ohio State, Pogge).
- In the Narnia books time runs differently there (years in Narnia, almost no time at home): fiction, named in words only.
Run after the assets exist: python jobs/2026-12-18-a/build_job.py
"""
import json, os, sys
sys.path.insert(0, os.getcwd())
from autopilot.stage import Stage

ID = "2026-12-18-a"
J = f"jobs/{ID}/"
A = J + "assets/"
SH = J + "shots/"
ST = {n: Stage(A + f"plate_{n}.json") for n in ("shop_wide", "shop_wardrobe", "shop_low", "shop_clocks", "forest_wide",
                                                  "forest_close")}
OUT = {"customer": {"skin": "#e0b48c", "build": "slim", "hair": ["#7a3b1e", "long"], "hat": ["beret", "#e2313b"],
                    "top": ["#2f6a8a", "jacket"], "bottom": ["#30343c", "trousers"], "shoes": "#3a2a20"},
       "grandpa": {"skin": "#8d5a3b", "build": "round", "hair": ["#dcd6cc", "short"], "hat": ["bowler", "#2a2a2a"],
                   "top": ["#7a5a3a", "jacket"], "bottom": ["#5a4a38", "trousers"], "shoes": "#222222", "tie": "#c8463a"}}
DEALER = {"wear": "scarf"}


def plate(name, blur=0, **k):
    return {"type": "image", "path": A + f"plate_{name}.png", "x": 0.5, "y": 0.5, "w": 1.0, "enter": "none", "blur": blur, **k}


def shot(script, dur, samples=10, res=0.42):
    return {"dur": dur, "type": "blender", "script": SH + script, "x": 0.5, "y": 0.5, "w": 1.0, "h": 1.0, "enter": "none",
            "fps": 15, "res": res, "samples": samples}


def txt(t, y, size=92, **k):
    return {"type": "text", "text": t, "font": "display", "x": 0.5, "y": y, "size": size, "max_w": 0.88,
            "stroke": "#0b0f12", "stroke_width": 7, **k}


def hud(label, tone, at=0.4, y=0.17, **k):
    return {"type": "hud", "label": label, "x": 0.5, "y": y, "at": at, "enter": "pop", "sfx": "click",
            "sfx_gain": 0.5, "tone": tone, "indian": False, **k}


def tag(t, y=0.2, at=0.2, x=0.5, size=62):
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
S = []
# 0. hook (moving 3D): the wardrobe doors swing open on snow light; the question on screen at frame 0
S.append({**P, "say": "Could a Narnia wardrobe really open into another *world*?", "caption_y": 0.8,
          "layers": [shot("a_hook.py", 4.6),
                     txt("A REAL *PORTAL?*", 0.17, 116, enter="none")]})
# 1. close-up: antique-dealer Ved names it
S.append({**P, "say": "Physics has a name for that door: a *wormhole*.", "transition": "auto", "sfx": "whoosh",
          "caption_y": 0.8, "camera": cam(1.0, 1.1, (0.5, 0.45), (0.5, 0.42), t=1.8),
          "layers": [plate("shop_wardrobe", blur=10, keys=[{"t": 0, "scale": 1.1}, {"t": 2.4, "scale": 1.17}]),
                     dict(close_ved([["explain", 0], ["point", 1.0]]), x=0.5, h=1.08, look_at=0.3)]})
# 2. blueprint: the shop as a plan; Ved walks in, a customer by the wardrobe
S.append({**P, "say": "Einstein's math allows them.", "treat": "blueprint",
          "transition": "auto", "sfx": "whoosh", "caption_y": 0.8, "camera": cam(1.0, 1.1, (0.5, 0.56), (0.48, 0.56), t=1.6),
          "layers": [plate("shop_wide"),
                     person("shop_wide", "customer", -0.1, 1.5, [["idle", 0], ["point", 0.8]]),
                     ved("shop_wide", 0.6, -1.3, [["welcome", 0], ["point", 1.0]],
                         walk=[[0.0, 1.4, -1.2], [1.0, 0.6, -1.3]], look_at=0.3),
                     hud("Einstein + Rosen", "blue", at=0.05, y=0.25, text="1935")]})
# 3. blueprint, low hero: theory, not fantasy
S.append({**P, "say": "That's *theory*, not fantasy.", "treat": "blueprint", "transition": "auto",
          "caption_y": 0.8, "camera": cam(1.04, 1.16, (0.5, 0.5), (0.5, 0.47), t=1.4),
          "layers": [plate("shop_low"),
                     dict(close_ved([["explain", 0], ["point", 0.6]]), x=0.3, y=0.94, h=1.0, angle="low",
                          angle_amount=0.16, look_at=0.75),
                     hud("allowed by the math", "blue", at=0.0, y=0.24, text="THEORY")]})
# 4. moving 3D: the throat pinches shut before the light gets through
S.append({**P, "say": "But the tunnel snaps shut faster than *light* can cross.", "transition": "auto", "sfx": "whoosh",
          "caption_y": 0.82,
          "layers": [shot("b_pinch.py", 4.6), tag("ILLUSTRATION", y=0.17, at=0.2, size=58)]})
# 5. back view at the wardrobe: what it would take
S.append({**P, "say": "To hold it open, you need *negative* energy.", "transition": "auto", "sfx": "whoosh",
          "caption_y": 0.8, "camera": cam(1.0, 1.1, (0.5, 0.55), (0.5, 0.52)),
          "layers": [plate("shop_wardrobe"),
                     ved("shop_wardrobe", -0.05, 0.6, [["think", 0], ["point", 1.0]], view="back", look_at=0.4),
                     hud("to hold the door open", "red", at=0.4, y=0.21, text="NEGATIVE ENERGY")]})
# 6. close-up reaction at the clock wall
S.append({**P, "say": "Weirdly, that *exists*.", "transition": "auto", "caption_y": 0.8, "min_dur": 1.2,
          "camera": cam(1.0, 1.12, (0.5, 0.45), (0.5, 0.42), t=1.2),
          "layers": [plate("shop_clocks", blur=10, keys=[{"t": 0, "scale": 1.1}, {"t": 1.6, "scale": 1.18}]),
                     dict(close_ved([["surprised", 0], ["point", 0.6]]), x=0.5, h=1.08, look_at=0.6)]})
# 7. moving 3D: the Casimir plates
S.append({**P, "say": "Two metal plates in a vacuum get pushed *together*.", "transition": "auto",
          "sfx": "whoosh", "caption_y": 0.82,
          "layers": [shot("c_plates.py", 4.6), hud("proven", "green", at=0.3, y=0.2, text="CASIMIR EFFECT")]})
# 8. low hero: the catch
S.append({**P, "say": "But labs make a *sliver*.", "transition": "auto", "sfx": "whoosh", "caption_y": 0.8,
          "camera": cam(1.0, 1.12, (0.5, 0.52), (0.5, 0.5), t=1.4),
          "layers": [plate("shop_wide", blur=8, keys=[{"t": 0, "scale": 1.15}, {"t": 2.0, "scale": 1.22}]),
                     dict(close_ved([["serious", 0], ["explain", 0.6]]), x=0.42, h=1.0, look_at=0.7, rig_args=DEALER)]})
# 9. the wardrobe: hopeless
S.append({**P, "say": "A walk-in door? Experts call it *hopeless*.", "transition": "auto", "caption_y": 0.8, "pad": 0.2,
          "camera": cam(1.0, 1.12, (0.5, 0.55), (0.5, 0.5)),
          "layers": [plate("shop_wardrobe"),
                     {"type": "stamp", "text": "HOPELESS", "tone": "red", "angle": -6, "size": 92, "x": 0.5,
                      "y": 0.2, "at": 1.1, "sfx": "thud"}]})
# 10. comic beat: deadpan close-up
S.append({"dur": 1.8, "captions": False, "transition": "auto",
          "layers": [plate("shop_wardrobe", blur=9, keys=[{"t": 0, "scale": 1.15}, {"t": 1.9, "scale": 1.3}]),
                     dict(close_ved([["deadpan", 0]]), acting="none")],
          "beat": {"kind": "deadpan", "at": 0.1, "dur": 1.6, "who": "ved",
                   "text": "assembly step 1: find *negative energy*", "text_y": 0.2, "sfx": "scratch"}})
# 11. woodcut: the wardrobe standing in a snowy forest
S.append({**P, "say": "Now, the clock *trick*.", "treat": "woodcut", "transition": "morph", "sfx": "whoosh", "caption_y": 0.8,
          "min_dur": 1.2, "camera": cam(1.0, 1.12, (0.5, 0.5), (0.5, 0.46), t=1.2),
          "layers": [plate("forest_close")]})
# 12. woodcut wide: the customer stepped through; Ved in the snow
S.append({**P, "say": "In Narnia, years go by. At home? Barely *minutes*.", "treat": "woodcut", "transition": "auto", "sfx": "pop",
          "caption_y": 0.8, "camera": cam(1.0, 1.1, (0.5, 0.56), (0.5, 0.55)),
          "layers": [plate("forest_wide"),
                     person("forest_wide", "customer", -0.6, -0.6, [["surprised", 0], ["happy", 1.2]]),
                     ved("forest_wide", 0.7, -2.2, [["think", 0], ["explain", 1.0]], look_at=0.4, rig_args=DEALER)]})
# 13. the clock wall: that part's real
S.append({**P, "say": "That part's real. Clocks tick at different *speeds*.", "transition": "morph", "sfx": "whoosh",
          "caption_y": 0.8, "camera": cam(1.0, 1.12, (0.5, 0.45), (0.56, 0.42)),
          "layers": [plate("shop_clocks"),
                     {"type": "image", "path": A + "satellite.png", "x": 0.66, "y": 0.6, "w": 0.4, "at": 0.3,
                      "enter": "slide_left", "sfx": "whoosh", "sfx_gain": 0.5,
                      "keys": [{"t": 0, "rot": -6, "x": 0.63}, {"t": 2.6, "rot": 3, "x": 0.66}]},
                     hud("proven", "green", at=0.2, y=0.21, text="TIME DILATION")]})
# 14. RS-07 chalk: the GPS sum (smaller board, the plate keeps moving behind it)
S.append({**P, "say": "GPS satellites gain *thirty-eight* microseconds a day.", "transition": "zoom", "caption_y": 0.8,
          "pad": 0.35,
          "layers": [plate("shop_clocks", blur=10, keys=[{"t": 0, "scale": 1.1, "x": 0.46}, {"t": 4.0, "scale": 1.32, "x": 0.56}]),
                     {"type": "look", "look": "RS-07", "x": 0.5, "y": 0.38, "w": 0.8, "h": 0.46, "at": 0.0,
                      "props": {"title": "GPS CLOCK, PER DAY", "lines": ["weaker gravity: +45", "orbit speed: -7", "@y:= +38 microseconds"]}}]})
# 15. payoff part 1: the door
S.append({**P, "say": "So the door? Not *yet*.", "transition": "auto", "caption_y": 0.8,
          "camera": cam(1.0, 1.12, (0.5, 0.55), (0.5, 0.55), t=1.4),
          "layers": [plate("shop_wide"),
                     person("shop_wide", "grandpa", -1.2, 0.2, [["idle", 0], ["shrug", 0.6]]),
                     person("shop_wide", "customer", -0.1, 1.5, [["idle", 0], ["shrug", 0.8]]),
                     ved("shop_wide", 0.6, -1.3, [["explain", 0], ["shrug", 0.6]], look_at=0.4)]})
# 16. payoff part 2: the clock is real
S.append({**P, "say": "The weird clock? Already *real*.", "transition": "auto", "caption_y": 0.8, "min_dur": 2.4,
          "pad": 0.3, "camera": cam(1.0, 1.12, (0.5, 0.5), (0.5, 0.47)),
          "layers": [plate("shop_low"),
                     dict(close_ved([["point", 0], ["smirk", 1.2]]), x=0.3, y=0.94, h=1.0, angle="low",
                          angle_amount=0.12, look_at=0.8),
                     {"type": "stamp", "text": "CLOCK: REAL", "tone": "green", "angle": -6, "size": 84, "x": 0.62,
                      "y": 0.19, "at": 0.4, "sfx": "thud"}]})

SRC = ["https://www.scientificamerican.com/article/follow-up-what-exactly-is/",
       "https://en.wikipedia.org/wiki/Casimir_effect",
       "https://www.astronomy.ohio-state.edu/pogge.1/Ast162/Unit5/gps",
       "https://www.netflix.com/tudum/articles/narnia-release-date"]
job = {"id": ID, "title": "Could a Narnia wardrobe really be a portal? 🚪",
       "description": "With Narnia back in trailers, here's what physics says about a door into another world. "
                      "Einstein and Rosen showed in 1935 that general relativity allows 'bridges' between distant places: "
                      "wormholes. That's theory; nobody has ever seen one. The catch: such a bridge collapses before even "
                      "a ray of light could cross it. To hold one open you'd need exotic matter with negative energy. "
                      "Weirdly, a sliver of that is real: in the Casimir effect, two metal plates very close together in "
                      "a vacuum get pushed toward each other. But making the huge amounts a walk-in door would need "
                      "looks, in one physicist's word, 'hopeless'. The time part of the story is real, though: clocks "
                      "really do tick at different speeds. GPS satellite clocks run about 45 microseconds a day fast "
                      "(weaker gravity) and 7 slow (their speed): +38 microseconds a day, which would add up to about "
                      "10 km of error a day if engineers didn't correct for it.\n\n"
                      "Sources: Scientific American, 'What exactly is a wormhole?' (William Hiscock, Matt Visser); "
                      "Wikipedia, 'Casimir effect' (Lamoreaux 1997); Ohio State University, 'GPS and Relativity' (R. Pogge).\n"
                      "Narnia is named for reference only; all art is our own original illustration.",
       "tags": ["narnia", "wormhole", "could narnia be real", "portal", "einstein rosen bridge", "casimir effect",
                "time dilation", "gps relativity", "physics explained", "explained"],
       "hashtags": ["#physics", "#narnia"],
       "instagram": {"hashtags": ["#physics", "#narnia", "#wormhole", "#timedilation", "#explained"]},
       "meta": {"format": "fiction-made-real",
                "topic": "could a Narnia-style wardrobe portal be real: wormholes are allowed by Einstein's maths "
                         "(Einstein-Rosen 1935, THEORY, never observed); they collapse before light can cross; holding "
                         "one open needs negative energy; the Casimir effect makes a sliver (PROVEN); the amount a door "
                         "needs looks 'hopeless' (Visser); but time really runs at different speeds: GPS clocks +38 "
                         "microseconds a day (PROVEN); payoff: door not yet, the clock is already real",
                "hook": "question",
                "idea_source": "trending (Narnia: The Magician's Nephew trailer dropped 15 Dec 2026, theatres 12 Feb 2027) "
                               "+ viral-shaped (wormholes made simple with one wardrobe) + unique twist (the time part is "
                               "real); lane fiction made real (ideas.md backlog)",
                "lane": "fiction made real", "role": "antique dealer", "explain": "story (one wardrobe; the door fails, the clock trick is real)",
                "role_visual": "Antique-dealer Ved (a scarf) in his own antique shop: the big old wardrobe for sale, a "
                               "grandfather clock and a wall of old clocks, gramophone, globe, a customer browsing; then "
                               "the wardrobe standing in a snowy forest",
                "styles": ["blender-3d", "shop-plates", "forest-plates", "treat:blueprint", "treat:woodcut", "RS-07",
                           "hud", "stamp", "props", "comic"],
                "characters": ["ved", "extra"],
                "overrides": "Ved speaks at 1.22x (job voice speed) to meet the 2.6 words/s bar",
                "sources": SRC,
                "humour": {"trend": "timeless dry flat-pack 'assembly step 1' card (this week's rising US formats, e.g. "
                                    "Patryk Rabbit, 'Stop doing X', 'I wore a tie' Grinch, didn't fit the line cleanly)",
                           "beat": "deadpan", "scene": 10},
                "claims": [
                    {"claim": "general relativity allows wormholes (Einstein-Rosen bridges, 1935); none observed", "tag": "THEORY", "source": SRC[0]},
                    {"claim": "such a bridge collapses before even light could pass through", "tag": "THEORY", "source": SRC[0]},
                    {"claim": "holding one open needs exotic matter with negative energy density", "tag": "THEORY", "source": SRC[0]},
                    {"claim": "the Casimir effect: two close metal plates in a vacuum are pushed together (measured)", "tag": "PROVEN", "source": SRC[1]},
                    {"claim": "getting the large amounts of negative energy needed looks hopeless (Visser)", "tag": "THEORY", "source": SRC[0]},
                    {"claim": "GPS satellite clocks gain a net ~38 microseconds a day (+45 gravity, -7 speed)", "tag": "PROVEN", "source": SRC[2]},
                    {"claim": "the wormhole and plate shots are illustrations", "tag": "ILLUSTRATIVE", "source": ""}]},
       "thumbnail": {"title": "REAL *PORTAL?*", "title_y": 0.2, "title_size": 160, "max_w": 0.95, "blur": 4,
                     "glow": "#bfe0ff", "glow_x": 0.5, "glow_y": 0.5, "glow_strength": 1.1, "bg_saturation": 1.2,
                     "tint": ["#1c3f73", "#ffb070"], "tint_amount": 0.18,
                     "bg": [{"type": "image", "path": A + "plate_shop_wardrobe.png", "x": 0.5, "y": 0.5, "w": 1.15, "enter": "none"}],
                     "fg": [{"type": "character", "id": "ved", "pose": "surprised", "x": 0.68, "y": 0.95, "h": 0.95, "enter": "none",
                             "acting": "none", "talk": False, "ground": False, "allow_outside_safe": True,
                             "rig_args": DEALER}]},
       "privacy": "public", "speaker": "ved", "voice": {"speed": 1.22}, "assets_script": J + "assets.py", "scenes": S}
json.dump(job, open(J + "job.json", "w"), indent=1, ensure_ascii=False)
print("scenes", len(S), "words", sum(len(s.get("say", "").split()) for s in S))
for i, s in enumerate(S):
    for L in s["layers"]:
        if L.get("type") == "character" and L.get("ground", True) is not False:
            print(i, L["id"], (L.get("rig_args", {}).get("outfit") or {}).get("top", [""])[0], round(L["x"], 3), round(L["y"], 3), round(L["h"], 3))
