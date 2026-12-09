"""Owner 2026-12-09: block-built Shorts must fail; November reference builds must pass; posting time varies by weekday."""
import datetime as dt
import json
import types

from autopilot import director, schedule, qa


def _ctx(i):
    j = json.load(open(f"jobs/{i}/job.json"))
    j.setdefault("id", i)
    return types.SimpleNamespace(job=j)


def test_reference_builds_pass_world_rules():
    for i in ("2026-11-28-b", "2026-11-29-a", "2026-11-30-a"):
        assert director.world_misses(_ctx(i)) == [], i


def test_block_built_shorts_fail():
    for i in ("2026-12-06-a", "2026-12-07-a", "2026-12-08-a", "2026-12-09-a"):
        m = director.world_misses(_ctx(i))
        assert any("scene3d" in x for x in m) and any("real set" in x for x in m), i


def test_scene3d_is_not_moving_3d():
    assert "scene3d" not in director.MOVING_3D


def test_schedule_differs_by_day_and_sits_in_peak():
    times = set()
    for d in range(7):
        t, _ = schedule.target(dt.date(2026, 12, 14) + dt.timedelta(days=d), "a",
                               now=dt.datetime(2026, 12, 1, tzinfo=schedule.IST))
        assert 17 <= t.hour <= 23
        times.add(t.strftime("%H:%M"))
    assert len(times) >= 6


def test_qa_blocks_until_answered(tmp_path):
    jp = tmp_path / "job.json"
    jp.write_text("{}")
    ok, _ = qa.passed(str(jp))
    assert not ok
    q = qa.template("x")
    q["answers"] = {k: "no" for k in qa.QUESTIONS}
    q["answers"]["matches_reference"] = "yes"
    q["pass"] = True
    (tmp_path / "qa.json").write_text(json.dumps(q))
    assert qa.passed(str(jp))[0]


def test_style_map_covers_all_99_and_points_at_real_pieces():
    import os
    from autopilot import stylemap, treat
    assert len(stylemap.LEMO) == 99
    looks = set(os.listdir("reelsmith/looks"))
    for b, opts in stylemap.P.items():
        for k, n in opts:
            assert (k != "look" or n in looks) and (k != "treat" or n in treat.FN), (b, n)


def test_style_plan_mixes_and_treats():
    from autopilot import stylemap
    rows = stylemap.plan(["hook", "history", "numbers", "payoff"], seed=1, recent=[])
    assert any(k == "treat" for _, k, _ in rows) and len({n for *_, n in rows}) >= 3


def test_treatments_run_and_keep_size():
    from PIL import Image
    from autopilot import treat
    im = Image.new("RGBA", (90, 160), (120, 160, 200, 255))
    for n in treat.FN:
        out = treat.apply(im, {"treat": n}, 3)
        assert out.size == im.size and out.mode == "RGBA", n


def test_gate_needs_a_treated_scene_with_ved():
    import types
    from autopilot import director
    j = {"scenes": [{"layers": [{"type": "character", "id": "ved"}]}]}
    assert director.style_mix_misses(types.SimpleNamespace(job=j))
    j["scenes"][0]["treat"] = "pixel"
    assert director.style_mix_misses(types.SimpleNamespace(job=j)) == []
