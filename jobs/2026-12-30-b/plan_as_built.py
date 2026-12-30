"""plan.json one beat per scene with the styles actually built (lesson 12-26/12-27), so graphcheck judges each shot by
its own light: the shadow play is lamp light through dyed hide (layered-paper), the deep is emissive points."""
import json, sys
J = "jobs/2026-12-30-b/"
sys.path.insert(0, J)
from script import LINES
tmpl = json.load(open("jobs/2026-12-30-a/plan.json"))["beats"][0]
W = {"shadow": ("lemo:shadow-puppet", "Shadow Puppetry: translucent dyed-hide puppets on a lamp-lit cloth", "layered-paper",
                "the world above, of people who lie: carved hide, lamp light, violence only as shadow"),
     "deep": ("lemo:firefly-pointillism", "Firefly Pointillism: everything made of soft points of living light", "emissive",
              "the deep, of the light-makers who remember: points gather into creatures, a city, a face")}
beats = []
for i, (w, who, say, _) in enumerate(LINES):
    sid, name, kind, why = W[w]
    b = json.loads(json.dumps(tmpl))
    b.update(role="scene", purpose=f"scene {i}", line=say, mood="", hot_words=[],
             built_as="rewritten after the build, one beat per scene (lesson 12-26)")
    b["style"] = {"id": sid, "name": name, "source": "Style Atlas (lemo)", "why": why}
    b["light"]["kind"] = kind
    b["light"]["techniques"] = {"layered-paper": ["Lamp light through carved hide"], "emissive": ["Emission + bloom"]}[kind]
    beats.append(b)
plan = {"idea": "The Drowned Light, part 1 (story pilot)", "beats": beats, "hot_words": [],
        "styles_chosen": {k: v[0] for k, v in W.items()}}
json.dump(plan, open(J + "plan.json", "w"), indent=1)
print("beats", len(beats))
