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


def _ved():
    import importlib.util
    sp = importlib.util.spec_from_file_location("ved_rig", "characters/ved/make.py")
    m = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(m)
    return m


def test_ved_turns_breathes_walks_and_turns_his_back():
    v = _ved()
    flat = v.figure(pose="down")
    turned = v.figure(pose="down", yaw=25, body_yaw=10, pitch=5, roll=3, breath=1, weight=0.8, lean=0.5)
    assert flat != turned and "nan" not in turned.lower()
    walk = [v.side_figure(phase=k / 4, walk=1) for k in range(4)]
    assert len(set(walk)) == 4
    assert v.back_figure(yaw=15) != v.back_figure()


def test_warp_keeps_relative_strands_and_maps_absolute_points():
    v = _ved()
    out = v.warp_svg('<path d="M10,20 l3,9 C1,2 3,4 5,6"/><circle cx="7" cy="8" r="2"/>', lambda x, y: (x + 1, y))
    assert "M 11.0,20.0" in out and "l 3 9" in out.replace(",", " ") and 'cx="8.0"' in out


def test_gate_wants_ved_from_several_angles():
    import types
    from autopilot import director
    one = {"scenes": [{"layers": [{"type": "character", "id": "ved", "h": 0.4}]}] * 4}
    assert director.ved_angle_misses(types.SimpleNamespace(job=one))
    many = {"scenes": [{"layers": [{"type": "character", "id": "ved", "h": 0.4}]},
                       {"layers": [{"type": "character", "id": "ved", "h": 1.2}]},
                       {"layers": [{"type": "character", "id": "ved", "h": 0.7, "view": "back"}]}]}
    assert director.ved_angle_misses(types.SimpleNamespace(job=many)) == []


def test_daylight_stamp_sits_on_a_dark_card():
    import json
    from autopilot import night
    st = json.load(open("channel/style.json"))
    L = {"type": "stamp", "text": "PICK YOUR RACE", "tone": "gold", "size": 74}
    day = night.stamp_image(st, L, 1.0)
    ink = night.stamp_image(st, dict(L, card=False), 1.0)
    a_day = sum(day.getchannel("A").getdata()) / (day.width * day.height)
    a_ink = sum(ink.getchannel("A").getdata()) / (ink.width * ink.height)
    assert a_day > 2 * a_ink
    nite = night.stamp_image(dict(st, night_vignette=st["looks"]["night"]["night_vignette"]), L, 1.0)
    assert sum(nite.getchannel("A").getdata()) / (nite.width * nite.height) < 1.2 * a_ink


def test_queued_reel_counts_as_handled_and_goes_stale_when_missed(tmp_path, monkeypatch):
    import datetime as dt, json, os
    from autopilot import postcheck
    (tmp_path / "channel" / "memory").mkdir(parents=True)
    (tmp_path / "channel" / "memory" / "log.md").write_text(
        "2026-12-15-a | x | t | https://youtube.com/shorts/abcdefghijk | IG queued 19:45 IST\n"
        "2026-12-14-a | x | t | https://youtube.com/shorts/abcdefghijk | IG queued 19:30 IST | IG https://www.instagram.com/reel/X/ (auto)\n")
    (tmp_path / "channel" / "zapier_ledger.json").write_text(json.dumps(
        {"calls": [{"ref": "2026-12-15-a", "kind": "upload"}, {"ref": "2026-12-15-a", "kind": "thumb"}]}))
    monkeypatch.setattr(postcheck, "ROOT", str(tmp_path))
    assert postcheck.check("2026-12-15-a") == []
    ist = dt.timezone(dt.timedelta(hours=5, minutes=30))
    assert postcheck.stale_reels(dt.datetime(2026, 12, 15, 20, 0, tzinfo=ist)) == []
    assert postcheck.stale_reels(dt.datetime(2026, 12, 16, 13, 10, tzinfo=ist)) == ["2026-12-15-a"]


def test_makeup_finds_a_missing_or_dead_daily_run(tmp_path, monkeypatch):
    import datetime as dt
    from autopilot import makeup
    (tmp_path / "channel" / "memory").mkdir(parents=True)
    log = tmp_path / "channel" / "memory" / "log.md"
    log.write_text("2026-12-18-a | x\n")
    monkeypatch.setattr(makeup, "ROOT", str(tmp_path))
    ist = makeup.IST
    t = dt.datetime(2026, 12, 19, 16, 40, tzinfo=ist)
    assert makeup.check(t)[0] == "2026-12-19-a"                      # never started
    makeup.start("2026-12-19-a", dt.datetime(2026, 12, 19, 15, 10, tzinfo=ist))
    assert makeup.check(t)[0] is None                                 # still working
    assert makeup.check(dt.datetime(2026, 12, 19, 21, 10, tzinfo=ist))[0] == "2026-12-19-a"   # died
    log.write_text("2026-12-19-a | x\n")
    assert makeup.check(dt.datetime(2026, 12, 19, 21, 10, tzinfo=ist))[0] is None


def test_atlas_is_one_small_world_and_keeps_sources():
    import json, os
    p = "channel/atlas/style_atlas.json"
    if not os.path.exists(p):
        return
    a = json.load(open(p))
    sw = a["maths"]["small_world"]
    assert sw["largest_group_with_entangled"] == sw["styles"] == len(a["styles"]) >= 900
    for s in a["styles"][:50] + a["styles"][-50:]:
        assert s["source"] in a["sources"] and -90 <= s["lat"] <= 90 and len(s["near"]) >= 3


def test_production_plan_keeps_ved_and_the_house_rules():
    import os
    if not os.path.exists("channel/atlas/style_atlas.json"):
        return
    from autopilot import production
    p = production.plan("Why does your heart never get tired?")
    assert p["L1_idea"]["domain"] == "medical"
    assert all("labcoat" in b["ved"]["wear"] for b in p["beats"])
    c = p["checks"]
    assert c["style_families"] >= 3 and c["has_3d"] and c["has_2d"] and c["ved_shot_kinds"] >= 3
    assert any(b["style"]["id"] == "houselook:town" for b in p["beats"])
    assert len({b["style"]["id"] for b in p["beats"]}) == len(p["beats"])          # no look repeats
    kinds = {b["transition_out"]["kind"] for b in p["beats"][:-1]}
    assert "smooth" in kinds and "abrupt" in kinds


def test_ved_has_the_new_role_outfits():
    import importlib.util
    sp = importlib.util.spec_from_file_location("ved_rig2", "characters/ved/make.py")
    v = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(v)
    plain = v.figure(pose="explain")
    for w in ("labcoat,stethoscope,badge", "hardhat,hivis", "trench"):
        assert v.figure(pose="explain", wear=w) != plain


def test_pace_map_kinds():
    from autopilot import pace
    clean, ph = pace.plan_line("Hey, ever wondered why you can't feel it? You fly at *half a million* miles an hour. "
                               "And yet... nothing. Clue two: [slow]it never stops[/slow].", first=True)
    kinds = [p["kind"] for p in ph]
    assert "*" not in clean and "[" not in clean
    assert kinds[0] == "hook" and "question" in kinds and "number" in kinds and "label" in kinds
    q = ph[kinds.index("question")]
    assert q["end"] == "rise"
    num = ph[kinds.index("number")]
    words = num["text"].split()
    assert {words[j] for j in num["stress"]} >= {"half", "million"} and "a" not in {words[j] for j in num["stress"]}
    assert num["rate"] < 1.0
    yet = [p for p in ph if p["text"].startswith("And yet")][0]
    assert yet["end"] == "level" and yet["after"] >= 0.35
    slow = ph[-1]
    assert slow["rate"] < 0.95
    _, wh = pace.plan_line("Why does it fall?")
    assert wh[0]["end"] == "fall"


def test_graphcheck_measures_style_and_quality():
    import numpy as np
    from autopilot import graphcheck as G
    rng = np.random.default_rng(1)
    clean = np.full((480, 270, 3), 128, np.uint8)
    blown = clean.copy(); blown[:200] = 255
    m1, m2 = G.measure(clean), G.measure(blown)
    assert m2["clip_hi"] > 0.3 and m1["clip_hi"] < 0.01
    grainy = np.clip(clean + rng.normal(0, 6, clean.shape), 0, 255).astype(np.uint8)
    assert G.measure(grainy)["grain"] > m1["grain"]
    frames = np.stack([np.roll(grainy, k, axis=1) for k in range(8)])
    items, eyes, _ = G.check_shot(frames, None, "film-archival", ["Film grain", "Soft shadows"], None)
    names = {i["check"] for i in items}
    assert "Film grain" in names and "no blown highlights" in names and "darker corners (vignette)" in names
    assert any("Soft shadows" in e for e in eyes)
