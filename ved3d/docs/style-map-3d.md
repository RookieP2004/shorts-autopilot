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

**Honest limit.** Many styles share a surface and differ in the rest of the recipe, so two can look like cousins. When a film leans on a
style, write it its own surface in `style3d.py` and point the style at it in `RULES`; the map gets richer with every film.

**Choosing.** `atlas3d.py plan films/<id>/needs.json` picks by meaning, then refuses anything used before: `atlas/used.json` keeps every film's
styles, surfaces and pairs. The map as a page to browse: `map/` (built by `engine/build_map.py`). `atlas3d.py find "<words>"` looks around by hand.

**Left out:** styles marked excluded, low-fit or needs-skill. Styles named after a place, a person or a studio are read for craft only.
