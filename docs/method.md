# The method: how every Explainer video is made (owner, permanent, 2026-12-28)

The owner on the Carrington film (jobs/2026-12-25-standard): "Yes yes yes this is the one, this is the way you create a
video ... from now on remember every rule from video to audio ... make videos like this, this way."

This file is the order of work for every video: daily Shorts, bonus Shorts, the weekly long video and special films. It
goes one step at a time, one sub-step at a time and one sub-sub-step at a time. Do not start a step until the step
before it has passed its check. When a step changes in a lasting way, update this file and its rule in the same
commit (Bible, SKILL.md and docs it links to) before doing more work.

Reference build: `jobs/2026-12-25-standard` (build_job.py, timing.py, shots/*.py, shots/cues.py). The film is
private; its voice files stay out of the repo.

Order: 1 Idea and facts -> 2 Script -> 3 Voice (it sets the timing) -> 4 Storyboard -> 5 Shots -> 6 Edit -> 7 Sound ->
8 Checks -> 9 Deliver.

---

## Step 1. Idea and facts

### 1.1 Pick the topic
- 1.1.1 Take it from `channel/memory/ideas.md` and the Bible's formats (complex ideas made simple, a real event, a
  surprising mechanism). Check `log.md` so the idea has not been made already.
- 1.1.2 Name the one mystery the video opens on: something strange that the viewer can see happen ("the telegraph key
  starts tapping by itself").
- 1.1.3 Name the domain (space, money, body, history...), because it chooses Ved's role, the worlds and the sound
  palette (production map, layers L1-L2).

### 1.2 Check the facts
- 1.2.1 Find each fact in a primary or reputable source (agency, journal, museum, the original report). Do this
  before the script, never after.
- 1.2.2 Write every fact with its source and date into the job builder's docstring ("Facts (checked YYYY-MM-DD): ...").
- 1.2.3 Numbers keep their range and source ("up to 2.6 trillion dollars, Lloyd's 2013"). Real money is shown only as
  a number; currency drawn on screen is fictional.
- 1.2.4 Dark topics are told as documentary, never as a how-to. Politics is even-handed (SKILL.md section 1).

### 1.3 Choose the angle
- 1.3.1 Tell it as a story in time order, like a documentary, with at most one flashback ("Eighteen hours earlier...").
- 1.3.2 Plan the turn (the then-vs-now or "it nearly happened again" moment) and the landing (a short, quiet last
  line that ties back to the open, so the video loops).

Check before step 2: every claim in the plan has a source written down.
