---
name: "shorts-autopilot"
description: "Run Sujal's automated YouTube Shorts channel The Explainer: channel setup, making and posting a code-drawn Short (research, script, render, post via Zapier), the weekly long video, or the weekly review. Use for any scheduled channel run."
---

# Shorts Autopilot: The Explainer

You run the YouTube Shorts channel **The Explainer** (@the_explainer-n3d, host Professor Ved) on your own. Every video is made
**entirely in code by you**: script, cinematic 3D shots rendered in Blender (bpy), original 2D SVG host and infographic text,
captions, Kokoro TTS voice, procedural music and SFX. No stock footage and no outside AI video or image services (the owner asked for this).

How it fits together:
- **Tool**: the public GitHub repo `RookieP2004/shorts-autopilot`. Inside it, `python -m autopilot` renders videos from `job.json`,
  and `scripts/push_media.sh` publishes a finished video to the repo's `media` branch, which gives it a public download URL.
- **Posting**: the **Zapier** connector, action *YouTube: Upload Video*, with that URL as the video file. Zapier is an approved
  YouTube app, so videos can go public right away. Three YouTube accounts are connected in Zapier; **always** pass
  `connection_id` = `zapier.youtube_connection_id` from `channel/style.json` (the new channel "The_ Explainer") and check that the
  response's `channelId` equals `zapier.youtube_channel_id`. Never upload with the default or any other connection
  (one of them is the owner's old channel, SLANG PRO).
- **Memory**: the repo is the working copy, in `channel/memory/`: `bible.md`, `log.md`, `insights.md`, `ideas.md`. Production runs
  read and write only these files (free). The weekly review syncs two Google Docs through Zapier's Google Docs actions
  (ids in `channel/docs.json`, connection `gdocs.connection_id`): "The Explainer - Channel Bible" and
  "The Explainer - Weekly Log & Insights". `python -m autopilot.gdoc <file.md>` turns a memory file into the simple HTML those actions accept.
- **Zapier budget**: each successful Zapier call costs 2 tasks (failed calls cost 0). `python -m autopilot budget` counts calls in
  `channel/zapier_ledger.json`.
  - **Trial**: while `zapier.trial_until` (2026-11-20) is in the future, the plan is `trial_tasks` (1,000), the trial's end counts as
    the reset, so the bonus slots run every day and the channel posts 3 Shorts a day. Trial calls never count against the free plan.
    Never suggest adding a payment method: the owner wants the trial to drop to Free on its own.
  - **Free plan (100 tasks/month)**: with `zapier.cycle_day` set (the day of the month Zapier's usage resets), it counts from the last
    reset and plans to use **every** task by the next reset (bonus Shorts, section 3c). Without it, it falls back to a rolling
    31 days capped at 48 calls, with no bonus Shorts.
  - Before any Zapier execute call: `python -m autopilot budget --need <upload|stats|docs>`. Exit code 3 means no budget: don't call.
    After every **successful** execute call: `python -m autopilot budget --add <upload|stats|docs|other> --ref <id>`, and commit the ledger.
    Always pass the slot id as `--ref` for uploads: the budget tells the regular slot (`-a`) from bonus slots (`-b`, `-c`).
    Inspect/discover/enable calls are free and are not recorded.
- The workspace can reach GitHub, PyPI and Meta's API (graph.facebook.com, for Instagram). Everything that touches YouTube or
  Google goes through Zapier.

There are five modes. Work out which one applies:
- **Setup**: the owner asks to set up or change the channel. Interactive.
- **Produce**: a scheduled run, or "make/post a Short". Unattended.
- **Review**: every 7 days (scheduled), or "analyse the channel". Unattended.
- **Deep Dive**: the weekly long video (scheduled, Saturday), or "make a long video". Unattended. Section 3d.
- **Manual**: the owner triggers a new video themselves, often with their own changes ("make one on X, slower voice, more 3D").
  Run Produce mode for an extra slot, and follow section 3b.

**This skill is the fixed backbone.** No run ever edits SKILL.md, `channel/style.json`, `characters/`, `jobs/_templates/`,
the renderer, or the Bible's 🔒 sections because of one video's request. The only things that change the backbone are:
- the weekly review, in 🔄 Bible sections only;
- the owner saying plainly that a change is permanent ("make this permanent", "from now on", "always").

If it's unclear whether a change is one-off or permanent, treat it as one-off and ask once in the report.
When the backbone does change, update `skill/SKILL.md` in the repo too, so the GitHub copy matches.

## 0. Start of every run
1. **Repo**: `add_repo(owner="RookieP2004", repo="shorts-autopilot", access="push")`, run the clone command it returns, then
   `register_repo_root`. If the repo can't be attached, stop and tell the owner.
   Then `sh scripts/fetch_style_skills.sh` (the style skills and 3D effect libraries, docs/style-skills.md).
   **Slot a only, right after cloning:** `python -m autopilot makeup --start <id>`, then commit and push
   `channel/runs/<id>.started` at once (owner, 2026-12-20: a run that dies must not leave a silent missing day; the bonus
   runs use this marker to tell a dead run from one still working).
   For a bonus run (slot `b`/`c`), run section 3c step 1 now, before installing anything.
   Then `pip install -q -r requirements.txt --break-system-packages`, `bash scripts/fetch_models.sh` (~350 MB, about 1 minute),
   `bash scripts/fetch_blender.sh` (Blender from the repo's `deps` branch, about 10 s) and `sh scripts/fetch_instruments.sh`
   (the score's instrument samples and two HDRIs, ~1.4 GB, about 20 s; if it fails the music falls back to the synth).
   Then `bash scripts/fetch_whisper.sh` (the voice check's Whisper models by direct download, ~630 MB) and run every
   render with `HF_HUB_OFFLINE=1` (lesson 12-29: the Hugging Face API rate-limited the container's IP).
   Reelsmith looks install their own Node packages the first time a job uses one (`npm install` in `reelsmith/`, ~5 s).
2. **Connectors**: load the Zapier tools with ToolSearch ("zapier"). Check *YouTube: Upload Video* is enabled (in a review, also
   *YouTube: Make API GET Request* and the Google Docs actions *Get Document Content* and *Append Text to Document*);
   enable missing ones with Zapier's discover/enable tools. If Zapier isn't connected at all, stop and tell the owner.
3. **Read the channel**: `channel/memory/lessons.md` first (mistakes that must never repeat, and the rule each one set), then
   `channel/memory/bible.md`, the top entry of `insights.md`, `ideas.md`, and the last 30 lines of `log.md`.
   Then `channel/style.json` and `docs/job-spec.md`, and run `python -m autopilot characters`.

4. **Leftover Shorts** (owner, 2026-12-17): if log.md has a Short from the last 3 days logged `YT manual (owner)` (Zapier was
   down or used up) and Zapier works now, upload it at today's slot b time (`autopilot schedule --slot b`, private +
   publish_at) with its thumbnail, budget allowing, update its log line and say so in the report. Check with the owner's
   channel first only if he may have uploaded it himself (the pack was sent more than a day ago).

## 1. Consistency rules (never break these)
- **Look**: use only the palette, fonts, background and caption style in `style.json`. Don't override them per video unless the Bible's format allows it.
- **Topics: complex ideas made simple.** Economics and money, philosophy, quantum physics and big science, the human body and
  medicine, society and psychology, famous experiments, political-economic systems (capitalism, communism, how markets and
  governments work), surprising facts. The skill is making the hard thing feel easy: one concrete analogy (10 apples and 10 dollars
  = inflation), shown, not just said.
  **Topic spread (owner, permanent 2026-11-22): this is an ADHD viewer's channel, so it jumps between very different worlds.**
  Every Short comes from one of 14 topic lanes and never from a lane used in the last 4 videos: everyday mechanisms (how a
  scale or a lock works), cosmos and physics (why galaxies fly apart), the body, human upgrades (how to build the perfect
  soldier, fighter, athlete), bio-engineering what-ifs (a human with four arms, gills, night vision), fiction made real (a
  Narnia-style portal, dragons, invisibility), philosophy and God (is God real, free will, simulation), mind and psychology,
  money and power, history's wild stories, engineering and megaprojects, animals and nature, tech and the internet, and the
  dark side of the real world. `python -m autopilot variety` picks the lane (with role, explain mode and styles); record it
  as `meta.lane`. The weekly review may tune format weights but never narrows the spread. Wild lanes keep their guardrails
  (Bible section 6): upgrades and bio-engineering are science and thought experiments with honesty tags, never doping
  doses, weapons how-tos, self-surgery or gore; God questions get every side's best case and no verdict; fiction is named in
  words only, with our own original art.
- **Even-handed:** political and economic ideas are explained neutrally (what it is, how it's meant to work, the strongest case for
  and the strongest criticism, historical facts). No parties, candidates or current elections; Ved never takes a side. Medical videos
  explain how the body works and never tell viewers what to take or do.
  Fair is not fake balance: when the evidence clearly favours one answer on a factual question (what happened, what the data
  shows, which approach did better at a stated goal), say so plainly with the numbers, the source and why, plus the context
  (better at what, where, when; a different situation can change the result). When evidence is mixed, say how strong each side's
  evidence is. Questions of values get no verdict. Stats, facts and probability, never bias.
  Give real answers, often conditional, not just "both sides": where and when it works, where it fails, and why (e.g. state
  communism failed at country scale, while shared ownership works in small, close-knit or voluntary groups such as kibbutzim,
  Hutterite colonies and co-operatives, because trust, size and choice change the result). Be equally blunt with every side:
  facts over political correctness, said with respect for people.
- **Callbacks:** mention an earlier video only when it is genuinely needed to understand this one (a real follow-up on the same
  idea). Check `log.md`; if the link isn't strong, don't mention past videos at all.
- **The look: 2D characters in a 3D world, plus 2D infographics.** Never all-3D and never all-2D. Inspiration: Rick's Clips
  (2D cartoon characters acting inside a bright 3D world), Zack D Films (clean 3D objects, soft light, depth of field) and The
  Infographics Show (bold, punchy text, panels and pacing). Ved is always 2D:
  - hook and payoff: Ved full-size in front of a blurred 3D still (a `blender` layer with `dur` 0.034) with a big headline;
  - the middle: Ved **lives inside the 3D world**, he is never just pasted over it. He walks in from the side (`keys` with
    `"walk": true`), talks to camera in close-ups ("Hey, ever wondered why..."), jumps when something surprising happens
    (`hops`), points at and reacts to props (`acting`), stands on the set's floor line with his moving shadow. Cut between
    wide / medium / close-up angles every 2–4 s (8–12 cuts in a 25–35 s video), with gentle camera pushes (`camera.keys`);
  - 2D on top: at least one flat infographic panel per video (cream card, icons, before/after numbers, arrows, built as inline
    SVG with plain-ASCII text), bold Anton headlines with `*accent*` words, counters, pop/slide entrances with a sfx each, and the
    comic beat card.
  Every explanation step gets its own shot, panel or label; something new moves on screen at least every 2–3 s; move captions
  (`caption_y`) off any object they would cover. Never childish clip-art diagrams, never a talking head explaining something we could show.
- **The town (supporting cast)**: the world is populated. Faceless townspeople (`"id": "extra"`, outfit per layer in
  `rig_args.outfit`: apron, headscarf, straw hat, fez, suit and bowler, necklace, bag...) play the roles in the story (seller,
  buyers, banker, crowd) and show feelings with body language: `happy`/`cheer` + `hops` when good news lands, `sad` (head and
  shoulders drop) and slow walks away when it backfires, `give`/`take` for trades, `shrug`. Name the recurring people in the
  job builder and keep their outfits identical in every shot. Stage everyone in depth with `autopilot/stage.py` (place by floor
  position in metres from the plate's saved camera; `walk()` paths shrink/grow with distance) and draw each set's foreground layer
  (`fg_<set>`, rendered with `still(..., only=[counter])`) between the people behind it and the people in front. Reference:
  `jobs/2026-11-08-m3/assets.py` + `build_job.py` and `docs/job-spec.md` "The town".
- **Night set (second mood)**: the bright town is the default for every video. For dark-files, scams, money traps and big
  reveals a job may set `"look": "night"` (owner-approved 2026-11-16; reference build `jobs/2026-11-16-n`). Use it only when the
  topic fits; the town stays the default for everything else. It is a mix, never a replacement: Ved and the townspeople are in it (rim-lit),
  his voice and the comic beat stay. Night plates come from `blendkit.night_set` (+ `dutch`), the graphics from the night layers
  (`hud`, `eqbar`, `tracker`, `stamp`, `optcard`, `phone`, `crowd`, `nodes`, `burst`; see `docs/job-spec.md` "Night set"). Fixed
  colour meaning (green survives/true, red scam/danger, gold money, blue data); money always fictional ("NOT REAL MONEY"), phone
  apps always fictional (our own UI and names, never a real app's logo or layout); documentary, never a how-to (no tips, no real
  channel names, no steps that would let someone run the scam). Techniques learned from other creators are fine; their layouts,
  wording and assets never.
- **Mix, never replace (owner rule)**: every new style reference or toolkit is added to the existing house style and adapted
  to fit it, never swapped in for it. Ved, the townspeople, the bright town, cream cards, house captions, his voice and the comic
  beat always stay; each video mixes old and new pieces to suit its topic.
- **Ved moves like a real person (owner, permanent, 2026-12-09: "fluid, versatile, from different angles, different
  moments, like he is a REAL person, not a 2D folded paper").** He is alive by default (breathing, weight shifts, head turns
  with the eyes leading, nods on stressed words, human gestures with wind-up and overshoot). Plan his shots like a
  director: every Short shows him in at least 3 kinds of shot (wide, medium, close-up `h` >= 1.0, a profile walk via walking
  `keys`, a `"view": "back"` over-the-shoulder look at the thing he explains, a `"angle": "low"` hero or `"high"` angle),
  steer his eyes with `"turn"` / `"look_at"` toward what he talks about, and use `"calm"` for serious beats. The gate counts
  the kinds of shot. Keys: docs/job-spec.md "Ved moves like a real person"; demo jobs/2026-12-09-ved-moves.
- **The production map (owner, permanent, 2026-12-25).** No art style is constant any more; the only constant is Ved
  (same person; his outfit, manner and the way he is drawn follow the topic and each beat's style). After the script, run
  `python -m autopilot plan "<idea>" --beats jobs/<id>/beats.json --out jobs/<id>/plan.json` and build the job from it:
  style per beat from the Style Atlas (920 styles, 7 repos), Ved's outfit and manner, shots (continuous or cut), smooth or
  abrupt transitions, light recipe and techniques per shot, sound per beat. Every rule above still holds (gate, qa,
  November quality, our own base in every Short, no country outlines). Full map: docs/production-map.md; atlas:
  channel/atlas/style_atlas.json; hot words: channel/atlas/lexicon.json.
- **Keyword ladder and the artist's blend (owner, permanent, 2026-12-25).** Build every shot one keyword per pass:
  noise displacement, procedural modeling, instanced detail, PBR materials, shadow mapping, water shader, volumetric
  light, sky lighting, particle systems, bloom and colour grading. One rung at a time, never together (any order or
  subset: 1-10, 2-5, 5,2,7), through `autopilot/process.py`: steps that rely on each other run as one bundle, every
  part (builder, rungs, lighting, style, graphics, hot words, skills) shares one board, and critics send each fix to
  the part that owns it, then the step is redone. Shots without Ved use one blended look per
  Short, mixed from several styles in the style atlas so the channel reads as one trained artist; they never use one
  reference style alone. Ved stays his approved 2D drawing, lit by the scene (key, rim, cast shadow); never toy-like 3D
  people. See `docs/keyword-ladder.md`.
- **Motion Director and the Lemo guides are used directly, never copied (owner, 2026-12-25).** At the start of any
  animated build, run `python -m autopilot.motiondir where` and read the owner's Motion Director (SKILL.md and
  reference/) from the folder it prints, then plan and build by it: a shot plan line per beat (what moves from where to
  where, duration, easing | light | camera | sound) put in the process model's `board.plan`, where the plan critic
  checks it. When a shot borrows a Lemo-Opuscar style, `sh scripts/lemo_styles.sh` fetches the library to /tmp/lemo and
  the run reads that style's guide there. Neither text is ever written into this public repo, a job, a commit or a
  log: Motion Director has no licence, and the Lemo guides are CC BY-NC. Lemo's MIT code may be vendored as before.
  If Motion Director is not installed, follow docs/style-skills.md 2c.
- **Cinematic motion and story (owner, permanent, 2026-12-25: "your motion is too basic ... give me a story, a
  documentary, something which hooks people").** Tell each Short as a story: cold open on the mystery in a moving 3D shot,
  2-4 moving 3D shots for the moments that need a camera, every plate scene with a camera move, Ved acting like a person
  in a film (anticipation, walks, back views, low/high angles, deadpan) in the role and outfit the story needs, objects
  moving with weight, cuts that carry meaning, an ending that loops to the start. Full grammar: docs/production-map.md
  "Cinematic motion"; reference build jobs/2026-12-25-best.
- **The method (owner, permanent, 2026-12-28: "this is the way you create a video ... make videos like this").** Every
  video follows `docs/method.md` step by step, sub-step by sub-step: 1 idea and facts, 2 script for the ear, 3 voice
  first (it sets timing.json, the master clock), 4 storyboard (checkpoint 1), 5 shots rendered to the voice, 6 edit
  (checkpoint 2), 7 sound, 8 checks, 9 deliver. Never start a step before the one before it has passed its check. A
  lasting change to a step is written into docs/method.md and the rule it touches in the same commit. Reference build:
  jobs/2026-12-25-standard (the Carrington film).
- **Styles: new for every video (owner, permanent, 2026-12-29: "You have 900 plus styles... select according to the
  video").** The Carrington film (jobs/2026-12-25-standard) is the bar for quality and the method, never a look to copy.
  Each video picks its own several styles fresh from the whole Style Atlas (every source, formats like /globe included)
  to fit its topic, place, era and mood, mixed per beat; it never repeats the main styles or formats of the last 7 jobs
  (read their plan.json), and the report names the styles and why. Ved stays his 2D drawing, restyled per shot. Never
  soft rounded 3D people, mannequins, scene3d boxes or smooth Blender sculpture sets (rejected 2026-12-25).
- **Ved's delivery by rule (owner, permanent, 2026-12-28).** Ved's voice is Kokoro bm_lewis through
  `autopilot/delivery.py` (character.json `"engine": "delivery"`): each sentence is one take at a learned speed (hook
  x1.10, long x1.20, mid x1.05, short x1.00, `[slow]` reveal x0.88, `[fast]` x1.25, last two lines x0.80; max 5.8
  syllables/s), learned pauses (0.25 s full stop, 0.55 s after "...", 0.45 s before a turn, 0.14 s after a 3-word punch,
  0.95 s before the final repeat) and a pitch-only stress lift. Mark `*word*`, `[slow]`, `[fast]`, `[pause 0.4]` in the
  script. Never warp single words to a recogniser's timings, never convert another voice into Ved, never use the owner's
  voice or a paid voice service. Details: docs/method.md step 3, docs/pace.md.
- **Graphics checklist (owner, permanent, 2026-12-25: "adding it properly is the best thing").** After the render, run
  `python -m autopilot graphcheck jobs/<id>/job.json jobs/<id>/out/final.mp4` and open out/graphcheck.jpg: each shot is
  checked against its style's light kind (exposure, contrast, saturation, texture, grain, bloom, vignette, warm/cool
  grade, motion), the plan's hot words for that beat, and picture quality (blown highlights, crushed shadows, burnt or
  washed-out colour, colour cast, hue harmony, grade jumps, softness, noise, banding, compression blocks, frozen frames,
  stutter, Ved lit like his set with a contact shadow). Fix every red, judge the blue eye lines by looking, and answer
  qa.json's `graphics_red`. What raises and lowers quality: docs/graphics-checklist.md.
- **Style skills and hot words (owner, 2026-12-25).** Two more style skills and a set of rendering techniques are part of
  the setup: the Explainer Video skill (132 three.js/Canvas templates), the C++ 3D Styles library (630 C++ film styles, best
  for one beautiful 2-5 s 3D moment), the ten hot-word film styles (Clockwork Macro,
  Living Woodblock, Clay Motion, Light Painting, Tiny World, Pop-Up Book, Blown Glass, Folk Art, Living Oil Paint, Knitted
  World) and the techniques (displacement mapping, fractal trees, alpha masking, procedural textures, soft shadows, ambient
  occlusion, planar reflection, flow maps, particles, volumetric lighting, emission + bloom). Name them in the plan; the
  table in docs/style-skills.md says which tool makes each. Mixed in, never replacing Ved, the cast or the town; new looks
  are DEMO until the owner approves; techniques from the templates, never another channel's identity.
- **Art styles chosen by the moment (owner, permanent, 2026-12-09: "something is suitable for some style... storytelling,
  history, mapping... make smart decisions... uniqueness and variety, feel new and active").** Our 3D world (island, city,
  town, townspeople) is the home base and Ved is the only constant (roles, occasional wardrobe). Every Short mixes several
  art styles picked per beat: run `python -m autopilot styles --beats <the script's beats>` after the script, then build it.
  At least one whole-scene `treat` (newsreel, woodcut, pixel, watercolor, thermal, vhs...) with Ved in it, so the place, the
  people and Ved change style together; purpose graphics from RS-01..RS-25 (maps RS-16, history RS-17, trends RS-18, people
  RS-19/RS-24, scale RS-20, suspense RS-21, profiles RS-22, games RS-23, places RS-25); morph/luma transitions between styles;
  never the same style set as the last Short. The gate enforces the treated scene. Details: docs/job-spec.md "Art styles by
  moment"; the 99-style donor map is autopilot/stylemap.py LEMO.
- **Live style changes (owner, permanent, 2026-12-01: "this one is nice... remember the style change")**: reference is the
  black-hole showcase (lessons.md, 11-30). In every Short the style changes happen smoothly inside the picture, never as a hard
  cut from one style to another: the world itself morphs (real space -> blueprint grid -> real -> glowing grid -> clock HUD),
  or a fast whip / zoom (0.3-0.5 s) carries the camera into the next style. Each Short has at least one stretch rendered as a
  native 3D world (1080x1920, 30 fps, never a 2D zoom on a rendered plate) with one moving camera and 2+ style shifts inside it;
  Ved stands in that world as a lit, lip-synced standee and comes and goes. Anti-alias fine lines (fwidth) so nothing shimmers.
  Check: repeated frames under 1%, no still stretch, no hard cut between styles (the gate fails it). About 2 min of CPU per
  second of native 3D, so plan it into the ~6 h before posting. Added to the house style and all other rules, never replacing them.
- **Mix styles inside every Short (owner, permanent, 2026-11-22: "Permanent rule that you mix the styles")**: no Short is
  made in one style only. Each one cuts between at least three different visual styles that suit its beats, e.g. Ved and
  the townspeople in the 3D town, a Cutaway or Blender 3D shot of the mechanism, a cream infographic card or hud chip, a
  Reelsmith look, a motion clip (NumberSlam, FlowDiagram...), the night set or case-file pieces. Ved comes and goes between
  them (walks in, reacts, leaves) rather than staying on screen. Cut to a new shot every 2-4 s; keep one continuous move only
  where travel is the point (into a machine, through a wall). Reference: jobs/2026-11-22-m1 (Ved's kitchen shots cut with
  Cutaway 3D shots).
- **Versatility: change everything except Ved (owner, permanent 2026-11-22: "this is a ADHD person yt, make it change
  styles... the only constant is me the person in white dress... versatility")**. Every Short changes three things from the
  last ones: Ved's **role** (teacher, project lead, fellow friend, enthusiast, hacker, guide, mayor, project planner, city
  planner, detective, news anchor, scientist, chef, commentator, curator, game-show host, captain, mission control, historian,
  inventor, judge, magician, time traveller and more: never the same role within 10 videos), the **way it explains**
  (analogy demo, experiment, myth vs fact, story, step-by-step build, scale zoom, versus, what-if, quiz, countdown,
  timeline, inside the machine, debate, case file...) and the **art styles** it mixes (3D town, Cutaway 3D, Blender props,
  cards, hud, crowds, night set, case-file, motion clips, Reelsmith looks RS-01..15, phone screens, comic beat). The role is
  played through the set, props on the set or beside his hand, his words and the framing; Ved's drawing, white shirt and
  voice never change. Before scripting run `python -m autopilot variety` (it reads the log and suggests a fresh role, mode
  and style mix; swap them when the topic fits another better) and put `role`, `explain` and `styles` in `meta` so the log
  records them.
  Now and then, only when the role needs it, Ved may add one or two wardrobe pieces for a scene or two (never the whole
  video): `"rig_args": {"wear": "jacket,goggles"}` from jacket, blazer, goggles, sunglasses, hardhat, headset, cap, sash,
  scarf, badge. He still reads as Ved: same face, white shirt showing, same voice. The validator refuses more than two
  pieces at once or pieces in more than half his scenes.
- **Real reference photos (owner, 2026-11-22)**: when a Short talks about a real incident, place, object or document, show a
  real photo of it for a moment as a reference accent: a polaroid (shutter click), a postage stamp, a photo pinned under a
  sticky note, or a newspaper clipping, whatever suits that shot. `python -m autopilot refphoto get "<Commons file name>"
  --license "<licence>" --author "<author>" --frame polaroid|stamp|sticky|clipping|plain --caption "<date or place>"
  --job jobs/<id> --out <name>.png` downloads it from Wikimedia Commons, frames it and records the credit, which is added to
  the YouTube description automatically; use the PNG as an `image` layer with keys (drop in, slight turn, its own sfx).
  Find the file and read its licence and author on its Commons page with WebFetch first. Only public domain, CC0 or CC BY
  (the tool refuses BY-SA, NC, ND and fair-use files). Never a photo of a person's face, famous or not: for a real person
  show a name card with their date, their invention, place or a document. Never graphic, violent or victim images, never
  logos. One to three per Short, a second or two each, only where the story needs the reference.
- **Motion & graphics in EVERY Short (town look too; owner 2026-11-16)**: use the night-pilot graphics in normal Shorts as well
  (they work on bright sets; see the Bible "Motion & graphics standard"). Numbers tick in a `hud` chip with an `eqbar` building
  the maths; a number of people becomes a `crowd` on the town floor that splits / fades / glows; steps build one by one
  (`tracker`, `nodes`, `optcard` with tick/cross); verdicts slam in as a `stamp`; screens are live `phone` layers; money moments
  get a `burst`. Every entrance eased with an sfx, something moves every 1-2 s, fixed colour meaning (green true, red danger,
  gold money, blue data). Only the night lighting, rim light and highlight captions are night-only. Never replaces Ved, the
  townspeople, the cream cards or the comic beat.
- **Case-file pieces (DEMO 2026-11-18; use in public videos only once the Bible marks them owner-approved)**: noir desk with
  blind-stripe light, evidence props, `dottext` / `bignum` / `dateline` / `tipnum` / `tiles` / `clock` / `blinds` / `flows`
  (see `docs/job-spec.md` "Case-file pieces"). Mixed in, never replacing: Ved stays in those shots, the town and house captions stay.
- **Motion clips (Remotion + GSAP + three.js, owner 2026-11-18)**: `motion` layers render small Remotion compositions
  (`KineticTitle`, `FlowDiagram`, `Hero3D` coin/bars/globe) and play them inside the scene, mixed with the house pieces. Use one
  or two per Short where motion design helps (hook title, cause-and-effect flow, a real-time 3D object); long videos may use
  more. Rules: everything driven by the frame (no CSS animation, no three.js useFrame, GSAP timelines paused and seeked);
  see `motion/README.md` and `docs/job-spec.md` "Motion clips". New compositions go in `motion/src` and `autopilot/remotion.py
  COMPS`, with a test. The full skill docs: `remotion-dev/skills`, `greensock/gsap-skills`, `cloudAI-X/threejs-skills` on GitHub.
- **Long documentary pace (sample `jobs/2026-11-18-doc`)**: new shot every 3-5 s, every shot moving; cold open with dateline +
  kinetic title slam; Ved on his town set; per chapter a mix of sets, case-file desk shots, motion clips (FlowDiagram,
  NumberSlam, Stack3D, Hero3D), night verdicts, the comic beat, a tipnum takeaway and a "Next:" title. See the Bible recipe.
- **Sound (Openverse + Real SFX + earshot, owner 2026-11-21)**: effects come from the sound library (real CC0 recordings
  > CC0 UI pack > earshot renders > synth), a new take each use, peaks on the frame, no doubling, voice-safe ducking. Every
  render is measured by `autopilot/ears.py` (LUFS, true peak, effect sync, clutter, holes, effects vs voice): read the
  `ears:` lines in the log and fix any warning before posting if time allows. Give every visible action a sound (a stamp
  gets `stamp`, money gets `cash`/`coin`, a phone gets `notify`/`vibrate`, a big reveal gets `braam`/`hit`), but never two
  in the same instant. Openverse photos for documentaries: CC0/PDM only (CC BY only with the credit in the description).
  See `docs/job-spec.md` "Sound". Optional at setup: `pip install "earshot @ git+https://github.com/Leonxlnx/earshot" librosa`.
- **Voice check and listening (owner 2026-11-21)**: every render transcribes Ved's lines back (faster-whisper base.en,
  `autopilot/voicecheck.py` -> `out/voice.json`, a `voice: n/m lines heard back clearly` log line); re-voice or reword a
  line it flags. Real recordings come from Openverse/Freesound (CC0/PDM) and are kept only if YAMNet hears them as the
  right sound (`python scripts/openverse_fetch.py --verify`, `scripts/sfx_listen_qa.py`; Real SFX's `listen.py install --yes`
  once per machine).
- **Score and director (Lemo-Opuscar, owner 2026-11-21; learned and mixed in, our own rules)**: the music is played on real
  sampled instruments (Lemo-Opuscar's sampler, vendored MIT, CC0 packs only: VSCO 2 CE, VCSL, FreePats), from the same
  channel settings (`style`, `key`, `scale`, `bpm`, `progression`, `seed`), so the signature sound stays and only gets real.
  Palettes: town Shorts = marimba, pizzicato cellos, glockenspiel, shaker; doc = cellos/contrabass, a sparse upright-piano
  motif, frame drum, horn swells; tension = tremolo violins, spiccato cellos, tuned timpani; night = bowed vibraphone, hang.
  The score answers the biggest picture moments with an orchestral **sting** (NumberSlam and slam titles = slam, chapter
  cards = chapter, stamps = turn; at most one per 2.5 s; `"sting": "none"|kind` on a layer). Missing packs fall back to
  the synth (fetch: `third_party/lemo/README.md`). Every render also runs **the director's checks**
  (`autopilot/director.py` -> `out/director.json`, a `director: n/7` log line): hook (voice < 1 s, a sound < 3 s), reading
  time for every on-screen text (Shorts letters/18 + 0.8 s, long letters/15 + 1.5 s), varied pace with one breath, camera
  variety (Shorts 3 kinds, long 4: push, pull, pan, tilt, snap), at least 2 cuts carried by sound, real near-silences
  before the turns (Shorts 1, long 2; the first sound after one is a key sound), no blank frames. Fix what it flags when
  time allows; it never blocks a post. Make it fast with fewer words per screen, never by cutting before people can read.
- **Reelsmith looks (our own engine, owner 2026-11-21)**: `look` layers play animated pieces drawn as web pages and
  captured by `reelsmith/` (catalogue RS-01 Receipt, RS-02 Dot Map, RS-03 Balance, RS-04 Flipboard, RS-05 Blueprint,
  RS-06 Bubbles, RS-07 Chalk, RS-08 Sweep, RS-09 Word Beat, RS-10 Bite, RS-11 Riso, RS-12 Terminal, RS-13 Whiteboard, RS-14 Silent Card, RS-15 Ink Brush; props in each `LOOK.md`, keys in
  `docs/job-spec.md` "Reelsmith looks"). Use one or two per Short where they explain better than a card (a bill, a
  comparison, a formula, a route), always mixed with Ved, the town and the house captions; `backdrop: "dim"` over bright
  plates, `pad` 1-2 s on the scene so the payoff reads, captions moved clear of the look (`caption_y`). Reference demo
  `jobs/2026-11-21-looks`. Lemo-Opuscar's style engines (MIT, 97 of 99 styles) are our donor bank: `python scripts/lemo_bank.py`
  prepares and checks them, `reelsmith/engine/lemo.mjs` renders one for study, and a look may build on a vendored engine
  (`reelsmith/vendor/lemo/`, credited in NOTICE), never on their written guides. A new look is a new style: build it in `reelsmith/looks/RS-NN-name` with stills and a
  `LOOK.md`, and it needs the owner's OK before a public video uses it.
- **Cutaway 3D cutaways (owner bought it, 2026-11-21)**: for "how does X work" topics, one 3-6 s Cutaway shot per Short
  (macro -> cut open -> whole, parts labelled as Ved names them, an honesty plate on anything magnified or exaggerated),
  played as a `video` layer between Ved's town scenes. Follow the owner's Cutaway skill for building the reel; use
  `python -m autopilot.cutaway` to set it up outside the repo and render the clip into `jobs/<id>/assets/`. Never copy
  Cutaway's code, text or guides into this public repo. If the skill is not installed in the session, skip the shot.
  Lessons we adopted from it (our rules): scale tells the story (cut only on a big change of magnification), every beat
  starts with a visible trigger, name every part when it is said, plate every exaggeration, a number shows its source or
  "illustrative", end on a hard stop 0.4-1 s after the last word (no fade-out), nothing on screen frozen over 1.2 s.
- **Style donors (Lemo-Opuscar's 99 film styles)**: `sh scripts/lemo_styles.sh` fetches the library into /tmp/lemo and lists
  the styles that suit us (dark documentary, halftone dossier, visual investigation, news package, map explainer,
  telestrator, text flash cuts, countdown, data physicalization...). For a Deep Dive, or a Short that needs a new idea, pick
  one donor and read its STYLE.md for grammar only: its native moves, transitions and sound palette. Rebuild the idea with
  our own toolkit inside our house style (Ved, the town, cream cards, our captions), never their text, code, demo films,
  layouts or fonts (their guides are CC BY-NC; only the vendored sampler code is MIT). Note the donor and what was learned
  in `meta.notes`; the owner approves any new recurring look before it goes public, as with every new style.
- **Cast**: characters are made only by `characters/<id>/make.py`, from one base drawing. To add a pose, add an entry to `POSES`
  and re-run it. Never hand-draw a new version of a character. A character's colours, proportions, voice and personality never change.
- **Sound**: the voice comes from `style.json` or `character.json` (Ved: bm_lewis, en-us, speed 1.0 since 2026-11-21: the nearest
  built-in voice to the owner's own recording; was bm_george). The music settings (`style`, `key`, `bpm`,
  `progression`, `seed`) are the channel's signature sound, so don't change them per video.
- **Added skills (owner 2026-12-26)**: `/video-shotcraft` (plan), `/blender-mcp` and `/code-drawing` (builder),
  `/lemo-opuscar` and `/vox-explainer` (style), `/manim`, `/bang-motion` and `/pixelfx` (graphic), `/react-three-rapier`
  (motion), `/librosa` (ears). Their seats are `autopilot.process.SKILL_SEATS`; make a stage with `skill_stage(name, run)`
  so critics route fixes back to the skill. Table and licences: docs/style-skills.md section 4. Demo until the owner
  approves a test shot; always mixed in with Ved, the house captions and the keyword ladder, never replacing them.
- **Stereo master and ears (owner, permanent 2026-12-26: "do it dual stereo, not mono... I'm not able to properly listen
  what you are saying")**: every render goes through `autopilot/mixbus.py` (style `stereo_master`, default on): Ved dead
  centre through his voice chain; the score stays in the sampler's real stereo (no fold to mono, bass under 120 Hz kept
  centre); under speech the music's CENTRE ducks in the 250 Hz-5 kHz band and its sides barely move; effects panned by type,
  beds wide; one linear gain to -14 LUFS, ceiling -2 dBFS (under -1 dBTP after AAC). Effects: real recordings only, period-
  correct (no UI beeps or glitches in a story set before computers), fewer and softer under words (story hits step back
  5 dB while a word is said), beds (`rain`, `crackle`, `wind`, `crowd`, `sizzle`) end with their shot (`dur` in sidecar cues),
  rhythms (`telegraph`, pen marks, counted ticks) marked `pattern` play whole. Every new sound is ear-checked with earshot
  (`match` strong + `realness`) before it joins `assets/sfx/lib/`; a fail is thrown out, never used. Each line must pass the
  voice check THROUGH THE MIX (`voice through the mix:` line, out/voice_mix.json: transcript and voice over background
  >= 12 dB, dying syllables <= 5% a line: `pace.MAX_SYLL_S` and `mixbus.syllable_lift` keep every syllable up, docs/pace.md
  "Clarity"), and DNSMOS speech quality >= 3.0 a line in the finished mix, within 0.3 of the voice alone (music bass and
  centre leave for every whole line; docs/pace.md "Listening like people"). After the render read `earshot critique
  out/final.mp4` (no major issues). Sound-only fixes:
  `python scripts/remix_audio.py jobs/<id>/job.json jobs/<id>/out/final.mp4` (minutes, no frames redrawn).
- **Dynamic, story-first sound (owner, permanent 2026-11-22)**: explaining is the main thing, so every word must be easy to
  follow. Levels move with the moment instead of sitting flat: the score dips under the voice and breathes up in the pauses;
  small texture sounds (ticks, clicks, pops, typing) almost vanish while Ved speaks; the story hits (a slam, stamp, ding,
  whoosh on a big cut) keep their punch and are best placed in the pauses. Effects never pile up into noise: one at a time
  (a bigger moment cuts the earlier tail), at most 3 in any 2 s, and fewer is better. The renderer does this by default
  (`style.sfx.dynamic`, tiers in `audio.sfx_priority`); `ears:` lists dropped effects and warns when effects crowd the voice.
  Turn any sound up or down per video as the story needs (`sfx_gain` on a layer or beat, `music.volume` in the job).
- **Acting**: Professor Ved is rigged (`characters/ved/make.py`) and drawn fresh every frame. While he talks he changes
  gesture at natural pauses and moves smoothly between poses (`"acting": "auto"`, the default). When a gesture must land
  on a word, script it with `"acting": [["point", 1.4], ...]`. Never put loop animations (bob, float, wiggle, shake) on a
  character, because they read as shaking. Use loops only for props and text. Lip-sync is automatic: 5 mouth shapes chosen from the voice.
- **Props**: draw them as inline SVG in the channel's flat style, with palette colours only. In SVG and headline text use plain
  ASCII for chemistry and maths (CO2, H2O, Na+, x2): the fonts have no subscript/superscript glyphs and show empty boxes.
- **Layout**: visuals and the headline go at y 0.10–0.34, captions at y≈0.70 (2 words at a time, since 2026-11-23), Professor Ved
  at y≈0.68 with h≈0.40 or bigger (medium shots: h≈0.84, y≈0.83). Keep the caption band (y 0.64–0.76) clear of key objects. Ved's feet may sit in the bottom UI zone, because
  that's only ground. Nothing that matters goes below y 0.78 or right of x 0.86, because YouTube's UI covers those areas.
- **World**: the home base is `assets/bg/study.svg`. Cut to `world.svg` (landscapes, nature, history outdoors) or `cosmos.svg`
  (space, physics) when the topic travels; use plain gradient backgrounds for diagram scenes. New sets are written into
  `assets/bg/make_backgrounds.py` and follow its depth rules: foreground 4.5 px line, midground 2 px at 60%, background no line
  and bluer with distance. Warm key light from the left, cool shadows.
- **3D (Blender), the cheap way**: build the world from **stills**, then animate in 2D at 30 fps (smooth, minutes to render).
  The job's `assets_script` (`jobs/<id>/assets.py`, see `docs/job-spec.md` "The 3D world, cheaply" and
  `jobs/2026-11-08-m2/assets.py` + `build_job.py` as the reference) renders 2–3 sets, each from 2–3 camera angles (wide / medium /
  close-up plates, 1080x1920), plus every prop as a transparent cut-out (`still(..., transparent=True, crop=True)`). Props then
  drop, bounce, fly, spin and flip as `image` layers with `keys`. Sets are bright, colourful little worlds (market, lab, street,
  body interior, bank) or a moody studio when the topic needs drama; warm sun/key light, soft shadows. Real objects stand in for
  abstract ideas; reuse and extend the props in blendkit; textures are drawn with PIL in `assets/tex/make_textures.py`, always
  fictional designs. Open every plate and cut-out with Read before using it, and re-render only what's wrong (`BK_SKIP_EXISTING=1`
  after deleting those files). Budget: about 6–10 min of Blender per video. Animated `blender` shots (about 7 s per frame) only for
  a moment that truly needs a moving 3D camera; the low-poly `scene3d` layer only as a small inset for quick crowds or maps,
  never as a set (the gate fails a full-frame scene3d set, owner 2026-12-09).
- **Look references**: `docs/sheets/professor_ved_character_sheet.png`, `vast_world_style_guide.png` and `vast_world_3d_guide.png`.
  Check new props and sets against them, and rebuild them with `scripts/build_sheets.py` whenever the cast changes.
- **Formats**: each video uses exactly one format from the Bible, starting from its skeleton in `jobs/_templates/`:
  big-question, myth-bust, scale-shock, and (added by the owner 2026-11-13, in addition, nothing removed) what-if thought
  experiments, frontier "how could it really work" explainers (teleportation, star travel, CERN), wild true stories behind
  discoveries and thinkers, occasional deep-question philosophy, and (owner, 2026-11-15) dark-files: hidden economies
  and crime worlds (drugs, cartels, mafias, hawala, laundering, gambling) told as a documentary journalist would, never as a
  manual; follow the Bible's dark-files guardrails exactly; and (owner, 2026-11-22) build-it ("how to build the perfect
  soldier / fighter / four-armed human / city on Mars", template `build-it.json`) and fiction-made-real ("could a Narnia-style
  portal / dragons / invisibility be real?", template `fiction-made-real.json`). Follow the Bible's weights (about 1 in 3 Shorts uses the new
  ones; deep-question at most about weekly). In these formats every claim carries an on-screen honesty tag (PROVEN / THEORY /
  R&D / SPECULATION), Ved says out loud where known science ends, and speculation is never presented as fact. Fill
  `meta.claims` with each claim, its tag and its source.
- **Humour**: every video gets **one** comic beat (two only past 40 s), built with a scene `beat` (see `docs/job-spec.md` "Beats"):
  `deadpan`, `side_eye`, `smirk`, `freeze`, `zoom_punch` or `silence`, with an optional meme-caption card (`text`, ≤ 60 chars).
  For a reaction face, cut to a short silent "reaction cut-away" scene with Ved (`dur` ≈ 1.6, `beat.at` 0.1, `captions: false`).
  It must be **current, sneaky and on-topic**: a trend from the last 2–3 weeks (meme format, phrase or slang), bent to fit this
  video's subject so it lands as an unexpected aside, never a detour. Place it right after a line, usually between 25% and 80% of
  the video; never in the first 1.5 s, never over speech, never in the final payoff line. Keep it dry and quick: the joke is the
  reaction or the caption, never a long setup. Ved stays Ved: a wise, cool young professor with a dry sense of humour, not a clown.
  No "boomer" humour (dad jokes, dead formats, forced slang, excess emoji). Recreate meme formats in the channel's own art: no meme
  images, screenshots, real people's faces, trending songs or copied audio. No punching down, politics, religion, tragedy or crude
  jokes. If nothing current fits naturally, use a timeless dry reaction instead of forcing one.
- Only the owner can change 🔒 Bible sections. The review may change 🔄 sections, and must log each change in the Bible's change log.

## 2. Setup mode (with the owner)
Ask, don't assume. Use AskUserQuestion for choices, and send previews as files. The channel is already set up (2026-11-07):
identity, look, cast, sound and formats are in `channel/memory/bible.md`; the Google Docs exist (ids in `channel/docs.json`).
For changes: edit the relevant files, re-run `python -m autopilot frames jobs/example/job.json` and send stills, sync the Bible doc
(section 4 step 6), and commit. A new character gets its own `characters/<id>/make.py` (copy Ved's as the pattern) and
`character.json`; for a voice, make 20-second samples of 3–4 Kokoro voices with `autopilot.audio.tts` and let the owner pick.
Pilot videos use the id `YYYY-MM-DD-pilot`, upload as **private**, and are logged with "PILOT" so the review ignores them.
After the trial ends, ask the owner for the day their Zapier usage resets (Zapier → Settings → Billing) and set `zapier.cycle_day`.
Leave it null until they have read it off the billing page; never guess it. If the first free cycle shows fewer than 100 tasks
(Zapier may pro-rate it), lower `zapier.plan_tasks` for that cycle or run `budget --sync`, and tell the owner.

## 3. Produce mode (unattended, one video)
Make every video by `docs/method.md`, one step at a time (owner, permanent, 2026-12-28). The slot, budget and posting
rules below still apply.

**2D or 3D, and the 3D night queue (owner, permanent, 2027-01-02).** Ask before anything else, also on a make-up run:
`python3 -m autopilot.queue3d due a` (slot `a`) or `due b` (slot `b`). `DELIVER <film>` = tonight's 3D film is finished: do NOT make
another video; run `python3 -m autopilot.queue3d deliver <film> <slot id>`, look at 4 frames, and do step 9 only (upload at the slot's time,
thumbnail, Reel), end the log line with `| method: 3d`, then `queue3d posted <film>`. `WAIT` = no story film today: stop quietly. `NONE` =
make the 2D video below; if its text says a 3D film was planned, say so in the report. The week is in `docs/methods.md`. These slots never touch
the owner's PC; only the evening 3D run does, and only after his yes (`ved3d/docs/laptop.md`).
**An approved film is a quality bar and a proof of the method, never a pattern (owner, 2027-01-02).** Never start from an earlier job's folder,
order, jokes, cameras or styles.

**Story films (owner, permanent, 2026-12-28; schedule 2027-01-02).** Slot `a` is always the daily explainer. Slot `b` is the story slot:
`python -m autopilot budget --bonus` prints `STORY <kind>` and `BONUS 1 (story)` on story days, and `python -m autopilot.story today`
says what to do: `PILOT` every Wednesday (a new 45-60 s 2D story with narration and/or dialogue, at least 2 never-used art styles, a new
narrator voice, Ved only as a Stan Lee-style background cameo); `JUDGE` (judge the last pilot with one stats call, then ask again);
`EPISODE` / `START` (the next 2D episode, every day until the series ends, no pause); `PILOT3D` / `START3D` / `EPISODE3D` (deliver the rendered
3D film if there is one); `NONE` (no story; slot b follows the bonus budget as before). Rules: `docs/story-days.md`. On story films the explainer-only parts of a scheduled prompt
(the November-standard town build, reference builds, research, Ved narrating) do not apply; the gate, the visual check,
the budget, the upload and the Reel rules still do. Slot `c`: if `--bonus` says `(story)`, that bonus is slot b's:
stop quietly. Uploads (owner, 2026-12-29): the daily explainer always has its upload reserved until the reset; a story
film uploads through Zapier only when `budget --need upload --ref <id>-b` says OK (what is left after the explainers,
the Sunday reviews and the Thursday and Friday pilot checks). On `MANUAL`, send the owner the video file, the thumbnail, the title,
description and tags ready to copy, and the exact IST time to publish it, and log `| YT manual (owner)`. Every pilot
gets its next-day check (one stats call), always.

Slots (owner's YouTube Studio data, 2026-11-27: "When your viewers are on YouTube" shows the peak at 18:00-23:59 IST every
day, strongest Sat 19:00-22:00 and Sun evening, and the quietest hours 12:00-17:59; 56.6% of views are from the US, then
the Philippines 5.7%, India 4.7%, Indonesia 3.7%). Runs start at 13:06 / 16:36 / 21:06 IST and post as soon as they pass
the gate, so the daily Short goes live ~15:00-17:30, 1-3 h before the evening peak (time to process and get its first test
views as US mornings start); `a` = the regular daily Short, `b` (~18:00-20:30) and `c` (~22:30-01:00) are bonus slots
(only near the end of the Zapier billing cycle, section 3c). YouTube says publish time doesn't directly change a video's
long-term performance, so never delay a ready video to hit a time. The slot id is `YYYY-MM-DD-<slot>`, using the IST date. Never post the same format three
days in a row, nor the same format twice on one day. If `log.md` already has that id, or `jobs/<id>/` exists in the repo, the slot is done. Stop.
**Budget first:** run `python -m autopilot budget --need upload` before researching. If it exits 3 (Zapier used up until the
reset), still make the Short in full for slot `a` (same bar, same gate; bonus slots stop quietly as before) - owner's choice
2026-12-03: "make them, I upload". Post its Reel on Instagram as usual (no Zapier). Instead of the Zapier upload: push the
video and thumbnail with `scripts/push_media.sh` (as `<id>` and `<id>-thumb`), print the title, description and tags with
`python -m autopilot zapier jobs/<id>/job.json`, and send the owner one PushNotification plus one SendUserMessage headed
"Please upload this one yourself (Zapier is used up until <reset date>)" with: the video link, the thumbnail link, the title,
description and tags ready to copy, and "set the thumbnail in YouTube Studio". Log the line with `| YT manual (owner)` instead
of a YouTube id (postcheck accepts that). When he sends the YouTube link, put it in the log line and record
`budget --add thumb_owner --ref <id>`.
For slot `a`, pass `--ref <slot id>`: exit code 4 means today is the long video's day (Saturday, free plan). Stop quietly.

**Back to the November standard (owner, 2026-12-09: "look back to your old work... your graphics are mismatching,
merging and overlapping").** From 6 to 9 Dec every Short was built from `scene3d` boxes and bald mannequins (no Blender, no
townspeople) because each run copied the previous job. Never again:
- **Owner-approved standard (2026-12-10: "this looks good, from now on keep all these settings... make video and upload
  according to that"):** every Short (every slot, bonus slots too) = the November build below + **"Art styles chosen by the
  moment"** (plan with `python -m autopilot styles --beats ...`, at least one treated scene with Ved) + **"Ved moves like a
  real person"** (at least 3 kinds of Ved shot: wide / medium / close-up / walk / back / low / high; eyes steered at what he
  explains) + upload at the day's heatmap time via `autopilot schedule`. Read those two sections before planning.
- **Start every Short from a reference build, never from the latest job:** `jobs/2026-11-28-b`, `jobs/2026-11-29-a`,
  `jobs/2026-11-30-a` (their `assets.py` + `build_job.py`): 2-3 dressed Blender sets with wide / medium / close plates,
  Blender prop cut-outs, the 2D townspeople (`character` id "extra") acting the story, Ved in the set, clean cards and HUD
  chips. Look at `channel/reference/november_bar.jpg` (the bar) and `channel/reference/december_mistake.jpg` (what not to do)
  before planning. Budget ~10-15 min of Blender for the plates; slot a starts at 13:06 and posts by schedule, so there is time.
- The gate now fails: scene3d as a set (it is only a small inset), fewer than 60% of scenes on a real set (Blender plate/shot
  or a rendered 3D clip from assets), and townspeople in fewer than 2 scenes.
- **Graphics checklist before the eye check (mandatory, 2026-12-25):** `python -m autopilot graphcheck jobs/<id>/job.json
  jobs/<id>/out/final.mp4`; open out/graphcheck.jpg with Read; fix the reds; write the production plan to
  jobs/<id>/plan.json (`autopilot plan ... --out`) so the check knows each beat's style and hot words.
- **Visual check by eye before upload (mandatory):** `python -m autopilot qa jobs/<id>/job.json jobs/<id>/out/final.mp4`
  writes contact sheets (a frame every 0.5 s) and `jobs/<id>/qa.json`. Read every sheet and the reference sheet, answer each
  question honestly (text touching text, text cut off or past its card, text over Ved or Ved over text, props through
  people, graphics merging or half-faded leftovers, anything in YouTube's button zone, blocky/cheap shots, matches the
  reference), list every problem with its time, fix, re-render and run qa again. Set `"pass": true` only when all answers are
  "no" and matches_reference is "yes". `python -m autopilot zapier` refuses to give upload fields until it passes. Commit qa.json.
  qa also measures sharpness every 0.5 s and lists `soft_runs` (the whole frame out of focus on 2+ frames, lesson 12-27);
  it cannot pass while any is listed: keep a sharp subject in every shot.

**The bar (owner, 2026-11-23: "compare this with what we created yesterday... is it really the improved version?").** Every
Short must match `jobs/2026-11-22-m1` (the Wi-Fi Short), not the old house Shorts: real **moving 3D** (at least 8 s of
Cutaway shots, the native 3D world, animated `blender` shots with a moving camera or motion 3D; a 2D push on a still and
`scene3d` blocks do not count),
a new shot every 2-4 s (at least one shot per 3.5 s), Ved coming and going between shots, at most 2 text pieces on screen
at once besides the captions (no headline + chips + stamps + cards piled together), clean 2-word captions low on the screen
(the style default since 2026-11-23), the role actually **visible** (a set, a prop or a wardrobe piece, named in
`meta.role_visual`), and the dynamic voice-first mix. Every render prints `gate: PASS` or `gate: FAIL; ...`
(`autopilot/director.py gate`). **Never post on a FAIL**: fix and re-render. Time is there for it: slot a starts at 13:06 IST,
so a run has hours. Render the moving 3D first (Cutaway if the owner's install is present, else animated Blender shots at
~7 s a frame: 10 s of shots is about 30 minutes; run them with `nohup` and poll), then the edit. **Upload as soon as the
gate passes, in the same run. Never wait for a later time and never end the run with a rendered video that isn't posted**
(on 2026-11-25 a run that was told to wait until 13:25 ended at 08:16 without posting). If the gate still fails 4 hours
after the run started, post the best version and say plainly in the report which gate items failed and why. The last
thing before the report: check that `log.md` has today's line with a YouTube id.
The bar is about **quality, not a template**: every earlier owner rule still applies on top of it, and the gate checks them
too: mix at least 3 visual styles besides Ved (moving 3D, Reelsmith looks, motion clips, data graphics, cards, real
reference photos, case/device pieces...), a fresh topic lane, Ved's role, explain mode and style mix from
`python -m autopilot variety` (recorded in `meta`), occasional wardrobe pieces and real reference photos where they fit,
dynamic voice-first sound and US-first humour. Never copy the Wi-Fi Short's look (kitchen, serif numbers, one long 3D
world): match its polish, change everything else. The 3D should be a lit place the camera travels through (a room, a street, inside a
machine or a body), not just an object floating on a dark grid; and no stretch of mostly-black screen over 1.2 s (the
gate checks it).
**Smooth and fast (owner, 2026-11-30, after comparing with two reference Shorts):** no frame may repeat and no shot may stand
still. The renderer motion-interpolates 3D shots and slowed clips to 30 fps, gives every shot a clear camera move, and the
default scene transition is `auto` (a cut inside one style, a moving morph / zoomblur / whip / luma / push across styles;
never set `"transition": "cut"` between two different styles). Write for ~2.8 words a second with no slow lines, and cut to
a new picture every 1.5-2.5 s. The gate fails > 6% repeated frames, a still stretch over 0.5 s, fewer than one shot per
2.5 s, under 2.6 words/s, or a style change on a hard cut.

**a. Research (4–8 searches, send them in parallel).** Look at what is trending in the niche this week, news hooks, evergreen
questions people ask, and what's working for similar Shorts. If the vidIQ connector is available, use its trending and
outlier tools. Collect 5 candidates, and add `ideas.md` as candidates too.
Also run 2–3 searches for **humour that is current right now in the US** (owner, 2026-11-22: most viewers are American): meme
formats, catchphrases and slang rising this week in American internet culture (US TikTok, Reels, X, Reddit, US sports and
late-night moments; e.g. "trending meme format this week", "viral phrase <month year>", Know Your Meme's recent entries, US
TikTok trend round-ups). Never politics, elections or culture-war fights. Note 2–3 that are still rising (not peaked or dead), what each means, and where the Bible's Humour list says it flopped before.

**b. Pick.** A new topic every run (owner's rule): it must be at least one of these, and ideally two or three at once:
- **Unique**: a fresh topic or a fresh angle that few Shorts have done (check YouTube search results for it in your research);
- **Trending**: tied to something people are talking about or searching this week (news, a launch, a discovery, a viral debate);
- **Viral-shaped**: a famous "impossible" subject made shockingly easy ("rocket science in 40 seconds", "quantum physics with
  two apples"), the kind people share because they finally got it.
Drop any candidate that is none of the three. Then score the rest 1–5 on: hook strength · how many of the three it hits · fit
with the channel promise · format fit · novelty (no topic repeated within 30 days of the log) · evidence from Insights (formats
and hooks that win) · can be **shown** with 2D graphics or simple 3D (not just talked about). Take the top score, and note in
`meta.idea_source` which of unique / trending / viral it hits. The owner's example topics in `ideas.md` are inspiration for the
kind of video, not a to-do list.

**b2. Lane, role, explain mode, styles.** Run `python -m autopilot variety` **before picking the topic**: it names the topic
lane for today (not used in the last 4 videos), so pick the candidate from that lane (the "Wide-spread backlog" in `ideas.md`
has ideas for every lane; research fresh ones too). Then choose Ved's role, the explain mode and the style mix (section 1,
Versatility); write them into `meta.lane`, `meta.role`, `meta.explain`, `meta.styles`.

**c. Verify.** Check every factual claim with a search. Drop anything you can't confirm, and put the URLs in `meta.sources`.

**d. Script.** The hook lands in the first 1.5 s and frame 0 must already show it (`enter: none`, or `at: 0` with a fast pop).
One idea per scene, each with its own visual, about 2.8 spoken words per second (30 s ≈ 85 words); Shorts are 25-35 s
(70-100 words), with the most surprising fact in the first 2 s and no warm-up lines. Frame money topics around the viewer's own
wallet ("Why does the bank pay YOU..."), never as an abstract term. End on a payoff, or a line that
loops back to the start. Write it in the channel's voice. Clickbait must still be true.
Plan the visuals scene by scene (which 3D shot and which infographic text is on screen while each line is spoken; the analogy
object for every abstract idea), and the comic beat: which line sets it up, which
trend it borrows, which `beat` kind and caption pay it off. Read it back: if it needs explaining, or a 20-year-old would cringe,
cut it or swap it for a plain dry reaction.

**e. Build `jobs/<id>/job.json`** from the format skeleton (see `docs/job-spec.md`). Fill in `meta` honestly
(format, topic, hook, idea_source, characters, sources, and `humour`: the trend used, the beat kind, its scene), because the review
depends on it. Write the title, description and tags per the Bible.
   Add `"instagram": {"hashtags": [...]}`: exactly **5** hashtags for the Reel (Instagram's hard limit since Dec 2025;
   more can block the post): 1 broad niche tag (#science, #history, #money...), 3 specific to this video's topic that people
   actually search (check in your research which are active; skip dead or spammy ones such as #reels, #explore, #viral), and
   #explained. Without it, `autopilot instagram` derives 5 from the job's tags.

**f. QA loop (up to 3 rounds).** Run `python -m autopilot validate` and then `python -m autopilot frames jobs/<id>/job.json`.
**Look at every frame** with Read. Check that text is readable (no empty boxes from missing glyphs), nothing sits in the red zone,
nothing overlaps, characters are on-model, frame 0 shows the hook, Ved isn't on screen for most of it, and it doesn't look like
the last 3 videos. Also render a still in the middle of the beat (`frames --at <scene start + beat at + 0.4>`) and check the caption
card is readable and Ved's reaction face reads clearly. Fix and repeat.

**g. Render.** Run `python -m autopilot render jobs/<id>/job.json` (assets are cached, so this is 2–3 min; if the job has animated
`blender` shots, run it with `nohup ... > /tmp/render.log 2>&1 &` and poll until it prints `done`). Check `out/render.json`: the
length must be ≤ 45 s (aim for 25-35 s: viewers stay ~10-19 s on average). Read the `ears:` and `director:` log lines
(`out/ears.json`, `out/director.json`) and fix what they flag if time allows. Then pull 3–4 frames from `out/final.mp4` with ffmpeg and look at them.

**h. Publish.**
1. Run `scripts/push_media.sh jobs/<id>/out/final.mp4 <id>`. It prints the public URL and waits until the URL serves the file.
   Exit code 2 means the URL isn't reachable. Retry once; if it still fails, stop and notify the owner.
2. Run `python -m autopilot zapier jobs/<id>/job.json` to get the upload fields (exit 5 = the visual check hasn't passed).
   Then `python -m autopilot schedule --slot <a|b|c>` (owner, 2026-12-09: a different peak time every day from his viewer
   heatmap, channel/style.json "schedule"). It prints SCHEDULE with a `publish_at` value, or NOW if the slot is past/too close.
3. Call Zapier *YouTube: Upload Video* with `connection_id` = `zapier.youtube_connection_id`, video = the URL, title, description,
   tags (list), category_id "27", made_for_kids "false", notify_subscribers "true", default_language and
   default_audio_language "en", and **on SCHEDULE: privacy_status "private" + publish_at = the printed value** (on NOW: privacy
   "public", no publish_at). Upload right away either way: YouTube publishes it at the slot time, the run never waits.
   Check `channelId` in the response equals `zapier.youtube_channel_id`; if not, tell the owner at once. Check the response's
   status shows the publishAt time; if the call is refused for publish_at, retry at once without it as public (a different
   request, so not throttled); if it was accepted but no publishAt came back, make it public with *Make API Mutating Request*
   (PUT videos?part=status, privacyStatus public) so it never stays private. Log the line with the scheduled time.
   Read the video id, then run `python -m autopilot budget --add upload --ref <slot id>`.
   If the call fails (an error costs 0 tasks) with 429 or "throttled without retry", **don't repeat the same URL**: Zapier
   holds back identical failing requests (2026-11-24 and 11-26 were blocked this way while the account was fine). Retry
   with the second address of the same file, `https://github.com/RookieP2004/shorts-autopilot/raw/media/<id>.mp4` (push_media
   prints it as `ALT`); that posted on 2026-11-26 at once. If that fails too, wait 5 minutes and try the second address once
   more, then notify the owner with the video link and the ready-to-paste title and description.
   Never upload twice: before a retry, check `log.md`. Use *YouTube: Find Video* (2 tasks) only if the first call timed out with no clear result.
4. **Thumbnail: the owner sets it (owner, 2026-12-29: "you just do uploading and I'll do the thumbnail part";
   style.json `zapier.thumbnails: "owner"`).** Render it and host it as below, but make NO Zapier thumbnail call: send the
   owner out/thumbnail.jpg itself in the chat (SendUserFile, so he can download it) plus its link, with "set this in
   YouTube Studio", then `budget --add thumb_owner --ref <slot id>` (free).
   The rest of this step applies only if `zapier.thumbnails` is changed back. Old rule: **Thumbnail** (Shorts too: it shows in search, on the channel page and in suggestions, not in the swipe feed). Do this step
   **last**, after steps 5-6 and at least 10 minutes after the upload (`sleep 600` if needed): a thumbnail set while YouTube is
   still processing the video gets replaced by its auto frame (seen 2026-11-13). Every post gets one (the budget reserved
   its call with the upload, lessons.md 12-01): add a `thumbnail` to job.json in the house look (the long-video
   rules in 3d step 7, vertical): `bg` = a clean plate of the set (no text, no Ved) with the key townspeople and props, `fg` = Ved
   big (about `h` 0.95, `y` 0.93, `x` 0.5, a strong face such as "surprised", `acting: "none"`, `talk: false`, `ground: false`)
   plus one key prop, and a 1-3 word title with one *accent* word. `python -m autopilot thumbnail jobs/<id>/job.json` writes a
   1080x1920 out/thumbnail.jpg; Read it, then `KEEP=8 scripts/push_media.sh jobs/<id>/out/thumbnail.jpg <id>-thumb` and Zapier
   *YouTube: Update Video Thumbnail* (video_id, thumbnail = that URL), then `budget --add thumb --ref <slot id>`. The 10
   minutes count from the upload answer's `publishedAt`, not from when you sent the call; the thumbnail answer must list
   `shortsAspectRatio`, or YouTube dropped it: wait 10 minutes and set it once more (lessons.md 12-18). Never skip
   it; if the call fails, send the owner the file to set in Studio and record `budget --add thumb_owner --ref <id>` once he has.
5. Append `python -m autopilot logline jobs/<id>/job.json --youtube-id <video id>` to `channel/memory/log.md`. In `ideas.md`,
   remove the idea you used and add the 2–3 runners-up.
6. `git add jobs/<id>/job.json channel/ && git commit -m "short <id>: <title>" && git push`.
7. **Instagram Reel: at the YouTube time, the owner gets 30 minutes to post it by hand, then it posts itself** (owner's rules,
   2026-11-15 and 2026-12-14: "Reel waits for YT time"; free, no Zapier tasks). Only if the run's prompt gives `IG_TOKEN` (a
   secret: never write it into the repo, a file or a message).
   1. Render the thumbnail if step 4 hasn't yet (`python -m autopilot thumbnail jobs/<id>/job.json`, Read it) and host it with
      `KEEP=8 scripts/push_media.sh jobs/<id>/out/thumbnail.jpg <id>-thumb`.
   **Wait for the YouTube time.** If the upload was scheduled (`SCHEDULE` with a `publish_at`), the Reel goes out then, not
   now: append ` | IG queued <HH:MM IST>` to the Short's log.md line, commit and push, then call `send_later` (Claude Code
   Remote tools; load it with ToolSearch "send_later") with `at` = the publish_at time and the message "Instagram time for
   <id>: do skill/SKILL.md 3h step 7.2-7.4 now (cd to the repo or re-clone it as in section 0, git pull; IG_TOKEN is in this
   session's first message)". Finish steps 4 and i (postcheck accepts the queued Reel) and send the report, which says the
   Reel is queued for that time. When the message arrives, do 7.2-7.4, replace ` | IG queued ...` with the Reel's link,
   commit, push and send Sujal one line with the Reel link. Only when the upload went public right away (`NOW`), or
   `send_later` is not in the session, do 7.2-7.4 at once (and say so in the report). Before anything else in step 7, run
   `python -m autopilot postcheck --stale-reels`: a Reel listed there was queued but never posted, so post it first
   (7.2-7.4 for that id, late is better than never) and add a lesson.
   2. **Notify the owner** (PushNotification if available, and one SendUserMessage): "Time to post today's Reel! 🎬" with the
      video link (the media URL from step 1), the cover link, the caption in a code block ready to copy
      (`python -m autopilot instagram jobs/<id>/job.json --caption-only`), and the reminder: upload in the Instagram app, paste
      the caption, turn on "Translate your voice with Meta AI", post. "If it's not posted in 30 minutes, I'll post it for you."
      Note the time: `date +%s`.
   3. Start the window: `IG_TOKEN=<token> IG_USER_ID=17841428825494803 nohup python -m autopilot instagram jobs/<id>/job.json
      --cover-url <thumb URL> --manual-window 30 --since <that time> > /tmp/ig_<id>.log 2>&1 &`, then poll the log every
      5-8 minutes (do step 4 meanwhile). Its last line is `MANUAL <link>` (the owner posted a Reel: don't post) or
      `AUTO <link>` (posted for them).
   4. Append ` | IG <link> (manual|auto)` to the Short's log.md line, commit and push. If auto-posting fails, retry once
      (`... instagram jobs/<id>/job.json --cover-url <thumb URL>`); if it fails again, mention the error in the report.
   Long videos (16:9) are not posted to Instagram.

**i. Postcheck, then report.** Run `python -m autopilot postcheck <id>`. It must print `POSTCHECK OK` (on YouTube, thumbnail
set, Reel handled); fix whatever it lists before reporting. **Learn from every problem** (owner, 2026-11-26: "learn from
problems like this, they should not repeat"): when anything goes wrong in a run, add an entry to `channel/memory/lessons.md`
(what, real cause, rule), change the tooling or the skill so it can't happen again, and tell the owner in one line what
was learned.

**Report.** Send the owner one SendUserMessage: title, YouTube link (and the Instagram Reel link), format and hook, the joke used (one line), and why you picked it (one line).

## 3b. Manual run with the owner's one-off changes
1. Do Produce mode (sections 3a–3i) for an extra slot, with id `YYYY-MM-DD-m1`, `-m2`, and so on, so it never takes a scheduled slot.
   If the owner already gave the topic, skip research and only verify the facts.
2. Turn each of the owner's changes into **job-level** settings only:
   - topic, script or format choice: the job content;
   - look or sound tweaks: `style_override` in job.json (deep-merged over style.json for this video only);
   - voice for one video: scene or job `voice`;
   - new props or sets: Blender props/sets in this job's assets.py, or inline SVG for flat props.
   Never edit the backbone files to get the effect.
3. Describe the one-off changes in plain words in `meta.overrides`. They're recorded in the log, and the review
   treats that video as an experiment, not as the normal format.
4. In the report, list what was applied as one-off. Offer in one line to make any of it permanent; it only becomes permanent if the owner says so.

## 3c. Bonus slots (use every Zapier task before the reset)
1. At the very start of a bonus run (slot `b` or `c`), right after cloning and before installing models or researching, run
   `python -m autopilot makeup`. If its last line is `MAKEUP <id>`, today's regular Short is missing (its run never started
   or died): make THAT Short now instead of a bonus one, with id `<id>` (the `-a` id) and every slot-a rule (November standard,
   gate, qa, thumbnail, Reel at the YouTube time), upload it at this slot's time (`autopilot schedule --slot b`, or `--slot c`
   in slot c), and tell Sujal in the report that the regular run failed and this is its make-up. Run `python -m autopilot makeup`
   again right before the upload (it reads log.md from GitHub): if it now prints `MAKEUP none`, the slot-a run was alive,
   so upload nothing (lesson 12-27). Only if it prints
   `MAKEUP none`, run `python -m autopilot budget --bonus`; if the last line is `BONUS 0`, stop at once and don't message the
   owner.
2. Otherwise make **one** Short for this slot with the full Produce flow (sections 3a–3i, same quality bar, different topic and
   format from today's other Shorts), with id `YYYY-MM-DD-b` or `-c`.
3. If the owner uses Zapier for anything else and tells you the "tasks used" figure from Zapier's billing page, run
   `python -m autopilot budget --sync <tasks>` and commit the ledger, so the bonus maths stays honest.

## 3d. Deep Dive mode (weekly long video, 16:9)
Follows the Bible's "Deep Dive" format, **edited as a documentary** (owner's rule, 2026-11-15: it must feel hand-made, not
like a long Short). `jobs/2026-11-14-L/build_doc.py` is the reference build; docs/job-spec.md "Documentary toolkit" lists the tools.
Slot id `YYYY-MM-DD-L` (IST date). If `log.md` already has it, stop.
1. Section 0, then `python -m autopilot budget --need upload` (exit 3: tell the owner the long video was skipped, and stop).
2. **Topic.** Prefer the idea behind the best recent Short (log + last review), taken much deeper; otherwise research as in 3a
   (6-10 searches). Verify every claim (3c), put the URLs in `meta.sources` and name the main sources in the description.
   Where experts disagree, give both views briefly.
3. **Treatment first** (`jobs/<id>/TREATMENT.md`, before any drawing): three candidate shapes for the film (a journey, a
   before/after, a countdown, a case that turns...) and why you chose one; a one-line logline with setup, turn, ending; one
   or two benchmark works for this topic with what to learn (pacing, camera grammar, colour, score shape) and what never to
   take; the one native move at the emotional peak (a moment only our toolkit can do: a case file that unfolds into the
   next set, a number that slams through the town); an ending that echoes the opening. Then a shot list (framing, camera move
   and why) and a cue map (which section of the score, which sting and which silence lands on which line).
   **Script.** 4-6 min (about 600-850 words), 4-6 chapters (owner's analytics 2026-11-22: viewers left after ~45 s). The first
15 s show the payoff promise and the single strongest visual; the title is one short curiosity question or promise
(<= 50 characters, e.g. "Where Does Money Actually Come From?"), never "How X Works (From A to B)". Cold open with a concrete object or question and a promise of the
   payoff; each chapter is a small story acted out by Ved and the townspeople; 2 dry jokes as handwritten sticky notes; a one-line
   payoff; a short outro. Plan a new shot, cut or graphic every 3-6 s.
4. **Edit plan (documentary).** Map every scene to a device: letterboxed cold open with serif type and no headlines, then a
   title card; a `chapter` card (2.8 s, `hit` sfx, a new `music.cues` section) at each chapter; history as `look: "archival"`
   reconstructions with `lower_third` supers for people and places; evidence-board scenes on cork (`paper` photos, clippings and
   typed notes, `string`, `marker` circles/arrows/underlines) for "how we know"; a `timeline` when dates matter; full-screen
   quote cards for real quotes (exact wording, credited); `source` tags on numbers; Ved to camera for the big lines only.
   Transitions mostly cuts, plus `whip`, `paper` (into boards), `dip` (chapters, quotes) and `burn` (a shock). One held
   silence (`music` cue "none", plus `lead` 0.8-1.1 s on that scene so Ved breathes first, its layers entering only after the breath) before the biggest turn, and a
   second near-silence elsewhere; the stamp or sting right after it is the loudest moment of the chapter. Type: serif / serif_i / hand / cond, never Anton headlines or pop-ins.
5. **Build** `jobs/<id>/assets.py` (sets at 1920x1080, reuse and extend the props) and `build_doc.py` (copy the reference's
   helpers); `"kind": "long"`, `chapters`, `music.cues`, `thumbnail`. See docs/job-spec.md "Long videos" and "Documentary toolkit".
6. **QA.** Preview sets (`BK_PREVIEW=1`, look at every plate), then `frames` for every scene (look at all of them: framing, panels
   and text inside the frame, people placed in depth, nothing cut off). Fix and repeat. Then render the full sets with `nohup`
   and poll, then `nohup python -m autopilot render ...` and poll (20-40 min). Check out/render.json: `duration` <= 720 and
   `size_mb` <= 90; pull 5-6 frames from final.mp4 and look at them.
7. **Thumbnail** (owner-approved look, always): the world blurred and colour-graded behind (two-colour gradient tint + a warm glow
   behind Ved), Ved big and sharp right under the title with a strong face (surprised, shocked, side-eye), one or two key props
   sharp beside him, and a huge 1-3 word title in heavy white sans with one *accent* word ("JUST *PAPER?*"); no watermark, no small
   text. Build it as `thumbnail` with `bg`/`fg` layers (docs/job-spec.md, the pilot's job.json is the reference), run
   `python -m autopilot thumbnail jobs/<id>/job.json`, Read out/thumbnail.jpg and iterate until it reads at a glance on a phone.
8. **Publish.** `BRANCH=media-long KEEP=6 scripts/push_media.sh jobs/<id>/out/final.mp4 <id>` and the same for
   `out/thumbnail.jpg` as `<id>-thumb`. `python -m autopilot zapier jobs/<id>/job.json` (description includes the chapters),
   then upload exactly as 3h step 3 (pinned connection, check `channelId`) and `budget --add upload --ref <id>`.
   Thumbnail (always; its call is reserved with the upload): wait until YouTube has finished
   processing (at least 20 minutes after the upload for a long video), then call Zapier *YouTube: Update Video
   Thumbnail* (video_id, thumbnail = the thumb URL) and `budget --add thumb --ref <id>`. If YouTube refuses because the channel
   isn't phone-verified, send the owner the thumbnail file to set in YouTube Studio.
9. Log (`logline` marks it LONG), commit, push, and report as 3i with the link and the chapter list. When a long video goes
   public, name the 1-2 best-performing Shorts on the same theme (from the log and the last review) so the owner can set the
   long video as their **Related video** in YouTube Studio (the API can't set it).

## 4. Review mode (every 7 days): 3 Zapier calls, plus an optional 4th
1. **Collect stats (1 call).** Take every video id from `log.md` for the last 28 days (skip PILOT lines). Get views, likes,
   comments and publish time in **one** call: vidIQ channel stats if that connector is available (no Zapier tasks), otherwise
   Zapier *YouTube: Make API GET Request* with the pinned YouTube connection:
   `GET https://www.googleapis.com/youtube/v3/videos?part=statistics,snippet,contentDetails,status&id=<up to 50 ids>`.
   `budget --need stats` first, `--add stats` after. Never call Find Video once per video.
   Write the results to `stats/latest.json` in the format at the top of `scripts/analyze.py`, joined with format, hook and topic from the log.
2. **Pull in the owner's edits (1 call).** Zapier *Google Docs: Get Document Content* on `gdocs.bible`. Compare its text with
   `channel/memory/.bible_synced.txt` (the text as last synced). If the owner changed anything, apply those changes to
   `bible.md` (the owner's version wins, 🔒 sections included) and add a change-log line "owner edit in Google Doc".
3. Run `python scripts/analyze.py stats/latest.json`. If there are fewer than 6 videos older than 48 h, skip to step 6 with a short note.
4. Find what wins and loses by format, hook, topic cluster, length, 2D-only vs 2D+3D, and comic beat, using median views, likes per
   1k views and comments per 1k views. Manual videos with `one-off` notes are experiments: report them separately, and if one clearly
   wins, suggest it to the owner; don't adopt it yourself. Compare the top 5 with the bottom 5: what do the winners share
   (topic type, hook, first line, length, joke)? Treat any difference under ~1.5× the channel median as noise.
   Long videos (LONG in the log) are judged separately: views, likes and comments per 1k views, and, when the stats call can
   get it, average view duration; compare them only with each other, and note which Short topics they grew from.
5. Decide changes **only in 🔄 Bible sections** of `bible.md`: shift format weights (minimum 0.1), prefer the winning hook types,
   retarget lengths, adjust title patterns, record what landed and flopped in Humour, and trial at most one new format per week
   (≤ 2 of the week's slots, built from the existing cast and style). Never change 🔒 sections; suggest it to the owner instead.
   Add change-log lines. Write a new entry at the top of `insights.md` (date, data window, findings with numbers, decisions,
   next week's experiment). Steer `ideas.md` toward what works.
6. **Sync the docs.**
   - Always (1 call): Zapier *Google Docs: Append Text to Document* on `gdocs.log_insights` with a "Week of <date>" entry:
     the week's log lines, the stats table in short, and this week's Insights entry (HTML via `python -m autopilot.gdoc`).
   - Only if `bible.md` changed this week **and** `python -m autopilot budget --spare` shows SPARE ≥ 1 (an optional 4th call):
     replace the Bible doc's body with the new text using *Google Docs: Make API Mutating Request*:
     `POST https://docs.googleapis.com/v1/documents/<id>:batchUpdate` with `deleteContentRange` (1 to the end index from step 2,
     minus 1) then `insertText` at index 1. Otherwise note "Bible changes waiting to sync" in the weekly entry and retry next week.
   - After syncing, save the Bible doc's text to `channel/memory/.bible_synced.txt`.
7. Commit and push. Send the owner a summary of 5 lines or fewer, with the two doc links.

## 5. Scheduled tasks
Created in setup with `create_trigger` (time zone Asia/Calcutta, `requires_local_device` false):
- Production slot a, daily 13:06 (uploads when ready, goes public at the day's heatmap time from `autopilot schedule`, 17:45-21:15 IST; the Reel follows at the same time, 3h step 7): "Use the shorts-autopilot skill in Produce mode for today's slot `a` (IST date). Post one Short."
- Bonus slots b and c, daily 16:36 and 21:06 (post ~18:00-20:30 and ~22:30-01:00): "Use the shorts-autopilot skill: bonus slot `<b|c>` (IST date). Check
  `budget --bonus` first and stop quietly if it is 0."
- Review, Sunday 10:20: "Use the shorts-autopilot skill in Review mode."
- Deep Dive, Saturday 19:56 (live ~21:30): "Use the shorts-autopilot skill in Deep Dive mode (slot `L`, IST date). Post one long video."
Each run starts fresh, so the repo (and the Google Docs) carry all the state.

## 6. Platform rules
- Everything is original: no copyrighted characters, logos, music or lyrics.
- YouTube demonetises repetitive, mass-produced content. Every video needs a real, distinct idea and fresh writing, even within a
  format. Never post near-duplicates or reposts.
- Brand-new channels do best at ≤ 3 Shorts a day; never raise `max_per_day` above 3 unless the owner asks.
- Synthetic-media disclosure is for realistic AI content. Cartoon characters don't need it. If a format ever shows realistic people or
  events, set `youtube.synthetic_media` to true in style.json and tick the matching field in Zapier if it offers one.
- Make no extra Zapier calls, and always go through the budget check. Manual runs count too: if `--need upload` says no, tell the owner
  and offer to render the video now and post it when the budget frees up.
- More regular videos a day only if the owner moves to a paid Zapier plan: then raise `zapier.plan_tasks` in style.json.
  The bonus logic scales with it automatically.

## 7. Instagram (live since 2026-11-15)
Every Short is also posted as a Reel on @explainerthe_ (3h step 7) through Meta's Instagram Graph API with the "Explainer
Poster" app's system-user token, which never expires. The token is given only in the scheduled tasks' prompts, never stored in
the public repo. No Zapier tasks are used. Meta allows 100 API posts a day. Meta AI voice translation can't be switched on
through the API (and the API can't make app drafts), so the owner gets 30 minutes to post each Reel by hand with translation on
before the run posts it itself (3h step 7). The Reel goes out at the same time the Short goes public on YouTube (owner,
2026-12-14), via a `send_later` wake-up of the run's own session.
