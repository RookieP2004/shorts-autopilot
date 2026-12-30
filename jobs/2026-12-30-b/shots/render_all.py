"""Render 2026-12-30-b's shots to the voice (method step 5.3).
  python render_all.py stills s00 [s01 ...]      key stills (0.2, 0.5, 0.85 of each shot) -> ../out/stills/
  python render_all.py sheet                     storyboard sheet: one still per shot at its key moment -> ../storyboard.jpg
  python render_all.py render [s00 ...]          every (or the named) shot -> ../assets/shot_sNN.mp4, frames = timing.json + 0.5 s
"""
import os
import sys
import time

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import FPS, JOB, TIMING, Writer, scene_frames, font   # noqa: E402

MODS = {}


def worlds():
    if not MODS:
        import importlib
        for name in ("shadow", "deep"):
            try:
                m = importlib.import_module(name)
            except ModuleNotFoundError as e:
                if e.name != name:
                    raise
                continue
            for k in m.SHOTS:
                MODS[k] = m
    return MODS


def dur_of(shot):
    m = worlds()[shot]
    return scene_frames(m.SHOTS[shot]) / FPS


def still(shot, k):
    d = dur_of(shot)
    return np.clip(worlds()[shot].frame(shot, k * d, d), 0, 255).astype(np.uint8)


def main():
    cmd, names = sys.argv[1], sys.argv[2:]
    allshots = sorted(worlds())
    names = names or allshots
    if cmd == "stills":
        os.makedirs(os.path.join(JOB, "out", "stills"), exist_ok=True)
        for s in names:
            ims = [Image.fromarray(still(s, k)).resize((360, 640)) for k in (0.05, 0.5, 0.95)]
            sheet = Image.new("RGB", (1080, 640))
            for j, im in enumerate(ims):
                sheet.paste(im, (j * 360, 0))
            p = os.path.join(JOB, "out", "stills", f"{s}.jpg")
            sheet.save(p, quality=88)
            print(p)
    elif cmd == "sheet":
        cols, tw, th = 6, 300, 533
        rows = (len(allshots) + cols - 1) // cols
        sheet = Image.new("RGB", (cols * tw, rows * (th + 40)), (24, 24, 28))
        d = ImageDraw.Draw(sheet)
        f = font("Oswald.ttf", 24)
        for j, s in enumerate(allshots):
            im = Image.fromarray(still(s, 0.6)).resize((tw, th))
            x, y = (j % cols) * tw, (j // cols) * (th + 40)
            sheet.paste(im, (x, y))
            sc = worlds()[s].SHOTS[s]
            d.text((x + 8, y + th + 6), f"{s} | {worlds()[s].__name__} | {TIMING['scenes'][sc]['say'][:22]}", font=f,
                   fill=(230, 230, 230))
        p = os.path.join(JOB, "storyboard.jpg")
        sheet.save(p, quality=85)
        print(p)
    elif cmd == "render":
        for s in names:
            t0 = time.time()
            n = scene_frames(worlds()[s].SHOTS[s])
            d = n / FPS
            w = Writer(os.path.join(JOB, "assets", f"shot_{s}.mp4"))
            for f in range(n):
                w.add(worlds()[s].frame(s, f / FPS, d))
            w.close()
            print(f"{s}: {n} frames in {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
