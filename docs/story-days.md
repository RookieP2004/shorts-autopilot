# Story films: Wednesday pilots, daily episodes (owner, permanent, 2026-12-28; schedule 2027-01-02)

The owner: "every Wednesday ... mix every new art style, minimum 2 different art styles that we have not used up to now,
and create a story with them, not an informing video ... historical, mythical, fictional, anything ... no limitation
on Wednesday, only that it should be good and people should engage a lot." Story films have words: a storyteller
sharing the story with us (like Roblox story mode: "I was betrayed by my own team..."), characters talking to each
other, or both, with full sound (owner, 2026-12-28 14:08: "there will be words, there will be sound, there will be
communication"). Schedule (owner, 2027-01-02, replaces 2026-12-29): the daily
explainer always goes out (slot a); the story film is an EXTRA video (slot b).

| Day | What slot b does |
|---|---|
| Wednesday | a new **2D** story pilot |
| Thursday | judge it. Good: its next episode, in 2D, and one every day until the series ends. Weak: drop it, and a **new story in 3D** goes out |
| Friday | judge the 3D pilot. Good: its next episodes, in 3D, one a day until the series ends (the first one on Saturday: it renders Friday night). Weak: drop it |
| Until next Wednesday | the running series, or no story film |

A series that does well is never paused and keeps its form (2D stays 2D, 3D stays 3D). Plan at most 7 parts for a 2D series and 5 for a 3D one,
so the next Wednesday is free for a new pilot; if one is still running, it finishes first. The 3D pilot is prepared and rendered on Wednesday
night, before the verdict. If Wednesday's pilot wins, the 3D one is kept for the next time it is needed. 3D films come from the night queue
(`python3 -m autopilot.queue3d due b`, `ved3d/docs/laptop.md`); one he has not let render goes out the day after it does.
Owner's choices: each story has its own characters and voices; Ved appears only as a Stan Lee-style background cameo in every episode;
facts only when they serve the story (2.6); episodes are 45-60 s.

`python -m autopilot.story today` says what slot b makes: `PILOT`, `JUDGE` (judge the last pilot first, then ask again),
`EPISODE <series> <n>` / `START <series>` in 2D; the same words with `3D` mean "deliver the rendered film"; `NONE` means no story film.

**A 3D story film** follows this page for idea, script, voices, cameo and arc, and `ved3d/docs/method-3d.md` for everything made in Blender
(its own people and places, two or more 3D styles never used). Its `jobs/<film>/story.json` holds title, logline, styles, planned, narrator, cast.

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

### 2. Script: story, narration and dialogue
- 2.1 A 45-60 s micro arc: the hook in the first second (danger or a striking line, not a title), the fall or the
  betrayal, the struggle, the turn, and the last shot as a cliffhanger.
- 2.2 Pick the telling, with no limits: a storyteller in the first person ("I was the weakest one down there...");
  a narrator in the third person; two or three characters talking, with a little narration between; or a mix.
  Lines are short and spoken to be heard (method step 2.2): a line of dialogue is one sentence, mostly under 12 words.
- 2.3 Captions on, in the house style, for every spoken line. On screen too: a short title card, the part number, and
  the end card "PART 2 · TOMORROW" when the series continues.
- 2.4 Faces, hands, eyes and silhouettes act the lines: one clear hero, read at phone size, the same design in every
  shot (a character sheet for the series in `channel/story/<series>/`, drawn in code). Mouths move with the voice.
- 2.5 Ved's cameo, like Stan Lee in the Marvel films (owner, 2026-12-28 14:14): he appears in every story episode, once,
  for 1-2 s, in the background, drawn in that shot's style and dressed for that world (a merchant in the crowd, a
  guard at a gate, a face in a painting, a statue, a passer-by). Fans should enjoy spotting him. He is never in the
  main frame, never the hero or a side character, never speaks, and never talks to or touches the story's characters.

- 2.6 Facts are welcome when they belong to the story, never as a lecture (owner, 2026-12-28 14:10): out-of-the-box,
  "how could this really work" ideas about the story's own creature, power or world. A phoenix: where its fire could
  be stored (heat-making cells, brown fat, a fuel organ, something in its DNA); a hydra: how its body could regrow
  heads, from real regenerators (axolotls, planarians, lizards that regrow tails, salamander limbs). Real science is
  stated correctly and checked like any fact (method 1.2); the leap beyond it is the story's own speculation, said in
  the story's voice ("maybe", "legend says", a character's theory), never presented as proven.

### 3. Voices first (they set the timing, as in the method)
- 3.1 Every series gets a new narrator: an open-source Kokoro voice (28 English voices, US and UK, men and women) or a
  blend of two ("af_heart:0.6,af_bella:0.4"). Never Ved's bm_lewis or a blend with it, and never another series'
  narrator: `python -m autopilot.story voices` lists the free ones, and `python -m autopilot.story likeness <voice>`
  must say "distinct" (under 0.60 against Ved and every other narrator; the same voice scores about 0.87).
- 3.2 Each speaking character gets a voice of their own that fits them (age, weight, accent, warmth); no two
  characters in a series share one. The narrator and the cast are locked in the series' record when the pilot is
  registered, and every later episode uses exactly those voices.
- 3.3 Every voice goes through the delivery rules (`autopilot/delivery.py`, method step 3.1) with the scene's voice
  set (`"voice": {"voice": "<id>", "engine": "delivery"}`): one take per sentence, learned pauses, pitch-only stress.
  A character can be given more drama with `[slow]`, `[fast]`, `...` and `[pause]`. No voice conversion, no cloning of
  anyone's real voice, no paid voice service.
- 3.4 All voice checks run (method 3.3 and 8.1): every line heard, no dying syllables, speech quality, and through
  the mix the voice stays at least 12 dB over the music and effects. The score and effects are cut around the lines.

### 4. Art styles: at least 2 that the channel has never used
- 4.1 `python -m autopilot.story styles` lists every style that no job has used (Style Atlas: Lemo-Opuscar, C++ 3D
  Styles, Explainer Video templates, code-animation films, Reelsmith; plus /code-drawing's painted styles and the
  film-look skills). `--find "<material, mood or place>"` narrows it.
- 4.2 Pick 2 or more and give each one a meaning in the story: the world above in one style, the dungeon in another,
  a memory or flashback in a third. A style change happens on a story change (a fall, a door, a memory), never at
  random. Mix them with the method's motion rules and the keyword ladder, one rung at a time.
- 4.3 Register the pilot once its styles are chosen:
  `python -m autopilot.story pilot <job id> --title "..." --logline "..." --styles <id>,<id> --planned <2-8>
  --narrator <voice> --cast "Name=voice,Name=voice"`. It refuses a style used before, Ved's voice, a narrator that
  belongs to another series, and two characters with one voice.

### 5-8. Shots, edit, sound, checks
As in the method. Sound builds the world (footsteps, chains, wind, a sword drawn, a door), all from the library or
built with /earshot, ducked under every line like the explainer's, with silences used on purpose before a hit. The
score follows the genre (drums and low strings for battle, a lone flute for loss, a choir for a myth). The director's
checks, qa sheets, graphcheck, voice checks and ears must pass.

### 9. Deliver
- 9.1 Title: the hook as a line people want to finish ("They left him to die in the dungeon."), no clickbait the video
  does not keep. The description ends with a question for the comments ("Should he forgive them?") and the series name
  with "Part 1".
- 9.2 Thumbnail: the most striking frame of the hero plus 2-4 words, sent to the owner in the chat to set in Studio.
- 9.3 Upload and Reel as usual (budget first, pinned connection, the day's heatmap time), then
  `python -m autopilot.story posted <job id> <youtube id>`, and log it in `log.md` with "story pilot".

---

## The episodes (every day after a pilot qualifies)

### 1. Decide (slot b's run, before anything else)
- 1.1 If a series is running and has episodes left: make its next episode.
- 1.2 Otherwise judge every pilot that has not been judged (the day after it posts, about 20 hours in). Get its numbers and the
  channel's numbers in ONE Zapier stats call (YouTube videos list, statistics part, the pilots and the last 14 Shorts),
  then for each pilot: `python -m autopilot.story judge <series> --views V --likes L --median-views M --median-lpk K`.
  A pilot qualifies when it beats the median Short on both views and likes per 1,000 views, or gets 1.5x the median
  views.
- 1.3 `python -m autopilot.story today` then names the next step: START (it qualified), PILOT3D (Wednesday's was weak), or NONE.

### 2. Make the episode
- 2.1 Follow `arc.md`. Open with a 2-3 s "previously" of the last episode's key image, then carry on.
- 2.2 Keep the series' characters, voices (`python -m autopilot.story voices <series>`) and styles; one new never-used style may join when the story goes somewhere
  new (record it in arc.md).
- 2.3 The last episode ends the story for real; every other one ends on a hook and "PART N · TOMORROW".
- 2.4 After the upload: `python -m autopilot.story episode <series> <job id>` and `posted`. When the last episode is
  made the series ends, and the next Wednesday brings a new pilot.

### After the week
The weekly review compares story days with explainer days, and 2D stories with 3D stories, and notes what worked.
