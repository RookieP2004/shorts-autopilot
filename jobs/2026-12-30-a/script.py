"""2026-12-30-a script, written for the ear (method step 2). One scene = one line = one shot.
Each entry: (world, say, extra scene keys). World codes: oil (painted Cretaceous / today's coast),
pencil (naturalist's coloured-pencil journal), cosmos (flat-vector space), laser (light painting), graph (line graph),
beat (the comic cut-away, no speech)."""
LINES = [
    ("oil",    "Seventy million years ago, a day was half an hour *shorter*.", {}),
    ("oil",    "Dinosaurs got twenty-three and a half *hours*.", {}),
    ("pencil", "We know because of a fossil *clam*.", {}),
    ("pencil", "It grew a new layer every *day*.", {}),
    ("pencil", "A year held three hundred seventy-two.", {}),
    ("cosmos", "So where did the time go?", {}),
    ("cosmos", "[slow] The *Moon* took it.", {"role": "reveal"}),
    ("cosmos", "Its pull lifts the oceans into a *bulge*.", {}),
    ("cosmos", "Earth spins faster, and drags it *ahead*.", {}),
    ("cosmos", "The Moon pulls it back, like a *brake*.", {}),
    ("cosmos", "And that shoves the Moon *away*.", {}),
    ("laser",  "Astronauts left mirrors up there.", {}),
    ("laser",  "We bounce *lasers* off them.", {}),
    ("laser",  "It drifts an inch and a half every *year*.", {}),
    ("beat",   "", {}),
    ("graph",  "Further back, a day was just *eighteen* and a half hours long.", {}),
    ("oil",    "Half an hour, *gone*.", {}),
    ("oil",    "And the Moon is still *taking* it.", {}),
]
