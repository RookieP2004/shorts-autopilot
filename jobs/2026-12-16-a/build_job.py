"""2026-12-16-a: "Are you still you? Your body is the Ship of Theseus" (deep-question told as a story with a twist;
Tour-guide Ved at an ancient harbour). Lane: philosophy and God (identity). Explain mode: story (the Ship of Theseus,
Hobbes's twist) then the turn onto the viewer's own body with real cell-turnover numbers.
Built from the November reference build jobs/2026-11-29-a (assets.py + build_job.py): one dressed Blender set (the
harbour) with wide / medium / low plates and a fourth plate with both ships, Blender cut-outs (old plank, new plank,
brain), townspeople (a shipwright, a sailor, two tourists), Ved in the set.
Styles mixed: animated Blender shots (moving 3D: planks swapped in a wave along the galley; old planks flying in to
rebuild a second ship as the camera cranes back; a blood-vessel glide with old cells replaced), plates with Ved and the
townspeople, whole-scene treatments (riso on the story, xray on the gut-lining line), hud chips, a stamp, the comic beat.
Facts (verified 2026-12-16):
- Plutarch, Life of Theseus 23.1: the Athenians preserved Theseus's ship down to the time of Demetrius of Phalerum,
  taking away the old planks as they decayed and putting new timber in their place; it became a standing example for
  philosophers (Wikipedia, Ship of Theseus).
- Thomas Hobbes (De Corpore): if someone kept the old planks and put them together in the same order, which ship is the
  original? (Wikipedia; Hobbes text, U. Colorado).
- Sender & Milo, Nature Medicine 2021: ~330 billion cells replaced every day (~3.8 million a second), ~90% of them blood
  cells by number; gut lining replaced every few days; blood cells live from a day to several months; by mass the body
  replaces its weight about every year and a half, not every seven years (Weizmann Institute summary).
- Red blood cells live about 120 days (standard physiology; NIH/StatPearls).
- Neocortical neurons in adults are as old as the person (carbon-14 dating, Spalding et al. Cell 2005; Bhardwaj et al.
  PNAS 2006: "not generated in adulthood at detectable levels").
Run after the assets exist: python jobs/2026-12-16-a/build_job.py
"""
import json, os, sys
sys.path.insert(0, os.getcwd())
from autopilot.stage import Stage

ID = "2026-12-16-a"
J = f"jobs/{ID}/"
A = J + "assets/"
SH = J + "shots/"
ST = {n: Stage(A + f"plate_{n}.json") for n in ("hb_wide", "hb_med", "hb_low", "hb_two")}
OUT = {"wright": {"skin": "#a8714c", "build": "round", "hair": ["#2a1d17", "short"], "hat": ["straw", "#e8c56a"],
                  "top": ["#5c8fd6", "shirt"], "bottom": ["#4a3b30", "trousers"], "shoes": "#3a2a20", "apron": "#d9c7a4"},
       "sailor": {"skin": "#e0b48c", "build": "slim", "hair": ["#5a3a22", "short"], "hat": ["cap", "#1d3f66"],
                  "top": ["#f4efe4", "tshirt"], "bottom": ["#1d3f66", "trousers"], "shoes": "#222222"},
       "tour1": {"skin": "#8d5a3b", "build": "regular", "hair": ["#1d1a18", "bun"], "hat": ["beret", "#e8453c"],
                 "top": ["#ffd25a", "dress"], "bottom": ["#3a3e48", "skirt"], "shoes": "#2b2b30", "bag": "#8a5a3c"},
       "tour2": {"skin": "#e8c09a", "build": "regular", "hair": ["#c9a45a", "short"], "hat": ["straw", "#f2d27a"],
                 "top": ["#2f9e6a", "shirt"], "bottom": ["#c9b48a", "shorts"], "shoes": "#f6efe2"}}
GUIDE = {"wear": "badge"}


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
# floor spots (metres on the pier, z = 0); checked with Stage.place (x 0.15-0.85, feet on open floor)
VW = (-0.35, -3.4)          # Ved on the wide plate
S = []
# 0. hook (moving 3D): planks swap from grey to new along the galley; the number on screen at frame 0
S.append({**P, "say": "Every day, your body replaces about three hundred thirty billion *cells*.", "caption_y": 0.8,
          "layers": [shot("a_hook.py", 4.6),
                     txt("*330 BILLION* A DAY", 0.17, 104, enter="none")]})
# 1. close-up: Ved asks the question
S.append({**P, "say": "So are you still *you*?", "transition": "auto", "sfx": "whoosh", "caption_y": 0.8, "min_dur": 1.5,
          "camera": cam(1.0, 1.1, (0.5, 0.45), (0.5, 0.42), t=1.6),
          "layers": [plate("hb_wide", blur=10, keys=[{"t": 0, "scale": 1.1}, {"t": 2.0, "scale": 1.16}]),
                     dict(close_ved([["surprised", 0], ["think", 0.8]]), x=0.5, h=1.08, look_at=0.7)]})
# 2. wide harbour: Tour-guide Ved walks in (badge); tourists and the sailor
S.append({**P, "say": "Ancient Athens argued about this with a *ship*.", "transition": "auto", "sfx": "whoosh",
          "caption_y": 0.8, "camera": cam(1.0, 1.08, (0.5, 0.55), (0.52, 0.56)),
          "layers": [plate("hb_wide"),
                     person("hb_wide", "tour1", -0.9, -1.2, [["idle", 0], ["point", 1.0]]),
                     person("hb_wide", "tour2", -0.3, -0.7, [["idle", 0], ["wave", 0.6]]),
                     person("hb_wide", "sailor", 1.05, 1.6, [["idle", 0], ["wave", 1.2]]),
                     ved("hb_wide", VW[0], VW[1], [["welcome", 0], ["point", 1.4]],
                         walk=[[0.0, -1.3, -3.6], [1.0, VW[0], VW[1]]], rig_args=GUIDE, look_at=0.75)]})
# 3. riso: the hull up close; the shipwright; Ved beside it (story)
S.append({**P, "say": "They kept hero Theseus's ship for *generations*.", "treat": "riso", "transition": "morph",
          "caption_y": 0.8, "camera": cam(1.0, 1.1, (0.5, 0.5), (0.56, 0.48)),
          "layers": [plate("hb_med"),
                     ved("hb_med", 0.9, 1.0, [["explain", 0], ["point", 1.2]], rig_args=GUIDE, look_at=0.8),
                     tag("PLUTARCH'S STORY", y=0.17, at=0.3, size=66)]})
# 4. medium: an old plank goes out, a new one comes in
S.append({**P, "say": "Each rotten plank got swapped for a *new* one,", "transition": "auto", "caption_y": 0.8,
          "camera": cam(1.04, 1.14, (0.52, 0.52), (0.58, 0.5)),
          "layers": [plate("hb_med"),
                     {"type": "image", "path": A + "old_plank.png", "x": 0.74, "y": 0.27, "w": 0.4, "at": 0.1,
                      "enter": "pop", "sfx": "thud", "sfx_gain": 0.5,
                      "keys": [{"t": 0, "x": 0.74, "y": 0.27, "rot": -8}, {"t": 1.0, "x": 0.74, "y": 0.27, "rot": -6},
                               {"t": 1.5, "x": 1.35, "y": 0.2, "rot": 40}]},
                     {"type": "image", "path": A + "new_plank.png", "x": 0.74, "y": 0.36, "w": 0.4, "at": 1.1,
                      "enter": "drop", "sfx": "pop", "sfx_gain": 0.6,
                      "keys": [{"t": 0, "rot": 6}, {"t": 2.5, "rot": -2}]}]})
# 5. low hero under the bow: no original plank left
S.append({**P, "say": "until no original plank was *left*.", "transition": "auto", "caption_y": 0.8,
          "camera": cam(1.04, 1.14, (0.5, 0.5), (0.5, 0.47)),
          "layers": [plate("hb_low"),
                     dict(close_ved([["serious", 0], ["point", 0.8]]), x=0.77, y=0.92, h=1.0, angle="low",
                          angle_amount=0.16, look_at=0.3, rig_args=GUIDE),
                     hud("original planks", "red", at=0.1, steps=[[0.1, 100], [0.6, 40], [1.1, 0]], suffix="%")]})
# 6. wide, Ved from behind looking at the ship: same ship? Hobbes's twist
S.append({**P, "say": "Same ship? Then Hobbes added a *twist*.", "transition": "auto", "caption_y": 0.8,
          "camera": cam(1.02, 1.14, (0.5, 0.52), (0.56, 0.5)),
          "layers": [plate("hb_wide"),
                     person("hb_wide", "sailor", 1.05, 1.6, [["shrug", 0]]),
                     ved("hb_wide", -0.2, -3.0, [["think", 0], ["point", 1.2]], view="back", look_at=0.7),
                     tag("THOMAS HOBBES' TWIST", y=0.17, at=0.6, size=66)]})
# 7. moving 3D: the old planks fly in and rebuild a second ship
S.append({**P, "say": "Someone keeps every old plank, and rebuilds *it*.", "transition": "auto", "sfx": "whoosh",
          "caption_y": 0.8,
          "layers": [shot("b_rebuild.py", 4.6),
                     tag("ALL OLD PLANKS", y=0.17, at=0.4, x=0.32, size=60)]})
# 8. both ships: which is the real one?
S.append({**P, "say": "Two ships. Which one's the *real* one?", "transition": "auto", "caption_y": 0.8,
          "camera": cam(1.0, 1.1, (0.5, 0.52), (0.5, 0.5)),
          "layers": [plate("hb_two"),
                     person("hb_two", "tour1", -0.8, -1.8, [["point", 0]], flip=True),
                     person("hb_two", "tour2", 0.8, -1.4, [["point", 0]]),
                     ved("hb_two", 0.0, -4.4, [["shrug", 0], ["think", 1.4]]),
                     tag("OLD PLANKS", y=0.21, at=0.2, x=0.27, size=58),
                     tag("THE KEPT SHIP", y=0.21, at=0.6, x=0.73, size=58)]})
# 9. comic beat: side-eye close-up ("while they're out partying" format)
S.append({"dur": 1.8, "captions": False, "transition": "auto",
          "layers": [plate("hb_two", blur=8, keys=[{"t": 0, "scale": 1.15}, {"t": 1.9, "scale": 1.3}]),
                     dict(close_ved([["side_eye", 0]]), acting="none")],
          "beat": {"kind": "side_eye", "at": 0.1, "dur": 1.6, "who": "ved",
                   "text": "everyone: out partying. philosophers: *the planks*", "text_y": 0.2, "sfx": "scratch"}})
# 10. moving 3D inside you: old blood cells replaced
S.append({**P, "say": "And *you're* that ship.", "transition": "auto", "sfx": "whoosh", "caption_y": 0.8, "min_dur": 1.4,
          "camera": cam(1.0, 1.12, (0.5, 0.45), (0.5, 0.42), t=1.4),
          "layers": [plate("hb_low", blur=10, keys=[{"t": 0, "scale": 1.1}, {"t": 1.8, "scale": 1.18}]),
                     dict(close_ved([["point", 0], ["explain", 0.8]]), x=0.5, h=1.1, look_at=0.5)]})
S.append({**P, "say": "Your red blood cells last about four *months*.", "transition": "auto",
          "sfx": "whoosh", "caption_y": 0.8,
          "layers": [shot("c_blood.py", 4.6),
                     hud("red blood cell lifespan", "red", at=0.8, text="~120 DAYS")]})
# 11. xray: Ved on the pier, the gut lining
S.append({**P, "say": "Your gut lining? Just a few *days*.", "treat": "xray", "transition": "morph", "caption_y": 0.8,
          "camera": cam(1.0, 1.12, (0.5, 0.5), (0.5, 0.48)),
          "layers": [plate("hb_wide"),
                     ved("hb_wide", -0.3, -4.2, [["explain", 0], ["point", 0.9]], look_at=0.3),
                     hud("gut lining replaced", "blue", at=0.3, text="EVERY FEW DAYS")]})
# 12. close-up with the brain cut-out: but the neurons
S.append({**P, "say": "But the neurons in your *cortex*?", "transition": "auto", "caption_y": 0.8,
          "camera": cam(1.02, 1.14, (0.5, 0.45), (0.5, 0.42)),
          "layers": [plate("hb_med", blur=10),
                     dict(close_ved([["think", 0], ["point", 0.6]]), x=0.72, y=0.9, h=1.04, look_at=0.25),
                     {"type": "image", "path": A + "brain.png", "x": 0.28, "y": 0.36, "w": 0.44, "at": 0.0, "enter": "pop",
                      "sfx": "pop", "sfx_gain": 0.6, "keys": [{"t": 0, "rot": -4}, {"t": 2.0, "rot": 3}]}]})
# 13. medium: as old as you
S.append({**P, "say": "As old as *you* are. Never replaced.", "transition": "auto", "caption_y": 0.8,
          "camera": cam(1.0, 1.12, (0.5, 0.5), (0.46, 0.5)),
          "layers": [plate("hb_med"),
                     ved("hb_med", 0.9, 1.0, [["serious", 0], ["crossed", 1.0]], rig_args=GUIDE, look_at=0.6),
                     {"type": "stamp", "text": "SAME AGE AS YOU", "tone": "green", "angle": -6, "size": 74, "x": 0.5,
                      "y": 0.18, "at": 0.5, "sfx": "thud"}]})
# 14. payoff: both ships, tourists, the question back to the viewer
S.append({**P, "say": "So you are both ships. Which part is *really* you?", "transition": "auto", "caption_y": 0.8,
          "min_dur": 2.8, "pad": 0.4, "camera": cam(1.1, 1.0, (0.5, 0.5), (0.5, 0.5), t=3.0),
          "layers": [plate("hb_two"),
                     person("hb_two", "tour1", -0.8, -1.8, [["shrug", 0]]),
                     person("hb_two", "tour2", 0.8, -1.4, [["shrug", 0], ["point", 1.2]]),
                     ved("hb_two", 0.0, -4.4, [["explain", 0], ["point", 1.4], ["smirk", 2.4]]),
                     txt("WHICH ONE IS *YOU?*", 0.18, 104, enter="pop", at=0.6)]})

SRC = ["https://en.wikipedia.org/wiki/Ship_of_Theseus",
       "https://www.nature.com/articles/s41591-020-01182-9",
       "https://wis-wander.weizmann.ac.il/node/11205",
       "https://pmc.ncbi.nlm.nih.gov/articles/PMC1567918",
       "https://pubmed.ncbi.nlm.nih.gov/16009139/"]
job = {"id": ID, "title": "Your body swaps 330 billion cells a day. Are you still you? 🚢",
       "description": "Every day your body replaces about 330 billion cells (Sender & Milo, Nature Medicine 2021), mostly "
                      "blood cells. Ancient Athens had the same puzzle with a ship: Plutarch tells how the Athenians kept "
                      "the hero Theseus's ship for generations, swapping each rotten plank for new timber until none of the "
                      "original wood was left. Was it still the same ship? Thomas Hobbes added a twist: if someone kept "
                      "every old plank and rebuilt the ship from them, which of the two would be the real one?\n\n"
                      "You are that ship, with a catch. Red blood cells last about four months and your gut lining is "
                      "replaced every few days; by weight you replace roughly your whole body every year and a half (not "
                      "every seven years, a popular myth). But the neurons of your cerebral cortex are as old as you are: "
                      "carbon-14 dating shows they are not replaced in adulthood (Spalding et al. 2005; Bhardwaj et al., "
                      "PNAS 2006). So part of you is the repaired ship and part of you is the original. Philosophers still "
                      "disagree on which matters for being 'you': the same stuff, or the same continuing pattern. "
                      "What do you think?\n\n"
                      "Sources: Plutarch, Life of Theseus 23.1 and Hobbes, De Corpore (via Wikipedia, Ship of Theseus); "
                      "Sender & Milo, Nature Medicine 2021 (Weizmann Institute); Bhardwaj et al., PNAS 2006; Spalding et "
                      "al., Cell 2005.",
       "tags": ["ship of theseus", "philosophy", "are you still you", "cell turnover", "your body replaces cells",
                "7 year cell myth", "neurons", "identity", "thought experiment", "explained"],
       "hashtags": ["#philosophy", "#science"],
       "instagram": {"hashtags": ["#philosophy", "#shipoftheseus", "#humanbody", "#thoughtexperiment", "#explained"]},
       "meta": {"format": "deep-question",
                "topic": "are you still you after your cells are replaced: the Ship of Theseus (Plutarch: Athenians swapped "
                         "rotten planks until none original), Hobbes's twist (rebuild from the old planks: two ships); "
                         "~330 billion cells a day (Sender & Milo 2021), red blood cells ~120 days, gut lining a few days, "
                         "body mass ~1.5 years (not 7); cortical neurons as old as you (C-14, Spalding 2005, Bhardwaj 2006); "
                         "no verdict: same stuff vs same pattern, viewer decides",
                "hook": "number-shock",
                "idea_source": "viral-shaped (a famous philosophy paradox made instantly visual with a real ship and real "
                               "cell numbers) + unique angle (Hobbes's rebuilt-ship twist turned onto the viewer: your "
                               "neurons are the original planks); ideas.md 'Are you still you after your cells are replaced?'",
                "lane": "philosophy and God", "role": "tour guide", "explain": "story (one ship, a twist, then you)",
                "role_visual": "Tour-guide Ved with a guide badge on an ancient Greek harbour pier beside a SHIP TOURS "
                               "board, showing tourists the hero's galley (planks old grey and new honey), then both "
                               "ships side by side",
                "styles": ["blender-3d", "harbour-plates", "treat:riso", "treat:xray", "hud", "stamp", "props", "comic"],
                "characters": ["ved", "extra"],
                "overrides": "Ved speaks at 1.22x (job voice speed) to meet the 2.6 words/s bar",
                "sources": SRC,
                "humour": {"trend": "the US TikTok 'while they're out partying' / 'Huss Huss Huss' format (latest wave from "
                                    "13 Nov 2026, still spreading in December), bent into a dry side-eye card: everyone "
                                    "out partying, philosophers still on the planks",
                           "beat": "side_eye", "scene": 9},
                "claims": [
                    {"claim": "the body replaces about 330 billion cells a day", "tag": "PROVEN", "source": SRC[2]},
                    {"claim": "Plutarch: Athenians replaced the ship's decayed planks with new timber", "tag": "PROVEN", "source": SRC[0]},
                    {"claim": "Hobbes's twist: a ship rebuilt from the old planks", "tag": "PROVEN", "source": SRC[0]},
                    {"claim": "red blood cells live about four months (~120 days)", "tag": "PROVEN", "source": SRC[2]},
                    {"claim": "gut lining cells are replaced every few days", "tag": "PROVEN", "source": SRC[2]},
                    {"claim": "neocortical neurons are as old as the person (not replaced in adulthood)", "tag": "PROVEN", "source": SRC[3]},
                    {"claim": "which one is 'really you' is a philosophical question with no settled answer", "tag": "THEORY", "source": SRC[0]},
                    {"claim": "the ship, planks and cells are illustrative (not to scale)", "tag": "ILLUSTRATIVE", "source": ""}]},
       "thumbnail": {"title": "STILL *YOU?*", "title_y": 0.2, "title_size": 160, "max_w": 0.95, "blur": 4,
                     "glow": "#ffd25a", "glow_x": 0.5, "glow_y": 0.5, "glow_strength": 1.1, "bg_saturation": 1.2,
                     "tint": ["#103a6a", "#ffb070"], "tint_amount": 0.18,
                     "bg": [{"type": "image", "path": A + "plate_hb_two.png", "x": 0.5, "y": 0.5, "w": 1.15, "enter": "none"}],
                     "fg": [{"type": "image", "path": A + "brain.png", "x": 0.27, "y": 0.6, "w": 0.44, "enter": "none"},
                            {"type": "character", "id": "ved", "pose": "surprised", "x": 0.7, "y": 0.95, "h": 0.95, "enter": "none",
                             "acting": "none", "talk": False, "ground": False, "allow_outside_safe": True,
                             "rig_args": GUIDE}]},
       "privacy": "public", "speaker": "ved", "voice": {"speed": 1.22}, "assets_script": J + "assets.py", "scenes": S}
json.dump(job, open(J + "job.json", "w"), indent=1, ensure_ascii=False)
print("scenes", len(S), "words", sum(len(s.get("say", "").split()) for s in S))
for i, s in enumerate(S):
    for L in s["layers"]:
        if L.get("type") == "character" and L.get("ground", True) is not False:
            print(i, L["id"], (L.get("rig_args", {}).get("outfit") or {}).get("top", [""])[0], round(L["x"], 3), round(L["y"], 3), round(L["h"], 3))
