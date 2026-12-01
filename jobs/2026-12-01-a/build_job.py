"""2026-12-01-a: "Christmas lights once cost $300 a string" (wild-story, number-shock hook; US-calendar tie-in: the start
of December / Christmas lights, the review's planned December experiment). Lane: history's wild stories.
Ved's role: an 1880s wireman (electrician) who hand-wires the first electric tree (flat cap, coil of copper wire).
Styles mixed: a NATIVE three.js 3D world (1080x1920, 30 fps, one moving camera) of an 1880s New York parlor whose style
morphs inside the picture: candle-lit real -> navy wiring blueprint with glowing grid -> real again with 80 red/white/blue
bulbs on a spinning tree (owner's live-style-change rule, 2026-12-01); Ved stands in it as a lit, lip-synced standee.
Then a NumberSlam motion clip, the RS-07 Chalk look (rental price board), hud chips + eqbar, a cream newspaper card with
a stamp, the comic beat.
Facts (verified 2026-12-01; sources in meta):
- Dec 22, 1882: Edward H. Johnson (Edison's partner / associate) hand-wired 80 red, white and blue bulbs onto a tree on a
  revolving box in his Manhattan home; a Detroit Post and Tribune reporter wrote it up; local papers ignored it, seeing it
  as a publicity stunt (Wikipedia, History.com, Smithsonian, IEEE Spectrum, Mental Floss).
- Candles: lit once a year for at most an hour, with pails of water and bags of sand standing by (Mental Floss).
- High society spent as much as $300 per tree to hire electricians (History.com).
- 1903: GE's pre-wired strings sold for $12, more than $300 in today's dollars (Mental Floss; Smithsonian ~$325-350).
- Stores rented lights for the season for $1.50 (History.com, Mental Floss).
- Today an estimated 150 million light sets are sold in America each year (Smithsonian, Wikipedia).
Run: python jobs/2026-12-01-a/build_job.py   (after world/timing.json exists it fills in the world offsets)
"""
import json, os, sys
sys.path.insert(0, os.getcwd())

ID = "2026-12-01-a"
J = f"jobs/{ID}/"
A = J + "assets/"
TIMING = J + "world/timing.json"
WORLD = A + "world.mp4"
WORLD_SCENES = [2, 3, 4, 5, 6]          # scenes played from the one continuous native 3D world clip
offs = {}
if os.path.exists(TIMING):
    tm = json.load(open(TIMING))
    acc = 0.0
    for i in WORLD_SCENES:
        offs[i] = round(acc, 4)
        acc += tm["dur"][i]

OUT = {"banker": {"skin": "#f0c8a8", "hat": ["bowler", "#25262b"], "top": ["#34425c", "jacket"], "tie": "#c0392b",
                  "bottom": ["#25262b", "trousers"], "shoes": "#1a1a1a"},
       "lady": {"skin": "#c98e6a", "hair": ["#3a2418", "bun"], "top": ["#7a1f3d", "dress"], "necklace": "#f4c04e",
                "shoes": "#2a1a12"}}
CAP = {"wear": "cap"}


def plate(name, blur=0, **k):
    return {"type": "image", "path": A + f"plate_{name}.png", "x": 0.5, "y": 0.5, "w": 1.0, "enter": "none", "blur": blur, **k}


def world(i):
    return {"type": "video", "path": WORLD, "from": offs.get(i, 0.0), "x": 0.5, "y": 0.5, "w": 1.0, "h": 1.0, "enter": "none"}


def motion(comp, props, x=0.5, y=0.5, w=1.0, h=1.0, at_=0.0, **k):
    return {"type": "motion", "comp": comp, "props": props, "x": x, "y": y, "w": w, "h": h, "at": at_, "enter": "none", **k}


def txt(t, y, size=92, **k):
    return {"type": "text", "text": t, "font": "display", "x": 0.5, "y": y, "size": size, "max_w": 0.88,
            "stroke": "#0b0f12", "stroke_width": 7, **k}


def hud(label, tone, at=0.4, y=0.13, **k):
    return {"type": "hud", "label": label, "x": 0.5, "y": y, "at": at, "enter": "pop", "sfx": "click",
            "sfx_gain": 0.5, "tone": tone, "indian": False, **k}


def tag(t, y=0.2, at=0.5, x=0.5):
    return {"type": "tag", "text": t, "x": x, "y": y, "at": at, "size": 50}


class _Dummy:
    def place(self, *a, **k):
        return {"x": 0.5, "y": 0.68, "h": 0.4}


def stage():
    from autopilot.stage import Stage
    return Stage(A + "plate_parlor_wide.json") if os.path.exists(A + "plate_parlor_wide.json") else _Dummy()


def ved_at(wx, wy, acting, **k):
    p = stage().place(wx, wy, "ved")
    return {"type": "character", "id": "ved", "pose": acting[0][0], "x": p["x"], "y": p["y"], "h": p["h"], "enter": "none",
            "acting": acting, "allow_outside_safe": True, **k}


def person(who, wx, wy, acting, **k):
    p = stage().place(wx, wy, "extra")
    return {"type": "character", "id": "extra", "pose": acting[0][0], "x": p["x"], "y": p["y"], "h": p["h"],
            "enter": "none", "acting": acting, "talk": False, "rig_args": {"outfit": OUT[who]}, "allow_outside_safe": True, **k}


def close_ved(acting, **k):
    return {"type": "character", "id": "ved", "pose": acting[0][0], "x": 0.5, "y": 0.8, "h": 1.06, "enter": "none",
            "acting": acting, "ground": False, "allow_outside_safe": True, **k}


NEWS = ("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 600 420'>"
        "<rect x='6' y='6' width='588' height='408' rx='10' fill='#f3ead6' stroke='#c9b68f' stroke-width='4'/>"
        "<text x='300' y='62' font-family='DM Serif Display, serif' font-size='44' text-anchor='middle' fill='#2b2118'>THE DAILY GAZETTE</text>"
        "<rect x='40' y='80' width='520' height='4' fill='#2b2118'/>"
        "<text x='300' y='126' font-family='DM Serif Display, serif' font-size='26' text-anchor='middle' fill='#5b4a36'>NEW YORK, DECEMBER 1882</text>"
        "<text x='300' y='190' font-family='DM Serif Display, serif' font-size='40' text-anchor='middle' fill='#2b2118'>A TREE OF EIGHTY</text>"
        "<text x='300' y='236' font-family='DM Serif Display, serif' font-size='40' text-anchor='middle' fill='#2b2118'>ELECTRIC LAMPS?</text>"
        + "".join(f"<rect x='{x}' y='{y}' width='{w}' height='10' rx='4' fill='#cbbd9c'/>"
                  for x, y, w in ((60, 280, 230), (310, 280, 230), (60, 304, 210), (310, 304, 230), (60, 328, 230),
                                  (310, 328, 190), (60, 352, 160), (310, 352, 230)))
        + "</svg>")

COIL = ("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 300 300'>"
        + "".join(f"<ellipse cx='150' cy='{140 + i * 7}' rx='{96 - i}' ry='46' fill='none' stroke='{c}' stroke-width='9'/>"
                  for i, c in enumerate(["#b8662a", "#d98a3d", "#b8662a", "#e6a05a", "#b8662a", "#d98a3d"]))
        + "<rect x='138' y='60' width='24' height='40' rx='6' fill='#3a3f55'/></svg>")

S = []
# 0. hook: the price at frame 0, Ved close in the lit parlor
S.append({"say": "In nineteen-oh-three, Christmas lights cost *twelve* bucks a string.",
          "caption": "In 1903, Christmas lights cost *twelve* bucks a string.",
          "caption_y": 0.74,
          "camera": {"keys": [{"t": 0, "zoom": 1.0, "focus": [0.5, 0.5]}, {"t": 3.4, "zoom": 1.1, "focus": [0.5, 0.46]}]},
          "layers": [plate("parlor_close", blur=10, keys=[{"t": 0, "scale": 1.08}, {"t": 4.0, "scale": 1.16}]),
                     close_ved([["surprised", 0], ["explain", 1.2], ["point", 2.4]], x=0.62, y=0.95, h=0.9),
                     txt("*$12* LIGHTS", 0.13, 132, enter="none"),
                     tag("GE STRING, 1903", y=0.22, at=0.7, x=0.42)]})
# 1. NumberSlam: what that is today
S.append({"say": "That's over *three hundred* today.",
          "caption_y": 0.78, 
          "layers": [plate("parlor_wide", blur=18, keys=[{"t": 0, "scale": 1.2}, {"t": 2.6, "scale": 1.12}]),
                     motion("NumberSlam", {"text": "$300+", "label": "IN TODAY'S MONEY", "y": 0.42, "roll": 0.7})]})
# 2-6. the native 3D world: candles -> blueprint -> 80 electric bulbs on a spinning tree (one camera, one clip)
S.append({"say": "Before that, trees burned *real candles*,",
          "caption_y": 0.76, "jcut": 0.0,
          "layers": [world(2), tag("1880s: REAL CANDLES", y=0.16, at=0.4)]})
S.append({"say": "lit an hour, tops, water buckets *ready*.",
          "transition": "cut", "caption_y": 0.76,
          "layers": [world(3), tag("PROVEN: WATER ON STANDBY", y=0.16, at=0.5)]})
S.append({"say": "Then in eighteen eighty-two,", "caption": "Then in *1882*,",
          "transition": "cut", "caption_y": 0.76, 
          "layers": [world(4), txt("*1882*", 0.14, 120, enter="pop", at=0.15, sfx="whoosh")]})
S.append({"say": "Edison's partner hand-wired *eighty* bulbs,",
          "transition": "cut", "caption_y": 0.76,
          "layers": [world(5), hud("bulbs on the tree", "blue", at=0.35, y=0.155, steps=[[0.35, 0], [1.8, 80]])]})
S.append({"say": "red, white and blue, on a *spinning* tree.",
          "transition": "cut", "caption_y": 0.76, 
          "layers": [world(6), tag("PROVEN: E.H. JOHNSON, 1882", y=0.155, at=0.5)]})
# 7. the newspaper card + stamp
S.append({"say": "Most papers ignored it as a publicity *stunt*.",
          "caption_y": 0.76,
          "camera": {"keys": [{"t": 0, "zoom": 1.06, "focus": [0.5, 0.45]}, {"t": 3.0, "zoom": 1.0, "focus": [0.5, 0.5]}]},
          "layers": [plate("parlor_wide", blur=14, keys=[{"t": 0, "scale": 1.14}, {"t": 3.2, "scale": 1.2}]),
                     {"type": "image", "svg": NEWS, "x": 0.5, "y": 0.34, "w": 0.84, "enter": "none",
                      "keys": [{"t": 0, "y": 0.6, "rot": -14, "opacity": 0}, {"t": 0.45, "y": 0.34, "rot": -3, "opacity": 1, "ease": "back"},
                               {"t": 3.2, "y": 0.33, "rot": -1}], "sfx": "paper"},
                     {"type": "stamp", "text": "PUBLICITY STUNT?", "tone": "red", "angle": -8, "size": 66, "x": 0.5,
                      "y": 0.43, "at": 1.5, "sfx": "thud"}]})
# 8. comic beat: Ved side-eye cut-away (US meme rising this week: the "It's time" Christmas-season kickoff)
S.append({"dur": 1.25, "captions": False,
          "layers": [plate("parlor_close", blur=8, keys=[{"t": 0, "scale": 1.15}]),
                     dict(close_ved([["side_eye", 0]]), acting="none")],
          "beat": {"kind": "side_eye", "at": 0.05, "dur": 0.95, "who": "ved",
                   "text": "Edison's partner, Dec 1882: *it's time*", "text_y": 0.2, "sfx": "scratch"}})
# 9. the wireman's bill: rich families paid electricians (Ved in his cap, the couple, a coil of wire)
S.append({"say": "The rich paid electricians up to *three hundred* bucks per tree.",
          "caption_y": 0.78,
          "camera": {"keys": [{"t": 0, "zoom": 1.0, "focus": [0.5, 0.5]}, {"t": 3.6, "zoom": 1.08, "focus": [0.46, 0.52]}]},
          "layers": [plate("parlor_wide"),
                     person("banker", -0.8, 0.3, [["idle", 0], ["give", 1.6]]),
                     person("lady", -0.35, 0.8, [["idle", 0], ["surprised", 1.8]]),
                     ved_at(0.72, 0.3, [["explain", 0], ["point", 1.7], ["smirk", 2.8]]),
                     {"type": "image", "svg": COIL, "x": 0.6, "y": 0.7, "w": 0.16, "at": 0.3, "enter": "pop", "sfx": "pop"},
                     hud("wiring one tree", "gold", at=0.4, y=0.155, prefix="$", steps=[[0.4, 0], [2.0, 300]])]})
# 10. RS-07 chalk: the rental board
S.append({"say": "So stores *rented* strings,",
          "transition": "zoom", "caption_y": 0.8,
          "layers": [{"type": "look", "look": "RS-07", "x": 0.5, "y": 0.54, "w": 1.0, "h": 0.92, "at": 0.0,
                      "props": {"title": "LIGHTS FOR RENT", "lines": ["BUY: $12", "@y:RENT: $1.50 / SEASON"],
                                "answer": "RENTED!"}}]})
# 10b. Ved close in his cap: the rental price ticks
S.append({"say": "a dollar fifty a *season*.",
          "caption_y": 0.78,
          "camera": {"keys": [{"t": 0, "zoom": 1.1, "focus": [0.5, 0.45]}, {"t": 2.0, "zoom": 1.0, "focus": [0.5, 0.5]}]},
          "layers": [plate("parlor_close", blur=10, keys=[{"t": 0, "scale": 1.12}, {"t": 2.2, "scale": 1.2}]),
                     close_ved([["explain", 0], ["smirk", 1.0]], x=0.6, y=0.95, h=0.9),
                     hud("rent, per season", "gold", at=0.2, y=0.155, prefix="$", steps=[[0.2, 12.0], [1.2, 1.5]], decimals=2)]})
# 11. today: 150 million sets a year
S.append({"say": "Now Americans buy a hundred fifty *million* sets a year.",
          "caption": "Now Americans buy *150 million* sets a year.",
          "caption_y": 0.78,
          "camera": {"keys": [{"t": 0, "zoom": 1.12, "focus": [0.5, 0.48]}, {"t": 3.4, "zoom": 1.0, "focus": [0.5, 0.5]}]},
          "layers": [plate("parlor_low", keys=[{"t": 0, "scale": 1.0}, {"t": 3.6, "scale": 1.06}]),
                     hud("light sets sold per year, US", "green", at=0.3, y=0.155,
                         steps=[[0.3, 0], [2.2, 150000000]]),
                     {"type": "eqbar", "x": 0.5, "y": 0.265, "tone": "green",
                      "keys": [[0.8, "1882: 1 tree"], [2.0, "today: *150,000,000* sets"]]}]})
# 12. payoff (loops to the $12 opening)
S.append({"say": "Respect your tangled lights.",
          "caption_y": 0.76,
          "camera": {"keys": [{"t": 0, "zoom": 1.08, "focus": [0.5, 0.48]}, {"t": 2.0, "zoom": 1.0, "focus": [0.5, 0.5]}]},
          "layers": [plate("parlor_wide"),
                     ved_at(0.75, 0.35, [["crossed", 0], ["point", 0.8]]),
                     {"type": "stamp", "text": "RESPECT THE TANGLE", "tone": "green", "angle": -6, "size": 66, "x": 0.5,
                      "y": 0.14, "at": 0.4, "sfx": "thud"}]})
S.append({"say": "Somebody once *rented* those.",
          "caption_y": 0.76,
          "camera": {"keys": [{"t": 0, "zoom": 1.0, "focus": [0.5, 0.5]}, {"t": 2.2, "zoom": 1.1, "focus": [0.5, 0.46]}]},
          "layers": [plate("parlor_close", blur=8, keys=[{"t": 0, "scale": 1.1}, {"t": 2.4, "scale": 1.18}]),
                     close_ved([["smirk", 0], ["side_eye", 1.2]], x=0.58, y=0.95, h=0.9),
                     txt("*$1.50* A SEASON", 0.13, 110, enter="pop", at=0.2)]})

SRC = ["https://www.history.com/articles/electric-christmas-tree-lights",
       "https://www.smithsonianmag.com/history/untangling-history-christmas-lights-180961140/",
       "https://spectrum.ieee.org/history-electric-christmas-lights",
       "https://www.mentalfloss.com/holidays/christmas/edison-leds-brief-history-christmas-tree-lights",
       "https://en.wikipedia.org/wiki/Christmas_lights"]
job = {"id": ID, "title": "Christmas lights once cost $300 a string 🎄",
       "description": "In 1903 a pre-wired string of Christmas lights cost $12, more than $300 in today's money. Before "
                      "that, trees carried real candles, lit for an hour at most with buckets of water and sand standing by. "
                      "On December 22, 1882, Edward H. Johnson, Thomas Edison's partner, hand-wired 80 red, white and blue "
                      "bulbs onto a tree that turned on a revolving box in his Manhattan home; most papers ignored it as a "
                      "publicity stunt. Wealthy families paid electricians as much as $300 to wire a single tree, and "
                      "department stores rented strings for the season for $1.50. Today an estimated 150 million light "
                      "sets are sold in America every year.\n\n"
                      "Sources: History.com (Christopher Klein); Smithsonian Magazine, 'Untangling the History of "
                      "Christmas Lights'; IEEE Spectrum (Allison Marsh, 2021); Mental Floss; Wikipedia, Christmas lights.",
       "tags": ["christmas lights", "christmas tree", "history", "Edison", "Edward Johnson", "inflation", "holiday history",
                "christmas facts", "explained", "science"],
       "hashtags": ["#christmas", "#history"],
       "instagram": {"hashtags": ["#history", "#christmaslights", "#christmasfacts", "#historyfacts", "#explained"]},
       "meta": {"format": "wild-story",
                "topic": "the history of Christmas lights: candles lit an hour max with water buckets ready; Dec 1882 "
                         "Edward H. Johnson (Edison's partner) hand-wired 80 red/white/blue bulbs on a revolving tree in "
                         "Manhattan, papers saw a publicity stunt; high society paid electricians up to $300 per tree; 1903 GE "
                         "pre-wired string $12 (>$300 today); stores rented them for $1.50 a season; ~150 million sets sold "
                         "in the US each year today",
                "hook": "number-shock",
                "idea_source": "trending (first week of December, Christmas lights going up; the review's planned "
                               "December US tie-in) + viral-shaped (a price shock everyone can picture); lane history's wild stories",
                "lane": "history's wild stories", "role": "wireman (1880s electrician)", "explain": "timeline",
                "role_visual": "Ved as an 1880s wireman: he stands as a standee beside the tree while its 80 bulbs are hand-wired "
                               "on a glowing wiring blueprint, then presents the $300 wiring bill to a rich couple with a coil of copper wire",
                "styles": ["native-3d-world", "style-morph (candle -> blueprint -> electric)", "ved-standee", "NumberSlam",
                           "parlor-plates", "RS-07", "hud", "eqbar", "news-card", "stamp", "tag", "comic"],
                "characters": ["ved", "extra"],
                "sources": SRC,
                "humour": {"trend": "the 'It's time' Christmas-season kickoff meme (rising now on US TikTok/Reels as "
                                    "December starts), as a text card only: Johnson declaring the season 144 years early",
                           "beat": "side_eye", "scene": 8},
                "claims": [
                    {"claim": "In 1903 GE's pre-wired strings cost $12, more than $300 in today's dollars", "tag": "PROVEN", "source": SRC[3]},
                    {"claim": "candles were lit at most an hour with pails of water and sand standing by", "tag": "PROVEN", "source": SRC[3]},
                    {"claim": "Dec 1882: Edward H. Johnson hand-wired 80 red, white and blue bulbs on a revolving tree", "tag": "PROVEN", "source": SRC[0]},
                    {"claim": "local papers ignored it as a publicity stunt", "tag": "PROVEN", "source": SRC[4]},
                    {"claim": "high society paid up to $300 per tree to hire electricians", "tag": "PROVEN", "source": SRC[0]},
                    {"claim": "stores rented strings for the season for $1.50", "tag": "PROVEN", "source": SRC[0]},
                    {"claim": "about 150 million light sets are sold in America each year", "tag": "PROVEN", "source": SRC[1]}]},
       "thumbnail": {"title": "*$300* LIGHTS?", "title_y": 0.2, "title_size": 150, "max_w": 0.95, "blur": 4,
                     "glow": "#ffcf7a", "glow_x": 0.5, "glow_y": 0.5, "glow_strength": 1.1, "bg_saturation": 1.2,
                     "tint": ["#3a0f1a", "#1f5a3a"], "tint_amount": 0.2,
                     "bg": [{"type": "image", "path": A + "plate_parlor_wide.png", "x": 0.5, "y": 0.5, "w": 1.15, "enter": "none"}],
                     "fg": [{"type": "character", "id": "ved", "pose": "surprised", "x": 0.62, "y": 0.95, "h": 0.95, "enter": "none",
                             "acting": "none", "talk": False, "ground": False, "allow_outside_safe": True}]},
       "privacy": "public", "speaker": "ved", "style_override": {"scene_pad": 0.0, "scene_lead": 0.0}, "scenes": S}
json.dump(job, open(J + "job.json", "w"), indent=1, ensure_ascii=False)
print("scenes", len(S), "world offsets", offs)
