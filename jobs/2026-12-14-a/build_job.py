"""2026-12-14-a: "Your color printer may be signing every page" (big-question told as a case; Detective Ved works the case
of a fake twenty: the copy shop is ruled out because copiers refuse money, the colour laser printer gives itself away
with hidden yellow dots). Lane: dark side of the real world (counterfeiting), documentary view, no how-to.
Built from the November reference build jobs/2026-11-29-a (assets.py + build_job.py): two dressed Blender sets (Ved's
office, the QUICK COPY shop) with wide / medium / close plates, Blender prop cut-outs (play-money bill, magnifier,
printer), townspeople (the shop owner who got the fake bill, a copy-shop clerk and a customer), Ved in the set.
Styles mixed: animated Blender shots (moving 3D: page out of the printer with the dots lighting up, the copier scan with
the ring pattern and CANNOT COPY, the magnifier over the page), plates with Ved and townspeople, whole-scene
treatments (blueprint on the ring pattern, halftone on the twist, newsreel on 2005, silent film on the comic beat),
RS-12 Terminal (the decoded dots), hud chips, stamps, the comic beat.
Facts (verified 2026-12-14):
- Many banknotes (US $5, $10, $20, $50, $100; euro; pound) carry the EURion constellation, a pattern of five small
  circles; on US notes it is hidden in the little yellow 20s etc. (Duke steganography collection; Kuhn, Cambridge).
- "Most photocopiers will detect this EURion pattern and stop printing" (ScienceABC; Kuhn 2002 named it).
- EFF (Oct 2005) decoded the tiny yellow dots some colour laser printers put on every page: under 1 mm, need blue light
  or magnification to see, encode the printer's serial number and the date and time of printing; the US Secret Service
  confirmed it is part of a deal with some manufacturers, meant to catch counterfeiters (EFF press release 2005-10-16).
Run after the assets exist: python jobs/2026-12-14-a/build_job.py
"""
import json, os, sys
sys.path.insert(0, os.getcwd())
from autopilot.stage import Stage

ID = "2026-12-14-a"
J = f"jobs/{ID}/"
A = J + "assets/"
SH = J + "shots/"
ST = {n: Stage(A + f"plate_{n}.json") for n in ("office_wide", "office_desk", "office_low", "shop_wide", "shop_copier")}
OUT = {"owner": {"skin": "#e0b48c", "build": "regular", "hair": ["#5a3a22", "bun"], "hat": ["straw", "#f2d27a"],
                 "top": ["#e0702e", "apron"], "bottom": ["#2f5a7a", "trousers"], "shoes": "#3a3530", "bag": "#8a5a3c"},
       "clerk": {"skin": "#8d5a3b", "build": "slim", "hair": ["#1d1a18", "short"], "hat": ["cap", "#ff8a3c"],
                 "top": ["#2f5a7a", "shirt"], "bottom": ["#3a3530", "trousers"], "shoes": "#25262b"},
       "customer": {"skin": "#c68a5e", "build": "regular", "hair": ["#2a2320", "curly"],
                    "top": ["#5ad690", "jacket"], "bottom": ["#3a3f55", "trousers"], "shoes": "#222222"}}
COAT = {"wear": "jacket"}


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


def tag(t, y=0.21, at=0.2, x=0.5, size=56):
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


def prop(name, x, y, w, at, **k):
    return {"type": "image", "path": A + f"{name}.png", "x": x, "y": y, "w": w, "at": at, "enter": "none",
            "keys": [{"t": 0, "y": y - 0.35, "rot": -12}, {"t": 0.45, "y": y, "rot": 0, "ease": "bounce"}], "sfx": "thud",
            "sfx_gain": 0.6, **k}


P = dict(pad=0.14, lead=0.04)
S = []
# 0. hook (moving 3D): a page slides out of the colour laser printer, a blue light, the yellow dot grid lights up
S.append({**P, "say": "Your color printer may be secretly signing every page you *print*.", "caption_y": 0.74,
          "layers": [shot("a_hook.py", 3.8),
                     txt("YOUR PRINTER *SIGNS* PAGES", 0.17, 96, enter="none"),
                     tag("DOTS ENLARGED", y=0.28, at=1.4, size=62)]})
# 1. office wide: Detective Ved (jacket) walks in; the shop owner holds out the fake bill
S.append({**P, "say": "Detective Ved here. The case: a fake *twenty*.", "sfx": "whoosh", "caption_y": 0.8,
          "camera": cam(1.0, 1.08, (0.5, 0.5), (0.5, 0.52)),
          "layers": [plate("office_wide"),
                     person("office_wide", "owner", 0.75, -0.9, [["hold", 0], ["give", 1.0]]),
                     ved("office_wide", -0.1, -1.0, [["welcome", 0], ["point", 1.4]],
                         walk=[[0.0, -1.7, -1.3], [1.0, -0.1, -1.0]], rig_args=COAT, look_at=0.7),
                     txt("CASE: FAKE *$20*", 0.16, 104, enter="pop", at=0.1)]})
# 2. copy shop wide: a customer at the copier, the clerk at the counter
S.append({**P, "say": "Suspect one: the print *shop*.", "transition": "auto", "sfx": "whoosh", "caption_y": 0.8,
          "camera": cam(1.0, 1.1, (0.5, 0.5), (0.45, 0.5)),
          "layers": [plate("shop_wide"),
                     person("shop_wide", "customer", -0.6, -1.0, [["idle", 0], ["point", 0.8]]),
                     person("shop_wide", "clerk", 1.1, -0.8, [["idle", 0], ["shrug", 1.0]]),
                     txt("SUSPECT *1*", 0.16, 110, enter="pop", at=0.1)]})
# 3. moving 3D: the scan, the ring pattern lights up, CANNOT COPY
S.append({**P, "say": "But most copy machines refuse to copy money at *all*.", "sfx": "whoosh", "caption_y": 0.8,
          "layers": [shot("b_copier.py", 3.8),
                     tag("PLAY MONEY · ILLUSTRATIVE", y=0.15, at=0.2, size=60)]})
# 4. copier medium: over Ved's shoulder (back view) at the copier, the bill drops in
S.append({**P, "say": "Tiny yellow twenties on it hide *five* circles.", "caption_y": 0.8,
          "camera": cam(1.0, 1.1, (0.5, 0.5), (0.45, 0.48)),
          "layers": [plate("shop_copier"),
                     ved("shop_copier", -1.6, 1.6, [["think", 0], ["point", 1.0]], view="back", look_at=0.75),
                     prop("bill", 0.62, 0.3, 0.54, 0.3),
                     txt("*5* HIDDEN CIRCLES", 0.16, 96, enter="pop", at=0.6)]})
# 5. blueprint treatment: close-up Ved, the bill big, the pattern as a drawing
S.append({**P, "say": "The machine spots that pattern, and it *stops*.", "treat": "blueprint", "transition": "morph",
          "caption_y": 0.8, "camera": cam(1.02, 1.14, (0.5, 0.45), (0.5, 0.42)),
          "layers": [plate("shop_copier", blur=8),
                     dict(close_ved([["explain", 0], ["point", 1.0]]), x=0.66, y=0.88, h=1.0, look_at=0.3),
                     {"type": "image", "path": A + "bill.png", "x": 0.42, "y": 0.27, "w": 0.78, "at": 0.0, "enter": "pop",
                      "sfx": "click", "sfx_gain": 0.5},
                     {"type": "stamp", "text": "CANNOT COPY", "tone": "red", "angle": -7, "size": 78, "x": 0.5, "y": 0.28,
                      "at": 0.7, "sfx": "thud"}]})
# 6. office low: Detective Ved as the hero, eyes on the laser printer
S.append({**P, "say": "So the faker used a color laser *printer*.", "transition": "morph", "sfx": "whoosh",
          "caption_y": 0.8, "camera": cam(1.04, 1.12, (0.5, 0.5), (0.48, 0.47)),
          "layers": [plate("office_low"),
                     ved("office_low", 0.9, 0.2, [["serious", 0], ["point", 1.1]], angle="low", angle_amount=0.16,
                         rig_args=COAT, look_at=0.25),
                     txt("SUSPECT *2*", 0.17, 110, enter="pop", at=0.1)]})
# 7. halftone close-up: the twist
S.append({**P, "say": "Big *mistake*.", "treat": "halftone", "transition": "auto", "caption_y": 0.8, "min_dur": 1.4,
          "camera": cam(1.0, 1.16, (0.5, 0.45), (0.5, 0.4), t=1.4),
          "layers": [plate("office_desk", blur=8),
                     dict(close_ved([["smirk", 0]]), x=0.5, h=1.1)]})
# 8. moving 3D: the magnifier over the page, the dot grid lights up
S.append({**P, "say": "Many color lasers print tiny yellow dots on every *page*.", "transition": "auto", "sfx": "whoosh",
          "caption_y": 0.8,
          "layers": [shot("c_macro.py", 3.8),
                     tag("DOTS ENLARGED", y=0.16, at=0.3, size=62)]})
# 9. office desk: Ved beside the desk, the real size
S.append({**P, "say": "Each one, under a *millimeter*.", "caption_y": 0.8, "min_dur": 1.8,
          "camera": cam(1.0, 1.1, (0.5, 0.48), (0.52, 0.46), t=1.8),
          "layers": [plate("office_wide"),
                     hud("each dot", "gold", at=0.2, text="< 1 MM", y=0.24)]})
# 10. RS-12 Terminal: the decoded dots
S.append({**P, "say": "Decoded, they spell its serial number, date and *time*.", "transition": "zoom", "caption_y": 0.84,
          "min_dur": 3.0,
          "layers": [plate("office_wide", blur=16, keys=[{"t": 0, "scale": 1.1}, {"t": 3.2, "scale": 1.2}]),
                     {"type": "look", "look": "RS-12", "x": 0.5, "y": 0.4, "w": 0.84, "h": 0.56, "at": 0.0, "sfx_gain": 0.5,
                      "backdrop": "dim",
                      "props": {"title": "DOT DECODER", "lines": ["> reading dots...", "SERIAL  08415227",
                                                                 "DATE    12-14", "TIME    13:06", "MATCH FOUND"],
                                "key": 4, "color": "amber"}}]})
# 11. comic beat in the silent-film treatment
S.append({"dur": 1.7, "captions": False, "treat": "silent", "transition": "auto",
          "layers": [plate("office_desk", blur=6, keys=[{"t": 0, "scale": 1.15}, {"t": 1.8, "scale": 1.3}]),
                     dict(close_ved([["side_eye", 0]]), acting="none")],
          "beat": {"kind": "side_eye", "at": 0.1, "dur": 1.5, "who": "ved",
                   "text": "printer: i saw nothing. the dots: *i have receipts*", "text_y": 0.2, "sfx": "scratch"}})
# 12. newsreel treatment: the office wide, 2005
S.append({**P, "say": "Researchers cracked the code in *2005*.", "treat": "newsreel", "transition": "luma",
          "caption_y": 0.8, "camera": cam(1.08, 1.0, (0.5, 0.5), (0.5, 0.5)),
          "layers": [plate("office_wide"),
                     person("office_wide", "owner", 0.75, -0.9, [["surprised", 0], ["idle", 1.2]]),
                     ved("office_wide", -0.1, -1.0, [["explain", 0], ["point", 1.0]], look_at=0.7),
                     txt("CRACKED: *2005*", 0.17, 104, enter="pop", at=0.2)]})
# 13. close Ved by the desk: the Secret Service
S.append({**P, "say": "The Secret Service confirmed: they help catch *counterfeiters*.", "transition": "luma",
          "caption_y": 0.8, "camera": cam(1.0, 1.12, (0.5, 0.45), (0.5, 0.42)),
          "layers": [plate("office_low", blur=6),
                     dict(close_ved([["serious", 0], ["explain", 1.0]]), x=0.6, h=1.02),
                     {"type": "stamp", "text": "CONFIRMED", "tone": "green", "angle": -6, "size": 86, "x": 0.5,
                      "y": 0.16, "at": 1.6, "sfx": "thud"}]})
# 14. payoff, wide: case closed, the owner cheers
S.append({**P, "say": "Case closed. The witness was the *printer*.", "transition": "auto", "caption_y": 0.8,
          "min_dur": 2.6, "camera": cam(1.08, 1.0, (0.5, 0.5), (0.5, 0.5), t=3.0),
          "layers": [plate("office_wide"),
                     person("office_wide", "owner", 0.75, -0.9, [["happy", 0], ["cheer", 0.8]], hops=[[0.9, 0.05, 0.4]]),
                     ved("office_wide", -0.1, -1.0, [["crossed", 0], ["smirk", 1.0]]),
                     {"type": "stamp", "text": "CASE CLOSED", "tone": "green", "angle": -6, "size": 86, "x": 0.5,
                      "y": 0.17, "at": 1.0, "sfx": "thud"}]})

SRC = ["https://www.eff.org/press/archives/2005/10/16",
       "https://www.eff.org/pages/list-printers-which-do-or-do-not-display-tracking-dots",
       "https://people.duke.edu/~ng46/collections/steg-eurion-constellation.htm",
       "https://www.scienceabc.com/eyeopeners/cant-photocopy-scan-currency-notes.html",
       "https://www.cl.cam.ac.uk/%7Emgk25/eurion.pdf"]
job = {"id": ID, "title": "Your color printer may be signing every page 🖨️",
       "description": "Many color laser printers add a pattern of tiny yellow dots to every page they print. Each dot is "
                      "under a millimetre and pale yellow on white, so you'd never notice, but under blue light or a "
                      "magnifier they form a repeating grid. In 2005 researchers at the Electronic Frontier Foundation "
                      "decoded the pattern on some printers: it spells out the printer's serial number and the date and "
                      "time the page was printed. The US Secret Service confirmed the tracking was part of a deal with some "
                      "manufacturers, meant to help catch counterfeiters. Copiers have their own trick: many banknotes, "
                      "including US bills, carry a hidden pattern of five small circles (the 'EURion constellation'; on US "
                      "notes it hides in the little yellow numbers), and most photocopiers that spot it refuse to copy. "
                      "The case in this video is illustrative and the money shown is play money.\n\n"
                      "Sources: EFF (2005 press release; list of printers with tracking dots); Duke steganography "
                      "collection (EURion constellation on US notes); ScienceABC; Markus Kuhn, University of Cambridge.",
       "tags": ["printer tracking dots", "yellow dots printer", "printer steganography", "eurion constellation",
                "why can't you photocopy money", "counterfeit money", "secret service", "true crime", "science", "explained"],
       "hashtags": ["#printer", "#truecrime"],
       "instagram": {"hashtags": ["#truecrime", "#printer", "#counterfeit", "#techfacts", "#explained"]},
       "meta": {"format": "big-question",
                "topic": "your colour laser printer may sign every page: copiers refuse money because notes carry the "
                         "EURion ring pattern (five circles, hidden in the yellow 20s on US bills); many colour laser "
                         "printers print tiny yellow dots (<1 mm) on every page that encode the serial number, date and "
                         "time (EFF decoded 2005); the Secret Service confirmed they help catch counterfeiters",
                "hook": "contradiction",
                "idea_source": "unique (few Shorts cover the dots and the copier pattern together) + viral-shaped (a "
                               "thing you own secretly does X, the review's experiment); lane dark side of the real "
                               "world (counterfeiting), documentary view, no how-to",
                "lane": "dark side of the real world", "role": "detective", "explain": "case file (clues first, then the reveal)",
                "role_visual": "Detective Ved in a jacket in his own office: corkboard case wall with pinned cards and "
                               "red string (CASE 014, FAKE $20, COPY SHOP?, PRINTER?), desk with a banker's lamp and a "
                               "magnifying glass, a fedora on the coat stand, blind-stripe light; the client (shop owner) "
                               "brings the fake bill; suspects 1 and 2 are ruled in and out",
                "styles": ["blender-3d", "office-plates", "copyshop-plates", "treat:blueprint", "treat:halftone",
                           "treat:newsreel", "treat:silent", "RS-12", "hud", "stamp", "props", "comic"],
                "characters": ["ved", "extra"],
                "overrides": "one-off: Ved speaks at 1.22x (job voice speed) to meet the 2.6 words/s bar",
                "sources": SRC,
                "humour": {"trend": "'i have receipts' (evergreen US slang for proof) in a printer-vs-dots card, silent-film "
                                    "frame; this week's rising US formats didn't fit without forcing",
                           "beat": "side_eye", "scene": 11},
                "claims": [
                    {"claim": "many colour laser printers print tiny yellow dots (<1 mm) on every page", "tag": "PROVEN", "source": SRC[0]},
                    {"claim": "the dots encode the printer's serial number and the date and time (decoded by EFF, 2005)", "tag": "PROVEN", "source": SRC[0]},
                    {"claim": "the Secret Service confirmed it is a deal with manufacturers to catch counterfeiters", "tag": "PROVEN", "source": SRC[0]},
                    {"claim": "US $20 (and other) notes carry the EURion five-circle pattern in the yellow 20s", "tag": "PROVEN", "source": SRC[2]},
                    {"claim": "most photocopiers detect the pattern and stop", "tag": "PROVEN", "source": SRC[3]},
                    {"claim": "the case, the bill and the enlarged dots are illustrative", "tag": "ILLUSTRATIVE", "source": ""}]},
       "thumbnail": {"title": "PRINTER *SNITCH*", "title_y": 0.2, "title_size": 150, "max_w": 0.95, "blur": 4,
                     "glow": "#ffd25a", "glow_x": 0.5, "glow_y": 0.5, "glow_strength": 1.1, "bg_saturation": 1.2,
                     "tint": ["#1c2f3a", "#ffb030"], "tint_amount": 0.18,
                     "bg": [{"type": "image", "path": A + "plate_office_wide.png", "x": 0.5, "y": 0.5, "w": 1.15, "enter": "none"}],
                     "fg": [{"type": "image", "path": A + "laser.png", "x": 0.28, "y": 0.6, "w": 0.46, "enter": "none"},
                            {"type": "character", "id": "ved", "pose": "surprised", "x": 0.7, "y": 0.95, "h": 0.95, "enter": "none",
                             "acting": "none", "talk": False, "ground": False, "allow_outside_safe": True,
                             "rig_args": COAT}]},
       "privacy": "public", "speaker": "ved", "voice": {"speed": 1.22}, "assets_script": J + "assets.py", "scenes": S}
json.dump(job, open(J + "job.json", "w"), indent=1, ensure_ascii=False)
print("scenes", len(S), "words", sum(len(s.get("say", "").split()) for s in S))
for i, s in enumerate(S):
    for L in s["layers"]:
        if L.get("type") == "character" and L.get("ground", True) is not False:
            print(i, L["id"], (L.get("rig_args", {}).get("outfit") or {}).get("top", [""])[0], L["x"], L["y"], L["h"])
