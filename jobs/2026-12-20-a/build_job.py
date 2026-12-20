"""2026-12-20-a: "Titanic could float with 4 rooms flooded. It got 6." (big-question, number-shock; shipbuilder Ved).
Lane: engineering and megaprojects. Explain mode: debate (two shipyard workers argue, Ved settles it with the evidence and
an ice cube tray). Calendar tie-in: the film "Titanic" opened in US theatres on 19 Dec 1997 (29 years this week).
Built from the November reference builds jobs/2026-11-28-b and 2026-11-30-a (assets.py + build_job.py): dressed Blender
sets (the shipyard design hall with a glass test tank and a cutaway four-funnel liner model: wide / desk / tank / low /
cut plates; the shipyard canteen kitchen: wide / close), Blender cut-outs (lifeboat, ice tray), townspeople (a foreman,
a riveter), Ved in the sets.
Styles mixed: animated Blender shots (moving 3D: an iceberg slides past the bow and six compartments flood; the camera
glides along wall tops just above the waterline; an ice cube tray fills cell by cell; the bow dips and water spills over
wall after wall), plates with Ved and townspeople, whole-scene treatments (blueprint on "sixteen rooms", newsreel on
"two hours forty"), RS-04 Flipboard (2:40), hud chips, a stamp, the comic beat. All art is our own.
Facts (verified 2026-12-20):
- 16 watertight compartments; she could stay afloat with the forward four flooded (any three, or the first four); the
  iceberg opened six to the sea (Live Science "Titanic facts"; Titanic Wiki "Watertight Bulkheads"; British inquiry).
- The bulkheads rose only a few feet above the waterline (most to E deck), so when one compartment filled, water spilled
  over the top into the next, like an ice cube tray (Wikipedia "Changes in safety practices after the sinking of the
  Titanic"; Titanic Wiki).
- She sank about 2 h 40 min after the strike (11:40 pm 14 Apr 1912 -> 2:20 am 15 Apr) (Live Science).
- After the sinking, White Star refitted the sister ships Olympic and Britannic: bulkheads raised (to B deck) and an
  inner skin = a double hull (Wikipedia safety changes; Titanic Wiki).
- SOLAS, signed in London on 20 Jan 1914, made enough lifeboat places for everyone aboard an international rule
  (Wikipedia safety changes; Mental Floss).
Run after the assets exist: python jobs/2026-12-20-a/build_job.py
"""
import json, os, sys
sys.path.insert(0, os.getcwd())
from autopilot.stage import Stage

ID = "2026-12-20-a"
J = f"jobs/{ID}/"
A = J + "assets/"
SH = J + "shots/"
PL = ("hall_wide", "hall_desk", "hall_tank", "hall_low", "hall_cut", "can_wide", "can_close")
ST = {n: Stage(A + f"plate_{n}.json") for n in PL if os.path.exists(A + f"plate_{n}.json")}
OUT = {"foreman": {"skin": "#c68a5e", "build": "round", "hair": ["#2a1d17", "short"], "hat": ["cap", "#f2b62a"],
                   "top": ["#e07a2a", "vest"], "bottom": ["#34383f", "trousers"], "shoes": "#2b2b30", "belt": "#1d1d22"},
       "riveter": {"skin": "#e3b48e", "build": "slim", "hair": ["#7a3b1e", "bun"], "hat": ["headscarf", "#c0392b"],
                   "top": ["#2f5a7a", "shirt"], "bottom": ["#3a4a5a", "trousers"], "shoes": "#3a2a20", "apron": "#c9b48e"}}
HAT = {"wear": "hardhat"}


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
# 0. hook (moving 3D): the iceberg slides past the bow; six compartments flood one after another
S.append({**P, "say": "Titanic could float with four rooms flooded. The iceberg opened *six*.", "caption_y": 0.8,
          "layers": [shot("a_hook.py", 4.6),
                     txt("SAFE WITH *4*", 0.17, 116, enter="none"),
                     hud("the iceberg opened", "red", at=2.3, y=0.28, text="6 ROOMS")]})
# 1. hall wide: shipbuilder Ved walks in (hardhat); the foreman and the riveter at the tank
S.append({**P, "say": "So what really sank her? My crew can't *agree*.", "transition": "auto", "sfx": "whoosh",
          "caption_y": 0.8, "camera": cam(1.0, 1.13, (0.5, 0.56), (0.5, 0.55), t=1.8),
          "layers": [plate("hall_wide"),
                     person("hall_wide", "foreman", -0.6, -1.0, [["explain", 0], ["point", 1.0]]),
                     person("hall_wide", "riveter", 0.7, -1.2, [["idle", 0], ["shrug", 1.2]]),
                     ved("hall_wide", 0.1, -1.8, [["welcome", 0], ["explain", 1.2]],
                         walk=[[0.0, 1.1, -2.0], [1.1, 0.1, -1.8]], look_at=0.3, rig_args=HAT)]})
# 2. desk medium: the foreman makes his case
S.append({**P, "say": "One says: build more *walls*.", "transition": "auto", "caption_y": 0.8,
          "camera": cam(1.0, 1.13, (0.45, 0.55), (0.42, 0.53), t=1.4),
          "layers": [plate("hall_desk"),
                     person("hall_desk", "foreman", -1.6, -0.6, [["point", 0], ["explain", 0.8]]),
                     hud("the foreman", "blue", at=0.2, y=0.21, text="MORE WALLS")]})
# 3. desk medium: the riveter disagrees
S.append({**P, "say": "The other: walls don't *work*.", "transition": "auto", "caption_y": 0.8,
          "camera": cam(1.0, 1.13, (0.58, 0.55), (0.6, 0.53), t=1.4),
          "layers": [plate("hall_desk"),
                     person("hall_desk", "foreman", -1.6, -0.6, [["idle", 0], ["shrug", 0.9]]),
                     person("hall_desk", "riveter", -2.1, -1.0, [["explain", 0], ["shrug", 0.7]]),
                     hud("the riveter", "red", at=0.2, y=0.21, text="WALLS FAIL")]})
# 4. blueprint close-up: Ved settles it
S.append({**P, "say": "Both miss it. She had *sixteen* walled rooms.", "treat": "blueprint", "transition": "morph",
          "sfx": "whoosh", "caption_y": 0.8, "camera": cam(1.0, 1.13, (0.5, 0.45), (0.5, 0.42), t=1.6),
          "layers": [plate("hall_tank", blur=8, keys=[{"t": 0, "scale": 1.1}, {"t": 2.6, "scale": 1.17}]),
                     dict(close_ved([["explain", 0], ["point", 1.0]]), x=0.5, h=1.08, look_at=0.7),
                     hud("watertight compartments", "blue", at=0.6, y=0.21, text="16")]})
# 5. moving 3D: the wall tops, just above the waterline
S.append({**P, "say": "But the walls stopped just above the *waterline*.", "transition": "morph", "sfx": "whoosh",
          "caption_y": 0.82,
          "layers": [shot("d_walls.py", 4.6), hud("open on top", "red", at=0.6, y=0.2, text="SHORT WALLS")]})
# 6. canteen wide: Ved picks up the analogy; the crew at the counter
S.append({**P, "say": "Picture an ice cube *tray*.", "transition": "auto", "sfx": "whoosh", "caption_y": 0.8,
          "min_dur": 1.4, "camera": cam(1.0, 1.13, (0.5, 0.55), (0.5, 0.53), t=1.4),
          "layers": [plate("can_wide"),
                     person("can_wide", "riveter", -0.6, -1.0, [["idle", 0], ["surprised", 0.6]]),
                     ved("can_wide", 0.5, -1.4, [["point", 0], ["explain", 0.8]], look_at=0.45),
                     {"type": "image", "path": A + "tray.png", "x": 0.46, "y": 0.5, "w": 0.24, "at": 0.25,
                      "enter": "pop", "sfx": "pop", "sfx_gain": 0.6, "keys": [{"t": 0, "rot": -4}, {"t": 2.0, "rot": 3}]}]})
# 7. moving 3D: the tray fills cell by cell
S.append({**P, "say": "Fill one end, and each cell spills into the *next*.", "transition": "auto", "sfx": "whoosh",
          "caption_y": 0.82, "layers": [shot("c_tray.py", 4.6)]})
# 8. comic beat: side-eye close-up in the canteen
S.append({"dur": 1.7, "captions": False, "transition": "auto",
          "layers": [plate("can_close", blur=9, keys=[{"t": 0, "scale": 1.12}, {"t": 1.8, "scale": 1.25}]),
                     dict(close_ved([["side_eye", 0]]), acting="none")],
          "beat": {"kind": "side_eye", "at": 0.1, "dur": 1.5, "who": "ved",
                   "text": "ice tray: *unpaid naval engineer*", "text_y": 0.2, "sfx": "scratch"}})
# 9. moving 3D: the bow dips and water spills over wall after wall
S.append({**P, "say": "As the bow dipped, room after room *filled*.", "transition": "auto", "sfx": "whoosh",
          "caption_y": 0.82, "layers": [shot("b_spill.py", 4.6)]})
# 10. newsreel low angle: two hours forty (RS-04 flipboard), Ved serious
S.append({**P, "say": "Two hours, forty minutes. *Gone*.", "treat": "newsreel", "transition": "morph", "sfx": "whoosh",
          "caption_y": 0.8, "pad": 0.55, "camera": cam(1.0, 1.13, (0.5, 0.52), (0.5, 0.5), t=1.6),
          "layers": [plate("hall_low"),
                     {"type": "character", "id": "ved", "pose": "serious", "x": 0.7, "y": 0.8, "h": 0.4, "enter": "none",
                      "acting": [["serious", 0]], "calm": 0.7, "look_at": 0.3, "allow_outside_safe": True},
                     {"type": "look", "look": "RS-04", "x": 0.5, "y": 0.25, "w": 0.8, "h": 0.2, "at": 0.0,
                      "props": {"text": "2:40", "label": "HOURS : MINUTES", "tone": "red", "backdrop": "dim"}}]})
# 11. back view at the tank: the fix on her sister ship
S.append({**P, "say": "The fix? Her sister ship got taller walls and a second *hull*.", "transition": "morph",
          "sfx": "whoosh", "caption_y": 0.8, "camera": cam(1.0, 1.12, (0.5, 0.55), (0.52, 0.52)),
          "layers": [plate("hall_tank"),
                     ved("hall_tank", -0.1, 0.1, [["point", 0], ["explain", 1.2]], view="back", look_at=0.6),
                     hud("sister ship: + a second hull", "green", at=0.5, y=0.21, text="TALL WALLS")]})
# 12. low hero: lifeboats for everyone
S.append({**P, "say": "And by 1914: lifeboats for *everyone*.", "transition": "auto", "sfx": "whoosh",
          "caption_y": 0.8, "camera": cam(1.04, 1.17, (0.5, 0.5), (0.5, 0.47), t=1.4),
          "layers": [plate("hall_low"),
                     dict(close_ved([["explain", 0], ["point", 0.6]]), x=0.4, y=0.94, h=1.0, angle="low",
                          angle_amount=0.15, look_at=0.75),
                     {"type": "image", "path": A + "lifeboat.png", "x": 0.76, "y": 0.36, "w": 0.34, "at": 0.3,
                      "enter": "slide_left", "sfx": "whoosh", "sfx_gain": 0.5,
                      "keys": [{"t": 0, "rot": -5}, {"t": 2.4, "rot": 2}]},
                     {"type": "stamp", "text": "SEATS FOR ALL", "tone": "green", "angle": -6, "size": 80, "x": 0.5,
                      "y": 0.2, "at": 0.9, "sfx": "thud"}]})
# 13. payoff, wide: the crew agrees
S.append({**P, "say": "Walls don't save ships. *Tall* walls do.", "transition": "auto", "caption_y": 0.8,
          "min_dur": 2.4, "pad": 0.35, "camera": cam(1.0, 1.13, (0.5, 0.55), (0.5, 0.55), t=1.4),
          "layers": [plate("hall_wide"),
                     person("hall_wide", "foreman", -0.6, -1.0, [["idle", 0], ["happy", 0.7]], hops=[[0.9, 0.05]]),
                     person("hall_wide", "riveter", 0.7, -1.2, [["idle", 0], ["cheer", 0.8]]),
                     ved("hall_wide", 0.1, -1.8, [["explain", 0], ["smirk", 1.4]], look_at=0.5, rig_args=HAT)]})

SRC = ["https://www.livescience.com/38102-titanic-facts.html",
       "https://titanic.fandom.com/wiki/Watertight_Bulkheads",
       "https://en.wikipedia.org/wiki/Changes_in_safety_practices_after_the_sinking_of_the_Titanic",
       "https://www.mentalfloss.com/history/titanic/how-titanic-changed-maritime-safety"]
job = {"id": ID, "title": "Titanic could float with 4 rooms flooded. It got 6 🧊",
       "description": "Titanic had 16 watertight compartments and could stay afloat with the first four flooded. The "
                      "iceberg opened six. The real flaw: the walls between the compartments stopped only a few feet "
                      "above the waterline, with no tops. As the bow dipped, each compartment filled and spilled over "
                      "into the next, like an ice cube tray. She sank about 2 hours 40 minutes after the collision. "
                      "Afterwards her sister ships were rebuilt with taller walls and a second inner hull, and the 1914 "
                      "SOLAS treaty made lifeboat places for everyone aboard an international rule.\n\n"
                      "Sources: Live Science, 'Titanic: The true story behind the unsinkable ship'; Titanic Wiki, "
                      "'Watertight Bulkheads'; Wikipedia, 'Changes in safety practices after the sinking of the Titanic'; "
                      "Mental Floss, 'How Titanic changed maritime safety'.\n"
                      "All art is our own original illustration; the ship model is a generic four-funnel liner.",
       "tags": ["titanic", "why did the titanic sink", "titanic engineering", "watertight compartments", "bulkheads",
                "ice cube tray", "ship design", "engineering explained", "history", "explained"],
       "hashtags": ["#titanic", "#engineering"],
       "instagram": {"hashtags": ["#history", "#titanic", "#engineering", "#shipwreck", "#explained"]},
       "meta": {"format": "big-question",
                "topic": "why Titanic sank: 16 watertight compartments, could float with the first 4 flooded, the "
                         "iceberg opened 6; the walls stopped a few feet above the waterline with open tops, so as the bow "
                         "dipped each compartment spilled into the next (ice cube tray); sank in ~2 h 40 min; the fix: "
                         "sister ships got taller walls and a double hull, SOLAS 1914 lifeboats for everyone; payoff "
                         "'walls don't save ships, tall walls do'",
                "hook": "number-shock",
                "idea_source": "viral-shaped (a famous disaster made simple with one ice cube tray) + trending tie-in "
                               "(the film's US release anniversary, 19 Dec 1997) + unique angle (the wall height, not "
                               "the iceberg); lane engineering and megaprojects (ideas.md 'unsinkable ship')",
                "lane": "engineering and megaprojects", "role": "shipbuilder",
                "explain": "debate (two shipyard workers argue, Ved settles it with the evidence and an ice tray)",
                "role_visual": "Shipbuilder Ved (a hardhat in two scenes) in his shipyard design hall: a glass test tank "
                               "with a cutaway liner model, a drafting table with ship plans, a liner poster, lifebuoys, a "
                               "ship's wheel, a hardhat shelf; his foreman and riveter; the shipyard canteen",
                "styles": ["blender-3d", "hall-plates", "canteen-plates", "treat:blueprint", "treat:newsreel", "RS-04",
                           "hud", "stamp", "props", "comic"],
                "characters": ["ved", "extra"],
                "overrides": "Ved speaks at 1.22x (job voice speed) to meet the 2.6 words/s bar",
                "sources": SRC,
                "humour": {"trend": "timeless dry card 'ice tray: unpaid naval engineer' (this week's rising US formats, "
                                    "e.g. 'huss huss huss', Jupiter Incident 2011, didn't fit cleanly; no joke about the "
                                    "loss of life)", "beat": "side_eye", "scene": 8},
                "claims": [
                    {"claim": "16 watertight compartments; afloat with the first four flooded; the iceberg opened six", "tag": "PROVEN", "source": SRC[0]},
                    {"claim": "the bulkheads rose only a few feet above the waterline; water spilled over the tops", "tag": "PROVEN", "source": SRC[2]},
                    {"claim": "she sank about 2 h 40 min after the strike", "tag": "PROVEN", "source": SRC[0]},
                    {"claim": "Olympic and Britannic got raised bulkheads and a double hull", "tag": "PROVEN", "source": SRC[1]},
                    {"claim": "SOLAS 1914 made lifeboats for all an international standard", "tag": "PROVEN", "source": SRC[3]},
                    {"claim": "the tank model and tray shots are illustrations", "tag": "ILLUSTRATIVE", "source": ""}]},
       "thumbnail": {"title": "*6* OF 16", "title_y": 0.2, "title_size": 170, "max_w": 0.95, "blur": 4,
                     "glow": "#bfe0ff", "glow_x": 0.5, "glow_y": 0.55, "glow_strength": 1.0, "bg_saturation": 1.2,
                     "tint": ["#1c3f73", "#ffb070"], "tint_amount": 0.18,
                     "bg": [{"type": "image", "path": A + "plate_hall_tank.png", "x": 0.5, "y": 0.5, "w": 1.15, "enter": "none"}],
                     "fg": [{"type": "character", "id": "ved", "pose": "surprised", "x": 0.66, "y": 0.95, "h": 0.95, "enter": "none",
                             "acting": "none", "talk": False, "ground": False, "allow_outside_safe": True, "rig_args": HAT},
                            {"type": "image", "path": A + "tray.png", "x": 0.3, "y": 0.62, "w": 0.42, "enter": "none"}]},
       "privacy": "public", "speaker": "ved", "voice": {"speed": 1.22}, "assets_script": J + "assets.py", "scenes": S}
json.dump(job, open(J + "job.json", "w"), indent=1, ensure_ascii=False)
print("scenes", len(S), "words", sum(len(s.get("say", "").split()) for s in S))
for i, s in enumerate(S):
    for L in s["layers"]:
        if L.get("type") == "character" and L.get("ground", True) is not False:
            print(i, L["id"], (L.get("rig_args", {}).get("outfit") or {}).get("top", [""])[0], round(L["x"], 3), round(L["y"], 3), round(L["h"], 3))
