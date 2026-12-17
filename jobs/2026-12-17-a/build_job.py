"""2026-12-17-a: "Starbucks made $200M from coffee nobody drank" (big-question told as a case file: clues, then the
reveal; Store-manager Ved in a Christmas cafe). Lane: money and power (the viewer's own wallet: unspent gift cards).
Built from the November reference build jobs/2026-11-29-a (assets.py + build_job.py): two dressed Blender sets (the
BEAN TOWN cafe at Christmas, a home kitchen with an open junk drawer) with wide / medium / low / close plates, Blender
cut-outs (a $50 gift card), townspeople (Grandma, a regular, the viewer "you", cafe customers), Ved in the sets.
Styles mixed: animated Blender shots (moving 3D: paid-for cups turn into gift cards on the counter; cards tumbling into
a junk drawer; unspent cards flipping into gold coins by the till; the camera arcing over the drawer), plates with Ved
and the townspeople, whole-scene treatments (dither on the crowd line, vhs on the unclaimed-property line), a
Reelsmith RS-01 receipt, hud chips, a stamp, the comic beat.
Facts (verified 2026-12-17):
- Starbucks realised $207.6 million of gift-card breakage in fiscal 2024 ($187.6M company-operated + $20M licensed) and
  held $1.87 billion of unredeemed gift-card liabilities (Starbucks FY2024 10-K via davemanuel.com); $212M in 2022 (PBS).
- Bankrate (survey Aug 2024, 2,373 US adults): 43% of US adults have at least one unused gift card, voucher or store
  credit; average unused value $244 (median $100); 20% let a card expire. (2023: 47%, $187, ~$23 billion in total.)
- Breakage: the share of gift-card value never redeemed; companies book it as revenue after a period of time instead of a
  liability (PBS NewsHour; davemanuel.com).
- In at least 19 states (e.g. Delaware) retailers must hand unspent gift-card money to the state's unclaimed property
  program (PBS NewsHour). Federal law (2010): cards can't expire within 5 years of purchase or last load.
Run after the assets exist: python jobs/2026-12-17-a/build_job.py
"""
import json, os, sys
sys.path.insert(0, os.getcwd())
from autopilot.stage import Stage

ID = "2026-12-17-a"
J = f"jobs/{ID}/"
A = J + "assets/"
SH = J + "shots/"
ST = {n: Stage(A + f"plate_{n}.json") for n in ("cafe_wide", "cafe_counter", "cafe_low", "kit_wide", "kit_drawer")}
OUT = {"grandma": {"skin": "#e8c09a", "build": "round", "hair": ["#dcd6cc", "bun"], "top": ["#b23a48", "dress"],
                   "bottom": ["#5a3a4a", "skirt"], "shoes": "#3a2a20", "bag": "#8a5a3c", "necklace": "#f4f1ea"},
       "regular": {"skin": "#8d5a3b", "build": "regular", "hair": ["#1d1a18", "short"], "hat": ["cap", "#2f6a54"],
                   "top": ["#ffcf3a", "jacket"], "bottom": ["#3a3e48", "trousers"], "shoes": "#222222"},
       "you": {"skin": "#c98e66", "build": "slim", "hair": ["#3a2a20", "curly"], "top": ["#3f8fe0", "tshirt"],
               "bottom": ["#2b3a55", "trousers"], "shoes": "#f4f1ea"},
       "cust1": {"skin": "#e0b48c", "build": "regular", "hair": ["#c9a45a", "long"], "hat": ["beret", "#e8453c"],
                 "top": ["#2f9e6a", "dress"], "bottom": ["#3a3e48", "skirt"], "shoes": "#2b2b30"},
       "cust2": {"skin": "#6b4430", "build": "round", "hair": ["#1d1a18", "short"], "top": ["#5c8fd6", "shirt"],
                 "bottom": ["#c9b48a", "trousers"], "shoes": "#3a2a20", "tie": "#e2313b"},
       "cust3": {"skin": "#f0c8a8", "build": "slim", "hair": ["#7a3b1e", "bun"], "top": ["#c8463a", "jacket"],
                 "bottom": ["#30343c", "trousers"], "shoes": "#222222", "bag": "#f2d27a"}}
MGR = {"wear": "badge"}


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
CARD = A + "gcard.png"
S = []
# 0. hook (moving 3D): paid-for coffees on the counter turn into gift cards; the number on screen at frame 0
S.append({**P, "say": "Starbucks made two hundred million dollars in a year from coffee nobody *drank*.",
          "caption_y": 0.8,
          "layers": [shot("a_hook.py", 4.6),
                     txt("*$207 MILLION*", 0.17, 110, enter="none"),
                     tag("COFFEE NEVER DRUNK", y=0.235, at=0.0, size=58)]})
# 1. close-up: Ved, the store manager, names the trick
S.append({**P, "say": "The trick? Gift *cards*.", "treat": "dither", "transition": "auto", "sfx": "whoosh", "caption_y": 0.8, "min_dur": 1.5,
          "camera": cam(1.0, 1.1, (0.5, 0.45), (0.5, 0.42), t=1.6),
          "layers": [plate("cafe_wide", blur=10, keys=[{"t": 0, "scale": 1.1}, {"t": 2.0, "scale": 1.16}]),
                     dict(close_ved([["side_eye", 0], ["point", 0.7]]), x=0.5, h=1.08, look_at=0.75)]})
# 2. wide cafe: Grandma buys a $50 card at the counter; Ved walks in from the left
S.append({**P, "say": "Grandma pays the store fifty bucks in *December*.", "transition": "auto", "sfx": "whoosh",
          "caption_y": 0.8, "camera": cam(1.0, 1.08, (0.5, 0.56), (0.54, 0.56)),
          "layers": [plate("cafe_wide"),
                     person("cafe_wide", "regular", 1.3, -0.4, [["idle", 0], ["wave", 1.2]]),
                     person("cafe_wide", "grandma", 0.9, 0.55, [["give", 0], ["happy", 1.4]]),
                     ved("cafe_wide", -0.4, -1.5, [["welcome", 0], ["point", 1.4]],
                         walk=[[0.0, -1.1, -1.7], [1.0, -0.4, -1.5]], rig_args=MGR, look_at=0.7),
                     {"type": "image", "path": CARD, "x": 0.64, "y": 0.27, "w": 0.3, "at": 0.5, "enter": "pop",
                      "sfx": "pop", "sfx_gain": 0.6, "keys": [{"t": 0, "rot": -6}, {"t": 2.5, "rot": 4}]}]})
# 3. counter close: the cash goes straight into the till
S.append({**P, "say": "The store gets that cash right *now*.", "transition": "auto", "caption_y": 0.8,
          "camera": cam(1.02, 1.14, (0.5, 0.5), (0.56, 0.48)),
          "layers": [plate("cafe_counter"),
                     {"type": "image", "path": CARD, "x": 0.42, "y": 0.64, "w": 0.38, "at": 0.0, "enter": "drop",
                      "sfx": "thud", "sfx_gain": 0.5, "keys": [{"t": 0, "rot": -8}, {"t": 2.5, "rot": -3}]},
                     hud("cash in the till", "green", at=0.3, y=0.47, text="+$50 TODAY")]})
# 4. moving 3D: cards tumble into the junk drawer
S.append({**P, "say": "You get a card for the junk *drawer*.", "transition": "auto", "sfx": "whoosh", "caption_y": 0.8,
          "layers": [shot("b_drawer.py", 4.6)]})
# 5. tiltshift: the cafe full of people; Ved from behind looking at them
S.append({**P, "say": "Almost half of Americans have one they haven't *used*.", "transition": "auto", "caption_y": 0.8, "camera": cam(1.0, 1.1, (0.5, 0.55), (0.5, 0.53)),
          "layers": [plate("cafe_wide"),
                     person("cafe_wide", "cust1", -0.9, 0.2, [["idle", 0], ["shrug", 1.0]]),
                     person("cafe_wide", "grandma", 0.9, 0.55, [["happy", 0]]),
                     person("cafe_wide", "cust2", 1.3, -0.2, [["shrug", 0]]),
                     person("cafe_wide", "cust3", 0.15, -0.5, [["idle", 0], ["shrug", 0.8]], flip=True),
                     person("cafe_wide", "regular", 0.7, -1.0, [["idle", 0]]),
                     ved("cafe_wide", -0.1, -2.3, [["think", 0], ["point", 1.0]], view="back", look_at=0.6),
                     hud("US adults with an unused card", "blue", at=0.3, y=0.17, steps=[[0.3, 0], [1.2, 43]],
                         suffix="%")]})
# 6. kitchen wide: you, by the open drawer; Ved points at it
S.append({**P, "say": "Worth about two hundred forty dollars *each*.", "transition": "auto", "sfx": "whoosh",
          "caption_y": 0.8, "camera": cam(1.0, 1.1, (0.5, 0.55), (0.52, 0.55)),
          "layers": [plate("kit_wide"),
                     person("kit_wide", "you", 0.6, 0.3, [["surprised", 0], ["shrug", 1.2]]),
                     ved("kit_wide", -0.4, -0.7, [["explain", 0], ["point", 0.8]], look_at=0.6),
                     hud("average unused balance", "gold", at=0.3, y=0.21, text="$244")]})
# 7. comic beat: side-eye close-up
S.append({"dur": 1.8, "captions": False, "transition": "auto",
          "layers": [plate("kit_drawer", blur=8, keys=[{"t": 0, "scale": 1.15}, {"t": 1.9, "scale": 1.3}]),
                     dict(close_ved([["side_eye", 0]]), acting="none")],
          "beat": {"kind": "side_eye", "at": 0.1, "dur": 1.6, "who": "ved",
                   "text": "me: i'm broke. my junk drawer: *$244*", "text_y": 0.2, "sfx": "scratch"}})
# 8. low hero at the counter: the name of the trick
S.append({**P, "say": "Every card nobody spends has a *name*:", "transition": "auto", "sfx": "whoosh",
          "caption_y": 0.8, "camera": cam(1.04, 1.14, (0.5, 0.5), (0.5, 0.47)),
          "layers": [plate("cafe_low"),
                     dict(close_ved([["serious", 0], ["point", 0.8]]), x=0.26, y=0.92, h=1.0, angle="low",
                          angle_amount=0.16, look_at=0.75, rig_args=MGR)]})
S.append({**P, "say": "*breakage*.", "transition": "auto", "caption_y": 0.8, "min_dur": 1.7,
          "camera": cam(1.0, 1.12, (0.5, 0.5), (0.5, 0.46), t=1.4),
          "layers": [plate("cafe_counter"),
                     {"type": "stamp", "text": "BREAKAGE", "tone": "red", "angle": -6, "size": 96, "x": 0.5,
                      "y": 0.36, "at": 0.1, "sfx": "thud"}]})
# 9. RS-01 receipt: money in, nothing out
S.append({**P, "say": "On the books, it's money in, with no coffee *out*.", "transition": "zoom", "caption_y": 0.82,
          "pad": 0.6,
          "layers": [plate("cafe_counter", blur=14, keys=[{"t": 0, "scale": 1.1}, {"t": 4.0, "scale": 1.18}]),
                     {"type": "look", "look": "RS-01", "x": 0.5, "y": 0.42, "w": 0.84, "h": 0.58, "at": 0.0,
                      "props": {"title": "BEAN TOWN", "subtitle": "one gift card",
                                "items": [["Card sold", 50], ["Coffee served", 0]], "currency": "$",
                                "total": 50, "total_label": "KEPT", "note": "ILLUSTRATIVE"}}]})
# 10. moving 3D: the unspent cards flip into coins on the stack
S.append({**P, "say": "After a while, it becomes pure *profit*.", "transition": "auto", "sfx": "whoosh",
          "caption_y": 0.8,
          "layers": [shot("c_profit.py", 4.6),
                     hud("Starbucks breakage, FY2024", "gold", at=0.4, y=0.31, x=0.4, text="$207.6M")]})
# 11. vhs: back in the kitchen, the state's claim
S.append({**P, "say": "In some states, the money goes to the state *instead*.", "treat": "vhs", "transition": "morph",
          "caption_y": 0.8, "camera": cam(1.0, 1.12, (0.5, 0.52), (0.48, 0.52)),
          "layers": [plate("kit_wide"),
                     person("kit_wide", "you", 0.6, 0.3, [["idle", 0], ["surprised", 1.0]]),
                     ved("kit_wide", -0.4, -0.7, [["serious", 0], ["explain", 1.0]], look_at=0.6),
                     ]})
# 12. payoff (moving 3D): the camera arcs over the drawer; the card slides out toward you
S.append({**P, "say": "So check that *drawer*.", "transition": "auto", "sfx": "whoosh", "caption_y": 0.8, "min_dur": 2.2,
          "layers": [shot("d_payoff.py", 4.6),
                     txt("CHECK YOUR *DRAWER*", 0.18, 80, enter="pop", at=0.1)]})
# 13. close: Ved's last line
S.append({**P, "say": "That's your money, not *theirs*.", "transition": "auto", "caption_y": 0.8, "min_dur": 2.2,
          "pad": 0.4, "camera": cam(1.0, 1.1, (0.5, 0.45), (0.5, 0.43), t=2.0),
          "layers": [plate("kit_wide", blur=10, keys=[{"t": 0, "scale": 1.1}, {"t": 2.4, "scale": 1.18}]),
                     dict(close_ved([["point", 0], ["smirk", 1.2]]), x=0.5, h=1.08, look_at=0.5)]})

SRC = ["https://www.davemanuel.com/2025/03/13/breakage-starbucks-amazon-unredeemed-gift-card-balances/",
       "https://www.bankrate.com/credit-cards/news/gift-cards-survey/",
       "https://www.pbs.org/newshour/economy/forget-to-spend-an-old-gift-card-heres-what-happens-to-that-money",
       "https://wjla.com/news/nation-world/americans-have-23-billion-worth-of-unspent-gift-cards-personal-finance-household-budgets-store-credit-frequent-flyer-miles-hotel-points-inflation"]
job = {"id": ID, "title": "Starbucks made $200M from coffee nobody drank ☕",
       "description": "In fiscal 2024 Starbucks booked $207.6 million of 'breakage': money loaded onto gift cards that "
                      "nobody ever spent. Here's how it works. When someone buys a $50 gift card in December, the store "
                      "gets the cash right away but owes you $50 of coffee. If the card sits in a junk drawer and is "
                      "never used, that debt quietly turns into revenue after a while. It adds up: in Bankrate's 2024 "
                      "survey, 43% of US adults had at least one unused gift card, voucher or store credit, worth $244 on "
                      "average. In some US states (at least 19, including Delaware), stores must hand unspent gift-card "
                      "money to the state's unclaimed property program instead. And federal rules say a gift card can't "
                      "expire within five years of purchase. So check your drawer: that balance is your money.\n\n"
                      "Sources: Starbucks FY2024 annual report figures (via davemanuel.com); Bankrate gift card survey "
                      "(Aug 2024); PBS NewsHour, 'Forget to spend an old gift card? Here's what happens to that money'.\n"
                      "The BEAN TOWN cafe and all cards shown are fictional.",
       "tags": ["gift cards", "unused gift cards", "breakage", "starbucks gift card", "how stores make money",
                "personal finance", "christmas gifts", "money explained", "gift card balance", "explained"],
       "hashtags": ["#money", "#giftcards"],
       "instagram": {"hashtags": ["#money", "#giftcards", "#personalfinance", "#christmasgifts", "#explained"]},
       "meta": {"format": "big-question",
                "topic": "how stores profit from unspent gift cards: Starbucks booked $207.6M of breakage in FY2024; the "
                         "store gets the cash at purchase and owes the coffee; 43% of US adults hold an unused card, "
                         "$244 on average (Bankrate 2024); unspent balances become revenue after a while (breakage); in "
                         "at least 19 states the money goes to unclaimed property instead; payoff 'check your drawer'",
                "hook": "number-shock",
                "idea_source": "trending (gift-card season: the week before Christmas, when ~1 in 5 Americans get one) "
                               "+ viral-shaped (a money trick everyone owns a piece of, made obvious with one $50 card) "
                               "+ wallet-first; runner-ups: Roman coin debasement, who owns the Moon",
                "lane": "money and power", "role": "store manager", "explain": "case file (the clue: coffee nobody drank; the reveal: breakage)",
                "role_visual": "Store-manager Ved with a manager's badge in his own BEAN TOWN cafe at Christmas (counter, "
                               "till, gift-card rack, tree), selling Grandma a $50 card, then in the viewer's kitchen "
                               "at the junk drawer",
                "styles": ["blender-3d", "cafe-plates", "kitchen-plates", "treat:dither", "treat:vhs", "RS-01", "hud",
                           "stamp", "props", "comic"],
                "characters": ["ved", "extra"],
                "overrides": "Ved speaks at 1.22x (job voice speed) to meet the 2.6 words/s bar",
                "sources": SRC,
                "humour": {"trend": "timeless dry 'me vs my ...' contrast card (no current US trend fitted naturally "
                                    "this week); side-eye at the junk drawer holding $244",
                           "beat": "side_eye", "scene": 7},
                "claims": [
                    {"claim": "Starbucks realised $207.6M of gift-card breakage in fiscal 2024", "tag": "PROVEN", "source": SRC[0]},
                    {"claim": "43% of US adults have an unused gift card, $244 on average", "tag": "PROVEN", "source": SRC[1]},
                    {"claim": "unredeemed gift-card balances are booked as revenue (breakage) after a while", "tag": "PROVEN", "source": SRC[2]},
                    {"claim": "in at least 19 states unspent gift-card money goes to unclaimed property programs", "tag": "PROVEN", "source": SRC[2]},
                    {"claim": "the $50 card, receipt and cafe are illustrative", "tag": "ILLUSTRATIVE", "source": ""}]},
       "thumbnail": {"title": "FREE *MONEY?*", "title_y": 0.2, "title_size": 160, "max_w": 0.95, "blur": 4,
                     "glow": "#ffd25a", "glow_x": 0.5, "glow_y": 0.5, "glow_strength": 1.1, "bg_saturation": 1.2,
                     "tint": ["#1d4a3a", "#ffb070"], "tint_amount": 0.18,
                     "bg": [{"type": "image", "path": A + "plate_cafe_wide.png", "x": 0.5, "y": 0.5, "w": 1.15, "enter": "none"}],
                     "fg": [{"type": "image", "path": CARD, "x": 0.27, "y": 0.6, "w": 0.46, "enter": "none"},
                            {"type": "character", "id": "ved", "pose": "surprised", "x": 0.7, "y": 0.95, "h": 0.95, "enter": "none",
                             "acting": "none", "talk": False, "ground": False, "allow_outside_safe": True,
                             "rig_args": MGR}]},
       "privacy": "public", "speaker": "ved", "voice": {"speed": 1.22}, "assets_script": J + "assets.py", "scenes": S}
json.dump(job, open(J + "job.json", "w"), indent=1, ensure_ascii=False)
print("scenes", len(S), "words", sum(len(s.get("say", "").split()) for s in S))
for i, s in enumerate(S):
    for L in s["layers"]:
        if L.get("type") == "character" and L.get("ground", True) is not False:
            print(i, L["id"], (L.get("rig_args", {}).get("outfit") or {}).get("top", [""])[0], round(L["x"], 3), round(L["y"], 3), round(L["h"], 3))
