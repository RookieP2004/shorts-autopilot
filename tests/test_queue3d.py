"""The weekly 2D/3D pattern, the story ladder and the 3D night queue (owner, 2027-01-02)."""
import datetime as dt
import json
import pytest
from autopilot import method, queue3d as q, story

D = lambda n: dt.date(2027, 1, n)      # 4 = Monday


@pytest.fixture
def box(tmp_path, monkeypatch):
    monkeypatch.setattr(story, "SERIES", str(tmp_path / "s.json"))
    monkeypatch.setattr(story, "USED", str(tmp_path / "u.json"))
    monkeypatch.setattr(q, "Q", str(tmp_path / "q.json"))
    return tmp_path


def film(name, state, kind="ved", **k):
    q.save(q.load() + [{"film": name, "kind": kind, "day": "x", "state": state, **k}])


def test_week():
    assert [method.choose(D(i))[0] for i in range(4, 12)] == ["2d", "3d", "2d", "2d", "3d", "2d", "3d", "2d"]
    assert method.choose(D(3))[0] == "2d"                       # the new week starts on Monday


def test_explainer(box):
    assert q.tomorrow(D(4))[0][:2] == ("MAKE", "ved") and q.tomorrow(D(5)) == []
    film("f", "prepared")
    assert q.tomorrow(D(4))[0][0] == "ASK HIM"
    assert q.due("a", D(5))[0] == "NONE"                        # no yes, so slot a makes 2D
    q.main(["permit", "f", "--words", "go"]); q.main(["ready", "f"])
    assert q.due("a", D(5)) == ("DELIVER", "f") and q.due("a", D(4))[0] == "NONE"


def test_no_render_without_yes(box):
    film("f", "prepared")
    with pytest.raises(SystemExit):
        q.main(["ready", "f"])


def test_story_week_good_2d(box):
    assert story.today(D(6))[0] == "PILOT"
    a = story.add_pilot("2027-01-06-b", "A", "x", ["s:1", "s:2"], 3, "am_onyx")
    assert story.today(D(6))[0] == "NONE" and story.today(D(7))[0] == "JUDGE"
    story.judge(a, 900, 40, 300, 20)
    assert story.today(D(7))[0] == "START"
    story.add_episode(a, "2027-01-07-b")
    assert story.today(D(8))[0] == "EPISODE"
    story.add_episode(a, "2027-01-08-b")
    assert story.today(D(9))[0] == "NONE" and story.today(D(13))[0] == "PILOT"


def test_story_week_3d(box):
    a = story.add_pilot("2027-01-06-b", "A", "x", ["s:1", "s:2"], 3, "am_onyx")
    assert q.tomorrow(D(6))[0][:2] == ("MAKE", "pilot")
    film("p", "ready", "pilot")
    story.judge(a, 10, 0, 300, 20)
    assert story.today(D(7))[0] == "PILOT3D" and q.due("b", D(7)) == ("DELIVER", "p")
    b = story.add_pilot("2027-01-07-b", "B", "x", ["s:1", "s:2"], 7, "bf_emma", dim="3d"); q.main(["posted", "p"])
    assert story.today(D(8))[0] == "JUDGE"
    story.judge(b, 900, 40, 300, 20)
    assert story.today(D(8))[0] == "START3D" and q.due("b", D(8))[0] == "WAIT"
    r = q.tomorrow(D(8)); assert ("MAKE", "episode") in [x[:2] for x in r]
    film("e2", "ready", "episode", series=b, n=2)
    assert q.due("b", D(9)) == ("DELIVER", "e2")
    assert "episode 3" in [x for x in q.tomorrow(D(9)) if x[1] == "episode"][0][2]
    story.add_episode(b, "2027-01-09-b")
    assert story.today(D(13))[0] == "EPISODE3D"                 # a good series does not stop for Wednesday


def test_both_weak(box):
    for job, dim in (("2027-01-06-b", "2d"), ("2027-01-07-b", "3d")):
        story.judge(story.add_pilot(job, job, "x", [job + "1", job + "2"], 3, "am_onyx" if dim == "2d" else "bf_emma", dim=dim), 1, 0, 300, 20)
    assert [story.today(D(i))[0] for i in (8, 9, 10, 11, 12, 13)] == ["NONE"] * 5 + ["PILOT"]


def test_good_2d_keeps_the_3d_pilot(box):
    film("p", "ready", "pilot")
    story.judge(story.add_pilot("2027-01-06-b", "A", "x", ["s:1", "s:2"], 3, "am_onyx"), 900, 40, 300, 20)
    assert q.due("b", D(7))[0] == "NONE"
    assert json.load(open(q.Q))[0]["state"] == "ready"
