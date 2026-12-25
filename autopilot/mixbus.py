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
    return (x * gain).astype(np.float32)


def widen(m, width=0.35):
    """mono -> stereo: mid stays, a decorrelated (11 ms delayed, high-passed) side is added L and subtracted R."""
    d = int(0.011 * SR)
    side = signal.sosfilt(_sos('highpass', 300), np.concatenate([np.zeros(d, np.float32), m[:-d]]))
    return np.stack([m + width * side, m - width * side], 1).astype(np.float32)


def duck_music(mst, speech, mid_db=7.0, edge_db=2.5, side_db=1.5):
    """Under speech the music makes room for the voice where the voice lives: the CENTRE of the 250 Hz-5 kHz band ducks
    mid_db, the rest of the centre edge_db, and the sides only side_db, so the score stays wide while Ved is clear."""
    M = (mst[:, 0] + mst[:, 1]) * .5; S = (mst[:, 0] - mst[:, 1]) * .5
    lo = signal.sosfilt(_sos('lowpass', 250), M)
    hi = signal.sosfilt(_sos('highpass', 5000), M)
    band = M - lo - hi
    gm = 10 ** (-mid_db * speech / 20); ge = 10 ** (-edge_db * speech / 20); gs = 10 ** (-side_db * speech / 20)
    M2 = lo * ge + band * gm + hi * ge
    S2 = S * gs
    return np.stack([M2 + S2, M2 - S2], 1).astype(np.float32)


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


def place(n, items, speech):
    """effects -> stereo stem with pans; each steps back under speech by its tier (smooth envelope)."""
    st = np.zeros((n, 2), np.float32)
    tier_db = {1: -9.0, 2: -7.0, 3: -5.0}       # even a story hit steps back 5 dB while a word is being said
    for k, it in enumerate(items):
        x = it["x"].astype(np.float32); a0 = int(it["at"] * SR)
        if a0 >= n: continue
        x = x[:n - a0]
        sp = speech[a0:a0 + len(x)]
        x = x * 10 ** (tier_db.get(it.get("prio", 2), -6.0) * sp / 20)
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


def master(vo, items, mus, music_gain, lufs=-14.0, log=print):
    """vo: mono voice; items: effect dicts (x, at, nm, prio); mus: mono music bed already scaled (or None);
    music_gain: per-sample gain (beats that cut the music). Returns stereo float32 (n, 2) and the stems."""
    n = len(vo)
    speech = envelope(vo)
    v = voice_chain(vo)
    vst = np.stack([v, v], 1)                                         # dead centre: the same signal in both channels
    fx = place(n, items, speech)
    out = vst + fx
    mst = None
    if mus is not None:
        m2 = mus.astype(np.float32) if mus.ndim == 2 else widen(mus.astype(np.float32), .35)
        mst = duck_music(m2, speech) * music_gain[:, None]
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
