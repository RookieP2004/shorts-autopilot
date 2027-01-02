# Ved's pace: a person talking, not a computer reading

> Since 2026-12-28 Ved's voice is made by `autopilot/delivery.py` (docs/method.md step 3). The pace map below is kept for
> other voices and for reference; its word-level shaping is not used for Ved.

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

## Clarity: no dying syllables (owner 2026-12-26)

"His Sep is dying... tele is pure but graph dies down... like he's speaking on low air." Measured: Kokoro's bm_lewis
(Ved's voice, the nearest to the owner's own) is a breathy voice (harmonics-to-noise about 6 dB) that lets about 12% of
syllables sink 12 dB or more under the line. A denoiser (DeepFilterNet) does not help (the breath is in the voice, not
noise), other voices are clearer but are not Ved (speaker likeness 0.25 for bm_george, 0.61-0.83 for blends), and a
Chatterbox clone copies the breath. So Ved keeps his voice and two fixes run on every line:
- `pace.MAX_SYLL_S` (6 syllables/s): a phrase is never sped past what a person says clearly ("September," was 10/s).
- `mixbus.syllable_lift`: a syllable more than 6 dB under the line's loud level is raised whole, up to +10 dB; pauses
  untouched. Dying syllables 12.7% -> 1.9% (bm_george 3.4%), likeness to Ved 0.93.
- Word starts: `pace._refine` puts a word's start where its sound starts, also earlier than Whisper said (a late
  Whisper start made the phrase cut chop the "To" off "Today" and 120 ms before "by itself"). The aligner is its own
  fixed model (`pace.model()`, base.en), so changing the check never moves the cuts.
- Effects never sit on words: `mixbus.word_guard` (fast, 80 ms ahead of each word) ducks every non-bed effect by tier
  (-15/-12/-8 dB); beds step back 13 dB under words (fire crackle and rain clicks read as k, t, p).
The `voice through the mix:` check listens with Whisper small.en (base.en invents misses) and reports dying syllables
per line (`weak_syllables`, at most 5% a line).

## Engines

- `kokoro` (default): Ved's own voice (bm_lewis) plus the pace map. Voice match to his reference 0.96.
- `chatterbox` (optional, `style.json` voice.engine): Chatterbox Turbo by Resemble AI (MIT, about 23k stars on GitHub),
  trained on real speech, voice cloned from `channel/voice/ved_ref.wav`, with the pace map applied more lightly on top.
  Install with `bash scripts/fetch_chatterbox.sh`; about 5 extra minutes per Short on this CPU. Its clone sits a little
  higher and further from Ved's voice (match 0.93, about 100 Hz against 86 Hz), so it stays off until the owner picks it.

Run it on any line: `python -m autopilot pace "line" --out test.wav` (`--plan-only` prints the map,
`--engine chatterbox`, `--strength 0..1`). Turn it off for one video with `"voice": {"pace": false}` in the job.

## Listening like people (2026-12-26, owner: "half of them are right, half of them are missing")
A transcript can pass while people hear words die: a recogniser guesses through damage. The voice check now also
scores every line with Microsoft's DNSMOS P.835 (`autopilot/dnsmos.py`, models in assets/models/dnsmos, CC BY 4.0;
also the /speech-quality skill): SIG >= 3.0 in the finished mix and within 0.3 of the voice alone, scored at -26 dBFS
speech level in three 9 s windows of real context. What it found:
- The music's BASS under words was the killer: 10 of 17 lines fell from 3.5 to as low as 1.2. `mixbus.duck_music`
  now takes the score's low end (under 300 Hz) away 18 dB and its centre 13 dB for each WHOLE line (`line_gate`),
  and brings it back between lines. Turning the whole score down did not fix it; this did (mix 2.78 -> 3.5).
- Pitch re-shaping at full strength tore some words ("shocked"): `pace.PITCH_SCALE` 0.5 keeps the intonation with
  fewer torn words and identical timing.
- Kokoro swallows a line-opening "And": a comma after it ("And, in July...") doubles how surely it is heard.
- Dense stacked beds (wind + rain + crowd + music) under one line make DNSMOS cliff: keep beds light under words.

## What a real narration does (2026-12-26, learned from the owner's cloned voice)
The owner recorded his own voice into Higgsfield's voice cloning and had ElevenLabs read this script once (the one
allowed paid generation; 40 credits for the clone, 3.75 for the read). Measured against our Kokoro voice:

| | Kokoro bm_lewis | owner's clone (raw take) | directed for the film |
|---|---|---|---|
| speech quality, DNSMOS SIG | 3.47 | 3.57-3.62 | 3.56 |
| breathiness (HNR) | about 6 dB (breathy) | clean | clean |
| speed while speaking | 155 wpm, even | 130 wpm, even | 103-209 wpm by line |
| pitch range (5-95%) | 12.1 st (wide but torn by PSOLA) | 7.3 st (flat) | about 11 st |
| pauses | planned | 0.26-0.84 s after every phrase, all alike | 0.08 s in a list, 0.3-0.5 s before a payoff |

What made the words clear: a clean source voice. Nothing we did to Kokoro afterwards could put back what its
breathy synthesis lost; the clone needed NO processing (even a 70 Hz low cut cost DNSMOS 0.04), so recorded voices
skip the voice chain (`mixbus.voice_chain_light`, picked when every spoken scene has a `voice_file`).

What made it sound like talking instead of reading (`autopilot/direct.py`, `jobs/2026-12-25-standard/voice_plan.py`):
- speed per phrase, not per video: set-ups and lists fast (1.22-1.30x), reveals slower (1.10-1.15x), the hook and
  the landing as spoken (1.0-1.1x);
- pitch widened about 1.3x around each phrase's own median, plus +2 st and +1.5 dB on the one or two words a person
  leans on ("by itself", "blood red", "breakfast", "first", "unplugged", "trillion", "nine days");
- pauses short inside a thought, held before a payoff ("tapping... [0.5 s] by itself", "Nine days. [0.45 s] That's how
  close we came.");
- speed and pitch in ONE resynthesis per phrase; any change that costs more than 0.1 SIG or a word is undone (a 1.22x
  speed turned "desks" into "disks": that phrase plays at 1.10x).

## Ved's voice with a real delivery (2026-12-27): transfer the TIMING, never the audio
First attempt, wrong: voice conversion (Chatterbox VC) of the guide read into Ved's timbre. Conversion keeps every
sound of the source - vowels, consonants, rhythm - so Ved came out with the guide's accent (the owner's own; owner:
"sounds like a stereotypical Indian man... learn how he speaks, not the accent"). Never convert a guide read into Ved.

Right way (`autopilot/prosody.py`, `jobs/2026-12-25-standard/ved_delivery.py`): Ved's own Kokoro voice says every phrase
himself, and only the guide's delivery is transferred - each word warped (one Praat resynthesis per phrase) to the
guide's word length, phrases placed where the guide's phrases start (so its pauses come with them), a +1.5 st lift on
the guide's stressed words, Kokoro's full clarity chain after. Result in the mix: 17/17 lines clear, 100% of words,
dying syllables 0.0% (Kokoro alone 12.4%: the room the read gives each syllable is half of clarity), DNSMOS 3.56,
likeness to Ved 0.92 and to the guide 0.00. When Kokoro slurs a word in one phrase, write the phrase another way that
keeps its words ("Sparks!" for "Sparks", "Earth's... orbit") and keep the version clean in three listens.

### Never warp word by word from a recogniser's timings (2026-12-27)
Whisper's word times are wrong for exactly the hard words: soft onsets and the first word of a phrase often get its
minimum length (0.06 s) when the real word lasts 0.3-0.5 s. Stretching each word to those lengths squeezed "Operators",
"Lloyd's", "every", "Eighteen" and "Sun" to as little as x0.12 while the rest of the line played normally, so only those
words were rushed. Delivery transfer now takes only phrase-level timing from a guide read: where each phrase starts, its
length, and the pauses. Inside a phrase the voice keeps its own rhythm: the TTS speed setting (which scales every sound
evenly) matches the read's pace, capped at 0.85-1.2, plus one even stretch of at most +-8%. Check pace with DTW on the
audio itself (MFCC alignment of the natural take against the new one), never with recogniser word times: 95% of speech
should sit within about 0.85-1.15 of its phrase's pace.
