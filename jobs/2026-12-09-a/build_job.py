"""2026-12-09-a: "America banned alcohol. New York got 32,000 secret bars" (dark-files, what-if simulation).
Lane: dark side of the real world. Ved's role: project lead running a stand-up (office set, whiteboard, badge).
Explain mode: what-if simulation (change one rule - ban alcohol - and run the world forward, step by step).
Styles: scene3d stand-up office + scene3d 1920s street + scene3d speakeasy, RS-13 Whiteboard, hud, optcard, stamp, tag, comic.
Facts (verified 2026-12-09):
- National Prohibition took effect January 17, 1920; the 21st Amendment ended it on December 5, 1933 (History.com).
- New York had as many as 32,000 speakeasies at the height of Prohibition (Mob Museum; NPR "Dry Manhattan").
- Al Capone made an estimated $60 million a year supplying illegal liquor in the late 1920s (Mob Museum).
- Consumption fell to ~30% of its pre-Prohibition level at first, then rose to ~60-70% (Miron & Zwiebel, NBER w3675, AER 1991).
- Governments lost billions in tax revenue (History.com).
Documentary view only (Bible dark-files guardrails): no how-to, calm literal title, no "cartel/drug lord" wording.
Run: python jobs/2026-12-09-a/build_job.py
"""
import json, os, sys
sys.path.insert(0, os.getcwd())
ID = "2026-12-09-a"
J = f"jobs/{ID}/"
SRC = ["https://www.history.com/this-day-in-history/december-5/prohibition-ends",
       "https://prohibition.themobmuseum.org/the-history/the-prohibition-underworld/the-speakeasies-of-the-1920s/",
       "https://www.npr.org/2007/03/16/8958672/dry-manhattan-traces-prohibitions-failure",
       "https://ideas.repec.org/p/nbr/nberwo/3675.html"]


def txt(t, y, size=100, **k):
    return {"type": "text", "text": t, "font": "display", "x": 0.5, "y": y, "size": size, "max_w": 0.88,
            "stroke": "#1a1410", "stroke_width": 7, **k}


def tag(t, y=0.2, at=0.3, x=0.08, **k):
    return {"type": "tag", "text": t, "x": x, "y": y, "at": at, "size": 60, **k}


def ved(acting, x=0.5, y=0.97, h=0.55, wear=None, **k):
    d = {"type": "character", "id": "ved", "pose": acting[0][0], "x": x, "y": y, "h": h, "enter": "none",
         "acting": acting, "allow_outside_safe": True, **k}
    if wear:
        d["rig_args"] = {"wear": wear}
    return d


def close_ved(acting, wear=None, **k):
    return ved(acting, x=0.5, y=0.8, h=1.06, ground=False, wear=wear, **k)


def office(cam, extra=None):
    """Stand-up room: pale walls, a big whiteboard with marker boxes, a table with mugs, sticky notes, a window."""
    objs = [{"shape": "plane", "w": 40, "d": 40, "color": "#9a8a78", "pos": [0, 0, 0]},
            {"shape": "box", "size": [24, 7, 0.3], "pos": [0, 3.5, 7], "color": "#e8eef2"},
            {"shape": "box", "size": [0.3, 7, 20], "pos": [-8, 3.5, 0], "color": "#dfe6ea"},
            {"shape": "box", "size": [0.3, 7, 20], "pos": [8, 3.5, 0], "color": "#dfe6ea"},
            {"shape": "box", "size": [6.0, 3.0, 0.1], "pos": [0, 2.4, 6.8], "color": "#ffffff"},      # whiteboard
            {"shape": "box", "size": [6.2, 0.12, 0.25], "pos": [0, 0.85, 6.7], "color": "#9aa4ab"},   # tray
            {"shape": "box", "size": [3.0, 1.6, 0.12], "pos": [-5.2, 3.0, 6.8], "color": "#9fd0ea"},  # window
            {"shape": "box", "size": [3.2, 0.1, 1.4], "pos": [0, 1.0, 2.5], "color": "#8a5a34"},      # table
            {"shape": "box", "size": [0.12, 1.0, 0.12], "pos": [-1.4, 0.5, 2.0], "color": "#3a2f28"},
            {"shape": "box", "size": [0.12, 1.0, 0.12], "pos": [1.4, 0.5, 3.0], "color": "#3a2f28"},
            {"shape": "cylinder", "r": 0.09, "h": 0.2, "pos": [-0.6, 1.15, 2.4], "color": "#e94e3c"},  # mug
            {"shape": "cylinder", "r": 0.09, "h": 0.2, "pos": [0.8, 1.15, 2.7], "color": "#2f6fb5"}]
    # marker boxes and arrows on the whiteboard (the plan), sticky notes beside it
    for i, c in enumerate(["#2f6fb5", "#e94e3c", "#3f9a4a", "#e9a23b"]):
        objs.append({"shape": "box", "size": [1.0, 0.6, 0.02], "pos": [-2.1 + i * 1.4, 2.6, 6.72], "color": c})
    for i in range(3):
        objs.append({"shape": "box", "size": [0.35, 0.06, 0.02], "pos": [-1.4 + i * 1.4, 2.6, 6.71], "color": "#2a2420"})
    for i, c in enumerate(["#f6e27f", "#f7a8c4", "#a8e0f7", "#f6e27f"]):
        objs.append({"shape": "box", "size": [0.4, 0.4, 0.02], "pos": [3.6 + (i % 2) * 0.5, 2.9 - (i // 2) * 0.5, 6.72],
                     "rot": [0, 0, (i - 1.5) * 5], "color": c})
    for i, (x, c) in enumerate([(-2.2, "#4a6fa5"), (2.3, "#b5533c")]):
        objs.append({"shape": "person", "pos": [x, 0, 1.4], "rot": [0, 20 if x < 0 else -20, 0], "color": c,
                     "legs": "#2a2420", "action": "idle", "phase": i * 0.4})
    return {"type": "scene3d", "enter": "none", "sky": ["#cfd9df", "#e8eef2"],
            "fog": {"color": "#e8eef2", "near": 16, "far": 40, "max": 0.3}, "light": [0.3, -0.75, 0.6], "camera": cam,
            "objects": objs + (extra or [])}


def street(cam, dusk=False, truck=False, walkers=True, extra=None):
    """A 1920s brick street: shopfronts, a closed saloon with boards over its door, lamp posts; people pass by."""
    road = "#4a4440" if not dusk else "#2a2632"
    objs = [{"shape": "plane", "w": 60, "d": 80, "color": road, "pos": [0, 0, 0]}]
    for i, (x, h, c) in enumerate([(-9, 7, "#9b4a35"), (-9, 9, "#7d5a44"), (-9, 6, "#a0603c"),
                                   (9, 8, "#8a4636"), (9, 6.5, "#6f5a4a"), (9, 10, "#9b4a35")]):
        z = -6 + (i % 3) * 9
        objs.append({"shape": "building", "pos": [x, 0, z], "w": 6, "d": 8, "h": h, "color": c, "windows": "#f6d98a"})
    # the saloon (left front) with boards nailed across its door
    objs += [{"shape": "box", "size": [0.2, 2.4, 2.0], "pos": [-5.9, 1.2, -6], "color": "#3a2618"},
             {"shape": "box", "size": [0.25, 0.25, 2.6], "pos": [-5.8, 1.6, -6], "rot": [20, 0, 0], "color": "#c9a46a"},
             {"shape": "box", "size": [0.25, 0.25, 2.6], "pos": [-5.8, 0.9, -6], "rot": [-20, 0, 0], "color": "#c9a46a"},
             {"shape": "box", "size": [0.15, 0.7, 3.2], "pos": [-5.85, 3.0, -6], "color": "#2a2420"}]
    for z in (-10, -1, 8, 17):   # lamp posts
        for x in (-5.2, 5.2):
            objs += [{"shape": "cylinder", "r": 0.07, "h": 3.6, "pos": [x, 1.8, z], "color": "#2a2420"},
                     {"shape": "sphere", "r": 0.22, "pos": [x, 3.7, z], "color": "#ffd98a" if dusk else "#f6f1e6"}]
    if walkers:
        for i, (x, c) in enumerate([(-3.5, "#4a6fa5"), (-2.6, "#7a4a6f"), (2.8, "#3f6a4a"), (3.6, "#a0603c")]):
            objs.append({"shape": "person", "pos": [x, 0, -14 + i * 3], "rot": [0, 0 if i % 2 else 180, 0],
                         "color": c, "legs": "#2a2420", "walk": 1.6, "travel": 1.1 if i % 2 else -1.1, "phase": i * 0.3})
    if truck:   # a covered delivery truck rolls down the street at dusk
        objs += [{"shape": "box", "size": [2.0, 1.8, 4.2], "pos": [1.6, 1.3, -18], "color": "#3d4a3a",
                  "move": {"to": [1.6, 1.3, 2], "dur": 3.0, "at": 0}},
                 {"shape": "box", "size": [1.9, 1.2, 1.4], "pos": [1.6, 1.0, -15.3], "color": "#2a2420",
                  "move": {"to": [1.6, 1.0, 4.7], "dur": 3.0, "at": 0}}]
    sky = ["#2c2a4a", "#e9875a"] if dusk else ["#8fc7ea", "#d9ecf5"]
    return {"type": "scene3d", "enter": "none", "sky": sky,
            "fog": {"color": sky[1], "near": 26, "far": 70, "max": 0.5}, "light": [0.3, -0.7, 0.65], "camera": cam,
            "objects": objs + (extra or [])}


def speakeasy(cam, extra=None):
    """A hidden bar: dark wood, a long counter, barrels, warm lamps, a crowd of drinkers in hats."""
    objs = [{"shape": "plane", "w": 30, "d": 30, "color": "#3a2618", "pos": [0, 0, 0]},
            {"shape": "box", "size": [20, 6, 0.3], "pos": [0, 3, 7], "color": "#5a3a24"},
            {"shape": "box", "size": [0.3, 6, 20], "pos": [-7, 3, 0], "color": "#4a3020"},
            {"shape": "box", "size": [0.3, 6, 20], "pos": [7, 3, 0], "color": "#4a3020"},
            {"shape": "box", "size": [20, 0.3, 20], "pos": [0, 6, 0], "color": "#2a1a10"},           # ceiling
            {"shape": "box", "size": [8, 1.1, 0.8], "pos": [0, 0.55, 5.0], "color": "#7a4a28"},      # counter
            {"shape": "box", "size": [8.2, 0.08, 1.0], "pos": [0, 1.12, 5.0], "color": "#b07a44"},
            {"shape": "box", "size": [7, 0.08, 0.4], "pos": [0, 2.2, 6.7], "color": "#b07a44"},      # shelf
            {"shape": "box", "size": [7, 0.08, 0.4], "pos": [0, 3.0, 6.7], "color": "#b07a44"}]
    for i in range(12):   # bottles on the shelves
        objs.append({"shape": "cylinder", "r": 0.07, "h": 0.4, "pos": [-3 + i * 0.55, 2.45 + (i % 2) * 0.8, 6.6],
                     "color": ["#3f9a4a", "#8a5a34", "#c9a46a"][i % 3]})
    for x, z in [(-5.5, 5.5), (-5.5, 4.4), (5.5, 5.5)]:   # barrels
        objs.append({"shape": "cylinder", "r": 0.5, "h": 1.1, "pos": [x, 0.55, z], "color": "#8a5a34"})
    for x in (-3, 0, 3):   # warm hanging lamps
        objs += [{"shape": "cylinder", "r": 0.02, "h": 1.4, "pos": [x, 5.3, 2.5], "color": "#2a2420"},
                 {"shape": "sphere", "r": 0.28, "pos": [x, 4.5, 2.5], "color": "#ffd98a"}]
    for i, (x, z, c, a) in enumerate([(-2.5, 3.8, "#2f3a4a", "idle"), (-1.2, 4.0, "#6a2f3a", "cheer"),
                                      (0.6, 3.9, "#3a4a2f", "idle"), (2.0, 3.8, "#4a3a2f", "wave"),
                                      (-3.4, 1.8, "#2f2f3a", "idle"), (3.2, 2.0, "#5a2f2f", "cheer")]):
        objs.append({"shape": "person", "pos": [x, 0, z], "rot": [0, 180, 0], "color": c, "legs": "#1a1410",
                     "action": a, "phase": i * 0.35})
    return {"type": "scene3d", "enter": "none", "sky": ["#1a1410", "#3a2618"],
            "fog": {"color": "#2a1a10", "near": 10, "far": 26, "max": 0.45}, "light": [0.3, -0.75, 0.6], "camera": cam,
            "objects": objs + (extra or [])}


S = []
# 0. hook at frame 0: the boarded-up saloon on a 1920s street
S.append({"say": "In 1920, America banned alcohol.", "lead": 0.1, "caption_y": 0.74,
          "caption": "In 1920, America *banned* alcohol.",
          "layers": [street({"pos": [1.5, 2.2, -15], "target": [-5.8, 1.8, -5], "fov": 52,
                             "move": {"to": [0.5, 2.0, -12.5], "dur": 2.8}}),
                     ved([["serious", 0], ["point", 0.9]], x=0.74, y=0.78, h=0.44),
                     txt("AMERICA BANS *ALCOHOL*", 0.16, 104, enter="none")]})
# 1. 32,000 secret bars
S.append({"say": "New York ended up with thirty-two thousand secret bars.",
          "caption": "New York ended up with *32,000* secret bars.", "transition": "whip", "caption_y": 0.74,
          "layers": [speakeasy({"pos": [0, 2.2, -4], "target": [0, 1.6, 5], "fov": 56,
                                "move": {"to": [0, 1.9, -1.5], "dur": 3.0}}),
                     {"type": "hud", "label": "SECRET BARS IN NEW YORK", "to": 32000, "suffix": "", "x": 0.5, "y": 0.15,
                      "at": 0.3, "count_dur": 1.1, "enter": "pop", "sfx": "click", "sfx_gain": 0.5, "tone": "gold",
                      "indian": False, "sub": "AT THE PEAK, ESTIMATE (MOB MUSEUM)"}]})
# 2. stand-up: here's the plan
S.append({"say": "Let's run the plan.", "min_dur": 1.9, "caption_y": 0.74, "transition": "zoomblur",
          "layers": [office({"pos": [-3.5, 2.2, -4.5], "target": [0, 2.0, 6], "fov": 54,
                             "move": {"to": [-2.2, 2.1, -3.2], "dur": 2.2}}),
                     ved([["welcome", 0], ["point", 0.8]], x=0.34, y=0.8, h=0.4, wear="badge"),
                     tag("WHAT-IF: CHANGE ONE RULE", y=0.16, at=0.1)]})
# 3. the whiteboard: step one
S.append({"say": "Step one: ban it. Drinking drops to about thirty percent.",
          "caption": "Step one: ban it. Drinking drops to about *30%*.", "transition": "push", "caption_y": 0.8,
          "pad": 0.2,
          "layers": [office({"pos": [0, 2.3, 2.0], "target": [0, 2.4, 6.8], "fov": 48,
                             "move": {"to": [0, 2.3, 3.0], "dur": 3.2}}),
                     {"type": "look", "look": "RS-13", "x": 0.5, "y": 0.4, "w": 0.94, "h": 0.62, "at": 0.0,
                      "props": {"title": "THE PLAN: BAN ALCOHOL", "steps": ["BAN IT", "DRINKING: ~30%", "THEN?"],
                                "key": 1, "note": "vs before the ban (NBER)", "backdrop": "dim"}}]})
# 4. thirst stays: closed saloon, walkers
S.append({"say": "But the thirst doesn't vanish.", "min_dur": 1.9, "caption": "But the thirst doesn't *vanish*.",
          "transition": "whip", "caption_y": 0.74,
          "layers": [street({"pos": [3, 2.4, -16], "target": [-2, 1.2, -4], "fov": 50, "orbit": 6})]})
# 5. someone has to supply it: the truck at dusk
S.append({"say": "Someone has to supply it.", "min_dur": 1.9, "caption": "Someone has to *supply* it.",
          "transition": "cut", "caption_y": 0.74,
          "layers": [street({"pos": [-2.5, 1.3, 6], "target": [1.6, 1.2, -8], "fov": 50,
                             "move": {"to": [-2.0, 1.5, 4], "dur": 2.2}}, dusk=True, truck=True, walkers=False)]})
# 6. gangs take the job
S.append({"say": "Gangs take the job.", "min_dur": 1.8, "caption": "*Gangs* take the job.",
          "transition": "whip", "caption_y": 0.74,
          "layers": [speakeasy({"pos": [-4.0, 2.6, -2.5], "target": [0, 1.4, 4.5], "fov": 52, "orbit": -8}),
                     {"type": "stamp", "text": "NEW SUPPLIER", "tone": "red", "angle": -6, "size": 92, "x": 0.5,
                      "y": 0.17, "at": 0.4, "sfx": "thud"}]})
# 7. Capone's $60 million
S.append({"say": "Al Capone made about sixty million dollars a year.",
          "caption": "Al Capone made about *$60 million* a year.", "transition": "cut", "caption_y": 0.74,
          "layers": [speakeasy({"pos": [1.0, 2.8, -1.5], "target": [0, 1.4, 5], "fov": 46,
                                "dolly": [1.0, 0.85]}),
                     {"type": "hud", "label": "A YEAR, FROM ILLEGAL LIQUOR", "to": 60, "prefix": "$", "suffix": "M",
                      "x": 0.5, "y": 0.15, "at": 0.2, "count_dur": 1.0, "enter": "pop", "sfx": "cash", "tone": "gold",
                      "indian": False, "sub": "ESTIMATE, LATE 1920s (MOB MUSEUM)"},
                     tag("PROVEN: ESTIMATE", y=0.29, at=0.7)]})
# 8. bars hide behind locked doors
S.append({"say": "The bars hide behind locked doors.", "min_dur": 2.0, "caption": "The bars hide behind *locked doors*.",
          "transition": "zoomblur", "caption_y": 0.74,
          "layers": [street({"pos": [1.0, 1.9, -11], "target": [-5.8, 1.4, -6], "fov": 46,
                             "move": {"to": [-1.0, 1.8, -9.0], "dur": 2.2}}, dusk=True),
                     ved([["think", 0]], x=0.78, y=0.8, h=0.42)]})
# 9. comic beat: the project lead's status update
S.append({"say": "", "dur": 0.1, "captions": False, "transition": "cut",
          "layers": [office({"pos": [0, 2.0, -1.5], "target": [0, 1.9, 6], "fov": 48,
                             "move": {"to": [0, 2.0, -2.3], "dur": 1.6}}),
                     close_ved([["deadpan", 0]], wear="badge")],
          "beat": {"kind": "deadpan", "at": 0.05, "text": "status: the ban is shipping beer", "text_y": 0.22}})
# 10. drinking climbs back
S.append({"say": "Within a decade, drinking climbed back to sixty or seventy percent.",
          "caption": "Within a decade, drinking climbed back to *60-70%*.", "transition": "whip", "caption_y": 0.74,
          "layers": [speakeasy({"pos": [3.5, 2.6, -2.5], "target": [0, 1.3, 4], "fov": 54, "orbit": 9}),
                     {"type": "hud", "label": "DRINKING VS BEFORE THE BAN", "steps": [[0.0, 30], [0.9, 65]], "suffix": "%", "indian": False,
                      "x": 0.5, "y": 0.15, "at": 0.1, "enter": "pop", "sfx": "click", "sfx_gain": 0.5, "tone": "blue",
                      "sub": "FROM ~30% TO ~60-70% (NBER)"}]})
# 11. the money went to gangs, not taxes
S.append({"say": "And the money went to gangs, not taxes.",
          "caption": "And the money went to *gangs*, not taxes.", "transition": "whip", "caption_y": 0.74,
          "layers": [street({"pos": [0, 6, -20], "target": [0, 0.5, -2], "fov": 50,
                             "move": {"to": [0, 4, -15], "dur": 2.6}}),
                     {"type": "optcard", "label": "the money", "text": "TAXES", "tone": "blue", "x": 0.28,
                      "y": 0.18, "w": 0.4, "at": 0.2, "verdict": "cross", "verdict_at": 0.8, "sfx": "pop"},
                     {"type": "optcard", "label": "the money", "text": "GANGS", "tone": "red", "x": 0.72,
                      "y": 0.18, "w": 0.4, "at": 1.0, "verdict": "tick", "verdict_at": 1.5, "sfx": "pop"}]})
# 12. 1933: cancelled
S.append({"say": "So in 1933, America cancelled the ban.", "caption": "So in 1933, America *cancelled* the ban.",
          "transition": "zoomblur", "caption_y": 0.74,
          "layers": [office({"pos": [0.5, 2.6, -3.5], "target": [0, 2.3, 6.8], "fov": 50,
                             "move": {"to": [0.3, 2.5, -2.2], "dur": 2.6}}),
                     ved([["explain", 0]], x=0.3, y=0.8, h=0.4),
                     {"type": "stamp", "text": "REPEALED 1933", "tone": "green", "angle": -6, "size": 92, "x": 0.5,
                      "y": 0.16, "at": 0.6, "sfx": "thud"}]})
# 13. payoff: ban the drink, the demand finds a new supplier (back to the boarded saloon)
S.append({"say": "Ban the drink, and the thirst just finds a new supplier.",
          "caption": "Ban the drink, and the thirst finds a *new supplier*.", "caption_y": 0.78, "transition": "whip",
          "layers": [street({"pos": [1.5, 2.2, -12.5], "target": [-5.8, 1.8, -5], "fov": 52,
                             "move": {"to": [1.5, 2.2, -15], "dur": 2.8}}),
                     close_ved([["smirk", 0], ["explain", 0.8]]),
                     tag("THE LESSON HISTORIANS DRAW", y=0.16, at=0.3)]})

KINDS = [([1.0, 1.09], [0.5, 0.5], [0.5, 0.5]), ([1.08, 1.0], [0.5, 0.5], [0.5, 0.5]),
         ([1.05, 1.05], [0.46, 0.5], [0.54, 0.5]), ([1.05, 1.05], [0.5, 0.46], [0.5, 0.54])]
for _i, _sc in enumerate(S):
    if "camera" not in _sc:
        z, f0, f1 = KINDS[_i % 4]
        z1 = z[1] + (0.04 if z[0] == z[1] else 0)
        _sc["camera"] = {"keys": [{"t": 0, "zoom": z[0], "focus": f0}, {"t": 5.0, "zoom": z1, "focus": f1}]}

DESC = ("What happens if you ban alcohol overnight? America ran that experiment from January 1920 to December 1933. "
        "Drinking did drop at first, to about 30% of its old level, then climbed back to 60-70% within a decade. "
        "Meanwhile New York ended up with as many as 32,000 speakeasies, Al Capone earned an estimated $60 million a "
        "year supplying them, and governments lost billions in tax revenue. On December 5, 1933 the 21st Amendment "
        "ended national Prohibition.\n\nSources: History.com (Prohibition ends); The Mob Museum (the speakeasies of "
        "the 1920s); NPR (Dry Manhattan); Miron & Zwiebel, Alcohol Consumption During Prohibition (NBER / AER 1991).")
job = {"id": ID, "title": "America banned alcohol. New York got 32,000 secret bars 🍸", "description": DESC,
       "tags": ["prohibition", "speakeasy", "1920s", "Al Capone", "Repeal Day", "21st Amendment", "history",
                "what if", "explained", "american history"],
       "hashtags": ["#history", "#prohibition"],
       "instagram": {"hashtags": ["#history", "#prohibition", "#speakeasy", "#1920s", "#explained"]},
       "meta": {"format": "dark-files", "topic": "what Prohibition did (1920-1933), run as a what-if: ban it -> drinking "
                "falls to ~30% -> thirst stays -> gangs supply it (Capone ~$60M a year) -> up to 32,000 New York "
                "speakeasies -> drinking back to 60-70% within a decade, money to gangs not taxes -> repealed Dec 5 1933; "
                "payoff 'ban the drink and the thirst finds a new supplier'",
                "hook": "number-shock", "idea_source": "ideas.md dark-files examples (Prohibition 1920-1933); trending "
                "(Repeal Day anniversary Dec 5, US news this week) + viral-shaped (a famous policy run like a stand-up)",
                "lane": "dark side of the real world", "role": "project lead", "explain": "what-if simulation",
                "role_visual": "Ved with a badge running a stand-up in an office with a whiteboard plan, sticky notes "
                               "and mugs (RS-13 Whiteboard for the plan)",
                "styles": ["scene3d stand-up office", "scene3d 1920s street", "scene3d speakeasy", "RS-13", "hud",
                           "optcard", "stamp", "tag", "comic"],
                "characters": ["ved"], "sources": SRC,
                "overrides": "one-off: Ved speaks at 1.22x (job voice speed) to meet the 2.6 words/s bar",
                "humour": {"trend": "timeless dry stand-up status card ('status: the ban is shipping beer'); no "
                                    "current US meme fitted naturally", "beat": "deadpan", "scene": 9},
                "claims": [{"claim": "national Prohibition began Jan 17 1920 and ended Dec 5 1933", "tag": "PROVEN",
                            "source": SRC[0]},
                           {"claim": "New York had as many as 32,000 speakeasies", "tag": "PROVEN (estimate)",
                            "source": SRC[1]},
                           {"claim": "Al Capone made an estimated $60 million a year from illegal liquor",
                            "tag": "PROVEN (estimate)", "source": SRC[1]},
                           {"claim": "consumption fell to ~30% then rose to ~60-70% of pre-Prohibition levels",
                            "tag": "PROVEN (estimate)", "source": SRC[3]},
                           {"claim": "governments lost billions in tax revenue", "tag": "PROVEN", "source": SRC[0]}]},
       "thumbnail": {"title": "32,000 *SECRET BARS*", "title_y": 0.16, "title_size": 140, "max_w": 0.95, "blur": 3,
                     "glow": "#ffd98a", "glow_x": 0.5, "glow_y": 0.6, "glow_strength": 1.0, "bg_saturation": 1.2,
                     "tint": ["#1a1410", "#b07a44"], "tint_amount": 0.3,
                     "bg": [speakeasy({"pos": [0, 2.2, -3], "target": [0, 1.6, 5], "fov": 56})],
                     "fg": [dict(ved([["surprised", 0]], x=0.5, y=0.95, h=0.95, ground=False), acting="none", talk=False)]},
       "privacy": "public", "speaker": "ved", "voice": {"speed": 1.22}, "style_override": {"scene_pad": 0.0, "scene_lead": 0.0},
       "scenes": S}
json.dump(job, open(J + "job.json", "w"), indent=1, ensure_ascii=False)
print("scenes", len(S))
