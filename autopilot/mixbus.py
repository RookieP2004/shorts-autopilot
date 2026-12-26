"""The stereo master bus (owner, 2026-12-26: "it is dying and mixing... do it dual stereo, not mono").

What was wrong with the old mono sum: voice, music and effects all sat in one channel in the centre and masked each
other; the music ducked with a 0.18 s envelope that pumped on every syllable ("dying"); ffmpeg's one-pass loudnorm
then rode the gain up and down over the film; and the sum was hard-clipped when written.

Now:
- VOICE: dead centre in both channels. Rumble cut (80 Hz high-pass), a little presence (+2.5 dB at 3 kHz), a gentle
  compressor, and a slow gain ride so every line sits at the same level (no line drops away).
- MUSIC: widened to the sides (mid/side with a decorrelated side), so it surrounds the voice instead of sitting on it.
  Under speech it steps back smoothly - the mid band (250 Hz-5 kHz, where speech lives) by up to 7 dB, the lows and
  highs only 2.5 dB - with a 60 ms attack and a 700 ms release that holds between words, so it never pumps.
- EFFECTS: each one gets a place in the stereo field (equal-power pan): story hits near the centre and wide, small
  textures left or right of the voice, whooshes sweep across, beds spread wide. Under speech they step back smoothly
  by their tier (texture -9 dB, motion -7 dB, story hits -5 dB), with the same slow envelope.
- MASTER: everything summed, then a look-ahead peak limiter (no clipping), then ONE linear gain to the loudness target
  (integrated LUFS, measured with pyloudnorm), then the limiter again for the true-peak ceiling. No dynamic loudnorm.
"""
import numpy as np
from scipy import signal

SR = 48000


def _sos(kind, f, order=2):
    return signal.butter(order, f, btype=kind, fs=SR, output='sos')


def _peaking(f0, gain_db, q=1.0):
    a = 10 ** (gain_db / 40); w = 2 * np.pi * f0 / SR; al = np.sin(w) / (2 * q)
    b = [1 + al * a, -2 * np.cos(w), 1 - al * a]; d = [1 + al / a, -2 * np.cos(w), 1 - al / a]
    return np.array(b) / d[0], np.array(d) / d[0]


def envelope(x, attack=0.06, release=0.7, hold=0.25):
    """smooth level follower (attack/hold/release), 0..1 normalised to the speech level."""
    a = np.abs(x).astype(np.float32)
    k = int(0.02 * SR)
    a = np.convolve(a, np.ones(k) / k, mode='same')                    # 20 ms RMS-ish
    ref = np.percentile(a[a > 1e-4], 60) if np.any(a > 1e-4) else 1.0
    g = np.clip(a / (ref + 1e-9), 0, 1)
    # hold: a speech gap shorter than `hold` stays "speaking" (no breathing between words)
    h = int(hold * SR)
    g = signal.convolve(g, np.ones(h), mode='same', method='fft') / h * 3
    g = np.clip(g, 0, 1)
    out = np.empty_like(g)
    ca, cr = np.exp(-1 / (attack * SR)), np.exp(-1 / (release * SR))
    # one-pole attack/release, run at 1 kHz for speed, then upsampled
    step = SR // 1000
    gs = g[::step]; o = np.empty_like(gs); y = 0.0
    ca, cr = np.exp(-1 / (attack * 1000)), np.exp(-1 / (release * 1000))
    for i, v in enumerate(gs):
        c = ca if v > y else cr
        y = c * y + (1 - c) * v; o[i] = y
    out = np.interp(np.arange(len(g)), np.arange(len(o)) * step, o).astype(np.float32)
    return out


def syllable_lift(x, floor_db=-6.0, max_db=14.0):
    """Owner 2026-12-26: "Sep... is dying... tele is pure but graph dies down... like he's speaking on low air".
    Kokoro (and a fast compressor after a loud syllable) can leave a syllable 10-20 dB under its neighbours. Each
    syllable is found on its own (a loudness peak in the 250 Hz-4 kHz band, from the valley before it to the valley
    after it); one whose peak sits more than -floor_db under the loud level of the speech around it (+-1.5 s) is raised
    WHOLE by the missing dB (at most max_db), with soft 10 ms edges. Loud syllables, the dips between syllables and the
    pauses are not touched, so the rhythm of the speech stays and nothing pumps."""
    if not np.any(x): return x
    hop = int(0.01 * SR); n = len(x) // hop
    if n < 10: return x
    band = signal.sosfilt(signal.butter(2, [250, 4000], btype="band", fs=SR, output="sos"), x)
    db = 20 * np.log10(np.sqrt(np.mean(band[:n * hop].reshape(n, hop) ** 2, 1)) + 1e-9)
    sm = np.convolve(db, np.ones(5) / 5, "same")
    W = 150                                                  # +-1.5 s of context for "loud"
    live = sm > np.percentile(sm, 90) - 40
    idx = np.arange(0, n, 10)
    ref = np.array([np.percentile(sm[max(0, k - W):k + W + 1][live[max(0, k - W):k + W + 1]], 90)
                    if live[max(0, k - W):k + W + 1].any() else sm.max() for k in idx])
    ref = np.interp(np.arange(n), idx, ref)
    pk, _ = signal.find_peaks(sm, prominence=3, distance=8)
    pk = pk[sm[pk] > ref[pk] - 30]                           # syllables, not noise in a pause
    if not len(pk): return x
    gain = np.zeros(n)
    for k, p in enumerate(pk):
        d = min(max_db, (ref[p] + floor_db) - sm[p])
        if d <= 0: continue
        a = pk[k - 1] + int(np.argmin(sm[pk[k - 1]:p])) if k else max(0, p - 15)
        b = p + int(np.argmin(sm[p:pk[k + 1]])) if k + 1 < len(pk) else min(n - 1, p + 15)
        seg = np.full(b - a + 1, d)
        e = min(2, len(seg) // 3)                            # 10-20 ms soft edges
        if e: seg[:e] *= np.linspace(.3, 1, e); seg[-e:] *= np.linspace(1, .3, e)
        gain[a:b + 1] = np.maximum(gain[a:b + 1], seg)
    g = 10 ** (gain / 20)
    gs = np.interp(np.arange(len(x)), np.arange(n) * hop + hop / 2, g)
    gs = signal.sosfiltfilt(signal.butter(1, 60, fs=SR, output="sos"), gs)   # ~3 ms smoothing: no clicks
    return (x * gs).astype(np.float32)


def voice_chain_light(vo):
    """For a recorded / real voice (owner's clone): left as it is. Measured with DNSMOS on the directed clips: as
    directed 3.56, with only a 70 Hz low cut 3.52, with a gentle 2:1 3.51 - every touch costs a little, and the voice
    is already clean and even. Only the master's limiter acts on it."""
    return np.asarray(vo, np.float32)


def voice_chain(vo):
    if not np.any(vo): return vo
    x = signal.sosfilt(_sos('highpass', 80), vo)
    b, a = _peaking(3000, 2.5, 0.9); x = signal.lfilter(b, a, x)
    # slow gain ride: every phrase at the same level (+-5 dB at most)
    k = int(0.4 * SR)
    rms = np.sqrt(np.convolve(x ** 2, np.ones(k) / k, mode='same') + 1e-12)
    voiced = rms > np.percentile(rms, 40)
    target = np.median(rms[voiced]) if np.any(voiced) else 1.0
    ride = np.clip(target / (rms + 1e-9), 10 ** (-5 / 20), 10 ** (5 / 20))
    ride[~voiced] = 1.0
    ride = signal.sosfiltfilt(_sos('lowpass', 1.5, 1), ride)       # smooth (1.5 Hz): rides phrases, not syllables
    x = x * ride
    # gentle compressor: 3:1 above the speech level, 5 ms attack, 120 ms release
    env = np.abs(x); lvl = np.empty_like(env); y = 0.0
    step = SR // 2000; e2 = env[::step]; o = np.empty_like(e2)
    ca, cr = np.exp(-1 / (0.005 * 2000)), np.exp(-1 / (0.12 * 2000))
    for i, v in enumerate(e2):
        c = ca if v > y else cr; y = c * y + (1 - c) * v; o[i] = y
    lvl = np.interp(np.arange(len(env)), np.arange(len(o)) * step, o)
    thr = np.percentile(lvl[lvl > 1e-4], 70) if np.any(lvl > 1e-4) else 1
    over = np.maximum(lvl / thr, 1.0)
    gain = over ** (1 / 3 - 1)
    # last: lift any syllable the voice or the compressor left sunken (a loud "TE" must not take "graph" down with it)
    return syllable_lift((x * gain).astype(np.float32))


def widen(m, width=0.35):
    """mono -> stereo: mid stays, a decorrelated (11 ms delayed, high-passed) side is added L and subtracted R."""
    d = int(0.011 * SR)
    side = signal.sosfilt(_sos('highpass', 300), np.concatenate([np.zeros(d, np.float32), m[:-d]]))
    return np.stack([m + width * side, m - width * side], 1).astype(np.float32)


def line_gate(vo, pre=0.2, hold=1.2):
    """1 from just before a line starts until just after it ends (short breaths inside a line stay 1), 0 between
    lines, with ~120 ms slopes: the music steps aside for the WHOLE line, not word by word (word-by-word ducking let
    the bass swell back in every little gap and still buried the words)."""
    e = envelope(vo, attack=0.02, release=0.25, hold=hold)
    g = np.clip(e * 4.0, 0, 1)
    k = int(pre * SR)
    g = np.maximum(g, np.concatenate([g[k:], np.zeros(k, np.float32)]))      # start before the first word
    sos = signal.butter(1, 2, fs=SR, output="sos")                            # ~250 ms slopes: no pumping
    return np.clip(signal.sosfiltfilt(sos, g), 0, 1).astype(np.float32)


def duck_music(mst, speech, low_db=18.0, mid_db=13.0, edge_db=6.0, side_db=6.0, split=300.0):
    """Under speech the music gets out of the voice's way (owner 2026-12-26: "his words are just dying... like he's
    speaking on low air"). Measured with DNSMOS: the score's BASS under a word - cellos, basses, low drones, sitting on
    the 85-180 Hz body of Ved's voice - is what killed the words (speech quality 3.4 -> 1.5 on those lines); turning
    the whole score down 10 dB did not fix it, taking its bass away under words did. So, while a word is said: the bass
    under `split` Hz ducks low_db (both channels), the centre of the 200 Hz-5 kHz band ducks mid_db, the highs edge_db,
    the sides side_db. Between lines the score comes back whole."""
    lo = signal.sosfilt(_sos('lowpass', split), mst, axis=0)
    rest = mst - lo
    M = (rest[:, 0] + rest[:, 1]) * .5; S = (rest[:, 0] - rest[:, 1]) * .5
    hi = signal.sosfilt(_sos('highpass', 5000), M)
    band = M - hi
    gl = 10 ** (-low_db * speech / 20); gm = 10 ** (-mid_db * speech / 20)
    ge = 10 ** (-edge_db * speech / 20); gs = 10 ** (-side_db * speech / 20)
    M2 = band * gm + hi * ge
    S2 = S * gs
    return (np.stack([M2 + S2, M2 - S2], 1) + lo * gl[:, None]).astype(np.float32)




TEXTURE = {"tick", "click", "pop", "type", "paper", "marker", "tape", "footsteps", "vibrate", "scratch", "telegraph"}
SWEEP = {"whoosh", "swoosh_soft", "sweep", "riser", "slide"}
WIDE = {"drone", "hum", "crickets", "projector", "bubbles", "rain", "wind", "crowd", "rumble", "crackle"}
TEXTURE.add("sizzle")


def pan_for(item, k):
    nm = item["nm"]
    if nm in WIDE: return None                       # beds: spread wide (decorrelated), not panned
    if nm in SWEEP: return "sweep"
    if item.get("prio", 2) >= 3: return 0.12 * (1 if k % 2 else -1)     # story hits: near centre
    if nm in TEXTURE: return 0.55 * (1 if k % 2 else -1)                 # small sounds: beside the voice
    return 0.3 * (1 if k % 2 else -1)


def word_guard(vo, lookahead=0.08):
    """Where a word is being said, on a fast envelope that starts lookahead seconds BEFORE the word (owner
    2026-12-26: a whoosh on the cut ate the "And" of "And in July"; telegraph taps ate the "-ged" of "unplugged")."""
    g = envelope(vo, attack=0.005, release=0.12, hold=0.06)
    k = int(lookahead * SR)
    return np.maximum(g, np.concatenate([g[k:], np.zeros(k, np.float32)]))


def place(n, items, speech, guard=None):
    """effects -> stereo stem with pans. Beds step back on the smooth speech envelope; every other effect steps back by
    its tier on the word guard (fast, ahead of each word), so no effect sits on top of a word."""
    st = np.zeros((n, 2), np.float32)
    tier_db = {1: -15.0, 2: -12.0, 3: -8.0}     # under a word: textures nearly gone, even a story hit 8 dB down
    guard = speech if guard is None else guard
    for k, it in enumerate(items):
        x = it["x"].astype(np.float32); a0 = int(it["at"] * SR)
        if a0 >= n: continue
        x = x[:n - a0]
        bed = it["nm"] in WIDE
        sp = (speech if bed else guard)[a0:a0 + len(x)]
        x = x * 10 ** ((-13.0 if bed else tier_db.get(it.get("prio", 2), -12.0)) * sp / 20)   # beds -13 dB under words: crackle and rain clicks read as k, t, p
        p = pan_for(it, k)
        if p is None:
            seg = widen(x, .8)
        elif p == "sweep":
            u = np.linspace(-.6, .6, len(x)) * (1 if k % 2 else -1)
            th = (u + 1) * np.pi / 4
            seg = np.stack([x * np.cos(th), x * np.sin(th)], 1)
        else:
            th = (p + 1) * np.pi / 4
            seg = np.stack([x * np.cos(th), x * np.sin(th)], 1) * np.sqrt(2) * .85
        st[a0:a0 + len(seg)] += seg
    return st


def limiter(x, ceiling_db=-1.5, look=0.005, release=0.08):
    c = 10 ** (ceiling_db / 20)
    pk = np.abs(x).max(axis=1)
    la = int(look * SR)
    # peak over the look-ahead window
    pkw = np.maximum.reduce([np.roll(pk, -j) for j in range(0, la, max(1, la // 8))])
    g = np.minimum(1.0, c / (pkw + 1e-9))
    # smooth release (attack instant)
    step = 48; gs = g[::step]; o = np.empty_like(gs); y = 1.0; cr = np.exp(-1 / (release * SR / step))
    for i, v in enumerate(gs):
        y = v if v < y else cr * y + (1 - cr) * v; o[i] = y
    g = np.minimum(g, np.interp(np.arange(len(g)), np.arange(len(o)) * step, o))
    return (x * g[:, None]).astype(np.float32)


def master(vo, items, mus, music_gain, lufs=-14.0, log=print, light=False):
    """vo: mono voice; items: effect dicts (x, at, nm, prio); mus: mono music bed already scaled (or None);
    music_gain: per-sample gain (beats that cut the music). Returns stereo float32 (n, 2) and the stems."""
    n = len(vo)
    speech = envelope(vo)
    v = voice_chain_light(vo) if light else voice_chain(vo)
    vst = np.stack([v, v], 1)                                         # dead centre: the same signal in both channels
    fx = place(n, items, speech, word_guard(vo))
    out = vst + fx
    mst = None
    if mus is not None:
        m2 = mus.astype(np.float32) if mus.ndim == 2 else widen(mus.astype(np.float32), .35)
        mst = duck_music(m2, line_gate(vo)) * music_gain[:, None]
        out = out + mst
    out = limiter(out, -1.0)
    try:
        import pyloudnorm as pyln
        meter = pyln.Meter(SR)
        L = meter.integrated_loudness(out)
        g = 10 ** ((lufs - L) / 20)
        out = limiter(out * g, -2.0)
        log(f"master: {L:.1f} LUFS -> {lufs} LUFS (+{20 * np.log10(g):.1f} dB, one linear gain), peak limited to -2.0 dBFS (AAC stays under -1 dBTP)")
    except Exception as e:
        log(f"master: loudness meter unavailable ({e}); peak limited only")
    return out, dict(voice=vst, fx=fx, music=mst, speech=speech)
