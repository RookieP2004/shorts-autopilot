"""Direct a recorded narration like an editor (owner 2026-12-26: "it's just somebody reading some script. It should
be somebody talking with the viewer").

Measured on the owner's cloned voice (ElevenLabs via Higgsfield): clean (DNSMOS SIG 3.62) but slow and flat - 130
words a minute while speaking, a 7.3-semitone pitch range, the same 0.3-0.8 s pause after every phrase. Talking to a
viewer is faster in the set-ups, slower on the reveals, with a wider pitch that lifts on the words that matter and
pauses that are short inside a thought and long before a payoff. This module does that to a recording, phrase by
phrase, in ONE Praat resynthesis per phrase (speed and pitch together) so the voice is processed once:

    phrase = dict(a=start_s, b=end_s, speed=1.2, widen=1.3, stress=["blood", "red"], pause=0.15)

- speed: how much faster than recorded (1.0 = as is). Duration changes, pitch does not.
- widen: pitch movement around the phrase's own median is multiplied by this (1.0 = as recorded).
- stress: words that get a pitch lift (+lift_st semitones at the word's middle) and +gain_db of level.
- pause: silence after the phrase (seconds) when the next phrase is in the same scene.

Word times come from Whisper (word_timestamps) on the whole recording."""
import numpy as np

SR_OUT = 48000


def _norm(w):
    return "".join(c for c in w.lower() if c.isalnum() or c == "'")


def phrase(x, sr, ph, words, lift_st=2.0, gain_db=1.5, margin=(0.04, 0.16)):
    """One directed phrase: speed + pitch shape + stress, resynthesised once with overlap-add."""
    import parselmouth
    from parselmouth.praat import call
    a = max(0.0, ph["a"] - margin[0]); b = min(len(x) / sr, ph["b"] + margin[1])
    seg = x[int(a * sr):int(b * sr)].astype(np.float64)
    snd = parselmouth.Sound(seg, sr)
    man = call(snd, "To Manipulation", 0.01, 60, 400)
    pt = call(man, "Extract pitch tier")
    n = call(pt, "Get number of points")
    ts = [call(pt, "Get time from index", k) for k in range(1, n + 1)]
    fs = [call(pt, "Get value at index", k) for k in range(1, n + 1)]
    stress = {_norm(s) for s in ph.get("stress", [])}
    hits = [((w[1] + w[2]) / 2 - a, max(0.06, (w[2] - w[1]) / 2)) for w in words
            if ph["a"] - 0.05 <= w[1] <= ph["b"] + 0.05 and _norm(w[0]) in stress]
    if fs:
        med = float(np.median(fs)); wdn = ph.get("widen", 1.0)
        call(pt, "Remove points between", 0, b - a)
        for t, f in zip(ts, fs):
            st = 12 * np.log2(f / med) * wdn
            st += sum(lift_st * np.exp(-0.5 * ((t - c) / s) ** 2) for c, s in hits)
            call(pt, "Add point", t, med * 2 ** (st / 12))
        call([pt, man], "Replace pitch tier")
    sp = ph.get("speed", 1.0)
    if abs(sp - 1.0) > 1e-3:
        dt = call(man, "Extract duration tier")
        call(dt, "Add point", 0.0, 1.0 / sp)
        call(dt, "Add point", b - a, 1.0 / sp)
        call([dt, man], "Replace duration tier")
    y = call(man, "Get resynthesis (overlap-add)").values[0].astype(np.float32)
    if hits and gain_db:                                     # a little more level on the stressed words (after speed)
        tt = np.arange(len(y)) / sr
        g = np.ones(len(y), np.float32)
        for c, s in hits:
            g += (10 ** (gain_db / 20) - 1) * np.exp(-0.5 * ((tt - c / sp) / (s / sp + 0.04)) ** 2).astype(np.float32)
        y = y * g
    f = int(0.005 * sr)
    y[:f] *= np.linspace(0, 1, f); y[-f * 4:] *= np.linspace(1, 0, f * 4)
    return y


def scenes(x, sr, plan, words, log=print):
    """plan: [[phrase, phrase...] per scene] -> one array per scene (phrases joined with their pauses)."""
    out = []
    for k, phs in enumerate(plan):
        parts = []
        for j, ph in enumerate(phs):
            parts.append(phrase(x, sr, ph, words))
            if j + 1 < len(phs):
                parts.append(np.zeros(int(ph.get("pause", 0.15) * sr), np.float32))
        y = np.concatenate(parts)
        out.append(y)
        log(f"  scene {k}: {len(phs)} phrase(s) -> {len(y) / sr:.2f}s")
    return out
