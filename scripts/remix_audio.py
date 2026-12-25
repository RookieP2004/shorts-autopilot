"""Re-mix only the sound of a rendered video: voice, music and effects again through the current mixer (stereo master
bus), then swap the soundtrack on the existing picture without re-drawing a frame.

    python scripts/remix_audio.py jobs/<id>/job.json jobs/<id>/out/final.mp4 [out.mp4]

Use it after changing cues, the sound library or the mixer. The picture must come from the same job (same timing)."""
import os, subprocess, sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from autopilot import render as R                      # noqa: E402
from autopilot.spec import load_json, job_style, load_characters   # noqa: E402


def main(job_path, video, out=None):
    out = out or video.replace(".mp4", ".remix.mp4")
    job = load_json(job_path)
    style = job_style(job, R.ROOT)
    ctx = R.Ctx(job, style, load_characters(R.ROOT), R.ROOT)
    ctx.shots_dir = os.path.join(os.path.dirname(os.path.abspath(job_path)), "out", "shots")
    total = R.prepare(ctx, print)
    dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", video]))
    if abs(dur - total) > 0.2:
        raise SystemExit(f"picture is {dur:.2f}s but the job times out at {total:.2f}s: render the whole video instead")
    wav = out.replace(".mp4", ".wav")
    R.write_wav(wav, R.mix(ctx))
    if getattr(ctx, "stems", None) is not None and "--no-check" not in sys.argv:
        from autopilot import voicecheck
        voicecheck.check_mix(ctx, ctx.mix_out, ctx.stems, os.path.dirname(os.path.abspath(out)))
    af = "anull" if getattr(ctx, "mastered", False) else f"loudnorm=I={style['loudness_lufs']}:TP=-1.5:LRA=11"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", video, "-i", wav, "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-af", af, "-ar", "48000", "-c:a", "aac", "-b:a", "192k", "-shortest",
                    "-movflags", "+faststart", out], check=True)
    from autopilot import ears
    ears.check(ctx, out, os.path.dirname(os.path.abspath(out)))
    print("sfx placed:", len(ctx.sfx_cues), "dropped:", len(getattr(ctx, "sfx_dropped", [])), getattr(ctx, "sfx_dropped", []))
    print("wrote", out, "and", wav)


if __name__ == "__main__":
    main(*[a for a in sys.argv[1:] if not a.startswith("--")])
