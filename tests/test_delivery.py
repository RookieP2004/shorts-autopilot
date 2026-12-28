"""Ved's delivery rules (autopilot/delivery.py), learned from the approved Carrington film."""
import re

from autopilot import delivery, render


def test_sentences_split_and_marks():
    s = delivery.sentences("September, eighteen fifty-nine. The key starts tapping... [slow] *by itself*.")
    assert [t for t, _ in s] == ["September, eighteen fifty-nine.", "The key starts tapping...", "*by itself*."]
    assert s[2][1]["slow"] and not s[0][1]["slow"]


def test_speed_rules():
    items = [{"text": "September, eighteen fifty-nine. Sparks jump off the wires."},
             {"text": "It hit our magnetic field so hard that every long wire on Earth picked up its own current."},
             {"text": "Then two blinding white spots flared."},
             {"text": "[slow] The first solar flare anyone had ever seen."},
             {"text": "We missed it by nine days."},
             {"text": "Nine days. That's how close we came."}]
    p = delivery.plan(items)
    assert p[0][0]["kind"] == "hook" and p[0][0]["speed"] == delivery.SPEED["hook"]
    assert p[1][0]["kind"] == "long" and p[1][0]["speed"] > 1.1
    assert p[2][0]["kind"] == "mid"
    assert p[3][0]["kind"] == "reveal" and p[3][0]["speed"] < 0.95
    assert all(r["kind"] == "landing" for rows in p[-2:] for r in rows)
    assert p[-1][0]["pause_after"] == delivery.PAUSE["hold"]       # the held beat before the last line


def test_pause_rules():
    p = delivery.plan([{"text": "The key starts tapping... by itself."},
                       {"text": "Paper catches fire. Operators get shocked at their desks."},
                       {"text": "That hit a few wires. Today it would hit power grids."},
                       {"text": "a"}, {"text": "b"}])
    assert p[0][0]["pause_after"] == delivery.PAUSE["hang"]
    assert p[1][0]["pause_after"] == delivery.PAUSE["list"]
    assert p[2][0]["pause_after"] == delivery.PAUSE["turn"]


def test_speed_limits():
    for k, v in delivery.SPEED.items():
        assert delivery.MIN_SPEED <= v <= delivery.MAX_SPEED, k


def test_caption_words_match_sentences():
    say = "September, eighteen fifty-nine. [slow] The telegraph key starts tapping... *by itself*."
    rows = delivery.plan([{"text": say}])[0]
    n = sum(r["n_words"] for r in rows)
    text = re.sub(r"\[(?:pause \d*\.?\d+|/?slow|/?fast|up|down)\]", " ", say).replace("*", "").split()
    assert n == len(text)
    layout = [{"start": 0.04 + i, "end": 0.9 + i} for i in range(len(rows))]
    ch = render.caption_chunks(say, 0.0, 3.0, 2, layout, [{"n_words": r["n_words"]} for r in rows])
    assert sum(len(c[2]) for c in ch) == n
