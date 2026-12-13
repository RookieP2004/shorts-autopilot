"""2026-12-13-a: "Does closing apps save battery?" (myth-bust told as a countdown of three exhibits; Judge Ved hears the
case of 'Swiping vs. your battery' in his COURT OF EVERYDAY MYTHS). Lane: tech and the internet. Built from the November
reference build jobs/2026-11-30-a (assets.py + build_job.py): two dressed Blender sets (courtroom, bedroom at night) with
wide / medium / close plates, Blender prop cut-outs (frosted app block, gavel), townspeople in the gallery and a
night-time swiper, Ved in the set.
Styles mixed: animated Blender shots (moving 3D: the swipe on the nightstand, the phone's memory hall of paused apps, an
app hauled out of storage into a hot processor, the gavel), Blender plates with Ved and townspeople, whole-scene treatments
(crt on Apple's own help page, silent film on the comic beat, watercolor on the payoff), RS-16 Transit (the cold-start
route), optcards (myth vs real drains), hud chips, stamps, the comic beat.
Facts (verified 2026-12-13):
- Apple Support "Close an app on your iPhone": "You should close an app only if it's unresponsive" (support.apple.com/109359).
- Craig Federighi (Apple SVP of software), March 2016 email: asked whether he quits apps and whether it's necessary for
  battery life: "No and no." (MacRumors, 2016-03-10).
- iOS and Android suspend background apps in memory, where they use little or no CPU; force-closing makes the next launch
  a cold start that reloads the app from storage, which takes more processor work and energy than resuming it
  (How-To Geek; TechRadar; BGR). Exceptions: an app that is frozen, or one really working in the background
  (navigation, calls, music) - covered in the description.
- The bigger drains: screen brightness, background refresh / location, weak signal and radios (TechRadar; Apple battery tips).
Run after the assets exist: python jobs/2026-12-13-a/build_job.py
"""
import json, os, sys
sys.path.insert(0, os.getcwd())
from autopilot.stage import Stage

ID = "2026-12-13-a"
J = f"jobs/{ID}/"
A = J + "assets/"
SH = J + "shots/"
ST = {n: Stage(A + f"plate_{n}.json") for n in ("court_wide", "court_bench", "court_evidence", "bed_wide", "bed_close")}
OUT = {"clerk": {"skin": "#c68a5e", "build": "regular", "hair": ["#2a2320", "short"], "hat": ["cap", "#2f5a7a"],
                 "top": ["#2f5a7a", "jacket"], "bottom": ["#3a3530", "trousers"], "shoes": "#25262b"},
       "juror": {"skin": "#e0b48c", "build": "regular", "hair": ["#5a3a22", "bun"], "hat": ["beret", "#ff5c78"],
                 "top": ["#ffd25a", "shirt"], "bottom": ["#2d2f45", "trousers"], "shoes": "#1d1d22", "bag": "#8a5a3c"},
       "swiper": {"skin": "#8a5a3c", "build": "slim", "hair": ["#1d1a18", "curly"],
                  "top": ["#5ad690", "jacket"], "bottom": ["#3a3f55", "trousers"], "shoes": "#222222"}}
ROBE = {"wear": "blazer"}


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


def tracker(done, at=0.2, y=0.22):
    return {"type": "tracker", "n": 3, "done": done, "x": 0.5, "y": y, "at": at, "size": 1.0, "enter": "pop", "sfx": "tick"}


P = dict(pad=0.14, lead=0.04)
S = []
# 0. hook (moving 3D): on the nightstand, app cards get swiped away while the battery drains
S.append({**P, "say": "Swiping your apps closed to save battery? It can drain it *faster*.", "caption_y": 0.74,
          "layers": [shot("a_hook.py", 3.6),
                     txt("SWIPING DRAINS *MORE?*", 0.12, 112, enter="none"),
                     dict(tag("ILLUSTRATIVE", y=0.26, at=0.4), size=44)]})
# 1. courtroom wide: Judge Ved (blazer) strides in past the gallery; the countdown tracker
S.append({**P, "say": "Order in court! Three exhibits, counting *down*.", "sfx": "whoosh", "caption_y": 0.8,
          "camera": cam(1.0, 1.08, (0.5, 0.5), (0.52, 0.52)),
          "layers": [plate("court_wide"),
                     person("court_wide", "clerk", -0.3, -2.0, [["idle", 0], ["point", 1.4]]),
                     ved("court_wide", 0.5, -1.2, [["welcome", 0], ["point", 1.3]],
                         walk=[[0.0, 2.0, -0.2], [1.1, 0.5, -1.2]], rig_args=ROBE),
                     person("court_wide", "juror", 1.5, -1.2, [["surprised", 0], ["idle", 1.0]]),
                     tracker([], at=0.3, y=0.14)]})
# 2. evidence table: Ved beside the giant phone (EXHIBIT A), eyes on it
S.append({**P, "say": "Exhibit three: that app wasn't even *running*.", "caption_y": 0.8,
          "camera": cam(1.0, 1.1, (0.45, 0.47), (0.42, 0.44)),
          "layers": [plate("court_evidence"),
                     ved("court_evidence", -0.3, -1.3, [["explain", 0], ["point", 1.0]], look_at=0.3),
                     txt("EXHIBIT *3*", 0.1, 100, enter="pop", at=0.1)]})
# 3. moving 3D: the memory hall, every app paused under frost
S.append({**P, "say": "Your phone paused it in memory. Almost zero *power*.", "sfx": "whoosh", "caption_y": 0.78,
          "layers": [shot("b_frozen.py", 3.4),
                     dict(hud("paused apps", "blue", at=0.5, text="~0% CPU", y=0.13), until=3.0, exit="fade")]})
# 4. bedroom wide: over Ved's shoulder (back view), the swiper on the rug swipes everything away
S.append({**P, "say": "Exhibit two: swipe it away, and next time it starts from *scratch*.", "transition": "auto",
          "sfx": "whoosh", "caption_y": 0.8, "camera": cam(1.0, 1.1, (0.5, 0.5), (0.45, 0.48)),
          "layers": [plate("bed_wide"),
                     person("bed_wide", "swiper", -0.1, 0.7, [["hold", 0], ["give", 1.2], ["happy", 2.0]]),
                     ved("bed_wide", 1.3, -0.8, [["point", 0], ["explain", 1.6]], view="back"),
                     txt("EXHIBIT *2*", 0.12, 104, enter="pop", at=0.1)]})
# 5. moving 3D: the app hauled out of STORAGE into the processor, which heats up
S.append({**P, "say": "Loading it from storage makes the processor work *harder*", "sfx": "whoosh", "caption_y": 0.78,
          "layers": [shot("c_cold.py", 3.4),
                     dict(hud("cold start", "red", at=0.4, text="MORE WORK", y=0.13), until=3.0, exit="fade")]})
# 6. RS-16 Transit: the cold-start route over the blurred bedroom
S.append({**P, "say": "than waking up a paused *app*.", "transition": "zoom", "caption_y": 0.82, "min_dur": 2.8,
          "layers": [plate("bed_wide", blur=16, keys=[{"t": 0, "scale": 1.1}, {"t": 3.0, "scale": 1.2}]),
                     {"type": "look", "look": "RS-16", "x": 0.5, "y": 0.4, "w": 0.84, "h": 0.6, "at": 0.0, "sfx_gain": 0.5,
                      "backdrop": "dim",
                      "props": {"title": "COLD START", "stops": ["STORAGE", "MEMORY", "CPU", "SCREEN"],
                                "line": "#ff5c5c", "key": 2}}]})
# 7. bench, low angle: Judge Ved as the hero, the third exhibit
S.append({**P, "say": "Exhibit one: the people who built the *phone*.", "transition": "auto", "sfx": "whoosh",
          "caption_y": 0.8, "camera": cam(1.04, 1.12, (0.5, 0.5), (0.5, 0.46)),
          "layers": [plate("court_bench"),
                     ved("court_bench", 1.4, 1.6, [["serious", 0], ["point", 1.2]], angle="low", angle_amount=0.16,
                         rig_args=ROBE, look_at=0.45),
                     txt("EXHIBIT *1*", 0.12, 104, enter="pop", at=0.1)]})
# 8. crt treatment: close-up Ved reads Apple's own help page
S.append({**P, "say": "Apple's own help page: close an app only if it's *frozen*.", "treat": "crt", "transition": "morph",
          "caption_y": 0.8, "camera": cam(1.04, 1.14, (0.5, 0.45), (0.5, 0.42)),
          "layers": [plate("court_evidence", blur=8),
                     dict(close_ved([["explain", 0], ["point", 1.2]]), x=0.62, y=0.86, h=1.0),
                     {"type": "optcard", "label": "APPLE SUPPORT", "text": "\"Close an app only\nif it's unresponsive\"",
                      "tone": "blue", "x": 0.5, "y": 0.2, "w": 0.84, "at": 0.3, "enter": "pop", "sfx": "click"}]})
# 9. courtroom wide: the jury listens, the boss's answer is coming
S.append({**P, "say": "Their software boss, asked if he does it:", "transition": "auto", "caption_y": 0.8,
          "camera": cam(1.08, 1.0, (0.5, 0.5), (0.5, 0.5)),
          "layers": [plate("court_wide"),
                     person("court_wide", "clerk", -0.3, -2.0, [["idle", 0]]),
                     person("court_wide", "juror", 1.5, -1.2, [["idle", 0], ["surprised", 1.2]]),
                     ved("court_wide", 0.5, -1.2, [["think", 0], ["explain", 1.0]], look_at=0.75),
                     tag("APPLE SOFTWARE CHIEF, 2016", y=0.14, at=0.2)]})
# 10. close-up Ved: no and no (verdict stamp)
S.append({**P, "say": "'No and *no*.'", "caption_y": 0.8, "min_dur": 1.8,
          "camera": cam(1.0, 1.12, (0.5, 0.45), (0.5, 0.42), t=1.8),
          "layers": [plate("court_bench", blur=6),
                     dict(close_ved([["deadpan", 0]]), x=0.55, h=1.08),
                     {"type": "stamp", "text": "NO AND NO", "tone": "red", "angle": -7, "size": 90, "x": 0.5,
                      "y": 0.16, "at": 0.25, "sfx": "thud"}]})
# 11. comic beat in the silent-film treatment: objection, overruled
S.append({"dur": 1.7, "captions": False, "treat": "silent", "transition": "auto",
          "layers": [plate("court_wide", blur=6, keys=[{"t": 0, "scale": 1.15}, {"t": 1.8, "scale": 1.3}]),
                     dict(close_ved([["side_eye", 0]]), acting="none")],
          "beat": {"kind": "side_eye", "at": 0.1, "dur": 1.5, "who": "ved",
                   "text": "objection: it's *satisfying*. overruled.", "text_y": 0.2, "sfx": "scratch"}})
# 12. bedroom close: the phone on the nightstand, what really drains it
S.append({**P, "say": "The real drains?", "transition": "auto", "sfx": "whoosh", "caption_y": 0.8, "min_dur": 1.6,
          "camera": cam(1.0, 1.12, (0.5, 0.55), (0.5, 0.6), t=1.6),
          "layers": [plate("bed_close"),
                     txt("THE *REAL* DRAINS", 0.16, 100, enter="pop", at=0.0)]})
# 13. bedroom wide: Ved beside the swiper; myth crossed, real drains ticked
S.append({**P, "say": "A bright screen, weak signal, *location*.", "caption_y": 0.82,
          "camera": cam(1.0, 1.08, (0.5, 0.5), (0.5, 0.52)),
          "layers": [plate("bed_wide"),
                     person("bed_wide", "swiper", -0.1, 0.7, [["surprised", 0], ["shrug", 1.4]]),
                     ved("bed_wide", 0.9, 0.0, [["explain", 0], ["point", 1.0]], look_at=0.35),
                     {"type": "optcard", "label": "MYTH", "text": "SWIPING APPS", "tone": "red", "x": 0.5, "y": 0.17,
                      "w": 0.7, "at": 0.0, "enter": "pop", "sfx": "click", "verdict": "cross", "verdict_at": 0.4,
                      "until": 1.15, "exit": "fade"},
                     {"type": "optcard", "label": "REAL", "text": "SCREEN / SIGNAL / GPS", "tone": "green", "x": 0.5,
                      "y": 0.17, "w": 0.8, "at": 1.2, "enter": "pop", "sfx": "click", "verdict": "tick", "verdict_at": 1.7}]})
# 14. moving 3D: the gavel comes down
S.append({**P, "say": "Verdict: let them *sleep*.", "sfx": "whoosh", "caption_y": 0.8, "min_dur": 2.0,
          "layers": [shot("d_gavel.py", 2.4),
                     {"type": "stamp", "text": "LET THEM SLEEP", "tone": "green", "angle": -6, "size": 84, "x": 0.5,
                      "y": 0.14, "at": 0.95, "sfx": "thud"}]})
# 15. payoff in watercolor: the gallery cheers, Ved smirks
S.append({**P, "say": "Close only the frozen *ones*.", "treat": "watercolor", "transition": "luma", "caption_y": 0.8,
          "min_dur": 2.6, "camera": cam(1.08, 1.0, (0.5, 0.5), (0.5, 0.5), t=3.0),
          "layers": [plate("court_wide"),
                     person("court_wide", "clerk", -0.3, -2.0, [["happy", 0], ["cheer", 0.8]], hops=[[0.9, 0.04, 0.4]]),
                     person("court_wide", "juror", 1.5, -1.2, [["happy", 0], ["cheer", 1.0]]),
                     ved("court_wide", 0.5, -1.2, [["crossed", 0], ["smirk", 1.0]]),
                     tracker([0.0, 0.0, 0.0], at=0.0, y=0.14)]})

SRC = ["https://support.apple.com/109359",
       "https://www.macrumors.com/2016/03/10/force-quitting-apps-doesnt-help-battery/",
       "https://www.howtogeek.com/771413/stop-closing-apps-on-your-android-phone",
       "https://www.techradar.com/phones/does-swiping-away-apps-actually-save-your-phones-battery-life-the-answer-isnt-what-you-think",
       "https://bgr.com/1951943/why-closing-apps-android-phone-hurts-battery"]
job = {"id": ID, "title": "Swiping apps closed can drain your battery 🔋",
       "description": "Swiping away every app to save battery? On modern iPhones and Android phones, it usually does the "
                      "opposite. An app you left in the background isn't running: the phone pauses it in memory, where it "
                      "uses almost no power. Swipe it away and the next launch is a 'cold start': the app is loaded from "
                      "storage and set up again, which makes the processor work harder than waking a paused app. Apple's "
                      "own support page says to close an app only if it's unresponsive, and in 2016 Apple's software chief "
                      "Craig Federighi answered a customer asking whether he quits apps for battery life: 'No and no.' "
                      "What really drains a battery: screen brightness, a weak signal, location and background refresh. "
                      "Exceptions: close an app that's frozen or misbehaving; apps that really work in the background "
                      "(navigation, calls, music) are a different case.\n\n"
                      "Sources: Apple Support (Close an app on your iPhone); MacRumors (2016); How-To Geek; TechRadar; BGR.",
       "tags": ["closing apps battery", "does closing apps save battery", "force quit apps", "iphone battery tips",
                "android battery", "battery myth", "phone battery", "tech myths", "science", "explained"],
       "hashtags": ["#tech", "#iphone"],
       "instagram": {"hashtags": ["#tech", "#iphonetips", "#batterylife", "#techmyths", "#explained"]},
       "meta": {"format": "myth-bust",
                "topic": "does closing apps save battery: background apps are paused in memory (almost no power); "
                         "swiping them away forces a cold start from storage (more processor work); Apple Support: close an "
                         "app only if it's unresponsive; Federighi 2016 'No and no'; real drains: screen, weak signal, "
                         "location; verdict: let them sleep, close only frozen apps",
                "hook": "contradiction",
                "idea_source": "viral-shaped (a habit almost everyone has, flipped in 30 s) + trending-adjacent (holiday "
                               "travel season, battery anxiety) + the review's 'a thing you own secretly does X' experiment; "
                               "lane tech and the internet (ideas.md runner-up 2026-11-29)",
                "lane": "tech and the internet", "role": "judge", "explain": "countdown list",
                "role_visual": "Judge Ved in a blazer in his own COURT OF EVERYDAY MYTHS: raised wooden bench with a gavel "
                               "and an ORDER plaque, the court seal, jury box, gallery pews, an evidence table with a giant "
                               "phone tagged EXHIBIT A; exhibits counted down 3-2-1 and a gavel verdict",
                "styles": ["blender-3d", "court-plates", "bedroom-plates", "phone-interior", "treat:crt", "treat:silent",
                           "treat:watercolor", "RS-16", "optcard", "hud", "stamp", "tracker", "comic"],
                "characters": ["ved", "extra"],
                "overrides": "one-off: Ved speaks at 1.22x (job voice speed) to meet the 2.6 words/s bar",
                "sources": SRC,
                "humour": {"trend": "courtroom 'objection / overruled' card in a silent-film frame (timeless dry card; this "
                                    "week's rising US formats didn't fit a battery myth without forcing; 'me ...' captions "
                                    "rested per the 12-13 review)",
                           "beat": "side_eye", "scene": 11},
                "claims": [
                    {"claim": "Apple: close an app only if it's unresponsive", "tag": "PROVEN", "source": SRC[0]},
                    {"claim": "Federighi (2016) on quitting apps for battery: 'No and no'", "tag": "PROVEN", "source": SRC[1]},
                    {"claim": "background apps are suspended in memory and use little or no power", "tag": "PROVEN", "source": SRC[3]},
                    {"claim": "relaunching a closed app (cold start) takes more processor work than resuming it", "tag": "PROVEN", "source": SRC[2]},
                    {"claim": "screen brightness, signal and location are bigger drains", "tag": "PROVEN", "source": SRC[3]},
                    {"claim": "memory hall, storage and battery shots are illustrative", "tag": "ILLUSTRATIVE", "source": ""}]},
       "thumbnail": {"title": "STOP *SWIPING*", "title_y": 0.2, "title_size": 150, "max_w": 0.95, "blur": 4,
                     "glow": "#ffd25a", "glow_x": 0.5, "glow_y": 0.5, "glow_strength": 1.1, "bg_saturation": 1.2,
                     "tint": ["#1c2f63", "#ff8a3c"], "tint_amount": 0.18,
                     "bg": [{"type": "image", "path": A + "plate_court_wide.png", "x": 0.5, "y": 0.5, "w": 1.15, "enter": "none"}],
                     "fg": [{"type": "image", "path": A + "appblock.png", "x": 0.27, "y": 0.6, "w": 0.4, "enter": "none"},
                            {"type": "character", "id": "ved", "pose": "surprised", "x": 0.7, "y": 0.95, "h": 0.95, "enter": "none",
                             "acting": "none", "talk": False, "ground": False, "allow_outside_safe": True,
                             "rig_args": ROBE}]},
       "privacy": "public", "speaker": "ved", "voice": {"speed": 1.22}, "assets_script": J + "assets.py", "scenes": S}
json.dump(job, open(J + "job.json", "w"), indent=1, ensure_ascii=False)
print("scenes", len(S))
for i, s in enumerate(S):
    for L in s["layers"]:
        if L.get("type") == "character" and L.get("ground", True) is not False:
            print(i, L["id"], (L.get("rig_args", {}).get("outfit") or {}).get("top", [""])[0], L["x"], L["y"], L["h"])
