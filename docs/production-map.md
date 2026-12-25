# The production map: from an idea to an uploaded Short (owner, 2026-12-25)

**The one constant is Ved.** Same person in every video (face, quiff, beard, gold pencil, voice bm_lewis). His outfit,
manner and the way he is drawn change with the topic and with each beat's art style. No art style is fixed any more: each
beat takes its look from the Style Atlas.

`python -m autopilot plan "<idea>" [--beats beats.json] [--seed N] [--out jobs/<id>/plan.json]` runs every layer and
prints the plan; the job builder follows it. `beats.json` is a list of `{"role", "purpose", "line", "mood"}` from the
script (roles: hook, setup, mechanism, twist, payoff).

## The Style Atlas (`channel/atlas/style_atlas.json`, `autopilot/atlas.py`)
920 styles from seven sources, each with its repo, path, licence note and status here:
house treatments (16), Reelsmith looks (25), house looks and sets (8), Lemo-Opuscar (99), Explainer Video (132),
code-animation (10), C++ 3D Styles (630). Status: `house` (ours, ready), `adapt` (rebuild the technique with our
content), `study`, `needs-skill` (Cutaway), `low-fit` (software-launch templates), `excluded` (licence or IP).

- **Globe.** Every style is embedded (TF-IDF of its name, group, description, purposes, mood, 2D/3D, plus one-hot
  family features), then laid on a sphere with UMAP (haversine output). Close on the globe = similar.
- **13 continents** (families): Paper & Print, Paint & Ink, Craft & Textile, Clay & Miniatures, Glass, Metal & Matter,
  Light & Atmosphere, Cinema & Archive, Data & Diagrams, Screens & Tech, Nature & Science, Places & Architecture,
  Type & Motion Graphics, Surreal & Dream.
- **Near links** (5 per style): the most similar styles. Cutting between them is smooth.
- **Entangled links** (2 per style): far-away styles that tell the same kind of beat with a different medium (purpose
  overlap squared x (1 - medium overlap) x mood fit x (1 - similarity) x a 2D/3D bonus). Cutting along them is a contrast.
- **Small world.** Near links alone leave islands (the biggest holds about 185 styles); with the entangled links all 920
  styles form one world, any style about 4 hops from any other. That is the owner's "every style is near every other".
- **Superposition.** Every pair has an amplitude `0.6 x cos(globe distance) + 0.4 x entangled`; the planner can jump to
  any style, with a chance that grows with it.

`python -m autopilot atlas stats | find "<words>" | near <id> | build`.

## The hot words (`channel/atlas/lexicon.json`, `autopilot/lexicon.py`)
166 words: the owner's 10 style words and 11 technique words, the light / camera / movement / scale words of the C++
library, the 13 families, and our own lighting, camera, motion, transition, sound and texture words. Each word lists the
styles and repos it points to. Light recipes are per light kind (physical-3d, layered-paper, painted, emissive,
film-archival, flat-graphic, dream) plus a mood layer, and each says how Ved is lit or drawn in it.
`python -m autopilot lexicon show "<word>"`.

## The layers
| Layer | What it decides | Rules |
|---|---|---|
| L1 Idea | domain (medical, engineering, space, money, history, dark, physics, tech, nature, mind, everyday), format, mood | from the words of the idea |
| L2 Concept | angle, hook question | one concrete analogy; documentary for dark files, never a how-to |
| L3 Script | beats: role, purpose, line, mood | the writer's beats, or hook / setup / mechanism / mechanism / twist / payoff |
| L4 Art style | one style per beat | home style for the topic; near styles while a thought continues; entangled or superposition jumps for hook, twist, payoff; at least 3 families, a 3D and a 2D beat, no look twice, at most 3 beats from one repo; our own base (island town, night set or case-file desk) comes back in every Short, re-styled by the nearest treatment; never country outlines |
| L5 Ved | outfit, manner, how he is drawn | outfit by domain (medical: labcoat, stethoscope, badge; engineering: hardhat, hi-vis; space and tech: headset; money: blazer; dark: trench; history and mind: scarf; nature: jacket, goggles); energy by mood, always high on hook and twist; drawn in the beat's style (charstyle ink / riso / film, or the treatment), lit by the shot's light |
| L6 Shots | Ved's shot kind and camera, continuous or cut | at least 3 kinds of Ved shot; continuous when the next beat stays in the same family and the thought goes on |
| L7 Transitions | smooth or abrupt, engine name, sound | morph / match cut for near styles in one thought; luma or zoom blur for mid jumps; whip for entangled jumps; smash cut (with a short silence) into a twist |
| L8 Light | recipe + mood + techniques | the style's light kind; techniques (soft shadows, AO, bloom, volumetrics, reflections, flow maps, particles, displacement, procedural textures, fractal trees) when the style's material calls for them; 2D styles only take glow and particles |
| L9 Sound | voice, music palette, small and major sounds | Ved's voice never changes; the music palette follows the topic in the channel's key family; a small sound per family, a major sound on hook / twist / payoff, transition sounds, 0.4 s silence before the payoff |
| L10 Checks | the gates | director gate, qa sheets, ears, voice, postcheck |
| L11 Publish | when and how | heatmap time, thumbnail 10 min after publishedAt, the Reel at the same time |

New looks from the atlas stay DEMO until the owner approves one; house styles are ready now.

## Cinematic motion (owner, permanent, 2026-12-25: "your motion is too basic ... a man comes and says 'do you know...'.
## The art styles I gave you have movie-animation motion. Pick that motion too.")

Every Short is told as a story with a camera, not a talking head with cards. The motion grammar, taken from the style
repos (Motion Director, the C++ 3D styles, Explainer Video) in our own words:
- **Open cold on the mystery**, in a moving 3D shot, before Ved says a word (the object doing the strange thing).
- **2-4 moving 3D shots** per Short for the moments that need a real camera: push in, crane up, pull back, orbit,
  follow the thing that flies. Plates in between still move: every scene has a camera key, never a locked frame.
- **Ved acts like a person in a film**: anticipation before a big move (a recoil, a hop back, a turn to us), walks
  in profile into his mark, back views looking at what he talks about, low angle for authority, high angle for the quiet
  ending, deadpan for the joke. He changes role and outfit with the story (operator, astronomer, miner, engineer).
- **Things move with weight**: sparks on ballistic arcs, clouds that expand as they fly, field lines that squeeze and
  spring back, overshoot and settle on every pop.
- **Cuts carry meaning**: match/morph for one continuous thought, whip or zoom-blur for travel, film burn into the
  past, a hard cut with a boom and a beat of silence for the twist, a dip to black for the end. End where it began so
  it loops.
- **Light tells time and mood**: lamp and aurora at night, a daylight shaft for the observatory, firelight at the camp,
  cold grid light today.
Reference build: jobs/2026-12-25-best (build_job.py, assets.py, shots/*.py).
