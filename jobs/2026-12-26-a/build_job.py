"""2026-12-26-a: "Your gift card can be emptied before you even open it" (myth-bust; project-lead Ved runs the morning
stand-up at CORNER MART the day after Christmas). Lane: dark side of the real world (a documentary view, never a how-to).
Explain mode: case file told as a stand-up ticket (the empty card -> how -> how often -> what to check).
Built from the November reference builds jobs/2026-11-29-a / 2026-11-30-a (assets.py + build_job.py) and the 12-25-a
builder helpers: a dressed Blender set (CORNER MART by day: wide / rack / till / low plates; after hours: wide / rack in
the night mood), Blender cut-outs (a carded gift card, a card back reading $0.00), townspeople (shopper Dee, cashier Sam),
Ved in the set.
Styles mixed: animated Blender shots (moving 3D: a push into the card wall where a sealed card turns over to $0.00; an
after-hours arc past the wall as glowing numbers drift off the packs; a glide along the checkout as the $50 streaks
away), plates with Ved and townspeople, whole-scene treatments (newsreel on the rack; blueprint on the after-hours
close-up), RS-04 Flipboard (balance $50.00 -> $0.00), a crowd on the floor (1 in 3), hud chips, stamps, the comic beat.
Facts (verified 2026-12-26):
- "Card draining": thieves take cards off store racks, record the numbers, put them back, and wait for a shopper to load
  money; they drain it, often before the gift is unwrapped (Fortune, 22 Dec 2026, citing the FTC; Money Talks News).
- Texas Financial Crimes Intelligence Center (Dec 2025): three men charged in a scheme it estimated took $14 million
  from shoppers (Fortune; Money Talks News).
- AARP survey: 35% of US adults said they had given or received a gift card with no money on it in 2026 (Fortune).
- Signs of tampering: torn or cut packaging, extra glue, loose or new stickers over the PIN area (Money Talks News, FTC).
- FTC: report a drained card to the issuer at once; check the balance (Money Talks News, Fortune).
Run after the assets exist: python jobs/2026-12-26-a/build_job.py
"""
import json, os, sys
sys.path.insert(0, os.getcwd())
from autopilot.stage import Stage

ID = "2026-12-26-a"
J = f"jobs/{ID}/"
A = J + "assets/"
SH = J + "shots/"
PL = ("mart_wide", "mart_rack", "mart_till", "mart_low", "night_wide", "night_rack")
ST = {n: Stage(A + f"plate_{n}.json") for n in PL if os.path.exists(A + f"plate_{n}.json")}
OUT = {"dee": {"skin": "#a86b46", "build": "slim", "hair": ["#1d1612", "bun"], "hat": ["beret", "#2f8a52"],
               "top": ["#d23a34", "jacket"], "bottom": ["#34383f", "trousers"], "shoes": "#2b2b30", "bag": "#c98a4e"},
       "sam": {"skin": "#e3b48e", "build": "regular", "hair": ["#7a4a2a", "short"], "hat": ["cap", "#d23a34"],
               "top": ["#2f8a72", "shirt"], "bottom": ["#3a4a5a", "trousers"], "shoes": "#3a2a20", "apron": "#d23a34"},
       "lee": {"skin": "#c68a5e", "build": "round", "hair": ["#2a1d17", "short"],
               "top": ["#3f8fe0", "jacket"], "bottom": ["#34383f", "trousers"], "shoes": "#2b2b30"}}
BADGE = {"wear": "badge"}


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


def stamp(t, tone, at=0.8, y=0.2, size=80):
    return {"type": "stamp", "text": t, "tone": tone, "angle": -6, "size": size, "x": 0.5, "y": y, "at": at, "sfx": "thud"}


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


P = dict(pad=0.1, lead=0.05)
S = []
# 0. hook (moving 3D): push into the card wall; a sealed card slides out and turns over: $0.00
S.append({**P, "say": "This gift card was *empty* before anyone opened it.", "caption_y": 0.8, "min_dur": 3.0,
          "layers": [shot("a_hook.py", 4.6),
                     txt("SEALED. *EMPTY.*", 0.17, 120, enter="none"),
                     hud("myth: a sealed card is safe", "red", at=1.2, y=0.27, text="MYTH")]})
# 1. wide: project lead Ved walks in for the stand-up (badge); shopper Dee and cashier Sam turn
S.append({**P, "say": "Team, today's ticket is the *empty* card.", "transition": "auto", "sfx": "whoosh",
          "caption_y": 0.8, "camera": cam(1.0, 1.13, (0.5, 0.56), (0.5, 0.55), t=1.8),
          "layers": [plate("mart_wide"),
                     person("mart_wide", "dee", -1.2, 0.6, [["idle", 0], ["surprised", 1.0]]),
                     person("mart_wide", "sam", 1.3, 0.4, [["idle", 0], ["shrug", 1.2]]),
                     ved("mart_wide", 0.2, -1.4, [["welcome", 0], ["point", 1.3]],
                         walk=[[0.0, 2.0, -2.0], [1.1, 0.2, -1.4]], look_at=0.3, rig_args=BADGE),
                     hud("ticket #1226", "blue", at=0.4, y=0.21, text="THE EMPTY CARD", size=0.8)]})
# 2. after hours, wide: the case (Ved calm by the wall under the spot)
S.append({**P, "say": "Investigators in Texas say one crew", "transition": "auto",
          "sfx": "whoosh", "caption_y": 0.8, "camera": cam(1.0, 1.13, (0.5, 0.55), (0.48, 0.53), t=1.4),
          "layers": [plate("night_wide"),
                     ved("night_wide", 0.5, -0.6, [["serious", 0], ["explain", 0.8]], calm=0.6, look_at=0.35),
                     hud("Texas, Dec 2025", "blue", at=0.3, y=0.21, text="CASE FILE")]})
# 2b. after hours, the wall under the spot: $14M
S.append({**P, "say": "emptied an estimated *fourteen million*.", "transition": "auto", "caption_y": 0.8, "min_dur": 1.8,
          "camera": cam(1.0, 1.13, (0.5, 0.5), (0.5, 0.47), t=1.4),
          "layers": [plate("night_rack"),
                     hud("estimate, Texas investigators", "gold", at=0.2, y=0.46, text="$14M")]})
# 3. vhs (store camera): the rack; Ved's back view at the wall
S.append({**P, "say": "Someone takes cards off the *rack*,", "treat": "newsreel", "transition": "morph", "sfx": "whoosh",
          "caption_y": 0.8, "camera": cam(1.0, 1.13, (0.5, 0.52), (0.46, 0.5), t=1.4),
          "layers": [plate("mart_rack"),
                     ved("mart_rack", -0.45, 1.15, [["think", 0], ["point", 0.7]], view="back"),
                     dict(hud("how it starts", "red", at=0.3, y=0.46, text="STEP 1"), x=0.36)]})
# 4. moving 3D after hours: numbers drift off the packs
S.append({**P, "say": "They copy the *number*, then quietly put them all back.", "transition": "morph", "sfx": "whoosh", "caption_y": 0.8,
          "min_dur": 2.6, "layers": [shot("b_copy.py", 4.6), hud("what they keep", "blue", at=0.4, y=0.21, text="THE NUMBER")]})
# 5. pixel, after-hours close: low angle, the pack looks untouched
S.append({**P, "say": "The pack looks *untouched*.", "treat": "blueprint", "transition": "morph", "sfx": "whoosh",
          "caption_y": 0.8, "camera": cam(1.04, 1.17, (0.5, 0.5), (0.5, 0.47), t=1.4),
          "layers": [plate("night_rack"),
                     dict(close_ved([["serious", 0], ["point", 0.6]]), x=0.72, y=0.98, h=1.02, angle="low",
                          angle_amount=0.15, look_at=0.3)]})
# 6. till: Dee buys it, cashier Sam loads it
S.append({**P, "say": "Then the cashier loads *fifty* dollars.", "transition": "morph", "sfx": "whoosh",
          "caption_y": 0.8, "camera": cam(1.0, 1.13, (0.5, 0.55), (0.52, 0.53), t=1.4),
          "layers": [plate("mart_till"),
                     person("mart_till", "dee", 1.0, 0.6, [["give", 0], ["hold", 1.1]]),
                     person("mart_till", "sam", 1.9, 0.3, [["take", 0], ["point", 0.9]]),
                     hud("loaded at the till", "green", at=0.5, y=0.21, text="$50.00")]})
# 7. moving 3D: the $50 streaks away from the counter, $0 lands
S.append({**P, "say": "Now that fifty belongs to whoever holds that *number*.", "transition": "auto", "sfx": "whoosh",
          "caption_y": 0.82, "min_dur": 2.7, "layers": [shot("c_load.py", 4.6),
                     hud("the $50 on the card", "red", at=1.3, y=0.21, text="GONE")]})
# 8. RS-04 flipboard: balance $50.00 -> $0.00 over the blurred store
S.append({**P, "say": "Often it's drained before it's even *unwrapped*.", "transition": "morph", "sfx": "whoosh",
          "caption_y": 0.82, "pad": 0.12,
          "layers": [plate("mart_till", blur=16, keys=[{"t": 0, "scale": 1.1}, {"t": 3.5, "scale": 1.18}]),
                     {"type": "look", "look": "RS-04", "x": 0.5, "y": 0.4, "w": 0.86, "h": 0.36, "at": 0.0,
                      "backdrop": "dim",
                      "props": {"from": 50, "to": 0, "prefix": "$", "suffix": ".00", "label": "BALANCE", "tone": "red"}}]})
# 9. comic beat: deadpan close-up at the till
S.append({"dur": 1.0, "captions": False, "transition": "auto",
          "layers": [plate("mart_till", blur=9, keys=[{"t": 0, "scale": 1.12}, {"t": 1.8, "scale": 1.25}]),
                     dict(close_ved([["deadpan", 0]]), acting="none", y=0.98)],
          "beat": {"kind": "deadpan", "at": 0.1, "dur": 0.9, "who": "ved",
                   "text": "my $50 card: had no idea they was gonna *play in its face*", "text_y": 0.2, "sfx": "scratch"}})
# 10. wide: 1 in 3 (a crowd on the store floor, a third turns red); Lee slumps
S.append({**P, "say": "One in *three* American adults has given or got an empty card.", "transition": "auto",
          "sfx": "whoosh", "caption_y": 0.82, "camera": cam(1.0, 1.13, (0.5, 0.5), (0.5, 0.5), t=1.6),
          "layers": [plate("mart_wide"),
                     {"type": "crowd", "plate": A + "plate_mart_wide.json", "area": [-1.3, 1.3, -1.9, -0.5], "n": 700,
                      "fig_h": 0.22, "seed": 4, "color": "#b9c2d3", "shadow": 0.3, "aisle": [0.0, 0.0],
                      "steps": [{"at": 0.8, "split": "x", "colors": ["blue", "blue", "red"]}]},
                     person("mart_wide", "lee", -1.0, -0.2, [["idle", 0], ["sad", 1.2]]),
                     hud("AARP survey, 2026", "red", at=0.5, y=0.24, text="1 IN 3")]})
# 11. rack medium: Ved points at a pack (tampering signs)
S.append({**P, "say": "A torn pack? A sticker over the *code*?", "transition": "auto", "sfx": "whoosh", "caption_y": 0.8,
          "camera": cam(1.0, 1.13, (0.5, 0.55), (0.48, 0.53), t=1.4),
          "layers": [plate("mart_till"),
                     ved("mart_till", 1.3, -0.3, [["explain", 0], ["point", 0.6]], look_at=0.3, rig_args=BADGE),
                     {"type": "image", "path": A + "pack.png", "x": 0.22, "y": 0.36, "w": 0.27, "at": 0.3, "enter": "pop",
                      "sfx": "pop", "keys": [{"t": 0, "rot": -6}, {"t": 2.0, "rot": 4}]}]})
# 12. low hero: pick another one
S.append({**P, "say": "Pick *another* one.", "transition": "auto", "caption_y": 0.8, "min_dur": 1.5,
          "camera": cam(1.0, 1.13, (0.5, 0.55), (0.5, 0.52), t=1.4),
          "layers": [plate("mart_low"),
                     ved("mart_low", 0.8, -0.6, [["point", 0], ["crossed", 0.8]], angle="low", angle_amount=0.12),
                     stamp("PICK ANOTHER", "green", at=0.4, y=0.2, size=80)]})
# 13. payoff, wide: Dee checks her card; Sam waves
S.append({**P, "say": "And check the balance *today*,", "transition": "auto", "caption_y": 0.8, "min_dur": 1.6,
          "camera": cam(1.0, 1.13, (0.5, 0.52), (0.42, 0.5), t=1.4),
          "layers": [plate("mart_till"),
                     dict(close_ved([["explain", 0], ["point", 0.5]]), x=0.68, y=0.98, h=1.02, look_at=0.3, rig_args=BADGE),
                     {"type": "image", "path": A + "back0.png", "x": 0.3, "y": 0.32, "w": 0.36, "at": 0.3,
                      "enter": "pop", "sfx": "pop", "keys": [{"t": 0, "rot": -4}, {"t": 2.0, "rot": 3}]}]})
# 14. payoff, wide: Dee cheers; Sam waves
S.append({**P, "say": "before someone else does.", "transition": "auto", "caption_y": 0.8,
          "min_dur": 1.8, "pad": 0.12, "camera": cam(1.0, 1.13, (0.5, 0.55), (0.5, 0.55), t=1.4),
          "layers": [plate("mart_wide"),
                     person("mart_wide", "dee", -1.2, 0.6, [["hold", 0], ["cheer", 1.0]], hops=[[1.1, 0.05]]),
                     person("mart_wide", "sam", 1.3, 0.4, [["idle", 0], ["wave", 0.8]]),
                     ved("mart_wide", 0.2, -1.4, [["warm", 0], ["smirk", 0.9]], look_at=0.5)]})

SRC = ["https://fortune.com/2026/12/22/gift-card-scams-record-losses-ftc-2026/",
       "https://www.moneytalksnews.com/gift-card-scheme-took-an-estimated-million-from-shoppers-in-texas-in-protect-yourself-this-holiday-season/",
       "https://www.aarp.org/money/scams-fraud/gift-card/",
       "https://abc7ny.com/post/gift-card-draining-scams-how-protect-during-holidays-7-side/20190158/"]
job = {"id": ID, "title": "Your gift card can be emptied before you open it 🎁",
       "description": "A sealed gift card off a store rack can be empty before anyone opens it. It's called card draining: "
                      "thieves take cards off the rack, record the numbers and put them back. When a shopper buys one and "
                      "the cashier loads it, the money belongs to whoever has the number, and it is often drained before "
                      "the gift is even unwrapped. In Texas, investigators charged three men in a scheme they estimated "
                      "took about $14 million from shoppers. In an AARP survey, 35% of US adults said they had given or "
                      "received a gift card with no money on it this year. Look for torn or re-glued packs and stickers "
                      "over the code, buy cards kept behind the counter, keep the receipt, and check the balance soon. "
                      "If a card was drained, call the card's issuer right away and report it at ReportFraud.ftc.gov.\n\n"
                      "Sources: Fortune, 'Gift card scams hit record losses' (Dec 22, 2026, FTC and AARP data); Money Talks "
                      "News, 'Gift card scheme took an estimated $14 million from shoppers in Texas'; AARP, gift card "
                      "scams; ABC7 New York, gift card draining.\n"
                      "All art is our own original illustration; every store and card shown is fictional.",
       "tags": ["gift card scam", "gift card draining", "gift card fraud", "scam awareness", "christmas gift cards",
                "consumer tips", "money", "explained", "true crime", "shopping"],
       "hashtags": ["#scamawareness", "#giftcards"],
       "instagram": {"hashtags": ["#money", "#giftcards", "#scamawareness", "#fraudprevention", "#explained"]},
       "meta": {"format": "myth-bust",
                "topic": "gift card draining: thieves take cards off store racks, record the numbers and put them back; "
                         "when the cashier loads the card, the money belongs to whoever has the number, often drained "
                         "before the gift is unwrapped (FTC via Fortune); Texas investigators estimated one crew took "
                         "$14M (Dec 2025); AARP 2026: 35% of US adults gave or got an empty card; signs: torn or "
                         "re-glued pack, sticker over the code; payoff 'check the balance today, before someone else does'",
                "hook": "myth-bust",
                "idea_source": "trending (the day after Christmas: millions of gift cards just opened; Fortune 22 Dec "
                               "on record gift-card scam losses) + a thing in the viewer's own hand (insights 12-20); "
                               "lane dark side of the real world, told as consumer documentary, no method beyond the "
                               "FTC's public description",
                "lane": "dark side of the real world", "role": "project lead",
                "explain": "case file as a stand-up ticket (the empty card -> how it happens -> how often -> what to check)",
                "role_visual": "Project-lead Ved wears a lanyard badge and runs the morning stand-up at CORNER MART: he "
                               "walks in, names 'ticket #1226: the empty card' on a hud chip, and assigns the checks "
                               "to shopper Dee and cashier Sam",
                "styles": ["blender-3d", "mart-plates", "mart-night-plates", "treat:newsreel", "treat:blueprint", "RS-04", "crowd",
                           "hud", "stamp", "props", "comic"],
                "characters": ["ved", "extra"],
                "overrides": "Ved speaks at 1.3x (job voice speed) to meet the 2.6 words/s bar; the house teal/amber grade switched on for this video (contrast 0.96) so Ved's white shirt doesn't clip in close-ups",
                "sources": SRC,
                "humour": {"trend": "the 2026 SpongeBob caption 'she had no idea they was gonna play in her face' (CNN's "
                                    "memes of the year, 19 Dec 2026), redrawn as our own text card about the drained "
                                    "card (no screenshot)", "beat": "deadpan", "scene": 10},
                "claims": [
                    {"claim": "card draining: numbers recorded off rack cards, drained after the shopper loads them", "tag": "PROVEN", "source": SRC[0]},
                    {"claim": "Texas investigators estimated one scheme took $14M (charges, Dec 2025)", "tag": "PROVEN", "source": SRC[1]},
                    {"claim": "35% of US adults gave or received a gift card with no money on it in 2026 (AARP)", "tag": "PROVEN", "source": SRC[0]},
                    {"claim": "tampering signs: torn, re-glued packs, stickers over the PIN", "tag": "PROVEN", "source": SRC[1]},
                    {"claim": "the store, cards and glowing-number shot are illustrations", "tag": "ILLUSTRATIVE", "source": ""}]},
       "thumbnail": {"title": "ALREADY *EMPTY*", "title_y": 0.2, "title_size": 150, "max_w": 0.95, "blur": 4,
                     "glow": "#ffd7a0", "glow_x": 0.5, "glow_y": 0.55, "glow_strength": 1.0, "bg_saturation": 1.2,
                     "tint": ["#3a1c5a", "#ff8a4a"], "tint_amount": 0.18,
                     "bg": [{"type": "image", "path": A + "plate_mart_rack.png", "x": 0.5, "y": 0.5, "w": 1.15, "enter": "none"}],
                     "fg": [{"type": "character", "id": "ved", "pose": "surprised", "x": 0.66, "y": 0.95, "h": 0.95, "enter": "none",
                             "acting": "none", "talk": False, "ground": False, "allow_outside_safe": True},
                            {"type": "image", "path": A + "back0.png", "x": 0.3, "y": 0.6, "w": 0.48, "enter": "none"}]},
       "style_override": {"grade": {"enabled": True, "strength": 0.12, "contrast": 0.96}},
       "privacy": "public", "speaker": "ved", "voice": {"speed": 1.3}, "assets_script": J + "assets.py", "scenes": S}
json.dump(job, open(J + "job.json", "w"), indent=1, ensure_ascii=False)
print("scenes", len(S), "words", sum(len(s.get("say", "").split()) for s in S))
for i, s in enumerate(S):
    for L in s["layers"]:
        if L.get("type") == "character" and L.get("ground", True) is not False:
            print(i, L["id"], (L.get("rig_args", {}).get("outfit") or {}).get("top", [""])[0], round(L["x"], 3), round(L["y"], 3), round(L["h"], 3))
