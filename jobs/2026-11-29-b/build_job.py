"""2026-11-29-b: "What if you dropped 14 wolves into Yellowstone?" (what-if; Time-traveller Ved runs the valley forward
from 1995 on a timber overlook). Explain mode: what-if simulation (change one rule, run the world forward).
Lane: animals and nature. US-first topic (Yellowstone), honest update of a famous viral story (the debate is current:
Wilmers' 2025 review, the 2025-2026 aspen papers and replies).
Styles mixed: animated Blender shots (moving 3D: a wolf pack trotting through the golden valley, an elk herd bolting along
the river with wolves behind, a time-lapse crane as willow thickets grow along the banks), Ved's overlook plates (3D set,
Time-traveller Ved with a brass time ring and a pocket watch, a park ranger), a Reelsmith RS-09 Word Beat, hud chips,
a FlowDiagram motion clip (cream cards: the chain and the other causes), honesty tags, stamps, the comic beat.
Facts (verified 2026-11-29):
- 14 gray wolves were released in Yellowstone in 1995 (Inside Climate News 2025; NPS: 31 from western Canada in 1995-96,
  41 in total by 1997).
- Before the wolves there were more than 20,000 elk on the northern range; with more carnivores "and including other
  factors" elk declined (NPS, Smith et al., Yellowstone Science); elk changes are "inextricably linked" to other
  predators, hunting outside the park and weather (NPS Wolf Ecology). Hunting, cougar recovery and grizzly predation on
  calves also influenced elk (Inside Climate News, 22 Nov 2025).
- Willows along streams: crown volume up ~1,500% (2001-2020), Ripple et al., "The strength of the Yellowstone trophic
  cascade after wolf reintroduction", Global Ecology and Conservation 2025 (Discover Wildlife).
- Debate: Wilmers et al. review (~170 citations): effects "a lot more complicated and weaker than what was initially
  thought"; the river/riparian explanation is a theory; aspen recovery not in all parts of the park, bison matter
  (Inside Climate News 2025; Discover Magazine 2026).
Run after the assets exist: python jobs/2026-11-29-b/build_job.py
"""
import json, os, sys
sys.path.insert(0, os.getcwd())
from autopilot.stage import Stage

ID = "2026-11-29-b"
J = f"jobs/{ID}/"
A = J + "assets/"
SH = J + "shots/"
ST = {n: Stage(A + f"plate_{n}.json") for n in ("ov_wide", "ov_watch", "ov_low")}
OUT = {"ranger": {"skin": "#c98e62", "build": "regular", "hat": ["straw", "#8a6d3b"],
                  "top": ["#7a8450", "shirt"], "bottom": ["#4a4636", "trousers"], "shoes": "#3a2a1e"}}


def plate(name, blur=0, **k):
    return {"type": "image", "path": A + f"plate_{name}.png", "x": 0.5, "y": 0.5, "w": 1.0, "enter": "none", "blur": blur, **k}


def sprite(name, x, y, w, **k):
    return {"type": "image", "path": A + name + ".png", "x": x, "y": y, "w": w, "enter": k.pop("enter", "none"), **k}


def shot(script, dur, samples=14, res=0.42):
    return {"dur": dur, "type": "blender", "script": SH + script, "x": 0.5, "y": 0.5, "w": 1.0, "h": 1.0, "enter": "none",
            "fps": 15, "res": res, "samples": samples}


def txt(t, y, size=92, **k):
    return {"type": "text", "text": t, "font": "display", "x": 0.5, "y": y, "size": size, "max_w": 0.88,
            "stroke": "#0b0f12", "stroke_width": 7, **k}


def hud(label, text, tone, at=0.4, y=0.13, **k):
    return {"type": "hud", "label": label, "text": text, "x": 0.5, "y": y, "at": at, "enter": "pop", "sfx": "click",
            "sfx_gain": 0.5, "tone": tone, **k}


def tag(t, y=0.21, at=0.6):
    return {"type": "tag", "text": t, "x": 0.5, "y": y, "at": at, "size": 54}


def motion(comp, props, x=0.5, y=0.5, w=1.0, h=1.0, at_=0.0, **k):
    return {"type": "motion", "comp": comp, "props": props, "x": x, "y": y, "w": w, "h": h, "at": at_, "enter": "none", **k}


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


def person(set_, who, wx, wy, acting, walk=None, **k):
    st = ST[set_]
    p = st.place(wx, wy, "extra")
    L = {"type": "character", "id": "extra", "pose": acting[0][0], "x": p["x"], "y": p["y"], "h": p["h"],
         "enter": "none", "acting": acting, "talk": False, "rig_args": {"outfit": OUT[who]}, "allow_outside_safe": True}
    if walk:
        L["keys"] = st.walk(walk, p, "extra")
    L.update(k)
    return L


def close_ved(acting, **k):
    return {"type": "character", "id": "ved", "pose": acting[0][0], "x": 0.5, "y": 0.8, "h": 1.06, "enter": "none",
            "acting": acting, "ground": False, "allow_outside_safe": True, **k}


TT = {"wear": "goggles"}
S = []
# 0. hook (moving 3D): the pack trots out of the golden valley at a low camera; the question on screen at frame 0
S.append({"say": "What if you dropped *fourteen wolves* into Yellowstone? America did.",
          "caption_y": 0.74,
          "layers": [shot("a_wolves.py", 4.4),
                     txt("WHAT IF: *14 WOLVES?*", 0.15, 104, enter="none"),
                     hud("Yellowstone, USA", "1995", "gold", at=2.9, y=0.27)]})
# 1. overlook wide: Time-traveller Ved (goggles) steps out by his brass time ring; a ranger looks out over the valley
S.append({"say": "I'm Ved, from the future. Back then: *twenty thousand* elk.",
          "transition": "slide_left", "caption_y": 0.74,
          "camera": {"keys": [{"t": 0, "zoom": 1.0, "focus": [0.5, 0.5]}, {"t": 4.2, "zoom": 1.08, "focus": [0.54, 0.48]}]},
          "layers": [plate("ov_wide"),
                     person("ov_wide", "ranger", -1.25, -1.3, [["idle", 0], ["point", 2.4]]),
                     ved("ov_wide", 0.5, -2.2, [["welcome", 0], ["explain", 1.6], ["point", 2.9]], walk=[[0.0, 1.5, 0.4], [1.0, 0.5, -2.2]],
                         rig_args=TT),
                     hud("northern range elk", "20,000+", "blue", at=2.6, y=0.13)]})
# 2. RS-09 Word Beat: the elk ate every young tree
S.append({"say": "They munched young willows and aspens down to *stubs*.",
          "transition": "zoom", "caption_y": 0.8, "pad": 0.3,
          "layers": [plate("ov_low", blur=14, keys=[{"t": 0, "scale": 1.1}, {"t": 3.6, "scale": 1.18}]),
                     {"type": "look", "look": "RS-09", "x": 0.5, "y": 0.42, "w": 1.0, "h": 0.7, "at": 0.0, "sfx_gain": 0.5,
                      "props": {"words": ["MUNCH", "MUNCH", "MUNCH", "STUBS"], "key": 3, "palette": "house"}}]})
# 3. moving 3D: the elk herd bolts along the river, two wolves behind
S.append({"say": "Wolves hunted. Elk fell, helped by bears, cougars and *hunters*.",
          "transition": "cut", "sfx": "whoosh", "caption_y": 0.76,
          "layers": [shot("b_herd.py", 4.6), hud("elk on the northern range", "FEWER", "red", at=0.9),
                     tag("PROVEN: NPS COUNTS", y=0.21, at=1.4)]})
# 4. moving 3D: time-lapse, willows grow back along the banks
S.append({"say": "Some streams? Willows boomed: crowns up *fifteen hundred percent*.",
          "transition": "cut", "sfx": "whoosh", "caption_y": 0.76,
          "layers": [shot("c_willows.py", 4.6), hud("willow crowns, 2001-2020", "+1,500%", "green", at=1.6),
                     tag("PROVEN: RIPPLE ET AL. 2025", y=0.21, at=2.0)]})
# 5. comic beat: deadpan cut-away by the pocket watch
S.append({"dur": 1.6, "transition": "cut", "captions": False,
          "layers": [plate("ov_watch", blur=8, keys=[{"t": 0, "scale": 1.15}]),
                     dict(close_ved([["deadpan", 0]]), acting="none")],
          "beat": {"kind": "deadpan", "at": 0.1, "dur": 1.45, "who": "ved",
                   "text": "14 wolves. *zero* ecology degrees.", "text_y": 0.2, "sfx": "scratch"}})
# 6. FlowDiagram (cream cards): the chain, and the other causes feeding it
S.append({"say": "But scientists still argue how much was the *wolves*.",
          "transition": "cut", "caption_y": 0.8, "pad": 0.3,
          "layers": [plate("ov_watch", blur=14, keys=[{"t": 0, "scale": 1.08}, {"t": 4.0, "scale": 1.16}]),
                     motion("FlowDiagram", {"nodes": [{"id": "w", "label": "WOLVES", "x": 0.3, "y": 0.18},
                                                      {"id": "o", "label": "BEARS, COUGARS, HUNTERS", "x": 0.66, "y": 0.3, "w": 0.4},
                                                      {"id": "e", "label": "FEWER ELK", "x": 0.4, "y": 0.46, "color": "#ffd9d2"},
                                                      {"id": "v", "label": "MORE WILLOWS?", "x": 0.6, "y": 0.62, "color": "#d8f2df"}],
                                            "edges": [["w", "e"], ["o", "e"], ["e", "v"]], "step": 0.5}),
                     close_ved([["think", 0], ["explain", 1.6]], x=0.84, y=0.95, h=0.5)]})
# 7. low angle: the famous rivers story, too simple
S.append({"say": "'Wolves changed the rivers'? Many scientists say: too *simple*.",
          "transition": "cut", "sfx": "whoosh", "caption_y": 0.74,
          "camera": {"keys": [{"t": 0, "zoom": 1.1, "focus": [0.42, 0.5]}, {"t": 3.8, "zoom": 1.1, "focus": [0.58, 0.5]}]},
          "layers": [plate("ov_low", keys=[{"t": 0, "scale": 1.0}, {"t": 4.0, "scale": 1.05}]),
                     ved("ov_low", 0.0, -1.2, [["serious", 0], ["shrug", 2.2]]),
                     {"type": "stamp", "text": "THEORY, NOT PROVEN", "tone": "red", "angle": -7, "size": 64, "x": 0.5,
                      "y": 0.18, "at": 2.0, "sfx": "thud"}]})
# 8. payoff, wide: the chain reaction
S.append({"say": "Wolves didn't fix Yellowstone *alone*.",
          "transition": "cut", "caption_y": 0.74,
          "layers": [{"type": "image", "path": J + "out/shots/s04_l00/0069.png", "x": 0.5, "y": 0.5, "w": 1.0, "enter": "none",
                      "blur": 6, "keys": [{"t": 0, "scale": 1.05}, {"t": 2.6, "scale": 1.14}]},
                     {"type": "character", "id": "ved", "pose": "explain", "x": 0.66, "y": 0.86, "h": 0.84, "enter": "none",
                      "acting": [["explain", 0], ["crossed", 1.2]], "ground": False, "allow_outside_safe": True,
                      "keys": [{"t": 0, "x": 1.25}, {"t": 0.6, "x": 0.66, "walk": True}]}]})
S.append({"say": "They started a *chain reaction*.",
          "transition": "cut", "caption_y": 0.74, "pad": 0.5, "min_dur": 3.0,
          "camera": {"keys": [{"t": 0, "zoom": 1.08, "focus": [0.5, 0.5]}, {"t": 3.0, "zoom": 1.0, "focus": [0.5, 0.5]}]},
          "layers": [plate("ov_wide"),
                     person("ov_wide", "ranger", -1.25, -1.3, [["idle", 0], ["happy", 1.2]]),
                     ved("ov_wide", 0.5, -2.2, [["explain", 0], ["smirk", 1.3]], rig_args=TT),
                     {"type": "stamp", "text": "REAL, BUT TANGLED", "tone": "green", "angle": -6, "size": 72, "x": 0.5,
                      "y": 0.18, "at": 0.8, "sfx": "thud"}]})

SRC = ["https://www.nps.gov/yell/learn/nature/wolf-restoration.htm",
       "https://home.nps.gov/articles/wolf-restoration-in-yellowstone-reintroduction-to-recovery.htm",
       "https://www.nps.gov/yell/learn/nature/wolf.htm",
       "https://www.discoverwildlife.com/environment/trophic-cascade-yellowstone-national-park",
       "https://insideclimatenews.org/news/22112025/predator-impact-on-ecosystems/",
       "https://www.discovermagazine.com/wolf-reintroduction-to-yellowstone-national-park-helped-restore-aspen-trees-but-there-is-still-much-to-learn-48808"]
job = {"id": ID, "title": "What if you dropped 14 wolves into Yellowstone? 🐺",
       "description": "In 1995, the US released 14 gray wolves into Yellowstone, the first of 41 by 1997. Before they came, "
                      "the northern range had more than 20,000 elk, and young willows and aspens were browsed down hard. "
                      "With wolves back, elk numbers fell (bears, cougars, hunters and weather played their part too), and "
                      "along some streams willows came roaring back: a 2025 study (Ripple et al., Global Ecology and "
                      "Conservation) measured willow crown volume up about 1,500% from 2001 to 2020. But scientists still "
                      "argue how much of that is the wolves: a 2025 review led by Chris Wilmers found the effects 'a lot "
                      "more complicated and weaker than what was initially thought', and the famous 'wolves changed the "
                      "rivers' story is a theory, not a proven fact. The wolves started a chain reaction, just a tangled one.\n\n"
                      "Sources: US National Park Service (Wolf Restoration; Smith et al., Yellowstone Science); Discover "
                      "Wildlife on Ripple et al. 2025; Inside Climate News (Nov 2025) on the Wilmers review; Discover Magazine (2026).",
       "tags": ["yellowstone wolves", "wolf reintroduction", "trophic cascade", "what if", "yellowstone", "elk",
                "wolves", "ecology", "nature", "explained"],
       "hashtags": ["#wolves", "#nature"],
       "instagram": {"hashtags": ["#nature", "#yellowstone", "#wolves", "#wildlife", "#explained"]},
       "meta": {"format": "what-if",
                "topic": "what happened when 14 wolves were dropped into Yellowstone (1995): 20,000+ elk before, elk fell "
                         "(with bears, cougars, hunters), willow crowns up ~1,500% along some streams (Ripple et al. 2025), "
                         "but the cascade is debated (Wilmers review 2025: weaker and more complicated; rivers story = theory)",
                "hook": "what-if",
                "idea_source": "viral-shaped (the famous 'how wolves change rivers' story, made honest) + trending (new 2025-26 "
                               "studies and replies on the Yellowstone cascade) + US-first; lane animals and nature",
                "lane": "animals and nature", "role": "time traveller", "explain": "what-if simulation",
                "role_visual": "Time-traveller Ved (goggles in two scenes) on a timber overlook above the valley, beside his "
                               "brass time ring with a glowing rim and a big pocket watch on a lectern; he walks out of the "
                               "ring and runs the valley forward from 1995; a park ranger watches",
                "styles": ["blender-3d", "overlook", "RS-09", "hud", "FlowDiagram", "tag", "stamp", "comic"],
                "characters": ["ved", "extra"],
                "sources": SRC,
                "humour": {"trend": "timeless dry deadpan (no current US trend fitted naturally this week; the 'great meme "
                                    "reset' and 'Remember November 2026' were off-topic or political)", "beat": "deadpan", "scene": 5},
                "claims": [
                    {"claim": "14 gray wolves released in Yellowstone in 1995 (41 by 1997)", "tag": "PROVEN", "source": SRC[0]},
                    {"claim": "more than 20,000 elk before the wolves; elk declined with more carnivores and other factors", "tag": "PROVEN", "source": SRC[1]},
                    {"claim": "bears, cougars and hunters also cut elk numbers", "tag": "PROVEN", "source": SRC[4]},
                    {"claim": "willow crown volume up ~1,500% (2001-2020) along streams", "tag": "PROVEN", "source": SRC[3]},
                    {"claim": "how much is due to wolves is debated; effects weaker and more complicated than first thought", "tag": "THEORY", "source": SRC[4]},
                    {"claim": "'wolves changed the rivers' is a theory, not proven", "tag": "THEORY", "source": SRC[4]}]},
       "thumbnail": {"title": "*14* WOLVES", "title_y": 0.2, "title_size": 170, "max_w": 0.95, "blur": 4,
                     "glow": "#ffd27a", "glow_x": 0.5, "glow_y": 0.5, "glow_strength": 1.1, "bg_saturation": 1.25,
                     "tint": ["#3a5a2a", "#d9a53a"], "tint_amount": 0.2,
                     "bg": [{"type": "image", "path": J + "out/shots/s00_l00/0060.png", "x": 0.42, "y": 0.5, "w": 1.25,
                             "enter": "none"}],
                     "fg": [{"type": "character", "id": "ved", "pose": "surprised", "x": 0.7, "y": 0.95, "h": 0.95, "enter": "none",
                             "acting": "none", "talk": False, "ground": False, "allow_outside_safe": True}]},
       "privacy": "public", "speaker": "ved", "assets_script": J + "assets.py", "scenes": S}
json.dump(job, open(J + "job.json", "w"), indent=1, ensure_ascii=False)
print("scenes", len(S))
