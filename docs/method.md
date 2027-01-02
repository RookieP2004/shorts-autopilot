# The method: how every Explainer video is made (owner, permanent, 2026-12-28)

The owner on the Carrington film (jobs/2026-12-25-standard): "Yes yes yes this is the one, this is the way you create a
video ... from now on remember every rule from video to audio ... make videos like this, this way."

This file is the order of work for every video: daily Shorts, bonus Shorts, the weekly long video and special films. It
goes one step at a time, one sub-step at a time and one sub-sub-step at a time. Do not start a step until the step
before it has passed its check. When a step changes in a lasting way, update this file and its rule in the same
commit (Bible, SKILL.md and docs it links to) before doing more work.

Reference build: `jobs/2026-12-25-standard` (build_job.py, timing.py, shots/*.py, shots/cues.py). The film is
private; its voice files stay out of the repo.

Story days (Wednesday pilots, Saturday episodes) follow this method with the changes in `docs/story-days.md`.

Order: 1 Idea and facts -> 2 Script -> 3 Voice (it sets the timing) -> 4 Storyboard -> 5 Shots -> 6 Edit -> 7 Sound ->
8 Checks -> 9 Deliver.

---

## Step 1. Idea and facts

### 1.1 Pick the topic
- 1.1.1 Take it from `channel/memory/ideas.md` and the Bible's formats (complex ideas made simple, a real event, a
  surprising mechanism). Check `log.md` so the idea has not been made already.
- 1.1.2 Name the one mystery the video opens on: something strange that the viewer can see happen ("the telegraph key
  starts tapping by itself").
- 1.1.3 Name the domain (space, money, body, history...), because it chooses Ved's role, the worlds and the sound
  palette (production map, layers L1-L2).

### 1.2 Check the facts
- 1.2.1 Find each fact in a primary or reputable source (agency, journal, museum, the original report). Do this
  before the script, never after.
- 1.2.2 Write every fact with its source and date into the job builder's docstring ("Facts (checked YYYY-MM-DD): ...").
- 1.2.3 Numbers keep their range and source ("up to 2.6 trillion dollars, Lloyd's 2013"). Real money is shown only as
  a number; currency drawn on screen is fictional.
- 1.2.4 Dark topics are told as documentary, never as a how-to. Politics is even-handed (SKILL.md section 1).

### 1.3 Choose the angle
- 1.3.1 Tell it as a story in time order, like a documentary, with at most one flashback ("Eighteen hours earlier...").
- 1.3.2 Plan the turn (the then-vs-now or "it nearly happened again" moment) and the landing (a short, quiet last
  line that ties back to the open, so the video loops).

Check before step 2: every claim in the plan has a source written down.

---

## Step 2. Script (written for the ear)

### 2.1 Beats
- 2.1.1 Cold open: the mystery happening, in 1-3 short sentences, with the date or place first ("September, eighteen
  fifty-nine.").
- 2.1.2 Escalate: a quick run of what people saw (short sentences in a row).
- 2.1.3 Cause: the flashback or the mechanism, one idea per scene.
- 2.1.4 Turn: then vs now, or the near miss.
- 2.1.5 Landing: the last two lines are short and slow, and the last line echoes the open ("Nine days. That's how
  close we came.").

### 2.2 Lines
- 2.2.1 One scene = one line = one shot. A sentence has at most about 19 words; long context sentences are fine in the
  middle, never in the open or the landing.
- 2.2.2 Write numbers and years the way Ved says them ("eighteen fifty-nine", "two point six trillion dollars").
- 2.2.3 Avoid sound-alikes and clusters that blur at speed. If a word blurs in the voice check, fix the wording or the
  punctuation, never the speed of that one word.
- 2.2.4 Mark the delivery in the text (it is stripped before speaking and from captions):
  `*word*` the stressed word; `[slow]` on the line the video turns on (the reveal); `...` for the held beat before a
  twist; `[fast]` for a quick list item; `[pause 0.4]` for extra air.

### 2.3 Captions
- 2.3.1 Captions show the same words as the voice (two words per chunk in the house style), timed per sentence from the
  voice step.
- 2.3.2 Keep them clear of anything they would cover (`caption_y`) and of the YouTube UI zones.

Check before step 3: the whole script read aloud at a natural pace lands near the target length (Shorts 25-60 s;
special films as planned), and every line has its facts.

---

## Step 3. Voice first: it sets the timing of everything

### 3.1 Make Ved's voice by rule (`autopilot/delivery.py`; Ved's character.json has `"engine": "delivery"`)
- 3.1.1 The voice is old Ved: Kokoro `bm_lewis`, en-us. It never changes. It is never converted into another
  speaker's audio (conversion carries that speaker's accent). The owner's own recording is never used as Ved.
- 3.1.2 Each sentence is one Kokoro take at one speed, so every word in it keeps its natural length. Words are never
  stretched or squeezed one by one (a recogniser's word times are wrong exactly on the hard words).
- 3.1.3 The speed of each sentence (learned from the approved film):
  | Sentence | Speed |
  |---|---|
  | the first sentence of the video (hook) | x1.10 |
  | 11+ words of context | x1.20 |
  | 6-10 words | x1.05 |
  | up to 5 words | x1.00 |
  | marked `[slow]` or in a scene with `"role": "reveal"` | x0.88 |
  | marked `[fast]` | x1.25 |
  | the last two spoken lines (landing) | x0.80 |
  Limits x0.78-x1.30, and never over 5.8 syllables a second.
- 3.1.4 The pause after each sentence: 0.25 s after a full stop; 0.55 s after "..."; 0.45 s before a turn ("Today",
  "But", "Then"...); 0.14 s after a 3-word punch that runs on; 0.95 s before the last repeat in the landing; plus any
  `[pause x]`. Commas stay inside the take. Every scene starts with 0.04 s of air and ends with 0.15 s.
- 3.1.5 Stress is a small pitch lift (+1.2 semitones) on the stressed words, with no change in length.
- 3.1.6 No paid voice service. The Higgsfield/ElevenLabs read was a one-time lesson (owner, 2026-12-26 and 12-28).

### 3.2 Time the video from the voice
- 3.2.1 Build the job without pictures (`build_job.py --timing`) and run the voice pass (`timing.py`).
- 3.2.2 Save `timing.json`: each scene's start, length, voice lead, speech length, Ved's mouth shape per frame, the
  loudness envelope and the caption times. Pictures and sound cues are made to this file; it is the master clock.

### 3.3 Check the dry voice before any picture is made
- 3.3.1 Words: Whisper small.en hears each line back; at least 85% of words and at most one missing word per line
  (sound-alikes and apostrophes count as heard).
- 3.3.2 Pace: measured on the audio itself (DTW against a natural take), never from recogniser word times; 95% of
  speech within about 0.85-1.15 of its sentence's pace.
- 3.3.3 Quality: DNSMOS SIG at least 3.0 in 9 s windows.
- 3.3.4 A line that fails is fixed in the words or the marks, then voiced again. Never by warping one word.

Check before step 4: timing.json exists, and every line passes 3.3.

---

## Step 4. Storyboard

### 4.1 Plan the worlds
- 4.1.1 Group the scenes into 3-6 worlds (in the reference: the night telegraph office, the street under the aurora,
  the observatory, space, the data beats). A world is one set, one light and one style family.
- 4.1.2 Give each world its style from the whole Style Atlas and the production map (layers L4-L8), chosen for this
  video (5.1.0), never copied from the last videos. Shots without Ved take
  a blended artist's look; shots with Ved keep him as his approved 2D rig. House data formats (/globe, /versus, big
  number, bar race) carry the numbers.
- 4.1.3 Light tells time and mood: lamp and aurora at night, a daylight shaft for the past, cold grid light for today.

### 4.2 Plan Ved
- 4.2.1 Ved plays a role in the story (operator, astronomer, miner, engineer), with an outfit by domain, drawn only by
  `characters/ved/make.py`, lit by each set, with a contact shadow on its floor.
- 4.2.2 At least 3 kinds of Ved shot (wide, medium, close-up; a profile walk; a back view looking at the thing).
  He acts like a person in a film (anticipation, turns to us, deadpan), never just stands and talks.

### 4.3 Plan the camera and the cuts
- 4.3.1 Open cold on the mystery in a moving shot, before any explaining.
- 4.3.2 Every shot moves (push, crane, pull back, orbit, follow); nothing on screen is still for over 1.2 s.
- 4.3.0 Plan the beats with /motion-director, and break any reference reel down with /reference-to-motion (moves
  only; never its look, words or logos). A cold open can be a /title-sequence-3d world that lands on the hook.
- 4.3.3 Cuts carry meaning: a match or morph inside one thought, a whip or zoom blur for travel, a hard cut with a
  boom and a beat of silence into the twist, a dip to black at the end. End where it began, so the video loops.

### 4.4 Checkpoint 1: the storyboard sheet
- 4.4.1 `render_all.py sheet`: one still per shot at its key moment, on one page.
- 4.4.2 Look at every still yourself (Read it). Fix anything that breaks the graphics checklist before step 5.
- 4.4.3 For special films, send the sheet to the owner and wait. For daily Shorts, keep the sheet in the job folder
  and go on.

---

## Step 5. Shots

### 5.1 Build each world in code
- 5.1.0 Styles are new for every video (owner, 2026-12-29): chosen fresh from the whole Style Atlas to fit this
  topic, never the main styles or formats of the last 7 jobs. The Carrington film sets the quality bar, not the look.
  Never soft rounded 3D people or smooth Blender sculpture sets.
- 5.1.1 One module per world in `jobs/<id>/shots/` (sets, props, figures), one function per shot. Everything is drawn
  in code: no stock footage, no AI images or video, no real logos, no country borders, real photos only PD/CC0/CC BY
  and never with faces.
- 5.1.2 Build each shot on the process model (`autopilot/process.py`) with the keyword ladder
  (`docs/keyword-ladder.md`), one rung at a time: noise displacement, procedural modeling, instanced detail, PBR
  materials, shadow, water shader, volumetric light, sky lighting, particles, bloom and grade. Skip the rungs that have
  nothing to do; run the rungs that depend on each other as one bundle; critics check after every rung and route the
  fix to the part that owns it.
- 5.1.2b Pick the skill for the beat: /code-to-video-cpp or /blender-mcp for hero 3D, /code-animation or
  /lemo-opuscar for an art-style film, /milestone-reveal for one big number, /animated-chart or /motion-effects
  for data, /manim for an exact formula (docs/style-skills.md). Use /code-animation's self-review: three rounds of
  contact sheet, the three weakest things, fix.
- 5.1.3 Things move with weight: arcs, overshoot and settle, follow-through.

### 5.2 Check the picture
- 5.2.1 Stills first (`render_all.py stills sNN t1 t2 ...`), and look at them.
- 5.2.2 The graphics checklist (`docs/graphics-checklist.md`): the style's light kind, the hot words, and picture
  quality (highlights, shadows, saturation, cast, harmony, grade, sharpness, noise, banding, texture, motion, Ved in
  the set) through `autopilot/graphcheck.py`.

### 5.3 Render to the voice
- 5.3.1 Render each shot to its scene length in timing.json plus 0.5 s of handle for the cut into the next shot.
- 5.3.2 Ved's mouth follows the visemes in timing.json; his gestures land on the stressed words.
- 5.3.3 Check every shot's frame count against timing.json. If the voice changes, the shots are rendered again to the
  new timing; never stretch a finished shot to fit.

---

## Step 6. Edit

### 6.1 Assemble
- 6.1.1 `build_job.py` (without `--timing`): every scene keeps its line and gets its shot as a full-frame video layer
  (`"enter": "none"`), with `pad` 0.12 and `lead` 0.04, so the cut lands just after the last word.
- 6.1.2 House captions on top, timed per sentence from the voice step.
- 6.1.3 Transitions as planned in 4.3.3; a twist gets a beat of silence before it.

### 6.2 Checkpoint 2: the rough cut
- 6.2.1 Render the rough cut (picture with the dry voice) and watch it: the hook in the first 2 s, the reading time
  of every text, the pace, the camera always moving, no dead air.
- 6.2.2 Read the director's checks (`director:` line). Fix and re-render only the shots that need it.
- 6.2.3 For special films, send the rough cut to the owner and wait.

---

## Step 7. Sound (the explanation always comes first)

The sound to aim for is the toast film's (owner, 2027-01-02): read `docs/sound-reference.md` first, and run `python3 -m autopilot.soundref
jobs/<id>/job.json` after the mix.

### 7.1 Effects (`jobs/<id>/shots/cues.py` writes each shot's `sNN.mp4.cues.json`)
- 7.1.1 Every effect is a real recording from the library or Openverse, checked by ear (earshot) before use, and fits
  the time and place (no glitches or UI beeps in 1859).
- 7.1.2 Fewer is better: one effect at a time, at most 3 in any 2 s. A story hit sits in a pause, never on a stressed
  word. A big reveal gets a low boom under the voice band, not a bright braam.
- 7.1.3 Beds (rain, fire, wind, crowd) live under their place and stop 0.1 s before their shot ends. Rhythms
  (telegraph key, pen marks) are placed whole, as a pattern, and never start over the first words of a scene.
- 7.1.3b Make the cue list from the picture and audit every licence (/real-sound); a missing sound is built
  with /earshot (a film kit from its bank, `kit check` before use), never a stand-in. A stop of 0.15-0.5 s in the
  music before a reveal, then the hit.
- 7.1.4 Every effect is ducked ahead of each word (word guard): tiers -15 / -12 / -8 dB by how much it covers, beds
  -13 dB under words.

### 7.2 Music
- 7.2.1 The channel's signature score (real-instrument samples; the palette follows the topic in the channel's key
  family), never changed per video without the Bible.
- 7.2.2 The music ducks for every whole line: low end -18 dB, mids -13 dB, edges and sides -6 dB, split at 300 Hz,
  with a gate that opens 0.2 s before a line, holds 1.2 s through short gaps (no pumping) and moves over about 250 ms.
  It rises again in the pauses.

### 7.3 The mix
- 7.3.1 A stereo master: voice in the centre, beds and music wide.
- 7.3.2 Ved's voice chain: high-pass, EQ, level ride, compressor, then the syllable lift at the end (each syllable
  lifted towards its neighbours' level, floor -6 dB, at most +14 dB, judged over 1.5 s), so no syllable dies.
- 7.3.3 Limiter ceiling -2 dBFS, then one linear gain to -14 LUFS (true peak at most -1 dBTP after AAC).
- 7.3.4 To change only the sound of a finished video: `scripts/remix_audio.py <job.json> <picture.mp4> <out.mp4>`
  (the picture must match the job's length within 0.2 s).

---

## Step 8. Checks (every gate must pass before delivery)

### 8.1 The voice through the finished mix (`voicecheck.check_mix`)
- 8.1.1 Every line heard clearly by Whisper small.en (as in 3.3.1).
- 8.1.2 Voice over background in the speech band at least 12 dB on every line.
- 8.1.3 Dying syllables at most 5% on any line (the approved film: 0.5%).
- 8.1.4 DNSMOS SIG at least 3.0 per line in 9 s context windows (3 windows, median), and within 0.3 of the voice alone.

### 8.2 Ears and sync
- 8.2.1 Loudness -14 LUFS (within 1 LU), true peak at most -1 dBTP.
- 8.2.2 Effects in sync with their picture (median under 20 ms), and the effects-vs-voice level from the ears report.
- 8.2.3 The speech-quality skill and /earshot realness, critique and A/B on the master; read their notes and fix what they flag.

### 8.3 Picture and story
- 8.3.1 Director's checks: hook, reading time, pace, camera, silences, Ved's shot kinds.
- 8.3.2 qa sheets, graphcheck and postcheck on the final file.
- 8.3.3 Look at stills from the final video, and listen to every word a check flagged. Measure before believing a
  complaint or a pass: find the cause in numbers, then fix it at its source.

---

## Step 9. Deliver

### 9.1 Special films and owner-requested videos
- 9.1.1 Send the finished video to the owner. It stays private until the owner says to post it.

### 9.2 Daily and bonus Shorts (SKILL.md, Produce mode)
- 9.2.1 Budget first (`python -m autopilot budget --need upload`); upload only through the pinned Zapier YouTube
  connection and check the response's channelId.
- 9.2.1b The Reel passes /reel-export's checks (safe zone, H.264, yuv420p, bt709, limited range).
- 9.2.2 Publish the file with `scripts/push_media.sh`, then the thumbnail, then the Instagram Reel, on schedule.
- 9.2.3 Write the run into `log.md`, and anything learned into `lessons.md`.

### 9.3 When the owner corrects something
- 9.3.1 Find the real cause by measuring (as in 8.3.3) and tell the owner plainly why it happened.
- 9.3.2 Fix it at the source, prove the fix with numbers, then update this file and the rule it touches in the same
  commit, so the mistake cannot come back.

---

## Never (from the owner's corrections)
- Never warp words one by one to a recogniser's timings (they rushed "Operators", "Lloyd's", "every"; 2026-12-27).
- Never convert another voice into Ved (it carried the guide's accent; 2026-12-27). Never use the owner's voice as Ved.
- Never let effects pile into noise over the voice (2026-11-22, 2026-12-26).
- Never spend paid generation credits on the voice (2026-12-28: delivery by rule).
- Never commit voice recordings, the owner's voice data, secrets or tokens to the public repo.
