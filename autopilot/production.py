"""The production map (owner, 2026-12-25): one filtered, multi-layer path from an idea to an uploaded Short.

Ved is the only constant: the same person in every video, but his outfit, his manner and even the way he is drawn
change with the topic and the art style of each beat. No art style is fixed; each beat picks its style from the atlas.

  L1 Idea        -> topic domain, format, the video's mood
  L2 Concept     -> the angle and the hook question
  L3 Script      -> beats (role, purpose, line); given by the writer, or a skeleton for the format
  L4 Art style   -> a style per beat from the atlas: a home style for the topic, smooth moves to near styles while a
                    thought continues, entangled jumps for the hook, twist and payoff (superposition: any style can be
                    reached, with chance growing with its amplitude)
  L5 Ved         -> outfit by topic, manner by mood and beat, drawn / lit by the beat's style
  L6 Shots       -> shot kinds (at least 3 kinds of Ved shot), continuous move or cut
  L7 Transitions -> smooth (morph, match) for near styles in one thought; abrupt (smash, whip) for jumps and twists
  L8 Light       -> the light recipe of the style's light kind + the beat's mood, and the techniques that sell it
  L9 Sound       -> voice, music palette, small sounds, major sounds, transition sounds, silence before the payoff
  L10 Checks     -> the gates the render must pass
  L11 Publish    -> slot time, thumbnail, Reel at the same time

`python -m autopilot plan "<idea>" [--beats beats.json] [--seed N] [--out plan.json]`
"""
import json
import math
import os
import random
import re
import sys

from . import atlas as A
from . import lexicon as L

DOMAINS = {   # topic domain -> (keywords, Ved's wardrobe, music palette, stock moods)
    "medical": ("body heart blood brain cell cells organ disease doctor medicine virus immune sleep gut skin bone dna health "
                "hospital pain drug", "labcoat,stethoscope,badge", "wonder", ("Tender", "Awe")),
    "engineering": ("bridge engine machine build factory robot rocket electricity power circuit car plane train material "
                    "engineer construction gear", "hardhat,hivis", "upbeat", ("Kinetic", "Elegant")),
    "space": ("space planet star galaxy black hole orbit moon mars sun universe astronaut light-year cosmic",
              "headset", "wonder", ("Awe", "Dreamlike")),
    "money": ("money price inflation bank stock market economy tax wealth debt cost dollar rich poor salary business company "
              "trade", "blazer", "lofi", ("Mischievous", "Elegant")),
    "history": ("history war empire ancient king queen century medieval roman egypt revolution titanic invention 19",
                "scarf", "doc", ("Tense", "Awe")),
    "dark": ("scam crime cartel mafia smuggling smuggle laundering launder hacker heist murder secret conspiracy fraud drug trade",
             "trench", "night", ("Tense", "Eerie")),
    "physics": ("physics quantum atom energy gravity light speed time heat sound wave relativity magnet",
                "goggles", "wonder", ("Awe", "Kinetic")),
    "tech": ("ai computer internet phone app algorithm code software chip data wifi microwave screen", "headset",
             "upbeat", ("Kinetic", "Playful")),
    "nature": ("animal ocean tree forest plant bird fish weather volcano earthquake insect cat dog shark",
               "jacket,goggles", "folk", ("Playful", "Awe")),
    "mind": ("psychology brain habit memory dream fear happiness philosophy identity free will god meaning mind ship",
             "scarf", "ambient", ("Dreamlike", "Tender")),
    "everyday": ("food coffee sugar sleep shopping city traffic school work", "", "lofi", ("Playful", "Mischievous")),
}
FORMATS = {"what-if": r"\bwhat if\b", "true-story": r"\b(true story|the man who|the woman who|how .* survived)\b",
           "myth": r"\b(myth|actually|really|lie|wrong)\b", "dark-file": r"\b(scam|cartel|mafia|laundering|heist)\b",
           "question": r"\?|\b(why|how|is it|can you|are you)\b"}
SKELETON = [("hook", "hook"), ("setup", None), ("mechanism", "mechanism"), ("mechanism", "process"), ("twist", "twist"),
            ("payoff", "payoff")]
STATUS_W = {"house": 1.0, "adapt": 0.8, "study": 0.45, "needs-skill": 0.3, "low-fit": 0.15, "excluded": 0.0}
CHARSTYLE = {"painted": "ink", "layered-paper": "riso", "film-archival": "film", "flat-graphic": None, "physical-3d": None,
             "emissive": None, "dream": None}
VED_DRAWN = {"physical-3d": "2.5D rig shaded by the set's key, contact shadow on its floor",
             "emissive": "2.5D rig lit from one side by the glow's colour",
             "dream": "rig with a soft glow, colours pushed to the dream palette",
             "flat-graphic": "flat vector with the style's tinted drop shadow"}
VED_SHOTS = ["wide", "medium", "close", "walk", "back", "low", "high"]
SMALL_SFX = {"Data & Diagrams": "tick", "Type & Motion Graphics": "pop", "Screens & Tech": "click", "Paper & Print": "paper",
             "Paint & Ink": "marker", "Cinema & Archive": "projector", "Clay & Miniatures": "pop",
             "Glass, Metal & Matter": "chime", "Light & Atmosphere": "swoosh_soft", "Nature & Science": "bubbles",
             "Places & Architecture": "footsteps", "Craft & Textile": "slide", "Surreal & Dream": "chime"}


def _dist(a, b):
    la1, lo1, la2, lo2 = map(math.radians, (a["lat"], a["lon"], b["lat"], b["lon"]))
    c = math.sin(la1) * math.sin(la2) + math.cos(la1) * math.cos(la2) * math.cos(lo1 - lo2)
    return math.degrees(math.acos(max(-1.0, min(1.0, c))))


def amplitude(a, b):
    """superposition weight between two styles: similarity from the globe + the entangled bond"""
    return 0.6 * max(0.0, math.cos(math.radians(_dist(a, b)))) + 0.4 * (1.0 if b["id"] in a["entangled"] else 0.0)


def idea_layer(idea):
    words = " " + re.sub(r"[^a-z0-9 ]", " ", idea.lower()) + " "
    words = " " + " ".join(w[:-1] if w.endswith("s") and len(w) > 3 else w for w in words.split()) + " " + words
    sc = {d: sum(1 for w in v[0].split() if f" {w} " in words) for d, v in DOMAINS.items()}
    order = ["dark"] + [d for d in DOMAINS if d != "dark"]          # dark files win ties: they need the documentary rules
    dom = max(order, key=lambda d: sc[d]) if max(sc.values()) else "everyday"
    fmt = next((f for f, rx in FORMATS.items() if re.search(rx, idea.lower())), "explainer")
    return {"idea": idea, "domain": dom, "format": fmt, "mood": DOMAINS[dom][3][0], "alt_mood": DOMAINS[dom][3][1]}


def concept_layer(L1):
    q = L1["idea"].strip()
    hook = q if q.endswith("?") else f"Why does nobody tell you this about {q.rstrip('.')}?"
    return {"angle": {"what-if": "follow the idea to its wildest end, then check it with real numbers",
                      "true-story": "tell it as a story with one person at the centre",
                      "myth": "state the myth, break it with evidence, give the real answer",
                      "dark-file": "documentary, how it works and how it fails; never a how-to",
                      "question": "one concrete analogy that makes the hard part easy",
                      "explainer": "one concrete analogy that makes the hard part easy"}[L1["format"]],
            "hook_question": hook}


def script_layer(L1, beats=None):
    if beats:
        out = []
        for i, b in enumerate(beats):
            role = b.get("role") or ("hook" if i == 0 else "payoff" if i == len(beats) - 1 else "mechanism")
            out.append({"role": role, "purpose": b.get("purpose") or role, "line": b.get("line", ""),
                        "mood": b.get("mood")})
        return out
    first = {"medical": "science", "engineering": "mechanism", "space": "space", "money": "money", "history": "history",
             "dark": "dark", "physics": "science", "tech": "tech", "nature": "wonder", "mind": "story", "everyday": "people"}
    return [{"role": r, "purpose": p or first[L1["domain"]], "line": "", "mood": None} for r, p in SKELETON]


def style_layer(L1, beats, atlas, seed=7, recent=()):
    rng = random.Random(seed)
    by = {s["id"]: s for s in atlas["styles"]}
    dom_words = DOMAINS[L1["domain"]][0]
    pool = [s for s in atlas["styles"] if STATUS_W.get(s["status"], 0) > 0 and s["id"] not in recent]

    def fit(s, beat):
        t = " ".join([s["name"], s.get("category", ""), s["text"]]).lower()
        dom = sum(1 for w in dom_words.split() if w in t)
        return (2.0 * (beat["purpose"] in s["purposes"]) + 1.0 * min(dom, 3) +
                0.8 * (s["mood"] in DOMAINS[L1["domain"]][3]) + 1.5 * STATUS_W[s["status"]] -
                1.2 * ("country outlines" in s.get("note", "")))          # our rule: never draw country outlines

    home = max(pool, key=lambda s: fit(s, {"purpose": beats[1]["purpose"] if len(beats) > 1 else beats[0]["purpose"]})
               + 0.6 * (s["source"] in ("houselook", "house", "reelsmith")) + 0.5 * (s["dim"] == "3D") + rng.random() * 0.4)
    chosen, why = [], []
    for i, b in enumerate(beats):
        prev = chosen[-1] if chosen else None
        if i == 1 or (prev is None and b["role"] not in ("hook",)):
            pick, reason = home, "home style for the topic"
        elif prev and b["role"] in ("setup", "mechanism") and (i < 2 or beats[i - 1]["role"] in ("setup", "mechanism")):
            cands = [by[x] for x in prev["near"] if x in by and by[x] in pool] or [home]
            used = {c["id"] for c in chosen}
            cands = sorted(cands, key=lambda s: -(fit(s, b) + rng.random() - 2.0 * (s["id"] in used)))
            pick, reason = cands[0], f"near {prev['name']}: the thought continues, so the look flows on"
        else:
            base = prev or home
            ent = [by[x] for x in base["entangled"] if x in by and by[x] in pool]
            def on_topic(s):                                   # a jump still has to be about the topic or the beat
                t = " ".join([s["name"], s.get("category", ""), s["text"]]).lower()
                return b["purpose"] in s["purposes"] or sum(1 for w in dom_words.split() if w in t) >= 1
            jump_pool = [s for s in pool if on_topic(s)] or pool
            far = sorted(jump_pool, key=lambda s: -(fit(s, b) * (0.4 + amplitude(base, s)) + rng.random() * 0.6))[:12]
            ent = [s for s in ent if on_topic(s)]
            cands = ent + far
            cands = sorted(cands, key=lambda s: -(fit(s, b) + 1.2 * (s in ent) + rng.random() * 0.5))
            pick = cands[0]
            reason = (f"entangled with {base['name']}: a contrast jump for the {b['role']}" if pick in ent
                      else f"superposition jump for the {b['role']} (amplitude {amplitude(base, pick):.2f})")
        if any(pick is c for c in chosen[-1:]) and b["role"] not in ("setup", "mechanism"):
            alt = [by[x] for x in pick["entangled"] if x in by]
            pick = alt[0] if alt else pick
        chosen.append(pick)
        why.append(reason)
    from collections import Counter
    good = [s for s in pool if s["status"] in ("house", "adapt", "study") and "country outlines" not in s.get("note", "")]
    for _ in range(2):
        # house rules: at least 3 families, a 3D beat and a 2D beat
        fams = {c["continent"] for c in chosen}
        need3d = not any(c["dim"] == "3D" for c in chosen)
        need2d = not any(c["dim"] == "2D" for c in chosen)
        if len(fams) < 3 or need3d or need2d:
            used_src = Counter(c["source"] for c in chosen)
            for i in range(len(chosen) - 2, 0, -1):
                if chosen[i] is home:
                    continue
                want = "3D" if need3d else "2D" if need2d else None
                alt = [s for s in good if s["continent"] not in fams and (want is None or s["dim"] == want)
                       and beats[i]["purpose"] in s["purposes"] and s not in chosen]
                if alt:
                    chosen[i] = max(alt, key=lambda s: fit(s, beats[i]) - 0.5 * used_src[s["source"]] + rng.random() * 0.3)
                    why[i] = "swapped in to keep 3 style families and both 2D and 3D"
                    break
        # variety across the repos: no source gives more than 3 beats, no style twice
        for src, n in Counter(c["source"] for c in chosen).items():
            while n > 3:
                ks = [k for k in range(len(chosen)) if chosen[k]["source"] == src and chosen[k] is not home
                      and beats[k]["role"] in ("setup", "mechanism")]
                if not ks:
                    break
                i = ks[-1]
                alt = [by[x] for x in chosen[i]["near"] + chosen[i]["entangled"] if x in by and by[x]["source"] != src
                       and by[x] in good and by[x] not in chosen]
                if not alt:
                    break
                chosen[i] = max(alt, key=lambda s: fit(s, beats[i]))
                why[i] = f"near the planned look, from another repo for variety ({A.SOURCES[chosen[i]['source']]['title']})"
                n -= 1
        for i in range(1, len(chosen)):
            if any(chosen[i] is chosen[k] for k in range(i)):
                alt = [by[x] for x in chosen[i]["near"] if x in by and by[x] in good and by[x] not in chosen]
                if alt:
                    chosen[i] = alt[0]
                    why[i] = "a near neighbour, so no look repeats"
    # owner 2026-12-09: the island town (or the night set / case-file desk for dark topics) is our own base for place,
    # people and Ved; it comes back in every Short, converted into another style by the treatment nearest the beat's style
    base_id = {"dark": "houselook:night", "history": "houselook:casefile"}.get(L1["domain"], "houselook:town")
    if not any(c["id"] in ("houselook:town", "houselook:night", "houselook:casefile") for c in chosen) and base_id in by:
        i = max(range(len(beats)), key=lambda k: (beats[k]["role"] == "payoff") * 2 + (beats[k]["purpose"] in ("place", "people", "story")))
        planned = chosen[i]
        treats = [s for s in atlas["styles"] if s["source"] == "house"]
        if L1["domain"] == "dark":
            fitting = [t for t in treats if "dark" in t["purposes"]]
        else:
            fitting = [t for t in treats if t["mood"] == beats[i]["mood"] or beats[i]["purpose"] in t["purposes"]] or treats
        tr = min(fitting, key=lambda t: _dist(planned, t))
        ok = tr["continent"] == planned["continent"] or _dist(planned, tr) < 40
        chosen[i] = dict(by[base_id], treat=tr["slug"] if ok else None, echo=planned["name"])
        why[i] = (f"back to our own base ({by[base_id]['name']})" +
                  (f", re-styled with the {tr['slug']} treatment to echo {planned['name']}" if chosen[i]["treat"] else ""))
    return chosen, why, home


def ved_layer(L1, beat, style):
    wear = DOMAINS[L1["domain"]][1]
    mood = beat.get("mood") or style["mood"]
    energy = {"Kinetic": 1.0, "Playful": 0.9, "Mischievous": 0.85, "Awe": 0.55, "Elegant": 0.5, "Tense": 0.4,
              "Tender": 0.35, "Quiet": 0.3, "Dreamlike": 0.35, "Eerie": 0.3}.get(mood, 0.6)
    if beat["role"] in ("hook", "twist"):
        energy = max(energy, 0.85)                       # the hook and the twist always land with energy
    expr = {"hook": "surprised", "twist": "surprised", "payoff": "smirk", "setup": "smile"}.get(beat["role"], "neutral")
    return {"wear": wear, "manner": {"energy": energy, "calm": round(1 - energy, 2), "expr": expr},
            "drawn_as": CHARSTYLE.get(style["light"]) or VED_DRAWN.get(style["light"], "flat vector, lit like the shot"),
            "treat": style["slug"] if style["source"] == "house" else style.get("treat"),
            "note": "same Ved (face, quiff, beard, gold pencil); outfit and manner follow the topic and the style"}


def shots_layer(beats, styles):
    kinds = []
    plan = []
    for i, (b, s) in enumerate(zip(beats, styles)):
        if b["role"] == "hook":
            k = "close" if s["dim"] != "3D" else "low"
        elif b["role"] == "payoff":
            k = "medium"
        elif b["role"] == "twist":
            k = "close"
        else:
            k = [x for x in ("wide", "walk", "back", "high", "medium") if x not in kinds][:1] or ["wide"]
            k = k[0]
        kinds.append(k)
        nxt = styles[i + 1] if i + 1 < len(styles) else None
        continuous = bool(nxt) and nxt["continent"] == s["continent"] and beats[i + 1]["role"] in ("setup", "mechanism")
        plan.append({"ved_shot": k, "camera": {"wide": "slow push in", "walk": "track with Ved", "back": "over the shoulder, "
                     "rack focus to the subject", "high": "crane down", "low": "low hero, slight push", "close": "punch in",
                     "medium": "drift and parallax"}[k], "continuous_into_next": continuous})
    return plan


def transition_layer(beats, styles, shots):
    out = []
    for i in range(len(styles) - 1):
        a, b = styles[i], styles[i + 1]
        d = _dist(a, b)
        role = beats[i + 1]["role"]
        if role in ("twist",) or (role == "payoff" and d > 60):
            t = {"kind": "abrupt", "engine": "cut", "name": "smash cut", "sound": "boom", "gap": 0.25}
        elif shots[i]["continuous_into_next"] or d < 30:
            t = {"kind": "smooth", "engine": "morph", "name": "morph / match cut", "sound": "swoosh_soft"}
        elif d < 75:
            t = {"kind": "smooth", "engine": "luma" if a["dim"] != b["dim"] else "zoomblur", "name": "luma wipe / zoom blur",
                 "sound": "whoosh"}
        elif b["id"] in a["entangled"]:
            t = {"kind": "abrupt", "engine": "whip", "name": "whip pan (entangled jump)", "sound": "whoosh"}
        else:
            t = {"kind": "bridge", "engine": "push", "name": "push with a sound bridge (J-cut)", "sound": "riser",
                 "lead": 0.3}
        t["globe_distance"] = round(d, 1)
        out.append(t)
    return out


def light_layer(beat, style, lex):
    rec = dict(lex["light_recipes"][style["light"]])
    rec["kind"] = style["light"]
    rec["mood"] = lex["mood_light"].get(beat.get("mood") or style["mood"], "")
    t = (style["name"] + " " + style["text"]).lower()
    tech = []
    if style["dim"] == "3D":
        tech += ["Soft shadows", "Ambient occlusion"]
    if style["light"] == "emissive" or "neon" in t or "glow" in t:
        tech.append("Emission + bloom")
    if any(w in t for w in ("fog", "mist", "beam", "ray", "haze", "spotlight")) or style["mood"] in ("Awe", "Eerie"):
        tech.append("Volumetric lighting")
    if any(w in t for w in ("water", "river", "wet", "rain", "mirror", "puddle", "flow")):
        tech += ["Planar reflection", "Flow map"]
    if any(w in t for w in ("tree", "branch", "root", "nerve", "forest")):
        tech.append("Fractal trees")
    if any(w in t for w in ("spark", "dust", "particle", "cash", "crowd", "snow", "firefl")):
        tech.append("Particle system")
    if any(w in t for w in ("terrain", "clay", "bark", "rock", "skin", "planet", "marble", "cell")):
        tech += ["Displacement mapping", "Procedural textures"]
    if style["dim"] == "2D":                              # flat styles take only the glow and particle effects
        tech = [x for x in tech if x in ("Emission + bloom", "Particle system")]
    rec["techniques"] = list(dict.fromkeys(tech))
    return rec


def sound_layer(L1, beats, styles, trans):
    cues = []
    for i, (b, s) in enumerate(zip(beats, styles)):
        small = SMALL_SFX.get(s["continent"], "pop")
        major = {"hook": "braam", "twist": "boom", "payoff": "riser"}.get(b["role"])
        cues.append({"small": small, "major": major, "transition_in": trans[i - 1]["sound"] if i else None,
                     "silence_before": 0.4 if b["role"] == "payoff" else 0.0})
    return {"voice": "Ved, bm_lewis (never changes)", "music": {"palette": DOMAINS[L1["domain"]][2],
            "note": "the channel's key and tempo family stay; the palette follows the topic and mood",
            "duck_under_voice_db": -10}, "per_beat": cues,
            "mix": "voice first (~-14 LUFS), music ducked 8-12 dB, small sounds just audible, major sounds on stressed words"}


def plan(idea, beats=None, seed=7, recent=()):
    atlas, lex = A.load(), L.load()
    L1 = idea_layer(idea)
    L2 = concept_layer(L1)
    L3 = script_layer(L1, beats)
    for b in L3:
        b["mood"] = b.get("mood") or (L1["alt_mood"] if b["role"] in ("twist", "payoff") else L1["mood"])
    styles, why, home = style_layer(L1, L3, atlas, seed=seed, recent=recent)
    shots = shots_layer(L3, styles)
    trans = transition_layer(L3, styles, shots)
    beats_out = []
    for i, (b, s) in enumerate(zip(L3, styles)):
        beats_out.append({**b, "style": {"id": s["id"], "name": s["name"], "source": A.SOURCES[s["source"]]["repo"],
                                         "continent": s["continent"], "dim": s["dim"], "status": s["status"],
                                         "why": why[i]},
                          "ved": ved_layer(L1, b, s), "shot": shots[i], "light": light_layer(b, s, lex),
                          "transition_out": trans[i] if i < len(trans) else None,
                          "hot_words": [w["word"] for w in lex["words"] if s["id"] in w.get("styles", ())
                                        and w["kind"] in ("style", "technique", "lighting", "texture", "camera")][:6]})
    snd = sound_layer(L1, L3, styles, trans)
    for b, c in zip(beats_out, snd["per_beat"]):
        b["sound"] = c
    kinds = {b["shot"]["ved_shot"] for b in beats_out}
    return {"L1_idea": L1, "L2_concept": L2, "home_style": {"id": home["id"], "name": home["name"]}, "beats": beats_out,
            "sound": {k: v for k, v in snd.items() if k != "per_beat"},
            "checks": {"style_families": len({s["continent"] for s in styles}), "has_3d": any(s["dim"] == "3D" for s in styles),
                       "has_2d": any(s["dim"] == "2D" for s in styles), "ved_shot_kinds": len(kinds),
                       "gates": ["director gate (world, style mix, Ved angles)", "autopilot qa sheets", "ears / loudness",
                                 "voice check", "postcheck after upload"]},
            "publish": "autopilot schedule (heatmap time), thumbnail 10 min after publishedAt, Reel at the YouTube time"}


def show(p):
    L1 = p["L1_idea"]
    print(f'IDEA  {L1["idea"]}\n  domain {L1["domain"]} | format {L1["format"]} | mood {L1["mood"]}/{L1["alt_mood"]}')
    print(f'CONCEPT  {p["L2_concept"]["angle"]}\n  hook: {p["L2_concept"]["hook_question"]}')
    print(f'HOME STYLE  {p["home_style"]["name"]} ({p["home_style"]["id"]})')
    for i, b in enumerate(p["beats"]):
        s, v, sh, lt = b["style"], b["ved"], b["shot"], b["light"]
        print(f'\n{i + 1}. {b["role"].upper()} ({b["purpose"]}, {b["mood"]})  {b["line"]}')
        print(f'   style  {s["name"]}  [{s["continent"]}, {s["dim"]}, {s["status"]}]  from {s["source"]}\n          {s["why"]}')
        print(f'   Ved    wear "{v["wear"]}", {v["manner"]["expr"]}, energy {v["manner"]["energy"]}, drawn {v["drawn_as"]}')
        print(f'   shot   {sh["ved_shot"]}, {sh["camera"]}{", continuous into next" if sh["continuous_into_next"] else ""}')
        print(f'   light  {lt["key"]}; shadow: {lt["shadow"]}; mood: {lt["mood"]}; tech: {", ".join(lt["techniques"]) or "-"}')
        print(f'   sound  small {b["sound"]["small"]}, major {b["sound"]["major"] or "-"}'
              f'{", silence " + str(b["sound"]["silence_before"]) + " s before" if b["sound"]["silence_before"] else ""}')
        if b["transition_out"]:
            t = b["transition_out"]
            print(f'   -> {t["kind"]}: {t["name"]} (engine "{t["engine"]}", sfx {t["sound"]}, {t["globe_distance"]} deg apart)')
    print(f'\nSOUND  {p["sound"]["voice"]}; music palette {p["sound"]["music"]["palette"]}; {p["sound"]["mix"]}')
    print(f'CHECKS {p["checks"]}')


def main(argv):
    import argparse
    ap = argparse.ArgumentParser(prog="autopilot plan")
    ap.add_argument("idea")
    ap.add_argument("--beats")
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    beats = json.load(open(a.beats)) if a.beats else None
    p = plan(a.idea, beats, seed=a.seed)
    show(p)
    if a.out:
        json.dump(p, open(a.out, "w"), indent=1, ensure_ascii=False)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
