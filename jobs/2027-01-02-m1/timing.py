"""Method step 3.2: voice first. Voices every line with Ved's delivery engine (Kokoro bm_lewis, autopilot/delivery.py)
from job.json built with `build_job.py --timing`, and saves timing.json (the master clock): per scene start, length,
voice lead, speech length, mouth shapes per frame, loudness envelope, caption times. Dry voice WAVs go to
out/voice/ (not committed). Usage: python jobs/2027-01-02-m1/timing.py"""
import json, os, sys
sys.path.insert(0, os.getcwd())
import numpy as np
import soundfile as sf
from autopilot import render, audio
from autopilot.spec import load_json
from autopilot.render import Ctx, job_style, load_characters

J = "jobs/2027-01-02-m1/"
job = load_json(J + "job.json")
style = job_style(job, render.ROOT)
ctx = Ctx(job, style, load_characters(render.ROOT), render.ROOT)
spoken = render._speak_all(ctx)
os.makedirs(J + "out/voice", exist_ok=True)
rows, t = [], 0.0
for i, s in enumerate(job["scenes"]):
    lead = ctx.lead_of(i)
    x = spoken[i][0] if s.get("say") else np.zeros(0, np.float32)
    info = spoken[i][1] if s.get("say") else {}
    speech = len(x) / audio.SR
    dur = max(s.get("dur", 0), s.get("min_dur", 1.2), lead + speech + s.get("pad", style["scene_pad"]))
    frames = int(round(dur * ctx.fps)); dur = frames / ctx.fps
    env = audio.envelope(x, ctx.fps) if len(x) else np.zeros(0)
    vis = audio.visemes(env, audio.brightness(x, ctx.fps)) if len(x) else []
    if len(x):
        sf.write(J + f"out/voice/s{i:02d}.wav", x, audio.SR)
    caps = render.caption_chunks(s.get("say", ""), lead, lead + speech, 2, info.get("layout"), info.get("phrases")) if s.get("say") else []
    rows.append({"scene": i, "say": s.get("say", ""), "start": round(t, 3), "dur": round(dur, 3), "frames": frames,
                 "lead": round(lead, 3), "speech": round(speech, 3), "rows": info.get("rows"),
                 "visemes": [str(v) for v in vis], "envelope": [round(float(e), 3) for e in env],
                 "captions": caps})
    t += dur
json.dump({"id": job["id"], "fps": ctx.fps, "total": round(t, 3), "scenes": rows}, open(J + "timing.json", "w"), indent=0, default=str)
words = sum(len(s.get("say", "").replace("*", "").split()) for s in job["scenes"])
print(f"total {t:.2f}s, {words} words, {words / t:.2f} words/s")
for r in rows:
    print(f"{r['scene']:2d} {r['start']:6.2f} {r['dur']:5.2f} speech {r['speech']:5.2f}  {r['say'][:60]}")
