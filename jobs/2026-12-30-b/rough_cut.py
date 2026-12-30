"""Method 6.2 checkpoint 2: the rough cut = every shot cut to its scene length in timing.json, with the dry voice
(no music, no effects), at 540x960 -> rough_cut.mp4 in the job folder, plus a contact sheet every 1 s.
Usage: python jobs/2026-12-30-b/rough_cut.py"""
import json, os, subprocess
import numpy as np, soundfile as sf
J = "jobs/2026-12-30-b/"
T = json.load(open(J + "timing.json"))
sr = 24000
tot = T["total"]
voice = np.zeros(int(tot * sr) + sr, np.float32)
lst = []
for r in T["scenes"]:
    i = r["scene"]
    w = J + f"out/voice/s{i:02d}.wav"
    if os.path.exists(w) and r["say"]:
        x, xsr = sf.read(w, dtype="float32")
        a = int((r["start"] + r["lead"]) * sr)
        voice[a:a + len(x)] += x[:len(voice) - a]
    lst.append(f"file '{os.path.abspath(J + f'assets/shot_s{i:02d}.mp4')}'\noutpoint {r['dur']:.3f}")
open("/tmp/claude-0/rc_list.txt", "w").write("\n".join(lst))
sf.write("/tmp/claude-0/rc_voice.wav", voice, sr)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", "/tmp/claude-0/rc_list.txt",
                "-i", "/tmp/claude-0/rc_voice.wav", "-vf", "scale=540:960", "-c:v", "libx264", "-crf", "30", "-preset",
                "veryfast", "-c:a", "aac", "-b:a", "64k", "-shortest", J + "rough_cut.mp4"], check=True)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", J + "rough_cut.mp4", "-vf", "fps=1,scale=180:320,tile=10x6",
                "-frames:v", "1", J + "rough_cut_sheet.jpg"], check=True)
print(J + "rough_cut.mp4", J + "rough_cut_sheet.jpg")
