# The keyword ladder, in Blender

One rung at a time, look after each, keep it only if the frame got better. **The ladder runs on every shot, as code** (`engine/ladder3d.py`, rung
10 in `engine/grade3d.py`). The first summit film skipped it: people and places came out smooth and glassy (owner, 2027-01-02). That must not
happen again.

**The law:** first what the thing is made of in real life, then the art style on top. Nothing may shine like new or be see-through unless it is
on the short list in `ladder3d.py` (`GLOSSY`, `CLEAR`): eyes, sunglasses, a bubble, an icicle, polished metal.

| Rung | Keyword | In Blender | Check |
|---|---|---|---|
| 01 | Noise displacement | height functions with two or three noise sizes (`vgrid`), bump for the finest | the outline is not a perfect curve |
| 02 | Procedural modelling | builders in `worlds/`: parts from rules, never one block | you can name the parts |
| 03 | Instanced detail | one mesh, many objects, each turned and scaled a little | no visible repeat |
| 04 | PBR materials | the style's surface from `style3d.py`: roughness, metal, coat, glow under skin | light tells you what it is made of |
| 05 | Shadow | sun + two area lights; drawn styles send one ray to the sun | feet touch the floor |
| 06 | Water | displaced surface, sky in it, foam where it meets land | it is wet |
| 07 | Volumetric light | beams as soft shapes, or a thin volume in physical styles | the air has depth |
| 08 | Sky lighting | gradient dome + world colour from the light kind | no flat black or white |
| 09 | Particles | keyed from a function of time, so each frame is repeatable | they carry the story |
| 10 | Bloom and grade | emission, AgX for physical styles, straight colour for drawn ones, finish in `finish.py` | whites keep detail |

Bundles that run together: 04+05 (surface needs light), 07+08, 09+10. Critics after each rung: picture (graphics checklist), style
(is it still that material?), story (is the eye where the line is?). A red goes back to the rung that owns it. Order can be any subset
(`1-10`, `2-5`, `5,2,7`). Scripts are kept per rung in the builder, so one can be changed without the rest.

## What the code puts on, by material
| Thing | Under every style |
|---|---|
| Skin | pores, soft unevenness, redness, no wet shine |
| Shirt, apron | weave, folds, seams, a little wear |
| Trousers | denim twill, faded knees, gold stitching |
| Hair, beard | strand grooves plus thousands of real hairs on the outline; the beard follows the jaw |
| Wool | ribs and knit | 
| Ground | grain, layers, broken cracks, wind ripples in snow, clumps in grass; stones, snow lumps, tufts, pebbles |
| Walls, floors | plaster, brick courses, slabs, stains |
| Wood, metal, leather | grain, brushed scratches, scuffs |
A new material gets its own entry in `KIND`; anything without one gets scuffs, never bare plastic.

## How to run it
`LADDER=1-4 python3 engine/film.py ...` stops after rung 4. Make the sheet (bare, 1, 1-2, ... 1-10) for the hardest shot of each film and look at
it: if a rung changes nothing, it is broken or not needed. `films/<id>/grade.json` names each shot's look; the grade is measured and corrected.
