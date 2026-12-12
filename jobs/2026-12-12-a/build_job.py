"""2026-12-12-a: "How does a hand warmer get hot?" (big-question, explained as 'inside the machine': we travel into the
packet). Late-night radio host Ved takes a caller's question from snowy Chicago in his booth (ON AIR light, boom mic,
LINE 1 CHICAGO screen), then goes out to a snowy street (bus shelter, townspeople with hand warmers, a bike with a rusty
chain) and inside the packet (iron grains, salt water, charcoal, the porous wall, oxygen, grains turning to rust).
Lane: everyday mechanisms. Built from the November reference build jobs/2026-11-30-a (assets.py + build_job.py).
Styles mixed: animated Blender shots (moving 3D inside the packet x4), Blender booth + street plates with Ved and
townspeople, whole-scene treatments (blueprint on 'rust gives off heat', thermal on the street at 135 F), RS-05 Blueprint
(what's inside), hud chips, stamps, a prop cut-out (the packet), the comic beat.
Facts (verified 2026-12-12):
- Air-activated hand warmers hold iron powder, water, salt, activated carbon and vermiculite; iron + oxygen + water ->
  rust (hydrated iron oxide), an exothermic reaction (Wikipedia, Hand warmer; HowStuffWorks).
- The outer wrapper keeps air away until opened; the inner pouch is breathable / microporous so oxygen reaches the
  contents (CBS Minnesota; The Weather Network).
- Salt speeds the reaction (chloride ions catalyse it); charcoal spreads the heat; vermiculite holds the water
  (CBS Minnesota; Field & Stream; HowStuffWorks).
- Fine powder = more surface for oxygen = faster reaction (Field & Stream).
- About 135 F (Field & Stream); HowStuffWorks gives 100-180 F; Wikipedia: up to 165 F. Lasts about 8-10 hours (HowStuffWorks,
  The Weather Network; some brands longer).
- It stops when the iron, water and salt are used up (The Weather Network; CBS: 'all of the iron oxidizes').
Run after the assets exist: python jobs/2026-12-12-a/build_job.py
"""
import json, os, sys
sys.path.insert(0, os.getcwd())
from autopilot.stage import Stage

ID = "2026-12-12-a"
J = f"jobs/{ID}/"
A = J + "assets/"
SH = J + "shots/"
ST = {n: Stage(A + f"plate_{n}.json") for n in ("booth_wide", "booth_mic", "booth_low", "st_wide", "st_low")}
OUT = {"nurse": {"skin": "#8a5a3c", "build": "regular", "hair": ["#1d1a18", "curly"], "hat": ["beret", "#ff5c78"],
                 "top": ["#2f8fd6", "jacket"], "bottom": ["#2d2f45", "trousers"], "shoes": "#222222", "bag": "#ffd25a"},
       "student": {"skin": "#e0b48c", "build": "slim", "hair": ["#5a3a22", "bun"], "hat": ["beret", "#5ad690"],
                   "top": ["#ff8a5c", "jacket"], "bottom": ["#3a3f55", "trousers"], "shoes": "#1d1d22"},
       "mail": {"skin": "#c68a5e", "build": "regular", "hair": ["#2a2320", "short"], "hat": ["cap", "#2f5a7a"],
                "top": ["#2f5a7a", "jacket"], "bottom": ["#3a3530", "trousers"], "shoes": "#25262b", "bag": "#8a5a3c"}}
HEADSET = {"wear": "headset"}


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
    """A short label line (display type, centred; the doc 'tag' draws tiny on Shorts, lesson 12-11)."""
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
    """A clear camera move that never stops (lessons 12-08/12-10)."""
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
# 0. hook (moving 3D): glide over the grains inside the packet, a rust wave sweeping toward us
S.append({"pad": 0.14, "lead": 0.04, "say": "Your hand warmer is *rusting*. That's the heat.", "caption_y": 0.74,
          "layers": [shot("a_hook.py", 3.4),
                     txt("IT'S *RUSTING*", 0.13, 124, enter="none"),
                     tag("MAGNIFIED VIEW", y=0.22, at=0.3)]})
# 1. booth wide: radio host Ved walks in (profile walk, headset), eyes on the LINE 1 screen
S.append({"pad": 0.14, "lead": 0.04, "say": "Line one, from snowy *Chicago*:", "sfx": "whoosh",
          "caption_y": 0.8, "camera": cam(1.0, 1.08, (0.5, 0.5), (0.48, 0.52)),
          "layers": [plate("booth_wide"),
                     ved("booth_wide", 0.5, -2.0, [["welcome", 0], ["point", 1.2]],
                         walk=[[0.0, 1.7, -2.2], [1.1, 0.5, -2.0]], rig_args=HEADSET, look_at=0.25)]})
# 2. mic close-up: Ved leans into the mic; the packet drops in beside him
S.append({"pad": 0.14, "lead": 0.04, "say": "how does this little packet get *hot*?", "caption_y": 0.62,
          "camera": cam(1.0, 1.1, (0.5, 0.45), (0.52, 0.42)),
          "layers": [plate("booth_mic"),
                     dict(close_ved([["think", 0], ["surprised", 1.4]], rig_args=HEADSET, turn=[[0.0, -15], [1.0, 0]]),
                          x=0.66, h=1.02),
                     prop("packet", 0.24, 0.53, 0.32, 0.3)]})
# 3. street wide: townspeople at the bus stop with their packets; Ved out on location
S.append({"pad": 0.14, "lead": 0.04, "say": "The wrapper keeps air *out*.", "transition": "auto", "sfx": "whoosh",
          "caption_y": 0.8, "camera": cam(1.0, 1.08, (0.5, 0.5), (0.46, 0.5)),
          "layers": [plate("st_wide"),
                     person("st_wide", "nurse", -0.9, -3.2, [["sad", 0]]),
                     person("st_wide", "student", -0.3, -3.6, [["hold", 0], ["take", 1.2]]),
                     ved("st_wide", 0.45, -4.4, [["explain", 0], ["point", 1.0]], look_at=0.3),
                     {"type": "stamp", "text": "SEALED: NO AIR", "tone": "blue", "angle": -6, "size": 66, "x": 0.5,
                      "y": 0.14, "at": 0.1, "sfx": "thud"}]})
# 4. moving 3D: oxygen streams in through the pouch's holes
S.append({"pad": 0.14, "lead": 0.04, "say": "Rip it open, and oxygen slips in through tiny *holes*.", "sfx": "paper",
          "caption_y": 0.76,
          "layers": [shot("b_pores.py", 3.6),
                     dict(hud("air in", "blue", at=0.6, text="OXYGEN", y=0.13), until=2.6, exit="fade")]})
# 5. RS-05 Blueprint: what's inside
S.append({"pad": 0.14, "lead": 0.04, "say": "Inside: iron powder, salt water, *charcoal*.", "transition": "zoom",
          "caption_y": 0.8, "min_dur": 3.3, "camera": cam(1.0, 1.1),
          "layers": [plate("booth_wide", blur=16, keys=[{"t": 0, "scale": 1.1}, {"t": 3.0, "scale": 1.2}]),
                     {"type": "look", "look": "RS-05", "x": 0.5, "y": 0.4, "w": 1.0, "h": 0.68, "at": 0.0, "sfx_gain": 0.5,
                      "backdrop": "dim",
                      "props": {"title": "HEAT PACK", "sheet": "SHEET 1",
                                "parts": [{"label": "IRON POWDER", "shape": "circle", "note": "the fuel"},
                                          {"label": "SALT WATER", "shape": "cyl", "note": "speeds it up"},
                                          {"label": "CHARCOAL", "shape": "box", "note": "spreads the heat"}]}}]})
# 6. moving 3D: oxygen lands on the grains, they turn to rust
S.append({"pad": 0.14, "lead": 0.04, "say": "Iron plus oxygen plus water makes *rust*,", "sfx": "whoosh",
          "caption_y": 0.78,
          "layers": [shot("c_rust.py", 3.4),
                     txt("IRON + O2 + WATER", 0.13, 96, enter="pop", at=0.2)]})
# 7. blueprint treatment: Ved close at the mic, the verdict
S.append({"pad": 0.14, "lead": 0.04, "say": "and rusting gives off *heat*.", "treat": "blueprint", "transition": "morph",
          "caption_y": 0.62, "camera": cam(1.04, 1.14, (0.5, 0.45), (0.5, 0.42)),
          "layers": [plate("booth_mic", blur=7),
                     dict(close_ved([["explain", 0], ["point", 0.8]]), x=0.6, h=1.04),
                     {"type": "stamp", "text": "RUST = HEAT", "tone": "red", "angle": -6, "size": 84, "x": 0.5,
                      "y": 0.15, "at": 0.05, "sfx": "thud"}]})
# 8. street low: over Ved's shoulder (back view) at the bike with the rusty chain
S.append({"pad": 0.14, "lead": 0.04, "say": "Same thing that eats a bike chain. Just way *faster*:", "sfx": "whoosh",
          "caption_y": 0.8, "camera": cam(1.0, 1.1, (0.5, 0.5), (0.56, 0.5)),
          "layers": [plate("st_low"),
                     ved("st_low", 3.7, -0.6, [["point", 0], ["explain", 1.6]], view="back"),
                     tag("SAME RUST, SLOWER", y=0.14, at=0.2)]})
# 9. moving 3D: pull back from one grain to the whole glowing floor
S.append({"pad": 0.14, "lead": 0.04, "say": "a powder is millions of tiny grains, all rusting at *once*.",
          "caption_y": 0.78,
          "layers": [shot("d_pile.py", 3.4),
                     dict(hud("surface", "gold", at=0.5, text="MORE SURFACE", y=0.13), until=3.2, exit="fade")]})
# 10. thermal treatment on the street: everyone glows warm
S.append({"pad": 0.14, "lead": 0.04, "say": "About a hundred thirty-five *degrees*,", "treat": "thermal",
          "transition": "luma", "caption_y": 0.8, "camera": cam(1.08, 1.0, (0.46, 0.5), (0.5, 0.5)),
          "layers": [plate("st_wide"),
                     person("st_wide", "nurse", -0.9, -3.2, [["happy", 0], ["cheer", 1.0]], hops=[[1.1, 0.04, 0.4]]),
                     person("st_wide", "mail", -0.5, -3.9, [["hold", 0]], walk=[[0.0, -0.5, -3.9], [1.6, 0.1, -3.7]]),
                     ved("st_wide", 0.5, -4.5, [["explain", 0], ["warm", 1.2]], look_at=0.3),
                     hud("heat", "red", at=0.3, text="~135 F / 57 C", y=0.13)]})
# 11. booth low angle: hero shot, ten hours
S.append({"pad": 0.14, "lead": 0.04, "say": "for up to ten *hours*.", "transition": "auto", "caption_y": 0.76, "min_dur": 2.4,
          "camera": cam(1.04, 1.12, (0.5, 0.5), (0.5, 0.46)),
          "layers": [plate("booth_low"),
                     ved("booth_low", 1.0, -1.0, [["explain", 0], ["crossed", 1.0]], angle="low", angle_amount=0.16),
                     hud("lasts", "gold", at=0.0, text="UP TO 10 HOURS", y=0.13)]})
# 12. comic beat: side-eye cut-away at the mic
S.append({"dur": 1.6, "captions": False,
          "layers": [plate("booth_mic", blur=8, keys=[{"t": 0, "scale": 1.15}, {"t": 1.7, "scale": 1.3}]),
                     dict(close_ved([["side_eye", 0]]), acting="none")],
          "beat": {"kind": "side_eye", "at": 0.1, "dur": 1.45, "who": "ved",
                   "text": "me paying $2 to hold *rust*", "text_y": 0.2, "sfx": "scratch"}})
# 13. payoff: booth wide, the packet is spent
S.append({"pad": 0.14, "lead": 0.04, "say": "When it goes cold, you're holding a bag of *rust*.", "caption_y": 0.8,
          "min_dur": 3.0, "camera": cam(1.08, 1.0, (0.5, 0.5), (0.5, 0.5), t=3.2),
          "layers": [plate("booth_wide"),
                     ved("booth_wide", 0.75, -2.2, [["shrug", 0], ["smirk", 1.6]]),
                     prop("packet", 0.2, 0.62, 0.22, 0.2),
                     {"type": "stamp", "text": "BAG OF RUST", "tone": "gold", "angle": -6, "size": 84, "x": 0.5,
                      "y": 0.14, "at": 1.2, "sfx": "thud"}]})

SRC = ["https://en.wikipedia.org/wiki/Hand_warmer",
       "https://science.howstuffworks.com/disposable-hand-warmers.htm",
       "https://www.cbsnews.com/minnesota/news/how-do-hand-warmer-packets-work",
       "https://www.fieldandstream.com/gear/how-do-hand-warmers-work",
       "https://www.theweathernetwork.com/en/news/science/explainers/how-hand-warmers-work"]
job = {"id": ID, "title": "Your hand warmer is secretly rusting 🔥",
       "description": "That little packet in your pocket gets hot because it's rusting. Air-activated hand warmers hold "
                      "fine iron powder, water, salt, activated charcoal and vermiculite. The outer wrapper keeps air away; "
                      "open it and oxygen gets in through the breathable inner pouch. Iron + oxygen + water = rust, and "
                      "that reaction gives off heat. It's the same chemistry that slowly rusts a bike chain, but a powder "
                      "has a huge surface for oxygen to reach, and salt speeds the reaction up, so it happens fast enough "
                      "to warm your hands: about 135 F (57 C), typically for around 8-10 hours. Charcoal spreads the heat "
                      "and vermiculite holds the water. When the iron has rusted away, the heat stops: you're holding a "
                      "bag of rust. (Don't put one directly on bare skin for long, and keep them away from small kids.)\n\n"
                      "Sources: Wikipedia, Hand warmer; HowStuffWorks; WCCO / CBS Minnesota; Field & Stream; "
                      "The Weather Network.",
       "tags": ["hand warmer", "how do hand warmers work", "hand warmers", "rust", "chemistry", "exothermic reaction",
                "winter", "science", "everyday science", "explained"],
       "hashtags": ["#science", "#chemistry"],
       "instagram": {"hashtags": ["#science", "#chemistry", "#handwarmers", "#winterhacks", "#explained"]},
       "meta": {"format": "big-question",
                "topic": "how a hand warmer gets hot: it's rusting; sealed wrapper keeps air out, inner pouch lets oxygen in "
                         "through tiny holes; iron powder + oxygen + water -> rust + heat (exothermic); salt speeds it, "
                         "charcoal spreads heat, vermiculite holds water; powder = huge surface so it's fast (a bike chain "
                         "rusts slowly); ~135 F, up to ~10 h; when cold it's a bag of rust",
                "hook": "contradiction",
                "idea_source": "trending (US winter cold, hand-warmer season) + viral-shaped (a mystery in your pocket "
                               "made simple: it's just rust) + unique angle (inside the packet); lane everyday mechanisms",
                "lane": "everyday mechanisms", "role": "radio host", "explain": "inside the machine",
                "role_visual": "late-night radio host Ved in a headset in his booth: glowing ON AIR light, a big broadcast "
                               "mic on a boom, a mixing desk, a LINE 1 CHICAGO caller screen, foam walls, a window onto the "
                               "snowy night city; he takes a caller's question",
                "styles": ["blender-3d", "booth-plates", "street-plates", "packet-interior", "treat:blueprint",
                           "treat:thermal", "RS-05", "hud", "stamp", "props", "comic"],
                "characters": ["ved", "extra"],
                "overrides": "one-off: Ved speaks at 1.22x (job voice speed) to meet the 2.6 words/s bar",
                "sources": SRC,
                "humour": {"trend": "'me paying $X to ...' self-own caption (evergreen US caption shape; this week's rising "
                                    "TikTok formats, e.g. Hunger Games 'Panem' and 'warning us' audios, didn't fit a "
                                    "chemistry beat without forcing); dry side-eye",
                           "beat": "side_eye", "scene": 12},
                "claims": [
                    {"claim": "hand warmers heat up because iron powder oxidises (rusts), an exothermic reaction", "tag": "PROVEN", "source": SRC[0]},
                    {"claim": "the outer wrapper keeps air out; the inner pouch lets oxygen in", "tag": "PROVEN", "source": SRC[2]},
                    {"claim": "salt speeds the reaction; charcoal spreads the heat", "tag": "PROVEN", "source": SRC[2]},
                    {"claim": "fine powder = more surface = faster reaction", "tag": "PROVEN", "source": SRC[3]},
                    {"claim": "about 135 F", "tag": "PROVEN", "source": SRC[3]},
                    {"claim": "lasts up to ~10 hours (8-10 typical)", "tag": "PROVEN", "source": SRC[1]},
                    {"claim": "grain shots are magnified and the glow is illustrative", "tag": "ILLUSTRATIVE", "source": ""}]},
       "thumbnail": {"title": "IT'S *RUSTING*", "title_y": 0.2, "title_size": 150, "max_w": 0.95, "blur": 4,
                     "glow": "#ff8a3c", "glow_x": 0.5, "glow_y": 0.5, "glow_strength": 1.1, "bg_saturation": 1.2,
                     "tint": ["#1c3f73", "#ff6a1a"], "tint_amount": 0.18,
                     "bg": [{"type": "image", "path": A + "plate_st_wide.png", "x": 0.5, "y": 0.5, "w": 1.15, "enter": "none"}],
                     "fg": [{"type": "image", "path": A + "packet.png", "x": 0.28, "y": 0.6, "w": 0.44, "enter": "none"},
                            {"type": "character", "id": "ved", "pose": "surprised", "x": 0.7, "y": 0.95, "h": 0.95, "enter": "none",
                             "acting": "none", "talk": False, "ground": False, "allow_outside_safe": True,
                             "rig_args": HEADSET}]},
       "privacy": "public", "speaker": "ved", "voice": {"speed": 1.22}, "assets_script": J + "assets.py", "scenes": S}
json.dump(job, open(J + "job.json", "w"), indent=1, ensure_ascii=False)
print("scenes", len(S))
for i, s in enumerate(S):
    for L in s["layers"]:
        if L.get("type") == "character" and L.get("ground", True) is not False:
            print(i, L["id"], (L.get("rig_args", {}).get("outfit") or {}).get("top", [""])[0], L["x"], L["y"], L["h"])
