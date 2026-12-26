"""Chatterbox worker (MIT, github.com/resemble-ai/chatterbox), run in its own Python environment by autopilot/pace.py:
reads a job.json {ref, out, lines: [{text, exaggeration, cfg}]} and writes out/000.wav, 001.wav ... in Ved's voice
(cloned from the reference clip). Loads the model once for the whole video."""
import json
import sys

import torch
import torchaudio as ta

torch.set_num_threads(max(1, torch.get_num_threads()))
job = json.load(open(sys.argv[1]))
turbo = job.get("model", "turbo") == "turbo"
if turbo:                                             # Turbo: closest to Ved's voice and faster on CPU
    from chatterbox.tts_turbo import ChatterboxTurboTTS as M
else:                                                 # the original: has emotion (exaggeration) control
    from chatterbox.tts import ChatterboxTTS as M

m = M.from_pretrained(device="cpu")
if job.get("ref"):                                    # no ref: the model's own built-in voice
    m.prepare_conditionals(job["ref"], exaggeration=0.5)
for i, ln in enumerate(job["lines"]):
    torch.manual_seed(ln.get("seed", 1000 + i))       # the same script gives the same take; "seed" picks another take
    if turbo:
        w = m.generate(ln["text"])
    else:
        w = m.generate(ln["text"], exaggeration=ln.get("exaggeration", 0.5), cfg_weight=ln.get("cfg", 0.45))
    ta.save(f"{job['out']}/{i:03d}.wav", w, m.sr)
    print(f"cbx line {i}: {w.shape[-1] / m.sr:.2f}s", flush=True)
