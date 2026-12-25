"""Professor Ved - the channel's explainer.  Style v9.1 (2026-11-21, owner: cleaner, subtler): clean flat-vector illustration, plus a cool
rim light on the shadow side, forehead and under-arm occlusion, richer eyes and brows, shirt drape and a signature.

Look: 25 years old, handsome, athletic. Black hair in a swept-up quiff with a skin fade, crisp full beard
and a distinct moustache (they meet at the mouth corners; clean skin right below the lower lip), slightly
narrow jaw. White shirt, top button open, sleeves folded below the elbow; black trousers, belt, shoes;
gold watch on his left wrist.

Rendering rules (same light as every set: warm key from the viewer's left):
  * NO outlines. Forms are separated by tone only.
  * Two-tone flat shading per surface: base + one hard-edged shadow plane (viewer's right),
    plus a small warm highlight plane on the lit side. Shadows are cool (pushed toward blue).
  * Features (eyes, brows, nostrils, lips) are drawn as dark shapes, not lines.
Every pose is generated from the SAME parts below, so he never drifts.   Run: python make.py
"""
import math
import os
import re

D = os.path.dirname(os.path.abspath(__file__))
W, H = 600, 1500

# ---------------- palette ----------------
SKIN = "#e7b089"
HAIR = "#16161b"
BEARD = "#1d1919"
SHEEN = "#474b5a"
BROW = "#141317"
IRIS = "#4a2e1c"
LIPS = "#c27f6c"
SHIRT = "#f8f8f6"
TROUSER = "#24272e"
BELT = "#141416"
SILVER = "#c9ccd1"
SHOE = "#18181b"
GOLD = "#d4a64a"
STRAP = "#3a2a20"
LINE = "#2b1d16"          # only used for tiny details now (kept for sheet palette)
RIM = "#bfe6ff"
KEY = "#fff1d6"
COOL = (46, 58, 110)


def rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def hexc(c):
    return "#%02x%02x%02x" % tuple(max(0, min(255, int(round(v)))) for v in c)


def mix(a, b, t):
    A, B = rgb(a), rgb(b)
    return hexc([A[i] * (1 - t) + B[i] * t for i in range(3)])


def shade(c, k=0.8, cool=0.2):
    r = rgb(c)
    return hexc([r[i] * k * (1 - cool) + COOL[i] * cool for i in range(3)])


def deep(c):
    return shade(c, 0.62, 0.3)


def light(c, k=0.3):
    r, w = rgb(c), rgb(KEY)
    return hexc([r[i] * (1 - k) + w[i] * k for i in range(3)])


SKIN_SH, SKIN_DEEP, SKIN_HL = shade(SKIN), deep(SKIN), light(SKIN, 0.35)
SHIRT_SH, SHIRT_DEEP = "#d6dbe5", "#bcc3d1"
TROUSER_SH, TROUSER_HL = "#16181d", "#3a3f4b"


class Svg:
    def __init__(self):
        self.defs, self.body, self.n = [], [], 0
        self.defs.append(f'<linearGradient id="fade" x1="0" y1="0" x2="0" y2="1">'
                         f'<stop offset="0" stop-color="{HAIR}" stop-opacity="1"/>'
                         f'<stop offset="0.55" stop-color="{HAIR}" stop-opacity="0.55"/>'
                         f'<stop offset="1" stop-color="{HAIR}" stop-opacity="0"/></linearGradient>')

    def uid(self, p="c"):
        self.n += 1
        return f"{p}{self.n}"

    def add(self, x):
        self.body.append(x)

    def part(self, d, base, shadow=None, hl=None, deep_d=None, shadow_col=None, hl_col=None, deep_col=None,
             line=False, **_):
        """Flat shape with hard-edged shadow / highlight planes clipped inside it. No outline."""
        cid = self.uid()
        self.defs.append(f'<clipPath id="{cid}"><path d="{d}"/></clipPath>')
        g = [f'<path d="{d}" fill="{base}"/>']
        inner = []
        if shadow:
            inner.append(f'<path d="{shadow}" fill="{shadow_col or shade(base)}"/>')
        if deep_d:
            inner.append(f'<path d="{deep_d}" fill="{deep_col or deep(base)}"/>')
        if hl:
            inner.append(f'<path d="{hl}" fill="{hl_col or light(base, 0.3)}"/>')
        if inner:
            g.append(f'<g clip-path="url(#{cid})">{"".join(inner)}</g>')
        self.add("".join(g))

    def line(self, d, w=2.0, color=None, op=1.0, cap="round"):
        self.add(f'<path d="{d}" fill="none" stroke="{color or SKIN_DEEP}" stroke-width="{w}" '
                 f'stroke-linecap="{cap}" stroke-linejoin="round" opacity="{op}"/>')

    def two_tone(self, x1, y1, x2, y2, base, sh, split=0.58, hl=None):
        """Across-the-limb gradient with a HARD edge: flat base, then flat shadow (flat-vector look)."""
        gid = self.uid("g")
        stops = []
        if hl:
            stops += [(0, hl), (0.14, hl), (0.14, base)]
        else:
            stops += [(0, base)]
        stops += [(split, base), (split, sh), (1, sh)]
        self.defs.append(f'<linearGradient id="{gid}" gradientUnits="userSpaceOnUse" x1="{x1:.1f}" y1="{y1:.1f}" '
                         f'x2="{x2:.1f}" y2="{y2:.1f}">' +
                         "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops) + '</linearGradient>')
        return gid

    def limb(self, pts, widths, base, sh, hl=None, split=0.58):
        """Tapered limb, no outline, two-tone across its width (light from the viewer's left)."""
        for i, (a, b, wa, wb) in enumerate(zip(pts, pts[1:], widths, widths[1:])):
            dx, dy = b[0] - a[0], b[1] - a[1]
            L = math.hypot(dx, dy) or 1
            nx, ny = -dy / L, dx / L
            if nx < 0:
                nx, ny = -nx, -ny
            d = (f"M{a[0]-nx*wa/2:.1f},{a[1]-ny*wa/2:.1f} L{b[0]-nx*wb/2:.1f},{b[1]-ny*wb/2:.1f} "
                 f"L{b[0]+nx*wb/2:.1f},{b[1]+ny*wb/2:.1f} L{a[0]+nx*wa/2:.1f},{a[1]+ny*wa/2:.1f} Z")
            m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
            w = (wa + wb) / 2
            gid = self.two_tone(m[0] - nx * w / 2, m[1] - ny * w / 2, m[0] + nx * w / 2, m[1] + ny * w / 2,
                                base, sh, split, hl)
            if i > 0:
                self.add(f'<circle cx="{a[0]:.1f}" cy="{a[1]:.1f}" r="{wa/2:.1f}" fill="url(#{gid})"/>')
            self.add(f'<path d="{d}" fill="url(#{gid})"/>')

    def rim(self, d, dx=-7, dy=2, color=None, op=0.5, from_x=None):
        """v9: a thin cool rim of back light along the shadow side (viewer's right) of shape d: d minus d shifted left.
        Built from a clip path and an even-odd cut (no masks: the SVG rasteriser handles clips reliably)."""
        cid = self.uid()
        self.defs.append(f'<clipPath id="{cid}"><path d="{d}"/></clipPath>')
        cut = f"M-10,-10 L{W+10},-10 L{W+10},{H+10} L-10,{H+10} Z " + shift(d, dx, dy)
        body = f'<path d="{cut}" fill-rule="evenodd" fill="{color or RIM}" opacity="{op}"/>'
        if from_x is not None:                       # only the outer contour on the shadow side
            hid = self.uid()
            self.defs.append(f'<clipPath id="{hid}"><rect x="{from_x}" y="0" width="{W}" height="{H}"/></clipPath>')
            body = f'<g clip-path="url(#{hid})">{body}</g>'
        self.add(f'<g clip-path="url(#{cid})">{body}</g>')

    def svg(self):
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">'
                f'<defs>{"".join(self.defs)}</defs>{"".join(self.body)}</svg>')


def shift(d, dx, dy):
    """Translate an absolute SVG path (M/L/C/Q/Z with x,y pairs) by (dx, dy)."""
    out = []
    for tok in re.findall(r"[MLCQZ]|-?[\d.]+,-?[\d.]+", d):
        if "," in tok:
            x, y = tok.split(",")
            out.append(f"{float(x) + dx:g},{float(y) + dy:g}")
        else:
            out.append(tok)
    return " ".join(out)


def mirror(d):
    """Mirror an absolute SVG path (M/L/C/Q/Z) around x=300."""
    out = []
    for tok in re.findall(r"[MLCQZ]|-?[\d.]+,-?[\d.]+", d):
        if "," in tok:
            x, y = tok.split(",")
            out.append(f"{600 - float(x):g},{y}")
        else:
            out.append(tok)
    return " ".join(out)


# =====================================================================================
#  2.5D: turning the flat drawing (owner, 2026-12-09: "fluid, versatile, from different angles... like a REAL person,
#  not a 2D folded paper"). The drawing is mapped onto rounded volumes: features slide across the head and chest as they
#  turn, the silhouette stays round, the far ear tucks behind the face. Relative path commands (small strands) ride along
#  with their mapped start point.
# =====================================================================================
_NUM = r"-?(?:\d+\.?\d*|\.\d+)(?:e-?\d+)?"
_ARGS = {"M": 2, "L": 2, "T": 2, "C": 6, "S": 4, "Q": 4, "A": 7, "H": 1, "V": 1, "Z": 0}


def _warp_d(d, fn):
    toks = re.findall(r"[A-Za-z]|" + _NUM, d)
    out, i, cmd, cx, cy = [], 0, None, 0.0, 0.0
    while i < len(toks):
        t = toks[i]
        if t.isalpha():
            cmd = t; out.append(t); i += 1
            if t in "Zz":
                continue
        if cmd is None:
            i += 1; continue
        up = cmd.upper()
        n = _ARGS.get(up, 2)
        vals = toks[i:i + n]
        if len(vals) < n or any(v.isalpha() for v in vals):
            i += 1; continue
        v = [float(x) for x in vals]
        if cmd.isupper():
            if up in "MLT":
                cx, cy = v; x, y = fn(*v); out.append(f"{x:.1f},{y:.1f}")
            elif up in "CSQ":
                pts = [fn(v[k], v[k + 1]) for k in range(0, n, 2)]; cx, cy = v[-2], v[-1]
                out.append(" ".join(f"{x:.1f},{y:.1f}" for x, y in pts))
            elif up == "A":
                cx, cy = v[5], v[6]; x, y = fn(v[5], v[6])
                out.append(" ".join(vals[:5]) + f" {x:.1f},{y:.1f}")
            elif up == "H":
                x, y = fn(v[0], cy); cx = v[0]; out[-1] = "L" if out[-1] == "H" else out[-1]; out.append(f"{x:.1f},{y:.1f}")
            elif up == "V":
                x, y = fn(cx, v[0]); cy = v[0]; out[-1] = "L" if out[-1] == "V" else out[-1]; out.append(f"{x:.1f},{y:.1f}")
        else:
            out.append(" ".join(vals))
        i += n
        if up == "M":
            cmd = "L" if cmd == "M" else "l"
    return " ".join(out)


def warp_svg(frag, fn):
    """Map every absolute coordinate in an SVG fragment through fn(x, y) -> (x, y)."""
    frag = re.sub(r'\sd="([^"]*)"', lambda m: f' d="{_warp_d(m.group(1), fn)}"', frag)

    def pair(m, a, b):
        x, y = fn(float(m.group(2)), float(m.group(4)))
        return f'{m.group(1)}{x:.1f}{m.group(3)}{y:.1f}"'
    frag = re.sub(r'(\scx=")(' + _NUM + r')("\s+cy=")(' + _NUM + r')"', lambda m: pair(m, 0, 0), frag)
    frag = re.sub(r'(\sx=")(' + _NUM + r')("\s+y=")(' + _NUM + r')"', lambda m: pair(m, 0, 0), frag)
    frag = re.sub(r'(\sx1=")(' + _NUM + r')("\s+y1=")(' + _NUM + r')"', lambda m: pair(m, 0, 0), frag)
    frag = re.sub(r'(\sx2=")(' + _NUM + r')("\s+y2=")(' + _NUM + r')"', lambda m: pair(m, 0, 0), frag)
    frag = re.sub(r"rotate\((" + _NUM + r")\s+(" + _NUM + r")\s+(" + _NUM + r")\)",
                  lambda m: "rotate({} {:.1f} {:.1f})".format(m.group(1), *fn(float(m.group(2)), float(m.group(3)))), frag)
    return frag


def head_turn(yaw=0.0, pitch=0.0):
    """Map for the head: yaw (deg, + = face turns to the viewer's right), pitch (deg, + = chin down)."""
    sy, cy_, sp = math.sin(math.radians(yaw)), math.cos(math.radians(yaw)), math.sin(math.radians(pitch))
    if abs(yaw) < 0.05 and abs(pitch) < 0.05:
        return None

    def f(x, y):
        nx, ny = (x - 300) / 74.0, (y - 150) / 118.0
        if (x < 238 or x > 362) and 116 < y < 184:             # ears: the far one tucks behind the face
            side = -1 if x < 300 else 1
            return x + sy * (44 if side * yaw > 0 else 10), y + sp * 8
        q = 1 - nx * nx - 0.55 * ny * ny
        z = 48 * math.sqrt(q) if q > 0 else 0.0
        if y < 140:                                            # skull and quiff turn too
            qh = 1 - ((x - 300) / 84.0) ** 2
            z = max(z, 34 * math.sqrt(qh) if qh > 0 else 0.0)
        if 280 < x < 322 and 140 < y < 205:                    # the nose stands out
            z += 15 * (1 - abs(x - 301) / 21.0) * min(1.0, (y - 140) / 30.0)
        if y > 236:                                            # the neck stays on the shoulders
            z *= max(0.0, 1 - (y - 236) / 34.0)
        return x + sy * z + (x - 300) * (cy_ - 1) * (z / 48.0), y + sp * z * 0.9
    return f


def body_turn(yaw=0.0):
    """Map for the chest: the placket, buttons and collar slide round as the torso turns (yaw deg, + = to the right)."""
    if abs(yaw) < 0.05:
        return None
    sy, cy_ = math.sin(math.radians(yaw)), math.cos(math.radians(yaw))

    def f(x, y):
        nx = (x - 300) / 165.0
        q = 1 - nx * nx
        z = 58 * math.sqrt(q) if q > 0 else 0.0
        if y > 780:
            z *= 0.5                                           # hips turn less than the chest
        return x + sy * z + (x - 300) * (cy_ - 1) * (z / 58.0), y
    return f


class _Warp:
    """Context manager: everything drawn inside is mapped through fn and optionally wrapped in a transform."""
    def __init__(self, s, fn, transform=None):
        self.s, self.fn, self.tf = s, fn, transform

    def __enter__(self):
        self.b, self.d = len(self.s.body), len(self.s.defs)
        if self.tf:
            self.s.add(f'<g transform="{self.tf}">')
        return self

    def __exit__(self, *a):
        if self.fn:
            self.s.body[self.b:] = [warp_svg(x, self.fn) for x in self.s.body[self.b:]]
            self.s.defs[self.d:] = [warp_svg(x, self.fn) for x in self.s.defs[self.d:]]
        if self.tf:
            self.s.add('</g>')


# =====================================================================================
#  HEAD (front)
# =====================================================================================
FACE = ("M300,64 C341,64 369,88 370,126 C372,152 368,176 360,196 L351,214 C340,232 322,244 300,246 "
        "C278,244 260,232 249,214 L240,196 C232,176 228,152 230,126 C231,88 259,64 300,64 Z")
BROWS = {"neutral": (0, 0), "warm": (-2, 1), "smile": (-2, 1), "talk": (-2, 0), "talk2": (-1, 0),
         "think": (5, 0), "surprised": (-10, -7), "serious": (6, -1), "laugh": (-3, 2),
         "deadpan": (4, 4), "side_eye": (3, 1), "smirk": (-1, 1)}


def head(s, expr="neutral", blink=False, look=(0, 0), mouth=None):
    # ears
    ear = "M233,134 C222,128 215,136 216,152 C217,166 224,176 236,174 Z"
    s.part(ear, SKIN, shadow="M200,160 L240,160 L240,190 L200,190 Z", shadow_col=SKIN_SH)
    s.part(mirror(ear), SKIN, shadow="M360,120 L400,120 L400,190 L360,190 Z", shadow_col=SKIN_SH)
    s.add(f'<path d="M226,142 C222,150 223,160 228,166 L230,164 C227,158 226,150 229,144 Z" fill="{SKIN_DEEP}" opacity="0.6"/>')
    s.add(f'<path d="{mirror("M226,142 C222,150 223,160 228,166 L230,164 C227,158 226,150 229,144 Z")}" fill="{SKIN_DEEP}" opacity="0.7"/>')
    # neck (shadowed by the jaw)
    s.part("M266,220 L266,304 L334,304 L334,220 Z", SKIN,
           shadow="M308,210 L340,210 L340,310 L308,310 Z", shadow_col=SKIN_SH,
           deep_d="M260,210 L340,210 L340,262 Q300,282 260,262 Z", deep_col=SKIN_SH)
    # face: base, right-side shadow plane, cheekbone light, nose
    s.part(FACE, SKIN,
           shadow=("M318,60 C352,70 376,96 376,130 C378,170 368,204 350,228 C336,244 318,252 300,254 "
                   "C322,236 340,206 346,172 C352,134 342,94 318,60 Z"), shadow_col=SKIN_SH,
           hl="M244,104 C250,86 264,74 282,70 C268,82 260,96 256,114 Z", hl_col=SKIN_HL)
    s.add(f'<path d="M248,160 C256,156 266,156 274,159 C266,161 258,165 252,170 Z" fill="{SKIN_HL}" opacity="0.25"/>')
    s.add(f'<path d="M244,178 C252,188 262,194 272,196 C262,200 250,196 244,188 Z" fill="{SKIN_SH}" opacity="0.55"/>')
    s.add('<ellipse cx="256" cy="176" rx="14" ry="7" fill="#e07e70" opacity="0.14"/>')

    # eyebrows: thick, straight, confident
    bi, bo = BROWS.get(expr, (0, 0))
    lb = (f"M246,{122+bo} C254,{113+bo} 272,{109+bi} 292,{114+bi} L291,{121+bi} C276,{118+bi} 262,{120+bo} "
          f"249,{127+bo} Z")
    s.add(f'<path d="{lb}" fill="{BROW}"/>')
    rb = mirror(lb)
    if expr == "think":
        s.add(f'<g transform="translate(0,-8) rotate(-5 330 115)"><path d="{rb}" fill="{BROW}"/></g>')
    elif expr == "smirk":                                   # one brow up: "oh really?"
        s.add(f'<g transform="translate(0,-7) rotate(-4 330 115)"><path d="{rb}" fill="{BROW}"/></g>')
    else:
        s.add(f'<path d="{rb}" fill="{BROW}"/>')
    # brow ridge / eye socket shading
    s.add(f'<path d="M250,128 C264,124 282,125 292,132 C280,130 264,130 252,134 Z" fill="{SKIN_SH}" opacity="0.3"/>')
    s.add(f'<path d="{mirror("M250,128 C264,124 282,125 292,132 C280,130 264,130 252,134 Z")}" fill="{SKIN_SH}" opacity="0.7"/>')

    # eyes: almond, slightly narrowed (confident), dark upper lid
    lx, ly = look
    open_ = {"surprised": 9, "smile": 4.5, "warm": 5.5, "laugh": 0, "think": 6, "serious": 5.5,
             "deadpan": 3.2, "side_eye": 4.2, "smirk": 5}.get(expr, 6.5)
    for side in (-1, 1):
        cx = 300 + side * 31
        if blink or expr == "laugh" or open_ == 0:
            s.line(f"M{cx-14},142 C{cx-6},147 {cx+6},147 {cx+14},142", 3.0, color=BROW)
            continue
        eye = (f"M{cx-15},142 C{cx-8},{142-open_} {cx+8},{142-open_} {cx+15},141 "
               f"C{cx+8},{142+open_*0.7} {cx-8},{142+open_*0.7} {cx-15},142 Z")
        eid = s.uid()
        s.defs.append(f'<clipPath id="{eid}"><path d="{eye}"/></clipPath>')
        s.add(f'<path d="{eye}" fill="#f6f1ea"/>')
        s.add(f'<g clip-path="url(#{eid})"><circle cx="{cx+lx}" cy="{141.5+ly}" r="6.2" fill="{IRIS}"/>'
              f'<circle cx="{cx+lx}" cy="{141.5+ly}" r="5.8" fill="none" stroke="#24150b" stroke-width="0.9" opacity="0.6"/>'
              f'<circle cx="{cx+lx}" cy="{141.5+ly}" r="3" fill="#0e0907"/>'
              f'<circle cx="{cx+lx-2}" cy="{139.5+ly}" r="1.7" fill="#fff"/>'
              f'<rect x="{cx-20}" y="120" width="40" height="{24-open_}" fill="#000" opacity="0.14"/></g>')
        lid = (f"M{cx-16},142 C{cx-8},{141-open_-1.5} {cx+8},{141-open_-1.5} {cx+16},140 "
               f"L{cx+16},{138.5} C{cx+8},{138-open_-3} {cx-8},{138-open_-3} {cx-16},{140.5} Z")
        s.add(f'<path d="{lid}" fill="{BROW}"/>')                                    # upper lid + lashes
        s.add(f'<path d="M{cx-13},{136-open_} C{cx-5},{131-open_} {cx+6},{131-open_} {cx+14},{135-open_}" '
              f'fill="none" stroke="{SKIN_SH}" stroke-width="1.6" opacity="0.35"/>')      # crease
        if expr in ("smile", "warm"):
            yb = 142 + open_ * 0.7 + 4.5                     # cheek lift sits under the eye, never across it
            s.add(f'<path d="M{cx-10},{yb+1.5:.1f} C{cx-4},{yb-1:.1f} {cx+4},{yb-1:.1f} {cx+10},{yb+1.5:.1f}" fill="none" '
                  f'stroke="{SKIN_SH}" stroke-width="1.6" opacity="0.55"/>')

    # nose: shadow plane on the right, nostrils, tip light
    s.add(f'<path d="M303,146 C307,164 313,180 314,190 C310,197 304,198 300,196 L304,190 C304,176 303,160 300,148 Z" fill="{SKIN_SH}"/>')
    s.add(f'<path d="M286,192 C284,196 286,200 292,200 C290,197 290,195 291,192 Z" fill="{SKIN_DEEP}"/>')
    s.add(f'<path d="M314,192 C316,196 314,200 308,200 C310,197 310,195 309,192 Z" fill="{SKIN_DEEP}"/>')
    s.add(f'<path d="M290,200 Q300,204 310,200 Q300,202 290,200 Z" fill="{SKIN_DEEP}" opacity="0.7"/>')
    s.add(f'<ellipse cx="296" cy="190" rx="5" ry="3" fill="{SKIN_HL}"/>')
    s.add(f'<path d="M294,150 C293,164 292,176 293,186" fill="none" stroke="{SKIN_HL}" stroke-width="3" opacity="0.8"/>')

    # beard: crisp, full, groomed; follows the jaw; open under the lower lip
    beard = ("M226,138 C225,170 230,198 242,222 C256,246 280,264 300,267 C320,264 344,246 358,222 "
             "C370,198 375,170 374,138 L361,150 C359,170 352,188 341,201 C332,211 327,220 325,232 "
             "C321,241 312,246 300,246 C288,246 279,241 275,232 C273,220 268,211 259,201 C248,188 241,170 239,150 Z")
    s.part(beard, BEARD,
           shadow="M318,256 C342,248 364,218 372,140 L390,140 L390,290 L300,290 Z", shadow_col="#0f0d0e",
           hl="M234,168 C236,192 244,212 256,228 C246,208 240,190 240,170 Z", hl_col="#2c2727")
    for d in ("M252,214 l3,9", "M262,228 l4,8", "M276,242 l3,8", "M290,250 l1,7", "M244,190 l2,9",
              "M310,250 l-1,7", "M324,242 l-3,8", "M338,228 l-4,8", "M348,214 l-3,9", "M356,190 l-2,9"):
        s.line(d, 1.4, color=SHEEN, op=0.7)
    # moustache: distinct, full, ends turn down to the mouth corners
    must = ("M272,214 C281,205 292,203 300,207 C308,203 319,205 328,214 C332,219 334,226 332,232 "
            "C328,226 322,221 314,219 C308,218 303,219 300,220 C297,219 292,218 286,219 C278,221 272,226 268,232 "
            "C266,226 268,219 272,214 Z")
    s.part(must, BEARD, shadow="M302,200 L340,200 L340,236 L302,236 Z", shadow_col="#0f0d0e",
           hl="M278,212 C285,207 293,206 298,208 C291,209 284,211 280,215 Z", hl_col="#3a3333")

    # mouth (between moustache and the clean gap under the lip)
    shapes = {
        "m1": "M290,223 Q300,222 310,223 Q307,229 300,230 Q293,229 290,223 Z",
        "m3": "M284,221 Q300,219 316,221 Q313,243 300,244 Q287,243 284,221 Z",
        "oo": "M292,222 Q300,219 308,222 Q311,233 300,237 Q289,233 292,222 Z",
        "ee": "M281,222 Q300,220 319,222 Q315,232 300,233 Q285,232 281,222 Z",
        "talk": "M287,222 Q300,220 313,222 Q310,236 300,237 Q290,236 287,222 Z",
        "talk2": "M289,222 Q300,221 311,222 Q308,231 300,232 Q292,231 289,222 Z",
        "surprised": "M292,221 Q300,218 308,221 Q310,238 300,240 Q290,238 292,221 Z",
        "laugh": "M284,221 Q300,219 316,221 Q312,240 300,241 Q288,240 284,221 Z",
    }
    mk = mouth or expr
    if mk in shapes:
        expr_m = mk
        m = shapes[mk]
        mid = s.uid()
        s.defs.append(f'<clipPath id="{mid}"><path d="{m}"/></clipPath>')
        s.add(f'<path d="{m}" fill="#3a1612"/>')
        teeth_h = {"ee": 8, "m1": 3, "oo": 3}.get(expr_m, 6)
        s.add(f'<g clip-path="url(#{mid})"><rect x="278" y="218" width="44" height="{teeth_h}" fill="#f1ece4"/>'
              + ('' if expr_m in ("m1", "ee") else f'<ellipse cx="300" cy="{240 if expr_m != "m3" else 245}" rx="10" ry="6" fill="#b4504e"/>')
              + '</g>')
        bottom = {"m1": 230, "ee": 233, "oo": 237, "talk": 237, "talk2": 232, "m3": 244, "surprised": 240, "laugh": 241}.get(expr_m, 237)
        half = {"oo": 7, "m1": 9, "ee": 12, "m3": 11}.get(expr_m, 10)
        s.add(f'<path d="M{300-half},{bottom+1} Q300,{bottom+7} {300+half},{bottom+1} Q300,{bottom+4} {300-half},{bottom+1} Z" fill="{LIPS}"/>')
    else:
        if expr == "smirk":                                 # one corner pulled up
            s.add('<path d="M286,227 Q301,229 317,216" fill="none" stroke="#5a2c22" stroke-width="2.6" stroke-linecap="round"/>')
            s.add(f'<path d="M290,230 Q303,237 313,224 Q303,233 290,230 Z" fill="{LIPS}"/>')
        else:
            curve = {"smile": 7, "warm": 5, "serious": 1, "think": 2, "deadpan": 0, "side_eye": -1}.get(expr, 3)
            s.add(f'<path d="M286,224 Q300,{224+curve} 314,224" fill="none" stroke="#5a2c22" stroke-width="2.6" stroke-linecap="round"/>')
            s.add(f'<path d="M289,227 Q300,{236+curve*0.4:.1f} 311,227 Q300,{231+curve*0.3:.1f} 289,227 Z" fill="{LIPS}"/>')
    s.add(f'<path d="M292,241 Q300,244 308,241" fill="none" stroke="{SKIN_SH}" stroke-width="2" opacity="0.8"/>')  # chin dimple


    # hair: swept-up quiff, black, with a skin fade on the sides
    for d in ("M231,156 C226,130 228,106 238,90 L252,98 C244,112 240,132 240,158 Z",):
        s.add(f'<path d="{d}" fill="url(#fade)"/>')
        s.add(f'<path d="{mirror(d)}" fill="url(#fade)"/>')
    hair = ("M232,130 C226,104 230,80 244,64 C254,52 268,44 284,40 C292,28 306,20 324,20 C344,20 362,30 372,46 "
            "C382,62 384,84 378,104 C376,114 374,122 372,130 C368,114 360,102 348,96 C336,90 322,88 308,90 "
            "C292,86 276,88 264,94 C250,100 240,112 236,122 C234,125 233,128 232,130 Z")
    s.part(hair, HAIR,
           shadow="M336,18 C368,24 388,52 384,84 C382,104 376,118 372,132 L356,98 C368,76 362,44 336,30 Z",
           shadow_col="#0b0b0e",
           hl="M250,70 C262,52 282,40 304,34 C318,24 336,22 350,26 C332,30 316,38 302,48 C284,56 268,68 258,84 Z",
           hl_col=SHEEN)
    for d in ("M262,86 C270,66 292,50 320,42", "M284,86 C298,66 322,54 350,52", "M306,88 C322,72 344,66 366,70"):
        s.line(d, 2.2, color="#5a5f70", op=0.7)
    for d in ("M286,42 C292,34 300,30 310,30 C302,36 296,42 292,50 Z", "M328,24 C340,22 352,26 360,34 C350,32 340,32 332,34 Z"):
        s.add(f'<path d="{d}" fill="#0b0b0e"/>')                  # lock separations
    s.add(f'<path d="M298,26 C316,18 336,16 352,22 C336,22 318,28 306,36 Z" fill="#6a7083" opacity="0.55"/>')


# =====================================================================================
#  BODY (front)
# =====================================================================================
TORSO = ("M300,290 C268,290 204,294 170,304 C146,312 136,330 136,356 L140,404 C148,432 162,452 172,470 "
         "C176,560 182,660 190,786 L410,786 C418,660 424,560 428,470 C438,452 452,432 460,404 L464,356 "
         "C464,330 454,312 430,304 C396,294 332,290 300,290 Z")


def _leg_open(s, lift, hip_x):
    """Start a group that shortens one leg from the hip (a lifted / bent leg) by `lift` px."""
    if lift <= 0.5:
        return False
    k = 1 - lift / 658.0
    s.add(f'<g transform="translate({hip_x},796) scale({1 + lift / 2600:.4f},{k:.4f}) translate({-hip_x},-796)">')
    return True


def legs(s, lift=(0.0, 0.0)):
    """lift = (left, right) in px: walking steps and jump tucks (0 = standing)."""
    leg = "M192,796 L298,796 L292,1404 L222,1404 C214,1180 204,980 192,796 Z"
    shoe = ("M216,1396 L294,1396 L296,1430 C296,1446 288,1454 272,1454 L190,1454 C176,1454 172,1440 182,1432 "
            "C194,1422 206,1412 216,1396 Z")
    g = _leg_open(s, lift[0], 245)
    s.part(leg, TROUSER, shadow="M258,780 L304,780 L300,1412 L266,1412 Z", shadow_col=TROUSER_SH,
           hl="M200,840 L214,840 L230,1390 L222,1390 Z", hl_col=TROUSER_HL)
    s.part(shoe, SHOE, shadow="M240,1440 L300,1440 L300,1460 L240,1460 Z", shadow_col="#0a0a0c",
           hl="M190,1432 C200,1424 214,1422 226,1424 L222,1430 Z", hl_col="#4a4d58")
    if g:
        s.add('</g>')
    g = _leg_open(s, lift[1], 355)
    s.part(mirror(leg), TROUSER, shadow="M318,780 L420,780 L420,1412 L346,1412 Z", shadow_col=TROUSER_SH,
           hl=mirror("M290,840 L298,840 L294,1390 L288,1390 Z"), hl_col=TROUSER_HL)
    s.part(mirror(shoe), SHOE, shadow="M300,1380 L440,1380 L440,1460 L300,1460 Z", shadow_col="#0a0a0c",
           hl=mirror("M190,1432 C200,1424 214,1422 226,1424 L222,1430 Z"), hl_col="#3a3d46")
    if g:
        s.add('</g>')
    _legs_rest(s)


def _legs_rest(s):
    s.add(f'<path d="M296,800 L300,880 L304,800 Z" fill="{TROUSER_SH}"/>')       # fly shadow


def torso(s):
    s.part(TORSO, SHIRT,
           shadow="M346,290 C406,296 466,316 464,374 C460,422 444,450 430,474 L414,790 L372,790 C392,660 396,500 382,320 Z",
           shadow_col=SHIRT_SH,
           deep_d="M138,392 C148,428 162,452 174,472 L184,472 C172,448 160,422 150,392 Z", deep_col=SHIRT_SH)
    # chest & fabric planes (fitted shirt on an athletic body)
    s.add(f'<path d="M196,452 C230,486 270,488 294,472 C270,494 230,494 200,466 Z" fill="{SHIRT_SH}"/>')
    s.add(f'<path d="M404,452 C370,486 330,488 306,472 C330,494 370,494 400,466 Z" fill="{SHIRT_DEEP}"/>')
    for d in ("M236,600 C254,610 276,610 292,602 C276,614 252,614 236,600 Z", "M206,760 C220,744 236,742 250,756 C236,752 220,754 206,760 Z",
              "M350,756 C364,742 380,744 394,760 C380,754 364,752 350,756 Z", "M238,520 C256,530 276,530 292,522 C276,534 254,534 238,520 Z"):
        s.add(f'<path d="{d}" fill="{SHIRT_SH}"/>')
    # neck opening (top button open) + collar
    s.part("M276,296 L324,296 L300,360 Z", SKIN, shadow="M300,290 L330,290 L300,364 Z", shadow_col=SKIN_SH)
    s.add(f'<path d="M288,312 Q300,318 312,312" fill="none" stroke="{SKIN_SH}" stroke-width="2" opacity="0.8"/>')
    lc = "M266,284 C258,296 256,314 260,334 L292,350 L276,298 Z"
    s.part(lc, SHIRT, shadow="M256,320 L292,320 L292,352 L256,352 Z", shadow_col=SHIRT_SH)
    s.part(mirror(lc), SHIRT, shadow=mirror(lc), shadow_col=SHIRT_SH)
    s.add(f'<path d="M268,286 Q300,280 332,286 L326,292 Q300,288 274,292 Z" fill="{SHIRT_SH}"/>')   # collar band
    # placket + buttons
    s.add(f'<path d="M298,360 L302,360 L304,786 L298,786 Z" fill="{SHIRT_SH}"/>')
    for y in (420, 490, 560, 630, 700, 770):
        s.add(f'<circle cx="304" cy="{y}" r="3.6" fill="#e2e5eb"/><circle cx="304" cy="{y}" r="1.6" fill="#b9bfcb"/>')
    for d in ("M196,770 C230,760 262,764 290,778 C262,772 228,772 200,780 Z", "M310,778 C340,764 372,760 404,770 L400,780 C372,772 340,772 310,778 Z"):
        s.add(f'<path d="{d}" fill="{SHIRT_DEEP}" opacity="0.35"/>')               # blouse over the belt
    # belt
    s.part("M188,786 L412,786 L414,814 L186,814 Z", BELT, shadow="M300,780 L420,780 L420,820 L300,820 Z", shadow_col="#0a0a0b")
    s.add(f'<rect x="286" y="788" width="28" height="24" rx="3" fill="none" stroke="{SILVER}" stroke-width="4"/>')


# ---------------- arms & hands ----------------
def hand(s, wrist, angle, kind, flip=False, watch=False):
    """Natural hand, no outline, two-tone. Local coords: wrist at (0,0), fingers toward +y."""
    x, y = wrist
    th = math.radians(angle)
    lx, ly = -math.cos(th), math.sin(th)               # world light direction (from the viewer's left) in local frame
    if flip:
        lx = -lx
    gid = s.two_tone(28 * lx, 28 * ly, -28 * lx, -28 * ly, SKIN, SKIN_SH, 0.6, SKIN_HL)
    F = f"url(#{gid})"
    g = []
    if kind == "relaxed":
        g.append(f'<path d="M-17,-10 C-22,12 -24,38 -20,62 C-18,80 -16,96 -12,110 C-10,118 -3,118 -2,110 L-1,92 '
                 f'C1,104 2,118 6,124 C9,128 15,126 15,118 L14,96 C16,104 18,112 22,114 C26,116 28,110 27,104 '
                 f'C26,86 24,62 23,40 C22,20 21,6 17,-10 Z" fill="{F}"/>')
        g.append(f'<path d="M20,18 C30,26 34,42 32,56 C31,64 25,66 22,60 C22,48 20,36 16,28 Z" fill="{F}"/>')   # thumb
        g.append(f'<path d="M-6,70 C-5,84 -3,96 -2,108 M6,74 C7,90 8,104 8,118 M15,76 C17,88 18,98 20,108" '
                 f'fill="none" stroke="{SKIN_DEEP}" stroke-width="1.6" opacity="0.6"/>')
    elif kind == "open":       # palm toward viewer, fingers spread (rotated to point up)
        g.append(f'<path d="M-22,-8 C-26,14 -26,38 -22,56 L22,56 C26,38 26,14 22,-8 Z" fill="{F}"/>')
        for fx, ln, w_ in ((-17, 40, 10), (-6, 48, 10.5), (6, 46, 10.5), (17, 38, 9.5)):
            g.append(f'<path d="M{fx},52 L{fx*1.12:.1f},{52+ln}" stroke="{F}" stroke-width="{w_}" stroke-linecap="round"/>')
        g.append(f'<path d="M-22,22 C-36,30 -44,42 -48,56" stroke="{F}" stroke-width="12" stroke-linecap="round" fill="none"/>')
        g.append(f'<path d="M-14,36 Q0,44 14,34" fill="none" stroke="{SKIN_DEEP}" stroke-width="1.6" opacity="0.6"/>')
    elif kind == "point":
        g.append(f'<path d="M-20,-8 C-25,16 -22,50 -10,62 L16,62 C26,52 26,16 20,-8 Z" fill="{F}"/>')
        g.append(f'<path d="M10,56 L12,116" stroke="{F}" stroke-width="11" stroke-linecap="round"/>')
        g.append(f'<path d="M-20,22 C-28,34 -22,46 -10,48" stroke="{F}" stroke-width="11" stroke-linecap="round" fill="none"/>')
        g.append(f'<path d="M-16,50 q8,10 18,8 M-18,38 q10,8 20,6" fill="none" stroke="{SKIN_DEEP}" stroke-width="1.6" opacity="0.6"/>')
    elif kind == "chin":
        g.append(f'<path d="M-20,-8 C-28,24 -24,58 -6,68 C8,74 22,64 26,48 C30,30 26,8 20,-8 Z" fill="{F}"/>')
        g.append(f'<path d="M-20,20 C-32,34 -28,50 -16,56" stroke="{F}" stroke-width="11" stroke-linecap="round" fill="none"/>')
        g.append(f'<path d="M-14,46 q12,8 30,0 M-16,58 q12,6 26,-2" fill="none" stroke="{SKIN_DEEP}" stroke-width="1.6" opacity="0.6"/>')
    elif kind == "tuck":       # hand tucked under the opposite arm (arms crossed): only the fingers show
        g.append(f'<path d="M-18,-8 C-22,10 -20,30 -12,40 L14,40 C20,30 22,10 18,-8 Z" fill="{F}"/>')
        g.append(f'<path d="M-10,30 L-10,40 M0,32 L0,42 M10,30 L10,40" fill="none" stroke="{SKIN_DEEP}" stroke-width="1.6" opacity="0.6"/>')
    if watch:
        g.append(f'<rect x="-21" y="-12" width="42" height="12" rx="3" fill="{STRAP}"/>'
                 f'<circle cx="0" cy="-6" r="8.5" fill="{GOLD}"/><circle cx="0" cy="-6" r="5.5" fill="#f4efe4"/>')
    sx = -1.25 if flip else 1.25
    s.add(f'<g transform="translate({x:.1f},{y:.1f}) rotate({angle:.1f})"><g transform="scale({sx},1.25)">{"".join(g)}</g></g>')


SLEEVE, FOREARM = 90, 62


def arm(s, shoulder, elbow, wrist, kind, flip, upper=True, watch=False):
    """Shirt sleeve folded below the elbow, then the bare forearm and the hand. No gaps, no outlines."""
    dx, dy = wrist[0] - elbow[0], wrist[1] - elbow[1]
    L = math.hypot(dx, dy) or 1
    ux, uy = dx / L, dy / L
    nx, ny = -uy, ux
    if nx < 0:
        nx, ny = -nx, -ny
    roll = (elbow[0] + 0.3 * dx, elbow[1] + 0.3 * dy)
    a = (roll[0] - ux * 13, roll[1] - uy * 13)
    b = (roll[0] + ux * 13, roll[1] + uy * 13)
    wx = (wrist[0] + ux * 14, wrist[1] + uy * 14)
    fm = (b[0] + (wx[0] - b[0]) * 0.35, b[1] + (wx[1] - b[1]) * 0.35)
    s.limb([b, fm, wx], [FOREARM, FOREARM + 4, FOREARM - 18], SKIN, SKIN_SH, SKIN_HL, 0.6)
    if upper:
        s.limb([shoulder, elbow, roll], [SLEEVE, SLEEVE - 6, SLEEVE - 8], SHIRT, SHIRT_SH, None, 0.62)
    else:
        s.limb([elbow, roll], [SLEEVE - 6, SLEEVE - 8], SHIRT, SHIRT_SH, None, 0.62)
    hw = (SLEEVE + 2) / 2
    band = (f"M{a[0]+nx*hw:.1f},{a[1]+ny*hw:.1f} Q{roll[0]+nx*(hw+4):.1f},{roll[1]+ny*(hw+4):.1f} {b[0]+nx*hw:.1f},{b[1]+ny*hw:.1f} "
            f"L{b[0]-nx*hw:.1f},{b[1]-ny*hw:.1f} Q{roll[0]-nx*(hw+4):.1f},{roll[1]-ny*(hw+4):.1f} {a[0]-nx*hw:.1f},{a[1]-ny*hw:.1f} Z")
    gid = s.two_tone(roll[0] - nx * hw, roll[1] - ny * hw, roll[0] + nx * hw, roll[1] + ny * hw, SHIRT, SHIRT_SH, 0.62)
    s.add(f'<path d="{band}" fill="url(#{gid})"/>')
    s.add(f'<path d="M{a[0]+nx*hw:.1f},{a[1]+ny*hw:.1f} L{a[0]-nx*hw:.1f},{a[1]-ny*hw:.1f}" stroke="{SHIRT_DEEP}" stroke-width="2.4"/>')
    s.add(f'<path d="M{roll[0]+nx*hw:.1f},{roll[1]+ny*hw:.1f} L{roll[0]-nx*hw:.1f},{roll[1]-ny*hw:.1f}" stroke="{SHIRT_SH}" stroke-width="2"/>')
    # elbow crease: a short fold across the sleeve just above the elbow, measured along the upper arm so it always
    # sits inside the sleeve (it used to follow the forearm and could land outside the body on folded arms)
    ex, ey = elbow[0] - shoulder[0], elbow[1] - shoulder[1]
    eL = math.hypot(ex, ey) or 1
    ex, ey = ex / eL, ey / eL
    px, py = -ey, ex
    cx, cy = elbow[0] - ex * 24, elbow[1] - ey * 24
    hw2 = (SLEEVE - 6) * 0.3
    s.add(f'<path d="M{cx-px*hw2:.1f},{cy-py*hw2:.1f} Q{cx+ex*6:.1f},{cy+ey*6:.1f} {cx+px*hw2:.1f},{cy+py*hw2:.1f}" '
          f'fill="none" stroke="{SHIRT_SH}" stroke-width="2.6" stroke-linecap="round"/>')
    hand(s, wrist, math.degrees(math.atan2(-dx, dy)), kind, flip, watch)


L_SH, R_SH = (166, 348), (434, 348)
ARMS = {
    "down": [(L_SH, (142, 576), (146, 776), "relaxed", False), (R_SH, (458, 576), (454, 776), "relaxed", False)],
    "explain": [(L_SH, (132, 592), (84, 462), "open", False), (R_SH, (458, 576), (454, 776), "relaxed", False)],
    "point": [(L_SH, (106, 444), (50, 320), "point", False), (R_SH, (458, 576), (454, 776), "relaxed", False)],
    "shrug": [(L_SH, (120, 566), (44, 470), "open", False), (R_SH, (480, 566), (556, 470), "open", False)],
    "think": [(L_SH, (196, 604), (266, 352), "chin", True), (R_SH, (458, 576), (454, 776), "relaxed", False)],
    "welcome": [(L_SH, (128, 576), (80, 704), "open", False), (R_SH, (472, 576), (520, 704), "open", False)],
    "both_explain": [(L_SH, (132, 592), (84, 462), "open", False), (R_SH, (468, 592), (516, 462), "open", False)],
    # arms folded: his left forearm (with the watch) underneath, his right forearm on top
    "crossed": [(R_SH, (462, 552), (222, 486), "tuck", True), (L_SH, (138, 552), (378, 510), "tuck", True)],
}


SIG = os.environ.get("VED_SIG", "pen,pin")   # owner pick 2026-11-21: A + B      # v9 signature candidates: "pen" | "pin" | "specs" (owner picks one)


def signature_torso(s, sig):
    if "pen" in sig:                          # breast pocket with a gold mechanical pencil: the tool that draws the ideas
        s.add(f'<rect x="236" y="366" width="9" height="44" rx="3" fill="{GOLD}"/>'
              f'<rect x="242" y="366" width="3" height="44" rx="1.5" fill="#b8892f"/>'
              f'<rect x="236" y="359" width="9" height="9" rx="2" fill="#2b2b30"/>')
        s.add(f'<path d="M212,402 L266,401 L266,444 Q239,450 212,445 Z" fill="{SHIRT}"/>'
              f'<path d="M212,445 Q239,451 266,444" fill="none" stroke="{SHIRT_SH}" stroke-width="2.4"/>'
              f'<path d="M212,402 L266,401" stroke="{SHIRT_SH}" stroke-width="2.4"/>'
              f'<path d="M214,407 L264,406" stroke="{SHIRT_SH}" stroke-width="1" stroke-dasharray="3 3" opacity="0.8"/>')
    if "pin" in sig:                          # a small spark pin on the chest by the collar: the channel's mark
        s.add(f'<g transform="translate(226,334) scale(1.05)"><circle r="11" fill="#16232b"/>'
              f'<path d="M0,-8 L2.4,-2.4 L8,0 L2.4,2.4 L0,8 L-2.4,2.4 L-8,0 L-2.4,-2.4 Z" fill="{GOLD}"/>'
              f'<circle r="11" fill="none" stroke="{GOLD}" stroke-width="1.6"/></g>')


def signature_head(s, sig):
    if "specs" in sig:                        # reading glasses pushed up into the quiff
        for cx in (276, 328):
            s.add(f'<ellipse cx="{cx}" cy="58" rx="21" ry="13" fill="#9fd3e6" opacity="0.25"/>'
                  f'<ellipse cx="{cx}" cy="58" rx="21" ry="13" fill="none" stroke="#2a1d16" stroke-width="5"/>')
        s.add('<path d="M297,56 Q302,50 307,56" fill="none" stroke="#2a1d16" stroke-width="4"/>'
              '<ellipse cx="270" cy="54" rx="6" ry="3" fill="#fff" opacity="0.5"/>')


# ---------------- wardrobe: role pieces (owner 2026-11-22, widened 2026-12-25) ----------------
# Ved is always Ved: same face, quiff, beard, gold pencil and proportions. His outfit follows the topic (owner 2026-12-25:
# "medical, then doctor style; engineering, then engineering style"): rig_args {"wear": "labcoat,stethoscope"}. The
# production planner (autopilot/production.py DOMAINS) picks it per video.
WEAR_ITEMS = ("jacket", "blazer", "labcoat", "trench", "goggles", "sunglasses", "hardhat", "headset", "cap", "sash", "scarf",
              "badge", "stethoscope", "hivis")
COATS = {"jacket": ("#3d2a20", "#251812", "#170e09", "#5a4032"),        # leather: base, shadow, deep, sheen
         "blazer": ("#2b3551", "#1b2238", "#121828", "#3d4a6e"),
         "labcoat": ("#e4ebf2", "#c2cdd8", "#9aabbc", "#f7f9fb"),        # doctor / scientist (cooler than the shirt)
         "trench": ("#b08a5a", "#8d6b42", "#6e5232", "#c9a674")}         # detective, dark files


class _Sleeves:
    """draw the sleeves / shoulder caps in the coat's colours, then put the shirt colours back"""
    def __init__(self, coat):
        self.coat = coat

    def __enter__(self):
        global SHIRT, SHIRT_SH, SHIRT_DEEP
        self.old = (SHIRT, SHIRT_SH, SHIRT_DEEP)
        if self.coat:
            SHIRT, SHIRT_SH, SHIRT_DEEP = COATS[self.coat][:3]

    def __exit__(self, *a):
        global SHIRT, SHIRT_SH, SHIRT_DEEP
        SHIRT, SHIRT_SH, SHIRT_DEEP = self.old


def wear_torso(s, wear):
    coat = next((c for c in COATS if c in wear), None)
    if coat:
        base, sh, deep, sheen = COATS[coat]
        left = ("M268,288 C232,291 198,297 170,304 C146,312 136,330 136,356 L140,404 C148,432 162,452 172,470 "
                "L178,838 L264,842 L264,436 L234,384 L252,332 Z")
        s.part(left, base, shadow="M150,330 L196,330 L206,842 L178,842 Z", shadow_col=sh)
        s.part(mirror(left), base, shadow=mirror("M268,300 L240,380 L264,436 L264,842 L300,842 L300,300 Z"), shadow_col=deep)
        lapel = "M268,288 L252,332 L234,384 L264,436 L276,330 Z"
        s.add(f'<path d="{lapel}" fill="{sheen}"/><path d="{mirror(lapel)}" fill="{sh}"/>')
        s.add(f'<path d="M190,560 C200,620 204,700 200,820" fill="none" stroke="{sheen}" stroke-width="5" opacity="0.6"/>')
        if coat in ("labcoat", "trench"):                      # long coats: tails over the hips and thighs
            tail = "M178,836 L264,840 L262,1010 L172,1000 Z"
            s.add(f'<path d="{tail}" fill="{base}"/><path d="{mirror(tail)}" fill="{sh}"/>'
                  f'<path d="M262,840 L262,1010" stroke="{deep}" stroke-width="3"/>')
        if coat == "labcoat":                                  # breast pocket, side pockets, long hem
            s.add(f'<path d="M188,520 L238,516 L240,560 L190,564 Z" fill="{sh}" opacity="0.8"/>'
                  f'<path d="M180,700 L240,696 M360,696 L420,700" stroke="{deep}" stroke-width="5" stroke-linecap="round"/>'
                  f'<path d="M264,500 L264,836" stroke="{deep}" stroke-width="3" opacity="0.8"/>')
            for y in (540, 620, 700):
                s.add(f'<circle cx="252" cy="{y}" r="5" fill="{deep}"/>')
        elif coat == "trench":                                 # belt, buckle, epaulette line
            s.add(f'<path d="M172,640 L428,640 L428,668 L172,668 Z" fill="{deep}"/>'
                  f'<rect x="282" y="636" width="36" height="36" rx="5" fill="none" stroke="{GOLD}" stroke-width="5"/>'
                  f'<path d="M170,312 L244,300" stroke="{sh}" stroke-width="9" stroke-linecap="round"/>')
            for y in (560, 720):
                s.add(f'<circle cx="236" cy="{y}" r="7" fill="{deep}"/><circle cx="364" cy="{y}" r="7" fill="{deep}"/>')
        elif coat == "jacket":                                 # zip line and a pocket welt
            s.add(f'<path d="M262,520 L262,830" stroke="{SILVER}" stroke-width="3" opacity="0.7"/>'
                  f'<path d="M196,640 L246,632" stroke="{deep}" stroke-width="5" stroke-linecap="round"/>')
        else:
            for y in (600, 680):
                s.add(f'<circle cx="252" cy="{y}" r="6" fill="{deep}"/>')
    if "hivis" in wear:                                        # engineer's high-visibility vest with reflective bands
        vest = "M206,320 L270,300 L272,820 L196,820 L190,420 Z"
        s.add(f'<path d="{vest}" fill="#ff7a1a"/><path d="{mirror(vest)}" fill="#e8650d"/>')
        for y in (560, 690):
            s.add(f'<path d="M192,{y} L272,{y} L272,{y + 26} L192,{y + 26} Z" fill="#dfe6ea"/>'
                  f'<path d="M328,{y} L408,{y} L408,{y + 26} L328,{y + 26} Z" fill="#c9d1d6"/>')
    if "stethoscope" in wear:                                  # tubing round the neck, chest piece on the right
        s.add('<path d="M246,292 C238,360 250,430 284,470 M354,292 C362,360 348,420 330,470" fill="none" stroke="#2a2f38" '
              'stroke-width="8" stroke-linecap="round"/>'
              '<path d="M284,470 C296,500 318,500 330,470" fill="none" stroke="#2a2f38" stroke-width="8"/>'
              '<path d="M307,498 C310,540 330,560 352,566" fill="none" stroke="#2a2f38" stroke-width="7"/>'
              '<circle cx="358" cy="570" r="17" fill="#b9c0c8"/><circle cx="358" cy="570" r="10" fill="#8c949e"/>')
    if "scarf" in wear:
        s.add('<path d="M262,282 C280,300 320,300 338,282 L346,318 C320,334 280,334 254,318 Z" fill="#b8323a"/>'
              '<path d="M318,318 L340,320 L336,452 L310,446 Z" fill="#9c2830"/>'
              '<path d="M310,446 L336,452 L334,470 L308,464 Z" fill="#7d1f26"/>')
    if "sash" in wear:                                         # mayor's sash, right shoulder to left hip, with a medal
        s.add('<path d="M406,300 L442,322 L214,800 L180,780 Z" fill="#b22f35"/>'
              '<path d="M406,300 L414,305 L188,785 L180,780 Z" fill="#e2b24e"/>'
              '<path d="M434,317 L442,322 L214,800 L206,795 Z" fill="#e2b24e"/>')
        s.add(f'<circle cx="300" cy="600" r="24" fill="{GOLD}"/><circle cx="300" cy="600" r="17" fill="#e9c46a"/>'
              f'<path d="M300,588 L304,597 L313,598 L306,604 L308,613 L300,608 L292,613 L294,604 L287,598 L296,597 Z" fill="#a8792a"/>')
    if "badge" in wear:                                        # lanyard + ID card (fictional, no logos)
        s.add('<path d="M276,300 L292,500 M324,300 L308,500" stroke="#2f6fd0" stroke-width="7" fill="none"/>')
        s.add('<rect x="268" y="496" width="64" height="86" rx="8" fill="#f2f4f7" stroke="#c9ccd1" stroke-width="3"/>'
              '<rect x="280" y="510" width="40" height="30" rx="4" fill="#9fb4cc"/>'
              '<rect x="280" y="550" width="40" height="6" rx="3" fill="#7a8899"/><rect x="280" y="562" width="28" height="6" rx="3" fill="#7a8899"/>')


def wear_head(s, wear):
    if "hardhat" in wear:
        s.add('<path d="M214,104 C210,40 254,8 300,8 C346,8 390,40 386,104 Z" fill="#f2b632"/>'
              '<path d="M300,8 C346,8 390,40 386,104 L352,104 C356,52 336,18 300,8 Z" fill="#d1931c"/>'
              '<path d="M292,10 L308,10 L310,104 L290,104 Z" fill="#f7cb5e"/>'
              '<path d="M196,98 L404,98 Q410,112 398,116 L202,116 Q190,112 196,98 Z" fill="#e0a426"/>')
    if "cap" in wear:                                          # captain's cap, sitting high on the quiff
        s.add('<g transform="translate(0,-18)">' '<path d="M222,96 C214,52 252,24 300,22 C352,20 392,46 380,96 Z" fill="#f4f4f2"/>'
              '<path d="M220,86 L382,86 L380,104 L222,104 Z" fill="#1d2433"/>'
              '<path d="M226,102 C262,124 338,124 374,102 L368,112 C336,132 264,132 232,112 Z" fill="#101318"/>'
              f'<ellipse cx="300" cy="94" rx="18" ry="11" fill="{GOLD}"/><path d="M290,94 L310,94" stroke="#8a6420" stroke-width="3"/></g>')
    if "goggles" in wear:                                      # pushed up on the forehead
        s.add('<path d="M224,92 C260,80 340,80 378,92 L378,106 C340,94 260,94 224,106 Z" fill="#3a2a20"/>')
        for cx in (270, 330):
            s.add(f'<circle cx="{cx}" cy="90" r="25" fill="#8a6a3a"/><circle cx="{cx}" cy="90" r="19" fill="#5fb8c9"/>'
                  f'<circle cx="{cx}" cy="90" r="19" fill="url(#none)" opacity="0"/>'
                  f'<path d="M{cx-10},{82} A12,12 0 0 1 {cx+4},{77}" stroke="#fff" stroke-width="4" fill="none" opacity="0.7"/>')
        s.add('<rect x="292" y="84" width="16" height="10" rx="3" fill="#8a6a3a"/>')
    if "sunglasses" in wear:
        for cx in (269, 331):
            s.add(f'<path d="M{cx-23},128 L{cx+23},128 L{cx+20},150 Q{cx},160 {cx-20},150 Z" fill="#14161b"/>'
                  f'<path d="M{cx-14},133 L{cx-4},133 L{cx-12},146 Z" fill="#fff" opacity="0.35"/>')
        s.add('<path d="M292,132 Q300,127 308,132" stroke="#14161b" stroke-width="5" fill="none"/>'
              '<path d="M246,131 L228,136 M354,131 L372,136" stroke="#14161b" stroke-width="5"/>')
    if "headset" in wear:
        s.add('<path d="M222,150 C214,60 386,60 378,150" fill="none" stroke="#22252c" stroke-width="12" stroke-linecap="round"/>')
        for x in (206, 370):
            s.add(f'<rect x="{x}" y="122" width="26" height="56" rx="12" fill="#2e323b"/><rect x="{x+4}" y="128" width="8" height="44" rx="4" fill="#4a505c"/>')
        s.add('<path d="M384,168 C392,210 364,226 330,222" fill="none" stroke="#2e323b" stroke-width="6" stroke-linecap="round"/>'
              '<ellipse cx="328" cy="222" rx="9" ry="7" fill="#14161b"/>')


def figure(pose="down", expr="neutral", blink=False, look=(0, 0), mouth=None, arms=None, lift=(0.0, 0.0), shadow=True, sig=None,
           layer="all", wear="", yaw=0.0, pitch=0.0, roll=0.0, body_yaw=0.0, breath=0.0, weight=0.0, lean=0.0):
    """layer: "all", or one depth layer for the 3D standee - "body" (legs, back arms, torso), "head", "front" (forearms
    in front of the body).  arms: optional list of (shoulder, elbow, wrist, hand_kind, forearm_in_front) - used by the renderer
    to interpolate smoothly between poses. lift: leg lifts for walking/jumping. shadow: draw the floor shadow
    (the renderer draws its own when the character moves).
    Living body (2026-12-09): yaw / pitch / roll turn and tilt the head (deg), body_yaw turns the chest, breath (-1..1)
    lifts the chest and shoulders, weight (-1..1) shifts his weight onto one leg (hips over it, the other knee eases),
    lean (0..1) brings the upper body toward the camera."""
    s = Svg()
    bt = body_turn(body_yaw)
    if weight:                                                # the relaxed leg softens
        k = abs(weight) * 9
        lift = (lift[0] + (k if weight > 0 else 0), lift[1] + (k if weight < 0 else 0))
    up_tf = (f"translate({weight * -7:.2f},{-2.6 * breath:.2f}) rotate({weight * 1.3:.2f} 300 800) "
             f"translate(300,800) scale({1 + 0.03 * lean:.4f}) translate(-300,-800)")
    neck_dx = (bt(300, 300)[0] - 300) if bt else 0.0
    want = (lambda part: layer in ("all", part))
    if shadow and layer == "all":
        s.add('<ellipse cx="300" cy="1456" rx="190" ry="20" fill="#000" opacity="0.22"/>')
    arms = arms if arms is not None else ARMS[pose]
    sig = SIG if sig is None else sig
    wear = {w.strip() for w in (wear or "").split(",") if w.strip()}
    coat = next((c for c in COATS if c in wear), None)
    if coat:
        sig = sig.replace("pen", "")                          # the pocket is under the coat; the pin goes on the lapel
    if bt:                                                    # arms ride with the turning shoulders
        arms = [(bt(*sh), (el[0] + bt(*sh)[0] - sh[0], el[1]), (wr[0] + bt(*sh)[0] - sh[0], wr[1]), kd, fr)
                for sh, el, wr, kd, fr in arms]
    if want("body"):
        legs(s, lift)
    s.add(f'<g transform="{up_tf}">')
    if want("body"):
        with _Sleeves(coat):
            for shoulder, elbow, wrist, kind, front in arms:  # sleeves sit behind the torso's shoulder line
                if not front:
                    arm(s, shoulder, elbow, wrist, kind, shoulder[0] > 300, watch=shoulder[0] > 300)
        with _Warp(s, bt):
            torso(s)
            if wear:
                wear_torso(s, wear)
        with _Sleeves(coat):
            for right in (False, True):                       # shoulder caps over the sleeve tops
                d = "M170,304 C146,312 136,330 136,356 L140,404 C152,410 174,406 190,392 C200,370 202,332 198,306 Z"
                d = mirror(d) if right else d
                s.part(d, SHIRT, shadow="M408,290 L470,290 L470,420 L408,420 Z" if right else None, shadow_col=SHIRT_SH)
        with _Warp(s, bt):
            signature_torso(s, sig)
    if want("head"):
        with _Warp(s, head_turn(yaw, pitch), f"translate({neck_dx:.2f},{abs(pitch) * 0.25:.2f}) rotate({roll:.2f} 300 290)"):
            head(s, expr, blink, look, mouth)
            signature_head(s, sig)
            if wear:
                wear_head(s, wear)
    if want("front"):
      with _Sleeves(coat):
        for shoulder, elbow, wrist, kind, front in arms:      # forearms in front of the body (think, crossed)
            if front:
                s0 = (shoulder[0] + (elbow[0] - shoulder[0]) * 0.2, shoulder[1] + (elbow[1] - shoulder[1]) * 0.2)
                s.add(f'<circle cx="{s0[0]:.1f}" cy="{s0[1]:.1f}" r="{SLEEVE / 2 - 1:.1f}" fill="{SHIRT}"/>')   # round top
                s.limb([s0, elbow], [SLEEVE - 2, SLEEVE - 6], SHIRT, SHIRT_SH, None, 0.62)
                right = shoulder[0] > 300                 # round the sleeve top into the shoulder again (no flat corner)
                d = "M170,304 C146,312 136,330 136,356 L140,404 C152,410 174,406 190,392 C200,370 202,332 198,306 Z"
                s.part(mirror(d) if right else d, SHIRT,
                       shadow="M408,290 L470,290 L470,420 L408,420 Z" if right else None, shadow_col=SHIRT_SH)
                arm(s, shoulder, elbow, wrist, kind, right, upper=False, watch=right)
    s.add('</g>')
    return s.svg()


# =====================================================================================
#  TURNAROUND: side (facing left) and back
# =====================================================================================
def side_view():
    return side_figure()


def side_figure(phase=0.0, walk=0.0, expr="neutral", blink=False, mouth=None, breath=0.0, shadow=True, pitch=0.0):
    """Ved in profile, facing the viewer's left (flip the image for right). walk 0..1 blends a real walk cycle in:
    legs swing from the hip with a knee lift on the passing leg, the arms swing opposite, the body rises on the passing
    position; phase 0..1 is the step cycle (two steps)."""
    s = Svg()
    if shadow:
        s.add('<ellipse cx="300" cy="1456" rx="140" ry="18" fill="#000" opacity="0.22"/>')
    w = max(0.0, min(1.0, walk))
    a = 2 * math.pi * phase
    th_f = 24 * w * math.sin(a)                                # front (near) leg angle, + = forward (to the left)
    th_b = -th_f
    bob = w * (7 * abs(math.cos(a)) - 5) - 2.4 * breath        # rises at the passing position
    lift_f = w * max(0.0, math.cos(a)) * 0.06                  # the leg passing forward bends at the knee
    lift_b = w * max(0.0, -math.cos(a)) * 0.06
    shoe = ("M256,1396 L344,1396 L346,1430 C346,1446 338,1454 324,1454 L232,1454 C216,1454 212,1440 224,1432 "
            "C238,1424 248,1412 256,1396 Z")

    def leg(a_ph, far):
        """Hip -> knee -> ankle with a real knee: the swinging leg folds, the standing leg stays long."""
        th = 22 * w * math.sin(a_ph)                           # thigh angle, + = forward (viewer's left)
        bend = w * (34 * max(0.0, math.cos(a_ph)) ** 1.5) + 4 * (1 - w)
        hip = (305, 800 + bob * 0.6)
        tr_, sh_ = math.radians(th), math.radians(th - bend)
        knee = (hip[0] - 300 * math.sin(tr_), hip[1] + 300 * math.cos(tr_))
        ank = (knee[0] - 296 * math.sin(sh_), knee[1] + 296 * math.cos(sh_))
        col, shc = (TROUSER_SH, "#101216") if far else (TROUSER, TROUSER_SH)
        s.limb([hip, knee, ank], [94, 78, 62], col, shc)
        foot = -0.5 * bend * (1 if math.cos(a_ph) > 0 else 0.2)
        s.add(f'<g transform="translate({ank[0] - 300:.1f},{ank[1] - 1404:.1f}) rotate({-foot:.1f} 300 1404)">')
        if far:
            s.part(shoe.replace("256,", "268,").replace("224,1432", "238,1432"), "#0e0e10")
        else:
            s.part(shoe, SHOE, hl="M226,1432 C236,1424 250,1422 262,1424 L258,1430 Z", hl_col="#4a4d58")
        s.add('</g>')
    # far leg + far arm (behind the body)
    leg(a + math.pi, True)
    s.add(f'<g transform="translate(0,{bob:.1f})">')
    ga = math.radians(0.8 * th_f * (1 if w else 0))
    el = (318 + 236 * math.sin(ga), 336 + 236 * math.cos(ga))
    wr = (el[0] + 200 * math.sin(ga * 1.4), el[1] + 200 * math.cos(ga * 1.4))
    if w > 0.05:
        s.add('<g opacity="0.92">')
        arm(s, (318, 336), el, wr, "relaxed", True, watch=False)
        s.add('</g>')
    s.add('</g>')
    # near leg
    leg(a, False)
    s.add(f'<g transform="translate(0,{bob:.1f})">')
    s.part("M300,224 L350,220 L356,306 L298,306 Z", SKIN, shadow="M330,210 L370,210 L370,310 L330,310 Z", shadow_col=SKIN_SH)
    torso_d = ("M296,288 C266,290 244,308 236,340 C230,386 238,446 246,500 C250,560 252,640 252,700 "
               "C252,740 252,770 252,796 L366,796 C368,770 366,740 362,700 C358,620 366,500 372,420 "
               "C374,370 368,320 352,300 C336,292 316,286 296,288 Z")
    s.part(torso_d, SHIRT, shadow="M326,288 C372,300 376,420 370,520 C366,640 372,760 372,800 L340,800 "
                                  "C348,700 352,500 336,300 Z", shadow_col=SHIRT_SH)
    s.add(f'<path d="M244,420 C254,440 266,448 280,448 C266,454 252,448 244,436 Z" fill="{SHIRT_SH}"/>')
    s.part("M262,290 L290,290 L270,344 L250,320 Z", SKIN, shadow_col=SKIN_SH)
    s.part("M262,284 C256,296 252,314 256,332 L272,328 L268,298 Z", SHIRT, shadow="M250,310 L275,310 L275,335 L250,335 Z", shadow_col=SHIRT_SH)
    s.part("M250,786 L368,786 L370,814 L252,814 Z", BELT)
    gb = math.radians(-0.8 * th_f)
    el = (312 + 236 * math.sin(gb) - 6 * (1 - w), 336 + 236 * math.cos(gb))
    wr = (el[0] + 200 * math.sin(gb * 1.5) - 8 * (1 - w), el[1] + 200 * math.cos(gb * 1.5))
    s.add(f'<g transform="rotate({pitch * 0.5:.2f} 300 250)">')
    face = ("M318,62 C350,62 378,82 386,114 C392,144 386,172 368,196 L344,230 C330,244 312,250 296,250 "
            "C284,250 272,244 266,234 C262,226 262,216 262,210 C258,206 256,202 258,198 C254,194 252,192 248,190 "
            "C242,188 238,184 242,178 L256,150 C260,142 260,136 258,128 C256,118 258,106 264,96 C274,74 294,62 318,62 Z")
    s.part(face, SKIN, shadow="M334,56 L420,56 L420,260 L334,260 Z", shadow_col=SKIN_SH,
           hl="M264,104 C268,90 276,80 288,72 C278,84 272,96 270,108 Z", hl_col=SKIN_HL)
    s.part("M334,130 C346,122 358,132 356,150 C354,168 344,178 334,174 Z", SKIN, shadow="M346,120 L370,120 L370,180 L346,180 Z", shadow_col=SKIN_SH)
    s.add(f'<path d="M248,118 C258,110 274,110 286,116 C276,120 264,122 252,126 Z" fill="{BROW}"/>')
    if blink:
        s.line("M255,141 C262,144 272,144 279,140", 2.6, color=BROW)
    else:
        s.add(f'<path d="M256,140 C262,134 272,134 278,140 C272,144 262,144 256,140 Z" fill="#f6f1ea"/>'
              f'<circle cx="262" cy="140" r="4" fill="{IRIS}"/><path d="M254,139 C262,131 274,131 280,138 L280,136 C274,129 262,129 254,137 Z" fill="{BROW}"/>')
    s.part("M342,132 C350,170 348,208 332,234 C318,254 296,266 272,266 C258,264 252,254 255,244 "
           "C264,244 270,242 274,236 C276,226 276,218 280,210 C288,196 298,180 308,164 C316,152 322,144 326,136 Z", BEARD,
           shadow="M310,170 L360,170 L360,270 L310,270 Z", shadow_col="#0f0d0e")
    s.add(f'<path d="M250,194 C260,188 274,190 284,198 C278,206 264,208 252,204 Z" fill="{BEARD}"/>')
    op = {"m1": 2, "talk": 5, "m3": 7, "oo": 5, "ee": 4}.get(mouth or "", 0)
    if op:
        s.add(f'<path d="M256,213 Q264,{213 + op} 271,213 Q264,{215 + op * 0.4:.1f} 256,213 Z" fill="#3a1612"/>')
    else:
        s.add(f'<path d="M258,214 Q264,216 270,214" fill="none" stroke="#5a2c22" stroke-width="2.4"/>')
    s.add(f'<path d="M336,116 C348,104 366,108 378,124 L384,176 L338,176 Z" fill="url(#fade)"/>')
    hair = ("M258,100 C254,72 266,44 290,30 C310,18 340,16 362,24 C388,34 402,58 402,88 C402,112 396,132 388,150 "
            "L378,152 C376,136 370,124 360,118 L344,116 C338,128 336,140 334,152 L326,152 C322,134 312,118 296,108 "
            "C282,102 270,100 258,100 Z")
    s.part(hair, HAIR, shadow="M360,18 C392,30 406,70 396,110 L376,146 C380,110 376,60 352,30 Z", shadow_col="#0b0b0e",
           hl="M266,82 C276,56 300,36 330,26 C312,40 292,56 280,80 Z", hl_col=SHEEN)
    for d in ("M276,84 C296,58 330,44 370,48", "M300,98 C322,78 352,70 384,82"):
        s.line(d, 2.2, color="#3a3e4c", op=0.7)
    s.part("M334,130 C346,122 358,132 356,150 C354,168 344,178 334,174 Z", SKIN,
           shadow="M346,120 L370,120 L370,180 L346,180 Z", shadow_col=SKIN_SH)          # ear in front of the fade
    s.add(f'<path d="M340,140 C346,146 346,158 340,164" fill="none" stroke="{SKIN_DEEP}" stroke-width="2" opacity="0.7"/>')
    s.add('</g>')                                              # head tilt
    arm(s, (312, 336), el, wr, "relaxed", True, watch=True)    # near arm, in front of the body
    s.add('</g>')                                              # body bob
    return s.svg()


def back_view():
    return back_figure()


def back_figure(breath=0.0, weight=0.0, yaw=0.0, shadow=True):
    """Ved from behind (over-the-shoulder shots): breathing, weight on one leg, the head turning a little."""
    s = Svg()
    if shadow:
        s.add('<ellipse cx="300" cy="1456" rx="190" ry="20" fill="#000" opacity="0.22"/>')
    k = abs(weight) * 9
    legs(s, (k if weight < 0 else 0, k if weight > 0 else 0))
    s.add(f'<g transform="translate({weight * 7:.2f},{-2.6 * breath:.2f}) rotate({-weight * 1.3:.2f} 300 800)">')
    for shoulder, elbow, wrist, kind, front in ARMS["down"]:
        arm(s, shoulder, elbow, wrist, kind, shoulder[0] < 300, watch=shoulder[0] < 300)
    s.part("M272,210 L272,304 L328,304 L328,210 Z", SKIN, shadow="M308,200 L340,200 L340,310 L308,310 Z", shadow_col=SKIN_SH)
    s.part(TORSO, SHIRT, shadow="M344,290 C400,296 452,316 450,372 C446,420 432,448 424,472 L414,790 L372,790 C390,660 394,500 380,320 Z",
           shadow_col=SHIRT_SH)
    s.add(f'<path d="M188,330 C240,350 360,350 412,330 C360,356 240,356 188,330 Z" fill="{SHIRT_SH}"/>')     # yoke seam
    s.add(f'<path d="M298,360 L302,360 L302,780 L298,780 Z" fill="{SHIRT_SH}" opacity="0.6"/>')
    s.part("M266,284 Q300,272 334,284 L330,302 Q300,294 270,302 Z", SHIRT, shadow="M300,270 L340,270 L340,306 L300,306 Z", shadow_col=SHIRT_SH)
    s.part("M188,786 L412,786 L414,814 L186,814 Z", BELT)
    s.add(f'<g transform="translate({-0.9 * yaw:.1f},0)">')     # the head (ears included) turns toward one shoulder
    ear = "M233,134 C222,128 215,136 216,152 C217,166 224,176 236,174 Z"
    s.part(ear, SKIN, shadow_col=SKIN_SH)
    s.part(mirror(ear), SKIN, shadow=mirror(ear), shadow_col=SKIN_SH)
    nape = "M232,122 C232,190 258,226 300,230 C342,226 368,190 368,122 Z"
    s.part(nape, SKIN, shadow="M310,120 L380,120 L380,240 L310,240 Z", shadow_col=SKIN_SH)
    s.defs.append(f'<clipPath id="napeclip"><path d="{nape}"/></clipPath>')
    s.add('<g clip-path="url(#napeclip)"><rect x="220" y="118" width="160" height="96" fill="url(#fade)"/></g>')
    hair = ("M232,128 C226,96 238,62 262,42 C282,26 318,22 342,34 C366,46 376,74 370,104 C368,114 368,122 368,128 "
            "C346,124 324,122 300,122 C276,122 254,124 232,128 Z")
    s.part(hair, HAIR, shadow="M320,20 L390,20 L390,140 L330,140 C352,100 348,60 320,30 Z", shadow_col="#0b0b0e",
           hl="M256,60 C266,46 282,38 298,36 C284,44 272,54 264,66 Z", hl_col=SHEEN)
    for d in ("M262,60 C276,80 284,100 288,118", "M300,40 C304,64 304,92 302,118", "M336,56 C328,78 322,100 318,118"):
        s.line(d, 2, color="#3a3e4c", op=0.7)
    if abs(yaw) > 6:                                           # a sliver of beard and cheek as he turns
        side = 1 if yaw > 0 else -1
        x0 = 300 + side * 66
        s.add(f'<path d="M{x0},150 C{x0 + side * 8},180 {x0 + side * 4},212 {x0 - side * 14},236 L{x0 - side * 22},226 '
              f'C{x0 - side * 6},206 {x0},180 {x0 - side * 4},150 Z" fill="{BEARD}" opacity="{min(1, (abs(yaw) - 6) / 14):.2f}"/>')
    s.add('</g></g>')
    return s.svg()


def head_only(expr, blink=False, look=(0, 0)):
    s = Svg()
    head(s, expr, blink, look)
    return s.svg().replace(f'viewBox="0 0 {W} {H}" width="{W}" height="{H}"', 'viewBox="196 0 208 300" width="208" height="300"')


def mascot(expr="smile", variant="badge", size=1024):
    """Channel icon: Ved's bust in a round badge (avatar, watermark, end cards). variant: badge | mono | wink."""
    if variant == "wink":
        bust = figure("down", "smile", blink=False, look=(0, 0), shadow=False)
    else:
        bust = figure("down", expr, shadow=False)
    inner = re.sub(r'<svg[^>]*>', '<svg x="72" y="70" width="880" height="1027" viewBox="120 -20 360 420">', bust, count=1)
    cid = "mclip"
    if variant == "mono":                     # one-colour gold mark for the watermark
        inner = inner.replace('<svg x=', '<svg filter="url(#mono)" x=', 1)
    disc, ring = ("#16232b", GOLD) if variant != "mono" else ("none", GOLD)
    spark = ('<path d="M0,-58 L15,-15 L58,0 L15,15 L0,58 L-15,15 L-58,0 L-15,-15 Z" fill="%s" '
             'stroke="#efe3c8" stroke-width="10" stroke-linejoin="round"/>' % GOLD)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1024 1024" width="{size}" height="{size}">'
            f'<defs><clipPath id="{cid}"><circle cx="512" cy="512" r="470"/></clipPath>'
            f'<radialGradient id="glow" cx="50%" cy="38%" r="60%"><stop offset="0" stop-color="#2a4150"/>'
            f'<stop offset="1" stop-color="{disc}"/></radialGradient>'
            f'<filter id="mono"><feColorMatrix type="matrix" values="0 0 0 0 0.83  0 0 0 0 0.65  0 0 0 0 0.29  0 0 0 1 0"/></filter></defs>'
            + (f'<circle cx="512" cy="512" r="470" fill="url(#glow)"/>' if variant != "mono" else "")
            + f'<g clip-path="url(#{cid})">{inner}</g>'
            f'<circle cx="512" cy="512" r="478" fill="none" stroke="{ring}" stroke-width="26"/>'
            f'<g transform="translate(850,174)">{spark}</g>'
            '</svg>')


# base poses: (body pose, expression, eye look). Each gets <name>, <name>_blink and 5 mouth shapes
# <name>_m1 (slightly open), <name>_talk (open), <name>_m3 (wide), <name>_oo (round), <name>_ee (wide, teeth)
BASES = {
    "idle": ("down", "neutral", (0, 0)), "warm": ("down", "warm", (0, 0)), "serious": ("down", "serious", (0, 0)),
    "explain": ("explain", "warm", (0, 0)), "point": ("point", "neutral", (-3, -2)), "think": ("think", "think", (3, -3)),
    "welcome": ("welcome", "smile", (0, 0)), "surprised": ("both_explain", "surprised", (0, 0)),
    "crossed": ("crossed", "serious", (0, 0)),
    # reaction faces for comedy beats (job "beats"); never picked by auto acting
    "deadpan": ("crossed", "deadpan", (0, 0)), "side_eye": ("down", "side_eye", (10, 1)),
    "smirk": ("explain", "smirk", (-1, 0)),
    "shrug": ("shrug", "smirk", (0, 0)),
}
MOUTHS = ["m1", "talk", "m3", "oo", "ee"]
POSES = {}
for _n, (_p, _e, _l) in BASES.items():
    POSES[_n] = dict(pose=_p, expr=_e, look=_l)
    POSES[_n + "_blink"] = dict(pose=_p, expr=_e, look=_l, blink=True)
    for _m in MOUTHS:
        POSES[f"{_n}_{_m}"] = dict(pose=_p, expr=_e, look=_l, mouth=_m)
POSES["talk"] = POSES["idle_talk"]      # legacy names used by older jobs
POSES["blink"] = POSES["idle_blink"]

EXPRESSIONS = ["neutral", "warm", "smile", "talk", "think", "surprised", "serious", "laugh",
               "deadpan", "side_eye", "smirk"]

if __name__ == "__main__":
    for f in os.listdir(D):
        if f.endswith(".svg"):
            os.remove(os.path.join(D, f))
    for name, kw in POSES.items():
        with open(os.path.join(D, name + ".svg"), "w") as f:
            f.write(figure(**kw))
    sheet = os.path.join(D, "sheet")
    os.makedirs(sheet, exist_ok=True)
    open(os.path.join(sheet, "turn_side.svg"), "w").write(side_view())
    open(os.path.join(sheet, "turn_back.svg"), "w").write(back_view())
    for e in EXPRESSIONS:
        open(os.path.join(sheet, f"expr_{e}.svg"), "w").write(head_only(e))
    print("wrote", len(POSES), "poses + sheet views")
