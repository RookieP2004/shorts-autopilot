# Story days: Wednesday pilots, Saturday episodes (owner, permanent, 2026-12-28)

The owner: "every Wednesday ... mix every new art style, minimum 2 different art styles that we have not used up to now,
and create a story with them, not an informing video ... no words, just storytelling: historical, mythical, fictional,
anything ... no limitation on Wednesday, only that it should be good and people should engage a lot." If a story does
well, Saturday makes its next episode, until the series is finished (2-8 episodes). Owner's choices, the same day: the
story films take the Wednesday and Saturday slots (the explainer runs the other five days); each story has its own
characters, and Ved appears only as a cameo; episodes are 45-60 s.

`python -m autopilot.story today` says what the slot makes: `PILOT` (Wednesday), `EPISODE <series> <n>` or
`START <series>` (Saturday), or `EXPLAINER` (any other day, or a Saturday when no story has qualified yet).

Everything in `docs/method.md` applies, with the changes below.

---

## The Wednesday pilot

### 1. Idea
- 1.1 Anything that is a story: history, myth, legend, fantasy, sci-fi, a fable, a revenge tale, a heist, a survival
  story. Pick what will make people watch to the end and come back for part 2.
- 1.2 Build it to continue: write `channel/story/<series>/arc.md` before anything else, with the hero, the want, the
  enemy, the world, and one line for every planned episode (2-8). Episode 1 must work on its own and end on a hook.
- 1.3 Original only. The owner's examples are the kind of story, never a source to copy: no names, characters,
  designs, signature looks or scenes from an existing anime, film, game or book (for example, never the white hair +
  eye patch + mechanical arm combination of a known hero). A real historical event or a myth keeps its real setting,
  told with respect for the culture it comes from.
- 1.4 YouTube-safe: violence is shown through staging, shadow and cuts, never gore. No real living people.

### 2. Story beats (instead of a script)
- 2.1 A 45-60 s micro arc: the hook in the first second (motion and danger, not a title), the fall or the betrayal,
  the struggle, the turn, and the last shot as a cliffhanger.
- 2.2 No narration and no speech captions. The only words on screen: a short title card, "PART 1" (or the part
  number) and the end card "PART 2 · SATURDAY" when the series can continue. A sign or a carved word inside the world
  is fine when the story needs it.
- 2.3 Faces, hands, eyes and silhouettes carry the story: one clear hero, read at phone size, the same design in every
  shot (a character sheet for the series in `channel/story/<series>/`, drawn in code).
- 2.4 Ved's cameo: once per episode, drawn in that episode's style (a face in a crowd, a statue, a portrait, a figure
  on a poster). Never the hero, never a speaking part.

### 3. Score and beat sheet first (they set the timing instead of a voice)
- 3.1 Write the beat sheet: every shot with its time, what happens, and the music moment it sits on.
- 3.2 Make the score first (the channel's real-instrument sampler; mood from the genre: drums and low strings for
  battle, a lone flute for loss, a choir for a myth). Its bars and hits are the master clock: save `timing.json` from
  the beat sheet locked to the score.
- 3.3 No voice, so the voice checks are skipped; the ears checks still run.

### 4. Art styles: at least 2 that the channel has never used
- 4.1 `python -m autopilot.story styles` lists every style that no job has used (Style Atlas: Lemo-Opuscar, C++ 3D
  Styles, Explainer Video templates, code-animation films, Reelsmith; plus /code-drawing's painted styles and the
  film-look skills). `--find "<material, mood or place>"` narrows it.
- 4.2 Pick 2 or more and give each one a meaning in the story: the world above in one style, the dungeon in another,
  a memory or flashback in a third. A style change happens on a story change (a fall, a door, a memory), never at
  random. Mix them with the method's motion rules and the keyword ladder, one rung at a time.
- 4.3 Register the pilot once its styles are chosen:
  `python -m autopilot.story pilot <job id> --title "..." --logline "..." --styles <id>,<id> --planned <2-8>`.
  It refuses a style that has been used before.

### 5-8. Shots, edit, sound, checks
As in the method. Sound carries the story (footsteps, chains, wind, a sword drawn, a door), all from the library or
built with /earshot, ducked under nothing because there is no voice, with silences used on purpose before a hit.
The director's checks, qa sheets, graphcheck and ears must pass.

### 9. Deliver
- 9.1 Title: the hook as a line people want to finish ("They left him to die in the dungeon."), no clickbait the video
  does not keep. The description ends with a question for the comments ("Should he forgive them?") and the series name
  with "Part 1".
- 9.2 Thumbnail: the most striking frame of the hero plus 2-4 words.
- 9.3 Upload and Reel as usual (budget first, pinned connection, the day's heatmap time), then
  `python -m autopilot.story posted <job id> <youtube id>`, and log it in `log.md` with "story pilot".

---

## The Saturday episode

### 1. Decide (Saturday's run, before anything else)
- 1.1 If a series is running and has episodes left: make its next episode.
- 1.2 Otherwise judge every pilot that has not been judged and is at least 2 days old. Get its numbers and the
  channel's numbers in ONE Zapier stats call (YouTube videos list, statistics part, the pilots and the last 14 Shorts),
  then for each pilot: `python -m autopilot.story judge <series> --views V --likes L --median-views M --median-lpk K`.
  A pilot qualifies when it beats the median Short on both views and likes per 1,000 views, or gets 1.5x the median
  views.
- 1.3 `python -m autopilot.story today` then names the best qualified pilot or reserve (START), or says EXPLAINER
  when none qualified (make a normal explainer).

### 2. Make the episode
- 2.1 Follow `arc.md`. Open with a 2-3 s "previously" of the last episode's key image, then carry on.
- 2.2 Keep the series' characters and its styles; one new never-used style may join when the story goes somewhere
  new (record it in arc.md).
- 2.3 The last episode ends the story for real; every other one ends on a hook and "PART N · SATURDAY".
- 2.4 After the upload: `python -m autopilot.story episode <series> <job id>` and `posted`. When the last episode is
  made the series ends, and the next Saturday starts the best qualified story waiting in reserve.

### While a series runs
Wednesday pilots keep coming. A pilot that qualifies while another series is running waits in reserve; one that does
not qualify is dropped. The weekly review compares story days with explainer days and notes what worked.
