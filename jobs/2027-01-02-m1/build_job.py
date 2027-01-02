"""2027-01-02-m1: why mountains are colder although they are closer to the Sun. Experimental ved3d film (owner-requested, not posted).
Facts (checked 2027-01-02): Everest summit, July mean about -19 C / -2 F; Everest 29,032 ft = 5.5 miles; Sun about 93 million miles;
most sunlight reaches the ground, which heats the air from below; rising air expands and cools; average fall about 6.5 C per km
= about 3.5 F per 1,000 ft."""
import json, sys
J = "jobs/2027-01-02-m1/"
V = lambda i: {"type": "video", "path": J + f"assets/shot_s{i:02d}.mp4", "x": .5, "y": .5, "w": 1.0, "h": 1.0, "enter": "none"}
L = [("You climbed closer to the *Sun*.", {}), ("So why are you *freezing*?", {}),
     ("Even in July, Everest's summit averages two below *zero*.", {}),
     ("The Sun is ninety-three million miles *away*.", {}), ("That mountain got you five and a half miles *closer*.", {}),
     ("Basically *nothing*.", {}), ("Most sunlight passes straight *through* the air.", {}),
     ("It heats the *ground*, and the ground heats the air.", {}),
     ("Down here, that air is *squeezed*, like a packed elevator.", {}), ("But as it rises, the crowd spreads *out*.", {}),
     ("Spreading out costs *energy*. So the air cools.", {}),
     ("[slow] Three and a half degrees, every thousand *feet*.", {"role": "reveal"}),
     ("You didn't climb toward the *heater*.", {}), ("You climbed *away* from it.", {"pad": .95})]
H = lambda lab, txt, x, y, at, tone: {"type": "hud", "label": lab, "x": x, "y": y, "at": at, "enter": "pop", "sfx": "none", "tone": tone, "text": txt, "indian": False}
X = {2: [H("EVEREST SUMMIT, JULY", "-2 F", .5, .17, 1.3, "blue")], 3: [H("TO THE SUN", "93,000,000 MI", .5, .17, .8, "gold")],
     4: [H("YOU GOT CLOSER BY", "5.5 MI", .5, .17, 1.1, "blue")], 11: [H("EVERY 1,000 FEET UP", "-3.5 F", .5, .17, .9, "blue")],
     13: [{"type": "stamp", "text": "WRONG WAY", "x": .5, "y": .62, "at": 1.25, "sfx": "stamp"}]}
TRN = {3: "zoomblur", 6: "whip", 8: "push", 10: "zoomblur", 12: "whip"}
timing = "--timing" in sys.argv
sc = []
for i, (say, kw) in enumerate(L):
    s = {"pad": .08, "lead": .04, "say": say, "caption_y": .8, "layers": [] if timing else [V(i)] + X.get(i, []), **kw}
    if i and not timing:
        s["transition"] = TRN.get(i, "cut"); s["sfx"] = "none"
    sc.append(s)
src = ["https://scied.ucar.edu/learning-zone/atmosphere/change-atmosphere-altitude", "https://www.e-education.psu.edu/meteo3/", "https://science.nasa.gov/sun/facts/"]
job = {"id": "2027-01-02-m1", "title": "Closer to the Sun, but freezing? 🏔️", "description": "Mountains are closer to the Sun, so why are they colder? Sunlight mostly passes through the air and heats the ground; the ground heats the air from below. Rising air spreads out, and spreading out costs energy, so it cools: about 3.5 F for every 1,000 feet on average.\n\nSources: UCAR Center for Science Education; Penn State METEO 3; NASA.",
 "tags": ["mountains", "everest", "why is it cold", "atmosphere", "physics", "weather", "science", "explained", "3d animation"], "hashtags": ["#science", "#weather"],
 "instagram": {"hashtags": ["#science", "#mountains", "#everest", "#weather", "#explained"]}, "music": {"volume": .11}, "style_override": {"grade": {"enabled": False}}, "privacy": "private", "speaker": "ved", "scenes": sc,
 "meta": {"format": "myth-bust", "topic": "why mountains are colder", "hook": "contradiction", "idea_source": "viral-shaped", "lane": "nature", "role": "mountaineer", "explain": "analogy demo",
  "role_visual": "a beach holiday on an icy summit", "styles": [], "characters": ["ved"], "sources": src, "overrides": "experimental ved3d branch: full 3D cast, 3D style mixing",
  "humour": {"trend": "timeless dry reaction", "beat": "deadpan", "scene": 5}, "claims": [{"claim": "about 3.5 F per 1,000 ft", "tag": "PROVEN", "source": src[1]}]}}
try: job["meta"]["styles"] = [r[x]["name"] for r in json.load(open("ved3d/films/2027-01-02-m1-summit/plan.json")) for x in ("cast", "world", "finish") if x in r]
except FileNotFoundError: pass
json.dump(job, open(J + "job.json", "w"), indent=1, ensure_ascii=False)
