"""The Style Atlas (owner, 2026-12-25): every art style the channel can draw on, from every repo, on one "quantum" globe.

* Each style is a point on a sphere. Similar styles sit close together (UMAP on text + facet features, haversine output).
* Near links join each style to its nearest neighbours: these cut smoothly into each other.
* Entangled links join each style to far-away styles that still work with it (same purpose or mood, a different medium):
  these make the strong contrast cuts. With them the whole atlas is a small world: any style reaches any other in a few
  hops, which is the owner's "every style is near every other on paper".
* Every style keeps where it came from (source, repo, path, licence note, status in this channel).

`python -m autopilot atlas build` rebuilds channel/atlas/style_atlas.json (needs the style repos from
scripts/fetch_style_skills.sh and scripts/lemo_styles.sh, plus umap-learn, scikit-learn and networkx).
`python -m autopilot atlas find "<words>"`, `near <id>`, `stats` read it.
"""
import glob
import json
import math
import os
import re
import sqlite3
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "channel", "atlas", "style_atlas.json")
HOME = os.path.expanduser("~")

SOURCES = {
    "house": {"title": "House treatments", "repo": "RookieP2004/shorts-autopilot", "path": "autopilot/treat.py",
              "licence": "ours", "engine": "Python compositor"},
    "reelsmith": {"title": "Reelsmith looks", "repo": "RookieP2004/shorts-autopilot", "path": "reelsmith/looks",
                  "licence": "ours", "engine": "Canvas / WebGL (headless Chrome)"},
    "houselook": {"title": "House looks and sets", "repo": "RookieP2004/shorts-autopilot", "path": "docs/job-spec.md",
                  "licence": "ours", "engine": "Blender + compositor"},
    "lemo": {"title": "Lemo-Opuscar (99 styles)", "repo": "lemomo-ai/lemo-opuscar", "path": "styles/<slug>",
             "licence": "code MIT; guides CC BY-NC (ideas only)", "engine": "HTML / Canvas / three.js"},
    "explainer": {"title": "Explainer Video (132 templates)", "repo": "doorlessai/explainer-video", "path": "styles/<slug>",
                  "licence": "MIT", "engine": "three.js / Canvas / SVG"},
    "codeanim": {"title": "Code-animation (10 hot-word styles)", "repo": "krisuuu2/code-animation-skill",
                 "path": "references/styles.md", "licence": "MIT", "engine": "Blender / three.js / Canvas / WebGL"},
    "cpp": {"title": "C++ 3D Styles (630 films)", "repo": "petergpt/cpp-3d-styles", "path": "library/recipes/<n>.json",
            "licence": "MIT", "engine": "C++20 path tracer"},
}

# ---- the unified taxonomy -------------------------------------------------------------------------------------------
CONTINENTS = {   # name: keywords (the continent with the highest score wins; ties go to the first)
    "Paper & Print": "paper print woodblock woodcut riso risograph halftone collage cutout cut-out pop-up popup zine poster ukiyo "
                     "linocut letterpress origami screenprint stencil kirigami book page scrapbook cordel engraving etching",
    "Paint & Ink": "paint painting oil watercolor watercolour ink brush impasto gouache fresco chalk pastel marker sketch pencil "
                   "whiteboard charcoal sumi glaze canvas mural graffiti doodle hand-drawn drawn",
    "Craft & Textile": "knit knitted felt yarn wool textile fabric embroider embroidery quilt lace stitch weave tapestry folk "
                       "thread cloth sewn crochet macrame tapestry rug",
    "Clay & Miniatures": "clay claymation plasticine puppet puppetry stop-motion marionette toy miniature diorama tiny tilt-shift "
                         "model figurine automata maquette",
    "Glass, Metal & Matter": "glass crystal brass gold metal enamel amber chrome ceramic porcelain marble wax resin jewel jewellery "
                             "clockwork gear gears materials sculpture bronze lacquer liquid",
    "Light & Atmosphere": "light painting neon glow fog mist volumetric rays laser aurora firefly fireflies lantern candle "
                          "bioluminescent exposure starlight atmosphere lamp spotlight searchlight shadow silhouette",
    "Cinema & Archive": "cinematography documentary film footage camera lens newsreel vhs silent noir cinematic slow-motion handheld "
                        "archive photograph photo kino reel super8 found",
    "Data & Diagrams": "chart data graph diagram infographic blueprint map maps timeline numbers bubbles balance receipt flow "
                       "isometric pictogram statistics scale compare ranking finance money wealth economy budget",
    "Screens & Tech": "crt terminal ascii ui interface screen dashboard hud pixel dither glitch code app phone game 8-bit computer "
                      "ai tech saas cli software product launch keynote hacker cyber digital",
    "Nature & Science": "cell cellular bio biology micro anatomy body organ molecule chemistry physics space planet black-hole "
                        "blackhole galaxy orbit ocean nature plant animal weather geology x-ray xray thermal science medical dna",
    "Places & Architecture": "architecture city street building interior room landscape village island travel station street "
                             "town skyline house bridge",
    "Type & Motion Graphics": "kinetic type typography title word text flash motion graphic graphics swiss bauhaus grid editorial "
                              "headline countdown trend shorts viral meme",
    "Surreal & Dream": "surreal surrealism dream dreamlike dada impossible magic fantasy myth uncanny eerie vapor vaporwave psychedelic",
}
PURPOSE_WORDS = {   # the channel's beat purposes (autopilot/stylemap.P) and words that signal them
    "hook": "hook viral shorts countdown flash punch title open", "history": "history historic era ancient vintage archive "
    "newsreel silent kino war empire 1920s century", "story": "story tale fable legend folk narrative myth character",
    "place": "place city town street landscape travel island village architecture", "journey": "journey route travel path "
    "map voyage transit", "process": "process how steps assembly factory line made making", "mechanism": "mechanism machine "
    "engine gear clockwork inside works cutaway exploded blueprint", "numbers": "numbers data chart statistics count percent "
    "graph", "trend": "trend rise fall growth curve over time", "share": "share proportion part percent bubbles pie",
    "people": "people crowd population society human", "scale": "scale size huge tiny zoom compare skyscraper",
    "science": "science physics chemistry biology cell molecule lab experiment", "space": "space planet galaxy orbit star "
    "black hole cosmos", "tech": "tech computer ai software code screen internet digital", "dark": "dark crime scam noir "
    "mystery secret eerie tense danger", "profile": "profile person biography portrait", "comedy": "comedy funny joke "
    "mischievous playful absurd", "game": "game quiz play score", "wonder": "wonder awe beautiful magic dream",
    "compare": "compare versus balance vs", "money": "money finance wealth price cost economy cash", "twist": "twist surprise "
    "reveal rupture flip", "payoff": "payoff verdict answer reveal ending"}
CONT_PURPOSES = {"Paper & Print": "story history", "Paint & Ink": "story wonder history", "Craft & Textile": "story people",
                 "Clay & Miniatures": "story comedy people process", "Glass, Metal & Matter": "mechanism wonder",
                 "Light & Atmosphere": "wonder dark payoff", "Cinema & Archive": "history dark profile",
                 "Data & Diagrams": "numbers compare share trend money", "Screens & Tech": "tech game",
                 "Nature & Science": "science mechanism wonder", "Places & Architecture": "place journey scale",
                 "Type & Motion Graphics": "hook payoff twist", "Surreal & Dream": "wonder twist"}
CONT_MOOD = {"Paper & Print": "Tender", "Paint & Ink": "Dreamlike", "Craft & Textile": "Tender", "Clay & Miniatures": "Playful",
             "Glass, Metal & Matter": "Elegant", "Light & Atmosphere": "Awe", "Cinema & Archive": "Tense",
             "Data & Diagrams": "Playful", "Screens & Tech": "Kinetic", "Nature & Science": "Awe",
             "Places & Architecture": "Quiet", "Type & Motion Graphics": "Kinetic", "Surreal & Dream": "Dreamlike"}
LOW_FIT = ("Product & App Showcases", "AI Workflows & Tech Reviews")   # explainer groups made for software launches
DIM3 = "3d blender three.js webgl render clay miniature glass brass sculpture diorama cinematography optics materials " \
       "c++ path tracer volumetric"
DIM25 = "paper pop-up popup cutout diorama parallax layered collage puppet"
LIGHT_KINDS = {   # how light works in a style family (recipes in channel/atlas/lexicon.json)
    "physical-3d": ("Clay & Miniatures", "Glass, Metal & Matter", "Places & Architecture", "Nature & Science"),
    "layered-paper": ("Paper & Print", "Craft & Textile"),
    "painted": ("Paint & Ink",),
    "emissive": ("Light & Atmosphere", "Screens & Tech"),
    "film-archival": ("Cinema & Archive",),
    "flat-graphic": ("Data & Diagrams", "Type & Motion Graphics"),
    "dream": ("Surreal & Dream",),
}
MOODS = ("Playful", "Mischievous", "Kinetic", "Elegant", "Awe", "Tense", "Tender", "Dreamlike", "Quiet", "Eerie")
MOOD_WORDS = {"Playful": "playful fun bright cheerful", "Mischievous": "mischievous cheeky prank sly", "Kinetic": "kinetic fast "
              "energy action burst", "Elegant": "elegant luxury refined gold", "Awe": "awe epic vast cosmic grand",
              "Tense": "tense danger dark scam threat crime", "Tender": "tender warm gentle cosy cozy", "Dreamlike":
              "dream dreamlike soft surreal", "Quiet": "quiet calm still minimal", "Eerie": "eerie creepy uncanny mystery"}


def _words(s):
    return re.findall(r"[a-z0-9][a-z0-9\-\.+]*", s.lower())


def _score(text, vocab):
    t = " " + " ".join(_words(text)) + " "
    return sum(1 for w in vocab.split() if f" {w} " in t or f" {w}s " in t or f" {w}es " in t)


def classify(st):
    text = " ".join([st["name"], st.get("category", ""), st.get("text", "")])
    sc = {c: _score(text, kw) for c, kw in CONTINENTS.items()}
    if st.get("family_hint"):
        sc[st["family_hint"]] = sc.get(st["family_hint"], 0) + 2.5
    cont = max(sc, key=lambda c: (sc[c], -list(CONTINENTS).index(c)))
    if sc[cont] == 0:
        cont = "Type & Motion Graphics"
    st["continent"] = cont
    st["purposes"] = sorted({p for p, kw in PURPOSE_WORDS.items() if _score(text, kw)} | set(CONT_PURPOSES[cont].split()))
    if not st.get("mood"):
        m = {k: _score(text, v) for k, v in MOOD_WORDS.items()}
        st["mood"] = max(m, key=m.get) if max(m.values()) else CONT_MOOD[cont]
    if st.get("category") in LOW_FIT and st["status"] == "adapt":
        st["status"] = "low-fit"
    if not st.get("dim"):
        st["dim"] = "3D" if _score(text, DIM3) >= 1 and cont not in ("Paint & Ink", "Paper & Print", "Type & Motion Graphics") \
            else "2.5D" if _score(text, DIM25) else "2D"
    st["light"] = next(k for k, cs in LIGHT_KINDS.items() if cont in cs)
    return st


# ---- collect ----------------------------------------------------------------------------------------------------------
CPP_FAMILY = {"Optics": "Glass, Metal & Matter", "Cinematography": "Cinema & Archive", "Graphics": "Type & Motion Graphics",
              "Painting": "Paint & Ink", "Materials": "Glass, Metal & Matter", "Nature": "Nature & Science",
              "Architecture": "Places & Architecture", "Science": "Nature & Science", "Sculpture": "Glass, Metal & Matter",
              "Print": "Paper & Print", "Textile": "Craft & Textile", "Surrealism": "Surreal & Dream",
              "Puppetry": "Clay & Miniatures", "Atmosphere": "Light & Atmosphere", "Paper": "Paper & Print"}
HOUSE_LOOKS = [
    ("town", "Ved's island town (Blender home base)", "3D", "Places & Architecture", "Playful",
     "bright dressed Blender market town island sea stalls palms bunting townspeople, warm sun, the channel's home base"),
    ("night", "Night set (cinematic data layer)", "3D", "Light & Atmosphere", "Tense",
     "near-black navy set one hard spotlight rim light dutch tilt hud chips crowds as data scams money traps reveals"),
    ("casefile", "Case-file noir desk", "3D", "Cinema & Archive", "Tense",
     "noir desk blind-stripe light evidence props dot text big numbers dateline crime dark files"),
    ("cards", "Cream infographic cards", "2D", "Data & Diagrams", "Playful",
     "cream card icons before after numbers arrows flat svg infographic panel house captions"),
    ("cutaway", "Cutaway 3D mechanism shot (owner's paid skill)", "3D", "Nature & Science", "Awe",
     "three.js how it works macro cut open whole labelled parts mechanism exploded"),
    ("motion", "Remotion motion clips", "2.5D", "Type & Motion Graphics", "Kinetic",
     "kinetic title flow diagram hero3d coin bars globe number slam stack3d"),
    ("comic", "Comic beat card", "2D", "Type & Motion Graphics", "Mischievous",
     "comic meme beat card joke punchline panel"),
    ("realphoto", "Real reference photo element", "2D", "Cinema & Archive", "Quiet",
     "real photo pinned as a stamp sticky note polaroid evidence reference element"),
]
CODEANIM = [("clockwork-macro", "Clockwork Macro", "3D", "Glass, Metal & Matter", "Elegant", "brass gears macro lens mechanism"),
            ("living-woodblock", "Living Woodblock", "2D", "Paper & Print", "Awe", "woodblock print ukiyo waves carved ink"),
            ("claymation", "Clay Motion (Claymation)", "3D", "Clay & Miniatures", "Playful", "clay plasticine stop motion fingerprints"),
            ("light-painting", "Light Painting", "3D", "Light & Atmosphere", "Awe", "long exposure light trails glowing strokes night"),
            ("tiny-world", "Tiny World", "3D", "Clay & Miniatures", "Playful", "miniature tilt-shift diorama tiny people"),
            ("pop-up-book", "Pop-Up Book", "2.5D", "Paper & Print", "Tender", "pop-up paper book folds pages story"),
            ("blown-glass", "Blown Glass", "3D", "Glass, Metal & Matter", "Dreamlike", "blown glass refraction caustics"),
            ("folk-art", "Folk Art", "2D", "Craft & Textile", "Tender", "folk art flowers pattern culture legend"),
            ("living-oil-paint", "Living Oil Paint", "2D", "Paint & Ink", "Dreamlike", "oil paint brush strokes impasto swirling"),
            ("knitted-world", "Knitted World", "3D", "Craft & Textile", "Tender", "knitted yarn wool cosy stitches")]


def collect():
    out = []
    from . import treat, stylemap
    for k, desc in treat.STYLES.items():
        out.append({"id": f"house:{k}", "source": "house", "name": f"Treatment: {k}", "slug": k, "text": desc,
                    "status": "house", "use": f'scene "treat": "{k}"'})
    for d in sorted(glob.glob(os.path.join(ROOT, "reelsmith", "looks", "RS-*"))):
        slug = os.path.basename(d)
        md = open(os.path.join(d, "LOOK.md"), encoding="utf-8").read()
        name = md.splitlines()[0].lstrip("# ").strip()
        what = re.search(r"\*\*What it is\.\*\*\s*(.+)", md)
        out.append({"id": f"reelsmith:{slug}", "source": "reelsmith", "name": name, "slug": slug,
                    "text": what.group(1) if what else name, "status": "house", "use": f'layer "look": "{slug[:5]}"'})
    for slug, name, dim, cont, mood, text in HOUSE_LOOKS:
        out.append({"id": f"houselook:{slug}", "source": "houselook", "name": name, "slug": slug, "text": text,
                    "dim": dim, "family_hint": cont, "mood": mood, "status": "house" if slug != "cutaway" else "needs-skill"})
    for f in sorted(glob.glob("/tmp/lemo/styles/*/style.json")):
        j = json.load(open(f, encoding="utf-8"))
        slug = j.get("slug") or os.path.basename(os.path.dirname(f))
        if slug in ("my-style", "_template") or not j.get("en"):
            continue
        st = stylemap.LEMO.get(slug, ("later", ""))
        status = {"done": "house", "merged": "house", "skip": "excluded", "later": "study"}.get(st[0], "study")
        out.append({"id": f"lemo:{slug}", "source": "lemo", "name": j["en"], "slug": slug, "category": j.get("category_en", ""),
                    "text": " ".join(j.get("uses", [])), "status": status, "note": st[1]})
    ev = os.path.join(HOME, ".cache", "doorlessai", "explainer-video", "styles")
    for f in sorted(glob.glob(os.path.join(ev, "*", "style.json"))):
        j = json.load(open(f, encoding="utf-8"))
        text = " ".join([j.get("taglineEn", ""), " ".join(j.get("bestForEn", []) or [])])
        maps = bool(re.search(r"map|globe|geopolit|chokepoint|border|country", j["id"] + " " + text, re.I))
        out.append({"id": f"explainer:{j['id']}", "source": "explainer", "name": j.get("titleEn", j["id"]), "slug": j["id"],
                    "category": j.get("stationTitleEn", ""), "text": text, "status": "adapt",
                    "note": "technique only; no country outlines, fictional money" if maps else "technique only"})
    for slug, name, dim, cont, mood, text in CODEANIM:
        out.append({"id": f"codeanim:{slug}", "source": "codeanim", "name": name, "slug": slug, "text": text, "dim": dim,
                    "family_hint": cont, "mood": mood, "status": "adapt"})
    db = "/tmp/cpp-3d-styles/skills/code-to-video-cpp/library/index.sqlite"
    if os.path.exists(db):
        c = sqlite3.connect(db)
        for n, sid, name, title, _norm, coll, fam, mood, scale, cam, light, move, col, sig, _cl in c.execute("select * from look"):
            out.append({"id": f"cpp:{n}", "source": "cpp", "name": f"#{n} {name}", "slug": str(n), "category": fam,
                        "text": f"{name} {coll} {scale} {cam} {light} {move} {col} {sig}", "mood": mood,
                        "family_hint": CPP_FAMILY.get(fam), "dim": "3D", "status": "adapt",
                        "facets": {"collection": coll, "scale": scale, "camera": cam, "light": light, "movement": move,
                                   "colour": col}})
    return [classify(s) for s in out]


# ---- embed, lay out on the globe, link --------------------------------------------------------------------------------
def build(seed=7, k_near=5, k_ent=2):
    import numpy as np
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.decomposition import TruncatedSVD
    from sklearn.preprocessing import normalize
    import umap
    import networkx as nx

    styles = collect()
    docs = [" ".join([s["name"], s.get("category", ""), s["text"], s["continent"], s["mood"], s["dim"], " ".join(s["purposes"])])
            for s in styles]
    X = TfidfVectorizer(min_df=2, sublinear_tf=True, ngram_range=(1, 2), stop_words="english").fit_transform(docs)
    Z = normalize(TruncatedSVD(64, random_state=seed).fit_transform(X))
    cont_ix = {c: i for i, c in enumerate(CONTINENTS)}
    F = np.zeros((len(styles), len(CONTINENTS) + len(MOODS) + 3))
    for i, s in enumerate(styles):
        F[i, cont_ix[s["continent"]]] = 1.0
        F[i, len(CONTINENTS) + MOODS.index(s["mood"]) if s["mood"] in MOODS else len(CONTINENTS)] = 0.5
        F[i, len(CONTINENTS) + len(MOODS) + ("2D", "2.5D", "3D").index(s["dim"])] = 0.5
    E = normalize(np.hstack([Z, 0.9 * F]))
    sim = E @ E.T
    sph = umap.UMAP(n_neighbors=18, min_dist=0.35, output_metric="haversine", random_state=seed, metric="cosine").fit(E)
    lat_lon = sph.embedding_                                       # (theta, phi) on the unit sphere
    for s, (th, ph) in zip(styles, lat_lon):
        x, y, z = math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th)
        s["lat"] = round(math.degrees(math.asin(max(-1, min(1, z)))), 2)
        s["lon"] = round(math.degrees(math.atan2(y, x)), 2)

    P = np.array([[1.0 if p in s["purposes"] else 0.0 for p in PURPOSE_WORDS] for s in styles])
    P = normalize(P)
    purpose = P @ P.T
    Fm = normalize(F[:, :len(CONTINENTS)])
    medium = Fm @ Fm.T
    mood_m = np.array([[1.0 if a["mood"] == b["mood"] else 0.4 for b in styles] for a in styles])
    usable = np.array([0.0 if s["status"] == "excluded" else 0.35 if s["status"] == "low-fit" else 1.0 for s in styles])
    dims = np.array([("2D", "2.5D", "3D").index(s["dim"]) for s in styles])
    dim_gap = np.abs(dims[:, None] - dims[None, :]) / 2.0
    near, ent = [], []
    for i in range(len(styles)):
        order = np.argsort(-sim[i])
        nn = [int(j) for j in order if j != i and usable[j] >= 1][:k_near]
        near += [(i, j, float(sim[i, j])) for j in nn]
        comp = (purpose[i] ** 2) * (1.0 - medium[i]) * mood_m[i] * usable * (1.0 - np.clip(sim[i], 0, 1)) * (0.7 + 0.3 * dim_gap[i])
        comp[i] = 0
        for j in np.argsort(-comp)[:k_ent]:
            ent.append((i, int(j), float(comp[j])))
    G = nx.Graph()
    G.add_nodes_from(range(len(styles)))
    G.add_edges_from((a, b) for a, b, _ in near)
    def path_len(g):
        comp_nodes = max(nx.connected_components(g), key=len)
        return nx.average_shortest_path_length(g.subgraph(comp_nodes)), len(comp_nodes)
    pl_near, cc_near = path_len(G)
    G.add_edges_from((a, b) for a, b, _ in ent)
    pl_all, cc_all = path_len(G)
    for i, s in enumerate(styles):
        s["near"] = [styles[j]["id"] for a, j, _ in near if a == i]
        s["entangled"] = [styles[j]["id"] for a, j, _ in ent if a == i]
        s.pop("family_hint", None)
    atlas = {
        "version": 1, "built": __import__("datetime").date.today().isoformat(),
        "sources": SOURCES, "continents": list(CONTINENTS), "light_kinds": {k: list(v) for k, v in LIGHT_KINDS.items()},
        "maths": {
            "embedding": "TF-IDF (1-2 grams) of name, category, description, purposes, mood and dimension -> SVD 64 dims, "
                         "plus one-hot continent / mood / dimension; cosine similarity",
            "globe": "UMAP to the sphere (haversine output metric): close on the globe = similar",
            "near": f"{k_near} most similar usable styles per style (smooth cuts)",
            "entangled": f"{k_ent} partners per style maximising purpose overlap^2 x (1 - medium overlap) x mood fit x "
                         "(1 - similarity) x (0.7 + 0.3 x 2D/3D gap): far apart on the globe, but they still tell the same "
                         "beat (contrast cuts)",
            "superposition": "every pair (i, j) has an amplitude a = 0.6 sim + 0.4 entangle score; the planner may jump to "
                             "any style, with chance growing with a, so nothing is out of reach",
            "small_world": {"avg_hops_near_only": round(pl_near, 2), "largest_group_near_only": cc_near,
                            "avg_hops_with_entangled": round(pl_all, 2), "largest_group_with_entangled": cc_all,
                            "styles": len(styles)},
        },
        "styles": styles,
    }
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(atlas, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    return atlas


def load():
    return json.load(open(OUT, encoding="utf-8"))


def find(query, n=8, atlas=None, usable_only=True):
    atlas = atlas or load()
    q = set(_words(query))
    def score(s):
        t = _words(" ".join([s["name"], s.get("category", ""), s["text"], s["continent"], s["mood"], " ".join(s["purposes"])]))
        return sum(1 for w in t if w in q) / (1 + 0.02 * len(t))
    pool = [s for s in atlas["styles"] if not usable_only or s["status"] != "excluded"]
    return sorted(pool, key=score, reverse=True)[:n]


def main(argv):
    if not argv or argv[0] == "stats":
        a = load()
        from collections import Counter
        print("styles:", len(a["styles"]), dict(Counter(s["source"] for s in a["styles"])))
        print("continents:", dict(Counter(s["continent"] for s in a["styles"])))
        print("small world:", a["maths"]["small_world"])
        return 0
    if argv[0] == "build":
        a = build()
        print("built", OUT, len(a["styles"]), "styles;", a["maths"]["small_world"])
        return 0
    if argv[0] == "find":
        for s in find(" ".join(argv[1:])):
            print(f'{s["id"]:<34} {s["continent"]:<24} {s["dim"]:<4} {s["mood"]:<11} {s["status"]:<9} {s["name"]}')
        return 0
    if argv[0] == "near":
        a = load()
        by = {s["id"]: s for s in a["styles"]}
        s = by[argv[1]]
        print(s["name"], "|", s["continent"], s["dim"], s["mood"], s["purposes"])
        print(" near:", *[f'{x} ({by[x]["name"]})' for x in s["near"]], sep="\n   ")
        print(" entangled:", *[f'{x} ({by[x]["name"]})' for x in s["entangled"]], sep="\n   ")
        return 0
    print(__doc__)
    return 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
