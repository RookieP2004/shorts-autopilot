"""Human pace for Ved's voice (owner, 2026-12-25: "pace should look like a human speaking, not a computer narrating ...
where to make pace faster, where slower, where pitch up, where pitch down").

Three parts, used for every line Ved speaks:

1. plan_line()  - the delivery map. The line is cut into phrases at its punctuation; each phrase gets a kind (hook, number,
   contrast, question, punch, aside, list, setup), a speed, a pause before/after, the words to stress and how its end moves
   (fall for a statement, rise for a question). Script markup overrides it: *word* stresses a word, [slow]..[/slow] and
   [fast]..[/fast] change speed, [pause 0.4] adds a pause, [up] / [down] lift or drop the next phrase.
2. speak()      - the voice. The engine (Kokoro, or Chatterbox when style.voice.engine is "chatterbox") says the whole line
   so its own intonation stays joined up; Whisper finds every word; Praat (through Parselmouth) then reshapes each phrase:
   its duration (faster / slower), a pitch lift and a little extra length on stressed words, the sentence's downdrift
   and its final fall or rise; the phrases are joined again with the planned pauses.
3. analyze()    - the check. Measures what came out (syllables per second per phrase, the pitch range in semitones, the
   rise or fall at each end, the lift on each stressed word, the pauses) against human targets and writes out/pace.json
   and a `pace:` log line. Measured, never blocking, like ears: and voice:.

Tools: Parselmouth (Praat in Python, GPL-3.0, github.com/YannickJadoul/Parselmouth) and Chatterbox (MIT,
github.com/resemble-ai/chatterbox, run in its own environment by scripts/cbx_worker.py). Our own code.
"""
import json
import math
import os
import re
import subprocess
import tempfile

import numpy as np

from . import audio

SR = audio.SR

# speed (1 = the line's base speed), pause before / after (s), pitch lift of the whole phrase (semitones)
KINDS = {
    "hook":     dict(rate=1.06, before=0.00, after=0.22, lift=1.0),
    "setup":    dict(rate=1.05, before=0.00, after=0.16, lift=0.0),
    "list":     dict(rate=1.12, before=0.00, after=0.10, lift=0.0),
    "aside":    dict(rate=1.16, before=0.06, after=0.10, lift=-1.2),
    "number":   dict(rate=0.86, before=0.12, after=0.22, lift=0.6),
    "contrast": dict(rate=0.97, before=0.26, after=0.14, lift=1.4),
    "question": dict(rate=0.98, before=0.00, after=0.30, lift=0.8),
    "label":    dict(rate=1.00, before=0.10, after=0.14, lift=1.2),
    "punch":    dict(rate=0.82, before=0.34, after=0.30, lift=0.4),
    "payoff":   dict(rate=0.90, before=0.20, after=0.35, lift=0.2),
}
CONTRAST = re.compile(r"^(but|yet|and yet|however|except|instead|still|though|actually|so|here's)\b", re.I)
ASIDE = re.compile(r"^(by the way|of course|you know|in fact|which means|that is)\b", re.I)
NUMWORD = re.compile(r"\d|\b(two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|fifteen|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|hundred|thousand|million|billion|trillion|percent|half|twice|times|dozen)\b", re.I)
STRESS = re.compile(r"^(never|always|every|only|most|least|all|none|nothing|everything|no|biggest|smallest|fastest|"
                    r"slowest|first|last|real|really|exactly|even|zero|million|billion|trillion|thousand|hundred|"
                    r"double|half|twice|why|how|what|wait)$", re.I)
LABEL = re.compile(r"^(clue|step|part|suspect|reason|rule|fact|tip|level|round|chapter|act) "
                   r"(one|two|three|four|five|six|seven|eight|nine|ten|\d+)$", re.I)   # "Clue two:" is a signpost
WH = re.compile(r"^(why|what|how|where|when|who|which)\b", re.I)     # wh-questions fall; yes/no ones rise
FUNCTION = set("a an the of to in on at for and or but is are was were be been it its this that these those you your i "
               "we they he she his her our their my me us them with from by as if so do does did not can could will "
               "would should has have had just than then there here's".split())


PITCH_SCALE = float(os.environ.get("PACE_PITCH_SCALE", "0.5"))   # half the planned pitch moves: same clarity check, fewer torn words (2026-12-26)
MAX_SYLL_S = 6.0      # owner 2026-12-26: "September" at 10 syllables/s lost its "Sep"; people speak clearly at 4-6


def _clean(text):
    return re.sub(r"\s+", " ", text.replace("*", "")).strip()


def plan_line(text, role=None, energy=0.5, first=False, last=False):
    """The delivery map for one spoken line: (clean_text, phrases)."""
    toks = re.findall(r"\[(?:pause \d*\.?\d+|slow|/slow|fast|/fast|up|down)\]|[^\s\[]+", text)
    words, marks, mode, nudge, extra, inside = [], [], None, 0.0, {}, False
    for t in toks:
        m = re.fullmatch(r"\[(pause (\d*\.?\d+)|slow|/slow|fast|/fast|up|down)\]", t)
        if m:
            k = m.group(1)
            if k.startswith("pause"):
                extra[len(words)] = extra.get(len(words), 0) + float(m.group(2))
            elif k in ("slow", "fast"):
                mode = k
            elif k in ("/slow", "/fast"):
                mode = None
            else:
                nudge = 1.5 if k == "up" else -1.5
            continue
        opens, closes = t.startswith("*"), t.rstrip(".,!?;:\"')").endswith("*")
        stressed = inside or opens or closes
        inside = (inside or opens) and not closes
        words.append(t.replace("*", ""))
        marks.append({"mode": mode, "nudge": nudge, "stress": stressed})
        nudge = 0.0
    # phrases end at punctuation (and at a forced pause)
    phrases, cur = [], []
    for i, w in enumerate(words):
        if i in extra and cur:
            phrases.append(cur); cur = []
        cur.append(i)
        if re.search(r"([,;:!?]|\.{1,3}|—|-)$", w) or i == len(words) - 1:
            phrases.append(cur); cur = []
    out = []
    for n, idx in enumerate(phrases):
        ws = [words[i] for i in idx]
        txt = " ".join(ws)
        bare = re.sub(r"[^\w' ]", "", txt).strip()
        end = ws[-1][-1:] if ws[-1] else ""
        if LABEL.match(bare):
            kind = "label"
        elif end == "?":
            kind = "question"
        elif n == len(phrases) - 1 and len(phrases) > 2 and len(ws) <= 3:
            kind = "punch"
        elif CONTRAST.match(bare):
            kind = "contrast"
        elif ASIDE.match(bare):
            kind = "aside"
        elif NUMWORD.search(bare):
            kind = "number"
        elif n == len(phrases) - 1 and len(ws) <= (3 if len(phrases) > 1 else 4) and not first:
            kind = "punch"
        elif first and n == 0:
            kind = "hook"
        elif last and n == len(phrases) - 1:
            kind = "payoff"
        elif end == "," and n + 1 < len(phrases) and len(ws) <= 3:
            kind = "list"
        else:
            kind = "setup"
        k = dict(KINDS[kind])
        suspense = ws[-1].endswith("...") or ws[-1].endswith("\u2026")
        if suspense:                                              # "And yet..." hangs in the air
            k["after"] = max(k["after"], 0.38)
        rate = k["rate"] * (1 + 0.10 * (energy - 0.5))          # more energy: a touch quicker
        modes = {marks[i]["mode"] for i in idx} - {None}
        if "slow" in modes:
            rate *= 0.85
        if "fast" in modes:
            rate *= 1.15
        lift = k["lift"] + sum(marks[i]["nudge"] for i in idx) + 1.2 * (energy - 0.5)
        # stressed words: marked ones, else the strongest content word (numbers and stress words first)
        st = [j for j, i in enumerate(idx) if marks[i]["stress"]]
        content = [j for j in st if re.sub(r"[^\w']", "", ws[j]).lower() not in FUNCTION]
        st = content or st                                        # "*those* you feel": a marked small word stays
        if not st:
            cand = [(j, w) for j, w in enumerate(ws) if re.sub(r"[^\w']", "", w).lower() not in FUNCTION]
            pri = [j for j, w in cand if STRESS.match(re.sub(r"[^\w]", "", w)) or NUMWORD.search(w)]
            if pri:
                st = pri[:2]
            elif cand and len(ws) >= 3:
                st = [max(cand, key=lambda c: len(c[1]))[0]]
        before = k["before"] + extra.get(idx[0], 0.0) if n else extra.get(idx[0], 0.0)
        out.append({"text": txt, "n_words": len(ws), "kind": kind, "rate": round(rate, 3), "before": round(before, 2),
                    "after": k["after"] if n < len(phrases) - 1 else 0.0, "lift": round(lift, 2), "stress": st,
                    "end": ("fall" if WH.match(bare) else "rise") if end == "?" else
                           ("level" if suspense or (end == "," and n < len(phrases) - 1) else "fall")})
    return _clean(" ".join(words)), out


# ---------------------------------------------------------------- word timing (Whisper)

_TM = None


def model():
    """The aligner for word times: base.en, fixed (the voice check listens with a bigger model; the cut points must not
    move when the check changes)."""
    global _TM
    if _TM is None:
        from faster_whisper import WhisperModel
        _TM = WhisperModel(os.environ.get("PACE_ALIGN_MODEL", "base.en"), device="cpu", compute_type="int8")
    return _TM


def word_times(x, sr=SR):
    y = np.asarray(x, dtype=np.float32)
    if sr != 16000:
        y = audio.resample(y, sr, 16000)
    segs, _ = model().transcribe(y, language="en", word_timestamps=True, beam_size=1, condition_on_previous_text=False)
    return [(w.word.strip(), w.start, w.end) for s in segs for w in (s.words or [])]


def _align(plan_words, heard):
    """Map each planned word to a (start, end) from Whisper; fill gaps by interpolation."""
    import difflib
    norm = lambda w: re.sub(r"[^\w]", "", w.lower())
    a = [norm(w) for w in plan_words]
    b = [norm(w[0]) for w in heard]
    times = [None] * len(a)
    for blk in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks():
        for k in range(blk.size):
            times[blk.a + k] = heard[blk.b + k][1:]
    known = [i for i, t in enumerate(times) if t]
    if not known:
        return None
    for i in range(len(times)):
        if times[i] is None:
            lo = max([k for k in known if k < i], default=None)
            hi = min([k for k in known if k > i], default=None)
            s = times[lo][1] if lo is not None else 0.0
            e = times[hi][0] if hi is not None else (times[lo][1] + 0.3)
            span = (e - s) / max(1, (hi if hi is not None else i + 1) - (lo if lo is not None else -1) - 1)
            off = i - (lo if lo is not None else -1) - 1
            times[i] = (s + span * off, s + span * (off + 1))
    return times


def _refine(x, sr, times):
    """Whisper often lets a word run on into the silence after it; move each word edge to where the sound really stops."""
    hop = int(0.01 * sr)
    n = len(x) // hop
    if n < 5:
        return times
    db = 20 * np.log10(np.sqrt(np.mean(x[: n * hop].reshape(n, hop) ** 2, axis=1)) + 1e-6)
    quiet = db < np.percentile(db, 90) - 30
    out = [list(t) for t in times]
    for i in range(len(out) - 1):
        lo = int((out[i][0] + 0.06) * 100)
        hi = min(n, int((out[i + 1][0] + 0.15) * 100))
        best, run, start = (0, 0), 0, 0
        for f in range(lo, hi):
            if quiet[f]:
                if not run:
                    start = f
                run += 1
                if run > best[1]:
                    best = (start, run)
            else:
                run = 0
        if best[1] >= 5:                                     # a real pause of 50 ms or more
            out[i][1] = best[0] / 100
            # the next word starts where its sound starts - earlier than Whisper said, too (owner 2026-12-26: a late
            # Whisper start made the phrase cut chop the "To" off "Today")
            out[i + 1][0] = (best[0] + best[1]) / 100
    return [tuple(t) for t in out]


# ---------------------------------------------------------------- Praat reshaping

def _praat_phrase(seg, sr, rate, lift, stress_spans, end, decl=(0.8, -0.8), last_start=None):
    """Reshape one phrase: duration 1/rate, pitch: lift + downdrift + stressed-word bumps + end fall/rise."""
    import parselmouth
    from parselmouth.praat import call
    dur = len(seg) / sr
    if dur < 0.12:
        return seg
    snd = parselmouth.Sound(seg.astype(np.float64), sampling_frequency=sr)
    man = call(snd, "To Manipulation", 0.01, 60, 350)
    pt = call(man, "Extract pitch tier")
    n = call(pt, "Get number of points")
    if n:
        ts = [call(pt, "Get time from index", i + 1) for i in range(n)]
        fs = [call(pt, "Get value at index", i + 1) for i in range(n)]
        call(pt, "Remove points between", 0, dur)
        T, F = np.array(ts), np.array(fs)
        semi = 12 * np.log2(F / np.median(F))
        def cur(a, b):
            m = (T >= a) & (T <= b)
            return float(np.median(semi[m])) if m.sum() else 0.0
        # each stressed word is taken TO about +3 st over the phrase, from wherever the engine put it
        bells = []
        for (a, b, amp) in stress_spans:
            want = 3.0 * amp / 3.8
            bells.append(((a + b) / 2, max(0.07, (b - a) * 0.6), float(np.clip(want - cur(a, b), 1.2, 6.0))))
        ls = last_start if last_start is not None else dur - 0.42
        if end == "rise":                                       # a question: the last word ends ~4 st up
            end_shift = float(np.clip(4.0 - cur(ls, dur), 1.0, 8.0))
        elif end == "fall":                                     # a statement: it ends ~3 st down
            end_shift = float(np.clip(-3.0 - cur(ls + 0.5 * (dur - ls), dur), -5.0, -0.4))
        else:
            end_shift = 0.6
        in_stress = lambda t: any(a - 0.02 <= t <= b + 0.02 for a, b, _ in stress_spans)
        for t, f, sm in zip(ts, fs, semi):
            u = t / dur
            st = lift + decl[0] + (decl[1] - decl[0]) * u
            if stress_spans and not in_stress(t) and sm > 0:  # other peaks step back, so the stressed word leads
                st -= 0.6 * sm
            for c, w, amp in bells:
                st += amp * math.exp(-((t - c) / w) ** 2)
            tail = min(1.0, max(0.0, (t - ls) / max(0.12, dur - ls)))
            if end == "rise":
                st += end_shift * (0.5 + 0.5 * tail) if t >= ls else 0.0
            else:
                st += end_shift * tail ** 1.3
            call(pt, "Add point", t, f * 2 ** (PITCH_SCALE * st / 12))
        call([pt, man], "Replace pitch tier")
    dt = call(man, "Extract duration tier")
    k = 1.0 / rate
    call(dt, "Add point", 0.0, k)
    for (a, b, amp) in stress_spans:                           # stressed words held ~12% longer
        call(dt, "Add point", max(0, a - 0.01), k)
        call(dt, "Add point", a + 0.01, k * 1.12)
        call(dt, "Add point", b - 0.01, k * 1.12)
        call(dt, "Add point", b + 0.01, k)
    call(dt, "Add point", dur, k)
    call([man, dt], "Replace duration tier")
    out = call(man, "Get resynthesis (overlap-add)")
    return np.asarray(out.values[0], dtype=np.float32)


def raw_rates(x, sr, clean_text, phrases, timed):
    """The engine's own speed per phrase (syllables per second) and the aligned word times."""
    words = clean_text.split()
    times = _align(words, timed)
    if not times:
        return None, None
    times = _refine(x, sr, times)
    out, w0 = [], 0
    for p in phrases:
        w1 = w0 + p["n_words"]
        out.append(sum(_syll(w) for w in words[w0:w1]) / max(0.15, times[w1 - 1][1] - times[w0][0]))
        w0 = w1
    return out, times


def shape(x, sr, clean_text, phrases, strength=1.0, timed=None, norm=None):
    """Cut the line into phrases at the silences between words, reshape each, rejoin with the planned pauses."""
    words = clean_text.split()
    timed = timed or word_times(x, sr)
    times = _align(words, timed)
    if not times:
        return x, None
    times = _refine(x, sr, times)
    bounds, w0 = [], 0
    for p in phrases:
        w1 = w0 + p["n_words"]
        bounds.append((w0, w1))
        w0 = w1
    segs_t = []                                             # each phrase from just before its first word to just after its last
    for k, (a, b) in enumerate(bounds):
        s0 = 0.0 if k == 0 else max(times[a][0] - 0.07, (times[a - 1][1] + times[a][0]) / 2)   # keep soft onsets (s, f, h)
        s1 = len(x) / sr if k == len(bounds) - 1 else min(times[b - 1][1] + 0.08, (times[b - 1][1] + times[b][0]) / 2 + 0.05)
        segs_t.append((s0, max(s1, s0 + 0.05)))
    natural = [0.0] + [max(0.0, segs_t[k][0] - segs_t[k - 1][1]) for k in range(1, len(bounds))]
    # the voice's own speed per phrase, so the plan is reached from where the engine already is (Kokoro tends to rush
    # numbers, the opposite of a person); one- and two-word phrases keep their own speed
    raw = []
    for (a, b) in bounds:
        span = max(0.15, times[b - 1][1] - times[a][0])
        raw.append(sum(_syll(w) for w in words[a:b]) / span)
    long_ = [k for k, (a, b) in enumerate(bounds) if b - a >= 3] or list(range(len(bounds)))
    m_raw = float(np.mean([raw[k] for k in long_]))
    m_plan = float(np.mean([phrases[k]["rate"] for k in long_]))
    if norm:                                             # the whole video's averages, so speed varies line to line too
        m_raw, m_plan = norm
    fade = int(0.008 * sr)
    pieces, layout, t = [], [], 0.0
    for i, p in enumerate(phrases):
        seg = x[int(segs_t[i][0] * sr):int(segs_t[i][1] * sr)].copy()
        s0 = segs_t[i][0]
        a, b = bounds[i]
        spans = [(times[a + j][0] - s0, times[a + j][1] - s0, 3.8 * strength) for j in p["stress"] if a + j < b]
        if bounds[i][1] - bounds[i][0] >= 3:
            target = p["rate"] / m_plan                      # wanted speed relative to the line
            rate = min(1.35, max(0.74, target / (raw[i] / m_raw)))
        else:
            rate = p["rate"]
        rate = 1 + (rate - 1) * strength
        if raw[i] * rate > MAX_SYLL_S:                       # never faster than a person can say it clearly
            rate = MAX_SYLL_S / raw[i]
        ls = times[b - 1][0] - s0
        if p["n_words"] - 1 in p["stress"] and p["end"] == "fall":    # H* then the fall: accent, then drop late
            la, lb = times[b - 1][0] - s0, times[b - 1][1] - s0
            ls = la + 0.55 * (lb - la)
            spans = [(sa, sb if sa < la else la + 0.5 * (lb - la), amp) for sa, sb, amp in spans]
        y = _praat_phrase(seg, sr, rate, p["lift"] * strength, spans, p["end"], last_start=ls)
        if len(y) > 2 * fade:
            y[:fade] *= np.linspace(0, 1, fade)
            y[-fade:] *= np.linspace(1, 0, fade)
        if i:                                                 # the planned pause, blended with the voice's own one
            want = max(0.0, p["before"] + phrases[i - 1]["after"] + 0.06 - 0.15)   # 0.15 s of edge margin is already in the cuts
            gap = natural[i] + (want - natural[i]) * (1.0 if strength >= 0.05 else strength)   # pauses: always the plan
        else:
            gap = 0.0
        if gap > 0:
            pieces.append(np.zeros(int(gap * sr), np.float32)); t += gap
        layout.append({"start": round(t, 3), "end": round(t + len(y) / sr, 3), "kind": p["kind"]})
        pieces.append(y); t += len(y) / sr
    return np.concatenate(pieces).astype(np.float32), layout


# ---------------------------------------------------------------- engines

def _chatterbox(lines, ref, model="turbo", takes=3, log=print):
    """Say several lines with Chatterbox in its own environment (one model load for the whole video). Each line is
    said `takes` times (different seeds) and the take a listener hears best is kept: every word (Whisper small.en),
    then speech quality (DNSMOS SIG). Owner 2026-12-26: a cloned voice sometimes slurs ("close we came" -> "kills
    became"); of three takes one is clean, like a director keeping the best take."""
    py = os.environ.get("CBX_PYTHON", "/root/cbx/bin/python")
    worker = os.path.join(os.path.dirname(__file__), "..", "scripts", "cbx_worker.py")
    d = tempfile.mkdtemp(prefix="cbx-")
    takes = max(1, int(takes))
    job = {"ref": os.path.abspath(ref), "out": d, "model": model,
           "lines": [{"text": t, "exaggeration": e, "cfg": c, "seed": 1000 + 7919 * k + i}
                     for k in range(takes) for i, (t, e, c) in enumerate(lines)]}
    with open(os.path.join(d, "job.json"), "w") as f:
        json.dump(job, f)
    subprocess.run([py, os.path.abspath(worker), os.path.join(d, "job.json")], check=True)
    import soundfile as sf
    res = []
    for i, (t, _, _) in enumerate(lines):
        cands = []
        for k in range(takes):
            y, s = sf.read(os.path.join(d, f"{k * len(lines) + i:03d}.wav"), dtype="float32")
            cands.append(audio.resample(y, s, SR))
        if takes == 1:
            res.append(cands[0]); continue
        from . import voicecheck, dnsmos
        best = None
        for k, y in enumerate(cands):
            pad = np.zeros(int(0.2 * SR), np.float32)
            segs, _ = voicecheck.model().transcribe(audio.resample(np.concatenate([pad, y, pad]), SR, 16000),
                                                    language="en", beam_size=5, condition_on_previous_text=False)
            acc, miss = voicecheck.score(t, " ".join(g.text for g in segs))
            key = (round(acc, 3), dnsmos.score(y, SR)["SIG"])
            if best is None or key > best[0]:
                best = (key, k, y)
        log(f"  voice: line {i} take {best[1] + 1}/{takes} (words {best[0][0]:.2f}, quality {best[0][1]:.2f})")
        res.append(best[2])
    return res


def chatterbox_ready():
    return os.path.exists(os.environ.get("CBX_PYTHON", "/root/cbx/bin/python"))


def speak_lines(items, vcfg, log=print):
    """items: [{"text", "role", "energy", "first", "last"}] -> list of (audio, info). One call per video."""
    engine = vcfg.get("engine", "kokoro")
    if engine == "delivery":                              # Ved's approved way (autopilot/delivery.py, docs/method.md)
        from . import delivery
        return delivery.speak_lines(items, vcfg, log)
    strength = float(vcfg.get("pace_strength", 1.0))
    plans = [plan_line(it["text"], it.get("role"), it.get("energy", 0.5), it.get("first"), it.get("last")) for it in items]
    if engine == "chatterbox" and not chatterbox_ready():
        log("  pace: Chatterbox is not installed here (scripts/fetch_chatterbox.sh); using Kokoro")
        engine = "kokoro"
    if engine == "chatterbox":
        ref = vcfg.get("reference", "channel/voice/ved_ref.wav")
        raw = _chatterbox([(c, 0.35 + 0.5 * it.get("energy", 0.5), 0.45) for (c, _), it in zip(plans, items)], ref,
                          vcfg.get("chatterbox_model", "turbo"), vcfg.get("takes", 3), log)
        strength *= float(vcfg.get("chatterbox_pace_strength", 0.6))   # it already sounds human; nudge, don't push
    else:
        raw = [audio.narrator(c, vcfg.get("voice"), vcfg.get("speed", 1.0), vcfg.get("lang", "en-us"),
                              vcfg.get("pitch", 0.0), vcfg.get("warmth", 0.0)) for c, _ in plans]
    timed_all, pr, rr = [], [], []
    for (clean, phrases), x in zip(plans, raw):
        tm = None
        if strength > 0 and len(phrases) and len(x) > 0.4 * SR:
            try:
                tm = word_times(x)
                rates, _ = raw_rates(x, SR, clean, phrases, tm)
                for p, r in zip(phrases, rates or []):
                    if p["n_words"] >= 2:
                        pr.append(p["rate"]); rr.append(r)
            except Exception as e:
                log(f"  pace: timing skipped ({type(e).__name__}: {e})")
                tm = None
        timed_all.append(tm)
    norm = (float(np.mean(rr)), float(np.mean(pr))) if len(rr) >= 3 else None
    out = []
    for (clean, phrases), x, timed in zip(plans, raw, timed_all):
        info = {"engine": engine, "phrases": phrases}
        if timed:
            try:
                y, layout = shape(x, SR, clean, phrases, strength, timed, norm)
                if layout:
                    x = y
                    info["layout"] = layout
            except Exception as e:                           # the plain voice is always a safe fallback
                log(f"  pace: shaping skipped ({type(e).__name__}: {e})")
        out.append((x, info))
    return out


# ---------------------------------------------------------------- the check

TARGETS = {"rate_follow": 0.3, "f0_range_st": 8.0, "stress_lift_st": 1.5, "ends": 0.7, "pause_err_s": 0.12}


def _f0(x, sr):
    import parselmouth
    p = parselmouth.Sound(x.astype(np.float64), sampling_frequency=sr).to_pitch(0.01, 60, 350)
    return p.xs(), p.selected_array["frequency"]


def _syll(w):
    core = re.sub(r"[^\w-]", "", w)
    if re.search(r"\d", core):                                    # 1632 is said "sixteen thirty-two"
        from .voicecheck import _num
        core = _num(core.replace("-", ""))
    return max(1, len(re.findall(r"[aeiouy]+", re.sub(r"[^a-z]", " ", core.lower()))))


def analyze(lines):
    """Listen back to what came out and check it against the delivery map: does the speed follow the plan (slow where
    it should be slow), are stressed words higher, do ends fall / rise as planned, are the pauses where planned.
    lines: [(audio, info, clean_text)]."""
    plan_r, got_r, lifts, ends_ok, ends_n, perr, ranges, rep = [], [], [], 0, 0, [], [], []
    for x, info, clean in lines:
        ph = info.get("phrases") or []
        if len(x) < 0.5 * SR or not ph:
            continue
        words = clean.split()
        tm = _align(words, word_times(x))
        if not tm:
            continue
        tm = _refine(x, SR, tm)
        t, f = _f0(x, SR)
        voiced = f > 0
        if voiced.sum() < 10:
            continue
        ref = np.median(f[voiced])
        st = np.where(voiced, 12 * np.log2(np.maximum(f, 1) / ref), np.nan)
        ranges.append(float(np.nanpercentile(st, 95) - np.nanpercentile(st, 5)))
        wf, wpk = [], []                                       # each word's median pitch and its accent peak
        for (a, b) in tm:
            m = (t >= a) & (t <= b) & voiced
            wf.append(float(np.nanmedian(st[m])) if m.sum() >= 2 else np.nan)
            wpk.append(float(np.nanpercentile(st[m], 80)) if m.sum() >= 2 else np.nan)
        w0, rates = 0, []
        for k, p in enumerate(ph):
            w1 = w0 + p["n_words"]
            span = tm[w1 - 1][1] - tm[w0][0]
            rates.append(sum(_syll(w) for w in words[w0:w1]) / max(0.15, span))
            body = [wf[q] for q in range(w0, w1) if q - w0 not in p["stress"] and not np.isnan(wf[q])]
            for j in p["stress"]:
                if w0 + j < w1 and not np.isnan(wpk[w0 + j]) and body:
                    lifts.append(wpk[w0 + j] - float(np.median(body)))
            if p["end"] in ("fall", "rise") and p["n_words"] >= 3 and len(body) >= 2 and p["n_words"] - 1 not in p["stress"]:
                last = wf[w1 - 1]
                if not np.isnan(last):
                    ends_n += 1
                    rest = float(np.median([wf[q] for q in range(w0, w1 - 1) if not np.isnan(wf[q])]))
                    ends_ok += (last < rest) if p["end"] == "fall" else (last > rest)
            if k:
                gap = tm[w0][0] - tm[w0 - 1][1]
                want = p["before"] + ph[k - 1]["after"] + 0.05
                perr.append(abs(gap - want))
            rep.append({"text": p["text"][:40], "kind": p["kind"], "plan_rate": p["rate"],
                        "syll_s": round(rates[-1], 2)})
            w0 = w1
        keep = [k for k, p in enumerate(ph) if p["n_words"] >= 3]   # shorter phrases are too short to time well
        plan_r += [ph[k]["rate"] for k in keep]
        got_r += [rates[k] for k in keep]
    def spearman(a, b):                                     # Pearson on the speeds (ties are common in a plan)
        if len(a) < 4 or np.std(a) == 0:
            return 0.0
        c = np.corrcoef(a, b)[0, 1]
        return 0.0 if np.isnan(c) else float(c)
    if got_r:
        got_r = list(np.array(got_r) / np.mean(got_r))           # relative to the whole video
    r = {"phrases": len(plan_r), "rate_follow": round(spearman(plan_r, got_r), 2),
         "speed_spread": round(float(np.std(got_r)), 3) if got_r else 0,
         "f0_range_st": round(float(np.mean(ranges)), 1) if ranges else 0,
         "stress_lift_st": round(float(np.mean(lifts)), 1) if lifts else 0,
         "ends_right": f"{ends_ok}/{ends_n}", "pause_err_s": round(float(np.mean(perr)), 2) if perr else 0,
         "detail": rep}
    r["pass"] = (r["phrases"] > 0 and r["rate_follow"] >= TARGETS["rate_follow"] and
                 r["f0_range_st"] >= TARGETS["f0_range_st"] and r["stress_lift_st"] >= TARGETS["stress_lift_st"] and
                 ends_ok >= TARGETS["ends"] * max(1, ends_n) and r["pause_err_s"] <= TARGETS["pause_err_s"])
    return r


def line(r):
    return (f"pace: {'PASS' if r['pass'] else 'WEAK'}  speed follows the plan {r['rate_follow']:+.2f} (>= 0.3), "
            f"pitch range {r['f0_range_st']} st (>= 8), stressed words +{r['stress_lift_st']} st (>= 1.5), "
            f"ends right {r['ends_right']}, pauses off by {r['pause_err_s']} s (<= 0.12)")


def main(argv):
    import argparse
    import soundfile as sf
    ap = argparse.ArgumentParser(prog="autopilot pace")
    ap.add_argument("text", nargs="+")
    ap.add_argument("--engine", default=None)
    ap.add_argument("--out", default="pace_demo.wav")
    ap.add_argument("--strength", type=float, default=None)
    ap.add_argument("--plan-only", action="store_true")
    a = ap.parse_args(argv)
    text = " ".join(a.text)
    if a.plan_only:
        clean, ph = plan_line(text, first=True, last=True)
        for p in ph:
            print(f"{p['kind']:9s} x{p['rate']:.2f} +{p['before']:.2f}s  lift {p['lift']:+.1f}  end {p['end']:5s}  "
                  f"stress {[p['text'].split()[j] for j in p['stress']]}  | {p['text']}")
        return 0
    from .spec import load_style
    v = dict(load_style()["voice"])
    if a.engine:
        v["engine"] = a.engine
    if a.strength is not None:
        v["pace_strength"] = a.strength
    res = speak_lines([{"text": text, "first": True, "last": True, "energy": 0.6}], v)
    sf.write(a.out, res[0][0], SR)
    r = analyze([(res[0][0], res[0][1], plan_line(text)[0])])
    print(line(r))
    return 0
