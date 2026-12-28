"""Turn a job.json into a finished vertical Short (final.mp4)."""
import json
import multiprocessing as mp
import os
import re
import shutil
import subprocess
import sys
import wave

import numpy as np

from . import audio
from .scene import render_frame
from .spec import ROOT, deep_merge, job_style, load_characters, load_style, validate_job, load_json, BEATS, scene_beats


class Ctx:
    def __init__(self, job, style, chars, root=ROOT):
        self.job, self.style, self.chars, self.root = job, style, chars, root
        c = style["canvas"]
        self.W, self.H, self.fps = c["w"], c["h"], c["fps"]
        self.default_speaker = job.get("speaker") or style.get("default_speaker") or (
            next(iter(chars)) if chars else None)
        self.vo, self.env, self.captions, self.vis = [], [], [], []
        self.dur, self.start, self.frames = [], [], []
        self.beats = []
        self.total = 1.0
        self.shots_dir = None

    def envelope(self, i, t):
        e = self.env[i]
        k = int((t - self.lead_of(i)) * self.fps)
        return float(e[k]) if 0 <= k < len(e) else 0.0

    def viseme(self, i, t):
        v = self.vis[i]
        k = int((t - self.lead_of(i)) * self.fps)
        return v[k] if 0 <= k < len(v) else None

    def lead_of(self, i):
        s = self.job["scenes"][i]                     # "jcut": the voice starts this many seconds before the picture
        return s.get("lead", self.style["scene_lead"]) - s.get("jcut", 0.0)


def render_assets(ctx, log=print):
    """Run the job's `assets_script` (Blender stills: sets and prop cut-outs) into jobs/<id>/assets/ (cached)."""
    sp = ctx.job.get("assets_script")
    if not sp or not ctx.shots_dir:
        return
    script = sp if os.path.isabs(sp) else os.path.join(ctx.root, sp)
    out = os.path.join(os.path.dirname(ctx.shots_dir), "..", "assets")
    out = os.path.normpath(out)
    log(f"  3D assets: {os.path.basename(script)}")
    r = subprocess.run([sys.executable, "-m", "autopilot.blendrun", "--assets", script, out], cwd=ctx.root,
                       capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"assets script failed ({script}):\n" + r.stdout[-1500:] + r.stderr[-3000:])
    log("   " + (r.stdout.strip().splitlines() or [""])[-1])


def render_shots(ctx, log=print):
    """Render every `blender` layer (cached per script + duration) before frames are drawn."""
    render_assets(ctx, log)
    if not ctx.shots_dir:
        return
    for i, s in enumerate(ctx.job["scenes"]):
        for j, L in enumerate(s.get("layers", [])):
            if L.get("type") == "video":                  # a clip (e.g. a Cutaway 3D cutaway) decoded to frames at the layer's size
                src = L["path"] if os.path.isabs(L["path"]) else os.path.join(ctx.root, L["path"])
                fps = L.get("fps", ctx.fps)
                w = int(round(ctx.W * L.get("w", 1.0) / 2)) * 2
                h = int(round(ctx.H * L.get("h", 1.0) / 2)) * 2
                out = os.path.join(ctx.shots_dir, f"v{i:02d}_l{j:02d}")
                key = f"{src}|{os.path.getmtime(src)}|{w}x{h}|{fps}|{L.get('from', 0)}|{L.get('speed', 1)}|mi"
                done = os.path.join(out, ".done")
                if not (os.path.exists(done) and open(done).read() == key):
                    shutil.rmtree(out, ignore_errors=True)
                    os.makedirs(out, exist_ok=True)
                    sp = float(L.get("speed", 1.0))
                    try:                                  # the clip's own rate after the speed change
                        rr = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries",
                                             "stream=r_frame_rate", "-of", "csv=p=0", src], capture_output=True, text=True).stdout.strip()
                        a_, b_ = (rr.split("/") + ["1"])[:2]
                        eff = float(a_) / float(b_) * sp
                    except Exception:
                        eff = fps
                    rate = (f"minterpolate=fps={fps}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1" if eff < fps - 0.5
                            else f"fps={fps}")
                    vf = f"setpts=PTS/{sp},{rate},scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h}"
                    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", str(L.get("from", 0)), "-i", src, "-vf", vf,
                                    os.path.join(out, "f_%05d.png")], check=True)
                    open(done, "w").write(key)
                log(f"  video scene {i} layer {j}: {os.path.basename(src)} {w}x{h}")
                L["_frames_dir"], L["_fps"] = out, fps
                cf = src + ".cues.json"
                L["_cues"] = json.load(open(cf)).get("cues", []) if os.path.exists(cf) else []
                continue
            if L.get("type") == "look":                   # Reelsmith look (autopilot/looks.py, reelsmith/looks/<id>)
                from . import looks
                dur = L.get("dur", ctx.dur[i] - L.get("at", 0.0))
                fps = L.get("fps", ctx.fps)
                res = L.get("res", 1.0)
                w = int(round(ctx.W * L.get("w", 1.0) * res / 2)) * 2
                h = int(round(ctx.H * L.get("h", 1.0) * res / 2)) * 2
                out = os.path.join(ctx.shots_dir, f"k{i:02d}_l{j:02d}")
                log(f"  look scene {i} layer {j}: {L['look']} {w}x{h} {dur:.1f}s")
                looks.render_clip(L["look"], L.get("props", {}), out, w, h, fps, dur, log)
                L["_frames_dir"], L["_fps"] = smooth_to(ctx, out, fps, log)
                continue
            if L.get("type") == "motion":                 # Remotion / GSAP / three.js clip (autopilot/remotion.py)
                from . import remotion
                dur = L.get("dur", ctx.dur[i] - L.get("at", 0.0))
                fps = L.get("fps", ctx.fps)
                res = L.get("res", 1.0)
                w = int(round(ctx.W * L.get("w", 1.0) * res / 2)) * 2
                h = int(round(ctx.H * L.get("h", 1.0) * res / 2)) * 2
                out = os.path.join(ctx.shots_dir, f"m{i:02d}_l{j:02d}")
                log(f"  motion clip scene {i} layer {j}: {L['comp']} {w}x{h} {dur:.1f}s")
                remotion.render_clip(L["comp"], L.get("props", {}), out, w, h, fps, dur, log)
                L["_frames_dir"], L["_fps"] = smooth_to(ctx, out, fps, log)
                continue
            if L.get("type") != "blender":
                continue
            dur = L.get("dur", ctx.dur[i] - L.get("at", 0.0))
            fps = L.get("fps", ctx.fps)
            res = L.get("res", 0.85)                        # was 0.5: half-size 3D looked soft once the camera moved (2026-11-30)
            w = int(round(ctx.W * L.get("w", 1.0) * res / 2)) * 2
            h = int(round(ctx.H * L.get("h", 1.0) * res / 2)) * 2
            out = os.path.join(ctx.shots_dir, f"s{i:02d}_l{j:02d}")
            L["_frames_dir"], L["_fps"] = out, fps
            script = L["script"] if os.path.isabs(L["script"]) else os.path.join(ctx.root, L["script"])
            cmd = [sys.executable, "-m", "autopilot.blendrun", script, out, f"{dur:.3f}", str(fps), str(w), str(h),
                   str(L.get("samples", 24))]
            log(f"  3D shot scene {i} layer {j}: {os.path.basename(script)} {w}x{h} {dur:.1f}s")
            r = subprocess.run(cmd, cwd=ctx.root, capture_output=True, text=True)
            if r.returncode != 0:
                raise RuntimeError(f"blender shot failed ({script}):\n" + r.stdout[-1500:] + r.stderr[-3000:])
            log("   " + (r.stdout.strip().splitlines() or [""])[-1])
            L["_frames_dir"], L["_fps"] = smooth_to(ctx, out, fps, log)


def smooth_to(ctx, out, src_fps, log=print):
    """Frames rendered slower than the video (3D shots at 15 fps, slowed clips) are filled in with motion-interpolated
    in-between frames, so nothing is held twice (owner 2026-11-30: 'why is mine so laggy'). Returns (dir, fps)."""
    if src_fps >= ctx.fps - 0.01:
        return out, src_fps
    sm = out + f"_s{ctx.fps}"
    done = os.path.join(sm, ".done")
    files = sorted(f for f in os.listdir(out) if f.endswith(".png")) if os.path.isdir(out) else []
    if not files:
        return out, src_fps
    key = f"{len(files)}|{os.path.getmtime(os.path.join(out, files[-1]))}|{src_fps}"
    if not (os.path.exists(done) and open(done).read() == key):
        shutil.rmtree(sm, ignore_errors=True)
        os.makedirs(sm, exist_ok=True)
        pat = os.path.join(out, files[0][:files[0].rfind("_") + 1] + "%05d.png") if "_" in files[0] else None
        lst = os.path.join(sm, "list.txt")
        with open(lst, "w") as f:
            for x in files:
                f.write(f"file '{os.path.join(out, x)}'\nduration {1 / src_fps:.6f}\n")
        vf = f"minterpolate=fps={ctx.fps}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1"
        r = subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-r", str(src_fps), "-i", lst,
                            "-vf", vf, "-pix_fmt", "rgba", os.path.join(sm, "f_%05d.png")], capture_output=True, text=True)
        if r.returncode != 0 or not any(f.endswith(".png") for f in os.listdir(sm)):
            log("   smooth: interpolation failed, keeping the original frames: " + r.stderr[-300:])
            return out, src_fps
        open(done, "w").write(key)
    log(f"   smooth: {src_fps:g} -> {ctx.fps} fps (motion-interpolated)")
    return sm, ctx.fps


def voice_for(ctx, scene):
    v = dict(ctx.style["voice"])
    sp = scene.get("speaker", ctx.default_speaker)
    if sp and sp in ctx.chars:
        v.update(ctx.chars[sp]["meta"].get("voice", {}))
    v.update(ctx.job.get("voice", {}))
    v.update(scene.get("voice", {}))
    return v


def caption_chunks(text, t0, t1, per_chunk, layout=None, phrases=None):
    text = re.sub(r"\[(?:pause \d*\.?\d+|/?slow|/?fast|up|down)\]", " ", text)
    words = text.replace("*", "").split()
    if not words:
        return []
    weights = []
    for w in words:
        wt = len(re.sub(r"[^\w]", "", w)) + 2
        if re.search(r"[,.;:!?]$", w):
            wt += 3
        weights.append(wt)
    tot = sum(weights)
    times, acc = [], t0
    if layout and phrases and sum(p["n_words"] for p in phrases) == len(words):
        k = 0                                          # the pace map knows where each phrase really sits
        for p, L in zip(phrases, layout):
            ws = weights[k:k + p["n_words"]]
            a0, span = t0 + L["start"], L["end"] - L["start"]
            for wt in ws:
                times.append(a0)
                a0 += span * wt / sum(ws)
            k += p["n_words"]
    else:
        for wt in weights:
            times.append(acc)
            acc += (t1 - t0) * wt / tot
    chunks, cur = [], []
    for i, w in enumerate(words):
        cur.append(i)
        if len(cur) >= per_chunk or re.search(r"[,.;:!?]$", w) or i == len(words) - 1:
            chunks.append(cur)
            cur = []
    out = []
    for k, idxs in enumerate(chunks):
        s = times[idxs[0]]
        e = times[chunks[k + 1][0]] if k + 1 < len(chunks) else t1 + 0.25
        out.append((s, e, [words[i] for i in idxs], [times[i] for i in idxs]))
    return out


def _speak_all(ctx, log=print):
    """Every spoken line of the video, voiced with the pace map (autopilot/pace.py) unless voice.pace is false.
    Lines that share a voice are made together (one model load for Chatterbox)."""
    from . import pace
    scenes = ctx.job["scenes"]
    said = [i for i, s in enumerate(scenes) if s.get("say")]
    out, groups = {}, {}
    for i in list(said):
        vf = scenes[i].get("voice_file")                 # a recorded / directed line: used as it is, no TTS, no pace map
        if vf:
            import soundfile as sf
            y, ysr = sf.read(vf if os.path.isabs(vf) else os.path.join(ctx.root, vf), dtype="float32")
            y = y.mean(1) if y.ndim == 2 else y
            out[i] = (audio.resample(y, ysr, audio.SR) if ysr != audio.SR else y, {})
            said.remove(i)
    for i in said:
        v = voice_for(ctx, scenes[i])
        groups.setdefault(json.dumps(v, sort_keys=True), (v, []))[1].append(i)
    for v, idx in groups.values():
        if v.get("pace", True) is False:
            for i in idx:
                out[i] = (audio.narrator(scenes[i]["say"], v.get("voice"), v.get("speed", 1.0), v.get("lang", "en-us"),
                                         v.get("pitch", 0.0), v.get("warmth", 0.0)), {})
            continue
        items = [{"text": scenes[i]["say"], "role": scenes[i].get("role"),
                  "energy": scenes[i].get("energy", 0.7 if i == said[0] else 0.5),
                  "first": i == said[0], "last": i == said[-1]} for i in idx]
        for i, r in zip(idx, pace.speak_lines(items, v, log)):
            out[i] = r
    return out


def prepare(ctx, log=print):
    st = ctx.style
    per = st["captions"].get("words_per_chunk", 3)
    t = 0.0
    spoken = _speak_all(ctx, log)
    ctx.pace_info = {}
    for i, s in enumerate(ctx.job["scenes"]):
        lead = ctx.lead_of(i)
        if s.get("say"):
            v = voice_for(ctx, s)
            x, info = spoken[i]
            ctx.pace_info[i] = info
            log(f"  scene {i}: voice {v.get('voice')} {len(x)/audio.SR:.2f}s"
                + (f", pace map {len(info.get('phrases', []))} phrases" if info.get("layout") else ""))
        else:
            x = np.zeros(0, dtype=np.float32)
        speech = len(x) / audio.SR
        dur = max(s.get("dur", 0), s.get("min_dur", 1.2), lead + speech + s.get("pad", st["scene_pad"]))
        bl = []
        for b in scene_beats(s):                      # comedy beats: resolve time, stretch the scene to fit
            d = {**BEATS[b["kind"]], **b}
            at = d.get("at", "after_say")
            d["at"] = lead + speech + 0.15 if at == "after_say" else float(at)
            bl.append(d)
        dur = max([dur] + [b["at"] + b["dur"] + 0.3 for b in bl])
        ctx.beats.append(bl)
        frames = int(round(dur * ctx.fps))
        dur = frames / ctx.fps
        ctx.vo.append(x)
        env = audio.envelope(x, ctx.fps) if len(x) else np.zeros(0)
        ctx.env.append(env)
        ctx.vis.append(audio.visemes(env, audio.brightness(x, ctx.fps)) if len(x) else [])
        pi = ctx.pace_info.get(i, {})
        same = "caption" not in s or s["caption"] == s.get("say")
        ctx.captions.append(caption_chunks(s.get("caption", s.get("say", "")), lead, lead + speech, per,
                                           pi.get("layout") if same else None, pi.get("phrases") if same else None)
                            if s.get("say") else [])
        ctx.dur.append(dur)
        ctx.frames.append(frames)
        ctx.start.append(t)
        t += dur
    ctx.total = t
    render_shots(ctx, log)
    return t


_CTX = None


def _render_scene(args):
    i, out_dir = args
    ctx = _CTX
    W, H, fps = ctx.W, ctx.H, ctx.fps
    final = os.path.join(out_dir, f"scene_{i:03d}.mp4")
    tmp = os.path.join(out_dir, f"scene_{i:03d}.part.mp4")
    if os.environ.get("RENDER_RESUME") and os.path.exists(final):   # pick up after an interrupted render
        return final
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{W}x{H}", "-r", str(fps), "-i", "-", "-c:v", "libx264", "-preset", "veryfast",
           "-crf", "18", "-pix_fmt", "yuv420p", "-r", str(fps), tmp]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in range(ctx.frames[i]):
        img = render_frame(ctx, i, f / fps)
        p.stdin.write(img.convert("RGB").tobytes())
    p.stdin.close()
    if p.wait() != 0:
        raise RuntimeError(f"ffmpeg failed on scene {i}")
    os.replace(tmp, final)
    return final


def write_wav(path, x):
    x = np.clip(x, -1, 1)
    if x.ndim == 1:
        x = np.stack([x, x], axis=1)
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(audio.SR)
        w.writeframes((x * 32767).astype("<i2").tobytes())


def auto_sfx(L, scene_dur):
    """Default sounds for layers that did not name one (Real SFX: a moment on screen gets a real sound on its frame).
    Returns [(seconds after the layer's `at`, name, gain)]. "sfx": "none" on a layer silences it."""
    t = L.get("type")
    out = []
    if t == "stamp":
        out.append((0.14, "stamp", 1.0))
    elif t == "optcard":
        out.append((0.05, "pop", 0.6))
        if L.get("verdict"):
            out.append((L.get("verdict_at", 0) - L.get("at", 0) + 0.05, "error" if L["verdict"] == "cross" else "success", 0.8))
    elif t == "tracker":
        out += [(d - L.get("at", 0), "tick", 0.7) for d in L.get("done", [])]
    elif t == "tiles":
        out += [(pt, "tick", 0.6) for pt, _ in L.get("progress", [])]
    elif t == "hud":
        out.append((0.05, "pop", 0.5))
        out += [(st_ - 0.0, "tick", 0.5) for st_, _ in L.get("steps", [])[1:]]
    elif t in ("bignum", "tipnum"):
        out.append((0.05, "hit", 0.7))
    elif t in ("dateline", "dottext"):
        out.append((0.02, "type", 0.45))
    elif t == "phone":
        out.append((0.0, "swoosh_soft", 0.6))
        sc = L.get("screen") or {}
        for el in sc.get("msgs", []) + sc.get("notes", []) + sc.get("rows", []):
            if "at" in el:
                out.append((el["at"], "notify", 0.55))
    elif t == "burst":
        out.append((0.0, "cash", 0.9))
    elif t == "motion":
        comp = L.get("comp")
        if comp == "NumberSlam":
            out.append((0.15 + (L.get("props") or {}).get("roll", 0.9), "hit", 1.0))
        elif comp == "KineticTitle":
            out.append((0.1, "hit" if (L.get("props") or {}).get("style") == "slam" else "whoosh", 0.8))
        elif comp == "Stack3D":
            out += [(0.25 + k * 0.35, "thud", 0.45) for k in range(4)]
        elif comp == "FlowDiagram":
            n = len((L.get("props") or {}).get("nodes", []))
            st_ = (L.get("props") or {}).get("step", 0.45)
            out += [(0.1 + k * st_, "pop", 0.55) for k in range(n)]
    elif t == "chapter":
        out.append((0.0, "swoosh_soft", 0.8))
    return [(max(0.0, o), n_, g) for o, n_, g in out if o < scene_dur]


def audio_names():
    from .spec import SFX
    return SFX


def auto_sting(L):
    """The score answers the picture's biggest moments with an orchestral hit (real instruments only).
    Returns (seconds after the layer's `at`, kind) or None. "sting": "none" turns it off; "sting": kind forces one."""
    if "sting" in L:
        return None if L["sting"] == "none" else (L.get("sting_at", 0.0), L["sting"])
    t, comp = L.get("type"), L.get("comp")
    p = L.get("props") or {}
    if t == "motion" and comp == "NumberSlam":
        return (0.15 + p.get("roll", 0.9), "slam")
    if t == "motion" and comp == "KineticTitle" and p.get("style") == "slam":
        return (0.1, "slam")
    if t == "chapter":
        return (0.0, "chapter")
    if t == "stamp":
        return (0.14, "turn")
    return None


def mix(ctx):
    st = ctx.style
    n = int(round(ctx.total * audio.SR))
    vo = np.zeros(n, dtype=np.float32)
    fx = np.zeros(n, dtype=np.float32)
    bed_dur = {}                                         # (time, name) -> seconds a bed plays before fading out
    pattern = set()                                      # (time, name) of cues that belong to one rhythm
    cues = []                                            # every sound effect: (time, name, gain), checked by autopilot.ears
    stings = []                                          # orchestral hits on the biggest moments: (time, kind)
    for i, s in enumerate(ctx.job["scenes"]):
        audio.add(vo, ctx.vo[i], ctx.start[i] + ctx.lead_of(i))
        name = s.get("sfx")
        if name is None and i > 0:
            tr = s.get("transition", st["transition"]["type"])
            name = "whoosh" if tr in ("slide_left", "slide_up", "zoom", "push", "whip") else None
        if name and name != "none":
            cues.append((ctx.start[i] + s.get("sfx_at", 0), name, 1.0))
        for b in ctx.beats[i]:
            if b.get("sfx", "none") != "none":
                cues.append((ctx.start[i] + b["at"], b["sfx"], b.get("sfx_gain", 1.0)))
        for L in s.get("layers", []):
            sg = auto_sting(L)
            if sg and sg[0] < ctx.dur[i]:
                stings.append((ctx.start[i] + L.get("at", 0) + sg[0], sg[1]))
            if L.get("sfx") and L["sfx"] != "none":
                cues.append((ctx.start[i] + L.get("at", 0), L["sfx"], L.get("sfx_gain", 1.0)))
            elif L.get("type") == "video" and "sfx" not in L and L.get("_cues"):          # a clip's sidecar cues (Cutaway)
                sp = float(L.get("speed", 1.0))
                for c in L["_cues"]:
                    tt = (c["t"] - L.get("from", 0)) / sp
                    if 0 <= tt < ctx.dur[i] - L.get("at", 0) and c.get("sfx") in audio_names():
                        t0 = ctx.start[i] + L.get("at", 0) + tt
                        cues.append((t0, c["sfx"], c.get("gain", 1.0)))
                        if c.get("dur"):                 # a bed that must stop with its shot
                            bed_dur[(round(t0, 3), c["sfx"])] = float(c["dur"])
                        if c.get("pattern"):             # one rhythm (telegraph key, pen marks): plays whole, counts once
                            pattern.add((round(t0, 3), c["sfx"]))
            elif L.get("type") == "look" and "sfx" not in L and L.get("_frames_dir"):   # a look brings its own cues
                from . import looks
                for c in looks.cues(L["_frames_dir"]):
                    if c.get("t", 0) < ctx.dur[i] - L.get("at", 0) and c.get("sfx") in audio_names():
                        cues.append((ctx.start[i] + L.get("at", 0) + c["t"], c["sfx"], c.get("gain", 1.0)))
            elif "sfx" not in L and st["sfx"].get("auto", True):       # every visible action brings its own sound
                for off, nm, g in auto_sfx(L, ctx.dur[i]):
                    cues.append((ctx.start[i] + L.get("at", 0) + off, nm, g))
    # real-sfx rules: no doubling (two effects inside 90 ms -> keep the first), a different take for every use
    cues.sort()
    kept = []
    for t, nm, g in cues:
        if kept and t - kept[-1][0] < 0.09 and nm not in audio.SFX_BEDS and kept[-1][1] not in audio.SFX_BEDS:
            continue
        kept.append((t, nm, g))
    # Dynamic, story-first mix (owner, permanent 2026-11-22): explaining is the main thing. One effect at a time (a new one
    # waits until the last has faded, unless it matters more, then the old tail is cut), at most 3 in any 2 s, and every
    # effect's level follows the moment: small ones nearly vanish under the voice, the story hits keep their punch and
    # play full in the pauses.
    env = np.abs(vo)
    k = int(0.06 * audio.SR)
    env = np.convolve(env, np.ones(k) / k, mode="same")
    speech = np.clip(env / (np.percentile(env[env > 1e-4], 70) if np.any(env > 1e-4) else 1), 0, 1)
    dyn = st["sfx"].get("dynamic", True)
    uses = {}
    items = []
    for t, nm, g in kept:
        k = uses.get(nm, 0)
        uses[nm] = k + 1
        x = audio.sfx(nm, k + int(t * 7)) * st["sfx"]["volume"] * g
        if nm in audio.SFX_BEDS:                         # beds breathe in and out instead of starting and stopping hard
            x = audio.bed_shape(x, bed_dur.get((round(t, 3), nm)))
        pk = audio.peak_time(x)                          # real-sfx rule: the PEAK lands on the frame, not the start
        if nm in audio.APEX_LATE:                        # whooshes: the apex lands just after the cut
            at = t - pk + 0.08
        elif nm in audio.PEAK_SYNC:
            at = t - pk
        else:
            at = t
        at = max(0.0, at)
        prio = audio.sfx_priority(nm)
        if dyn and not st.get("stereo_master", True):  # old mono path: level by moment (the stereo bus does this smoothly)
            j = min(len(speech) - 1, int((at + pk) * audio.SR))
            sp = float(speech[max(0, j - int(0.1 * audio.SR)):j + int(0.1 * audio.SR) + 1].max()) if len(speech) else 0.0
            x = x * 10 ** ({1: -10, 2: -6, 3: -2}.get(prio, -6) * sp / 20)
        pkv = np.abs(x).max() + 1e-9
        loud = np.where(np.abs(x) > pkv * 10 ** (-24 / 20))[0]
        s0 = at + (loud[0] / audio.SR if len(loud) else 0)
        e0 = at + (loud[-1] / audio.SR if len(loud) else len(x) / audio.SR)
        items.append({"t": t, "nm": nm, "x": x, "at": at, "pk": pk, "prio": prio, "s": s0, "e": e0,
                      "bed": nm in audio.SFX_BEDS or (round(t, 3), nm) in pattern})
    dropped = []
    if dyn:
        keep2 = []
        for it in items:
            if it["bed"]:                                # beds sit under everything, 6 dB down; pattern taps keep their level
                if it["nm"] in audio.SFX_BEDS:
                    it["x"] = it["x"] * 0.5
                keep2.append(it)
                continue
            last = next((o for o in reversed(keep2) if not o["bed"]), None)
            if last and it["s"] < last["e"]:
                if it["prio"] > last["prio"]:            # the bigger story moment wins; the earlier tail is cut
                    last["cut"] = it["s"]
                else:
                    dropped.append((round(it["t"], 2), it["nm"], "overlap"))
                    continue
            busy = [o for o in keep2 if not o["bed"] and it["t"] - o["t"] < 2.0]
            if len(busy) >= 3:
                weakest = min(busy + [it], key=lambda o: (o["prio"], -o["t"]))
                if weakest is it:
                    dropped.append((round(it["t"], 2), it["nm"], "busy"))
                    continue
                keep2.remove(weakest)
                dropped.append((round(weakest["t"], 2), weakest["nm"], "busy"))
            keep2.append(it)
        items = keep2
    placed = []
    for it in items:
        x = it["x"]
        if "cut" in it:                                  # 40 ms fade where the bigger moment starts
            c = int((it["cut"] - it["at"]) * audio.SR)
            f = int(0.04 * audio.SR)
            if 0 < c < len(x):
                x = x.copy()
                x[c:c + f] *= np.linspace(1, 0, len(x[c:c + f]))
                x[c + f:] = 0
        audio.add(fx, x, it["at"])
        it["x_final"] = x
        placed.append((it["t"], it["nm"], round(it["at"], 3), round(it["pk"], 3)))
    ctx.sfx_dropped = dropped
    ctx.sfx_pattern = pattern
    if st["sfx"].get("voice_safe", True) and not st.get("stereo_master", True):   # old mono path only
        fx = fx * (1 - (0.3 if dyn else 0.37) * speech)
    ctx.sfx_cues = placed
    ctx.fx_stem = fx
    ctx.vo_stem = vo
    m = st["music"]
    jm = ctx.job.get("music", {})
    m = {**m, **jm}
    out = vo + fx
    if m.get("enabled", True):
        cues = m.get("cues")
        if cues:                                         # documentary score: sections that follow the story
            cl = [dict(c, at=(ctx.start[c["scene"]] + c.get("offset", 0.0)) if "scene" in c else c.get("at", 0.0))
                  for c in cues]
            mus = audio.score(ctx.total, {**m, "_stereo": st.get("stereo_master", True)}, cl, ctx.start)[:n]
        else:
            mus = audio.music(ctx.total, {**m, "_stereo": st.get("stereo_master", True)})[:n]
        mus = np.pad(mus, ((0, n - len(mus)),) + ((0, 0),) * (mus.ndim - 1))
        if mus.ndim == 2 and not st.get("stereo_master", True):
            mus = mus.mean(axis=1)
        col = (lambda v: v[:, None]) if mus.ndim == 2 else (lambda v: v)
        ctx.stings = []
        from . import orchestra
        if (m.get("stingers", True) and m.get("instruments", "real") == "real" and orchestra.available()
                and os.environ.get("MUSIC_SOURCE") != "synth"):
            last = -9.0
            key = audio.NOTE.get(m.get("key", "D"), 2) + 60
            for t, kind in sorted(stings):
                if t - last < 2.5 or kind not in orchestra.STINGERS:     # a sting is rare, or it stops meaning anything
                    continue
                try:
                    x = orchestra.stinger(kind, key, audio.SR)
                except Exception as e:
                    log_ = getattr(ctx, "log", print)
                    log_(f"sting {kind}: {e}")
                    continue
                a = int(t * audio.SR)
                pk = int(np.argmax(np.abs(x[: int(0.3 * audio.SR)])))   # its attack lands on the frame
                a0 = max(0, a - pk)
                seg = x[: max(0, n - a0)] * m.get("sting_gain", 2.2)
                # the bed ducks under the sting for a moment so the hit reads as the music's own
                dk = np.ones(n, np.float32)
                e0, e1 = a0, min(n, a0 + int(1.2 * audio.SR))
                dk[e0:e1] = np.linspace(0.45, 1, e1 - e0)
                mus = mus * col(dk)
                mus[a0:a0 + len(seg)] += col(seg) if mus.ndim == 2 and seg.ndim == 1 else seg
                ctx.stings.append((round(t, 2), kind))
                last = t
        gain = np.ones(n, dtype=np.float32)            # beats with music "cut": a sudden, comic silence
        r = int(0.05 * audio.SR)
        for i, bl in enumerate(ctx.beats):
            for b in bl:
                if b.get("music") == "cut":
                    a = int((ctx.start[i] + b["at"]) * audio.SR)
                    e = int((ctx.start[i] + b["at"] + b["dur"]) * audio.SR)
                    a0, e1 = max(0, a - r), min(n, e + 4 * r)
                    gain[a0:a] = np.minimum(gain[a0:a], np.linspace(1, 0, a - a0))
                    gain[a:e] = 0
                    gain[e:e1] = np.minimum(gain[e:e1], np.linspace(0, 1, e1 - e))
        if st.get("stereo_master", True):
            ctx.music_bed = (mus * m.get("volume", 0.16)).astype(np.float32); ctx.music_gain = gain
        else:
            out = out + mus * gain * m.get("volume", 0.16) * audio.duck_curve(vo, m.get("duck", 0.4))
    if st.get("stereo_master", True):              # owner 2026-12-26: a real stereo master (autopilot/mixbus.py)
        from . import mixbus
        its = [dict(x=it.get("x_final", it["x"]), at=it["at"], nm=it["nm"], prio=it["prio"]) for it in items]
        mb = getattr(ctx, "music_bed", None)
        mg = getattr(ctx, "music_gain", np.ones(n, np.float32))
        light = (ctx.job.get("voice_chain") != "full"                                  # recorded voice: light chain
                 and all(s.get("voice_file") for s in ctx.job["scenes"] if s.get("say")))   # Kokoro-made files: full
        st_out, stems = mixbus.master(vo, its, mb, mg, lufs=st["loudness_lufs"], log=getattr(ctx, "log", print), light=light)
        ctx.fx_stem = stems["fx"].mean(axis=1)
        ctx.stems, ctx.mix_out = stems, st_out
        ctx.mastered = True
        return st_out
    return out


def render(job_path, out_dir, root=ROOT, workers=None, log=print):
    global _CTX
    job = load_json(job_path)
    style = job_style(job, root)   # channel style (+ long-form profile) + this job's one-off overrides
    chars = load_characters(root)
    errs = validate_job(job, style, chars, root)
    if errs:
        raise SystemExit("job invalid:\n  " + "\n  ".join(errs))
    os.makedirs(out_dir, exist_ok=True)
    ctx = Ctx(job, style, chars, root)
    ctx.shots_dir = os.path.join(os.path.dirname(os.path.abspath(job_path)), "out", "shots")
    log("voice + timing")
    total = prepare(ctx, log)
    log(f"total {total:.2f}s, {sum(ctx.frames)} frames")
    if total > style["max_duration"]:
        raise SystemExit(f"video is {total:.1f}s, over max_duration {style['max_duration']}s - cut lines")
    _CTX = ctx
    work = os.path.join(out_dir, "scenes")
    os.makedirs(work, exist_ok=True)
    n = len(job["scenes"])
    workers = workers or max(1, min(os.cpu_count() or 1, n))
    log(f"drawing {n} scenes on {workers} workers")
    with mp.get_context("fork").Pool(workers) as pool:
        files = pool.map(_render_scene, [(i, work) for i in range(n)])
    lst = os.path.join(work, "list.txt")
    with open(lst, "w") as f:
        for p in files:
            f.write(f"file '{os.path.abspath(p)}'\n")
    silent = os.path.join(work, "video.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst,
                    "-c", "copy", silent], check=True)
    log("mixing audio")
    wav = os.path.join(work, "mix.wav")
    write_wav(wav, mix(ctx))
    final = os.path.join(out_dir, "final.mp4")
    tmp = os.path.join(out_dir, "final.part.mp4")
    lufs = style["loudness_lufs"]
    cap_mb = style.get("target_mb")       # long videos: keep the file small enough for Zapier and GitHub
    vargs = ["-c:v", "copy"]
    abr = "192k"
    if cap_mb:
        abr = "160k"
        kbps = min(4500, int(cap_mb * 8000 * 0.94 / total) - 160)
        log(f"encoding for <= {cap_mb} MB: {kbps} kb/s video")
    for attempt in range(3):
        if cap_mb:
            vargs = ["-c:v", "libx264", "-preset", style.get("encode_preset", "veryfast"), "-tune", "animation",
                     "-b:v", f"{kbps}k", "-maxrate", f"{int(kbps * 1.6)}k", "-bufsize", f"{kbps * 3}k",
                     "-x264-params", "aq-mode=3:aq-strength=0.9", "-pix_fmt", "yuv420p", "-g", "60"]
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", silent, "-i", wav, "-map", "0:v", "-map", "1:a",
                        *vargs, "-af", ("anull" if getattr(ctx, "mastered", False) else f"loudnorm=I={lufs}:TP=-1.5:LRA=11"), "-ar", "48000",
                        "-c:a", "aac", "-b:a", abr, "-shortest", "-movflags", "+faststart", tmp], check=True)
        mb = os.path.getsize(tmp) / 1e6
        if not cap_mb or mb <= cap_mb:
            break
        kbps = int(kbps * cap_mb / mb * 0.92)
        log(f"{mb:.1f} MB is over {cap_mb} MB, re-encoding at {kbps} kb/s")
    os.replace(tmp, final)
    try:                                                 # CC BY instruments (grand piano) must be credited in the description
        from . import orchestra
        info_credits = orchestra.credits() if orchestra.available() else []
    except Exception:
        info_credits = []
    info = {"duration": round(total, 2), "frames": sum(ctx.frames), "scenes": n, "credits": info_credits,
            "scene_starts": [round(x, 3) for x in ctx.start],
            "size_mb": round(os.path.getsize(final) / 1e6, 1), "w": ctx.W, "h": ctx.H,
            "scene_starts": [round(s, 2) for s in ctx.start]}
    try:                                                 # measured, not heard: loudness, sync, clutter, balance
        from . import ears
        info["ears"] = {k: v for k, v in ears.check(ctx, final, out_dir, log).items() if k != "sync"}
    except Exception as e:                               # the ears never block a render
        log(f"ears: skipped ({e})")
    try:                                                 # the director's checks: hook, reading, pace, camera, silences
        from . import director
        d = director.check(ctx, final, out_dir, log)
        d["gate"] = director.gate(ctx, log, final)
        with open(os.path.join(out_dir, "director.json"), "w") as f:
            json.dump(d, f, indent=2, default=lambda o: o.item() if hasattr(o, "item") else str(o))
        info["director"] = {"score": d["score"], "of": d["of"]}
    except Exception as e:
        log(f"director: skipped ({e})")
    if style.get("voice_check", True) and not os.environ.get("NO_VOICE_CHECK"):
        try:                                             # every line transcribed back and compared with the script
            from . import voicecheck
            vr = voicecheck.check(ctx, out_dir, log)
            info["voice"] = {"clear": sum(r["ok"] for r in vr), "lines": len(vr)}
            if getattr(ctx, "stems", None) is not None:  # and once more through the finished mix
                vm = voicecheck.check_mix(ctx, ctx.mix_out, ctx.stems, out_dir, log)
                info["voice_mix"] = {"clear": sum(r["ok"] for r in vm), "lines": len(vm),
                                     "min_vbr_db": min((r["voice_over_background_db"] for r in vm), default=None)}
        except Exception as e:
            log(f"voice: skipped ({str(e)[:120]})")
    if getattr(ctx, "pace_info", None) and not os.environ.get("NO_PACE_CHECK"):
        try:                                             # did Ved's delivery follow the pace map? (measured, never blocking)
            from . import pace
            rows = [(np.asarray(ctx.vo[i], np.float32), inf, pace.plan_line(ctx.job["scenes"][i]["say"])[0])
                    for i, inf in ctx.pace_info.items() if inf.get("layout") and inf.get("engine") != "delivery"]
            if rows:
                pr = pace.analyze(rows)
                with open(os.path.join(out_dir, "pace.json"), "w") as f:
                    json.dump(pr, f, indent=1, default=float)
                log(pace.line(pr))
                info["pace"] = {k: pr[k] for k in ("pass", "rate_follow", "f0_range_st", "stress_lift_st", "ends_right",
                                                   "pause_err_s")}
        except Exception as e:
            log(f"pace: skipped ({str(e)[:120]})")
    with open(os.path.join(out_dir, "render.json"), "w") as f:
        json.dump(info, f, indent=2)
    log(f"done -> {final}")
    return final, info


def draw_guides(img, style):
    """Shade the areas YouTube's Shorts UI covers (title, buttons) so previews show them."""
    from PIL import Image, ImageDraw
    W, H = img.size
    sz = style.get("safe_zone", {})
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    red = (255, 0, 60, 70)
    d.rectangle([0, int(sz.get("bottom", 0.78) * H), W, H], fill=red)
    d.rectangle([int(sz.get("right", 0.86) * W), int(H * 0.45), W, int(sz.get("bottom", 0.78) * H)], fill=red)
    d.rectangle([0, 0, W, int(sz.get("top", 0.08) * H)], fill=(255, 0, 60, 35))
    out = img.copy()
    out.alpha_composite(ov)
    return out


def frames(job_path, out_dir, times=None, root=ROOT, log=print, guides=True):
    """Draw stills for review. times=None -> the busiest moment of every scene."""
    job = load_json(job_path)
    style = job_style(job, root)   # channel style (+ long-form profile) + this job's one-off overrides
    chars = load_characters(root)
    errs = validate_job(job, style, chars, root)
    if errs:
        raise SystemExit("job invalid:\n  " + "\n  ".join(errs))
    ctx = Ctx(job, style, chars, root)
    ctx.shots_dir = os.path.join(os.path.dirname(os.path.abspath(job_path)), "out", "shots")
    prepare(ctx, log=lambda *a: None)
    os.makedirs(out_dir, exist_ok=True)
    outs = []
    if times is None:
        picks = []
        for i, s in enumerate(job["scenes"]):
            last_in = max([L.get("at", 0) + L.get("enter_dur", 0.4) for L in s.get("layers", [])] + [0.5])
            picks.append((i, min(ctx.dur[i] - 0.05, last_in + 0.15)))
    else:
        picks = []
        for T in times:
            i = max(k for k in range(len(ctx.start)) if ctx.start[k] <= T)
            picks.append((i, T - ctx.start[i]))
    for i, t in picks:
        p = os.path.join(out_dir, f"frame_s{i:02d}_{ctx.start[i]+t:05.2f}s.jpg")
        img = render_frame(ctx, i, t)
        if guides:
            img = draw_guides(img, style)
        img.convert("RGB").save(p, quality=88)
        outs.append(p)
    log(f"total {ctx.total:.2f}s")
    return outs


def _still(job, style, root, layers, size=None):
    """Render a list of layers as one still (scene of 1 s, no captions), at time 0.9 s so every entrance has landed."""
    mini = {"id": job.get("id", "thumb"), "kind": job.get("kind"), "scenes": [{"dur": 1.0, "captions": False, "layers": layers}]}
    ctx = Ctx(mini, style, load_characters(root), root)
    prepare(ctx, log=lambda *a: None)
    return render_frame(ctx, 0, 0.9).convert("RGB")


def _cutout(job, style, root, layers):
    """Sharp foreground layers as RGBA: render over black and over white, alpha from the difference."""
    import numpy as np
    from PIL import Image
    W, H = style["canvas"]["w"], style["canvas"]["h"]
    tmp = os.path.join("/tmp", "thumb_solid")
    os.makedirs(tmp, exist_ok=True)
    out = []
    for name, col in (("k", (0, 0, 0)), ("w", (255, 255, 255))):
        path = os.path.join(tmp, f"{name}_{W}x{H}.png")
        if not os.path.exists(path):
            Image.new("RGB", (W, H), col).save(path)
        bg = {"type": "image", "path": path, "x": 0.5, "y": 0.5, "w": 1.0, "enter": "none"}
        out.append(np.asarray(_still(job, style, root, [bg] + layers)).astype(np.float32))
    k, w = out
    a = np.clip(1.0 - (w - k).mean(axis=2, keepdims=True) / 255.0, 0, 1)
    rgb = np.where(a > 0.004, k / np.maximum(a, 0.004), 0)
    return Image.fromarray(np.dstack([np.clip(rgb, 0, 255), a * 255]).astype("uint8"), "RGBA")


def thumbnail(job_path, out_path=None, root=ROOT, log=print):
    """YouTube thumbnail (JPEG, < 2 MB): 1280x720 for a long video, 1080x1920 for a Short. Bold explainer-channel style: the world blurred and
    colour-pushed behind, Ved (and the one key prop) sharp and big, a glow behind him, a short huge title.
      "thumbnail": {"title": "JUST *PAPER?*",                 # 1-3 words; *word* = accent colour
                    "bg": [layers...],                       # the world: a plate, townspeople, props (all blurred)
                    "fg": [layers...],                       # sharp: Ved with a strong face, the key prop
                    "blur": 14, "glow": "#f2b04a", "glow_x": 0.5, "glow_y": 0.55, "title_y": 0.14, "title_size": 190}
    Old form (no "fg"): a caption-free frame at "at" seconds with "text" on top."""
    from PIL import Image, ImageDraw, ImageEnhance, ImageFilter
    from . import sprites
    job = load_json(job_path)
    style = deep_merge(job_style(job, root), {"watermark": {"text": ""}, "progress_bar": {"enabled": False},
                                              "doc": {"enabled": False}})  # clean thumbnail (no grain: it breaks the cut-out)
    th = job.get("thumbnail") or {}
    W, H = style["canvas"]["w"], style["canvas"]["h"]
    if th.get("fg"):
        bg = _still(job, style, root, th.get("bg", []))
        bg = bg.filter(ImageFilter.GaussianBlur(th.get("blur", 14) * W / 1920))
        bg = ImageEnhance.Color(bg).enhance(th.get("bg_saturation", 1.35))
        bg = ImageEnhance.Brightness(bg).enhance(th.get("bg_brightness", 0.92))
        img = bg.convert("RGBA")
        # a soft colour glow behind the hero, and a dark vignette at the edges
        import numpy as np
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        gx, gy = th.get("glow_x", 0.5) * W, th.get("glow_y", 0.55) * H
        d = np.sqrt(((xx - gx) / (0.42 * W)) ** 2 + ((yy - gy) / (0.62 * H)) ** 2)
        glow = np.clip(1 - d, 0, 1) ** 1.6 * th.get("glow_strength", 0.75)
        gc = style["palette"].get(th.get("glow", "accent"), th.get("glow", "#f2b04a")).lstrip("#")
        col = np.array([int(gc[k:k + 2], 16) for k in (0, 2, 4)], np.float32)
        base = np.asarray(img.convert("RGB")).astype(np.float32)
        if th.get("tint"):                                  # colour-grade the world toward a two-colour gradient
            def rgb(c):
                c = style["palette"].get(c, c).lstrip("#")
                return np.array([int(c[k:k + 2], 16) for k in (0, 2, 4)], np.float32)
            c0, c1 = rgb(th["tint"][0]), rgb(th["tint"][-1])
            g = (yy / H)[..., None]
            grad = c0 * (1 - g) + c1 * g
            am = th.get("tint_amount", 0.4)
            base = base * (1 - am) + (base / 255.0) * grad * am * 1.6
        base = base * (1 - glow[..., None] * 0.6) + col * glow[..., None] * 0.6 + glow[..., None] * 40
        vig = np.clip((np.sqrt(((xx - W / 2) / (0.62 * W)) ** 2 + ((yy - H / 2) / (0.62 * H)) ** 2) - 0.55) * 1.4, 0, 1)
        base = base * (1 - 0.55 * vig[..., None])
        img = Image.fromarray(np.clip(base, 0, 255).astype("uint8")).convert("RGBA")
        fg = _cutout(job, style, root, th["fg"])
        a = fg.split()[3]                                   # a thin dark rim + soft shadow around the cut-out
        sh = Image.new("RGBA", fg.size, (10, 8, 6, 0))
        sh.putalpha(a.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(10)).point(lambda v: int(v * 0.7)))
        img.alpha_composite(sh, (8, 10))
        img.alpha_composite(fg)
    else:
        ctx = Ctx(job, style, load_characters(root), root)
        ctx.shots_dir = os.path.join(os.path.dirname(os.path.abspath(job_path)), "out", "shots")
        prepare(ctx, log=lambda *a: None)
        ctx.captions = [[] for _ in ctx.captions]          # no captions on a thumbnail
        T = th.get("at") or ctx.total * 0.3
        i = max(k for k in range(len(ctx.start)) if ctx.start[k] <= T)
        img = render_frame(ctx, i, T - ctx.start[i]).convert("RGBA")
        z = th.get("zoom", 1.0)
        if z > 1:
            fx, fy = th.get("focus", [0.5, 0.5])
            cw, ch = W / z, H / z
            x0 = min(max(0, fx * W - cw / 2), W - cw)
            y0 = min(max(0, fy * H - ch / 2), H - ch)
            img = img.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((W, H), Image.LANCZOS)
        img = ImageEnhance.Color(img).enhance(th.get("saturation", 1.18))
    title = th.get("title") or th.get("text")
    if title:
        t = sprites.text_image(style, title, size=th.get("title_size", th.get("size", 190)), font_name=th.get("font", "body"),
                               fill="#ffffff", highlight=th.get("accent", "accent"), stroke="#0b0806",
                               stroke_width=th.get("stroke_width", 16), max_w=th.get("max_w", 0.92),
                               align="center", uppercase=True, shadow=False)
        sh = Image.new("RGBA", t.size, (0, 0, 0, 0))
        sh.putalpha(t.split()[3].filter(ImageFilter.GaussianBlur(9)).point(lambda v: int(v * 0.8)))
        from .scene import paste
        tx, ty = th.get("title_x", th.get("x", 0.5)) * W, th.get("title_y", th.get("y", 0.14)) * H
        paste(img, sh, tx + 10, ty + 14, 1.0, 0, 1.0)
        paste(img, t, tx, ty, 1.0, th.get("rot", 0), 1.0)
    out_path = out_path or os.path.join(os.path.dirname(os.path.abspath(job_path)), "out", "thumbnail.jpg")
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    size = (1280, 720) if W >= H else (1080, 1920)      # long videos 16:9, Shorts 9:16
    img = img.convert("RGB").resize(size, Image.LANCZOS)
    img = img.filter(ImageFilter.UnsharpMask(2, 60, 2))
    q = 92
    while True:
        img.save(out_path, quality=q, optimize=True)
        if os.path.getsize(out_path) < 1.9e6 or q < 60:
            break
        q -= 8
    log(f"thumbnail -> {out_path} ({os.path.getsize(out_path) / 1e3:.0f} KB)")
    return out_path
