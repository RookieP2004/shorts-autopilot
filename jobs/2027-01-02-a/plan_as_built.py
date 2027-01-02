"""Rewrite plan.json one beat per scene with the styles actually built (lesson 12-26/12-27)."""
import json
import sys
J = "jobs/2027-01-02-a/"
plan = json.load(open(J + "plan.json"))
tmpl = plan["beats"][0]
W = {"book": ("lemo:paper-popup", "Paper pop-up book: cut-paper pieces fold up from the gutter, page flips", "layered-paper",
              "chapters are the idea, so the story of a life as a pop-up book; the JAN 1 calendar is its hero prop"),
     "chalk": ("lemo:chalkboard", "Coach's locker-room chalkboard, chalk drawn stroke by stroke", "painted",
               "Ved is a coach at half-time: the numbers are his play on the board"),
     "iso": ("lemo:iso-infographic", "Isometric picture-book diorama at dawn: the Monday gym and last year's room",
             "flat-graphic", "a Monday morning seen whole, like a dollhouse: the crowd arrives, the old you fades"),
     "beat": ("house:toon", "Ved's side-eye over the out-of-focus board, whole scene as a flat toon (treat:toon)", "flat-graphic",
                  "comic beat: a flat cartoon reaction for the relapse joke")}
sys.path.insert(0, J)
from script import LINES
beats = []
for i, (w, say, _) in enumerate(LINES):
    sid, name, kind, why = W[w]
    b = json.loads(json.dumps(tmpl))
    b.update(role="scene", purpose=f"scene {i}", line=say or "comic beat: side-eye", mood="", hot_words=[],
             built_as="rewritten after the build, one beat per scene (lesson 12-26)")
    b["style"] = {"id": sid, "name": name, "source": "Style Atlas", "why": why}
    b["light"]["kind"] = kind
    b["light"]["techniques"] = {"painted": ["Chalk grain, dust halo"], "layered-paper": ["Paper tooth, soft cast shadows"],
                                "flat-graphic": ["Face shading, window light"]}[kind]
    beats.append(b)
plan["beats"] = beats
plan["styles_chosen"] = {k: v[0] for k, v in W.items()}
json.dump(plan, open(J + "plan.json", "w"), indent=1)
print("beats", len(beats))
