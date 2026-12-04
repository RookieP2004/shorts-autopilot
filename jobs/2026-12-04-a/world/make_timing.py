"""Time the voice of the job (same code path as render.prepare) and write world/timing.json for world.html."""
import json, os, sys
sys.path.insert(0, os.getcwd())
from autopilot import render as R
from autopilot.spec import load_json  # noqa
job_path = sys.argv[1]
job = R.load_json(job_path)
style = R.job_style(job, R.ROOT)
ctx = R.Ctx(job, style, R.load_characters(R.ROOT), R.ROOT)
ctx.shots_dir = "/tmp/noshots"
R.render_shots = lambda *a, **k: None
R.prepare(ctx, log=lambda *a: None)
vis = {str(i): [v if v else None for v in ctx.vis[i]] for i in range(len(ctx.vis))}
out = {"dur": ctx.dur, "lead": [ctx.lead_of(i) for i in range(len(ctx.dur))], "fps": ctx.fps, "vis": vis}
json.dump(out, open(os.path.join(os.path.dirname(job_path), "world", "timing.json"), "w"))
print("total %.2f" % ctx.total, [round(d, 2) for d in ctx.dur])
