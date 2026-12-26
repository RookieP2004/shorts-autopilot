"""Voice conversion with Chatterbox (Resemble AI, MIT), run in its own environment:
keep a recording's words, timing and delivery, give it another voice.

    /root/cbx/bin/python scripts/cbx_vc.py TARGET_VOICE.wav OUT_DIR SRC1.wav [SRC2.wav ...]
    VC_SEED=11 picks another take (the model samples noise; a different seed smudges different words)

The target voice is read from its first 10 s. Each output keeps the source's length (padded or trimmed to it)."""
import os, sys
import numpy as np
import soundfile as sf
import torch
from chatterbox.vc import ChatterboxVC

target, out, srcs = sys.argv[1], sys.argv[2], sys.argv[3:]
os.makedirs(out, exist_ok=True)
seed = int(os.environ.get("VC_SEED", "7"))
vc = ChatterboxVC.from_pretrained("cpu")
vc.set_target_voice(target)
for p in srcs:
    torch.manual_seed(seed)
    with torch.inference_mode():
        w = vc.generate(p).squeeze(0).cpu().numpy().astype(np.float32)
    n = int(round(sf.info(p).duration * vc.sr))
    w = np.pad(w, (0, max(0, n - len(w))))[:n]
    sf.write(os.path.join(out, os.path.basename(p)), w, vc.sr)
    print("vc", os.path.basename(p), f"{len(w) / vc.sr:.2f}s", flush=True)
