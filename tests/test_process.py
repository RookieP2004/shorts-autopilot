import numpy as np
from autopilot import process


def _stages(log):
    def base(b):
        b.img = np.full((480, 270, 3), 0.1, np.float32); log.append('base')
    def glow(b):
        b.img = b.img + 0.05 * b.p('key', 1.0); log.append('glow')
    def grade(b):
        b.img = np.clip(b.img * b.p('exposure', 1.0), 0, 1); log.append('grade')
    return [process.Stage('builder', base, kind='builder', owns=('key',)),
            process.Stage('r07', glow, rung=7, needs=('builder',)),
            process.Stage('r08', glow, rung=8, needs=('builder',)),
            process.Stage('r10', grade, rung=10, owns=('exposure',))]


def test_parse_order():
    assert process.parse_order('1-10') == list(range(1, 11))
    assert process.parse_order('2-5') == [2, 3, 4, 5]
    assert process.parse_order('5,2,7') == [5, 2, 7]
    assert process.parse_order('1-4,9,10') == [1, 2, 3, 4, 9, 10]


def test_one_step_at_a_time_in_given_order_and_bundles_run_together():
    log = []
    b = process.run_plan(_stages(log), [8, 7, 10], process.Board(), critics=[])
    assert b.done == ['builder', 'r08', 'r07', 'r10']
    steps = [t['step'] for t in b.trace]
    assert steps == [['builder', 'r08'], ['r07'], ['r10']]          # needs run with their step; one rung per step
    b = process.run_plan(_stages([]), [7, 8, 10], process.Board(), critics=[], bundles=[('r07', 'r08')])
    assert [t['step'] for t in b.trace] == [['builder', 'r07', 'r08'], ['r10']]   # things that rely on each other run together


def test_critic_sends_the_fix_to_the_owner_and_the_step_is_redone():
    b = process.Board(kind='emissive', params={'exposure': 6.0})
    b = process.run_plan(_stages([]), [7, 10], b)
    assert b.params['exposure'] < 6.0
    assert any(m['to'] == 'r10' for m in b.messages)
    assert 0.05 <= float(b.img.mean()) <= 0.38 + 0.05


def test_plan_critic_flags_cheap_defaults():
    b = process.Board()
    b.plan = [{"t": [0, 1], "what": "sun flares", "ease": "linear", "light": "key from flare", "camera": "locked", "sound": "whoosh", "group": "rays"},
              {"t": [0, 1], "what": "rays", "ease": "ease out", "light": "", "camera": "static", "sound": "", "group": "rays"}]
    b = process.run_plan(_stages([]), [7], b, critics=[process.plan_critic])
    texts = " | ".join(i["text"] for t in b.trace for i in t["issues"])
    assert "linear easing" in texts and "camera never moves" in texts and "stagger" in texts and "no light" in texts


def test_every_added_skill_has_a_seat():
    from autopilot.process import SKILL_SEATS, skill_stage
    names = {"video-shotcraft", "blender-mcp", "code-drawing", "lemo-opuscar", "vox-explainer", "manim", "bang-motion",
             "pixelfx", "react-three-rapier", "librosa", "code-animation", "code-to-video-cpp", "motion-director", "earshot",
             "real-sound", "title-sequence-3d", "milestone-reveal", "animated-chart", "motion-effects",
             "reference-to-motion", "motion-brief-writer", "reel-export", "brand-intake"}
    assert names == set(SKILL_SEATS)
    st = skill_stage("manim", lambda b: None)
    assert st.kind == "graphic" and "formula" in st.owns
    for n, seat in SKILL_SEATS.items():
        assert all(1 <= r <= 10 for r in seat["feeds"]), n
