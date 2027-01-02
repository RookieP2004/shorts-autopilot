# The 3D Style Map

The 3D twin of the 2D Style Atlas. Same 920 styles, same globe positions, same near and far links, but each style is now a recipe Blender can
build: `atlas/styles3d.json`, made by `engine/atlas3d.py build`. The 2D atlas file is only read.

**A recipe is:** surface + grain size + palette + light + camera habit + movement + film finish + (for hand-made styles) animation on twos.
The surfaces are hand-written materials in `engine/style3d.py`, in four groups:
- *Made things*: clay, felt, knit, embroidery, velvet, tapestry, paper, origami, cardboard, wood, leather, tin toy.
- *Hard and wet things*: porcelain, crackle glaze, enamel, brass, gold leaf, marble, stone, glass, ice, candy, wax, latex, lacquer,
  iridescent, mosaic, sand, fresco, blocks.
- *Drawn in 3D*: cel, woodblock, engraving, comic dots, two-colour print, watercolour, gouache, oil, pencil, chalk, pastel, batik,
  stained glass, low-poly, pixel. Light is turned into ink, with real cast shadows and ink outlines.
- *Seen by a machine*: blueprint, thermal, neon, hologram, x-ray, wireframe, silhouette.

**Special styles (`atlas/special.json`).** A separate shelf for looks the owner picked himself. They are not part of the 920, never come from the
planner by chance, and may repeat. First one: **home**, from the toast film, for every scene inside Ved's home. In `needs.json`:
`{"k":3,"special":"home"}`. In `shots.py` a shot may tune the light: `home={'bgl':1.5,'at':(0,0,0)}`. New rooms are built with the plain
materials of `engine/lib.py` in the same palette; `kitchen` is saved, a bedroom is built when a story first needs it.

What makes it work, measured on the film: one steady colour mood (saturation varies 4 times less between shots than in the mountain film),
a brighter picture (.61 against .49), twice as much camera travel, and action that changes speed about 15% more smoothly.

**The map only grows (owner, 2027-01-02).** "We only progress, we don't delete unless it is required." 921 styles now: 920 and the special one. A used or
unsuitable style is marked, never removed; an added style, special or not, is counted and gets its dot. `tests/test_style_map.py` guards it.

**Honest limit.** Many styles share a surface and differ in the rest of the recipe, so two can look like cousins. When a film leans on a
style, write it its own surface in `style3d.py` and point the style at it in `RULES`; the map gets richer with every film.

**Choosing.** `atlas3d.py plan films/<id>/needs.json` picks by meaning, then refuses anything used before: `atlas/used.json` keeps every film's
styles, surfaces and pairs. The map as a page to browse: `map/` (built by `engine/build_map.py`). `atlas3d.py find "<words>"` looks around by hand.

**Left out:** styles marked excluded, low-fit or needs-skill. Styles named after a place, a person or a studio are read for craft only.
