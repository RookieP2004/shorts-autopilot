"""The process model: build a shot one step at a time, let every part talk to every other part, and correct mistakes.

Owner rule (2026-12-25): the ten keywords (docs/keyword-ladder.md) are applied one after another, never all at once.
A shot may run all ten in order, a stretch (2-5), or a picked list in any order (5,2,7), but always one at a time.
Steps that depend on each other run together as one bundle. The parts must communicate, so a mistake is caught and
corrected: not only styles and filters talking to each other, but the builder, lighting, graphics, style, hot words
(buzzwords) and skills, all through the same board.

How it works
- A **Board** is shared by every part of a shot: the frame being built, named layers and masks, the parameters each
  part owns, notes, and a message log (who told whom what).
- A **Stage** is one part: a ladder rung (`rung`), or a builder, lighting, style, graphic, buzzword or skill stage.
  It declares `needs` (stages that must have run first), `owns` (the parameters it may be asked to change) and a
  `run(board)` function.
- `bundle` groups stages that rely on each other; a bundle runs as one step and is checked as one step.
- **Critics** look at the board after every step: picture quality (graphcheck's measures), the style's light-kind
  targets, the hot words the Short promised, and the stage's own promise (it must change the frame). A critic files
  an Issue addressed to the stage that owns the fix, with the change to make.
- When a step draws a red issue, the board rolls back to before that step, the owning stage gets the message and the
  fix, and the step runs again (at most `retries` times). An issue owned by an earlier stage is sent back to it, and
  that stage and everything after it are re-run in order. Every exchange is kept in the trace.

`run_plan(stages, order, board, critics)` drives it; `parse_order("1-10" | "2-5" | "5,2,7" | "1-4,9,10")` reads an
order. The trace (`board.trace`) is written next to the shot as JSON, so a run can be audited.
"""
import copy
import json
import re
import time

import cv2
import numpy as np

from . import graphcheck

LADDER = {1: "noise displacement", 2: "procedural modeling", 3: "instanced detail", 4: "pbr materials",
          5: "shadow mapping", 6: "water shader", 7: "volumetric light", 8: "sky lighting",
          9: "particle systems", 10: "bloom + colour grading"}


class Board:
    def __init__(self, img=None, params=None, kind=None, hot_words=(), notes=None):
        self.img = img
        self.layers = {}            # name -> array (masks, normals, depth ...), shared by every stage
        self.params = dict(params or {})
        self.kind = kind            # the style's light kind (graphcheck.KIND)
        self.hot_words = [h.lower() for h in hot_words]
        self.notes = dict(notes or {})
        self.done = []              # stage names in the order they ran
        self.messages = []          # {"from", "to", "text", "fix"}
        self.trace = []
        self.metrics = None
        self.plan = []              # the shot plan: one beat per line (see plan_critic)

    def tell(self, sender, to, text, fix=None):
        self.messages.append({"from": sender, "to": to, "text": text, "fix": fix or {}})

    def inbox(self, name):
        return [m for m in self.messages if m["to"] == name]

    def p(self, key, default=None):
        return self.params.get(key, default)

    def snapshot(self):
        return (None if self.img is None else self.img.copy(), {k: v.copy() if hasattr(v, "copy") else v
                for k, v in self.layers.items()}, list(self.done), copy.deepcopy(self.notes))

    def restore(self, snap):
        img, layers, done, notes = snap
        self.img = None if img is None else img.copy()
        self.layers = dict(layers); self.done = list(done); self.notes = notes


class Stage:
    def __init__(self, name, run, kind="rung", rung=None, needs=(), owns=(), promise=None):
        self.name, self.fn, self.kind, self.rung = name, run, kind, rung
        self.needs, self.owns = tuple(needs), tuple(owns)
        self.promise = promise      # optional (metric, direction): e.g. ("bloom", +1) - the step must move it

    def __repr__(self):
        return f"<{self.kind} {self.name}>"

    def run(self, board):
        self.fn(board)
        board.done.append(self.name)


# Where each added skill sits in the process model (owner 2026-12-26: "integrate them properly where they sit"). A skill
# stage is made with skill_stage(name, run): it gets its seat's kind, the stages it must follow, and the parameters it
# owns, so a critic's fix for (say) bloom on a manim clip is sent back to the manim stage. Skills run one at a time
# like the rungs; `feeds` names the ladder rungs (docs/keyword-ladder.md) whose work the skill can carry.
SKILL_SEATS = {
    "video-shotcraft":    dict(kind="plan",    needs=(),            owns=("shot_recipe", "camera_move", "cut_points"),  feeds=()),
    "blender-mcp":        dict(kind="builder", needs=("plan",),     owns=("set", "props", "camera"),                    feeds=(2, 3, 4, 5)),
    "code-drawing":       dict(kind="builder", needs=("plan",),     owns=("plate", "paint_style"),                      feeds=(1, 2, 3)),
    "lemo-opuscar":       dict(kind="style",   needs=("builder",),  owns=("style_engine", "grade"),                     feeds=(4, 8, 10)),
    "vox-explainer":      dict(kind="style",   needs=("builder",),  owns=("paper", "halftone", "type_style"),           feeds=(10,)),
    "manim":              dict(kind="graphic", needs=("plan",),     owns=("diagram", "formula"),                        feeds=()),
    "bang-motion":        dict(kind="graphic", needs=("plan",),     owns=("kinetic_type", "motion_graphic"),            feeds=()),
    "pixelfx":            dict(kind="graphic", needs=("builder",),  owns=("pixel_fx", "particles"),                     feeds=(9,)),
    "react-three-rapier": dict(kind="motion",  needs=("builder",),  owns=("physics", "impacts"),                        feeds=(9,)),
    "librosa":            dict(kind="ears",    needs=(),            owns=("beats", "pauses", "onsets"),                 feeds=()),
    # added 2026-12-28 (owner: "pull out the most of every repo"; docs/style-skills.md section 5)
    "code-animation":     dict(kind="style",   needs=("builder",),  owns=("film_style", "self_review"),                 feeds=(2, 4, 10)),
    "code-to-video-cpp":  dict(kind="builder", needs=("plan",),     owns=("hero_3d", "cpp_style"),                      feeds=(1, 2, 3, 4, 5, 7, 8, 10)),
    "motion-director":    dict(kind="plan",    needs=(),            owns=("beat_plan", "easing", "stagger"),            feeds=()),
    "earshot":            dict(kind="ears",    needs=(),            owns=("sfx_kit", "realness", "ab"),                 feeds=()),
    "real-sound":         dict(kind="ears",    needs=("plan",),     owns=("cue_list", "licence_audit", "sound_critique"), feeds=()),
    "title-sequence-3d":  dict(kind="graphic", needs=("plan",),     owns=("cold_open_3d", "title_card"),                feeds=(7, 8, 10)),
    "milestone-reveal":   dict(kind="graphic", needs=("plan",),     owns=("number_particles",),                         feeds=(3, 9)),
    "animated-chart":     dict(kind="graphic", needs=("plan",),     owns=("chart_morph",),                              feeds=()),
    "motion-effects":     dict(kind="graphic", needs=("plan",),     owns=("ui_effect", "type_effect", "data_effect"),   feeds=()),
    "reference-to-motion": dict(kind="plan",   needs=(),            owns=("reference_breakdown",),                      feeds=()),
    "motion-brief-writer": dict(kind="plan",   needs=(),            owns=("motion_brief",),                             feeds=()),
    "reel-export":        dict(kind="ears",    needs=(),            owns=("reel_safe_zone", "reel_encode_check"),       feeds=()),
    "brand-intake":       dict(kind="plan",    needs=(),            owns=("motion_rules",),                             feeds=()),
}


def skill_stage(name, run, needs=None):
    """A Stage for one of the added skills, seated where SKILL_SEATS says (kind, owns); `needs` defaults to the stages
    already on the board whose kind the seat follows."""
    seat = SKILL_SEATS[name]
    return Stage(name, run, kind=seat["kind"], needs=needs if needs is not None else (), owns=seat["owns"])


class Issue:
    def __init__(self, critic, owner, text, fix=None, red=True):
        self.critic, self.owner, self.text, self.fix, self.red = critic, owner, text, fix or {}, red

    def as_dict(self):
        return {"critic": self.critic, "owner": self.owner, "text": self.text, "fix": self.fix, "red": self.red}


def parse_order(spec):
    """'1-10' | '2-5' | '5,2,7' | '1-4,9,10' -> list of rung numbers, in the order given, no repeats."""
    out = []
    for part in str(spec).replace(" ", "").split(","):
        if not part:
            continue
        m = re.fullmatch(r"(\d+)-(\d+)", part)
        nums = list(range(int(m[1]), int(m[2]) + 1)) if m else [int(part)]
        for n in nums:
            if n not in LADDER:
                raise ValueError(f"rung {n} is not on the ladder (1-10)")
            if n not in out:
                out.append(n)
    return out


def _measure(board):
    img = board.img
    if img is None:
        return None
    x = img if img.dtype == np.uint8 else (np.clip(img, 0, 1) * 255).astype(np.uint8)
    small = cv2.resize(x, (graphcheck.W, graphcheck.H), interpolation=cv2.INTER_AREA)
    with np.errstate(all='ignore'):
        m = graphcheck.measure(cv2.cvtColor(small, cv2.COLOR_RGB2BGR))
    return {k: (0.0 if v != v else v) for k, v in m.items()}


# ---------- critics: each one reads the board and files issues addressed to the stage that owns the fix ----------
def _owner(stages_by, board, param):
    for name in reversed(board.done):
        st = stages_by.get(name)
        if st and param in st.owns:
            return name
    return None


def quality_critic(board, step, stages_by, final=False):
    """Picture quality for any style: blown highlights, crushed blacks, burnt colour."""
    m, out = board.metrics, []
    if m is None:
        return out
    if m["clip_hi"] > 0.04:
        who = _owner(stages_by, board, "exposure") or _owner(stages_by, board, "key")
        out.append(Issue("quality", who, f"{m['clip_hi']:.1%} of the frame is blown white", {"exposure": 0.85, "key": 0.85}))
    if m["burnt"] > 0.03:
        who = _owner(stages_by, board, "saturation")
        out.append(Issue("quality", who, f"{m['burnt']:.1%} neon-burnt colour", {"saturation": 0.85}))
    if final and m["crush"] > 0.55:
        who = _owner(stages_by, board, "sky") or _owner(stages_by, board, "exposure")
        out.append(Issue("quality", who, f"{m['crush']:.0%} of the frame is crushed black", {"sky": 1.3, "exposure": 1.1}))
    return out


def style_critic(board, step, stages_by, final=False):
    """The style's light-kind targets (only judged on the finished frame, when every step has had its say)."""
    if not final or not board.kind or board.metrics is None:
        return []
    k, m, out = graphcheck.KIND[board.kind], board.metrics, []
    lo, hi = k["luma"]
    mid = (lo + hi) / 2           # the fix aims for the middle of the style's range, in one move
    if m["luma"] < lo:
        f = float(np.clip((mid / max(m["luma"], 0.02)) ** 0.8, 1.05, 1.6))
        out.append(Issue("style", _owner(stages_by, board, "exposure"), f"too dark for {board.kind} ({m['luma']:.2f} < {lo})", {"exposure": f}))
    elif m["luma"] > hi:
        f = float(np.clip((mid / m["luma"]) ** 1.2, 0.45, 0.95))
        out.append(Issue("style", _owner(stages_by, board, "exposure"), f"too bright for {board.kind} ({m['luma']:.2f} > {hi})", {"exposure": f}))
    slo, shi = k["sat"]
    if m["sat"] > shi:
        out.append(Issue("style", _owner(stages_by, board, "saturation"), f"colour too strong for {board.kind}", {"saturation": 0.88}))
    if k["bloom"] and m["bloom"] < 1.15:
        out.append(Issue("style", _owner(stages_by, board, "bloom"), f"{board.kind} needs a visible bloom halo", {"bloom": 1.3}))
    return out


HOT = {"bloom": ("bloom", 1.15), "emission + bloom": ("bloom", 1.15), "film grain": ("grain", 1.2), "grain": ("grain", 1.2)}


def hotword_critic(board, step, stages_by, final=False):
    """Every hot word the Short promised must show: measured where a frame can show it, else its stage must have run."""
    if not final:
        return []
    out = []
    for w in board.hot_words:
        if w in HOT and board.metrics is not None:
            metric, need = HOT[w]
            if board.metrics[metric] < need:
                out.append(Issue("hot words", _owner(stages_by, board, metric), f"hot word '{w}' does not show ({metric} {board.metrics[metric]:.2f})", {metric: 1.3}))
        else:
            rung = next((n for n, name in LADDER.items() if name in w or w in name), None)
            if rung and not any(stages_by[s].rung == rung for s in board.done if s in stages_by):
                out.append(Issue("hot words", None, f"hot word '{w}' promised but rung {rung} ({LADDER[rung]}) never ran", red=False))
    return out


def promise_critic(board, step, stages_by, final=False):
    """A step must change the frame (a rung that does nothing visible is a wasted rung), and keep its own promise."""
    before, after = board.notes.get("_before"), board.metrics
    if before is None or after is None or final:
        return []
    out = []
    diff = board.notes.get("_diff", 1.0)
    for st in step:
        if st.kind == "rung" and diff < 0.002:
            out.append(Issue("promise", st.name, f"{st.name} changed nothing visible", red=False))
        if st.promise:
            metric, sign = st.promise
            if (after[metric] - before[metric]) * sign <= 0:
                out.append(Issue("promise", st.name, f"{st.name} should {'raise' if sign > 0 else 'lower'} {metric}", {"amount": 1.3}))
    return out


MECHANICAL = ("spin", "spinner", "gear", "conveyor", "belt", "loop", "rotate", "clock hand", "wheel", "scroll")


def plan_critic(board, step, stages_by, final=False):
    """The shot plan, checked on the first step (our own direction rules; docs/style-skills.md 2c).

    Each beat in board.plan: {"t": [start, end], "what": ..., "from": ..., "to": ..., "ease": ...,
    "light": ..., "camera": ..., "sound": ..., "group": optional name of things that enter together}.
    Movement, light, camera and sound are four tracks; every beat must fill all four."""
    if board.done[:1] != [step[0].name] or not board.plan or final and len(board.done) > len(step):
        return []
    out = []
    for i, bt in enumerate(board.plan):
        tag = f"beat {i + 1} ({bt.get('what', '?')})"
        for track in ("ease", "light", "camera", "sound"):
            if not bt.get(track):
                out.append(Issue("plan", None, f"{tag}: no {track} chosen - it falls back to a cheap default", red=False))
        ease = str(bt.get("ease", "")).lower()
        if ease == "linear" and not any(m in str(bt.get("what", "")).lower() for m in MECHANICAL):
            out.append(Issue("plan", None, f"{tag}: linear easing on something organic - use ease in-out, a spring or an overshoot", red=False))
    cams = [str(bt.get("camera", "")).lower() for bt in board.plan]
    if cams and all(c in ("", "locked", "static", "none") for c in cams):
        out.append(Issue("plan", None, "the camera never moves - add a push-in, drift or parallax", red=False))
    groups = {}
    for bt in board.plan:
        if bt.get("group"):
            groups.setdefault(bt["group"], []).append(float(bt["t"][0]))
    for g, starts in groups.items():
        st = sorted(starts)
        if any(b - a < 0.03 for a, b in zip(st, st[1:])):
            out.append(Issue("plan", None, f"group '{g}': members start together - stagger them 30-80 ms apart", red=False))
    return out


CRITICS = [plan_critic, quality_critic, promise_critic, style_critic, hotword_critic]


def _apply_fix(board, issue, stage):
    for k, v in issue.fix.items():
        if k in stage.owns or k == "amount":
            key = k if k != "amount" else f"{stage.name}.amount"
            cur = board.params.get(key, 1.0)
            board.params[key] = cur * v if isinstance(cur, (int, float)) else v


def run_plan(stages, order, board, critics=CRITICS, retries=3, bundles=(), log=print):
    """Run `order` (rung numbers and/or stage names) one step at a time; `bundles` lists groups that run together.

    Non-rung stages (builder, lighting, style, graphic, skill) run when a step needs them (`needs`), in the order given
    to `stages`. Returns the board; its `trace` records every step, metric, message and correction."""
    by = {s.name: s for s in stages}
    by_rung = {s.rung: s for s in stages if s.rung}
    seq = []
    for o in order:
        st = by_rung.get(o) if isinstance(o, int) else by.get(o)
        if st is None:
            log(f"process: rung {o} has no stage in this shot, skipped"); continue
        seq.append(st)

    def expand(st, acc):
        for n in st.needs:
            if n in by and n not in board.done and by[n] not in acc:
                expand(by[n], acc)
        if st not in acc:
            acc.append(st)
        return acc

    steps, used = [], set()
    for st in seq:
        if st.name in used:
            continue
        grp = next((b for b in bundles if st.name in b), None)
        members = [by[n] for n in grp] if grp else [st]
        step = []
        for m in members:
            for x in expand(m, []):
                if x.name not in used:
                    step.append(x); used.add(x.name)
        steps.append(step)

    snaps = []           # snaps[i]: the board just before step i
    i, rewinds = 0, 0
    while i < len(steps):
        step = steps[i]
        if len(snaps) <= i:
            snaps.append(board.snapshot())
        before = _measure(board)
        back = None
        for attempt in range(retries + 1):
            t0 = time.time()
            prev = None if board.img is None else board.img.copy()
            for st in step:
                st.run(board)
            board.metrics = _measure(board)
            board.notes["_before"] = before
            board.notes["_diff"] = 1.0
            if prev is not None and board.img is not None and prev.shape == board.img.shape:
                f = (lambda a: a.astype(np.float32) / 255) if prev.dtype == np.uint8 else (lambda a: a.astype(np.float32))
                board.notes["_diff"] = float(np.abs(f(prev) - f(board.img)).mean())
            final = i == len(steps) - 1
            issues = [x for c in critics for x in c(board, step, by, final=final)]
            reds = [x for x in issues if x.red and x.owner]
            board.trace.append({"step": [s.name for s in step], "rungs": [s.rung for s in step if s.rung],
                                "attempt": attempt, "secs": round(time.time() - t0, 2),
                                "issues": [x.as_dict() for x in issues],
                                "metrics": {k: round(v, 4) for k, v in (board.metrics or {}).items()}})
            log(f"process: {'+'.join(s.name for s in step)} try {attempt + 1}: " +
                (", ".join(f"[{x.critic}->{x.owner}] {x.text}" for x in issues) or "clean"))
            if not reds or attempt == retries:
                break
            for x in reds:      # every red issue goes to the stage that owns the fix, with the fix
                board.tell(x.critic, x.owner, x.text, x.fix)
                _apply_fix(board, x, by[x.owner])
                if by[x.owner] not in step:
                    j = next((k for k in range(i) if by[x.owner] in steps[k]), None)
                    if j is not None:
                        back = j if back is None else min(back, j)
            if back is not None and rewinds < retries:
                break           # the fix belongs to an earlier step: go back there and rebuild from it
            back = None
            board.restore(snaps[i])
        if back is not None and rewinds < retries:
            rewinds += 1
            log(f"process: going back to step {back + 1} ({'+'.join(s.name for s in steps[back])}) to apply the fix")
            board.restore(snaps[back]); del snaps[back + 1:]
            i = back
            continue
        i += 1
    return board


def save_trace(board, path):
    with open(path, "w") as f:
        json.dump({"done": board.done, "params": {k: v for k, v in board.params.items() if isinstance(v, (int, float, str))},
                   "messages": board.messages, "trace": board.trace}, f, indent=1)
