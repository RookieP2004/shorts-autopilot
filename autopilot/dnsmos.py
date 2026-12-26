"""DNSMOS P.835 (Microsoft, models CC-BY-4.0, reference code MIT) - our own minimal wrapper.
Scores speech like a listening panel: SIG (the speech itself: drop-outs, distortion, dying words), BAK (background),
OVRL (overall), P808 (overall, P.808 model). Scale 1-5. Clips under 9 s are looped to 9 s, as Microsoft's script does;
longer clips are scored in 9 s windows every `hop` seconds, so `timeline()` shows WHERE the speech goes bad."""
import os, numpy as np
import onnxruntime as ort

HERE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "models", "dnsmos"); SR = 16000; LEN = 9.01
_S = {}


def _sess():
    if not _S:
        o = ort.SessionOptions(); o.intra_op_num_threads = 2
        _S["p"] = ort.InferenceSession(os.path.join(HERE, "sig_bak_ovr.onnx"), o, providers=["CPUExecutionProvider"])
        _S["m"] = ort.InferenceSession(os.path.join(HERE, "model_v8.onnx"), o, providers=["CPUExecutionProvider"])
    return _S["p"], _S["m"]


def _poly(sig, bak, ovr):                      # Microsoft's mapping for regular (not personalised) MOS
    return (np.poly1d([-0.08397278, 1.22083953, 0.0052439])(sig), np.poly1d([-0.13166888, 1.60915514, -0.39604546])(bak),
            np.poly1d([-0.06766283, 1.11546468, 0.04602535])(ovr))


def _mel(seg):
    import librosa
    m = librosa.feature.melspectrogram(y=seg, sr=SR, n_fft=321, hop_length=160, n_mels=120)
    return ((librosa.power_to_db(m, ref=np.max) + 40) / 40).T


def to16k(x, sr):
    x = np.asarray(x, np.float32)
    if x.ndim == 2: x = x.mean(1)
    if sr != SR:
        from scipy.signal import resample_poly
        from math import gcd
        g = gcd(int(sr), SR); x = resample_poly(x, SR // g, int(sr) // g).astype(np.float32)
    return x


def _one(seg):
    p, m = _sess(); n = int(LEN * SR)
    s, b, o = p.run(None, {"input_1": seg[None, :n].astype(np.float32)})[0][0]
    p808 = m.run(None, {"input_1": _mel(seg[:n - 160])[None].astype(np.float32)})[0][0][0]
    s, b, o = _poly(s, b, o)
    return float(s), float(b), float(o), float(p808)


def level(x, target_db=-26.0):
    """Scale a clip so its active speech level is target_db dBFS (ITU-T P.56 style, -26 dBov): DNSMOS is level
    sensitive (the same line 9 dB louder scored 1.7 instead of 3.5), so every clip is scored at the same level."""
    a = np.abs(x)
    if not a.any(): return x
    fr = int(0.02 * SR); n = len(x) // fr
    if n == 0: return x
    rms = np.sqrt(np.mean(x[:n * fr].reshape(n, fr) ** 2, 1))
    act = rms[rms > rms.max() * 10 ** (-40 / 20)]                  # frames within 40 dB of the loudest = active
    lvl = np.sqrt(np.mean(act ** 2)) if len(act) else rms.max()
    return (x * (10 ** (target_db / 20) / (lvl + 1e-12))).astype(np.float32)


def score(x, sr=SR):
    """Mean SIG, BAK, OVRL, P808 of a clip (any length), scored at -26 dBFS active speech level."""
    x = level(to16k(x, sr)); n = int(LEN * SR)
    if not len(x): return dict(SIG=0, BAK=0, OVRL=0, P808=0)
    while len(x) < n: x = np.concatenate([x, x])
    hops = int(np.floor(len(x) / SR - LEN)) + 1
    r = np.array([_one(x[k * SR:k * SR + n]) for k in range(hops)])
    return dict(zip(("SIG", "BAK", "OVRL", "P808"), [round(float(v), 3) for v in r.mean(0)]))


def timeline(x, sr=SR, win=3.0, hop=0.5):
    """[(t_start, SIG, BAK, OVRL, P808)] for win-second windows (each looped to 9 s) every hop seconds."""
    x = to16k(x, sr); out = []; w = int(win * SR)
    for k in range(0, max(1, len(x) - w + 1), int(hop * SR)):
        r = score(x[k:k + w]); out.append((round(k / SR, 2), r["SIG"], r["BAK"], r["OVRL"], r["P808"]))
    return out


if __name__ == "__main__":
    import sys, soundfile as sf
    for f in sys.argv[1:]:
        x, sr = sf.read(f, dtype="float32"); print(f, score(x, sr))
