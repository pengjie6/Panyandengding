# -*- coding: utf-8 -*-
"""Shared drawing toolkit for the 闯障登顶望川 (Jade Summit) UI theme.

Theme: 赤金朝阳 · 青岳攀登 — deep jade cliffs + sunrise amber + cloud sea.
Deliberately OPPOSITE to the old 晚风轻揽星河 (night purple / moon / stars).
"""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

# ---- palette -------------------------------------------------------------
INK       = (12, 44, 40)       # deep jade (panel base)
INK_2     = (18, 62, 55)       # jade
JADE      = (30, 110, 94)      # mid jade
JADE_LT   = (56, 158, 134)     # light jade
MINT      = (150, 214, 190)    # mint highlight
AMBER     = (255, 138, 60)     # sunrise amber
AMBER_LT  = (255, 184, 92)     # amber light
GOLD      = (255, 214, 130)    # warm gold
CREAM     = (247, 239, 220)    # cloud white
CLOUD     = (232, 240, 232)
DANGER    = (196, 62, 48)      # cinnabar (fail)
SHADOW    = (6, 28, 26)

FONT_REG = "C:/Windows/Fonts/simhei.ttf"
FONT_BD  = "C:/Windows/Fonts/msyhbd.ttc"


def font(size, bold=True):
    try:
        return ImageFont.truetype(FONT_BD if bold else FONT_REG, size)
    except Exception:
        return ImageFont.truetype(FONT_REG, size)


def new(w, h, color=(0, 0, 0, 0)):
    return Image.new("RGBA", (int(w), int(h)), color)


def vgrad(w, h, top, bottom, alpha=255):
    """vertical gradient RGB(A)"""
    t = np.linspace(0, 1, h)[:, None, None]
    a = np.array(top, dtype=float)[None, None, :]
    b = np.array(bottom, dtype=float)[None, None, :]
    row = a * (1 - t) + b * t
    arr = np.repeat(row, w, axis=1)
    if len(top) == 3:
        al = np.full((h, w, 1), alpha, dtype=float)
        arr = np.concatenate([arr, al], axis=2)
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA")


def radial(w, h, center, inner, outer, inner_alpha=255, outer_alpha=0, power=1.0):
    yy, xx = np.mgrid[0:h, 0:w]
    d = np.sqrt((xx - center[0]) ** 2 + (yy - center[1]) ** 2)
    d /= max(1e-6, math.hypot(w, h) / 2)
    d = np.clip(d, 0, 1) ** power
    a = np.array(inner[:3], dtype=float); b = np.array(outer[:3], dtype=float)
    rgb = a[None, None, :] * (1 - d[..., None]) + b[None, None, :] * d[..., None]
    al = inner_alpha * (1 - d) + outer_alpha * d
    arr = np.concatenate([rgb, al[..., None]], axis=2)
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA")


def round_rect(w, h, r, fill, outline=None, ow=3, pad=0):
    im = new(w, h)
    d = ImageDraw.Draw(im)
    box = (pad, pad, w - pad - 1, h - pad - 1)
    d.rounded_rectangle(box, radius=r, fill=fill, outline=outline, width=ow if outline else 1)
    return im


def ring(w, h, color, thickness=6, pad=2):
    im = new(w, h)
    d = ImageDraw.Draw(im)
    d.ellipse((pad, pad, w - pad - 1, h - pad - 1), outline=color, width=thickness)
    return im


def mountain(draw, w, h, base_y, peaks, color):
    """draw a jagged mountain silhouette; peaks = list of (x_frac, height_frac)"""
    pts = [(0, h)]
    pts += [(int(x * w), int(base_y - yh * h)) for x, yh in peaks]
    pts += [(w, h)]
    draw.polygon(pts, fill=color)


def sunburst(im, cx, cy, color=(255, 200, 120, 40), rays=16, r0=0.10, r1=0.9):
    w, h = im.size
    d = ImageDraw.Draw(im)
    R = math.hypot(w, h)
    for i in range(rays):
        ang = 2 * math.pi * i / rays
        a0 = ang - 0.05
        a1 = ang + 0.05
        p = [
            (cx + math.cos(a0) * R * r0, cy + math.sin(a0) * R * r0),
            (cx + math.cos(a0) * R * r1, cy + math.sin(a0) * R * r1),
            (cx + math.cos(a1) * R * r1, cy + math.sin(a1) * R * r1),
            (cx + math.cos(a1) * R * r0, cy + math.sin(a1) * R * r0),
        ]
        d.polygon(p, fill=color)


def cloud(draw, x, y, scale, color, alpha=255):
    """simple stylized cloud/swirl"""
    c = tuple(color[:3]) + (alpha,)
    r = int(10 * scale)
    draw.ellipse((x, y, x + 5 * r, y + 2 * r), fill=c)
    draw.ellipse((x + r, y - r, x + 4 * r, y + 2 * r), fill=c)
    draw.ellipse((x + 2 * r, y - 2 * r, x + 4 * r, y + r), fill=c)


def text_center(im, text, xy, size, fill, bold=True, stroke=0, stroke_fill=(8, 30, 26, 255),
                anchor="mm"):
    d = ImageDraw.Draw(im)
    f = font(size, bold)
    kw = dict(font=f, fill=fill, anchor=anchor)
    if stroke:
        kw.update(stroke_width=stroke, stroke_fill=stroke_fill)
    d.text(xy, text, **kw)


def fit_text(text, max_w, start_size, bold=True, min_size=10, shrink=0.94):
    s = start_size
    while s > min_size:
        bb = font(s, bold).getbbox(text)
        if bb[2] - bb[0] <= max_w:
            return s
        s = int(s * shrink)
    return min_size


def stroke_poly(draw, pts, fill, outline, width=4, joint="curve"):
    draw.line(pts + [pts[0]], fill=outline, width=width, joint=joint)
    draw.polygon(pts, fill=fill)


def soft_glow(size, color, blur):
    im = new(size[0], size[1])
    d = ImageDraw.Draw(im)
    d.ellipse((blur, blur, size[0] - blur, size[1] - blur), fill=color)
    return im.filter(ImageFilter.GaussianBlur(blur))


def pastel_variation(base, k):
    """shift a jade color towards amber a bit, for variety"""
    a = np.array(base, dtype=float)
    b = np.array(AMBER, dtype=float)
    return tuple(int(x) for x in (a * (1 - k) + b * k))
