"""Ved's delivery by rule (owner-approved 2026-12-28: "this is the way you create a video").

Learned from the approved Carrington film (jobs/2026-12-25-standard), whose timing came from one directed guide read:
the voice is old Ved (Kokoro bm_lewis) and every sentence is ONE Kokoro take at one speed, so every word in it keeps
its natural length. Nothing is warped word by word (recogniser word times are wrong exactly on the hard words, and
warping to them rushed "Operators", "Lloyd's", "every"). The rules set only:

  1. the speed of each sentence (Kokoro's own speed setting, which scales every sound evenly),
  2. the pause between sentences,
  3. a small pitch lift on the stressed words (no change of length).

Marks in a scene's "say" text (stripped before speaking and from captions):
  *word*        stressed word (else the strongest content word is chosen, as in pace.plan_line)
  [slow]        this sentence is a reveal: slower       [fast]  a quick set-up or list item
  [pause 0.4]   extra pause before the next sentence
A scene may also set "role": "reveal" (all its sentences slow) or "landing" (the payoff pace).
"""
import re

import numpy as np

from . import audio

SR = audio.SR

# measured on the approved film (24 sentences): effective Kokoro speed per sentence, pauses between them
SPEED = {"long": 1.20,      # 11+ words of context or set-up ran at x1.14-1.30
         "mid": 1.05,       # 6-10 words: x0.99-1.20
         "short": 1.00,     # up to 5 words: about natural
         "hook": 1.10,      # the first sentence of the video: x1.11
         "reveal": 0.88,    # the line the video turns on: x0.79-0.96
         "landing": 0.80,   # the last two lines: x0.79 every time
         "fast": 1.25}      # a quick list item: x1.30 at most
MIN_SPEED, MAX_SPEED = 0.78, 1.30
MAX_SYLL_S = 5.8            # the fastest sentence in the approved film; above ~6 syllables/s words start to blur
PAUSE = {"stop": 0.25,      # after a full stop
         "list": 0.14,      # after a 3-word punch that runs on ("Paper catches fire. Operators get shocked...")
         "hang": 0.55,      # after "..." (the beat before the twist): 0.50-0.66
         "turn": 0.45,      # before a contrast / then-vs-now sentence ("Today it would hit...")
         "hold": 0.95,      # before the final repeat in the landing ("Nine days." ... "That's how close we came.")
         "comma": 0.0}      # commas stay inside the take: Kokoro phrases them itself
LEAD, TAIL = 0.04, 0.15     # silence before the first word and after the last word of a scene
TURN = re.compile(r"^(today|now|but|yet|and yet|then|instead|however|except|still|so|here's|that's why)\b", re.I)
MARK = re.compile(r"\[(pause \d*\.?\d+|slow|fast)\]")


def sentences(text):
    """Split a line into sentences at . ! ? and ... (a sentence may start with '...'). Returns [(text, marks)]."""
    parts = re.findall(r".+?(?:\.\.\.|\u2026|[.!?])(?=\s|$)|.+?$", text.strip())
    out = []
    for p in parts:
        p = p.strip()
        if not p:
            continue
        marks = {"slow": "[slow]" in p, "fast": "[fast]" in p,
                 "pause": sum(float(m) for m in re.findall(r"\[pause (\d*\.?\d+)\]", p))}
        clean = re.sub(r"\s+", " ", MARK.sub(" ", p)).strip()
        if clean:
            out.append((clean, marks))
    return out


def _syll(w):
    w = re.sub(r"[^a-z]", "", w.lower())
    return max(1, len(re.findall(r"[aeiouy]+", w)) - (1 if w.endswith("e") and len(w) > 3 else 0)) if w else 0


def plan(items):
    """items: [{"text", "role", "first", "last"}] in video order -> per item a list of sentence plans
    {"text", "speed", "pause_after", "kind"}. The last two spoken lines are the landing."""
    n = len(items)
    plans = []
    for li, it in enumerate(items):
        sents = sentences(it["text"])
        role = it.get("role")
        rows = []
        for si, (s, mk) in enumerate(sents):
            words = s.replace("*", "").split()
            nw = len(words)
            if role == "landing" or li >= n - 2:
                kind = "landing"
            elif mk["slow"] or role == "reveal":
                kind = "reveal"
            elif mk["fast"]:
                kind = "fast"
            elif li == 0 and si == 0:
                kind = "hook"
            elif nw >= 11:
                kind = "long"
            elif nw >= 6:
                kind = "mid"
            else:
                kind = "short"
            rows.append({"text": s, "kind": kind, "speed": SPEED[kind], "n_words": nw, "extra": mk["pause"]})
        for si, r in enumerate(rows):                    # the pause after each sentence, from what comes next
            if si == len(rows) - 1:
                r["pause_after"] = 0.0
                continue
            nxt = rows[si + 1]
            if r["text"].endswith(("...", "\u2026")):
                p = PAUSE["hang"]
            elif nxt["kind"] == "landing" and nxt["n_words"] <= 6 and r["kind"] == "landing":
                p = PAUSE["hold"]
            elif TURN.match(nxt["text"].replace("*", "")):
                p = PAUSE["turn"]
            elif r["n_words"] <= 3 and nxt["n_words"] <= 6 and r["kind"] != "hook":
                p = PAUSE["list"]
            else:
                p = PAUSE["stop"]
            r["pause_after"] = round(p + r["extra"], 3)
        plans.append(rows)
    return plans


def _speech_span(x, floor_db=-40):
    hop = int(0.01 * SR)
    n = len(x) // hop
    if n < 2:
        return 0, len(x)
    db = 20 * np.log10(np.sqrt(np.mean(x[:n * hop].reshape(n, hop) ** 2, 1)) + 1e-9)
    on = np.where(db > db.max() + floor_db)[0]
    return (on[0] * hop, (on[-1] + 1) * hop) if len(on) else (0, len(x))


def _fit_speed(text, speed, voice, lang):
    """Lower the speed if this sentence would go past MAX_SYLL_S at it (measured on a natural-speed take)."""
    nat = audio.tts(text, voice, 1.0, lang)
    a, b = _speech_span(nat)
    syl = sum(_syll(w) for w in text.split())
    rate = syl / max(0.2, (b - a) / SR) * speed
    if rate > MAX_SYLL_S:
        speed = speed * MAX_SYLL_S / rate
    return float(np.clip(speed, MIN_SPEED, MAX_SPEED))


def speak(rows, voice="bm_lewis", lang="en-us", scale=1.0, stress=True, log=print):
    """One line's sentence plans -> (audio, layout). layout: per sentence {"start", "end"} in seconds of speech."""
    from . import pace, prosody
    pieces, layout, t = [], [], LEAD
    out = [np.zeros(int(LEAD * SR), np.float32)]
    for r in rows:
        clean = audio.clean_for_tts(r["text"])
        spd = _fit_speed(clean, r["speed"] * scale, voice, lang)
        r["speed_used"] = round(spd, 3)
        x = audio.tts(clean, voice, spd, lang)
        a, b = _speech_span(x)
        x = x[max(0, a - int(0.02 * SR)):min(len(x), b + int(0.04 * SR))]
        if stress:
            try:                                          # a gentle pitch lift on the stressed words; length unchanged
                _, ph = pace.plan_line(r["text"])
                words = clean.split()
                idx, k = [], 0
                for p in ph:
                    idx += [k + j for j in p["stress"]]
                    k += p["n_words"]
                tm = pace.word_times(x) if idx else None
                if tm:
                    timed = pace._refine(x, SR, pace._align([pace._clean(w) for w in words], tm))
                    spans = [timed[i] for i in idx if i < len(timed) and timed[i] and timed[i][1] - timed[i][0] > 0.1]
                    if spans:
                        T = len(x) / SR
                        x = prosody.warp_phrase(x, SR, [(0.0, T)], [(0.0, T)], stress=spans, lift_st=1.2, widen=1.05)
            except Exception as e:                       # the plain take is always a safe fallback
                log(f"  delivery: stress skipped ({type(e).__name__}: {str(e)[:60]})")
        layout.append({"start": round(t, 3), "end": round(t + len(x) / SR, 3)})
        out.append(x.astype(np.float32))
        t += len(x) / SR
        if r["pause_after"]:
            out.append(np.zeros(int(r["pause_after"] * SR), np.float32))
            t += r["pause_after"]
    out.append(np.zeros(int(TAIL * SR), np.float32))
    return np.concatenate(out), layout


def speak_lines(items, vcfg, log=print):
    """Same contract as pace.speak_lines: items [{"text", "role", "first", "last"}] -> [(audio, info)]."""
    voice, lang = vcfg.get("voice", "bm_lewis"), vcfg.get("lang", "en-us")
    scale = float(vcfg.get("delivery_scale", 1.0))
    res = []
    for it, rows in zip(items, plan(items)):
        x, layout = speak(rows, voice, lang, scale, vcfg.get("stress", True), log)
        phrases = [{"n_words": r["n_words"], "kind": r["kind"], "speed": r["speed_used"], "after": r["pause_after"]}
                   for r in rows]
        log("  delivery: " + " | ".join(f"{r['kind']} x{r['speed_used']:.2f}+{r['pause_after']:.2f}s" for r in rows))
        res.append((x, {"engine": "delivery", "phrases": phrases, "layout": layout}))
    return res
