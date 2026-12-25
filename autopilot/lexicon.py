"""Hot words (owner, 2026-12-25): the words we plan Shorts with, linked to the styles and repos that make them.

Sources: the owner's own words, words taken from the style repos (C++ light / camera / movement facets, Lemo and
Explainer Video groups, Reelsmith looks, house treatments) and words added by us for lighting, camera, motion, transitions,
sound and texture. `python -m autopilot lexicon build` writes channel/atlas/lexicon.json (needs the atlas);
`python -m autopilot lexicon show <word>`.

Lighting is never one-size: every shot is lit by the rules of its art style's light kind (LIGHT_RECIPES), so a clay shot
gets soft studio light and contact shadows, a woodblock shot gets no light at all (the ink is the light), a neon shot
gets darkness, emission and bloom. Ved is lit (or drawn) the same way as the shot he is in.
"""
import json
import os
import sys

from . import atlas as A

OUT = os.path.join(A.ROOT, "channel", "atlas", "lexicon.json")

OWNER_STYLE = ["Clockwork Macro", "Living Woodblock", "Clay Motion", "Light Painting", "Tiny World", "Pop-Up Book",
               "Blown Glass", "Flock Art", "Living Oil Paint", "Knitted World"]
OWNER_TECH = ["Displacement mapping", "Fractal trees", "Alpha masking", "Procedural textures", "Soft shadows",
              "Ambient occlusion", "Planar reflection", "Flow map", "Particle system", "Volumetric lighting",
              "Emission + bloom"]
ALIASES = {"Flock Art": "folk art flocked velvet pattern", "Clay Motion": "claymation clay plasticine stop motion",
           "Tiny World": "tilt-shift miniature diorama tiny", "Clockwork Macro": "clockwork brass gears macro automata",
           "Living Woodblock": "woodblock woodcut ukiyo print", "Light Painting": "light painting long exposure trails",
           "Pop-Up Book": "pop-up paper book fold", "Blown Glass": "blown glass prismatic crystal",
           "Living Oil Paint": "oil paint impasto brush", "Knitted World": "knitted needle-felt yarn wool knit"}
TECH = {   # technique -> (three.js library, Blender equivalent, what it gives a Short)
    "Displacement mapping": ("three.js displacementMap", "Displace modifier", "real bumps and ridges: clay, bark, terrain, skin"),
    "Fractal trees": ("@dgreenheck/ez-tree", "Sapling / Geometry Nodes", "seeded branching trees and roots, nerves, rivers"),
    "Alpha masking": ("alphaMap + alphaTest", "Transparent BSDF + masks", "cut-outs, reveals through shapes, leaves, lace"),
    "Procedural textures": ("stegu/webgl-noise", "noise / voronoi nodes", "endless surfaces: marble, planets, cells, clouds"),
    "Soft shadows": ("VSMShadowMap + radius", "area lights", "objects sit on the ground; calm, premium light"),
    "Ambient occlusion": ("n8ao", "Cycles AO", "contact darkness in creases: weight and depth"),
    "Planar reflection": ("Reflector / MeshReflectorMaterial", "glossy floor", "wet streets, polished floors, water mirrors"),
    "Flow map": ("Water2 flowMap", "vector-mapped UVs", "rivers, currents, blood flow, traffic, money flow"),
    "Particle system": ("three.quarks", "particles / GN", "sparks, dust, cash bursts, cells, crowds of dots"),
    "Volumetric lighting": ("three-good-godrays", "Volume Scatter", "god rays, fog beams, spotlights in haze"),
    "Emission + bloom": ("pmndrs/postprocessing", "Emission + Glare", "neon, screens, lava, glowing signals"),
}
LIGHT_RECIPES = {   # light kind -> recipe (key / fill / rim / shadow / extras), and how Ved is lit in it
    "physical-3d": {"key": "one warm key from top-left, 45 deg", "fill": "cool sky fill at 30%", "rim": "thin rim from behind on the hero",
                    "shadow": "soft contact shadows + ambient occlusion", "extras": "bloom only on the brightest 5%, depth of field on close-ups",
                    "ved": "same key direction on Ved's shading, his contact shadow on the set floor, matching rim"},
    "layered-paper": {"key": "hard-ish key from top-left", "fill": "paper bounce", "rim": "none",
                      "shadow": "cast drop shadows between paper layers (they make the depth)", "extras": "paper grain, slight vignette",
                      "ved": "Ved as a cut-paper layer with the same drop shadow"},
    "painted": {"key": "painted light: warm patches where light falls", "fill": "cool shadows in the paint", "rim": "a painted halo",
                "shadow": "colour-shifted, never black", "extras": "light moves as brushwork, not as a lamp",
                "ved": "Ved re-drawn in the paint style (charstyle / treat), warm-cool split"},
    "emissive": {"key": "darkness first; the light is the subject (neon, screen, trail)", "fill": "almost none", "rim": "coloured spill",
                 "shadow": "deep, with light leaking", "extras": "emission + bloom, light trails, volumetric haze",
                 "ved": "Ved lit by the glow's colour from one side, dark side kept"},
    "film-archival": {"key": "one practical or window light", "fill": "low", "rim": "none",
                      "shadow": "hard, period", "extras": "grain, flicker, halation, gate weave",
                      "ved": "Ved under the same treatment (newsreel, silent, VHS)"},
    "flat-graphic": {"key": "no physical light", "fill": "gradient fills", "rim": "none",
                     "shadow": "tinted drop shadow 4-12% of size, never pure black", "extras": "2-4% grain, one accent colour",
                     "ved": "Ved flat vector with the same tinted drop shadow"},
    "dream": {"key": "soft, sourceless", "fill": "high", "rim": "glow", "shadow": "faint", "extras": "haze, pastel bloom, slow drift",
              "ved": "Ved slightly glowing, colours pushed to the dream palette"},
}
MOOD_LIGHT = {"Playful": "high-key, bright, saturated", "Mischievous": "side light with a sly shadow", "Kinetic": "hard light, "
              "streaks, motion blur", "Elegant": "low-key gold rim, clean reflections", "Awe": "backlight, god rays, big sky",
              "Tense": "low-key, hard top light, one colour accent", "Tender": "warm soft window light", "Dreamlike": "haze, soft "
              "bloom", "Quiet": "overcast, even, gentle", "Eerie": "under-light, cold fill, flicker"}
OURS = {
    "lighting": "rim light, key light, fill light, chiaroscuro, golden hour, blue hour, practical lights, caustics, subsurface "
                "scattering, god rays, neon glow, candlelight, overcast softbox, backlight halo, window light, under-lighting, "
                "spotlight, bounce light, colour temperature split",
    "camera": "push in, pull back, dolly zoom, crane up, whip pan, rack focus, orbit, parallax, macro, tilt-shift, overhead, "
              "dutch tilt, handheld, fly through, follow, locked off, POV, over the shoulder",
    "motion": "anticipation, overshoot, follow-through, overlapping action, stagger, spring settle, squash and stretch, arcs, "
              "burst and glide, secondary motion, hold, on twos, ease in out",
    "transition": "match cut, morph, luma wipe, whip, smash cut, J-cut, L-cut, iris, zoom blur, push, dip to black, "
                  "invisible cut, shape match, sound bridge, freeze frame",
    "sound": "riser, impact, whoosh, foley, room tone, sub drop, stinger, swell, tick, pop, swoosh, braam, silence beat, "
             "ducking, beat drop, reverse cymbal",
    "texture": "film grain, paper grain, halation, scanlines, bokeh, chromatic aberration, vignette, dust, brush strokes, "
               "fingerprints, fibres, ink bleed, wear",
}


def build():
    atlas = A.load()
    by = {s["id"]: s for s in atlas["styles"]}
    words = []

    def add(word, kind, source, query=None, extra=None):
        hits = A.find(query or word, n=8, atlas=atlas)
        w = {"word": word, "kind": kind, "source": source, "styles": [h["id"] for h in hits],
             "repos": sorted({A.SOURCES[by[h["id"]]["source"]]["repo"] for h in hits})}
        if extra:
            w.update(extra)
        words.append(w)

    for w in OWNER_STYLE:
        add(w, "style", "owner", ALIASES.get(w))
    for w in OWNER_TECH:
        lib, blender, gives = TECH[w]
        add(w, "technique", "owner", w + " " + gives, {"three": lib, "blender": blender, "gives": gives})
    seen = {x["word"].lower() for x in words}
    import sqlite3
    db = "/tmp/cpp-3d-styles/skills/code-to-video-cpp/library/index.sqlite"
    if os.path.exists(db):
        c = sqlite3.connect(db)
        for col, kind in (("light", "lighting"), ("camera", "camera"), ("movement", "motion"), ("scale", "scale")):
            for (v,) in c.execute(f"select distinct {col} from look"):
                if v and v.lower() not in seen:
                    seen.add(v.lower())
                    add(v, kind, "repo: petergpt/cpp-3d-styles")
    for cont in atlas["continents"]:
        add(cont, "family", "atlas")
    for kind, line in OURS.items():
        for v in [x.strip() for x in line.split(",")]:
            if v.lower() not in seen:
                seen.add(v.lower())
                add(v, kind, "ours")
    lex = {"words": words, "light_recipes": LIGHT_RECIPES, "mood_light": MOOD_LIGHT, "techniques": TECH}
    json.dump(lex, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    return lex


def load():
    return json.load(open(OUT, encoding="utf-8"))


def main(argv):
    if argv and argv[0] == "build":
        lex = build()
        from collections import Counter
        print("words:", len(lex["words"]), dict(Counter(w["kind"] for w in lex["words"])))
        return 0
    if argv and argv[0] == "show":
        q = " ".join(argv[1:]).lower()
        for w in load()["words"]:
            if q in w["word"].lower():
                print(json.dumps(w, ensure_ascii=False, indent=1))
        return 0
    print(__doc__)
    return 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
