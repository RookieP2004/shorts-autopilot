"""World 5: the /graph house format (minimal line graph, black ink on warm white, one number that rides the tip).
The length of a day through deep time, drawn backwards from today as Ved says "further back": today 24 h, 70 million
years ago ~23.5 h (de Winter 2020), 1.4 billion years ago ~18.7 h (Meyers & Malinverno 2018). Only those three points
are measured; the line joins them (said on screen)."""
import cv2
import numpy as np
from PIL import Image, ImageDraw

from kit import W, H, FPS, hexc, noise, ease, ease_out, lerp, font

GX0, GX1, GY0, GY1 = 175, 950, 1180, 430     # plot box (screen px): x left..right, y bottom..top
PTS = [(0.0, 24.0, "today"), (70.0, 23.5, "70 million yrs"), (1400.0, 18.7, "1.4 billion yrs ago")]


def X(mya):
    return GX1 - (GX1 - GX0) * (mya / 1400.0)


def Y(h):
    return GY0 - (GY0 - GY1) * ((h - 18.0) / 6.0)


PAPER = (np.ones((H, W, 3), np.float32) * hexc("#efe8da") * (0.97 + 0.03 * noise(H, W, 4, 2, 2))[..., None])
F_BIG = font("Anton-Regular.ttf", 150)
F_LAB = font("Oswald.ttf", 40)
F_SM = font("Oswald.ttf", 34)


def frame(shot, t, dur):
    k = t / dur
    p = ease_out(min(1, k * 1.25))          # how far back the line has drawn (0 = today, 1 = 1.4 billion years)
    img = PAPER.copy()
    pil = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(pil)
    ink = (22, 22, 26)
    grey = (160, 156, 150)
    for h in (18, 20, 22, 24):
        y = Y(h)
        d.line([(GX0, y), (GX1, y)], fill=(220, 214, 204), width=2)
        d.text((GX0 - 10, y), f"{h} h", font=F_SM, fill=grey, anchor="rm")
    d.line([(GX0, GY0), (GX1, GY0)], fill=ink, width=4)
    d.text((GX1, GY0 + 24), "today", font=F_SM, fill=grey, anchor="ra")
    d.text((GX0, GY0 + 24), "1.4 billion years ago", font=F_SM, fill=grey, anchor="la")
    # the line, drawn backwards from today
    mya_tip = 1400.0 * p
    seg = []
    for (m0, h0, _), (m1, h1, _) in zip(PTS[:-1], PTS[1:]):
        for q in np.linspace(0, 1, 40):
            m = lerp(m0, m1, q)
            if m <= mya_tip:
                seg.append((X(m), Y(lerp(h0, h1, q))))
    if len(seg) >= 2:
        poly = seg + [(seg[-1][0], GY0), (seg[0][0], GY0)]
        m = Image.new("L", (W, H), 0)
        ImageDraw.Draw(m).polygon(poly, fill=255)
        xs = np.linspace(0, 1, W)[None, :, None]
        grad = (np.array([64, 118, 196], np.float32) * xs + np.array([232, 128, 52], np.float32) * (1 - xs))  # past cool -> today warm
        grad = np.repeat(grad, H, axis=0)
        base = np.array(pil).astype(np.float32)
        mk = (np.array(m).astype(np.float32) / 255)[..., None]
        pil = Image.fromarray(np.clip(base * (1 - mk) + grad * mk, 0, 255).astype(np.uint8))
        d = ImageDraw.Draw(pil)
        d.line(seg, fill=ink, width=9, joint="curve")
    tx, ty = seg[-1] if seg else (X(0), Y(24))
    # measured points that have been reached
    for m, h, lab in PTS:
        if m <= mya_tip + 1e-6:
            d.ellipse([X(m) - 14, Y(h) - 14, X(m) + 14, Y(h) + 14], fill=(255, 255, 255), outline=ink, width=6)
    # the tip value
    if mya_tip <= 70:
        hv = lerp(24.0, 23.5, mya_tip / 70.0)
    else:
        hv = lerp(23.5, 18.7, (mya_tip - 70) / 1330.0)
    d.ellipse([tx - 18, ty - 18, tx + 18, ty + 18], fill=(214, 70, 52))
    d.text((W / 2, 250), f"{hv:.1f} hours", font=F_BIG, fill=ink, anchor="mm")
    d.text((W / 2, 360), "one day on Earth", font=F_LAB, fill=grey, anchor="mm")
    if p > 0.98:
        d.text((X(1400) + 30, Y(18.7) + 40), "measured points, joined", font=F_SM, fill=(96, 58, 20), anchor="la")
    out = np.array(pil).astype(np.float32)
    # camera: a slow push that follows the tip left
    z = lerp(1.0, 1.07, ease(k))
    fx = lerp(0.51, 0.49, ease(k))
    M = cv2.getRotationMatrix2D((fx * W, 0.42 * H), 0, z)
    M[0, 2] += W / 2 - fx * W
    M[1, 2] += 0.0
    out = cv2.warpAffine(out, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    return np.clip(out, 0, 255).astype(np.uint8)


SHOTS = {"s15": 15}
