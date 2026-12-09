"""Which art style suits which kind of moment (owner, 2026-12-09: "something is suitable for some style, other thing for
some other... storytelling uses other styles, history events other styles, mapping the mapping art, some are best for
explainers... uniqueness and variety, feel new and active, not the same one").

Our 3D world (the island, the city, the town, the townspeople) is the home base and Ved is the only constant (with his
roles and occasional wardrobe). A Short mixes several styles; a whole-scene `treat` turns the place, the people and Ved
himself into that art style, and `look` layers bring purpose-made graphics. Every Short: at least 3 different styles,
at least one treated scene with Ved in it, and no style that was used in the last 3 Shorts unless nothing else fits.

`python -m autopilot styles --beats hook,history,place,numbers,twist,payoff` prints a style plan for the script's beats.
LEMO says, for every one of Lemo-Opuscar's 99 styles, what it became in our kit (descriptions are ours).
"""
import random
import re

# purpose -> options. kind: look (Reelsmith layer), treat (whole scene, Ved and the town included), house (house piece)
P = {
    "hook":        [("look", "RS-09-wordbeat"), ("look", "RS-21-flash-cuts"), ("look", "RS-04-flipboard"), ("look", "RS-11-riso"),
                    ("treat", "halftone"), ("treat", "toon"), ("house", "motion: KineticTitle / NumberSlam")],
    "history":     [("look", "RS-17-kino"), ("look", "RS-14-silent-card"), ("treat", "newsreel"), ("treat", "silent"),
                    ("treat", "woodcut"), ("house", "case-file dateline")],
    "story":       [("look", "RS-15-ink-brush"), ("treat", "woodcut"), ("treat", "watercolor"), ("treat", "toon"),
                    ("treat", "riso")],
    "place":       [("look", "RS-25-travel-poster"), ("look", "RS-02-pinboard-map"), ("treat", "tiltshift"),
                    ("treat", "watercolor"), ("house", "3D town / island plates")],
    "journey":     [("look", "RS-16-transit"), ("look", "RS-02-pinboard-map"), ("house", "nodes / FlowDiagram"),
                    ("treat", "tiltshift")],
    "process":     [("look", "RS-13-whiteboard"), ("look", "RS-16-transit"), ("look", "RS-07-chalk"),
                    ("house", "tracker / FlowDiagram"), ("treat", "blueprint")],
    "mechanism":   [("look", "RS-05-blueprint"), ("house", "Cutaway 3D"), ("treat", "xray"), ("treat", "blueprint")],
    "numbers":     [("look", "RS-04-flipboard"), ("look", "RS-11-riso"), ("look", "RS-10-bite"), ("look", "RS-01-receipt"),
                    ("house", "hud chip + eqbar"), ("house", "motion: NumberSlam")],
    "trend":       [("look", "RS-18-trend"), ("house", "motion: Stack3D / Hero3D bars")],
    "share":       [("look", "RS-06-bubbles"), ("look", "RS-03-balance"), ("look", "RS-19-pictogram")],
    "people":      [("look", "RS-19-pictogram"), ("look", "RS-24-fireflies"), ("house", "crowd as data"), ("treat", "tiltshift")],
    "scale":       [("look", "RS-20-scale-zoom"), ("look", "RS-24-fireflies"), ("treat", "tiltshift")],
    "science":     [("look", "RS-07-chalk"), ("look", "RS-05-blueprint"), ("treat", "thermal"), ("treat", "xray"),
                    ("treat", "watercolor")],
    "space":       [("look", "RS-20-scale-zoom"), ("look", "RS-24-fireflies"), ("treat", "dither"), ("house", "motion: Hero3D globe")],
    "tech":        [("look", "RS-12-terminal"), ("treat", "crt"), ("treat", "dither"), ("treat", "pixel")],
    "dark":        [("look", "RS-08-radar"), ("look", "RS-21-flash-cuts"), ("treat", "vhs"), ("treat", "nightvision"),
                    ("treat", "thermal"), ("house", "night set")],
    "profile":     [("look", "RS-22-dossier"), ("house", "case-file pieces"), ("treat", "halftone")],
    "comedy":      [("look", "RS-23-microgame"), ("look", "RS-14-silent-card"), ("treat", "toon"), ("treat", "silent"),
                    ("treat", "pixel"), ("house", "comic beat card")],
    "game":        [("look", "RS-23-microgame"), ("treat", "pixel")],
    "wonder":      [("look", "RS-24-fireflies"), ("look", "RS-15-ink-brush"), ("treat", "watercolor")],
    "compare":     [("look", "RS-03-balance"), ("look", "RS-06-bubbles"), ("house", "optcard tick/cross")],
    "money":       [("look", "RS-01-receipt"), ("look", "RS-10-bite"), ("house", "hud chip + eqbar"), ("house", "phone")],
    "twist":       [("look", "RS-21-flash-cuts"), ("look", "RS-15-ink-brush"), ("treat", "vhs"), ("treat", "halftone")],
    "payoff":      [("look", "RS-11-riso"), ("look", "RS-15-ink-brush"), ("treat", "watercolor"), ("house", "3D town / island plates")],
}

# Lemo-Opuscar's 99 styles -> what they became here. status: done | merged (folded into another piece) | later | skip
LEMO = {
    "archive-lighttable": ("later", "history evidence on a light table (photos + film strips)"),
    "art-deco": ("later", "gilded title cards for luxury / roaring-20s money stories"),
    "ascii-crt": ("done", "RS-12 Terminal + treat crt"),
    "assembly-line-diagram": ("later", "a process as a factory line"),
    "backrooms": ("done", "treat vhs (found footage)"),
    "bauhaus-shapes": ("later", "finance ideas in bold shapes"),
    "blueprint": ("done", "RS-05 Blueprint + treat blueprint"),
    "brick-toy": ("skip", "looks like a toy brand's bricks"),
    "briefing-board": ("later", "option comparisons on an engineer's board"),
    "caption-news": ("merged", "hud chips + case-file bignum"),
    "cel-anime-80s": ("later", "neon 80s title card"),
    "chalkboard": ("done", "RS-07 Chalk"),
    "circuit-board": ("later", "energy and signals as circuit traces"),
    "city-symphony": ("merged", "our own 3D city plates + treat tiltshift"),
    "colored-pencil": ("later", "nature cutaways in coloured pencil"),
    "comic-history": ("later", "comic history panels (never country outlines)"),
    "countdown": ("merged", "case-file clock"),
    "crayon-book": ("skip", "children's picture-book look the owner rejected"),
    "crayon-world": ("skip", "children's picture-book look the owner rejected"),
    "dark-documentary": ("done", "RS-08 Radar"),
    "dark-keynote": ("skip", "product-launch keynote"),
    "data-physical": ("merged", "motion Stack3D / Hero3D bars"),
    "dataviz": ("done", "RS-18 Trend"),
    "desktop-flythrough": ("later", "how an app works, on a tabletop"),
    "double-exposure": ("later", "a silhouette filled with a place, for openings"),
    "engraving": ("done", "treat woodcut (engraving lines)"),
    "firefly-pointillism": ("done", "RS-24 Fireflies"),
    "flat-space-explainer": ("done", "RS-20 Scale Zoom"),
    "flow-field": ("later", "wind, storms, currents as flowing lines"),
    "game-show": ("merged", "RS-23 Microgame"),
    "gilded-illumination": ("later", "fables in gilded manuscript style"),
    "glass-product": ("skip", "product advert renders"),
    "halftone-dossier": ("done", "RS-22 Dossier + treat halftone"),
    "hardcore-info": ("merged", "Cutaway 3D + RS-05 Blueprint"),
    "hd-2d": ("done", "treat pixel"),
    "hologram-hud": ("later", "sci-fi hologram spec read-out"),
    "impasto": ("later", "painted mood shot"),
    "ink-wash": ("done", "RS-15 Ink Brush"),
    "instruction-manual": ("later", "flat-pack manual steps"),
    "ipad-sketch": ("later", "food and craft sketches"),
    "iso-infographic": ("later", "isometric process map"),
    "isometric-picture-book": ("later", "everyday rules as isometric scenes"),
    "kino-montage": ("done", "RS-17 Kino"),
    "lidar-survey": ("later", "point-cloud scan of a place"),
    "living-screencast": ("skip", "built on Anthropic's own Claude mascot"),
    "lowpoly-island": ("merged", "our own 3D island base"),
    "manga-panels": ("later", "manga panels, own drawings only (the demo uses AI images the channel doesn't use)"),
    "map-explainer": ("merged", "motion Hero3D globe + RS-02 Pinboard map (no country outlines)"),
    "marker-paper": ("merged", "RS-13 Whiteboard"),
    "memphis-diorama": ("skip", "ambient web loops"),
    "microgame": ("done", "RS-23 Microgame"),
    "microscope": ("later", "under the microscope, for biology"),
    "midcentury-toon": ("done", "treat toon"),
    "neon-tubes": ("later", "neon sign for nightlife and cities"),
    "news-package": ("later", "news round-up bulletin"),
    "newsreel": ("done", "treat newsreel"),
    "one-bit-dither": ("done", "treat dither"),
    "one-line": ("later", "one continuous line drawing"),
    "oscilloscope-math": ("later", "waves and signals on a scope"),
    "paper-lantern": ("later", "journeys as a lit paper cut-out"),
    "paper-popup": ("later", "story beats as a pop-up book"),
    "papercut-red": ("later", "folk tales in red paper-cut"),
    "pen-plotter": ("later", "terrain and records drawn by a plotter"),
    "pictogram-motion": ("done", "RS-19 Pictogram"),
    "pip-simulation": ("merged", "crowd as data"),
    "pixel-rpg": ("done", "treat pixel"),
    "pop-art": ("done", "treat halftone"),
    "precise-mechanism": ("merged", "Cutaway 3D"),
    "printed-long-take": ("merged", "treat woodcut"),
    "risograph": ("done", "RS-11 Riso + treat riso"),
    "rubber-hose": ("merged", "treat toon + treat silent"),
    "satellite-briefing": ("later", "earth from orbit briefing (no borders)"),
    "scifi-toon": ("merged", "our own 2D cast is this family"),
    "scratch-film": ("later", "hand-scratched film for small adventures"),
    "security-xray": ("done", "treat xray"),
    "shadow-puppet": ("later", "myths as shadow puppetry"),
    "silent-film": ("done", "RS-14 Silent card + treat silent"),
    "silhouette-rhythm": ("later", "silhouettes on a sunset for openers"),
    "silkscreen-poster": ("done", "RS-25 Travel Poster"),
    "sketchnote": ("later", "one-page sketchnote summary"),
    "spreadsheet": ("later", "the data as a spreadsheet film"),
    "spy-titles": ("later", "60s spy title card"),
    "stained-glass": ("later", "legends in stained glass"),
    "stick-explainer": ("later", "stick-figure networks"),
    "swiss-motion": ("later", "Swiss grid type for rules and lists"),
    "teardown": ("merged", "Cutaway 3D"),
    "telestrator": ("later", "sports-analysis drawing over a frame"),
    "text-flash-cuts": ("done", "RS-21 Flash Cuts"),
    "thermal-camera": ("done", "treat thermal"),
    "tilt-shift": ("done", "treat tiltshift"),
    "transit-map": ("done", "RS-16 Transit"),
    "ukiyoe": ("later", "Japanese woodblock wave scenes"),
    "urban-sketch": ("merged", "treat watercolor"),
    "vintage-collage": ("later", "collage of real reference photos (PD/CC only)"),
    "visual-investigation": ("merged", "case-file pieces"),
    "watercolor": ("done", "treat watercolor"),
    "white-model": ("later", "white architectural model for city data"),
    "whiteboard": ("done", "RS-13 Whiteboard"),
    "woodcut": ("done", "treat woodcut"),
}
assert len(LEMO) == 99, len(LEMO)
BEATS = sorted(P)


def key(kind, name):
    return f"treat:{name}" if kind == "treat" else name


def recent_styles(n=3):
    from .variety import recent
    used = set()
    for r in recent(n):
        used |= {s.strip() for s in r[2]}
    return used


def plan(beats, seed=None, recent=None):
    """[(beat, kind, name)] with at least one treat, 3+ different styles, and nothing from the last 3 Shorts if possible."""
    used = recent_styles() if recent is None else set(recent)
    rng = random.Random(seed)
    out, taken = [], set()
    for b in beats:
        opts = P.get(b)
        if not opts:
            raise ValueError(f"unknown beat {b!r}; known: {', '.join(BEATS)}")
        fresh = [o for o in opts if key(*o) not in used and key(*o) not in taken] or [o for o in opts if key(*o) not in taken] or opts
        o = rng.choice(fresh)
        out.append((b, *o)); taken.add(key(*o))
    if not any(k == "treat" for _, k, _ in out):            # Ved and the world change style at least once
        for i, (b, k, n) in enumerate(out):
            tr = [o for o in P[b] if o[0] == "treat" and key(*o) not in used]
            if tr and b not in ("hook",):
                out[i] = (b, *rng.choice(tr)); break
        else:
            out.append(("payoff", "treat", rng.choice(["watercolor", "riso", "toon"])))
    return out


def report(beats, seed=None):
    rows = plan(beats, seed)
    lines = ["STYLE PLAN (one per beat; our 3D world and Ved stay the base, the style changes around them)"]
    for b, k, n in rows:
        how = (f'scene "treat": "{n}" (the whole scene, Ved and townspeople included)' if k == "treat"
               else f'look layer "look": "{n}"' if k == "look" else f"house piece: {n}")
        lines.append(f"  {b:10} -> {how}")
    lines.append("meta.styles must list them (treat:<name> for treatments). Swap any for another option of the same beat "
                 "if the topic fits it better; never the same set as the last Short.")
    return "\n".join(lines)


def lemo_summary():
    from collections import Counter
    c = Counter(v[0] for v in LEMO.values())
    return dict(c)
