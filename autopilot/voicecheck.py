"""The voice check: every line Ved speaks is transcribed back (faster-whisper, offline once the model is cached) and
compared with the script, so a mispronounced, swallowed or garbled word is caught before posting (learned from
Lemo-Opuscar's speech-to-text check; our own code). Measured, never blocking: out/voice.json and a `voice:` log line.
The model (~145 MB, base.en) downloads from huggingface.co the first time.
"""
import difflib
import json
import os
import re

import numpy as np

MODEL = os.environ.get("VOICE_CHECK_MODEL", "small.en")   # small.en hears like a person; base.en invents misses
_M = None


def model():
    global _M
    if _M is None:
        from faster_whisper import WhisperModel
        _M = WhisperModel(MODEL, device="cpu", compute_type="int8")
    return _M


def _num(tok):
    from num2words import num2words
    t = tok.replace(",", "")
    try:
        if re.fullmatch(r"(1[0-9]|20)\d\d", t):                    # 2012 -> twenty twelve (how years are read)
            return num2words(int(t), to="year")
        if re.fullmatch(r"\d+(\.\d+)?", t):
            return num2words(float(t) if "." in t else int(t))
    except Exception:
        pass
    return tok


def words(text):
    """Normalised word list: lowercase, numbers spelled out, %/₹/$ as words, punctuation gone."""
    t = re.sub(r"\[(?:pause \d*\.?\d+|/?slow|/?fast|up|down)\]", " ", text).replace("*", "").replace("%", " percent").replace("₹", " rupees ")
    t = re.sub(r"\$\s*(\d[\d.,]*)(\s*(?:thousand|million|billion|trillion))?", r"\1\2 dollars", t)   # $2.6 trillion -> 2.6 trillion dollars
    t = t.replace("$", " dollars ")
    t = re.sub(r"(\d),(\d)", r"\1\2", t)
    out = []
    for tok in re.findall(r"[A-Za-z']+|\d+(?:\.\d+)?", t):
        tok = _num(tok) if tok[0].isdigit() else tok
        out += re.findall(r"[a-z']+", tok.lower().replace("-", " "))
    return [w.strip("'") for w in out if w.strip("'")]


HOMOPHONES = {"threw": "through", "tonnes": "tons", "tonne": "ton", "weather": "whether", "their": "there",
              "they're": "there", "its": "it's", "two": "to", "too": "to", "four": "for", "right": "write",
              "sun": "son", "won": "one", "knew": "new", "know": "no", "hour": "our", "piece": "peace"}


def _same(ws):                                                     # a word that sounds the same counts as heard
    return [HOMOPHONES.get(w, w) for w in ws]


def score(said, heard):
    """Word accuracy 0-1 and the words of the script that were not heard (homophones count as heard; an apostrophe
    is spelling, not sound: "Lloyd's" = "Lloyds")."""
    a, b = _same([w.replace("'", "") for w in words(said)]), _same([w.replace("'", "") for w in words(heard)])
    sm = difflib.SequenceMatcher(a=a, b=b, autojunk=False)
    hit = sum(m.size for m in sm.get_matching_blocks())
    missing = [a[i] for tag, i1, i2, _, _ in sm.get_opcodes() if tag in ("replace", "delete") for i in range(i1, i2)]
    return (hit / len(a) if a else 1.0), missing


def check(ctx, out_dir, log=print, sr=None):
    from . import audio
    sr = sr or audio.SR
    m = model()
    rep, bad = [], 0
    for i, s in enumerate(ctx.job["scenes"]):
        say = s.get("say", "")
        if not say.strip():
            continue
        x = np.asarray(ctx.vo[i], dtype=np.float32)
        if sr != 16000:
            x = audio.resample(x, sr, 16000)
        segs, _ = m.transcribe(x, language="en", beam_size=3, vad_filter=False, condition_on_previous_text=False)
        heard = " ".join(g.text for g in segs).strip()
        acc, miss = score(say, heard)
        ok = acc >= 0.85 and len(miss) <= 1
        bad += not ok
        rep.append({"scene": i, "said": audio.clean_for_tts(say), "heard": heard, "accuracy": round(acc, 2),
                    "missing": miss, "ok": ok})
    with open(os.path.join(out_dir, "voice.json"), "w") as f:
        json.dump(rep, f, indent=1, ensure_ascii=False)
    worst = min(rep, key=lambda r: r["accuracy"]) if rep else None
    log(f"voice: {len(rep) - bad}/{len(rep)} lines heard back clearly"
        + (f"; check scene {worst['scene']}: heard \"{worst['heard'][:60]}\"" if bad else ""))
    return rep


def weak_syllables(x, sr):
    """Share of syllables (loudness peaks in the 250 Hz-4 kHz band) that sink more than 12 dB under the line's loud
    level - the words that die on low air. Clear speech sits under 4%."""
    from scipy import signal
    hop = int(0.01 * sr); n = len(x) // hop
    if n < 10:
        return 0.0
    band = signal.sosfilt(signal.butter(2, [250, 4000], btype="band", fs=sr, output="sos"), x)
    db = 20 * np.log10(np.sqrt(np.mean(band[:n * hop].reshape(n, hop) ** 2, 1)) + 1e-9)
    sm = np.convolve(db, np.ones(5) / 5, "same")
    ref = np.percentile(sm, 90)
    pk, _ = signal.find_peaks(sm, prominence=3, distance=8)
    pk = pk[sm[pk] > ref - 30]
    return float(np.mean(sm[pk] < ref - 12)) if len(pk) else 0.0


def check_mix(ctx, mix, stems, out_dir, log=print, sr=None, min_vbr=12.0, max_weak=0.05):
    """The voice check THROUGH THE MIX (owner 2026-12-26: "I'm not able to properly listen what you are saying"): every
    line is cut from the finished soundtrack (music, effects and all), folded to mono like a phone speaker, transcribed
    and compared with the script. It also measures the voice-to-background ratio in the speech band (300 Hz-4 kHz)
    while Ved talks; under min_vbr dB the words start to drown, whatever the transcript says. Writes out/voice_mix.json."""
    from scipy import signal
    from . import audio
    sr = sr or audio.SR
    m = model()
    sos = signal.butter(4, [300, 4000], btype="band", fs=sr, output="sos")
    mono = np.asarray(mix, np.float32)
    mono = mono.mean(axis=1) if mono.ndim == 2 else mono
    v = np.asarray(stems["voice"], np.float32)
    v = v.mean(axis=1) if v.ndim == 2 else v
    bg = np.zeros(len(v), np.float32)
    for k in ("fx", "music"):
        if stems.get(k) is not None:
            b = np.asarray(stems[k], np.float32)
            bg[:len(b)] += (b.mean(axis=1) if b.ndim == 2 else b)[:len(bg)]
    vb, bb = signal.sosfilt(sos, v), signal.sosfilt(sos, bg)
    w_all = None
    rep, bad = [], 0
    for i, s in enumerate(ctx.job["scenes"]):
        say = s.get("say", "")
        if not say.strip():
            continue
        a = int((ctx.start[i] + ctx.lead_of(i)) * sr)
        e = a + len(ctx.vo[i])
        x = mono[max(0, a - int(.1 * sr)):e + int(.15 * sr)]
        if sr != 16000:
            x = audio.resample(x, sr, 16000)
        segs, _ = m.transcribe(x, language="en", beam_size=3, vad_filter=False, condition_on_previous_text=False)
        heard = " ".join(g.text for g in segs).strip()
        acc, miss = score(say, heard)
        w = np.abs(vb[a:e]) > np.percentile(np.abs(vb[a:e]), 60) if e > a else np.zeros(0, bool)
        pv, pb = float(np.mean(vb[a:e][w] ** 2)) if w.any() else 0, float(np.mean(bb[a:e][w] ** 2)) if w.any() else 0
        vbr = 10 * np.log10((pv + 1e-12) / (pb + 1e-12))
        vbr = float(vbr)
        weak = weak_syllables(v[a:e], sr)
        from . import dnsmos                                   # Microsoft's listening-panel model (owner 2026-12-26)
        # a 9 s window of the REAL film around the line (DNSMOS loops shorter clips, and a looped music bed jumps at
        # every seam, which the model hears as damage): the line's own context, voice alone vs the full mix
        # three overlapping 9 s windows (line centred, and 2 s either side), middle score: DNSMOS can jump on one window
        c = (a + e) // 2; w = int(9.01 * sr); sm, sd = [], []
        for off in (-2.0, 0.0, 2.0):
            a9 = int(max(0, min(len(mono) - w, c - w // 2 + off * sr))); e9 = a9 + w
            sm.append(dnsmos.score(mono[a9:e9], sr)["SIG"]); sd.append(dnsmos.score(v[a9:e9], sr)["SIG"])
        sig_mix, sig_dry = float(np.median(sm)), float(np.median(sd))
        # dying syllables is a Kokoro check: a real recorded voice has its unstressed syllables 12 dB+ down by nature
        # (the owner's own take scores 9.6%), so for a recorded line it is reported, not gated
        recorded = bool(ctx.job["scenes"][i].get("voice_file"))
        ok = bool(acc >= 0.85 and len(miss) <= 1 and vbr >= min_vbr and (recorded or weak <= max_weak)
                  and sig_mix >= 3.0 and sig_dry - sig_mix <= 0.3)
        bad += not ok
        rep.append({"scene": i, "heard": heard, "accuracy": round(acc, 2), "missing": miss,
                    "voice_over_background_db": round(vbr, 1), "weak_syllables": round(weak, 3),
                    "speech_quality": round(sig_mix, 2), "speech_quality_alone": round(sig_dry, 2), "ok": ok})
    with open(os.path.join(out_dir, "voice_mix.json"), "w") as f:
        json.dump(rep, f, indent=1, ensure_ascii=False)
    lo = min(rep, key=lambda r: r["voice_over_background_db"]) if rep else None
    log(f"voice through the mix: {len(rep) - bad}/{len(rep)} lines clear; voice over background "
        f"min {lo['voice_over_background_db']} dB (scene {lo['scene']}), median "
        f"{float(np.median([r['voice_over_background_db'] for r in rep])):.1f} dB (want >= {min_vbr:g}); dying syllables "
        f"{100 * float(np.mean([r['weak_syllables'] for r in rep])):.1f}% (want <= {100 * max_weak:g}% a line); "
        f"speech quality (DNSMOS SIG) min {min(r['speech_quality'] for r in rep):.2f}, mean "
        f"{float(np.mean([r['speech_quality'] for r in rep])):.2f} (want >= 3.0, within 0.3 of the voice alone)"
        if rep else "voice through the mix: no lines")
    return rep
