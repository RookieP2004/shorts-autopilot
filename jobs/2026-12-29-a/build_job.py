"""2026-12-29-a: "Reindeer eyes turn blue every winter" (scale-shock, number-shock hook; reindeer-herder Ved).
Lane: animals and nature. Explain mode: analogy demo (the back of the eye is a mirror: summer's gold mirror bounces
light straight back out like a ball off a wall; winter's blue one scatters it around the rods like a pinball).
Built from the November reference builds jobs/2026-11-29-a / 2026-11-30-a (assets.py + build_job.py): a dressed Blender
set (the herders' camp on the tundra in polar-night winter and midnight-sun summer: tw_wide / tw_herd / tw_low /
tw_lichen / tw_lichen_uv / ts_wide / ts_herd plates), Blender cut-outs (a reindeer with gold or blue eyeshine), herder
Aila (townsperson) acting the story, Ved in the set.
Styles mixed: animated Blender shots (moving 3D: the hook in the polar night; inside the eye: the mirror squeezing
from gold to blue, the gold bounce, the blue scatter), plates with Ved and Aila, a whole-scene blueprint treatment (the
theory), an illustrated UV view, hud chips, a counter, a stamp, the comic beat.
Facts (checked 2026-12-29):
- Stokkan et al., Proc. R. Soc. B 280: 20132451 (2013): the reindeer tapetum lucidum is golden in summer (most light
  reflected straight back through the retina) and deep blue in winter (less light leaves the eye); winter animals have
  higher intra-ocular pressure, attributed to pupils dilated for the whole winter; tighter collagen spacing makes the
  blue; scattering raises photon capture at the cost of sharpness.
- National Geographic (Yong, 2013): winter retinas measured at least 1,000 times more sensitive to light than summer ones;
  months of dilated pupils block drainage, pressure squeezes fluid from between the fibres; ~3 months of winter darkness.
  Dan-Eric Nilsson doubts the mirror alone explains 1,000x (the retina may change too): the mechanism is THEORY.
- UCL / Hogg et al., Journal of Experimental Biology 214 (2011): reindeer see ultraviolet (~320-350 nm); snow reflects up to
  80% of UV; lichens (winter food) absorb UV and look black against the snow (AMNH).
Run after the assets exist: python jobs/2026-12-29-a/build_job.py
"""
import json, os, sys
sys.path.insert(0, os.getcwd())
from autopilot.stage import Stage
from PIL import Image

ID = "2026-12-29-a"
J = f"jobs/{ID}/"
A = J + "assets/"
SH = J + "shots/"
PL = ("tw_wide", "tw_herd", "tw_low", "tw_lichen", "tw_lichen_uv", "ts_wide", "ts_herd")
ST = {n: Stage(A + f"plate_{n}.json") for n in PL if os.path.exists(A + f"plate_{n}.json")}
OUT = {"aila": {"skin": "#e3b48e", "build": "slim", "hair": ["#7a4a2a", "bun"], "hat": ["headscarf", "#c0392b"],
                "top": ["#2f5aa0", "jacket"], "bottom": ["#2a2f3a", "trousers"], "shoes": "#3a2a20"},
       "aila_s": {"skin": "#e3b48e", "build": "slim", "hair": ["#7a4a2a", "bun"], "hat": ["headscarf", "#c0392b"],
                  "top": ["#f2b04a", "shirt"], "bottom": ["#2a2f3a", "trousers"], "shoes": "#3a2a20"}}
WEAR = {"wear": "scarf,cap"}


def plate(name, blur=0, **k):
    return {"type": "image", "path": A + f"plate_{name}.png", "x": 0.5, "y": 0.5, "w": 1.0, "enter": "none", "blur": blur, **k}


def deer(set_, wx, wy, season, **k):
    """A reindeer cut-out standing on the plate's floor (sized by the plate's camera)."""
    st = ST[set_]
    fx, fy = st.point(wx, wy, 0.0)
    _, hy = st.point(wx, wy, 1.85)
    h = fy - hy
    path = A + f"rd_{season}.png"
    try:
        iw, ih = Image.open(path).size
    except Exception:
        iw, ih = 3, 5
    w = h * iw / ih * 1920 / 1080
    return {"type": "image", "path": path, "x": round(fx, 4), "y": round(fy - h / 2, 4), "w": round(w, 4),
            "enter": k.pop("enter", "none"), **k}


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
         "acting": acting, "allow_outside_safe": True, "ground": True}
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
         "enter": "none", "acting": acting, "talk": False, "rig_args": {"outfit": OUT[who]}, "allow_outside_safe": True,
         "ground": True}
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
# 0. hook (moving 3D): polar night, a reindeer lifts its head, eyes shining blue
S.append({**P, "say": "Every winter, a reindeer's eyes turn *blue*.", "caption_y": 0.8, "min_dur": 2.6,
          "layers": [shot("a_hook.py", 3.6), txt("THEIR EYES TURN *BLUE*", 0.17, 112, enter="none")]})
# 1. the herd at night + the number
S.append({**P, "say": "And they get at least a *thousand* times", "transition": "auto", "sfx": "whoosh",
          "caption_y": 0.8, "camera": cam(1.0, 1.13, (0.45, 0.55), (0.42, 0.53), t=1.4),
          "layers": [plate("tw_herd"),
                     {"type": "counter", "from": 1, "to": 1000, "count_dur": 1.2, "prefix": "", "suffix": "x", "size": 190,
                      "x": 0.5, "y": 0.2, "at": 0.15, "color": "#6fb0ff", "sfx": "tick"}]})
# 1b. the hero reindeer close, eyes shining blue
S.append({**P, "say": "more sensitive to *light*.", "transition": "auto", "caption_y": 0.8,
          "camera": cam(1.0, 1.13, (0.5, 0.5), (0.5, 0.47), t=1.0),
          "layers": [plate("tw_low", blur=9, keys=[{"t": 0, "scale": 1.08}, {"t": 2.0, "scale": 1.14}]),
                     {"type": "image", "path": A + "rd_blue.png", "x": 0.5, "y": 0.52, "w": 0.48, "enter": "none",
                      "keys": [{"t": 0, "scale": 1.0}, {"t": 2.0, "scale": 1.06}]},
                     hud("winter retina, measured", "blue", "MORE SENSITIVE", at=0.3, y=0.21)]})
# 2. summer wide: Aila with a reindeer whose eyes shine gold
S.append({**P, "say": "In summer, the sun barely goes down.", "transition": "auto", "sfx": "whoosh",
          "caption_y": 0.8, "camera": cam(1.0, 1.13, (0.5, 0.56), (0.55, 0.54), t=1.4),
          "layers": [plate("ts_wide"),
                     person("ts_wide", "aila_s", -0.6, 1.2, [["happy", 0], ["point", 1.0]],
                            walk=[[0.0, -1.3, 1.3], [1.0, -0.6, 1.2]]),
                     hud("midnight sun", "gold", "SUMMER", at=0.3, y=0.21)]})
# 2b. summer herd: a reindeer whose eyes shine gold
S.append({**P, "say": "Their eyes shine *gold*.", "transition": "auto", "caption_y": 0.8,
          "camera": cam(1.0, 1.13, (0.45, 0.55), (0.42, 0.53), t=1.2),
          "layers": [plate("ts_herd"),
                     deer("ts_herd", -1.6, 3.6, "gold", enter="pop", at=0.25, sfx="pop"),
                     hud("summer eyes", "gold", "GOLD MIRROR", at=0.5, y=0.21)]})
# 3. woodcut polar night: herder Ved walks in
S.append({**P, "say": "Winter brings weeks with no *sunrise*.", "transition": "auto",
          "sfx": "whoosh", "caption_y": 0.8, "camera": cam(1.0, 1.13, (0.5, 0.55), (0.48, 0.53), t=1.8),
          "layers": [plate("tw_wide"),
                     ved("tw_wide", 0.4, 0.6, [["explain", 0], ["point", 1.4]],
                         walk=[[0.0, 1.9, 0.2], [1.3, 0.4, 0.6]], look_at=0.35, rig_args=WEAR)]})
# 4. close-up: pupils wide open
S.append({**P, "say": "So their pupils stay wide open for *months*, day and night.", "transition": "auto", "caption_y": 0.8,
          "camera": cam(1.04, 1.17, (0.5, 0.5), (0.5, 0.47), t=1.4),
          "layers": [plate("tw_herd", blur=10, keys=[{"t": 0, "scale": 1.08}, {"t": 2.5, "scale": 1.16}]),
                     dict(close_ved([["serious", 0], ["explain", 0.9]]), x=0.6, y=0.98, h=1.04, look_at=0.25,
                          rig_args=WEAR),
                     hud("dark all day", "blue", "PUPILS WIDE", at=0.5, y=0.21)]})
# 5. low angle: the theory
S.append({**P, "say": "Scientists think that builds *pressure* in the eye,", "treat": "woodcut", "transition": "morph", "sfx": "whoosh",
          "caption_y": 0.8, "camera": cam(1.0, 1.13, (0.5, 0.5), (0.5, 0.5), t=1.6),
          "layers": [plate("tw_low"),
                     ved("tw_low", 0.6, 0.6, [["think", 0], ["explain", 1.0]], angle="low", angle_amount=0.15,
                         look_at=0.4),
                     hud("THEORY", "gold", "PRESSURE BUILDS", at=0.4, y=0.21)]})
# 6. moving 3D: the mirror squeezes, gold -> blue
S.append({**P, "say": "squeezing the mirror at the back much *tighter*.", "transition": "zoomblur", "sfx": "whoosh",
          "caption_y": 0.8, "min_dur": 2.6,
          "layers": [shot("b_squeeze.py", 3.3), hud("inside the eye, illustrated", "blue", "THE MIRROR", at=0.3, y=0.21)]})
# 7. moving 3D: gold bounces straight back
S.append({**P, "say": "A gold mirror bounces the light straight back out of the *eye*.", "transition": "morph", "sfx": "whoosh",
          "caption_y": 0.8, "min_dur": 2.6,
          "layers": [shot("c_bounce.py", 3.2), hud("summer", "gold", "STRAIGHT BACK", at=0.4, y=0.21)]})
# 8. moving 3D: blue scatters
S.append({**P, "say": "A blue one *scatters* it around, so more of it gets caught.", "transition": "morph", "sfx": "whoosh",
          "caption_y": 0.8, "min_dur": 2.6,
          "layers": [shot("d_scatter.py", 3.2), hud("winter", "blue", "SCATTERED", at=0.4, y=0.21)]})
# 9. comic beat: side-eye cut-away
S.append({"dur": 1.1, "transition": "auto", "captions": False,
          "layers": [plate("tw_herd", blur=10, keys=[{"t": 0, "scale": 1.2}, {"t": 1.6, "scale": 1.26}]),
                     dict(close_ved([["side_eye", 0]]), acting="none", y=0.98, rig_args=WEAR)],
          "beat": {"kind": "side_eye", "at": 0.1, "dur": 0.95, "who": "ved",
                   "text": "Rudolph's nose got a song. The *eyes* did the work.", "text_y": 0.2, "sfx": "scratch"}})
# 10. close on the snow: lichen
S.append({**P, "say": "They can also see *ultraviolet*.", "transition": "auto", "sfx": "whoosh", "caption_y": 0.8,
          "camera": cam(1.0, 1.13, (0.5, 0.5), (0.5, 0.52), t=1.4),
          "layers": [plate("tw_lichen"), hud("measured, 2011", "blue", "UV VISION", at=0.3, y=0.24)]})
# 11. Ved's back view at the herd
S.append({**P, "say": "Snow reflects it *all*.", "transition": "auto", "caption_y": 0.8,
          "camera": cam(1.0, 1.13, (0.5, 0.55), (0.46, 0.53), t=1.2),
          "layers": [plate("tw_herd"),
                     ved("tw_herd", -0.9, 2.2, [["explain", 0], ["point", 0.6]], view="back", turn=[[0, -15], [1.0, 10]]),
                     hud("snow", "blue", "REFLECTS UV", at=0.2, y=0.21)]})
# 12. the UV view: lichen shows up black
S.append({**P, "say": "Reindeer moss, the food they dig for, looks *black*.", "transition": "morph", "sfx": "whoosh", "caption_y": 0.8,
          "camera": cam(1.0, 1.13, (0.5, 0.5), (0.5, 0.52), t=1.4),
          "layers": [plate("tw_lichen_uv"), hud("lichen, UV view, illustrated", "gold", "DINNER", at=0.4, y=0.24)]})
# 13. the cost: Ved with Aila by the herd
S.append({**P, "say": "*Blurrier*, but brighter.", "transition": "auto", "sfx": "whoosh", "caption_y": 0.8,
          "camera": cam(1.0, 1.13, (0.5, 0.55), (0.52, 0.53), t=1.4),
          "layers": [plate("tw_wide"),
                     person("tw_wide", "aila", -0.8, 1.5, [["idle", 0], ["shrug", 1.0]]),
                     ved("tw_wide", 0.5, 0.4, [["explain", 0], ["shrug", 0.8]], look_at=0.3),
                     hud("the cost", "red", "LESS SHARP", at=0.3, y=0.21)]})
# 14. payoff: back at the herd, blue eyes
S.append({**P, "say": "That's why their eyes turn *blue*.", "transition": "auto", "sfx": "whoosh",
          "caption_y": 0.8, "pad": 0.12, "camera": cam(1.0, 1.13, (0.45, 0.55), (0.42, 0.55), t=1.8),
          "layers": [plate("tw_herd"),
                     person("tw_herd", "aila", -3.2, 4.4, [["happy", 0], ["cheer", 1.4]], hops=[[1.5, 0.05]]),
                     ved("tw_herd", -1.2, 2.6, [["welcome", 0], ["point", 1.0], ["warm", 2.0]], look_at=0.3),
                     stamp("WINTER MODE", "blue", at=1.2, y=0.27, size=78)]})

SRC = ["https://pubmed.ncbi.nlm.nih.gov/24174115/",
       "https://www.nationalgeographic.com/science/article/why-are-reindeer-eyes-golden-in-summer-but-blue-in-winter",
       "https://www.ucl.ac.uk/news/2022/jul/opinion-how-reindeer-eyes-transform-winter-give-them-twilight-vision",
       "https://www.amnh.org/explore/news-blogs/caribou-uv-vision-food"]
job = {"id": ID, "title": "Reindeer eyes turn BLUE every winter 🦌",
       "description": "Reindeer eyes change colour with the seasons. Behind the retina sits a mirror, the tapetum lucidum. "
                      "In the Arctic summer, when the sun barely sets, it shines gold and bounces most light straight back "
                      "out. In winter, with weeks of no sunrise, it turns deep blue. Scientists think months of wide-open "
                      "pupils raise the pressure inside the eye, squeezing the mirror's collagen fibres closer together, "
                      "and tighter fibres reflect blue. The blue mirror scatters light around the light-sensitive cells, "
                      "so more of it gets caught: winter retinas were measured at least 1,000 times more sensitive than "
                      "summer ones (some scientists think the retina itself changes too). The price is a blurrier picture. "
                      "Reindeer also see ultraviolet: snow reflects it, while lichen (reindeer moss), their winter food, absorbs it and shows "
                      "up dark. The UV view and the inside of the eye are illustrations.\n\n"
                      "Sources: Stokkan et al., Proceedings of the Royal Society B (2013); National Geographic (2013); "
                      "UCL News (2022); Hogg et al., Journal of Experimental Biology (2011), via the American Museum of "
                      "Natural History.",
       "tags": ["reindeer", "reindeer eyes", "reindeer eyes blue in winter", "tapetum lucidum", "animal facts",
                "arctic animals", "eyeshine", "christmas", "science", "explained"],
       "hashtags": ["#animals", "#reindeer"],
       "instagram": {"hashtags": ["#animals", "#reindeer", "#animalfacts", "#arctic", "#explained"]},
       "meta": {"format": "scale-shock",
                "topic": "reindeer eyes turn blue in winter: the tapetum lucidum is gold in summer (bounces light straight "
                         "back) and deep blue in winter (scatters it, more photons caught, blurrier); months of dilated "
                         "pupils raise eye pressure and squeeze the collagen fibres tighter (THEORY, Stokkan 2013); winter "
                         "retinas at least 1,000x more sensitive (measured; mechanism debated); UV vision: lichen shows up "
                         "dark on snow (Hogg 2011)",
                "hook": "number-shock",
                "idea_source": "viral-shaped (a famous Christmas animal with a hidden superpower, one clear cause) + "
                               "trending (Christmas week, Rudolph) + unique angle (the colour change and its pressure "
                               "mechanism, few Shorts show it); lane animals and nature, review steer: famous animals",
                "lane": "animals and nature", "role": "reindeer herder", "explain": "analogy demo",
                "role_visual": "Herder Ved (scarf and cap) at the herders' camp: log hut, corral, sled, lantern, his herd "
                               "of reindeer, with herder Aila",
                "styles": ["blender-3d", "camp-plates", "eye-interior", "treat:woodcut", "uv-view", "counter", "hud",
                           "stamp", "comic"],
                "characters": ["ved", "extra"],
                "sources": SRC,
                "humour": {"trend": "timeless dry reaction, Christmas-week tie-in (no current US trend fit naturally): "
                                    "'Rudolph's nose got a song. The eyes did the work.'", "beat": "side_eye", "scene": 11},
                "claims": [
                    {"claim": "the reindeer tapetum is golden in summer and deep blue in winter", "tag": "PROVEN",
                     "source": SRC[0]},
                    {"claim": "winter retinas measured at least 1,000 times more sensitive to light than summer ones",
                     "tag": "PROVEN", "source": SRC[1]},
                    {"claim": "dilated pupils raise eye pressure, which squeezes the collagen fibres and turns the mirror "
                              "blue; scattering catches more light", "tag": "THEORY", "source": SRC[0]},
                    {"claim": "reindeer see UV; lichen absorbs UV and looks dark on snow", "tag": "PROVEN",
                     "source": SRC[3]}]},
       "thumbnail": {"title": "BLUE *EYES?*", "title_y": 0.2, "title_size": 160, "max_w": 0.95, "blur": 14,
                     "glow": "#6fb0ff", "glow_x": 0.5, "glow_y": 0.55, "glow_strength": 1.2, "bg_saturation": 1.2,
                     "tint": ["#1d3466", "#d9a27a"], "tint_amount": 0.2,
                     "bg": [plate("tw_herd")],
                     "fg": [{"type": "image", "path": A + "rd_blue.png", "x": 0.3, "y": 0.6, "w": 0.5, "enter": "none"},
                            {"type": "character", "id": "ved", "pose": "surprised", "x": 0.66, "y": 0.95, "h": 0.95,
                             "enter": "none", "acting": "none", "talk": False, "ground": False, "allow_outside_safe": True}]},
       "style_override": {"grade": {"enabled": True, "strength": 0.12, "contrast": 0.96}},
       "privacy": "public", "speaker": "ved", "assets_script": J + "assets.py", "scenes": S}
json.dump(job, open(J + "job.json", "w"), indent=1, ensure_ascii=False)
print("scenes", len(S))
