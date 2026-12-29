"""Rewrite plan.json one beat per scene with the styles actually built (lesson 12-26/12-27)."""
import json
J = "jobs/2026-12-29-a/"
job = json.load(open(J + "job.json"))
plan = json.load(open(J + "plan.json"))
tmpl = plan["beats"][0]
B = {0: ("animated Blender shot (herders' camp, polar night)", "physical-3d", "moving 3D camera onto the hero reindeer"),
     8: ("animated Blender shot inside the eye (illustrative, glow-lit)", "physical-3d", "the mirror squeezing gold -> blue"),
     9: ("animated Blender shot inside the eye (illustrative, glow-lit)", "physical-3d", "gold bounce"),
     10: ("animated Blender shot inside the eye (illustrative, glow-lit)", "physical-3d", "blue scatter"),
     7: ("treat:woodcut over the camp low plate", "layered-paper", "the theory as an old printed engraving"),
     2: ("Blender reindeer cut-out over a blurred camp plate", "physical-3d", "the hero's blue eyes close"),
     14: ("illustrated UV view of the camp (Blender plate)", "physical-3d", "lichen black on UV snow")}
beats = []
for i, sc in enumerate(job["scenes"]):
    name, kind, why = B.get(i, ("Blender plate with Ved / Aila (herders' camp)", "physical-3d", "our own dressed set, home base"))
    b = json.loads(json.dumps(tmpl))
    b.update(role="scene", purpose=f"scene {i}", line=sc.get("say", (sc.get("beat") or {}).get("text", "")), mood="",
             hot_words=[], built_as="rewritten after the build, one beat per scene (lesson 12-26)")
    b["style"] = {"id": "built", "name": name, "source": "RookieP2004/shorts-autopilot", "why": why}
    b["light"]["kind"] = kind
    b["light"]["techniques"] = ["Soft shadows", "Ambient occlusion"] if kind == "physical-3d" else (
        ["Emission + bloom"] if kind == "emissive" else [])
    beats.append(b)
plan["beats"] = beats
json.dump(plan, open(J + "plan.json", "w"), indent=1)
print("beats", len(beats))
