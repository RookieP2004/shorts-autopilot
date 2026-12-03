"""2026-12-03-a: "Does your brain decide before you do?" (deep-question, question hook). Lane: philosophy and God (free will).
Ved's role: project planner. He lays out the "project plan" of a single decision in milliseconds on a Gantt board
(BRAIN SIGNAL / YOU DECIDE / WRIST MOVES), clipboard in hand.
Explain mode: story (one experiment told as a mini-film with a twist).
Styles mixed: a NATIVE three.js 3D world (1080x1920, 30 fps, one moving camera) of a 1983 brain lab whose style morphs inside
the picture: warm real lab -> navy blueprint where the readiness-potential trace climbs as a glowing line in mid-air -> real
again with Ved as a lit lip-synced standee; a second stretch of the same world morphs into a violet "noise" grid where
random jittery traces drift until one crosses a red threshold. Lab plates with Ved + a volunteer, a cream Gantt board,
hud chip, stamps, honesty tags, the RS-03 Balance look, the comic beat.
Facts (verified 2026-12-03; sources in meta):
- Libet, Gleason, Wright & Pearl 1983 (Brain 106:623): volunteers flexed the wrist whenever they wished and reported the
  position of a revolving spot on a clock at the moment of their urge (W). Readiness-potential onset preceded W by
  about 350 ms on average (type II series), by at least ~150 ms.
- Popular reading: "unconscious processes precede and determine our intentional actions" -> "free will is an illusion".
- Schurger, Sitt & Dehaene 2012 (PNAS): an accumulator model; when the urge is weak the moment of threshold crossing is
  "largely determined by spontaneous subthreshold fluctuations"; averaging such noise looks like a slow build-up.
- Maoz et al. 2019 (eLife): in a $1000-donation task to non-profit organizations, RPs appeared for arbitrary decisions but
  "were strikingly absent for deliberate ones".
Run: python jobs/2026-12-03-a/build_job.py   (after world/timing.json exists it fills in the world offsets)
"""
import json, os, sys
sys.path.insert(0, os.getcwd())

ID = "2026-12-03-a"
J = f"jobs/{ID}/"
A = J + "assets/"
TIMING = J + "world/timing.json"
WORLD = A + "world.mp4"
WORLD_SCENES = [1, 2, 3, 4, 5, 8, 9]   # scenes played from the one continuous native 3D world clip
offs = {}
if os.path.exists(TIMING):
    tm = json.load(open(TIMING))
    acc = 0.0
    for i in WORLD_SCENES:
        offs[i] = round(acc, 4)
        acc += tm["dur"][i]

OUT = {"volunteer": {"skin": "#d9a37e", "hair": ["#3a2418", "short"], "top": ["#c46a2a", "shirt"],
                     "bottom": ["#3b4a6b", "trousers"], "shoes": "#2a1a12"}}


def plate(name, blur=0, **k):
    return {"type": "image", "path": A + f"plate_{name}.png", "x": 0.5, "y": 0.5, "w": 1.0, "enter": "none", "blur": blur, **k}


def world(i, **k):
    return {"type": "video", "path": WORLD, "from": offs.get(i, 0.0), "x": 0.5, "y": 0.5, "w": 1.0, "h": 1.0, "enter": "none", **k}


def txt(t, y, size=92, **k):
    return {"type": "text", "text": t, "font": "display", "x": 0.5, "y": y, "size": size, "max_w": 0.88,
            "stroke": "#0b0f12", "stroke_width": 7, **k}


def hud(label, tone, at=0.4, y=0.13, **k):
    return {"type": "hud", "label": label, "x": 0.5, "y": y, "at": at, "enter": "pop", "sfx": "click",
            "sfx_gain": 0.5, "tone": tone, "indian": False, **k}


def tag(t, y=0.2, at=0.5, x=0.5, **k):
    return {"type": "tag", "text": t, "x": x, "y": y, "at": at, "size": 50, **k}


class _Dummy:
    def place(self, *a, **k):
        return {"x": 0.5, "y": 0.68, "h": 0.4}


def stage():
    from autopilot.stage import Stage
    return Stage(A + "plate_lab_wide.json") if os.path.exists(A + "plate_lab_wide.json") else _Dummy()


def ved_at(wx, wy, acting, **k):
    p = stage().place(wx, wy, "ved")
    return {"type": "character", "id": "ved", "pose": acting[0][0], "x": p["x"], "y": p["y"], "h": p["h"], "enter": "none",
            "acting": acting, "allow_outside_safe": True, **k}


def person(who, wx, wy, acting, **k):
    p = stage().place(wx, wy, "extra")
    return {"type": "character", "id": "extra", "pose": acting[0][0], "x": p["x"], "y": p["y"], "h": p["h"],
            "enter": "none", "acting": acting, "talk": False, "rig_args": {"outfit": OUT[who]}, "allow_outside_safe": True, **k}


def close_ved(acting, **k):
    return {"type": "character", "id": "ved", "pose": acting[0][0], "x": 0.5, "y": 0.8, "h": 1.06, "enter": "none",
            "acting": acting, "ground": False, "allow_outside_safe": True, **k}


# the planner's board: the "project plan" of one decision, in milliseconds (cream card, plain ASCII)
def gantt():
    x0, x1 = 170, 560          # -600 ms .. +50 ms
    X = lambda ms: x0 + (ms + 600) / 650 * (x1 - x0)
    rows = [("BRAIN SIGNAL", -550, "#3b82c4", "-550"), ("YOU DECIDE", -200, "#2e9e5b", "-200"), ("WRIST MOVES", 0, "#e0a325", "0")]
    s = ("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 600 430'>"
         "<rect x='6' y='6' width='588' height='418' rx='22' fill='#f6eedb' stroke='#d6c29a' stroke-width='5'/>"
         "<text x='300' y='58' font-family='Anton, sans-serif' font-size='40' text-anchor='middle' fill='#2b2118'>PROJECT: ONE DECISION</text>"
         "<text x='300' y='92' font-family='DM Sans, sans-serif' font-size='22' text-anchor='middle' fill='#6b5a44'>TIME BEFORE THE MOVE (MILLISECONDS)</text>")
    for k in range(0, 7):
        xx = X(-600 + k * 100)
        s += f"<line x1='{xx:.0f}' y1='112' x2='{xx:.0f}' y2='372' stroke='#d9cbb0' stroke-width='2'/>"
    for j, (lab, ms, col, num) in enumerate(rows):
        y = 140 + j * 80
        s += (f"<text x='24' y='{y + 30}' font-family='Anton, sans-serif' font-size='26' fill='#2b2118'>{lab}</text>"
              f"<rect x='{X(ms):.0f}' y='{y}' width='{X(40) - X(ms):.0f}' height='44' rx='10' fill='{col}'/>"
              f"<text x='{X(ms) + 10:.0f}' y='{y + 32}' font-family='Anton, sans-serif' font-size='26' fill='#ffffff'>{num}</text>")
    s += (f"<line x1='{X(0):.0f}' y1='112' x2='{X(0):.0f}' y2='380' stroke='#c0392b' stroke-width='5'/>"
          f"<text x='{X(-550):.0f}' y='404' font-family='DM Sans, sans-serif' font-size='22' fill='#3b82c4'>350 MS HEAD START</text>"
          "</svg>")
    return s


CLIP = ("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 240 320'>"
        "<rect x='10' y='24' width='220' height='290' rx='16' fill='#8a5a2b'/>"
        "<rect x='28' y='48' width='184' height='250' rx='6' fill='#fbf6ea'/>"
        "<rect x='82' y='10' width='76' height='40' rx='10' fill='#9aa3ad'/>"
        + "".join(f"<rect x='44' y='{78 + i * 34}' width='{[120, 150, 90, 140, 110, 130][i]}' height='12' rx='5' fill='{c}'/>"
                  for i, c in enumerate(['#3b82c4', '#3b82c4', '#2e9e5b', '#e0a325', '#cbbd9c', '#cbbd9c']))
        + "<path d='M150 230 l18 18 l34 -40' stroke='#2e9e5b' stroke-width='10' fill='none' stroke-linecap='round'/></svg>")

S = []
# 0. hook at frame 0: the question, Ved close in the lab with his clipboard
S.append({"say": "Your brain picks *before* you do.",
          "caption_y": 0.74,
          "camera": {"keys": [{"t": 0, "zoom": 1.0, "focus": [0.5, 0.5]}, {"t": 2.4, "zoom": 1.1, "focus": [0.5, 0.46]}]},
          "layers": [plate("lab_close", blur=10, keys=[{"t": 0, "scale": 1.08}, {"t": 2.6, "scale": 1.18}]),
                     close_ved([["surprised", 0], ["explain", 1.0]], x=0.6, y=0.95, h=0.9),
                     {"type": "image", "svg": CLIP, "x": 0.24, "y": 0.6, "w": 0.2, "enter": "none",
                      "keys": [{"t": 0, "rot": -10, "y": 0.6}, {"t": 2.4, "rot": -4, "y": 0.58}]},
                     txt("YOUR BRAIN DECIDES *FIRST?*", 0.15, 120, enter="none")]})
# 1-5. the native 3D world: the 1983 lab -> blueprint, the signal climbs in mid-air -> real, Ved's standee
S.append({"say": "Nineteen eighty-three. Benjamin Libet wires up volunteers.",
          "caption": "1983. Benjamin Libet wires up volunteers.",
          "caption_y": 0.76, "layers": [world(1), tag("PROVEN: LIBET ET AL., 1983", y=0.15, at=0.4, sfx="type", sfx_gain=0.6)]})
S.append({"say": "Flick your wrist anytime. Watch the fast *clock*.",
          "transition": "cut", "caption_y": 0.76, "layers": [world(2, sfx="whoosh", sfx_gain=0.7)]})
S.append({"say": "Note where the dot was when you *decided*.",
          "transition": "cut", "caption_y": 0.76, "layers": [world(3)]})
S.append({"say": "But a brain signal was already *climbing*,",
          "transition": "cut", "caption_y": 0.76, "layers": [world(4, sfx="sweep", sfx_gain=0.8), tag("EEG: READINESS POTENTIAL", y=0.15, at=0.3)]})
S.append({"say": "about *three hundred fifty* milliseconds earlier.",
          "caption": "about *350 milliseconds* earlier.",
          "transition": "cut", "caption_y": 0.76,
          "layers": [world(5), hud("brain's head start", "blue", at=0.3, y=0.15, suffix=" ms", steps=[[0.3, 0], [1.6, 350]])]})
# 6. the planner's Gantt board: brain first, you second; the headlines
S.append({"say": "Brain first, *you* second. Headlines: free will is *dead*.",
          "caption_y": 0.78,
          "camera": {"keys": [{"t": 0, "zoom": 1.0, "focus": [0.5, 0.5]}, {"t": 3.6, "zoom": 1.08, "focus": [0.5, 0.45]}]},
          "layers": [plate("lab_wide", blur=6, keys=[{"t": 0, "scale": 1.04}, {"t": 3.8, "scale": 1.1}]),
                     person("volunteer", -0.55, 0.9, [["idle", 0], ["surprised", 2.4]]),
                     ved_at(0.6, 0.3, [["explain", 0], ["point", 0.5], ["serious", 2.4]]),
                     {"type": "image", "svg": gantt(), "x": 0.5, "y": 0.2, "w": 0.7, "enter": "none", "sfx": "paper",
                      "keys": [{"t": 0, "y": 0.5, "rot": -8, "opacity": 0}, {"t": 0.4, "y": 0.2, "rot": -1.5, "opacity": 1, "ease": "back"},
                               {"t": 3.8, "y": 0.195, "rot": -0.5}]},
                     {"type": "stamp", "text": "FREE WILL: DEAD?", "tone": "red", "angle": -8, "size": 64, "x": 0.5,
                      "y": 0.36, "at": 2.5, "sfx": "thud"}]})
# 7. comic beat: Ved side-eye cut-away ("huss huss huss": the December 2026 lip-sync trend about grinding away unseen)
S.append({"dur": 1.3, "captions": False,
          "layers": [plate("lab_close", blur=8, keys=[{"t": 0, "scale": 1.15}, {"t": 1.3, "scale": 1.2}]),
                     dict(close_ved([["side_eye", 0]]), acting="none")],
          "beat": {"kind": "side_eye", "at": 0.05, "dur": 1.0, "who": "ved",
                   "text": "my neurons before I 'choose': *huss huss huss*", "text_y": 0.2, "sfx": "scratch"}})
# 8-9. the same world, second stretch: violet noise grid, random traces, one crosses the red line
S.append({"say": "Twist: in twenty twelve, that climb looked like random *noise*,",
          "caption": "Twist: in 2012, that climb looked like random *noise*,",
          "caption_y": 0.76, "layers": [world(8, sfx="glitch", sfx_gain=0.6), tag("THEORY: SCHURGER ET AL., 2012", y=0.15, at=0.5)]})
S.append({"say": "drifting until it crosses a *line*.",
          "transition": "cut", "caption_y": 0.76, "layers": [world(9), tag("NOISE CROSSES THE LINE", y=0.15, at=0.75, sfx="hit", sfx_gain=0.8)]})
# 10. RS-03 Balance: arbitrary pick vs a real $1000 choice
S.append({"say": "In twenty nineteen, choosing which charity gets *a thousand dollars*,",
          "caption": "In 2019, choosing which charity gets *$1,000*,",
          "transition": "zoom", "caption_y": 0.8, "pad": 0.2,
          "layers": [plate("lab_wide", blur=14, keys=[{"t": 0, "scale": 1.18}, {"t": 4.0, "scale": 1.24}]),
                     {"type": "look", "look": "RS-03", "x": 0.5, "y": 0.4, "w": 0.94, "h": 0.66, "at": 0.0,
                      "props": {"title": "BRAIN'S HEAD START", "backdrop": "dim",
                                "left": {"label": "RANDOM PICK", "value": 350, "unit": "ms"},
                                "right": {"label": "$1,000 CHOICE", "value": 0, "unit": "ms"},
                                "verdict": "SIGNAL GONE"}}]})
# 11. Ved close: the signal vanished
S.append({"say": "that early signal *vanished*.",
          "caption_y": 0.76,
          "camera": {"keys": [{"t": 0, "zoom": 1.1, "focus": [0.5, 0.45]}, {"t": 2.0, "zoom": 1.0, "focus": [0.5, 0.5]}]},
          "layers": [plate("lab_screen", blur=6, keys=[{"t": 0, "scale": 1.1}, {"t": 2.2, "scale": 1.18}]),
                     close_ved([["surprised", 0], ["explain", 0.8]], x=0.62, y=0.95, h=0.9),
                     tag("PROVEN: MAOZ ET AL., 2019", y=0.15, at=0.3)]})
# 12. payoff that loops to the hook
S.append({"say": "So free will? *Not* disproven.",
          "caption_y": 0.78,
          "camera": {"keys": [{"t": 0, "zoom": 1.08, "focus": [0.5, 0.48]}, {"t": 2.0, "zoom": 1.0, "focus": [0.5, 0.5]}]},
          "layers": [plate("lab_wide"),
                     person("volunteer", -0.75, 2.2, [["idle", 0], ["happy", 1.0]]),
                     ved_at(0.85, 1.4, [["crossed", 0], ["point", 0.9]]),
                     {"type": "stamp", "text": "NOT DISPROVEN", "tone": "green", "angle": -6, "size": 84, "x": 0.5,
                      "y": 0.2, "at": 0.6, "sfx": "thud"}]})
S.append({"say": "You decided to watch this... *right?*",
          "caption_y": 0.76,
          "camera": {"keys": [{"t": 0, "zoom": 1.0, "focus": [0.5, 0.5]}, {"t": 2.2, "zoom": 1.12, "focus": [0.5, 0.46]}]},
          "layers": [plate("lab_close", blur=8, keys=[{"t": 0, "scale": 1.1}, {"t": 2.4, "scale": 1.2}]),
                     close_ved([["smirk", 0], ["side_eye", 1.3]], x=0.58, y=0.95, h=0.9),
                     txt("YOU *DECIDED*... RIGHT?", 0.14, 110, enter="pop", at=0.2)]})

SRC = ["https://academic.oup.com/brain/article-abstract/106/3/623/271932",
       "https://ui.adsabs.harvard.edu/abs/2012PNAS..109E2904S",
       "https://doaj.org/article/3e3f2d210064457c9629b83612df1bd5",
       "https://www.sciencefocus.com/wellbeing/free-will-neuroscience",
       "https://www.technologyreview.com/2026/04/13/1135162/uri-maoz-does-free-will-exist/amp/"]
job = {"id": ID, "title": "Does your brain decide before you do? 🧠",
       "description": "In 1983 Benjamin Libet had volunteers flick their wrist whenever they liked while watching a fast "
                      "clock, and report when they felt the urge. A brain signal, the readiness potential, started climbing "
                      "about 350 milliseconds before that moment, and headlines declared free will dead. But in 2012 "
                      "Schurger, Sitt and Dehaene showed the climb can come from random neural noise drifting until it "
                      "crosses a threshold, and in 2019 Maoz and colleagues found the early signal was absent when people "
                      "made a real choice (which charity gets $1,000). Free will isn't proven, but Libet didn't disprove it.\n\n"
                      "Sources: Libet et al. 1983, Brain 106:623; Schurger, Sitt & Dehaene 2012, PNAS; Maoz et al. 2019, "
                      "eLife; BBC Science Focus; MIT Technology Review (2026).",
       "tags": ["free will", "Libet experiment", "neuroscience", "philosophy", "readiness potential", "brain", "psychology",
                "consciousness", "explained", "science"],
       "hashtags": ["#philosophy", "#neuroscience"],
       "instagram": {"hashtags": ["#philosophy", "#freewill", "#neuroscience", "#psychologyfacts", "#explained"]},
       "meta": {"format": "deep-question",
                "topic": "does your brain decide before you do: Libet 1983 (wrist flick + fast clock; readiness potential "
                         "~350 ms before the felt urge; 'free will is dead' headlines); twist: Schurger 2012 (the climb can be "
                         "random noise crossing a threshold); Maoz 2019 (the signal is absent for deliberate $1,000 charity "
                         "choices); verdict: not disproven, the viewer decides",
                "hook": "question",
                "idea_source": "viral-shaped (a famous 'impossible' question made simple with one experiment) + unique (the "
                               "twist that reverses the famous result, rarely in Shorts) + trending (free-will research in the "
                               "news in 2026, MIT Technology Review); lane philosophy and God; first deep-question Short",
                "lane": "philosophy and God", "role": "project planner", "explain": "story (one experiment with a twist)",
                "role_visual": "Ved as a project planner: clipboard in hand at the hook, then a cream Gantt board 'PROJECT: ONE "
                               "DECISION' with the timeline in milliseconds (brain signal -550, you decide -200, wrist moves 0)",
                "styles": ["native-3d-world", "style-morph (1983 lab -> blueprint signal -> real -> violet noise grid)",
                           "ved-standee", "lab-plates", "gantt-card", "RS-03", "hud", "stamp", "tag", "comic"],
                "characters": ["ved", "extra"],
                "sources": SRC,
                "humour": {"trend": "'huss huss huss' (Dec 2026 lip-sync trend: grinding away while nobody sees), as a "
                                    "text card only: Ved's neurons working before he 'chooses'",
                           "beat": "side_eye", "scene": 7},
                "claims": [
                    {"claim": "Libet 1983: readiness potential onset preceded the reported urge by ~350 ms on average", "tag": "PROVEN", "source": SRC[0]},
                    {"claim": "volunteers flexed the wrist at will and reported a revolving clock spot's position at the urge", "tag": "PROVEN", "source": SRC[0]},
                    {"claim": "the build-up can be spontaneous noise crossing a threshold (accumulator model)", "tag": "THEORY", "source": SRC[1]},
                    {"claim": "RPs were absent for deliberate $1000 donation choices, present for arbitrary ones", "tag": "PROVEN", "source": SRC[2]},
                    {"claim": "free will is not disproven by Libet-type data; the question stays open", "tag": "THEORY", "source": SRC[3]}]},
       "thumbnail": {"title": "BRAIN DECIDES *FIRST?*", "title_y": 0.2, "title_size": 140, "max_w": 0.95, "blur": 4,
                     "glow": "#7fd0ff", "glow_x": 0.5, "glow_y": 0.5, "glow_strength": 1.1, "bg_saturation": 1.2,
                     "tint": ["#0b1a3a", "#4a1a5a"], "tint_amount": 0.22,
                     "bg": [{"type": "image", "path": A + "plate_lab_wide.png", "x": 0.5, "y": 0.5, "w": 1.15, "enter": "none"}],
                     "fg": [{"type": "character", "id": "ved", "pose": "surprised", "x": 0.62, "y": 0.95, "h": 0.95, "enter": "none",
                             "acting": "none", "talk": False, "ground": False, "allow_outside_safe": True},
                            {"type": "image", "svg": CLIP, "x": 0.22, "y": 0.62, "w": 0.24, "enter": "none", "rotate": -8}]},
       "privacy": "public", "speaker": "ved", "style_override": {"scene_pad": 0.0, "scene_lead": 0.0}, "scenes": S}
json.dump(job, open(J + "job.json", "w"), indent=1, ensure_ascii=False)
print("scenes", len(S), "world offsets", offs)
