"""Story days (autopilot/story.py, docs/story-days.md)."""
import datetime as dt
import pytest
from autopilot import story


@pytest.fixture
def tmp_story(tmp_path, monkeypatch):
    monkeypatch.setattr(story, "SERIES", str(tmp_path / "series.json"))
    monkeypatch.setattr(story, "USED", str(tmp_path / "used.json"))
    return tmp_path


def test_days(tmp_story):
    assert story.today(dt.date(2026, 12, 30))[0] == "PILOT"           # Wednesday
    assert story.today(dt.date(2027, 1, 2))[0] == "EXPLAINER"         # Saturday, nothing qualified yet
    assert story.today(dt.date(2026, 12, 29))[0] == "EXPLAINER"


def test_pilot_rules(tmp_story):
    with pytest.raises(SystemExit):
        story.add_pilot("j1", "A", "x", ["lemo:a"], 4)                 # one style is not a mix
    with pytest.raises(SystemExit):
        story.add_pilot("j1", "A", "x", ["lemo:a", "lemo:b"], 9)       # 8 episodes at most
    story.add_pilot("j1", "Dungeon of Ash", "x", ["lemo:a", "cpp:1"], 4)
    with pytest.raises(SystemExit):
        story.add_pilot("j2", "B", "x", ["lemo:a", "cpp:2"], 3)        # lemo:a is used now


def test_series_flow(tmp_story):
    a = story.add_pilot("w1", "Dungeon of Ash", "x", ["s:1", "s:2"], 3)
    story.judge(a, views=900, likes=40, median_views=300, median_lpk=20)
    sat = dt.date(2027, 1, 2)
    assert story.today(sat) == ("START", story.today(sat)[1]) and a in story.today(sat)[1]
    story.add_episode(a, "s1")
    b = story.add_pilot("w2", "Glass Crown", "x", ["s:3", "s:4"], 2)
    story.judge(b, views=800, likes=30, median_views=300, median_lpk=20)
    assert story.series_db()["series"][1]["status"] == "reserve"      # waits while a runs
    k, d = story.today(sat)
    assert k == "EPISODE" and "episode 3 of 3" in d
    story.add_episode(a, "s2")                                         # a ends
    assert story.series_db()["running"] is None
    k, d = story.today(sat)
    assert k == "START" and b in d


def test_weak_pilot_dropped(tmp_story):
    a = story.add_pilot("w1", "Quiet One", "x", ["s:5", "s:6"], 2)
    s = story.judge(a, views=100, likes=1, median_views=300, median_lpk=20)
    assert s["status"] == "dropped" and story.today(dt.date(2027, 1, 2))[0] == "EXPLAINER"
