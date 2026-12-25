# Ved's pace: a person talking, not a computer reading

Owner, 2026-12-25: "Pace should look like a human speaking ... where to make pace faster, where to make it slower, where
to take pitch up, where to take pitch down." Code: `autopilot/pace.py`; used by the renderer for every spoken line.

## How it works

1. **The delivery map** (`plan_line`): each line is cut into phrases at its punctuation. Each phrase gets a kind and,
   from it, a speed, pauses and a pitch move:

   | Kind | Example | Speed | Pause before / after | Pitch |
   |---|---|---|---|---|
   | hook | "Hey," | a touch quick | - / 0.22 s | lifted |
   | setup | "your coffee doesn't even ripple." | quick | - / 0.16 | normal, falls at the end |
   | list / signpost | "Brakes, bumps," / "Clue two:" | quick | short | level |
   | aside | "by the way ..." | quickest | short | lower |
   | number | "five hundred thousand miles an hour" | slow, so the number lands | 0.12 / 0.22 | lift on the number |
   | contrast | "And yet..." / "But ..." | normal | 0.26 / - | a fresh, higher start |
   | question | "So why can't you feel it?" | normal | - / 0.30 | yes/no rises; why/how/what falls |
   | punch | "Nope." / "Here's the trick." | slowest | 0.34 / 0.30 | accent, then a clear fall |
   | payoff | the last line | slow | 0.20 / 0.35 | settles down |

   "..." hangs in the air (level end, 0.38 s pause). Stressed words: those marked `*like this*` in the script, else the
   strongest word (numbers, never/only/every/biggest, the longest content word).
   Script markup: `*word*` stress, `[slow]...[/slow]`, `[fast]...[/fast]`, `[pause 0.4]`, `[up]` / `[down]`.
2. **The voice**: the engine says the whole line (so its own melody stays joined up). Whisper finds every word, the
   sound itself finds the real word edges, and Praat (Parselmouth) reshapes each phrase: speed set from where the
   engine already was (Kokoro rushes numbers, a person slows down for them), stressed words taken up to about +3
   semitones and held 12% longer while the other peaks step back, the sentence drifts down, statements end about
   3 semitones down, yes/no questions end about 4 up, and the phrases are joined again with the planned pauses.
   Captions follow the new timing.
3. **The check** (`analyze`, printed as `pace:`): listens back and measures whether speed follows the plan
   (correlation >= 0.3), the pitch range (>= 8 semitones), the lift on stressed words (>= 1.5), ends that fall or rise
   as planned (>= 70%), pauses within 0.12 s. On the 2026-12-25 script: the old voice WEAK (speed -0.10, stressed words
   +1.1), the new pace PASS (speed +0.39, stressed words +3.4, pauses within 0.06 s), same clarity (94%), same voice.

## Engines

- `kokoro` (default): Ved's own voice (bm_lewis) plus the pace map. Voice match to his reference 0.96.
- `chatterbox` (optional, `style.json` voice.engine): Chatterbox Turbo by Resemble AI (MIT, about 23k stars on GitHub),
  trained on real speech, voice cloned from `channel/voice/ved_ref.wav`, with the pace map applied more lightly on top.
  Install with `bash scripts/fetch_chatterbox.sh`; about 5 extra minutes per Short on this CPU. Its clone sits a little
  higher and further from Ved's voice (match 0.93, about 100 Hz against 86 Hz), so it stays off until the owner picks it.

Run it on any line: `python -m autopilot pace "line" --out test.wav` (`--plan-only` prints the map,
`--engine chatterbox`, `--strength 0..1`). Turn it off for one video with `"voice": {"pace": false}` in the job.
