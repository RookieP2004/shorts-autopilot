"""2026-11-29-c: "Can you spot the fake shop before Cyber Monday?" (scale-shock with a number-shock hook, played as a quiz;
Game-show-host Ved runs "SPOT THE FAKE" on a bright quiz stage). Lane: dark side of the real world (the fake-shop
scam economy), told as a documentary/protective explainer, never a how-to. US calendar tie-in: Cyber Monday (30 Nov 2026).
Styles mixed: animated Blender shots (moving 3D: a glide over the quiz stage to the giant screen; pop-up fake stores
springing up across a glowing grid; 17 of 20 stores sinking away), Ved's quiz-stage plates with contestants at podiums,
a live fictional phone checkout (countdown), option cards with tick / cross, the Reelsmith RS-08 Sweep scan, hud chips,
honesty/source tags, stamps, the comic beat.
Facts (verified 2026-11-29):
- 36% of US adults say they bought something online that never arrived (31%) or was counterfeit (17%) and weren't
  refunded (Pew Research Center, survey 14-20 Apr 2025, published 19 Nov 2025) -> "one in three".
- A new fake store is flagged roughly every three minutes (~500 a day), and 85% vanish within two weeks (Scamwise /
  Savi Security, 2026 Holiday Shopping Scam Report, via Capital.com and Latin Times, Nov 2026).
- Red flags: deals too good to be true / blanket discounts (e.g. 80% off), odd payment methods (wire transfer, bitcoin,
  gift cards), fake company info (no real address, missing contact), fake reviews (Norton, fake e-shops guide).
- FTC: 387,398 online shopping fraud reports in 2024, median loss $130 (via Pew).
Run after the assets exist: python jobs/2026-11-29-c/build_job.py
"""
import json, os, sys
sys.path.insert(0, os.getcwd())
from autopilot.stage import Stage

ID = "2026-11-29-c"
J = f"jobs/{ID}/"
A = J + "assets/"
SH = J + "shots/"
ST = {n: Stage(A + f"plate_{n}.json") for n in ("gs_wide", "gs_host", "gs_low")}
OUT = {"c1": {"skin": "#c98e62", "build": "regular", "hat": ["cap", "#3fa9ff"],
              "top": ["#3fa9ff", "shirt"], "bottom": ["#3a3f55", "trousers"], "shoes": "#222222"},
       "c2": {"skin": "#8a5a3c", "build": "regular", "hat": ["headscarf", "#ff5c78"],
              "top": ["#ff5c78", "shirt"], "bottom": ["#2d2f45", "trousers"], "shoes": "#222222"},
       "c3": {"skin": "#e0b48c", "build": "regular", "hat": ["straw", "#c9a25a"],
              "top": ["#5ad696", "shirt"], "bottom": ["#3a3f55", "trousers"], "shoes": "#222222"}}
HOST = {"wear": "headset"}


def plate(name, blur=0, **k):
    return {"type": "image", "path": A + f"plate_{name}.png", "x": 0.5, "y": 0.5, "w": 1.0, "enter": "none", "blur": blur, **k}


def fg(name, **k):
    return {"type": "image", "path": A + f"fg_{name}.png", "x": 0.5, "y": 0.5, "w": 1.0, "enter": "none", **k}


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
    return {"type": "tag", "text": t, "x": 0.5, "y": y, "at": at, "size": 50}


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


def person(set_, who, wx, wy, acting, hops=None, **k):
    st = ST[set_]
    p = st.place(wx, wy, "extra")
    L = {"type": "character", "id": "extra", "pose": acting[0][0], "x": p["x"], "y": p["y"], "h": p["h"],
         "enter": "none", "acting": acting, "talk": False, "rig_args": {"outfit": OUT[who]}, "allow_outside_safe": True}
    if hops:
        L["hops"] = hops
    L.update(k)
    return L


def close_ved(acting, **k):
    return {"type": "character", "id": "ved", "pose": acting[0][0], "x": 0.5, "y": 0.8, "h": 1.06, "enter": "none",
            "acting": acting, "ground": False, "allow_outside_safe": True, **k}


def contestants(react=None, hops=None):
    r = react or [["idle", 0]]
    return [person("gs_wide", "c1", -1.7, 3.05, r), person("gs_wide", "c2", 0.0, 3.05, r if not hops else r, hops=hops),
            person("gs_wide", "c3", 1.7, 3.05, r), fg("gs_wide")]


PAY = {"kind": "pay", "name": "SNKR OUTLET", "sub": "official store", "title": "MEGA SALE", "note": "80% OFF EVERYTHING",
       "price_label": "WAS $110", "price": "$22", "countdown": 599, "button": "BUY NOW"}

S = []
# 0. hook (moving 3D): glide over the quiz stage to the giant SPOT THE FAKE screen; the number on screen at frame 0
S.append({"say": "One in three Americans paid an online shop and got nothing, or a *fake*.",
          "caption_y": 0.74,
          "layers": [shot("a_hook.py", 4.8),
                     txt("1 IN 3 GOT *SCAMMED*", 0.14, 100, enter="none"),
                     hud("US adults, Pew 2025", "36%", "red", at=2.6, y=0.27)]})
# 1. quiz stage wide: Host Ved (headset) strides in, three contestants at podiums A / B / C
S.append({"say": "Welcome to *Spot the Fake*! Three shops. One is a trap.",
          "transition": "slide_left", "caption_y": 0.76,
          "camera": {"keys": [{"t": 0, "zoom": 1.0, "focus": [0.5, 0.5]}, {"t": 4.0, "zoom": 1.08, "focus": [0.5, 0.45]}]},
          "layers": [plate("gs_wide")] + contestants([["idle", 0], ["wave", 0.8], ["idle", 1.8]]) +
                    [ved("gs_wide", -0.6, -3.2, [["welcome", 0], ["explain", 1.6], ["point", 2.7]],
                         walk=[[0.0, -2.4, -3.1], [1.1, -0.6, -3.2]], rig_args=HOST)]})
# 2. clue one: the live fictional checkout (80% off, countdown) on a phone; Ved by the lectern
S.append({"say": "Clue one: *eighty percent* off everything, with a ticking clock.",
          "transition": "zoom", "caption_y": 0.8, "pad": 0.2,
          "layers": [plate("gs_host", blur=12, keys=[{"t": 0, "scale": 1.06}, {"t": 4.0, "scale": 1.14}]),
                     {"type": "phone", "sprite": A + "phone.png", "screen": PAY, "x": 0.36, "y": 0.4, "w": 0.5,
                      "at": 0.0, "enter": "pop", "sfx": "notify", "tilt": [[0, -14, 4], [3.6, 10, -2]]},
                     txt("CLUE *1*", 0.09, 80, enter="pop", at=0.0),
                     close_ved([["point", 0], ["explain", 1.8]], x=0.8, y=0.98, h=0.62, rig_args=HOST)]})
# 3. moving 3D: pop-up stores spring up across the grid
S.append({"say": "A new fake store pops up about every *three minutes*.",
          "transition": "cut", "sfx": "whoosh", "caption_y": 0.76,
          "layers": [shot("b_stores.py", 3.8), hud("new fake store", "EVERY 3 MIN", "red", at=0.5),
                     tag("SOURCE: SCAMWISE 2026", y=0.21, at=1.0)]})
# 4. clue two: how they want to be paid (option cards: tick vs cross)
S.append({"say": "Clue two: pay by gift card, crypto or wire *only*.",
          "transition": "cut", "caption_y": 0.76,
          "camera": {"keys": [{"t": 0, "zoom": 1.06, "focus": [0.45, 0.5]}, {"t": 4.4, "zoom": 1.1, "focus": [0.55, 0.5]}]},
          "layers": [plate("gs_low"),
                     ved("gs_low", 0.8, -1.4, [["explain", 0], ["serious", 2.6]]),
                     {"type": "optcard", "label": "real shops", "text": "CARD\nOR PAYPAL", "tone": "green", "x": 0.27, "y": 0.22,
                      "w": 0.4, "enter": "pop", "at": 0.3, "sfx": "pop", "rotate": -3, "verdict": "tick", "verdict_at": 1.4},
                     {"type": "optcard", "label": "shop B", "text": "GIFT CARD\nCRYPTO, WIRE", "tone": "red", "x": 0.73, "y": 0.22,
                      "w": 0.4, "enter": "pop", "at": 0.9, "sfx": "pop", "rotate": 3, "verdict": "cross", "verdict_at": 2.2}]})
# 5. clue three: the RS-08 Sweep scans the shop
S.append({"say": "Clue three: no real address. Copied reviews. A brand-new *site*.",
          "transition": "cut", "caption_y": 0.8, "pad": 0.2,
          "layers": [plate("gs_host", blur=16, keys=[{"t": 0, "scale": 1.12}]),
                     {"type": "look", "look": "RS-08", "x": 0.5, "y": 0.4, "w": 1.0, "h": 0.66, "at": 0.0, "sfx_gain": 0.5,
                      "props": {"title": "SCANNING: SNKR OUTLET", "rpm": 22, "readout": "3 RED FLAGS",
                                "blips": [{"label": "ADDRESS: NONE", "angle": 40, "dist": 0.6, "tone": "red"},
                                          {"label": "REVIEWS: COPIED", "angle": 160, "dist": 0.7, "tone": "red"},
                                          {"label": "SITE AGE: NEW", "angle": 280, "dist": 0.55, "tone": "red"}]}}]})
# 6. comic beat: side-eye cut-away by the lectern
S.append({"dur": 1.7, "transition": "cut", "captions": False,
          "layers": [plate("gs_host", blur=8, keys=[{"t": 0, "scale": 1.15}]),
                     dict(close_ved([["side_eye", 0]]), acting="none")],
          "beat": {"kind": "side_eye", "at": 0.1, "dur": 1.5, "who": "ved",
                   "text": "POV: your $22 'designer' sneakers *arrive*", "text_y": 0.2, "sfx": "scratch"}})
# 7. the reveal on the wide stage: contestants cheer, the verdict stamp
S.append({"say": "The trap? Shop *B*. Did you get it?",
          "transition": "cut", "sfx": "whoosh", "caption_y": 0.76,
          "camera": {"keys": [{"t": 0, "zoom": 1.12, "focus": [0.5, 0.42]}, {"t": 3.0, "zoom": 1.04, "focus": [0.5, 0.48]}]},
          "layers": [plate("gs_wide")] + contestants([["idle", 0], ["cheer", 1.2]], hops=[[1.3, 0.05, 0.4]]) +
                    [ved("gs_wide", -0.6, -3.2, [["point", 0], ["smirk", 1.8]], rig_args=HOST),
                     {"type": "stamp", "text": "SHOP B = FAKE", "tone": "red", "angle": -7, "size": 70, "x": 0.5,
                      "y": 0.12, "at": 0.9, "sfx": "thud"}]})
# 8. moving 3D: most of the stores sink away
S.append({"say": "And most fake shops vanish within *two weeks*.",
          "transition": "cut", "sfx": "whoosh", "caption_y": 0.76,
          "layers": [shot("c_vanish.py", 3.4), hud("gone within 2 weeks", "85%", "red", at=0.6),
                     tag("SOURCE: SCAMWISE 2026", y=0.21, at=0.7)]})
# 9. payoff: back to the start: the countdown was the clue
S.append({"say": "That ticking clock? Not a deal. It's *clue one*.",
          "transition": "cut", "caption_y": 0.76, "pad": 0.5, "min_dur": 3.2,
          "camera": {"keys": [{"t": 0, "zoom": 1.0, "focus": [0.5, 0.5]}, {"t": 3.4, "zoom": 1.08, "focus": [0.45, 0.5]}]},
          "layers": [plate("gs_low"),
                     ved("gs_low", 0.9, -2.0, [["explain", 0], ["crossed", 1.6]]),
                     {"type": "stamp", "text": "SPOT THE FAKE", "tone": "green", "angle": -6, "size": 72, "x": 0.5,
                      "y": 0.15, "at": 1.5, "sfx": "thud"}]})

SRC = ["https://www.pewresearch.org/short-reads/2025/11/19/about-a-third-of-americans-say-theyve-had-an-online-shopping-scam-happen-to-them/",
       "https://capital.com/en-eu/news/a-new-fake-store-every-3-minutes-scamwise-holiday-report",
       "https://www.latintimes.com/ai-built-fake-stores-black-friday-shopping-scams-601938",
       "https://us.norton.com/blog/online-scams/fake-e-shops.html"]
job = {"id": ID, "title": "Can you spot the fake shop before Cyber Monday? 🛍️",
       "description": "About one in three Americans (36%, Pew Research Center 2025) say they paid for something online that "
                      "never arrived or turned out to be a fake, and weren't refunded. Fake shops are booming: a 2026 "
                      "holiday report from Scamwise flags a new fake store roughly every three minutes, and about 85% of "
                      "them vanish within two weeks. Three clues give most of them away: a giant discount on everything "
                      "with a countdown, asking to be paid by gift card, crypto or wire transfer, and no real address, "
                      "copied reviews and a brand-new site. All shops in this video are fictional.\n\n"
                      "Sources: Pew Research Center (Nov 2025); Scamwise 2026 Holiday Shopping Scam Report (via Capital.com "
                      "and Latin Times, Nov 2026); Norton, fake e-shop red flags.",
       "tags": ["fake online stores", "cyber monday", "online shopping scams", "scam websites", "black friday scams",
                "how to spot a fake website", "scams", "online shopping", "explained", "consumer tips"],
       "hashtags": ["#cybermonday", "#scams"],
       "instagram": {"hashtags": ["#money", "#cybermonday", "#onlineshopping", "#scamalert", "#explained"]},
       "meta": {"format": "scale-shock",
                "topic": "fake online shops before Cyber Monday: 36% of US adults paid for an item online that never "
                         "arrived or was fake (Pew 2025); a new fake store flagged ~every 3 minutes, 85% vanish within two "
                         "weeks (Scamwise 2026); red flags: 80% off everything + countdown, gift card/crypto/wire only, "
                         "no address, copied reviews, brand-new site",
                "hook": "number-shock",
                "idea_source": "trending (Cyber Monday 30 Nov 2026; fake-store warnings all over US news this week) + "
                               "unique angle (played as a quiz the viewer can win) + US-first; lane dark side of the real world",
                "lane": "dark side of the real world", "role": "game-show host", "explain": "quiz",
                "role_visual": "Game-show-host Ved in a headset on his own quiz stage 'SPOT THE FAKE': giant screen with "
                               "shops A/B/C, glowing contestant podiums with three townspeople, marquee bulbs, a HOST lectern",
                "styles": ["blender-3d", "quiz-stage", "phone", "optcard", "RS-08", "hud", "tag", "stamp", "comic"],
                "characters": ["ved", "extra"],
                "sources": SRC,
                "humour": {"trend": "'POV:' caption format (#1 meme format on MemeStand's Nov 22-28 2026 chart, "
                                    "'POV: Your First Time in a Fancy Cafe'), bent to the counterfeit sneakers",
                           "beat": "side_eye", "scene": 6},
                "claims": [
                    {"claim": "36% of US adults bought an item online that never arrived or was counterfeit and weren't refunded", "tag": "PROVEN", "source": SRC[0]},
                    {"claim": "a new fake store is flagged roughly every three minutes (~500 a day)", "tag": "PROVEN", "source": SRC[1]},
                    {"claim": "about 85% of fake stores vanish within two weeks", "tag": "PROVEN", "source": SRC[2]},
                    {"claim": "red flags: huge blanket discounts, wire/crypto/gift-card payment, fake company info, fake reviews", "tag": "PROVEN", "source": SRC[3]}]},
       "thumbnail": {"title": "FAKE *SHOP?*", "title_y": 0.2, "title_size": 170, "max_w": 0.95, "blur": 4,
                     "glow": "#ff9ad5", "glow_x": 0.5, "glow_y": 0.5, "glow_strength": 1.1, "bg_saturation": 1.2,
                     "tint": ["#2a2470", "#ff5c78"], "tint_amount": 0.2,
                     "bg": [{"type": "image", "path": A + "plate_gs_wide.png", "x": 0.5, "y": 0.5, "w": 1.15, "enter": "none"}],
                     "fg": [{"type": "image", "path": A + "store.png", "x": 0.27, "y": 0.62, "w": 0.48, "enter": "none"},
                            {"type": "character", "id": "ved", "pose": "surprised", "x": 0.7, "y": 0.95, "h": 0.95, "enter": "none",
                             "acting": "none", "talk": False, "ground": False, "allow_outside_safe": True}]},
       "privacy": "public", "speaker": "ved", "assets_script": J + "assets.py", "scenes": S}
json.dump(job, open(J + "job.json", "w"), indent=1, ensure_ascii=False)
print("scenes", len(S))
