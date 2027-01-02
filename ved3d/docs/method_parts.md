<!--head-->
# The 3D method: how a Ved film is made in Blender (live since 2027-01-04)

A copy of the 2D method (`docs/method.md`) with the picture made in 3D. The 2D method, its skill and the daily videos are not
touched by anything here. The two are merged only when the owner says so.

What stays the same: one step at a time, the voice sets the clock, the script rules, captions, number chips and stamps, process
graphics, the sound rules, every check.
What changes: every drawn world becomes a real 3D world; the style globe becomes the **3D Style Map** (`style-map-3d.md`); made
assets go into a library (`assets-3d.md`); and the tool list gains the owner's **Blender, through Blender MCP**.

**The formula, not the film (owner, 2027-01-02).** He approved the summit film and said: "Don't make this video as the watermark for other
videos. Otherwise they will again copy the same structure, same style, same things... video should be made from the formula which made this one."
The formula is this page: nine steps, ten rungs, the checks, and quality at least as good as that film. Everything a viewer sees is new each time:
opening, places and their order, analogy, joke, payoff, weather, cameras, styles, Ved's role and clothes, how numbers look. Start from
`films/_blank/`, never from an old film's folder. `engine/fresh.py <film>` measures it and must say PASS before any render.

**Inside Ved's home: the special home look (owner, 2027-01-02).** "This should be the style because it looks good... frequency of this style coming up
will be more than any other style." Every shot in his kitchen, bedroom or any room of his home uses `"special": "home"` in `needs.json`
(`style-map-3d.md`, `atlas/special.json`, `engine/special.py`): no other style on top, and it may repeat. About one 3D Ved film in two gets at least
a short home scene when the story allows it. Its motion is the reference for all 3D films: one object carries the story, the camera stays close and
follows it, landings are felt. The room, story, jokes and cameras are still new each time; only the look comes back.

**His PC.** Films are prepared in the cloud the day before, he is asked, and they render only after his yes: `laptop.md`.
**What is still weak.** Read `next-time-3d.md` at step 1 and fix at least two of its lines in this film.

**The idea comes from the shared root** (`docs/idea-root.md`), the same for 2D and 3D; the choice between them is in `docs/methods.md`. Results go
back to the same log, ideas and lessons, with `| method: 3d` at the end of the log line.

Order: 1 Idea and facts -> 2 Script -> 3 Voice -> 4 Storyboard, styles and assets -> 5 Shots in Blender -> 6 Edit -> 7 Sound ->
8 Checks -> 9 Deliver. Do not start a step until the one before it has passed its check.

| Tool | Used for | Where |
|---|---|---|
| autopilot (the 2D repo's tool) | voice, captions, chips, stamps, music, mix, checks | `python3 -m autopilot ...` |
| Blender MCP | the owner's Blender: starts GPU renders, looks at scenes, pulls free CC0 textures | his laptop |
| `engine/atlas3d.py` | 3D Style Map: build, find, plan | cloud |
| `engine/library.py` | asset library: list, fit, add | cloud |
| `engine/film.py` | builds one shot, dresses it, renders it | cloud (stills) or laptop (final) |
<!--x1-->
### 1.4 3D only
- 1.4.1 Pick the one physical thing the viewer will see do something strange. If the idea has no thing, find the object that stands
  for it (air = a crowd in an elevator).
- 1.4.2 List the places the story needs, in words, before looking at what is saved. The story picks the place; the library never does.
- 1.4.3 Read `next-time-3d.md`; write the two or more lines this film works on into `next.json`.
- 1.4.4 Write `design.json`: ten one-line ideas (opening, spine, analogy, joke, payoff, journey, weather, cameras, ved, numbers). Read the
  earlier films' design.json to stay away from them. `python3 ved3d/engine/fresh.py <film>` finds ideas that repeat.
<!--x2-->
### 2.4 3D only
- 2.4.1 Give every line a verb somebody can do: a body that shivers, hops, squeezes, points. A line with nothing to do is cut.
- 2.4.2 One line has a silent joke the animation carries (a deadpan look, an icicle that drops), never explained in words.
<!--x3-->
### 3.4 3D only
- 3.4.1 Copy `timing.json` into `ved3d/films/<id>/`. `shotkit.clock()` reads it: frame 0 of a shot is the start of its line.
- 3.4.2 Each shot also gets 14 frames of run-in before frame 0, so nothing starts from a standstill and motion blur has a past.
<!--s4-->
## Step 4. Storyboard, styles and assets

### 4.1 Plan the places
- 4.1.1 Group the lines into 3-6 places. A place is one set, one time of day and one size (close, room, street, landscape, planet).
- 4.1.2 For each, write what the shot truly needs: what it is, where, era, weather, time, and every camera side that will be seen.
- 4.1.3 Jump in size between places (face -> planet -> street), so the film never feels like one room.

### 4.2 Assets: reuse only what fits like a puzzle piece (owner, 2027-01-02)
- 4.2.1 Write the needs to `films/<id>/assets.json` and run `engine/library.py fit`. It answers REUSE, VARIANT or NEW for each.
- 4.2.2 **REUSE** only if nothing has to change: same kind of place, same region, same era, same mood, and it is finished on the side
  the camera sees.
- 4.2.3 **VARIANT** when one thing differs (another angle, night, winter): copy the builder, change it, save it under a new name.
- 4.2.4 **NEW** when the place is different in kind: a beach of a certain city, low houses instead of towers, an army station, a ship,
  a hospital. Build it for this film, from real reference of that kind of place. Never bend the story to fit a saved set.
- 4.2.5 The best picture decides, not the time saved. If a saved asset is merely good enough, it does not fit.
- 4.2.6 Every new asset is saved and tagged (`library.py add`) the moment it passes its look check. Old files are never edited.
- 4.2.7 Ved's body and face come from `assets/cast/ved.blend` in every film. His clothes, props and role change.

### 4.3 Styles: new ones for every film, two or more in every shot
- 4.3.1 Write `films/<id>/needs.json`: for each shot, what the line feels like in material words, for the **people**, the **world**
  and, if wanted, a third for the **light and finish**.
- 4.3.2 Run `engine/atlas3d.py plan`. It picks from the 3D Style Map, blocks every style used in an earlier film, blocks every pair of
  surfaces used before, and steps back from surfaces used in the last three films.
- 4.3.3 The style must mean something: frozen = ice and porcelain, squeezed = rubber, heat = thermal camera, measuring = blueprint. A style
  that only looks nice is replaced.
- 4.3.4 Ved must still read as Ved at phone size: the people only take surfaces marked hero-safe, and his eyes stay alive in all of them.
- 4.3.5 Put the biggest contrast where the story turns, and related styles where one thought goes on.

### 4.4 Plan Ved and the people
- 4.4.1 Ved has a role and something to do with his hands. At least 3 sizes: wide, medium, close.
- 4.4.2 Other people are in at least a third of the shots and have their own business (they walk, look, react late, judge him).
- 4.4.3 Write the acting as: what he wants, what stops him, the face he makes. Then the body, then the hands, then the eyes.

### 4.5 Plan the camera, the numbers and the cuts
- 4.5.1 Open on the strange thing already happening. Every shot moves, and at least 4 kinds of move are used in a Short.
- 4.5.2 Numbers go on chips that land on the spoken word; a process is built one part at a time; a verdict is a stamp. At most 2 texts at
  once, in the top fifth, clear of faces.
- 4.5.3 Choose 2 or more places where the **style changes inside the picture** (the same shot rendered in both styles, one wiping over the
  other on a word). Everything else is a hard cut on movement, or a whip or zoom blur when we travel.

### 4.6 Checkpoint 1: the sheet
- 4.6.1 `film.py` renders two stills per shot, small, in final styles. Look at every one.
- 4.6.2 Ask of each: what is the line, can I tell with the sound off, is it still Ved, have I seen this look before?
- 4.6.3 Fix and render again before step 5.
<!--s5-->
## Step 5. Shots in Blender

### 5.1 Build the place, one rung at a time (`keyword-ladder-3d.md`)
- 5.1.0 The ladder is not optional. It runs on every person, prop and place, in code, and its sheet is looked at before the full render.
- 5.1.1 Big shapes first, in grey: ground, horizon, main form. Check size against Ved (he is 2.1 units tall).
- 5.1.2 Noise displacement: ground, rock, cloud and cloth stop being perfect.
- 5.1.3 Procedural modelling: real parts from rules (roofs, windows, awnings, chair slats).
- 5.1.4 Instanced detail: many small repeats, each one a little different (trees, fruit, stars, stones).
- 5.1.5 Materials: plain named materials only (`land`, `wood`, `snow`). The style engine dresses them later.
- 5.1.6 Shadow: one clear sun, soft contact under everything that touches the floor.
- 5.1.7 Water, if there is any: ripples, sky in it, foam at the edge.
- 5.1.8 Light in the air, if the line needs it: beams, mist, heat.
- 5.1.9 Sky: a dome with a real gradient. It takes the style too (bands, dots, glass cells, weave).
- 5.1.10 Particles that carry the action: snow, sparks, heat, molecules.
- 5.1.11 Glow and colour, last and light.
- 5.1.12 Skip a rung that has nothing to do. Rungs that need each other (5 and 6) are done together. Look after every rung and keep it
  only if the frame got better.

### 5.2 Animate: natural, never boxy
- 5.2.1 Pose first: one clear silhouette per beat. Then timing. Then the in-betweens.
- 5.2.2 Everything soft runs on springs (`spring()`): head, chest, hands, brows each at their own speed, so no two parts stop together.
- 5.2.3 Eyes go first, then the head, then the chest. A blink hides every big turn of the eyes.
- 5.2.4 Small wind-up before a big move, overshoot, settle. Weight goes down before it goes up.
- 5.2.5 Feet are planted and never slide (`walk()`); hips rise and sway; arms swing against the legs.
- 5.2.6 Nobody is ever frozen: breath, sway and small looks run under every pose.
- 5.2.7 The mouth follows the voice's mouth shapes; brows and chest nod on loud syllables. Only Ved speaks.
- 5.2.8 Props obey gravity: they tip, fall, bounce less each time, and make the thing they hit react.
- 5.2.9 Styles made by hand (clay, puppets, cut paper) may run on twos; skin and water never do.

### 5.3 Camera: an operator, not a rail
- 5.3.1 `cam()` follows a little late, drifts like a hand and takes a small knock on impacts.
- 5.3.2 30-45 mm for people, wider only to make something huge. Focus is on the eyes unless the story says otherwise.
- 5.3.3 The move has a reason: push in on a thought, pull back on a truth, crane up with something that rises.

### 5.4 Dress it in the plan's styles (`engine/style3d.py`)
- 5.4.1 People and world are dressed separately, each with its own surface, scale, palette and line.
- 5.4.2 Light comes from the style's light kind, limited to what the scene allows (`lights=`), so noon never turns into night by accident.
- 5.4.3 Look at the eyes, the skin, the white shirt and the black hair in every style. Dark things must stay dark.
- 5.4.4 Surface grain is checked at full size: it must not shimmer when the camera moves.

### 5.5 Render
- 5.5.1 Stills and the motion check (a strip of frames of the hardest shots) in the cloud, never on the owner's PC.
- 5.5.1b `engine/fresh.py <film>` says PASS. Then ask the owner and wait for his yes (`laptop.md`).
- 5.5.2 Finals on the owner's laptop with `laptop/night.py`, one shot at a time, frame by frame, so a stop loses nothing.
  Never two renders at once: his card has 4 GB, and a second one makes both about 15 times slower (2027-01-02).
  Never build or render heavy things inside his open Blender window; it freezes it.
- 5.5.3 Shots are rendered to the frame count in `timing.json`. If the voice changes, render again; never stretch.
- 5.5.4 A style change inside a shot: render the overlap twice (`film.py ... prev`) and wipe in the edit.

### 5.6 Keep it
- 5.6.1 New places, props and people are saved and tagged. The shot file is the record of how they were used.
<!--s6-->
## Step 6. Edit

### 6.1 Assemble
- 6.1.1 `shots.py` frames -> film finish of the style -> rung 10, bloom and colour grade (`grade.json`, measured and corrected) -> one clip per line (`engine/finish.py`).
- 6.1.2 `build_job.py` puts each clip full-frame under its line, with the chips and stamps from 4.5.2. Captions as in 2D, at 0.8 height.
- 6.1.2b The house grade is off in 3D jobs (`style_override.grade.enabled` false): rung 10 has already graded each shot; two grades crush it.
- 6.1.3 In-picture style changes (4.5.3) are wiped on the stressed word. Travel cuts take a whip or zoom blur; the rest are cuts on movement.

### 6.2 Checkpoint 2: the rough cut
- 6.2.1 Watch it whole: hook in 2 s, every text readable, no dead moment, the joke lands.
- 6.2.2 Watch it once without sound: is the story still there?
- 6.2.3 Render again only the shots that need it.
<!--x7-->
### 7.4 3D only
- 7.4.0 The sound to aim for is the toast film's: `docs/sound-reference.md`. `python3 -m autopilot.soundref jobs/<id>/job.json` after the mix.
- 7.4.1 The animation writes the cue list: every contact frame in `shots.py` (a step, a drop, a door) is a cue, so sound and picture agree
  to the frame.
- 7.4.2 The sound may hint at the material (rubber squeak, paper rustle, brass ring), still from real recordings.
<!--s8-->
## Step 8. Checks (the nine gates; all measured, then looked at)

| # | Gate | Pass |
|---|---|---|
| 8.1 | Voice: every line heard back through the finished mix | each line clear, background at least 12 dB below |
| 8.2 | Ears: loudness and peaks | -14 LUFS within 1, peak at most -1 dB |
| 8.3 | Sync: effect against picture | median under 20 ms |
| 8.4 | Director: hook, reading, pace, camera, silences | its report; each miss fixed or told to the owner |
| 8.5 | Picture: `graphics-checklist-3d.md` | no red |
| 8.5b | Surface: full-size crops of skin, cloth, hair and ground; nothing smooth or glassy that is not glass | crops looked at |
| 8.6 | Motion: no frozen stretch over 0.5 s, no popping, no sliding feet, no limb through a body | strip of every shot looked at |
| 8.7 | Ved: recognisable in each style; eyes, hair, shirt right | close still per style |
| 8.8 | Styles: at least 2 per shot, none used in an earlier film, no pair repeated | `plan.json` against `used.json` |
| 8.9 | Assets: each one REUSE, VARIANT or NEW for a stated reason; new ones saved | `assets.json`, `library.json` |
| 8.10 | Fresh: nothing copied from an earlier film | `engine/fresh.py` PASS, and the sheet laid beside the last films' sheets |

- 8.10b A failed gate goes back to the step that owns it, not to a patch at the end.
- 8.11 What still fails is told to the owner in plain words, with the number.
<!--x9-->
### 9.4 3D only
- 9.4.1 The night run never uploads. It pushes the film to the `media3d` branch and marks it `ready`; the day's slot posts it at the usual time.
- 9.4.2 His notes go into this file the same day. Only `ved3d/`, the film's job folder and the shared memory are committed; 2D files are left alone.
- 9.4.3 Update `next-time-3d.md`: what is fixed, what this film could not do. Save new assets and mark its styles used.
<!--never-->
## Never (3D)
- Never use an old film as the pattern for a new one: not its order, jokes, cameras, styles, chips or code (owner, 2027-01-02).
- Never touch the owner's PC for 3D work before he says yes that day. Silence is a no.
- Never put a style on a bare, smooth model. The ten rungs come first (owner, 2027-01-02: "too smooth, too shiny, like made of glass").
- Never change the 2D method, its skill or its schedule from here.
- Never reuse an asset that needs an excuse. Build the right one.
- Never use the same style pair twice.
- Never do heavy work in the owner's open Blender window.
- Never let a style eat the face: if Ved is not Ved, change the style.
- Never draw known characters, brands, country borders or a living artist's own work; a style is a craft, not a copy.

## Never (carried over from 2D)
