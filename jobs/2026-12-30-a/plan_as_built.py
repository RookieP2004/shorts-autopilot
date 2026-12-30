"""Rewrite plan.json one beat per scene with the styles actually built (lesson 12-26/12-27)."""
import json
J = "jobs/2026-12-30-a/"
job = json.load(open(J + "job.json"))
plan = json.load(open(J + "plan.json"))
tmpl = plan["beats"][0]
W = {"oil": ("codeanim:living-oil-paint", "Living Oil Paint: the coast in oriented strokes with impasto light", "painted",
             "70 million years ago and today, the same coast: a painted past reads as deep time, the loop returns to it"),
     "pencil": ("lemo:colored-pencil", "Coloured-pencil naturalist's field journal", "layered-paper",
                "a fossil studied by a field scientist: hatching, graphite outline, handwritten notes"),
     "cosmos": ("explainer:kurzgesagt-cosmos", "Flat-vector space (Kurzgesagt-style grammar, our own drawing)", "flat-graphic",
                "the mechanism needs a clean diagram from above the pole: flat bodies, one light, arrows"),
     "laser": ("codeanim:light-painting", "Light painting: a long exposure at a mountain observatory", "emissive",
               "the measurement is light itself: star trails and a laser drawn as glowing strokes"),
     "graph": ("house:graph", "/graph minimal line graph", "flat-graphic", "one number through deep time"),
     "beat": ("codeanim:light-painting", "Ved's flat 2D side-eye over the defocused light-painting plate", "flat-graphic", "comic beat: a character cut-away, lit flat")}
import sys; sys.path.insert(0, J)
from script import LINES
beats = []
for i, (w, say, _) in enumerate(LINES):
    sid, name, kind, why = W[w]
    if i == 3:
        name, why = name + " + treat:halftone with Ved", "Ved changes style with the journal"
    b = json.loads(json.dumps(tmpl))
    b.update(role="scene", purpose=f"scene {i}", line=say or "comic beat: side-eye", mood="", hot_words=[],
             built_as="rewritten after the build, one beat per scene (lesson 12-26)")
    b["style"] = {"id": sid, "name": name, "source": "Style Atlas", "why": why}
    b["light"]["kind"] = kind
    b["light"]["techniques"] = {"painted": ["Impasto relief light"], "layered-paper": ["Paper tooth, hatching"], "emissive": ["Emission + bloom"],
                                "flat-graphic": []}[kind]
    beats.append(b)
plan["beats"] = beats
plan["styles_chosen"] = {k: v[0] for k, v in W.items()}
json.dump(plan, open(J + "plan.json", "w"), indent=1)
print("beats", len(beats))
