# Style skills and hot words (owner, 2026-12-25)

The owner's "hot words" are the names we use when planning a Short: say the word in the plan, and the tool below is
what makes it. Everything here is MIT, zlib or CC0 (free for a monetised channel). `sh scripts/fetch_style_skills.sh`
installs it all (section 0 of the skill runs it).

These are pieces we MIX into the house style, never a replacement: Ved (bm_lewis voice, his outfits), the townspeople,
our island town and the house captions stay in every Short. New looks are DEMO until the owner approves one.

## 1. Explainer Video skill: 132 code templates (doorlessai/explainer-video, MIT)
Clone: `~/.cache/doorlessai/explainer-video` (the path its own SKILL.md looks for). Catalogue: `styles/INDEX.md`.
Three.js / Canvas / SVG templates in 8 groups: product reveals, viral Shorts and countdowns, AI and tech reviews, maps and
history, science and 3D explainers, data stories, and more; 9:16 Shorts supported.
- Use: learn a template's technique (camera move, 3D map, data reveal, countdown hook) and rebuild that shot with our
  content, our palette and Ved in it. Render a template's own demo only for study.
- Many templates are named after famous channels. We take techniques, never a channel's identity, layout or wording.
- Ignore its voice and TTS advice (including its partner TTS link): Ved's voice is ours and never changes.

## 2. Code-animation skill: the ten hot-word film styles (krisuuu2/code-animation-skill, MIT)
Clone: `/tmp/code-animation` (`references/styles.md` explains each look; `kit/` has full source for four).

| Hot word | Made with | Fits |
|---|---|---|
| Clockwork Macro | Blender | how machines, watches, engines, the body's "gears" work |
| Living Woodblock | three.js (source in kit) | history, folk tales, old empires, myths |
| Clay Motion (Claymation) | Blender | everyday-life stories, funny cause-and-effect, kids' science |
| Light Painting | three.js (source in kit) | physics of light, space, electricity, brain signals |
| Tiny World | Blender | economies, cities, supply chains, crowds as data |
| Pop-Up Book | Blender | storytelling, "once upon a time" history, timelines |
| Blown Glass | Blender | chemistry, cells, fragile systems, molecules |
| Flock / Folk Art | Canvas 2D (source in kit) | culture, legends, philosophy fables |
| Living Oil Paint | WebGL2 (source in kit) | philosophy, art history, emotions, "what if" dreams |
| Knitted World | Blender | cosy explainers, the human body, nature, small wonders |

Use one or two per Short, for the moment they fit (see "Art styles chosen by the moment" in the skill); Ved and the
cast are re-dressed in the same style for that beat. `node render.mjs <scene> --video` in `/tmp/code-animation/kit`
renders the included films (study only).

## 3. Rendering techniques (the second list)
Blender (our 3D) has all of these built in; the libraries are for three.js shots (Remotion `Hero3D`, Reelsmith looks,
Explainer Video templates). Installed in `fx/node_modules` (three pinned to 0.187, the newest all of them accept).

| Hot word | three.js: best library | In Blender |
|---|---|---|
| Displacement mapping | three.js `MeshStandardMaterial.displacementMap` (mrdoob/three.js) | Displace modifier / material displacement |
| Fractal trees | `@dgreenheck/ez-tree` (dgreenheck/ez-tree, MIT): procedural branching trees | Sapling Tree Gen add-on, Geometry Nodes |
| Alpha masking | three.js `alphaMap` + `alphaTest` / stencil | Transparent BSDF + mask textures |
| Procedural textures | stegu/webgl-noise (MIT): simplex, cellular, Perlin GLSL | noise, voronoi, wave nodes |
| Soft shadows | three.js `VSMShadowMap` + `shadow.radius` (tested; the PCSS helper left hard edges on r187) | Cycles area lights (soft by default) |
| Ambient occlusion | `n8ao` (N8python/n8ao, CC0): high-quality SSAO | Cycles (built in) / AO node |
| Planar reflection | three.js `Reflector`; blurred floors: `MeshReflectorMaterial` from `@pmndrs/vanilla` (MIT) | glossy floor plane |
| Flow map | three.js `Water` 2 flow maps (examples/jsm/objects/Water2) | vector-displaced texture coords |
| Particle system | `three.quarks` (Alchemist0823/three.quarks, MIT) | particle systems / Geometry Nodes |
| Volumetric lighting | `three-good-godrays` (ameobea, zlib): god rays | Volume Scatter / world volume |
| Emission + bloom | `postprocessing` (pmndrs/postprocessing, zlib): bloom, selective bloom | Emission shader + Glare/Bloom |

`@pmndrs/vanilla` (pmndrs/drei-vanilla, MIT) is installed too: blurred reflections, caustics, accumulated shadows, sparkles,
clouds, volumetric spotlights.

**Proof:** `python3 -m http.server 8765 -d fx` then `node fx/test/shoot.mjs out.jpg` renders all eleven techniques in
headless Chrome (fx/test/techniques.html): every one works here. `node fx/test/ev_stills.mjs <dir> <t> <slug...>` (engine
served on :8766) takes study stills of Explainer Video templates; `node render.mjs <scene> --sheet=1.5` in
`/tmp/code-animation/kit` does the same for the four hot-word films with source.

Checked 2026-12-25: some templates draw country outlines (maps, globes, chokepoints) and real-looking money. Our rules
win: no country outlines, fictional money only. Rebuild such a shot with dot maps (RS-02) or abstract regions.
The six Blender hot-word styles ship as recipes (references/styles.md + kit/blender starter), not finished scenes:
build them with blendkit in our own sets.

Not used: patriciogonzalezvivo/lygia (Prosperity licence: free only for non-commercial work, and the channel earns money).

Rules: every effect is driven by the frame (seeded randomness, no wall clock), checked on stills before a full render, and
kept cheap (no GPU here: AO and god rays at half resolution, particles in the hundreds, not millions).
