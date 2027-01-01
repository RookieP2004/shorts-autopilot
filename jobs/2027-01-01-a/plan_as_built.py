"""Rewrite plan.json one beat per scene with the styles actually built (lesson 12-26/12-27)."""
import json
J = "jobs/2027-01-01-a/"
job = json.load(open(J + "job.json"))
plan = json.load(open(J + "plan.json"))
tmpl = plan["beats"][0]
W = {"poster": ("cpp:517", "Sachplakat object poster: one huge glass in flat colour fields on litho paper", "flat-graphic",
                "the myth is an object (a glass of water), so an object poster; New Year's morning, JAN 1"),
     "glass": ("lemo:stained-glass", "Backlit stained-glass body window, leading along the figure", "emissive",
               "the mechanism as an old sacred body diagram: light through glass shows what switches off"),
     "micro": ("lemo:microscope", "Bright-field microscope slide: red cells, lilac white cells, cytokine specks", "flat-graphic",
               "the real fight is cellular: a slide is where you watch it"),
     "versus": ("house:versus", "/versus split screen, two studios, counters", "flat-graphic", "bourbon vs vodka, 37x vs 1x"),
     "beat": ("cpp:517", "Ved's flat 2D side-eye over the poster plate", "flat-graphic", "comic beat: a character cut-away")}
import sys; sys.path.insert(0, J)
from script import LINES
beats = []
for i, (w, say, _) in enumerate(LINES):
    sid, name, kind, why = W[w]
    if i == 14:
        name, why = name + " + treat:silent with Ved", "a silent-film gag card for the comic beat"
        kind = "film-archival"
    b = json.loads(json.dumps(tmpl))
    b.update(role="scene", purpose=f"scene {i}", line=say or "comic beat: side-eye", mood="", hot_words=(["golden hour"] if w == "poster" else []),
             built_as="rewritten after the build, one beat per scene (lesson 12-26)")
    b["style"] = {"id": sid, "name": name, "source": "Style Atlas", "why": why}
    b["light"]["kind"] = kind
    b["light"]["techniques"] = {"painted": ["Impasto relief light"], "layered-paper": ["Paper tooth, hatching"], "emissive": ["Emission + bloom"],
                                "flat-graphic": [], "film-archival": ["Film grain"]}[kind]
    beats.append(b)
plan["beats"] = beats
plan["styles_chosen"] = {k: v[0] for k, v in W.items()}
json.dump(plan, open(J + "plan.json", "w"), indent=1)
print("beats", len(beats))
