"""2027-01-01-m1: why toast lands butter-side down. Owner-requested manual video: Ved fully in 3D (Blender), one-off.
Facts (checked 2027-01-01): almost 10,000 drops by UK school children in 2001, 62% butter-side down; slices marked only with a
"B" also landed B-down more often than chance (R. Matthews, Sunday Telegraph 2001-05-27); the toast tips off the edge, spins, and
a normal table allows about half a turn; about 3 m / 10 ft is needed for a full turn; table height follows human height
(R. Matthews, Eur. J. Phys. 16, 172, 1995; Ig Nobel Prize 1996)."""
import json, os, sys
J = "jobs/2027-01-01-m1/"
V = lambda i: {"type": "video", "path": J + f"assets/shot_s{i:02d}.mp4", "x": .5, "y": .5, "w": 1.0, "h": 1.0, "enter": "none"}
L = [("Your toast *hates* you.", {}), ("Butter side down. *Again*.", {}),
     ("School kids dropped nearly ten thousand slices to *test* it.", {}),
     ("Sixty-two percent landed on the *butter*.", {}),
     ("So, we blame the butter.", {}), ("But scrape it off, and it still *happens*.", {}),
     ("[slow] The real criminal is your *table*.", {"role": "reveal"}),
     ("The toast tips over the edge, and starts to *spin*.", {}),
     ("But the floor shows up after just *half* a turn.", {}),
     ("", {"dur": 1.3, "captions": False}),
     ("So build a table ten feet *tall*.", {}), ("Now it spins all the way *around*.", {}), ("So it lands butter side *up*.", {}),
     ("Your toast doesn't *hate* you.", {}), ("You're just too *short*.", {})]
X = {3: [{"type": "hud", "label": "BUTTER-SIDE DOWN", "x": .72, "y": .165, "at": .25, "enter": "pop", "sfx": "none", "tone": "gold", "text": "62%", "indian": False}],
     6: [{"type": "stamp", "text": "GUILTY", "x": .6, "y": .19, "at": 2.0, "sfx": "stamp"}],
     8: [{"type": "hud", "label": "NORMAL TABLE", "x": .64, "y": .15, "at": .9, "enter": "pop", "sfx": "none", "tone": "red", "text": "HALF A TURN", "indian": False}],
     11: [{"type": "hud", "label": "10-FOOT TABLE", "x": .5, "y": .155, "at": .5, "enter": "pop", "sfx": "none", "tone": "green", "text": "FULL TURN", "indian": False}]}
timing = "--timing" in sys.argv
sc = []
for i, (say, kw) in enumerate(L):
    s = {"pad": .08, "lead": .04, "say": say, "caption_y": .8, "layers": [] if timing else [V(i)] + X.get(i, []), **kw}
    if i and not timing: s["transition"] = "cut"; s["sfx"] = "none"
    sc.append(s)
src = ["https://doi.org/10.1088/0143-0807/16/4/005", "https://en.wikipedia.org/wiki/Buttered_toast_phenomenon", "https://www.sciencefocus.com/science/why-does-toast-often-land-butter-side-down"]
job = {"id": "2027-01-01-m1", "title": "Your toast doesn't hate you. You're too short 🍞",
 "description": "Why does toast land butter-side down? In 2001, UK school children dropped nearly 10,000 slices: 62% landed butter-side down. It isn't the butter: slices marked only with a letter B did it too. Toast tips off the edge, starts to spin, and a normal table only gives it time for about half a turn. At around 10 feet it would make a full turn and land butter-side up, and tables are as tall as they are because we are as tall as we are (physicist Robert Matthews, Ig Nobel Prize 1996).\n\nSources: R. A. J. Matthews, European Journal of Physics 16, 172 (1995); R. Matthews, Sunday Telegraph (27 May 2001); BBC Science Focus.",
 "tags": ["toast", "butter side down", "murphys law", "physics", "gravity", "ig nobel", "science", "explained", "3d animation"], "hashtags": ["#science", "#physics"],
 "instagram": {"hashtags": ["#science", "#physics", "#toast", "#murphyslaw", "#explained"]}, "music": {"volume": .11}, "privacy": "private", "speaker": "ved", "scenes": sc,
 "meta": {"format": "big-question", "topic": "why toast lands butter-side down", "hook": "contradiction", "idea_source": "viral-shaped + unique", "lane": "everyday mechanisms", "role": "detective", "explain": "experiment",
  "role_visual": "a crime-scene kitchen: chalk outline round the toast, evidence marker, magnifying glass", "styles": ["blender-3d-clay", "hud", "stamp"], "characters": ["ved"], "no_cast": "one-man kitchen case",
  "sources": src, "overrides": "owner asked for Ved fully in 3D (Blender) for this video only", "humour": {"trend": "timeless dry reaction", "beat": "deadpan", "scene": 9},
  "claims": [{"claim": "62% of nearly 10,000 drops", "tag": "PROVEN", "source": src[2]}, {"claim": "about 10 ft for a full turn", "tag": "PROVEN", "source": src[1]}]}}
json.dump(job, open(J + "job.json", "w"), indent=1, ensure_ascii=False)
