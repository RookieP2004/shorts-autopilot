# The keyword ladder

The owner showed us a reel (Dec 2026) that builds one scene in ten steps. Each step names a single keyword and adds a
single thing. The scene starts flat and low-poly and ends looking like a film. We use the same discipline for every
shot we build. The text below is our own summary, and the passes are our own code.

## Rule
Build each shot rung by rung, one keyword per pass. Look at the frame after each pass and keep the pass only if the
frame got better. A shot is not finished until every rung that fits the shot has been applied.

| Rung | Keyword | What the pass adds |
|---|---|---|
| 01 | Noise displacement | Edges and surfaces stop being perfect: a boiling limb, uneven terrain, worn planks. |
| 02 | Procedural modeling | The subject is built from its real parts, piece by piece: sunspots, prominences, land and clouds; roofs, rivets, wires. |
| 03 | Instanced detail | Thousands of small repeats, each varied: granules, stars, leaves, bricks, crowds. |
| 04 | PBR materials | Physically based response: roughness and metalness, specular glints, fresnel at grazing angles (glossy ocean vs rough land, brass vs wood). |
| 05 | Shadow | Real shadow shapes: cast, contact, terminator, penumbra. |
| 06 | Water shader | Water that behaves like water: ripples, reflection of the sky and lights, refraction, foam and caustics (puddles, rivers, sea, glass of liquid). |
| 07 | Volumetric light | Rays and light shafts that you can see in the air. |
| 08 | Sky lighting | The environment lights everything: no flat black and no flat white backgrounds. |
| 09 | Particle system | Hundreds of moving bits that carry the action: plasma, sparks, petals, dust, embers. |
| 10 | Bloom and colour grade | The film look: a highlight shoulder, glow, a grade, vignette and grain. |

The owner confirmed the reel's 4th keyword (PBR materials) and 6th (water shader).

## One at a time: the process model
`autopilot/process.py` runs the ladder. Owner rules:
- Rungs run **one after another, never together**. A shot can run all ten in order (`1-10`), a stretch (`2-5`), a
  mix (`1-4,9,10`) or a picked order (`5,2,7`), always one rung per step. Leave out a rung that has nothing to do
  (06 water shader in deep space).
- Steps that **rely on each other run together** as one bundle and are checked as one: for example 04 PBR materials
  with the style's engraving, because the line weight follows the shading and the glints sit on top of the lines.
- Every part **talks through one board**: the builder, the rungs, lighting, the style, graphics, hot words and skills.
  They share the layers (masks, normals, glints), the parameters each part owns, and a message log.
- **Critics** read the board after every step: picture quality (graphcheck's measures), the style's light-kind
  targets, the Short's hot words, and the step's own promise (it must change the frame). A red issue is addressed to
  the part that owns the fix, with the fix. The step is rolled back and run again. If the owner ran earlier, the
  model goes back to that step and rebuilds from there. Every exchange is written to the shot's trace JSON.

Use it in a shot: define `Stage`s (kind `builder`, `rung`, `style`, `lighting`, `graphic`, `skill`) with `needs` and
`owns`, list the `BUNDLES`, set the board's light kind and hot words, and call `run_plan(STAGES, parse_order(...))`.
Reference: `jobs/2026-12-25-best/ill/space.py`; tests: `tests/test_process.py`.

## Shots without Ved: the artist's own look
When Ved is not on screen, the shot uses a blended look taken from the channel's style atlas. It never uses one
reference style alone. Each Short keeps one signature blend, so the channel reads as the work of one trained artist,
not a template. Write the blend into the job (`look_blend`) and keep it across all of that Short's non-Ved shots.

The first blend is **Engraved light**: a Victorian copperplate science plate, with swell-cut lines that wrap each form
and thicken in shadow, lit from inside by modern emissive light, volumetric rays and a film grade. The atlas styles it
mixes are Copperplate Engraving, #221 Swell cut engraving, #25 Solar flux filaments, #6 Orbital backlight and Ambient
Cosmos Odyssey. Reference build: `jobs/2026-12-25-best/ill/space.py`, which also has a ladder sheet
(`python3 space.py ladder`).

## Shots with Ved
Ved stays his approved 2D drawing. He is placed in the shot's light, not pasted on top of it: an ambient tint, a key
gradient from the scene's main source, a coloured rim from the second source, and a soft cast shadow
(`ill/kit.py light_figure`). The same ladder runs on his set.
