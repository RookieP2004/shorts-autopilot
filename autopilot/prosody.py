"""Delivery transfer: Ved's own Kokoro voice (his sound, his accent) speaking with the DELIVERY of a guide read -
its phrasing, the length of every word, its pauses and the words it leans on (owner 2026-12-27: "keep the sound,
the old one... how he speaks, learn that from the Higgsfield one, not the accent").

Nothing of the guide's audio is used: only its timing. For each phrase of the guide, Kokoro's own take of the same
words is time-warped word by word to the guide's word lengths (one Praat resynthesis per phrase), placed where the
guide's phrase starts, and the stressed words get a small pitch lift on Kokoro's own intonation.

    out = transfer(kokoro_audio, kokoro_words, guide_spans, guide_words, phrase_words, stress, n_total, sr)"""
import numpy as np


def _norm(w):
    return "".join(c for c in w.lower() if c.isalnum() or c == "'")


def warp_phrase(  # word-level dst timings must come from a reliable source; never from Whisper (docs/pace.md)
x, sr, src_words, dst_words, stress=(), lift_st=1.5, widen=1.0, clamp=(0.55, 1.8)):
    """x: Kokoro's phrase audio. src_words / dst_words: [(start, end)] of the same words in x and in the guide (both
    relative to their phrase start). Returns x warped so word k lasts as long as the guide's word k, and the gaps
    between words as long as the guide's gaps; total length = guide phrase length."""
    import parselmouth
    from parselmouth.praat import call
    snd = parselmouth.Sound(x.astype(np.float64), sr)
    man = call(snd, "To Manipulation", 0.01, 60, 400)
    dt = call(man, "Extract duration tier")
    T = len(x) / sr
    # piecewise-constant stretch: before the first word, each word, each gap, after the last word
    src_b = [0.0] + [t for w in src_words for t in w] + [T]
    dst_len = dst_words[-1][1] + 0.05 if dst_words else T
    dst_b = [0.0] + [t for w in dst_words for t in w] + [dst_len]
    eps = 1e-4
    for k in range(len(src_b) - 1):
        s0, s1 = src_b[k], src_b[k + 1]; d0, d1 = dst_b[k], dst_b[k + 1]
        if s1 - s0 < 0.012:
            continue
        r = float(np.clip((d1 - d0) / (s1 - s0), *clamp)) if d1 > d0 else clamp[0]
        call(dt, "Add point", s0 + eps, r); call(dt, "Add point", s1 - eps, r)
    call([dt, man], "Replace duration tier")
    if stress or widen != 1.0:
        pt = call(man, "Extract pitch tier"); n = call(pt, "Get number of points")
        ts = [call(pt, "Get time from index", i) for i in range(1, n + 1)]
        fs = [call(pt, "Get value at index", i) for i in range(1, n + 1)]
        if fs:
            med = float(np.median(fs))
            call(pt, "Remove points between", 0, T)
            for t, f in zip(ts, fs):
                st = 12 * np.log2(f / med) * widen
                st += sum(lift_st * np.exp(-0.5 * ((t - (a + b) / 2) / max(0.06, (b - a) / 2)) ** 2) for a, b in stress)
                call(pt, "Add point", t, med * 2 ** (st / 12))
            call([pt, man], "Replace pitch tier")
    y = call(man, "Get resynthesis (overlap-add)").values[0].astype(np.float32)
    f = int(0.006 * sr)
    if len(y) > 4 * f:
        y[:f] *= np.linspace(0, 1, f); y[-3 * f:] *= np.linspace(1, 0, 3 * f)
    return y


def place(n_total, sr, pieces):
    """pieces: [(start_s, audio)] -> one clip of n_total samples, each piece fitted (padded/trimmed) to its slot end."""
    out = np.zeros(n_total, np.float32)
    for k, (t0, y) in enumerate(pieces):
        i0 = int(t0 * sr)
        end = int(pieces[k + 1][0] * sr) if k + 1 < len(pieces) else n_total
        y = y[:max(0, end - i0)]
        out[i0:i0 + len(y)] = y[:n_total - i0]
    return out
