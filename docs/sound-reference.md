# The sound reference: the toast film (owner, 2027-01-02)

"For audio also, learn from this one ... I like the audio and clarity in this one." For both methods, explainers and stories. The two 3D films have the
same voice, music and mixer, so the difference is in the writing and in the effects. Measured 2027-01-02:

| | Toast (reference) | Mountain, first mix | Mountain, new mix |
|---|---|---|---|
| Effects against the voice | -13.8 dB | -20.0 dB | -16.2 dB |
| Voice above background, median | 23.3 dB | 24.5 dB | 23.3 dB |
| Same, worst line | 19.6 dB | 17.4 dB | 16.9 dB |
| A beat with no words | one, 1.3 s | none | none (needs new pictures) |
| Words per line | 6.6 | 7.3 | 7.3 |
| Speaking speed inside a line | 2.82 words/s | 2.72 | 2.72 |
| Long steady sound under words | none | wind in 3 lines, sizzle, bubbles | wind and hiss turned down by half or more |
| Speech quality (DNSMOS, voice) | 3.5 | 3.6 | 3.6 |

So Ved's voice is **not** cleaner in the toast film. It feels clearer because each line is short and plain, every sound is a real contact you can see
(a toast lands: thud), it is loud enough to enjoy, and nothing hums behind the words.

**Rules**
1. Effects are contacts: a landing, a click, a stamp. Short, on the frame, about 14 dB under the voice, best in the gap after a word.
2. Wind, rain, hiss, bubbles and crowds live in the gaps. Under words their gain is at most .3.
3. Once per film the action plays about a second with no words, then the voice comes back with the turn.
4. Lines of about 6 or 7 plain words. Numbers and long names get a line of their own.
5. One sound carries the film (the thud of the toast) and comes back at the end.
6. Keep the voice, music, captions and mixer settings as they are. `python3 -m autopilot.soundref jobs/<id>/job.json` measures 1-4 after a render.
