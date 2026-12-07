"""2026-12-07-a: "Your card tap visits 3 companies before the beep" (big-question: what happens in the seconds after a tap).
Lane: tech and the internet. Ved's role: shopkeeper (market stall counter, card terminal, name badge).
Explain mode: experiment (time one tap, follow the request, measure, surprising result: no money moved).
Styles: scene3d market stall + scene3d night route city (a glowing request flies between banks), hud, optcard, stamp,
RS-01 Receipt, cream card, tag, comic.
Facts (verified 2026-12-07):
- Tap -> merchant's processor / acquirer -> card network (Visa, Mastercard) -> issuer (your bank) checks card validity and
  funds/credit -> approve or decline code back; "usually lasts just a few seconds" (Stripe).
- Authorization doesn't move money; it places a hold that reduces available funds or credit; capture + settlement move the
  money later (Stripe).
- VisaNet processes "up to 83,000 transaction messages per second" (Visa).
- Contactless: card generates a one-time code (cryptogram) for every transaction; real card info is never shared on a tap;
  merchant never sees or stores the real number for tokenized payments (Mastercard).
Run: python jobs/2026-12-07-a/build_job.py
"""
import json, os, sys
sys.path.insert(0, os.getcwd())
ID = "2026-12-07-a"
J = f"jobs/{ID}/"
SRC = ["https://stripe.com/resources/more/card-authorization-explained",
       "https://corporate.visa.com/en/sites/visa-perspectives/security-trust/inside-visa-global-commerce-engine.html",
       "https://www.mastercard.com/global/en/news-and-trends/stories/2025/what-is-tokenization.html"]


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


def person(x, z, color, legs="#3a3e48", rot=180, **k):
    return {"shape": "person", "pos": [x, 0, z], "rot": [0, rot, 0], "color": color, "legs": legs, **k}


def stall(cam, extra=None):
    """Town market stall: striped awning, wooden counter with a card terminal, crates of fruit, shops behind."""
    objs = [{"shape": "plane", "w": 60, "d": 60, "color": "#c9a877", "pos": [0, 0, 0]},
            # counter
            {"shape": "box", "size": [4.2, 1.05, 1.0], "pos": [0, 0.52, 2.0], "color": "#8a5a34"},
            {"shape": "box", "size": [4.4, 0.08, 1.15], "pos": [0, 1.07, 2.0], "color": "#b07a44"},
            # card terminal (dark body + glowing screen)
            {"shape": "box", "size": [0.26, 0.08, 0.38], "pos": [0.6, 1.15, 1.8], "rot": [-15, 0, 0], "color": "#24282f"},
            {"shape": "box", "size": [0.2, 0.02, 0.16], "pos": [0.6, 1.2, 1.72], "rot": [-15, 0, 0], "color": "#5fd3a0"},
            # fruit crates
            {"shape": "box", "size": [0.8, 0.35, 0.6], "pos": [-1.4, 1.28, 2.1], "color": "#a8743f"},
            {"shape": "sphere", "r": 0.13, "pos": [-1.6, 1.52, 2.0], "color": "#d6452f"},
            {"shape": "sphere", "r": 0.13, "pos": [-1.35, 1.52, 2.1], "color": "#d6452f"},
            {"shape": "sphere", "r": 0.13, "pos": [-1.15, 1.52, 1.95], "color": "#e3a62b"},
            # awning posts + striped roof
            {"shape": "cylinder", "r": 0.07, "h": 3.0, "pos": [-2.1, 1.5, 2.6], "color": "#6b4a2e"},
            {"shape": "cylinder", "r": 0.07, "h": 3.0, "pos": [2.1, 1.5, 2.6], "color": "#6b4a2e"}]
    for i in range(6):
        objs.append({"shape": "box", "size": [0.75, 0.08, 1.6], "pos": [-1.87 + i * 0.75, 3.0, 2.3], "rot": [12, 0, 0],
                     "color": "#c0392b" if i % 2 == 0 else "#f6eedb"})
    for i, (x, h, c) in enumerate([(-9, 6, "#e8c78f"), (-4, 8, "#9fc3c9"), (2, 7, "#e3a07a"), (8, 9, "#c9b8e0")]):
        objs.append({"shape": "building", "w": 4.5, "d": 4, "h": h, "pos": [x, 0, 14], "color": c, "roof": "#7c2533"})
    objs += [{"shape": "tree", "pos": [-6, 0, 8], "seed": 2}, {"shape": "tree", "pos": [6.5, 0, 9], "seed": 5}]
    return {"type": "scene3d", "enter": "none", "sky": ["#8fc7ea", "#d9ecf5"],
            "fog": {"color": "#d9ecf5", "near": 18, "far": 70, "max": 0.5}, "light": [0.3, -0.7, 0.65], "camera": cam,
            "objects": objs + (extra or [])}


SHOPPER = person(1.2, 1.0, "#2f5f8f", rot=0, action="point")
# route city coordinates (x, z) of the four stops
SHOP, ACQ, NET, ISS = [-12, 0], [-4, 6], [4, 0], [12, 7]


def city(cam, extra=None, dusk=True):
    """Night city: the shop, the shop's bank, the card network's tower, your bank; glowing pads mark each stop."""
    objs = [{"shape": "plane", "w": 90, "d": 90, "color": "#1f2a3d", "pos": [0, 0, 0]}]
    stops = [(SHOP, 3, "#e3a07a"), (ACQ, 7, "#7fa8c9"), (NET, 14, "#4a6fa5"), (ISS, 9, "#7fa8c9")]
    for (x, z), h, c in stops:
        objs.append({"shape": "building", "w": 4, "d": 4, "h": h, "pos": [x, 0, z + 3], "color": c, "windows": "#ffd98f"})
        objs.append({"shape": "cylinder", "r": 1.6, "h": 0.06, "pos": [x, 0.03, z], "color": "#f2b04a"})
    for i in range(14):   # filler skyline
        objs.append({"shape": "building", "w": 3, "d": 3, "h": 4 + (i * 7) % 9, "pos": [-26 + i * 4, 0, 22 + (i % 3) * 3],
                     "color": "#2c3a55", "windows": "#ffd98f"})
    sky = ["#0e1a33", "#283a66", "#4a4a78"] if dusk else ["#0b1226", "#1b2747"]
    return {"type": "scene3d", "enter": "none", "sky": sky, "fog": {"color": "#283a66", "near": 25, "far": 90, "max": 0.5},
            "light": [0.3, -0.7, 0.65], "camera": cam, "objects": objs + (extra or [])}


def packet(a, b, dur, at=0.0, color="#5fd3a0", r=0.55, y=2.5):
    return {"shape": "sphere", "r": r, "pos": [a[0], y, a[1]], "color": color, "move": {"to": [b[0], y, b[1]], "dur": dur, "at": at}}


S = []
# 0. hook at frame 0: shopper taps at Ved's stall
S.append({"say": "Your card tap visits three companies before the beep.", "lead": 0.1, "caption_y": 0.74,
          "caption": "Your card tap visits *three companies* before the beep.",
          "layers": [stall({"pos": [2.6, 2.0, -4.5], "target": [0.3, 1.3, 2.0], "fov": 48,
                            "move": {"to": [1.6, 1.8, -3.2], "dur": 3.2}}, [SHOPPER]),
                     ved([["explain", 0], ["point", 1.4]], x=0.72, y=0.74, h=0.48, wear="badge"),
                     txt("3 COMPANIES. *1 BEEP.*", 0.16, 100, enter="none")]})
# 1. the experiment
S.append({"say": "Let's time one tap.", "min_dur": 1.8, "caption_y": 0.74, "transition": "whip",
          "layers": [stall({"pos": [0.6, 1.55, 0.6], "target": [0.6, 1.15, 1.8], "fov": 40,
                            "move": {"to": [0.6, 1.4, 1.0], "dur": 1.8}}),
                     tag("EXPERIMENT: 1 TAP", y=0.16, at=0.2)]})
# 2. stop 1: the shop's bank
S.append({"say": "First stop: the store's bank.", "caption": "First stop: the *store's bank*.", "transition": "whip",
          "caption_y": 0.74,
          "layers": [city({"pos": [-22, 9, -16], "target": [-8, 2, 3], "fov": 52, "move": {"to": [-17, 9, -17], "dur": 2.4}},
                          [packet(SHOP, ACQ, 1.6, at=0.2)]),
                     tag("1. STORE'S BANK", y=0.16, at=0.5)]})
# 3. stop 2: the card network
S.append({"say": "It hands the request to the card network, like Visa.", "transition": "cut", "caption_y": 0.74,
          "caption": "It hands the request to the *card network*, like Visa.",
          "layers": [city({"pos": [-10, 12, -22], "target": [0, 3, 3], "fov": 52, "move": {"to": [-2, 13, -22], "dur": 3.0}},
                          [packet(ACQ, NET, 1.8, at=0.2)]),
                     tag("2. CARD NETWORK", y=0.16, at=0.6)]})
# 4. scale: 83,000 messages a second
S.append({"say": "Visa can juggle eighty-three thousand of these a second.",
          "caption": "Visa can juggle *83,000* of these a second.", "transition": "cut", "caption_y": 0.74,
          "layers": [city({"pos": [4, 6, -18], "target": [4, 8, 3], "fov": 56, "orbit": 14},
                          [packet(NET, [NET[0] + dx, NET[1] - 6], 1.6, at=0.1 * i, r=0.3, color=c, y=4 + i * 0.6)
                           for i, (dx, c) in enumerate([(-6, "#5fd3a0"), (5, "#f2b04a"), (-3, "#7fc8ff"), (7, "#5fd3a0"), (2, "#f2b04a")])]),
                     {"type": "hud", "label": "MESSAGES PER SECOND", "to": 83000, "suffix": "", "x": 0.5, "y": 0.15, "at": 0.2,
                      "count_dur": 1.4, "enter": "pop", "sfx": "click", "sfx_gain": 0.5, "tone": "blue", "indian": False,
                      "sub": "UP TO, WORLDWIDE (VISA)"}]})
# 5. stop 3: your bank checks
S.append({"say": "Then your bank checks: real card? Enough money?", "transition": "whip", "caption_y": 0.76,
          "layers": [city({"pos": [6, 8, -14], "target": [12, 3, 8], "fov": 50, "move": {"to": [8, 7, -10], "dur": 3.0}},
                          [packet(NET, ISS, 1.0, at=0.0)]),
                     {"type": "optcard", "label": "check 1", "text": "REAL CARD?", "tone": "blue", "x": 0.28, "y": 0.18,
                      "w": 0.4, "at": 0.4, "verdict": "tick", "verdict_at": 1.0, "sfx": "pop"},
                     {"type": "optcard", "label": "check 2", "text": "ENOUGH MONEY?", "tone": "gold", "x": 0.72, "y": 0.18,
                      "w": 0.4, "at": 1.2, "verdict": "tick", "verdict_at": 1.9, "sfx": "pop"}]})
# 6. the yes flies back: beep
S.append({"say": "The yes races all the way back. Beep.", "caption": "The yes races all the way back. *Beep.*",
          "transition": "cut", "caption_y": 0.74,
          "layers": [city({"pos": [18, 14, -24], "target": [-2, 2, 4], "fov": 60, "move": {"to": [6, 14, -26], "dur": 2.6}},
                          [packet(ISS, SHOP, 1.6, at=0.1, color="#7dff9a", r=0.7)]),
                     {"type": "stamp", "text": "APPROVED", "tone": "green", "angle": -6, "size": 96, "x": 0.5, "y": 0.17,
                      "at": 1.8, "sfx": "thud"}]})
# 7. plot twist at the stall
S.append({"say": "Plot twist: no money moved.", "caption": "Plot twist: *no money moved*.", "min_dur": 2.0,
          "transition": "whip", "caption_y": 0.74,
          "layers": [stall({"pos": [-2.2, 1.9, -3.5], "target": [0.0, 1.4, 2.0], "fov": 46,
                            "move": {"to": [-1.4, 1.8, -2.6], "dur": 2.2}}, [SHOPPER]),
                     ved([["surprised", 0], ["explain", 1.0]], x=0.62, y=0.74, h=0.48),
                     txt("*$0* MOVED", 0.16, 110, enter="pop", at=0.6, sfx="pop")]})
# 8. a hold (RS-01 receipt)
S.append({"say": "Your bank just put a hold on it.", "caption": "Your bank just put a *hold* on it.", "min_dur": 2.4,
          "caption_y": 0.8, "transition": "push", "pad": 0.6,
          "layers": [stall({"pos": [0, 2.2, -3.0], "target": [0, 1.3, 2.0], "fov": 50, "orbit": 10}),
                     {"type": "look", "look": "RS-01", "x": 0.5, "y": 0.4, "w": 0.9, "h": 0.6, "at": 0.0,
                      "props": {"title": "CARD SLIP", "subtitle": "authorized, not paid",
                                "items": [["Apples", 6], ["Oranges", 4]], "currency": "$",
                                "total_label": "ON HOLD", "note": "PAID LATER", "backdrop": "dim"}}]})
# 9. comic beat
S.append({"say": "", "dur": 0.1, "captions": False, "transition": "cut",
          "layers": [stall({"pos": [0, 1.8, -2.4], "target": [0, 1.4, 2.0], "fov": 48, "move": {"to": [0, 1.8, -3.2], "dur": 1.6}}),
                     close_ved([["serious", 0]])],
          "beat": {"kind": "side_eye", "at": 0.05, "text": "me watching 'pending' for three days:", "text_y": 0.22}})
# 10. the real money moves later, in a batch
S.append({"say": "The real money moves later, in one big batch.", "caption": "The real money moves *later*, in one big batch.",
          "transition": "whip", "caption_y": 0.74,
          "layers": [city({"pos": [0, 26, -34], "target": [0, 0, 4], "fov": 55, "orbit": -10, "dolly": [1.0, 0.85]},
                          [packet([ISS[0] + i * 0.8, ISS[1] - i], [ACQ[0] + i * 0.8, ACQ[1] - i], 2.4, at=0.2 + i * 0.12,
                                  color="#f2b04a", r=0.35, y=2 + i * 0.4) for i in range(8)], dusk=False),
                     tag("LATER: SETTLEMENT", y=0.16, at=0.3)]})
# 11. the shop never saw your number
CODE = ("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 600 360'>"
        "<rect x='6' y='6' width='588' height='348' rx='24' fill='#f6eedb' stroke='#d6c29a' stroke-width='5'/>"
        "<text x='300' y='80' font-family='Anton, sans-serif' font-size='40' text-anchor='middle' fill='#6b5a44'>WHAT THE SHOP GETS</text>"
        "<text x='300' y='170' font-family='Anton, sans-serif' font-size='54' text-anchor='middle' fill='#9a9a9a'>4921 8830 1157 0642</text>"
        "<line x1='70' y1='152' x2='530' y2='152' stroke='#c0392b' stroke-width='9' stroke-linecap='round'/>"
        "<rect x='150' y='215' width='300' height='92' rx='18' fill='#2e9e5b'/>"
        "<text x='300' y='280' font-family='Anton, sans-serif' font-size='54' text-anchor='middle' fill='#ffffff'>CODE: 7QX-19K</text>"
        "</svg>")
S.append({"say": "And the shop never sees your card number. Just a one-time code.",
          "caption": "The shop never sees your card number. Just a *one-time code*.", "caption_y": 0.76, "transition": "push",
          "layers": [stall({"pos": [-3.2, 2.2, -3.6], "target": [0.4, 1.2, 2.0], "fov": 48, "move": {"to": [-2.2, 2.0, -2.6], "dur": 3.6}},
                           [SHOPPER]),
                     {"type": "image", "svg": CODE, "x": 0.5, "y": 0.27, "w": 0.88, "at": 0.2, "enter": "pop", "sfx": "pop"},
                     ved([["point", 0], ["explain", 1.6]], x=0.76, y=0.97, h=0.5)]})
# 12. payoff (loops to the beep)
S.append({"say": "So that beep isn't payment. It's a promise.", "caption": "So that beep isn't payment. It's a *promise*.",
          "caption_y": 0.78, "transition": "whip",
          "camera": {"keys": [{"t": 0, "zoom": 1.08, "focus": [0.5, 0.5]}, {"t": 2.4, "zoom": 1.0, "focus": [0.5, 0.5]}]},
          "layers": [stall({"pos": [0, 1.8, -2.0], "target": [0, 1.5, 2.0], "fov": 50, "move": {"to": [0, 1.8, -3.0], "dur": 3.0}}),
                     close_ved([["smirk", 0], ["explain", 0.8]], wear="badge"),
                     {"type": "stamp", "text": "A PROMISE", "tone": "gold", "angle": -6, "size": 90, "x": 0.5, "y": 0.16,
                      "at": 1.4, "sfx": "thud"}]})

KINDS = [([1.0, 1.09], [0.5, 0.5], [0.5, 0.5]), ([1.08, 1.0], [0.5, 0.5], [0.5, 0.5]),
         ([1.05, 1.05], [0.46, 0.5], [0.54, 0.5]), ([1.05, 1.05], [0.5, 0.46], [0.5, 0.54])]
for _i, _sc in enumerate(S):
    if "camera" not in _sc:
        z, f0, f1 = KINDS[_i % 4]
        _sc["camera"] = {"keys": [{"t": 0, "zoom": z[0], "focus": f0}, {"t": 2.5, "zoom": z[1], "focus": f1}]}

DESC = ("When you tap a card, the request goes from the shop to the shop's bank (the acquirer), through the card network "
        "(Visa, Mastercard) to your bank (the issuer), which checks the card and your money or credit and sends back yes or "
        "no, usually in a few seconds. Visa says its network handles up to 83,000 transaction messages a second. But the "
        "approval moves no money: your bank only places a hold, and the money settles later. And a tap sends a one-time code, "
        "so the shop never sees your real card number.\n\nSources: Stripe (card authorization explained); Visa (inside "
        "VisaNet); Mastercard (what is tokenization).")
job = {"id": ID, "title": "Your card tap visits 3 companies before the beep 💳", "description": DESC,
       "tags": ["how card payments work", "contactless payment", "tap to pay", "credit card", "Visa", "authorization",
                "pending transaction", "tokenization", "explained", "technology"],
       "hashtags": ["#tech", "#tapToPay"],
       "instagram": {"hashtags": ["#money", "#contactlesspayment", "#creditcard", "#fintech", "#explained"]},
       "meta": {"format": "big-question", "topic": "what happens when you tap a card: shop -> acquirer -> card network (Visa, up to "
                "83,000 messages/s) -> your bank checks card + funds -> approval back in a few seconds; twist: no money moves, "
                "only a hold, settlement later; the shop gets a one-time code, never your card number",
                "hook": "number-shock", "idea_source": "ideas.md runner-up (card tap) reshaped; viral-shaped (everyday magic made "
                "simple) + trending (holiday shopping season, US); lane tech and the internet",
                "lane": "tech and the internet", "role": "shopkeeper", "explain": "experiment",
                "role_visual": "Ved behind his market-stall counter with a card terminal and a name badge; a customer taps",
                "styles": ["scene3d market stall", "scene3d night route city", "hud", "optcard", "stamp", "RS-01",
                           "cream card", "tag", "comic"],
                "characters": ["ved"], "sources": SRC,
                "overrides": "one-off: Ved speaks at 1.22x (job voice speed) to meet the 2.6 words/s bar",
                "humour": {"trend": "timeless dry reaction ('pending' for three days); no current US meme fit", "beat": "side_eye",
                           "scene": 9},
                "claims": [{"claim": "tap -> acquirer -> card network -> issuer checks card and funds -> approve/decline, a few seconds",
                            "tag": "PROVEN", "source": SRC[0]},
                           {"claim": "VisaNet processes up to 83,000 transaction messages per second", "tag": "PROVEN", "source": SRC[1]},
                           {"claim": "authorization moves no money; it places a hold; money settles later", "tag": "PROVEN", "source": SRC[0]},
                           {"claim": "a tap sends a one-time code; the merchant never sees the real card number", "tag": "PROVEN",
                            "source": SRC[2]}]},
       "thumbnail": {"title": "WHERE YOUR *TAP* GOES", "title_y": 0.16, "title_size": 140, "max_w": 0.95, "blur": 3,
                     "glow": "#f2b04a", "glow_x": 0.5, "glow_y": 0.6, "glow_strength": 1.1, "bg_saturation": 1.2,
                     "tint": ["#1f2a3d", "#2e9e5b"], "tint_amount": 0.3,
                     "bg": [city({"pos": [18, 14, -24], "target": [-2, 2, 4], "fov": 60}, [packet(ISS, SHOP, 0.1, color="#7dff9a", r=0.7)])],
                     "fg": [dict(ved([["surprised", 0]], x=0.5, y=0.95, h=0.95, ground=False), acting="none", talk=False)]},
       "privacy": "public", "speaker": "ved", "voice": {"speed": 1.22}, "style_override": {"scene_pad": 0.0, "scene_lead": 0.0}, "scenes": S}
json.dump(job, open(J + "job.json", "w"), indent=1, ensure_ascii=False)
print("scenes", len(S))
