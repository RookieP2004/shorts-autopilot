"""Method 3.3: check the dry voice before any picture (Whisper small.en words; DNSMOS SIG in 9 s windows)."""
import json, os, sys, re
sys.path.insert(0, os.getcwd())
import numpy as np, soundfile as sf
from autopilot import voicecheck, dnsmos, audio
J = "jobs/2027-01-02-m1/"
T = json.load(open(J + "timing.json"))
m = voicecheck.model()
res, cat = [], []
for r in T["scenes"]:
    if not r["say"]:
        continue
    x, sr = sf.read(J + f"out/voice/s{r['scene']:02d}.wav", dtype="float32")
    cat.append(x); cat.append(np.zeros(int(0.25 * sr), np.float32))
    import scipy.signal as ss
    x16 = ss.resample_poly(x, 16000, sr).astype(np.float32)
    segs, _ = m.transcribe(x16, language="en", beam_size=5)
    heard = " ".join(s.text for s in segs)
    acc, miss = voicecheck.score(r["say"], heard)
    ok = acc >= 0.85 and len(miss) <= 1
    res.append({"scene": r["scene"], "say": r["say"], "heard": heard.strip(), "acc": round(acc, 3), "missing": miss, "ok": ok})
    print(("OK  " if ok else "FAIL"), r["scene"], round(acc, 2), miss, "|", heard.strip())
y = np.concatenate(cat)
sig = []
for k in range(0, max(1, int(len(y) / sr) - 9) + 1, 3):
    sig.append(dnsmos.score(y[k * sr:(k + 9) * sr], sr)["SIG"])
print("DNSMOS SIG 9s windows:", sig)
json.dump({"lines": res, "sig_windows": sig, "pass": all(r["ok"] for r in res) and min(sig) >= 3.0},
          open(J + "voice_dry.json", "w"), indent=1)
print("PASS" if all(r["ok"] for r in res) and min(sig) >= 3.0 else "FAIL")
