"""Visual check of a rendered Short, done by eye before it is posted (owner, 2026-12-09: "your graphics are mismatching,
merging into each other and overlapping ... look back at your old work").

`python -m autopilot qa jobs/<id>/job.json <video.mp4>` writes contact sheets (a frame every 0.5 s, time-stamped) to
jobs/<id>/out/qa/ and, if it is missing, a checklist jobs/<id>/qa.json. The run opens every sheet and the reference
sheet (channel/reference/november_bar.jpg) with Read, answers every question in qa.json honestly, lists each problem with
its time, fixes the job, re-renders and checks again. Only when every answer is "no" (and "matches_reference" is "yes")
does it set "pass": true. `python -m autopilot zapier` refuses to give upload fields until qa.json passes.
"""
import json
import os
import subprocess

from PIL import Image, ImageDraw, ImageFont

QUESTIONS = {
    "text_overlaps_text": "Does any text, number chip, tag, stamp or card touch or overlap another one at any moment?",
    "text_cut_off": "Is any text or graphic cut off by the frame edge (including words on a board, sign or screen in the set), or running past its own card or panel?",
    "covers_ved": "Does any text or graphic cover Ved's face/body, or does Ved (or a townsperson) stand in front of words the viewer must read, including words on a board, sign or screen in the set?",
    "props_clip": "Does any prop, plate edge or object pass through Ved, a townsperson or another object?",
    "merged_graphics": "Do two graphics blend into each other (same colours, stacked panels, half-faded leftovers from the "
                       "previous shot)?",
    "ui_zone": "Does anything that matters sit below y 0.78 or right of x 0.86 (YouTube's buttons cover it)?",
    "blocky_or_cheap": "Does any shot look like plain boxes, bald mannequins or an empty grey room instead of a dressed "
                       "Blender set with townspeople?",
    "graphics_red": "Run `python -m autopilot graphcheck jobs/<id>/job.json <video>` and open out/graphcheck.jpg: is any "
                    "check still red, or does any shot miss its style's light, texture or hot words (the eye lines)?",
    "matches_reference": "Side by side with channel/reference/november_bar.jpg, is every shot at least that polished "
                         "(dressed set, soft light, depth, clean cards)? Answer yes or no.",
}
REFERENCE = "channel/reference/november_bar.jpg"
SOFT_MAX = 100      # sharpest-tiles Laplacian variance below this = the whole frame is out of focus (review 2026-12-27)


def soft_runs(video, step=0.5, min_frames=2):
    """Stretches where the WHOLE frame is blurred on >= min_frames consecutive samples (lesson 2026-12-20: a blur that
    lasts a second is not a transition). Measured on the sharpest 20% of tiles outside the caption band, so a sharp
    subject on a soft background (depth of field) still counts as sharp. Returns [[start, end], ...] in seconds."""
    import cv2
    import numpy as np
    cap = cv2.VideoCapture(video)
    vals, k = [], 0
    while True:
        cap.set(cv2.CAP_PROP_POS_MSEC, k * step * 1000)
        ok, f = cap.read()
        if not ok:
            break
        g = cv2.cvtColor(cv2.resize(f, (540, 960)), cv2.COLOR_BGR2GRAY)
        tiles = sorted(cv2.Laplacian(g[y:y + 120, x:x + 90], cv2.CV_32F).var()
                       for y in range(0, 960, 120) if not 600 <= y <= 760 for x in range(0, 540, 90))
        vals.append(float(np.mean(tiles[-max(1, len(tiles) // 5):])))
        k += 1
    runs, start = [], None
    for i, v in enumerate(vals + [1e9]):
        if v < SOFT_MAX and start is None:
            start = i
        elif v >= SOFT_MAX and start is not None:
            if i - start >= min_frames:
                runs.append([round(start * step, 1), round((i - 1) * step, 1)])
            start = None
    return runs


def sheets(video, out_dir, step=0.5, cols=4, rows=4, w=270):
    os.makedirs(out_dir, exist_ok=True)
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", video],
                               capture_output=True, text=True).stdout.strip() or 0)
    h = int(w * 16 / 9)
    times = [round(i * step, 2) for i in range(int(dur / step) + 1)]
    per = cols * rows
    try:
        font = ImageFont.truetype("fonts/Manrope-Variable.ttf", 18)
    except OSError:
        font = ImageFont.load_default()
    paths = []
    for k in range(0, len(times), per):
        sheet = Image.new("RGB", (cols * w, rows * (h + 22)), (18, 18, 22))
        d = ImageDraw.Draw(sheet)
        for n, t in enumerate(times[k:k + per]):
            f = os.path.join(out_dir, "_f.png")
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", str(t), "-i", video, "-frames:v", "1",
                            "-vf", f"scale={w}:{h}", f], check=True)
            x, y = (n % cols) * w, (n // cols) * (h + 22)
            sheet.paste(Image.open(f).convert("RGB"), (x, y + 22))
            d.text((x + 6, y + 2), f"{t:.1f}s", fill=(255, 210, 90), font=font)
        p = os.path.join(out_dir, f"sheet_{len(paths) + 1}.jpg")
        sheet.save(p, quality=88)
        paths.append(p)
    return paths


def template(job_id):
    return {"id": job_id, "pass": False, "how": "Read every sheet in jobs/<id>/out/qa/ and the reference sheet; answer each"
            " question 'yes' or 'no'; list every problem with its time in 'problems'; fix, re-render, re-run qa.",
            "answers": {k: None for k in QUESTIONS}, "questions": QUESTIONS, "problems": []}


def passed(job_path):
    """(ok, reason) for the job's qa.json."""
    p = os.path.join(os.path.dirname(job_path), "qa.json")
    try:
        q = json.load(open(p))
    except (OSError, ValueError):
        return False, f"no {p}: run `python -m autopilot qa {job_path} <video>` and check the sheets by eye"
    a = q.get("answers", {})
    bad = [k for k in QUESTIONS if k != "matches_reference" and str(a.get(k, "")).lower() != "no"]
    if str(a.get("matches_reference", "")).lower() != "yes":
        bad.append("matches_reference")
    if q.get("soft_runs"):
        bad.append("whole frame blurred at " + ", ".join(f"{a}-{b} s" for a, b in q["soft_runs"]))
    if bad or q.get("problems") or not q.get("pass"):
        return False, "qa.json not passed: " + ", ".join(bad or ["problems listed" if q.get("problems") else "pass is false"])
    return True, "qa passed"


def main(job_path, video):
    job = json.load(open(job_path))
    jid = job.get("id") or os.path.basename(os.path.dirname(job_path))
    out = os.path.join(os.path.dirname(job_path), "out", "qa")
    ps = sheets(video, out)
    qp = os.path.join(os.path.dirname(job_path), "qa.json")
    if os.path.exists(qp):              # a new render must be looked at again
        q = json.load(open(qp))
        q["pass"] = False
        q["answers"] = {k: None for k in QUESTIONS}
    else:
        q = template(jid)
    q["soft_runs"] = soft_runs(video)
    json.dump(q, open(qp, "w"), indent=1)
    if q["soft_runs"]:
        print("SOFT: whole frame out of focus for 1 s or more at " + ", ".join(f"{a}-{b} s" for a, b in q["soft_runs"])
              + " (fix: keep a sharp subject or shorten the blur; qa cannot pass while this is listed)")
    print("QA sheets (open each with Read):\n  " + "\n  ".join(ps) + f"\nreference: {REFERENCE}\nchecklist: {qp}")
    return 0
