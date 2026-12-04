# -*- coding: utf-8 -*-
"""Regenerate the two logo textures with a TRANSPARENT background so the logo
blends into the scene instead of showing as a solid square sticker.

Only touches:
    Assets/Resources/UI/wq_logo.png       (1024x1024)
    Assets/Resources/UI/wq_logo_bar.png   (1024x320)

Design: floating light-emblem — soft dawn haze, glowing medallion, gold text
with dark stroke + blurred drop shadow, transparent everywhere else.
Run:  python _uitools/wangchuan/gen_logo_blend.py
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from drawlib import (GOLD, AMBER, CREAM, MINT, new, radial, text_center,
                     fit_text, round_rect)
import gen_ui
from gen_ui import summit_badge, save

S = 1024


def _blur_layer(layer, radius):
    return layer.filter(ImageFilter.GaussianBlur(radius))


def badge_clipped(bs):
    """Emblem drawn for a transparent background: layered peaks + snow cap +
    rising sun inside a jade disc, everything clipped to the circle."""
    from PIL import ImageChops
    im = new(bs, bs)
    d = ImageDraw.Draw(im)
    cx = cy = bs / 2
    r = bs * 0.42

    # disc
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(9, 52, 48, 250))

    # rising sun (behind peaks)
    sr = r * 0.26
    sy = cy - r * 0.40
    d.ellipse((cx - sr, sy - sr, cx + sr, sy + sr), fill=AMBER)

    # back range
    d.polygon([(cx - r * 1.05, cy + r * 0.62),
               (cx - r * 0.52, cy - r * 0.02),
               (cx - r * 0.18, cy + r * 0.30),
               (cx + r * 0.12, cy - r * 0.16),
               (cx + r * 0.55, cy + r * 0.26),
               (cx + r * 1.05, cy + r * 0.62)],
              fill=(28, 108, 94, 255))

    # front peak
    peak = (cx + r * 0.16, cy - r * 0.06)
    d.polygon([(cx - r * 0.92, cy + r * 0.66), peak,
               (cx + r * 0.98, cy + r * 0.66)], fill=(56, 158, 128, 255))
    # snow cap
    d.polygon([(peak[0], peak[1]),
               (peak[0] - r * 0.20, peak[1] + r * 0.24),
               (peak[0] - r * 0.06, peak[1] + r * 0.18),
               (peak[0] + r * 0.03, peak[1] + r * 0.26),
               (peak[0] + r * 0.16, peak[1] + r * 0.22)],
              fill=(236, 248, 240, 255))

    # rings
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=GOLD,
              width=max(3, int(bs * 0.014)))
    d.ellipse((cx - r * 0.90, cy - r * 0.90, cx + r * 0.90, cy + r * 0.90),
              outline=(120, 196, 168, 200), width=max(2, int(bs * 0.007)))

    # clip to disc
    mask = new(bs, bs)
    ImageDraw.Draw(mask).ellipse(
        (cx - r, cy - r, cx + r, cy + r), fill=(255, 255, 255, 255))
    im.putalpha(ImageChops.multiply(im.getchannel("A"), mask.getchannel("A")))
    return im


def logo_big_blend():
    im = new(S, S)

    # 1) wide dawn haze — warm light spilling behind the emblem.
    #    Built on an ellipse that dies out ~40px BEFORE the canvas border so the
    #    texture never shows a square edge in game.
    import numpy as np
    yy, xx = np.mgrid[0:S, 0:S]
    dx = (xx - S * 0.5) / (S * 0.44)
    dy = (yy - S * 0.34) / (S * 0.42)
    dist = np.clip(np.sqrt(dx * dx + dy * dy), 0, 1)
    a = ((1.0 - dist) ** 2.2) * 96.0
    haze = np.zeros((S, S, 4), dtype=float)
    haze[..., 0] = 255
    haze[..., 1] = 198
    haze[..., 2] = 116
    haze[..., 3] = a
    im = Image.alpha_composite(
        im, Image.fromarray(np.clip(haze, 0, 255).astype(np.uint8), "RGBA"))

    # 2) soft contact shadow so the medallion reads as floating, not pasted
    BS = 560
    bx, by = int(S / 2 - BS / 2), int(S * 0.055)
    sh = new(S, S)
    sd = ImageDraw.Draw(sh)
    sd.ellipse((bx + 30, by + 46, bx + BS - 30, by + BS - 10),
               fill=(0, 20, 18, 130))
    im = Image.alpha_composite(im, _blur_layer(sh, 34))

    # 3) golden rim glow around the disc
    rim = new(S, S)
    rd = ImageDraw.Draw(rim)
    r = BS * 0.42
    ccx, ccy = bx + BS / 2, by + BS / 2
    rd.ellipse((ccx - r - 6, ccy - r - 6, ccx + r + 6, ccy + r + 6),
               outline=(255, 208, 120, 210), width=16)
    im = Image.alpha_composite(im, _blur_layer(rim, 18))

    # 4) medallion
    badge = badge_clipped(BS)
    im.alpha_composite(badge, (bx, by))

    title = "闯障登顶望川"
    sub = "踏破千障  ·  登顶望川"

    ts = fit_text(title, S * 0.88, 152, bold=True, min_size=40)
    ss = fit_text(sub, S * 0.70, 60, bold=True, min_size=20)

    # 5) blurred drop shadow under the text => readable on bright cliffs
    shadow = new(S, S)
    text_center(shadow, title, (S / 2, S * 0.700 + 12), ts, (0, 18, 16, 190),
                bold=True, stroke=max(4, ts // 12), stroke_fill=(0, 18, 16, 190))
    text_center(shadow, sub, (S / 2, S * 0.808 + 8), ss, (0, 18, 16, 120),
                bold=True, stroke=5, stroke_fill=(0, 18, 16, 120))
    im = Image.alpha_composite(im, _blur_layer(shadow, 16))

    # 6) crisp text on top
    text_center(im, title, (S / 2, S * 0.700), ts, GOLD, bold=True,
                stroke=max(3, ts // 15), stroke_fill=(8, 32, 30, 255))
    text_center(im, sub, (S / 2, S * 0.808), ss, CREAM, bold=True,
                stroke=2, stroke_fill=(8, 32, 30, 220))

    # 7) divider with a soft glow dot in the middle
    d = ImageDraw.Draw(im)
    d.line((S * 0.30, S * 0.876, S * 0.70, S * 0.876),
           fill=(255, 214, 130, 210), width=4)
    d.ellipse((S * 0.5 - 7, S * 0.876 - 7, S * 0.5 + 7, S * 0.876 + 7), fill=AMBER)
    return im


def logo_bar_blend():
    """Rounded floating plaque — transparent corners so it sits in the HUD."""
    W, H = 1024, 320
    im = new(W, H)
    PAD = 26

    # outer soft shadow (kept inside the canvas so no hard cut at the border)
    plate = round_rect(W - PAD * 2, H - PAD * 2, 58, (6, 40, 36, 232),
                       outline=GOLD, ow=6, pad=0)
    shadow = new(W, H)
    shadow.alpha_composite(plate, (PAD, PAD + 8))
    shadow = shadow.filter(ImageFilter.GaussianBlur(12))
    im = Image.alpha_composite(im, shadow)

    # golden rim glow
    rim = new(W, H)
    rd = ImageDraw.Draw(rim)
    rd.rounded_rectangle((PAD, PAD, W - PAD - 1, H - PAD - 1), radius=58,
                         outline=(255, 206, 118, 190), width=10)
    im = Image.alpha_composite(im, rim.filter(ImageFilter.GaussianBlur(9)))

    # plaque body
    body = round_rect(W - PAD * 2, H - PAD * 2, 58, (8, 48, 44, 216), pad=0)
    im.alpha_composite(body, (PAD, PAD))

    # inner jade hairline
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((PAD + 10, PAD + 10, W - PAD - 11, H - PAD - 11),
                        radius=48, outline=(120, 196, 168, 190), width=3)

    # cloud-sea wisps along the bottom, kept inside the plate
    cl = new(W, H)
    cd = ImageDraw.Draw(cl)
    from drawlib import cloud
    for k in range(6):
        cloud(cd, int(W * (0.30 + 0.11 * k)), int(H * 0.72), 1.15,
              (176, 226, 202), 60)
    cl = cl.filter(ImageFilter.GaussianBlur(8))
    im = Image.alpha_composite(im, cl)

    # medallion
    BS = 250
    bx, by = int(146 - BS / 2), int(H / 2 - BS / 2)
    badge = badge_clipped(BS)
    im.alpha_composite(badge, (bx, by))

    d = ImageDraw.Draw(im)
    d.line((W * 0.285, H * 0.20, W * 0.285, H * 0.80),
           fill=(255, 214, 130, 140), width=3)

    title = "闯障登顶望川"
    ts = fit_text(title, W * 0.60, 116, bold=True, min_size=30)
    text_center(im, title, (W * 0.655, H * 0.46), ts, GOLD, bold=True,
                stroke=max(2, ts // 16), stroke_fill=(8, 30, 28, 255))
    sub = "登顶望川 · 再攀一峰"
    ss = fit_text(sub, W * 0.54, 42, bold=True, min_size=16)
    text_center(im, sub, (W * 0.652, H * 0.745), ss, MINT, bold=True,
                stroke=1, stroke_fill=(8, 30, 28, 220))
    return im


def main():
    print("[logo] transparent blend version")
    save("Resources/UI/wq_logo.png", logo_big_blend())
    save("Resources/UI/wq_logo_bar.png", logo_bar_blend())

    # report alpha coverage
    from PIL import Image as I
    for p in ["Assets/Resources/UI/wq_logo.png", "Assets/Resources/UI/wq_logo_bar.png"]:
        im = I.open(p).convert("RGBA")
        a = im.getchannel("A").histogram()
        tot = im.width * im.height
        print("   %-46s %s transparent=%.1f%% opaque=%.1f%%"
              % (p.split("Assets/")[-1], im.size, a[0] / tot * 100, a[255] / tot * 100))


if __name__ == "__main__":
    main()
