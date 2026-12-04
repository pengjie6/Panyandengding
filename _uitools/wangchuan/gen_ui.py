# -*- coding: utf-8 -*-
"""Regenerate ALL in-use UI images for 闯障登顶望川 (Jade Summit theme).
Procedural drawing => zero watermark, exact sizes, crisp Chinese text.
Backups live in _uitools/backup_wangchuan_* — this script only writes Assets.
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from drawlib import (INK, INK_2, JADE, JADE_LT, MINT, AMBER, AMBER_LT, GOLD,
                     CREAM, CLOUD, DANGER, SHADOW, font, new, vgrad, radial,
                     round_rect, ring, mountain, sunburst, cloud, text_center,
                     fit_text, stroke_poly, soft_glow, pastel_variation)

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
A = os.path.join(ROOT, "Assets")


def save(path, im):
    full = os.path.join(A, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    im.convert("RGBA").save(full, "PNG")
    print("  ->", path, im.size)


# ---------------------------------------------------------------------------
# signature scene: jade mountains at sunrise
# ---------------------------------------------------------------------------
def theme_scene(w, h, variant=0, dark=False):
    w, h = int(w), int(h)
    top = INK if dark else (9, 54, 58)
    mid = (24, 102, 92)
    bot = (150, 96, 52) if dark else AMBER_LT
    im = vgrad(w, h, top, bot)

    sunx, suny = w * (0.70 if variant % 2 == 0 else 0.28), h * 0.30
    sun = radial(w, h, (sunx, suny), (255, 222, 150), (255, 138, 60, 0),
                 inner_alpha=225, outer_alpha=0)
    im = Image.alpha_composite(im, sun)

    b = new(w, h)
    sunburst(b, sunx, suny, (255, 208, 140, 24), 18)
    im = Image.alpha_composite(im, b)

    d = ImageDraw.Draw(im)
    sets = [
        (0.60, [(0, .05), (.16, .20), (.32, .09), (.5, .30), (.66, .14),
                (.82, .26), (1, .10)], (26, 96, 92, 210)),
        (0.76, [(0, .14), (.2, .34), (.38, .22), (.56, .42), (.74, .26),
                (.9, .38), (1, .24)], (15, 68, 66, 235)),
        (0.92, [(0, .24), (.24, .44), (.5, .30), (.72, .48), (1, .34)],
         (8, 42, 40, 255)),
    ]
    for base, peaks, col in sets:
        mountain(d, w, h, h * base, peaks, col)

    cl = new(w, h)
    cd = ImageDraw.Draw(cl)
    for k in range(4):
        cloud(cd, int(w * (0.05 + 0.23 * k)), int(h * (0.46 + 0.06 * (k % 2))),
              max(0.6, w / 512.0), (238, 244, 232), 105)
    cl = cl.filter(ImageFilter.GaussianBlur(max(1, w // 180)))
    im = Image.alpha_composite(im, cl)
    return im


def summit_badge(size, cx=None, cy=None, scale=1.0):
    """circular emblem: jade disc, golden ring, mountain + rising sun inside"""
    im = new(size, size)
    cx = cx or size / 2
    cy = cy or size / 2
    r = size * 0.42 * scale
    d = ImageDraw.Draw(im)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(9, 52, 48, 245))
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=GOLD, width=max(2, int(size * .012)))
    d.ellipse((cx - r * .90, cy - r * .90, cx + r * .90, cy + r * .90),
              outline=(120, 196, 168, 200), width=max(1, int(size * .006)))
    sunr = r * 0.30
    d.ellipse((cx - sunr, cy - r * .55 - sunr, cx + sunr, cy - r * .55 + sunr), fill=AMBER)
    mountain(d, size, size, cy + r * .62,
             [((cx - r * .9) / size, .10), ((cx - r * .3) / size, .42),
              (cx / size, .62), ((cx + r * .35) / size, .34),
              ((cx + r * .9) / size, .14)], (34, 132, 112, 255))
    return im


# ---------------------------------------------------------------------------
# LOGO (big + bar) — text baked in, must stay crisp
# ---------------------------------------------------------------------------
def logo_big():
    S = 1024
    im = theme_scene(S, S, variant=0)
    # soft vignette so centre text pops
    vig = radial(S, S, (S / 2, S / 2), (6, 36, 34, 150), (6, 36, 34, 0),
                 inner_alpha=150, outer_alpha=0)
    im = Image.alpha_composite(im, vig)

    BS = 560
    bx, by = int(S / 2 - BS / 2), int(S * .06)
    badge = summit_badge(BS)
    im.alpha_composite(badge, (bx, by))

    d = ImageDraw.Draw(im)
    title = "闯障登顶望川"
    ts = fit_text(title, S * .86, 150, bold=True, min_size=40)
    text_center(im, title, (S / 2, S * .70), ts, GOLD, bold=True,
                stroke=max(3, ts // 14), stroke_fill=(8, 32, 30, 255))

    sub = "踏破千障  ·  登顶望川"
    ss = fit_text(sub, S * .72, 56, bold=True, min_size=20)
    text_center(im, sub, (S / 2, S * .79), ss, CREAM, bold=True,
                stroke=2, stroke_fill=(8, 32, 30, 220))

    # gold divider
    d.line((S * .30, S * .855, S * .70, S * .855), fill=(255, 214, 130, 200), width=4)
    d.ellipse((S * .5 - 6, S * .855 - 6, S * .5 + 6, S * .855 + 6), fill=AMBER)
    return im


def logo_bar():
    W, H = 1024, 320
    im = vgrad(W, H, (10, 50, 46), (18, 74, 66), alpha=225)
    d = ImageDraw.Draw(im)
    # cloud-sea sweep at bottom
    cl = new(W, H)
    cd = ImageDraw.Draw(cl)
    for k in range(6):
        cloud(cd, int(W * (0.02 + 0.17 * k)), int(H * .62),
              1.4, (170, 224, 200), 70)
    cl = cl.filter(ImageFilter.GaussianBlur(6))
    im = Image.alpha_composite(im, cl)
    d = ImageDraw.Draw(im)

    BS = 300
    bx, by = int(150 - BS / 2), int(H / 2 - BS / 2)
    badge = summit_badge(BS)
    im.alpha_composite(badge, (bx, by))
    d = ImageDraw.Draw(im)
    d.line((W * .30 - 20, H * .22, W * .30 - 20, H * .78),
           fill=(255, 214, 130, 150), width=3)

    title = "闯障登顶望川"
    ts = fit_text(title, W * .62, 118, bold=True, min_size=30)
    text_center(im, title, (W * .655, H * .47), ts, GOLD, bold=True,
                stroke=max(2, ts // 16), stroke_fill=(8, 30, 28, 255))
    sub = "登顶望川 · 再攀一峰"
    ss = fit_text(sub, W * .55, 40, bold=True, min_size=16)
    text_center(im, sub, (W * .65, H * .75), ss, MINT, bold=True,
                stroke=1, stroke_fill=(8, 30, 28, 200))
    return im


# ---------------------------------------------------------------------------
# ADSDK three requested images
# ---------------------------------------------------------------------------
def sidebar_bg():
    W, H = 312, 283
    im = round_rect(W, H, 26, INK + (250,), outline=GOLD, ow=4, pad=2)
    inner = theme_scene(W - 16, H - 16, variant=1, dark=True)
    mask = round_rect(W - 16, H - 16, 22, (255, 255, 255, 255))
    inner.putalpha(mask.getchannel("A"))
    im.alpha_composite(inner, (8, 8))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((8, 8, W - 9, H - 9), radius=22,
                        outline=(120, 196, 168, 180), width=2)
    # faint contour lines
    for k in range(3):
        d.arc((30 + k * 18, 40 + k * 22, W - 30 - k * 18, H - 40 - k * 22),
              start=200, end=340, fill=(255, 214, 130, 45), width=2)
    return im


def sidebar_btn():
    """side-bar menu button — mirror the three bars (horizontal flip of bars)"""
    S = 384
    im = new(S, S)
    d = ImageDraw.Draw(im)
    d.ellipse((8, 8, S - 8, S - 8), fill=INK + (248,), outline=GOLD, width=14)
    d.ellipse((26, 26, S - 26, S - 26), outline=(120, 196, 168, 220), width=4)
    # mirrored: bars slant the other way + decreasing widths from left anchor
    for i in range(3):
        y = S * (0.34 + i * 0.16)
        x0 = S * (0.30 + i * 0.04)   # staggered (mirrored feel)
        x1 = S * (0.70 - i * 0.04)
        d.rounded_rectangle((x0, y, x1, y + S * .052), radius=int(S * .026),
                            fill=GOLD)
    # small summit triangle at top for identity
    d.polygon([(S * .5, S * .16), (S * .44, S * .24), (S * .56, S * .24)],
              fill=AMBER)
    return im


def ad_btn():
    """incentive button — star moved to the RIGHT (mirror of old layout)"""
    W, H = 860, 430
    im = new(W, H)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((6, 6, W - 6, H - 6), radius=H // 2 - 6,
                        fill=(14, 62, 56, 250), outline=GOLD, width=12)
    # amber gradient overlay
    ov = radial(W, H, (W * .30, H * .5), (255, 150, 70, 120), (255, 150, 70, 0),
                inner_alpha=120, outer_alpha=0)
    im = Image.alpha_composite(im, ov)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((24, 24, W - 24, H - 24), radius=H // 2 - 24,
                        outline=(255, 214, 130, 130), width=3)

    # four-point star on the RIGHT
    sx, sy, sr = W * .855, H * .5, H * .30
    pts = [(sx, sy - sr), (sx + sr * .28, sy - sr * .28), (sx + sr, sy),
           (sx + sr * .28, sy + sr * .28), (sx, sy + sr),
           (sx - sr * .28, sy + sr * .28), (sx - sr, sy),
           (sx - sr * .28, sy - sr * .28)]
    d.polygon(pts, fill=GOLD)

    txt = "看广告领岳晶"
    # 文字别顶到星星：宽度收到 0.52，中心左移到 0.375
    ts = fit_text(txt, W * .52, 180, bold=True, min_size=40)
    text_center(im, txt, (W * .375, H * .5), ts, CREAM, bold=True,
                stroke=max(3, ts // 18), stroke_fill=(8, 32, 28, 255))
    return im


# ---------------------------------------------------------------------------
# generic shapes / buttons
# ---------------------------------------------------------------------------
def solid_circle(S, color, outline=None, ow=0):
    im = new(S, S)
    d = ImageDraw.Draw(im)
    d.ellipse((3, 3, S - 4, S - 4), fill=color, outline=outline, width=ow)
    return im


def solid_square(S, color):
    im = new(S, S)
    d = ImageDraw.Draw(im)
    d.rectangle((3, 3, S - 4, S - 4), fill=color)
    return im


def ui_button(S, base=JADE, edge=GOLD, shadow=True, inner=True):
    im = new(S, S)
    if shadow:
        sh = new(S, S)
        sd = ImageDraw.Draw(sh)
        sd.rounded_rectangle((S * .12, S * .14, S * .88, S * .90), radius=S * .18,
                             fill=(4, 22, 20, 190))
        sh = sh.filter(ImageFilter.GaussianBlur(S * .03))
        im = Image.alpha_composite(im, sh)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((S * .10, S * .08, S * .90, S * .84), radius=S * .18,
                        fill=base, outline=edge, width=max(2, int(S * .035)))
    if inner:
        d.rounded_rectangle((S * .15, S * .13, S * .85, S * .75), radius=S * .14,
                            outline=(150, 216, 190, 170), width=max(1, int(S * .016)))
    return im


def button_outline(S, color=GOLD):
    im = new(S, S)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((S * .10, S * .08, S * .90, S * .84), radius=S * .18,
                        outline=color, width=max(3, int(S * .05)))
    return im


def vertical_gradient(W, H):
    return vgrad(W, H, GOLD + (230,), (255, 140, 60, 20))


def radial_shine(S):
    im = radial(S, S, (S / 2, S / 2), (255, 220, 150, 90), (255, 180, 90, 0),
                inner_alpha=90, outer_alpha=0)
    b = new(S, S)
    sunburst(b, S / 2, S / 2, (255, 214, 130, 28), 24)
    return Image.alpha_composite(im, b)


# icon drawing helpers ------------------------------------------------------
def gem(S, main=(54, 178, 150), edge=GOLD):
    """岳晶 — jade crystal replaces old 'star dust' coin"""
    im = new(S, S)
    d = ImageDraw.Draw(im)
    cx = cy = S / 2
    r = S * .34
    top = (cx, cy - r)
    lt = (cx - r * .82, cy - r * .18)
    lb = (cx - r * .55, cy + r * .72)
    rb = (cx + r * .55, cy + r * .72)
    rt = (cx + r * .82, cy - r * .18)
    d.polygon([top, rt, rb, lb, lt], fill=edge)
    d.polygon([(cx, cy - r * .86), (cx + r * .68, cy - r * .15),
               (cx + r * .45, cy + r * .6), (cx - r * .45, cy + r * .6),
               (cx - r * .68, cy - r * .15)], fill=main)
    d.polygon([(cx, cy - r * .8), (cx + r * .2, cy - r * .1),
               (cx, cy + r * .5), (cx - r * .2, cy - r * .1)],
              fill=(190, 240, 214, 230))
    d.line([top, (cx, cy + r * .5)], fill=(255, 255, 255, 160), width=max(1, S // 90))
    return im


def coin(S, face=AMBER, edge=GOLD):
    im = new(S, S)
    d = ImageDraw.Draw(im)
    d.ellipse((S * .10, S * .10, S * .90, S * .90), fill=edge)
    d.ellipse((S * .16, S * .16, S * .84, S * .84), fill=face)
    d.ellipse((S * .22, S * .22, S * .78, S * .78), outline=(255, 240, 200, 200),
              width=max(1, int(S * .02)))
    # mountain glyph
    d.polygon([(S * .30, S * .66), (S * .46, S * .42), (S * .56, S * .56),
               (S * .68, S * .36), (S * .80, S * .66)], fill=(9, 52, 46, 220))
    return im


def crown(S):
    im = new(S, S)
    d = ImageDraw.Draw(im)
    pts = [(S * .12, S * .68), (S * .18, S * .34), (S * .34, S * .52),
           (S * .5, S * .22), (S * .66, S * .52), (S * .82, S * .34),
           (S * .88, S * .68)]
    d.polygon(pts + [(S * .16, S * .80), (S * .84, S * .80)], fill=GOLD)
    d.rectangle((S * .16, S * .70, S * .84, S * .82), fill=AMBER)
    for x in (.18, .5, .82):
        d.ellipse((S * (x - .035), S * .10, S * (x + .035), S * .17), fill=MINT)
    return im


def skull(S):
    """failed-run icon: cracked summit stone instead of a skull"""
    im = new(S, S)
    d = ImageDraw.Draw(im)
    d.ellipse((S * .14, S * .12, S * .86, S * .84), fill=(48, 92, 84, 235))
    d.ellipse((S * .14, S * .12, S * .86, S * .84), outline=(196, 224, 208, 220),
              width=max(2, int(S * .03)))
    d.line([(S * .52, S * .16), (S * .42, S * .46), (S * .58, S * .58),
            (S * .44, S * .82)], fill=(24, 46, 42, 255), width=max(2, int(S * .035)))
    return im


def cross(S, color=DANGER):
    im = new(S, S)
    d = ImageDraw.Draw(im)
    w = S * .16
    d.line((S * .28, S * .28, S * .72, S * .72), fill=color, width=int(w))
    d.line((S * .72, S * .28, S * .28, S * .72), fill=color, width=int(w))
    return im


def exclamation(S):
    im = new(S, S)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((S * .44, S * .20, S * .56, S * .68), radius=S * .05, fill=AMBER)
    d.ellipse((S * .43, S * .72, S * .57, S * .86), fill=AMBER)
    return im


def gear(S):
    im = new(S, S)
    d = ImageDraw.Draw(im)
    cx = cy = S / 2
    teeth = 8
    ro, ri = S * .40, S * .29
    pts = []
    for i in range(teeth * 2):
        ang = math.pi * i / teeth
        r = ro if i % 2 == 0 else ri
        pts.append((cx + math.cos(ang) * r, cy + math.sin(ang) * r))
    d.polygon(pts, fill=(40, 124, 106, 240))
    d.ellipse((cx - S * .16, cy - S * .16, cx + S * .16, cy + S * .16),
              fill=(10, 48, 44, 255))
    return im


def cart(S):
    im = new(S, S)
    d = ImageDraw.Draw(im)
    # mountain-backpack instead of shopping cart
    d.rounded_rectangle((S * .26, S * .30, S * .74, S * .80), radius=S * .10,
                        fill=JADE, outline=GOLD, width=max(2, int(S * .025)))
    d.arc((S * .36, S * .14, S * .64, S * .52), start=180, end=360,
          fill=GOLD, width=max(2, int(S * .03)))
    d.polygon([(S * .36, S * .66), (S * .47, S * .48), (S * .56, S * .60),
               (S * .66, S * .44), (S * .70, S * .66)], fill=MINT)
    return im


def tap(S):
    im = new(S, S)
    d = ImageDraw.Draw(im)
    d.ellipse((S * .40, S * .10, S * .72, S * .52), fill=(240, 218, 190, 255))
    d.rounded_rectangle((S * .34, S * .38, S * .74, S * .78), radius=S * .12,
                        fill=(255, 232, 204, 255))
    d.ellipse((S * .22, S * .44, S * .44, S * .72), fill=(240, 218, 190, 255))
    for i in range(3):
        ang = -math.pi / 2 + (i - 1) * 0.5
        x = S * .78 + math.cos(ang) * S * .12
        y = S * .26 + math.sin(ang) * S * .12
        d.line((S * .74, S * .30, x, y), fill=GOLD, width=max(2, int(S * .025)))
    return im


def key(S):
    im = new(S, S)
    d = ImageDraw.Draw(im)
    d.ellipse((S * .12, S * .32, S * .52, S * .72), outline=GOLD, width=max(3, int(S * .08)))
    d.line((S * .45, S * .62, S * .86, S * .30), fill=GOLD, width=max(3, int(S * .09)))
    d.line((S * .66, S * .48, S * .74, S * .60), fill=GOLD, width=max(2, int(S * .06)))
    d.line((S * .76, S * .40, S * .84, S * .52), fill=GOLD, width=max(2, int(S * .06)))
    return im


def gift(S, main=JADE):
    im = new(S, S)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((S * .14, S * .38, S * .86, S * .84), radius=S * .06,
                        fill=main, outline=GOLD, width=max(2, int(S * .03)))
    d.rectangle((S * .10, S * .32, S * .90, S * .46), fill=AMBER)
    d.line((S * .5, S * .32, S * .5, S * .84), fill=GOLD, width=max(2, int(S * .035)))
    d.arc((S * .30, S * .12, S * .52, S * .40), start=180, end=360,
          fill=GOLD, width=max(2, int(S * .035)))
    d.arc((S * .48, S * .12, S * .70, S * .40), start=180, end=360,
          fill=GOLD, width=max(2, int(S * .035)))
    return im


def pass_card(W, H):
    im = round_rect(W, H, H * .16, (12, 58, 52, 245), outline=GOLD, ow=max(2, H // 22))
    d = ImageDraw.Draw(im)
    d.polygon([(W * .16, H * .70), (W * .30, H * .40), (W * .40, H * .58),
               (W * .54, H * .30), (W * .70, H * .70)], fill=JADE_LT)
    d.ellipse((W * .70, H * .20, W * .86, H * .36), fill=AMBER)
    d.rounded_rectangle((W * .08, H * .76, W * .92, H * .86), radius=H * .05,
                        fill=(255, 214, 130, 180))
    return im


def loading_ring(S):
    im = new(S, S)
    d = ImageDraw.Draw(im)
    d.arc((S * .12, S * .12, S * .88, S * .88), start=30, end=330,
          fill=(120, 200, 174, 90), width=max(3, int(S * .08)))
    for a, col in [(0, AMBER), (100, GOLD), (210, MINT)]:
        d.arc((S * .12, S * .12, S * .88, S * .88), start=a, end=a + 80,
              fill=col, width=max(3, int(S * .08)))
    d.polygon([(S * .5, S * .34), (S * .40, S * .50), (S * .60, S * .50)], fill=GOLD)
    return im


def hero_2d(W, H):
    """new 2D protagonist: jade-clad summit climber with backpack + rope"""
    im = new(W, H)
    d = ImageDraw.Draw(im)
    cx = W * .5
    # rope coil
    d.arc((W * .18, H * .34, W * .52, H * .70), start=200, end=20,
          fill=AMBER, width=max(2, int(W * .05)))
    # backpack
    d.rounded_rectangle((W * .14, H * .40, W * .40, H * .80), radius=W * .08,
                        fill=(20, 78, 68, 255), outline=GOLD, width=2)
    # body
    d.rounded_rectangle((W * .38, H * .42, W * .68, H * .88), radius=W * .09,
                        fill=JADE, outline=(150, 216, 190, 255), width=2)
    # head + helmet
    d.ellipse((W * .42, H * .12, W * .70, H * .42), fill=(238, 206, 176, 255))
    d.pieslice((W * .38, H * .06, W * .74, H * .38), start=180, end=360,
               fill=AMBER)
    d.rounded_rectangle((W * .40, H * .26, W * .72, H * .32), radius=W * .03,
                        fill=(12, 52, 48, 255))
    # eye
    d.ellipse((W * .60, H * .24, W * .65, H * .28), fill=(12, 40, 38, 255))
    # arm reaching up
    d.line((W * .62, H * .50, W * .86, H * .20), fill=JADE_LT, width=max(3, int(W * .10)))
    d.ellipse((W * .82, H * .14, W * .94, H * .26), fill=(238, 206, 176, 255))
    # legs
    d.line((W * .48, H * .86, W * .40, H * .98), fill=(16, 66, 58, 255), width=max(3, int(W * .11)))
    d.line((W * .60, H * .86, W * .70, H * .98), fill=(16, 66, 58, 255), width=max(3, int(W * .11)))
    return im


def hat_icon(S, kind):
    im = new(S, S)
    d = ImageDraw.Draw(im)
    cx = S / 2
    base = [(S * .22, S * .70), (S * .78, S * .70), (S * .70, S * .44),
            (S * .30, S * .44)]
    cols = {
        "DEFAULT": (JADE, GOLD), "CAT": ((48, 132, 112), MINT),
        "DINO": ((28, 106, 90), AMBER), "MOUSE": ((40, 118, 100), CREAM),
        "PANDA": ((26, 92, 84), (230, 236, 228)), "ROOSTER": ((34, 116, 96), AMBER_LT),
    }
    body, accent = cols[kind]
    d.polygon(base, fill=body, outline=accent)
    d.rounded_rectangle((S * .18, S * .66, S * .82, S * .78), radius=S * .05,
                        fill=accent)
    if kind == "CAT":
        d.polygon([(S * .32, S * .44), (S * .30, S * .22), (S * .44, S * .40)], fill=accent)
        d.polygon([(S * .68, S * .44), (S * .70, S * .22), (S * .56, S * .40)], fill=accent)
    elif kind == "DINO":
        for x in (.34, .5, .66):
            d.polygon([(S * (x - .05), S * .44), (S * x, S * .18),
                       (S * (x + .05), S * .44)], fill=accent)
    elif kind == "MOUSE":
        d.ellipse((S * .22, S * .30, S * .44, S * .56), fill=accent)
        d.ellipse((S * .56, S * .30, S * .78, S * .56), fill=accent)
    elif kind == "PANDA":
        d.ellipse((S * .24, S * .26, S * .42, S * .46), fill=accent)
        d.ellipse((S * .58, S * .26, S * .76, S * .46), fill=accent)
        d.ellipse((S * .29, S * .31, S * .37, S * .41), fill=(30, 40, 38, 255))
        d.ellipse((S * .63, S * .31, S * .71, S * .41), fill=(30, 40, 38, 255))
    elif kind == "ROOSTER":
        d.polygon([(S * .44, S * .44), (S * .50, S * .16), (S * .58, S * .44)], fill=accent)
        d.polygon([(S * .58, S * .44), (S * .66, S * .22), (S * .70, S * .44)], fill=accent)
    # summit emblem
    d.polygon([(S * .5, S * .50), (S * .42, S * .62), (S * .58, S * .62)], fill=GOLD)
    return im


def frame_card(W, H, col=GOLD):
    im = new(W, H)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((3, 3, W - 4, H - 4), radius=min(W, H) * .18,
                        fill=(14, 60, 54, 210), outline=col, width=max(2, W // 22))
    d.line((W * .25, H * .78, W * .45, H * .50, W * .60, H * .64, W * .78, H * .38),
           fill=MINT, width=max(1, W // 40), joint="curve")
    return im


def glow_oval(S):
    im = new(S, S)
    d = ImageDraw.Draw(im)
    d.ellipse((4, 4, S - 5, S - 5), fill=(18, 70, 62, 180), outline=GOLD, width=max(2, S // 16))
    return im


def soft_shadow(S):
    return soft_glow((S, S), (4, 26, 24, 150), S // 4)


def circle_inner_fade(S):
    return radial(S, S, (S / 2, S / 2), (MINT[0], MINT[1], MINT[2], 150),
                  (MINT[0], MINT[1], MINT[2], 0), inner_alpha=150, outer_alpha=0)


def stretched(S, upward=False):
    im = new(S, S)
    d = ImageDraw.Draw(im)
    if upward:
        d.ellipse((S * .28, S * .06, S * .72, S * .94), fill=(150, 216, 190, 150))
    else:
        d.ellipse((S * .12, S * .30, S * .88, S * .70), fill=(150, 216, 190, 150))
    return im


def explosion(S):
    im = new(S, S)
    d = ImageDraw.Draw(im)
    cx = cy = S / 2
    for i in range(10):
        ang = 2 * math.pi * i / 10
        r1, r2 = S * .18, S * (.40 if i % 2 == 0 else .30)
        d.polygon([(cx + math.cos(ang - .18) * r1, cy + math.sin(ang - .18) * r1),
                   (cx + math.cos(ang) * r2, cy + math.sin(ang) * r2),
                   (cx + math.cos(ang + .18) * r1, cy + math.sin(ang + .18) * r1)],
                  fill=AMBER if i % 2 == 0 else GOLD)
    d.ellipse((cx - S * .16, cy - S * .16, cx + S * .16, cy + S * .16), fill=CREAM)
    return im


def rope_tex(S):
    im = new(S, S)
    px = np.zeros((S, S, 4), dtype=np.uint8)
    yy, xx = np.mgrid[0:S, 0:S]
    wave = np.sin((yy / S) * math.pi * 34) * 6 + np.sin((xx / S) * math.pi * 8) * 3
    base = 128 + wave * 6
    px[..., 0] = np.clip(base * 1.05, 0, 255)
    px[..., 1] = np.clip(base * 0.86, 0, 255)
    px[..., 2] = np.clip(base * 0.55, 0, 255)
    px[..., 3] = 255
    return Image.fromarray(px, "RGBA")


def key_tex(W, H):
    return vgrad(W, H, GOLD, AMBER)


def fit_icon(drawer, W, H):
    """draw a square icon then center it on an exact WxH transparent canvas"""
    S = min(W, H)
    inner = drawer(S)
    im = new(W, H)
    im.alpha_composite(inner, ((W - S) // 2, (H - S) // 2))
    return im


def skybox(kind):
    """4 distinct biomes, one unified 青岳朝阳 style — no watermark, no quota."""
    W = H = 1024
    d = ImageDraw.Draw
    if kind == "Mountains":
        top, bot = (14, 58, 66), AMBER_LT
        peaks = [(0, .08), (.14, .30), (.3, .16), (.46, .44), (.6, .24),
                 (.76, .40), (.9, .20), (1, .32)]
        base = .70
        rock = (18, 72, 68)
    elif kind == "City":
        top, bot = (18, 62, 72), (240, 168, 96)
        peaks = [(0, .14), (.18, .40), (.34, .26), (.5, .52), (.66, .30),
                 (.82, .46), (1, .22)]
        base = .74
        rock = (20, 66, 62)
    elif kind == "Egypt":
        top, bot = (30, 72, 78), (250, 178, 96)
        peaks = [(0, .06), (.2, .34), (.4, .18), (.58, .40), (.78, .22), (1, .38)]
        base = .72
        rock = (74, 92, 76)
    else:  # Tropical
        top, bot = (12, 64, 62), (232, 176, 104)
        peaks = [(0, .20), (.16, .44), (.32, .28), (.5, .50), (.68, .30),
                 (.84, .46), (1, .26)]
        base = .76
        rock = (14, 78, 58)

    im = vgrad(W, H, top, bot)
    sunx, suny = W * .72, H * .28
    im = Image.alpha_composite(im, radial(W, H, (sunx, suny),
                              (255, 226, 158), (255, 150, 70, 0),
                              inner_alpha=240, outer_alpha=0))
    b = new(W, H); sunburst(b, sunx, suny, (255, 208, 140, 26), 20)
    im = Image.alpha_composite(im, b)

    # far haze ridges
    dd = d(im)
    for k, (bb, col) in enumerate([(base - .10, (86, 130, 120, 150)),
                                   (base, rock + (240,))]):
        mountain(dd, W, H, H * bb,
                 [(x, y * (1 - k * .08)) for x, y in peaks], col)
    # layered foothills
    mountain(dd, W, H, H * .93,
             [(0, .20), (.25, .40), (.5, .26), (.75, .44), (1, .28)],
             (9, 46, 42, 255))

    # cloud sea
    cl = new(W, H); cd = d(cl)
    for k in range(7):
        cloud(cd, int(W * (.02 + .15 * k)), int(H * (.58 + .05 * (k % 3))),
              1.5, (236, 242, 232), 96)
    im = Image.alpha_composite(im, cl.filter(ImageFilter.GaussianBlur(7)))

    # biome-specific accents
    dd = d(im)
    if kind == "City":
        for (x, y, s) in [(.30, .56, 1), (.52, .48, 1.2), (.68, .60, .8)]:
            px, py = W * x, H * y
            dd.rectangle((px - 14 * s, py - 46 * s, px + 14 * s, py), fill=(238, 224, 190, 230))
            dd.polygon([(px - 22 * s, py - 46 * s), (px, py - 72 * s),
                        (px + 22 * s, py - 46 * s)], fill=AMBER)
    elif kind == "Egypt":
        for (x, y) in [(.28, .62), (.55, .54), (.74, .66)]:
            px, py = W * x, H * y
            dd.polygon([(px - 18, py), (px - 12, py - 60), (px + 12, py - 60),
                        (px + 18, py)], fill=(210, 160, 96, 220))
    elif kind == "Tropical":
        for (x, y) in [(.22, .64), (.46, .58), (.70, .66), (.86, .60)]:
            px, py = W * x, H * y
            dd.ellipse((px - 40, py - 90, px + 40, py - 10), fill=(16, 92, 60, 235))
            dd.line((px, py, px, py + 70), fill=(30, 70, 50), width=6)
    else:
        for (x, y) in [(.26, .58), (.62, .62), (.80, .52)]:
            px, py = W * x, H * y
            dd.polygon([(px, py - 60), (px - 26, py), (px + 26, py)],
                       fill=(28, 96, 84, 220))
    return im


def ad_claim_button():
    """incentive popup claim button (952x211)"""
    W, H = 952, 211
    im = new(W, H)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((5, 5, W - 6, H - 6), radius=H // 2,
                        fill=(16, 70, 62, 250), outline=GOLD, width=8)
    ov = radial(W, H, (W * .3, H * .5), (255, 160, 80, 120), (255, 160, 80, 0),
                inner_alpha=120, outer_alpha=0)
    im = Image.alpha_composite(im, ov)
    d = ImageDraw.Draw(im)
    txt = "领取岳晶"
    ts = fit_text(txt, W * .55, 116, bold=True, min_size=30)
    text_center(im, txt, (W * .5, H * .5), ts, CREAM, bold=True,
                stroke=3, stroke_fill=(8, 32, 28, 255))
    return im


# ---------------------------------------------------------------------------
# recipe table
# ---------------------------------------------------------------------------
def _claim_button():
    """Delegate to gen_claim_button: 952x307 canvas keeps baked text legible
    after Unity stretches it to 244x86 / 332x90."""
    from gen_claim_button import build
    return build()


def build_recipes():
    return {
        # ADSDK — three explicitly requested
        "AdSDK/Resources/侧边栏底板.png": lambda: sidebar_bg(),
        "AdSDK/Resources/修改侧边栏按钮图标6.png": lambda: sidebar_btn(),
        "AdSDK/Resources/修改侧边栏按钮图标 (1).png": lambda: ad_btn(),

        # AI-generated title background (already de-watermarked) — reuse from art_wc
        # (copied in copy_art step, not drawn here)

        # logo
        "Resources/UI/wq_logo.png": lambda: logo_big(),
        "Resources/UI/wq_logo_bar.png": lambda: logo_bar(),

        # doozy shapes
        "Doozy/Examples/Textures/Shapes/CircleFull@48px.png": lambda: solid_circle(48, JADE_LT + (255,)),
        "Doozy/Examples/Textures/Shapes/SquareFull@48px.png": lambda: solid_square(48, JADE_LT + (255,)),

        # 2D protagonist
        "GUI PRO Kit - Casual Game/ResourcesData/Sprite/Demo/Demo_Character/Character_Sample05_m.png": lambda: hero_2d(231, 228),

        # GUI PRO kit simple
        "GUI PRO Kit - Simple Casual/Sprite/Component/Button/Button_Custom/Btn_Rectangle03_White1.png": lambda: ui_button(110, JADE, GOLD, shadow=False, inner=False).resize((76, 110)),
        "GUI PRO Kit - Simple Casual/Sprite/Component/Frame/Frame_Demo_Light/CardFrame02,03_Focus.png": lambda: frame_card(103, 110),
        "GUI PRO Kit - Simple Casual/Sprite/Component/Frame/Frame_Demo_Light/ListFrame07.png": lambda: frame_card(92, 92, JADE_LT),
        "GUI PRO Kit - Simple Casual/Sprite/Component/Frame/Frame_Demo_Light/TableFrame04_1.png": lambda: round_rect(92, 92, 14, (16, 66, 58, 120), outline=(150, 216, 190, 120), ow=3),
        "GUI PRO Kit - Simple Casual/Sprite/Component/Icon_ItemIcons_(x2)/ItemIcons_256/itemicon_coin_gold_dollar.png": lambda: coin(256),

        # third-party GUI PRO kit
        "ThirdParty/GUI PRO Kit - Simple Casual/Sprite/Component/Frame/Frame_Custom/BasicFrame_Oval_63_White.png": lambda: glow_oval(63),
        "ThirdParty/GUI PRO Kit - Simple Casual/Sprite/Component/Frame/Frame_Demo_Dark/BasicFrame_Rectangle02_s_Gray.png": lambda: round_rect(74, 74, 12, (14, 60, 54, 230), outline=GOLD, ow=3),

        # HC starter pack
        "ThirdParty/HC_StarterPack/UI sprites/Buttons/HC_Button03_hardshadow.png": lambda: ui_button(512, JADE, GOLD),
        "ThirdParty/HC_StarterPack/UI sprites/Buttons/HC_Button04.png": lambda: ui_button(512, JADE_LT, GOLD),
        "ThirdParty/HC_StarterPack/UI sprites/Buttons/HC_Button04_Outline.png": lambda: button_outline(512),
        "ThirdParty/HC_StarterPack/UI sprites/Buttons/HC_RoundedOutlineInnerShadow_Black.png": lambda: round_rect(256, 256, 56, (10, 48, 44, 255), outline=GOLD, ow=6),
        "ThirdParty/HC_StarterPack/UI sprites/Buttons/HC_RoundedShadow_Outline.png": lambda: ui_button(256, JADE, (150, 216, 190)),

        "ThirdParty/HC_StarterPack/UI sprites/Currency/HC_CoinIconShiny.png": lambda: coin(128, AMBER, GOLD),
        "ThirdParty/HC_StarterPack/UI sprites/Icons&Objects/HC_Crown.png": lambda: crown(256),
        "ThirdParty/HC_StarterPack/UI sprites/Icons&Objects/HC_ExclamationMark.png": lambda: exclamation(512),
        "ThirdParty/HC_StarterPack/UI sprites/Icons&Objects/HC_Explosion_01.png": lambda: explosion(128),
        "ThirdParty/HC_StarterPack/UI sprites/Icons&Objects/HC_FatCross.png": lambda: cross(512, CREAM),
        "ThirdParty/HC_StarterPack/UI sprites/Icons&Objects/HC_Radial_Shine.png": lambda: radial_shine(1024),
        "ThirdParty/HC_StarterPack/UI sprites/Icons&Objects/HC_SettingsIcon_Outline.png": lambda: gear(128),
        "ThirdParty/HC_StarterPack/UI sprites/Icons&Objects/HC_ShopCartIcon.png": lambda: cart(512),
        "ThirdParty/HC_StarterPack/UI sprites/Icons&Objects/HC_Skull.png": lambda: skull(256),
        "ThirdParty/HC_StarterPack/UI sprites/Icons&Objects/Pictoicon_Tap.Png": lambda: tap(128),

        "ThirdParty/HC_StarterPack/UI sprites/SimpleShapes/HC_CircleInnerFade.png": lambda: circle_inner_fade(512),
        "ThirdParty/HC_StarterPack/UI sprites/SimpleShapes/HC_CircleSolid_64.png": lambda: solid_circle(256, JADE_LT + (255,)),
        "ThirdParty/HC_StarterPack/UI sprites/SimpleShapes/HC_CircleStretched.png": lambda: stretched(256),
        "ThirdParty/HC_StarterPack/UI sprites/SimpleShapes/HC_SoftShadow.png": lambda: soft_shadow(256),
        "ThirdParty/HC_StarterPack/UI sprites/SimpleShapes/HC_Superellipse.png": lambda: round_rect(512, 512, 210, (16, 70, 62, 235), outline=GOLD, ow=5),
        "ThirdParty/HC_StarterPack/UI sprites/SimpleShapes/HC_VerticalGradient.png": lambda: vertical_gradient(32, 128),

        # _Content 2D
        "_Content/2D/HC_CircleInnerFade_02.png": lambda: circle_inner_fade(512),
        "_Content/2D/HC_CircleStretched_upward.png": lambda: stretched(256, upward=True),
        "_Content/2D/Icons/Hat_CAT.png": lambda: hat_icon(512, "CAT"),
        "_Content/2D/Icons/Hat_DEFAULT.png": lambda: hat_icon(512, "DEFAULT"),
        "_Content/2D/Icons/Hat_DINO.png": lambda: hat_icon(512, "DINO"),
        "_Content/2D/Icons/Hat_MOUSE.png": lambda: hat_icon(512, "MOUSE"),
        "_Content/2D/Icons/Hat_PANDA.png": lambda: hat_icon(512, "PANDA"),
        "_Content/2D/Icons/Hat_ROOSTER.png": lambda: hat_icon(512, "ROOSTER"),
        "_Content/2D/LoadingIcon.png": lambda: loading_ring(128),

        "_Content/2D/Sprites/Icon_ImageIcon_Gift_Purple.png": lambda: fit_icon(lambda s: gift(s, JADE), 76, 81),
        "_Content/2D/Sprites/Icon_ImageIcon_Glod01_s.png": lambda: fit_icon(coin, 63, 65),
        "_Content/2D/Sprites/Icon_ImageIcon_Glod02.png": lambda: fit_icon(gem, 70, 81),
        "_Content/2D/Sprites/Icon_Key_Gold.png": lambda: key(128),
        "_Content/2D/Sprites/Icon_Reward_Pass_gold.png": lambda: pass_card(256, 189),
        "_Content/2D/Sprites/Icon_ShopIcon_Gold2.png": lambda: fit_icon(coin, 230, 177),
        "_Content/2D/Sprites/Icon_ShopIcon_Gold4.png": lambda: fit_icon(gem, 364, 292),

        # skyboxes (4 biomes, procedural, watermark-free)
        "_Content/2D/Textures/SkyBox_Mountains.png": lambda: skybox("Mountains"),
        "_Content/2D/Textures/SkyBox_City.png": lambda: skybox("City"),
        "_Content/2D/Textures/SkyBox_Egypt.png": lambda: skybox("Egypt"),
        "_Content/2D/Textures/SkyBox_Tropical.png": lambda: skybox("Tropical"),

        # incentive popup claim button (ADSDK, part of rewarded flow)
        "AdSDK/Resources/领取按钮.png": lambda: _claim_button(),

        # 3D texture
        "_Content/Models/Props/Items/KeyTEX.png": lambda: key_tex(32, 16),
        "_Content/2D/Textures/TEX_Rope.png": lambda: rope_tex(1024),
    }


def main():
    recipes = build_recipes()
    print("Recipes:", len(recipes))
    for path, fn in recipes.items():
        im = fn()
        # enforce exact original size where we know it
        save(path, im)
    print("DONE", len(recipes))


if __name__ == "__main__":
    main()
