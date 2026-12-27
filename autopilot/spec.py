"""Load and validate the channel style, characters and a video job."""
import json
import os
import copy

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DEFAULT_STYLE = {
    "canvas": {"w": 1080, "h": 1920, "fps": 30},
    "palette": {"bg1": "#0f172a", "bg2": "#1e293b", "primary": "#f8fafc",
                "accent": "#facc15", "accent2": "#38bdf8", "danger": "#f43f5e",
                "ink": "#0b1020"},
    "background": {"type": "gradient", "colors": ["bg1", "bg2"], "angle": 160,
                   "pattern": "dots", "pattern_color": "#ffffff", "pattern_opacity": 0.05},
    "fonts": {"display": "fonts/Anton-Regular.ttf", "body": "fonts/Poppins-ExtraBold.ttf",
              "light": "fonts/Poppins-SemiBold.ttf"},
    "captions": {"enabled": True, "font": "body", "size": 76, "color": "primary",
                 "highlight": "accent", "stroke": "#000000", "stroke_width": 9,
                 "y": 0.45, "words_per_chunk": 3, "uppercase": True},
    "voice": {"voice": "am_michael", "speed": 1.05, "lang": "en-us"},
    "music": {"enabled": True, "style": "lofi", "key": "A", "scale": "minor", "bpm": 90,
              "progression": [1, 6, 3, 7], "volume": 0.16, "duck": 0.4, "seed": 7},
    "sfx": {"volume": 0.45},
    "transition": {"type": "slide_left", "frames": 8},
    "progress_bar": {"enabled": True, "color": "accent", "height": 10},
    "watermark": {"text": "", "size": 34, "opacity": 0.55, "y": 0.05},
    "grade": {"enabled": False, "shadows": "#1d4a52", "highlights": "#ffb36b", "strength": 0.12, "contrast": 1.06},
    "loudness_lufs": -14,
    "max_duration": 58,
    "safe_zone": {"top": 0.08, "bottom": 0.78, "left": 0.05, "right": 0.86},
    "scene_lead": 0.12,
    "scene_pad": 0.28,
    "youtube": {"categoryId": "24", "privacy": "public", "synthetic_media": False,
                "made_for_kids": False, "default_language": "en",
                "hashtags": ["#shorts"]},
}

ENTER = {"none", "pop", "fade", "slide_up", "slide_down", "slide_left", "slide_right",
         "zoom", "drop", "typewriter", "rise", "slam"}
LOOP = {"none", "bob", "pulse", "shake", "spin", "float", "wiggle"}
LAYER_TYPES = {"character", "text", "shape", "image", "counter", "scene3d", "blender",
               "paper", "marker", "string", "timeline", "lower_third", "chapter", "tag",  # documentary (doc.py)
               "headline", "figures",                                                   # reference-reel style
               "hud", "eqbar", "tracker", "stamp", "optcard", "phone", "crowd", "nodes", "burst",   # night set (night.py)
               "dottext", "bignum", "dateline", "tiles", "tipnum", "clock", "blinds", "flows",       # case file (dossier.py)
               "motion", "look", "video"}                                                                 # Remotion/GSAP/three.js clips (remotion.py)
LOOKS = {"town", "night", "moody"}
MONEY_WORDS = ("\u20b9", "$", "rs", "crore", "lakh")
SHAPES3D = {"box", "sphere", "cylinder", "cone", "plane", "terrain", "person", "tree", "building"}
SHAPES = {"circle", "ring", "rect", "arrow", "line", "burst"}
TRANSITIONS = {"cut", "fade", "slide_left", "slide_up", "zoom", "flash", "whip", "dip", "burn", "paper", "push",
               "morph", "zoomblur", "luma", "auto"}
SFX = {"pop", "whoosh", "ding", "click", "boom", "riser", "scratch", "crickets", "wah", "none",
       "paper", "tape", "marker", "shutter", "type", "thud", "hit", "swoosh_soft", "projector",   # documentary
       "splash", "bubbles", "footsteps", "stomp", "heartbeat", "tick", "slide", "cash", "drone",  # foley kit
       "braam", "stamp", "coin", "register", "glitch", "door", "vibrate", "notify", "error", "success", "lock",  # sound library
       "press", "latch", "ratchet", "chime", "sweep", "hum",
       "crackle", "rain", "spark", "crowd", "wind", "sizzle", "telegraph"}  # mechanisms (Cutaway CC0 set); real ambiences (earshot, ear-checked)
# comedy beats: a short, unexpected moment (see docs/job-spec.md "Beats"). Defaults per kind.
BEATS = {
    "deadpan":    {"dur": 1.3, "sfx": "none",     "music": "cut",  "zoom": 1.55},   # flat stare at camera, arms cross
    "side_eye":   {"dur": 1.1, "sfx": "none",     "music": "cut",  "zoom": 1.55},   # slow side glance
    "smirk":      {"dur": 0.9, "sfx": "none",     "music": "keep", "zoom": 1.3},   # one brow up, half smile
    "freeze":     {"dur": 1.4, "sfx": "scratch",  "music": "cut",  "zoom": 1.05},   # freeze-frame, colour drains
    "zoom_punch": {"dur": 0.5, "sfx": "boom",     "music": "keep", "zoom": 1.28},   # hard snap zoom
    "silence":    {"dur": 1.4, "sfx": "crickets", "music": "cut",  "zoom": 1.0},    # awkward pause
}
FACE_BEATS = {"deadpan", "side_eye", "smirk"}


def scene_beats(s):
    out = list(s.get("beats", []))
    if s.get("beat"):
        out.insert(0, s["beat"])
    return out



def deep_merge(base, over):
    out = copy.deepcopy(base)
    for k, v in (over or {}).items():
        if isinstance(v, dict) and isinstance(out.get(k), dict):
            out[k] = deep_merge(out[k], v)
        else:
            out[k] = v
    return out


def load_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def load_style(root=ROOT):
    p = os.path.join(root, "channel", "style.json")
    user = load_json(p) if os.path.exists(p) else {}
    return deep_merge(DEFAULT_STYLE, user)


def is_long(job):
    return job.get("kind") == "long"


def job_style(job, root=ROOT):
    """The style this job renders with: channel style, then the long-form profile for `"kind": "long"`
    (16:9 Deep Dives), then the job's own one-off `style_override`."""
    st = load_style(root)
    if is_long(job):
        st = deep_merge(st, st.get("longform", {}))
    if job.get("look") and job["look"] in st.get("looks", {}):     # a second house mood (e.g. "night"), opt-in per job
        st = deep_merge(st, st["looks"][job["look"]])
    return deep_merge(st, job.get("style_override", {}))


def load_characters(root=ROOT):
    chars = {}
    base = os.path.join(root, "characters")
    if not os.path.isdir(base):
        return chars
    for cid in sorted(os.listdir(base)):
        d = os.path.join(base, cid)
        if not os.path.isdir(d):
            continue
        meta_p = os.path.join(d, "character.json")
        meta = load_json(meta_p) if os.path.exists(meta_p) else {}
        poses = sorted(f[:-4] for f in os.listdir(d) if f.endswith(".svg"))
        chars[cid] = {"id": cid, "dir": d, "meta": meta, "poses": poses}
    return chars


def color(style, c, default="#ffffff"):
    if c is None:
        c = default
    pal = style["palette"]
    seen = 0
    while isinstance(c, str) and c in pal and seen < 5:
        c = pal[c]
        seen += 1
    return c


def hex_rgba(c, alpha=1.0):
    c = c.lstrip("#")
    if len(c) == 3:
        c = "".join(ch * 2 for ch in c)
    r, g, b = int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16)
    a = int(c[6:8], 16) / 255 if len(c) == 8 else 1.0
    return (r, g, b, int(round(255 * a * alpha)))


STINGS = {"slam", "chapter", "reveal", "turn", "none"}   # orchestra.STINGERS + none


def validate_job(job, style, chars, root=ROOT):
    """Return a list of problems (empty list = valid)."""
    errs = []
    for k in ("id", "title", "scenes"):
        if k not in job:
            errs.append(f"job missing '{k}'")
    if job.get("look", "town") not in LOOKS:
        errs.append(f"job look '{job.get('look')}' not in {sorted(LOOKS)}")
    if errs:
        return errs
    if len(job["title"]) > 100:
        errs.append("title longer than 100 chars")
    if len(job.get("description", "")) > 4800:
        errs.append("description too long")
    if not job["scenes"]:
        errs.append("no scenes")
    for i, s in enumerate(job["scenes"]):
        where = f"scene {i}"
        if not s.get("say") and not s.get("dur"):
            errs.append(f"{where}: needs 'say' or 'dur'")
        sp = s.get("speaker")
        if sp and sp not in chars:
            errs.append(f"{where}: speaker '{sp}' is not a character in characters/")
        bg = s.get("bg") or {}
        if bg.get("type") == "image" and not os.path.exists(os.path.join(root, bg.get("path", ""))):
            errs.append(f"{where}: background {bg.get('path')} not found")
        if s.get("treat"):
            from .treat import FN as _TREATS, spec as _tspec
            tt = _tspec(s)["type"]
            if tt not in _TREATS:
                errs.append(f"{where}: treat '{tt}' not in {sorted(_TREATS)}")
        tr = s.get("transition")
        if tr and tr not in TRANSITIONS:
            errs.append(f"{where}: transition '{tr}' not in {sorted(TRANSITIONS)}")
        if s.get("sfx") and s["sfx"] not in SFX:
            errs.append(f"{where}: sfx '{s['sfx']}' not in {sorted(SFX)}")
        for b in scene_beats(s):
            if b.get("kind") not in BEATS:
                errs.append(f"{where}: beat kind '{b.get('kind')}' not in {sorted(BEATS)}")
            if b.get("sfx") and b["sfx"] not in SFX:
                errs.append(f"{where}: beat sfx '{b['sfx']}' not in {sorted(SFX)}")
            at = b.get("at", "after_say")
            if at != "after_say" and not isinstance(at, (int, float)):
                errs.append(f"{where}: beat 'at' must be seconds or \"after_say\"")
            if len(b.get("text", "")) > 60:
                errs.append(f"{where}: beat text over 60 characters - keep it punchy")
        for j, L in enumerate(s.get("layers", [])):
            w = f"{where} layer {j}"
            if (L.get("type") == "tag" and job.get("kind", "short") != "long"
                    and L.get("size", 26) * 1080 / 1920 < 40):      # lesson 2026-12-11
                errs.append(f"{w}: a doc 'tag' draws tiny and left-anchored on a Short; use a display text layer")
            t = L.get("type")
            if t not in LAYER_TYPES:
                errs.append(f"{w}: type '{t}' not in {sorted(LAYER_TYPES)}")
                continue
            if L.get("enter", "none") not in ENTER:
                errs.append(f"{w}: enter '{L['enter']}' not in {sorted(ENTER)}")
            wear = (L.get("rig_args") or {}).get("wear") if t == "character" and L.get("id") == "ved" else None
            if wear:                                       # occasional role pieces, only from Ved's wardrobe
                WEAR_OK = {"jacket", "blazer", "goggles", "sunglasses", "hardhat", "headset", "cap", "sash", "scarf", "badge",
                           "labcoat", "trench", "stethoscope", "hivis"}       # owner 2026-12-25: outfit follows the topic
                bad = [x for x in wear.split(",") if x.strip() and x.strip() not in WEAR_OK]
                if bad:
                    errs.append(f"{w}: Ved can't wear {bad}; wardrobe is {sorted(WEAR_OK)}")
                if len([x for x in wear.split(",") if x.strip()]) > 2:
                    errs.append(f"{w}: at most 2 wardrobe pieces at once (he must still read as Ved)")
            if "sting" in L and L["sting"] not in STINGS:
                errs.append(f"{w}: sting '{L['sting']}' not in {sorted(STINGS)}")
            if L.get("loop", "none") not in LOOP:
                errs.append(f"{w}: loop '{L['loop']}' not in {sorted(LOOP)}")
            sz = style.get("safe_zone", {})
            if L.get("y", 0.5) > sz.get("bottom", 0.78) and not L.get("allow_outside_safe"):
                errs.append(f"{w}: y={L.get('y')} is under YouTube's Shorts UI (keep y <= {sz.get('bottom')}, "
                            f"or set allow_outside_safe)")
            if t == "character":
                cid = L.get("id")
                if cid not in chars:
                    errs.append(f"{w}: character '{cid}' not found")
                else:
                    if L.get("style") and L["style"] not in ("marker", "chalk", "riso", "film", "ink"):
                        errs.append(f"{w}: character style '{L['style']}' not in marker/chalk/riso/film/ink")
                    pose = L.get("pose", "idle")
                    if pose not in chars[cid]["poses"]:
                        errs.append(f"{w}: pose '{pose}' missing for '{cid}' "
                                    f"(has {chars[cid]['poses']})")
                    # lesson 2026-12-18: an acting list named a pose the townspeople don't have ('think') and the
                    # render crashed after an hour of 3D; check every acting pose here
                    if isinstance(L.get("acting"), list):
                        for a in L["acting"]:
                            ap = a[0] if isinstance(a, (list, tuple)) and a else None
                            if isinstance(ap, str) and ap not in chars[cid]["poses"]:
                                errs.append(f"{w}: acting pose '{ap}' missing for '{cid}' "
                                            f"(has {chars[cid]['poses']})")
                    # lesson 2026-12-20: hops=[0.9] (a bare time) crashed the edit after 50 min of 3D shots
                    for hp in L.get("hops", []) or []:
                        if not (isinstance(hp, (list, tuple)) and len(hp) >= 2):
                            errs.append(f"{w}: each hop must be [t, height] or [t, height, dur], got {hp!r}")
                    # lesson 2026-12-27: "turn": -0.4 (a bare number) crashed the edit in acting.life
                    if "turn" in L and not (isinstance(L["turn"], (list, tuple)) and all(
                            isinstance(k, (list, tuple)) and len(k) == 2 for k in L["turn"])):
                        errs.append(f"{w}: 'turn' must be a list of [t, value] pairs, got {L['turn']!r}")
            elif t == "text" and not L.get("text"):
                errs.append(f"{w}: text layer needs 'text'")
            elif t == "shape" and L.get("shape") not in SHAPES:
                errs.append(f"{w}: shape '{L.get('shape')}' not in {sorted(SHAPES)}")
            elif t == "image":
                if not L.get("svg") and not L.get("path"):
                    errs.append(f"{w}: image needs 'svg' (inline) or 'path'")
                elif L.get("path") and not os.path.exists(os.path.join(root, L["path"])) and not (
                        job.get("assets_script") and "/assets/" in L["path"]):     # rendered later by the assets script
                    errs.append(f"{w}: file {L['path']} not found")
            elif t == "scene3d":
                for k, o in enumerate(L.get("objects", [])):
                    if o.get("shape", "box") not in SHAPES3D:
                        errs.append(f"{w}: 3D object {k} shape '{o.get('shape')}' not in {sorted(SHAPES3D)}")
                if not L.get("objects"):
                    errs.append(f"{w}: scene3d needs 'objects'")
            elif t == "blender":
                sp = L.get("script", "")
                if not sp or not os.path.exists(sp if os.path.isabs(sp) else os.path.join(root, sp)):
                    errs.append(f"{w}: blender layer needs 'script' (a blendkit shot file, path from the repo root): {sp!r} not found")
            elif t == "counter" and "to" not in L:
                errs.append(f"{w}: counter needs 'to'")
            elif t == "hud" and not any(k in L for k in ("value", "to", "steps", "text")):
                errs.append(f"{w}: hud needs 'value', 'to', 'steps' or 'text'")
            elif t == "eqbar" and not L.get("keys"):
                errs.append(f"{w}: eqbar needs 'keys': [[t, text], ...]")
            elif t == "tracker" and len(L.get("done", [])) > L.get("n", 3):
                errs.append(f"{w}: tracker has more 'done' times than steps 'n'")
            elif t in ("stamp", "optcard") and not L.get("text"):
                errs.append(f"{w}: {t} needs 'text'")
            elif t == "phone":
                if not L.get("sprite"):
                    errs.append(f"{w}: phone needs 'sprite' (a blendkit.phone_sprite cut-out)")
                sc = L.get("screen") or {}
                if sc.get("kind") not in (None, "lock", "chat", "tips", "pay"):
                    errs.append(f"{w}: phone screen kind '{sc.get('kind')}' not in lock/chat/tips/pay")
            elif t == "crowd":
                if not L.get("plate") or len(L.get("area", [])) != 4:
                    errs.append(f"{w}: crowd needs 'plate' (a plate .json) and 'area': [x0, x1, y0, y1] in metres")
                if L.get("n", 2400) > 9000:
                    errs.append(f"{w}: crowd n over 9000 (slow): show the number in a hud, draw a few thousand")
            elif t == "nodes" and not L.get("nodes"):
                errs.append(f"{w}: nodes needs 'nodes': [{{id, pos}}, ...]")
            elif t == "burst" and not L.get("sprites"):
                errs.append(f"{w}: burst needs 'sprites': [png, ...]")
            elif t == "motion":
                from .remotion import COMPS
                if L.get("comp") not in COMPS:
                    errs.append(f"{w}: motion comp '{L.get('comp')}' not in {sorted(COMPS)}")
            elif t == "video":
                vp = L.get("path", "")
                if not vp or not os.path.exists(vp if os.path.isabs(vp) else os.path.join(root, vp)):
                    errs.append(f"{w}: video needs 'path' to an existing clip (e.g. a Cutaway render in jobs/<id>/assets/)")
            elif t == "look":
                from .looks import resolve
                try:
                    resolve(str(L.get("look")))
                except KeyError as e:
                    errs.append(f"{w}: {e.args[0]}")
            elif t == "dottext" and not L.get("text"):
                errs.append(f"{w}: dottext needs 'text'")
            elif t == "bignum" and not any(k in L for k in ("value", "to", "steps", "text")):
                errs.append(f"{w}: bignum needs 'value', 'to', 'steps' or 'text'")
            elif t == "dateline" and not (L.get("date") or L.get("place")):
                errs.append(f"{w}: dateline needs 'date' and/or 'place'")
            elif t == "clock" and ":" not in str(L.get("time", "")):
                errs.append(f"{w}: clock needs 'time': 'HH:MM'")
            elif t == "flows":
                pts = L.get("points") or {}
                bad = [r for r in L.get("routes", []) if r[0] not in pts or r[1] not in pts]
                if not pts or bad:
                    errs.append(f"{w}: flows needs 'points' {{name: [x, y]}} and routes between known points")
    if is_long(job):
        ch = job.get("chapters", [])
        n = len(job.get("scenes", []))
        if len(ch) < 3:
            errs.append("long video: needs at least 3 chapters ([{\"scene\": 0, \"title\": ...}, ...]); YouTube shows chapters from 3 up")
        elif ch[0].get("scene") != 0:
            errs.append("long video: the first chapter must start at scene 0 (YouTube needs a 0:00 chapter)")
        if any(not (0 <= c.get("scene", -1) < n) or not c.get("title") for c in ch):
            errs.append("long video: every chapter needs a valid scene index and a title")
        if [c.get("scene") for c in ch] != sorted({c.get("scene") for c in ch}):
            errs.append("long video: chapter scenes must be strictly increasing")
    # wardrobe pieces were an accent for a scene or two (owner 2026-11-22); since 2026-12-25 Ved's outfit follows the topic
    # and each part of the story, so only one costume worn through most of the video is refused
    ved = [(k, L) for k, sc in enumerate(job.get("scenes", [])) for L in sc.get("layers", [])
           if L.get("type") == "character" and L.get("id") == "ved"]
    if ved:
        worn = {k for k, L in ved if (L.get("rig_args") or {}).get("wear")}
        outfits = {str((L.get("rig_args") or {}).get("wear")) for k, L in ved if (L.get("rig_args") or {}).get("wear")}
        if worn and len(worn) > max(2, len({k for k, _ in ved}) // 2) and len(outfits) < 2:
            errs.append(f"Ved wears role pieces in {len(worn)} of {len({k for k, _ in ved})} scenes: keep them to a scene or two")
    return errs
