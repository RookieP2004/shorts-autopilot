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

## 2b. C++ 3D Styles: 630 film styles (petergpt/cpp-3d-styles, MIT)
Clone: `/tmp/cpp-3d-styles`. Each style is a six-second C++ film with a recipe (form, surface, light, motion, the frame
to check). It is the best-looking 3D we can make here: a 1024x576 frame renders in about 6-13 s on our two cores,
compile included (tested 2026-12-25 on ten styles, sheet in the owner's chat). Needs only clang++/g++ (C++20) and FFmpeg.

Find a look (from `/tmp/cpp-3d-styles`): `python3 styles.py find "<material, light or movement>"`, `show <n>`,
`code <n>` (which functions to change), `extract <n> /tmp/study-<n>`, then `bash run.sh --preview <frame>` in the study
folder. `tools/render.py --solo <file.cpp>` compiles an adapted shot whose `main(width, height, first, count)` takes any
size, so portrait 1080x1920 works for an adapted scene (the stock clips are 16:9).

The owner's hot words in this library (the poster frame each rendered here):

| Hot word | Style no. |
|---|---|
| Clay Motion | #370 Claymation |
| Clockwork Macro | #19 Folded brass automata, #441 Stacked focal relief (gears) |
| Tiny World | #271 Tilt-shift miniatures, #241 Miniature diorama, #612 Tilt-shift time-lapse |
| Knitted World | #419 Needle-felt stop motion, #10 Cable-knit relief |
| Blown Glass | #42 Prismatic lantern glass, #9 Cathedral flash glass |
| Pop-Up Book | #426 Dimensional paper animation |
| Light Painting | #208 Torch calligraphy, #584 Rear-curtain flash, #450 star trails |
| Living Oil Paint | #8 Sunlit impasto, #116 Palette knife swipes |
| Living Woodblock | #305 Ukiyo-e woodblock printing, #326 Cordel woodcut |
| Volumetric lighting | #569 Searchlight in sea fog, #163 Sunlight through lace |

How it fits a Short: like a Cutaway shot, 2-5 s for one moment that needs a beautiful real 3D look. Adapt the style's
C++ to our story and props (never use its own characters or story), render it as a plate or short clip, and put Ved and
the house cards over it as usual (2D characters in a 3D world). Cost: a portrait frame takes roughly 3x a 1024 frame,
so a 4 s shot at 24 fps is about 30-45 min here; prefer a few rendered angles animated in 2D, or one short moving shot.
Leave out the "Sora in C++" and "Parkour" films: they rebuild other companies' launch videos.

## 2c. Motion direction checklist (from the owner's Motion Director skill, kept on his laptop)
Every animated piece is planned beat by beat (time, what moves from where to where, easing, light, camera, sound) and
checked against: nothing organic moves at constant speed or in straight lines; things that settle use springs; groups
start 30-80 ms apart; attached parts (hair, cloth, tails, a second text line) arrive 40-120 ms after the lead; a small
wind-up before big moves; one light direction for every highlight and shadow, soft shadows tinted by the background;
the camera always moves a little (push-ins, drift, parallax by depth layer); every visible event has a sound cue, cuts
and landings on the beat or a stressed word. Ved's rig (acting.py) and the director gate already cover most of this.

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

## 4. Skills added 2026-12-26 (owner: "add these skills... integrate them properly where they sit")

Installed in the owner's Claude as their own skills (run as `/name`); seated in the process model by
`autopilot.process.SKILL_SEATS` / `skill_stage()`. Added for future videos; none is used in a Short until a test shot is
approved. Each keeps its upstream licence; media files were left out of the packages.

| Skill | Upstream (licence) | Seat in the process model | What it brings |
|---|---|---|---|
| `/video-shotcraft` | Vincentwei1021/video-shotcraft (Apache-2.0) | plan | 124 shot recipe cards (camera, type, transitions, UI entrances, effects), beat sync, SFX sourcing |
| `/blender-mcp` | ahujasid/blender-mcp (GPL-3.0; skill is our own words) | builder | a live Blender driven by Python, `look` after every step, Poly Haven assets; headless bpy in the cloud |
| `/code-drawing` | cloveric/claude-drawing-skill (MIT) | builder | painted plates in 83 styles from numpy + Pillow (ink wash, watercolour, ukiyo-e, impasto...) |
| `/lemo-opuscar` | lemomo-ai/lemo-opuscar (code MIT, guides CC BY-NC: read at run time only) | style | 99 film style engines; engines vendored unchanged under reelsmith/vendor/lemo |
| `/vox-explainer` | charlie947/motion-graphics-skills (MIT) | style | torn paper, halftone, condensed type, motion on twos |
| `/manim` | adithya-s-k/manim_skill (MIT) | graphic | exact formulas, graphs, vectors and derivations |
| `/bang-motion` | bangtutorial/bang-motion (MIT) | graphic | HTML + GSAP (+ three.js) kinetic type and motion graphics |
| `/pixelfx` | patch-gg/pixelfx (MIT) | graphic (feeds rung 09 particles) | 244 pixel-art effects with a character acting them |
| `/react-three-rapier` | pmndrs/react-three-rapier (MIT; skill is our own words) | motion (feeds rung 09) | real rigid-body physics stepped per video frame; impacts become sound cues |
| `/librosa` | librosa/librosa (ISC; skill is our own words) | ears | beats, onsets, pauses, loudness and brightness as JSON for cuts and cues |

Audio tools in use (not skills): earshot (Leonxlnx/earshot, MIT; its renders are ours) for making, matching and
judging sounds, the Clipwing real-sfx listener (YAMNet), and Openverse fetching with back-off.

## 5. Skills added 2026-12-28 (owner: "find every bit of those repos and pull the most out of them")

An audit of every repo the owner gave found skills that never reached his Claude, or were taken only in part. Each
was checked for hidden scripts (none found), packaged with a short channel note, and seated in
`autopilot.process.SKILL_SEATS`. Licences: MIT unless said.

| Skill | Upstream | Where it sits (docs/method.md) | What we pull out of it |
|---|---|---|---|
| `/code-animation` | krisuuu2/code-animation-skill | step 5 style | the ten hot-word films (4 with full source: woodblock, light painting, folk art, oil paint; 6 Blender recipes) and its three-round self-review: contact sheet, the three weakest things, fix, again; motion check around the fastest moment |
| `/code-to-video-cpp` | petergpt/cpp-3d-styles | step 5 builder | 630 styles by material, light or motion (`find`, `show`, `code`, `extract`, `sample`); the craft guides on direction, performance, motion, photography, printing a film from source, sound and blind screening tests |
| `/motion-director` | the owner's own copy (by Pawan Joshi, no licence: kept private, never copied into the repo) | step 4 plan | the beat-by-beat shot plan (what moves, easing, light, camera, sound) and its checks |
| `/earshot` | Leonxlnx/earshot | step 7 sound, step 8 checks | film sound kits from its bank with a lock file and `kit check`; the measured scoring rules for motion video (a stop before a reveal, a 50 ms thump for a card, hits 80 ms before the cut); A/B of a mix; realness and critique of a master; the forge loop to build a missing sound |
| `/real-sound` | Leonxlnx/earshot (skills/real-sound) | step 7 sound | the soundtrack process: cue list from the picture, sourcing per category, licence audit, music supervision, critique and fix, master and credits |
| `/title-sequence-3d` | charlie947/motion-graphics-skills | step 4-5, the cold open | a moving 3D world that ends on the hook line; review rules (sound always, cards not lines, stunning in 3 s) |
| `/milestone-reveal` | same | step 5, number beats | thousands of points that gather into the exact number (crowds-as-data for big figures) |
| `/animated-chart` | same | step 5, data beats | a chart that morphs, every value exact, "Illustrative data" on samples |
| `/motion-effects` | same | step 5, graphics | 16 effects (chart morph, dashboard zoom, masked and elastic type, perspective shift, glass focus, flowing paths...) as frame-exact HTML |
| `/reference-to-motion` | same | step 4 plan | turns the owner's reference reels into a scene plan: pace, change, type, colour, the one idea; never copies a reel |
| `/motion-brief-writer` | same | step 4 plan | a precise build brief that never invents a figure |
| `/reel-export` | same | step 9, Instagram | Reel safe zone, H.264 yuv420p bt709 limited range, ffprobe check before upload |
| `/brand-intake` | same | setup | writes the channel's motion rules file from our style (run once; channel/style.json stays the source) |

Left out on purpose: apple-launch-film (rebuilds another company's launch films), launch-video, newsletter-promo,
model-showdown (real company logos), loop-cover and motion-prompt-writer (for other products and formats);
video-talkcraft (PolyForm Noncommercial: a monetised channel may not use it); vibe-motion/sound (no licence, and
Freesound is blocked here). Already complete: lemo-opuscar (same setup as LemoLab's own plugin, plus our licence
rules), manim (all three upstream skills), video-shotcraft (clones the repo for its 226 runnable demos and template).
