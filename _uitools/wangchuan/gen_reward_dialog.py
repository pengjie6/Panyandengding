# -*- coding: utf-8 -*-
"""通关「奖励翻倍」弹窗重绘：底板 + 两个按钮（全部无烘焙文字）。

输出（均为显示尺寸的 2 倍，保证不糊）：
  Assets/AdSDK/Resources/ui_reward_panel.png   1284x1070  -> 642x535
  Assets/AdSDK/Resources/ui_btn_jade.png        500x200   -> 250x100（普通领取）
  Assets/AdSDK/Resources/ui_btn_gold.png        500x200   -> 250x100（双倍领取）
  Assets/AdSDK/Resources/按钮.png               500x200   -> 侧边栏共用（原为紫色）
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import drawlib as L

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
RES = os.path.join(ROOT, "Assets", "AdSDK", "Resources")

GOLD_RIM = (233, 197, 124)
GOLD_DARK = (122, 85, 32)
JADE_TOP = (26, 74, 65)
JADE_BOT = (12, 40, 36)


def rounded_mask(w, h, r, inset=0):
    m = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(m)
    d.rounded_rectangle((inset, inset, w - 1 - inset, h - 1 - inset), radius=r, fill=255)
    return m


def paste_masked(base, layer, mask):
    base.alpha_composite(Image.composite(layer, Image.new("RGBA", layer.size, (0, 0, 0, 0)), mask))


def make_panel(w=1284, h=1070, r=64):
    im = L.new(w, h)

    # ---- 外投影 ----
    shadow = L.new(w, h)
    ImageDraw.Draw(shadow).rounded_rectangle(
        (30, 44, w - 30, h - 14), radius=r, fill=(3, 16, 15, 150))
    shadow = shadow.filter(ImageFilter.GaussianBlur(26))
    im.alpha_composite(shadow)

    body_box = (26, 26, w - 26, h - 26)

    # ---- 内胆：深玉渐变 ----
    grad = L.vgrad(w, h, JADE_TOP + (255,), JADE_BOT + (255,))
    mask = rounded_mask(w, h, r, inset=26)
    paste_masked(im, grad, mask)

    # ---- 顶部极淡霞光（只在上 1/3，避免影响文字对比度）----
    glow = L.radial(w, h, (w * 0.5, h * 0.01), (255, 196, 120), (255, 196, 120),
                    inner_alpha=46, outer_alpha=0, power=1.6)
    paste_masked(im, glow, mask)

    # ---- 底部云海与山脊（压得很低，只做氛围）----
    decor = L.new(w, h)
    d = ImageDraw.Draw(decor)
    d.polygon([(0, h), (0, int(h * 0.845)),
               (int(w * 0.13), int(h * 0.79)), (int(w * 0.25), int(h * 0.838)),
               (int(w * 0.38), int(h * 0.765)), (int(w * 0.52), int(h * 0.842)),
               (int(w * 0.66), int(h * 0.78)), (int(w * 0.80), int(h * 0.845)),
               (int(w * 0.91), int(h * 0.80)), (w, int(h * 0.848)), (w, h)],
              fill=(31, 92, 78, 130))
    d.polygon([(0, h), (0, int(h * 0.905)), (int(w * 0.18), int(h * 0.878)),
               (int(w * 0.36), int(h * 0.918)), (int(w * 0.55), int(h * 0.884)),
               (int(w * 0.74), int(h * 0.922)), (int(w * 0.88), int(h * 0.892)),
               (w, int(h * 0.912)), (w, h)], fill=(20, 68, 58, 160))
    paint = Image.new("L", (w, h), 0)
    ImageDraw.Draw(paint).rectangle((26, int(h * 0.70), w - 26, h - 26), fill=255)
    paste_masked(im, decor, Image.composite(paint, Image.new("L", (w, h), 0), mask))

    # ---- 金边（外暗 / 亮金 / 内金线）----
    d = ImageDraw.Draw(im)
    d.rounded_rectangle(body_box, radius=r, outline=(78, 52, 18, 255), width=13)
    d.rounded_rectangle((34, 34, w - 34, h - 34), radius=r - 8, outline=GOLD_RIM + (255,), width=7)
    d.rounded_rectangle((48, 48, w - 48, h - 48), radius=r - 18, outline=(96, 66, 24, 255), width=3)

    # 顶部高光，让金边有金属感（只画在边框环内，避免出现横穿画面的杂线）
    gloss = L.new(w, h)
    ImageDraw.Draw(gloss).rounded_rectangle((36, 36, w - 37, h - 37), radius=r - 10,
                                            outline=(255, 246, 214, 190), width=6)
    inner = Image.new("L", (w, h), 0)
    ImageDraw.Draw(inner).rectangle((0, 0, w, 90), fill=255)
    im.alpha_composite(Image.composite(gloss, Image.new("RGBA", (w, h), (0, 0, 0, 0)), inner))

    # ---- 标题下方分隔线（视觉上把标题区和内容区分开）----
    line = L.new(w, h)
    dl = ImageDraw.Draw(line)
    dl.line((int(w * 0.16), 268, int(w * 0.84), 268), fill=(214, 178, 108, 110), width=4)
    im.alpha_composite(line)

    return im


def _plate(w, h, r, top, bot, rim, rim_dark, inner_light=None):
    im = L.new(w, h)
    body = L.new(w, h)
    ImageDraw.Draw(body).rounded_rectangle((10, 10, w - 11, h - 11), radius=r,
                                           fill=top + (255,))
    g = L.vgrad(w, h, top + (255,), bot + (255,))
    m = rounded_mask(w, h, r, inset=10)
    paste_masked(body, g, m)
    im.alpha_composite(body)

    d = ImageDraw.Draw(im)
    d.rounded_rectangle((10, 10, w - 11, h - 11), radius=r, outline=rim_dark + (255,), width=10)
    d.rounded_rectangle((15, 15, w - 16, h - 16), radius=r - 5, outline=rim + (255,), width=6)
    if inner_light:
        d.rounded_rectangle((26, 26, w - 27, h - 27), radius=r - 14,
                            outline=inner_light + (140,), width=3)

    # 顶部一道柔光，金属感
    gl = L.new(w, h)
    ImageDraw.Draw(gl).rounded_rectangle((30, 20, w - 30, 74), radius=r - 10,
                                         fill=(255, 255, 255, 26))
    gl = gl.filter(ImageFilter.GaussianBlur(12))
    im.alpha_composite(gl)
    return im


def make_btn_jade(w=500, h=200):
    return _plate(w, h, 64, (30, 84, 74), (13, 41, 37), GOLD_RIM, GOLD_DARK,
                  inner_light=(150, 214, 190))


def make_btn_gold(w=500, h=200):
    im = _plate(w, h, 64, (255, 232, 178), (222, 172, 90), (255, 243, 205), (108, 72, 24),
                inner_light=(255, 250, 226))
    # 金色按钮的底部压暗，避免整块发飘
    shade = L.new(w, h)
    ImageDraw.Draw(shade).rounded_rectangle((14, int(h * 0.55), w - 15, h - 14), radius=52,
                                            fill=(120, 78, 20, 56))
    shade = shade.filter(ImageFilter.GaussianBlur(16))
    m = rounded_mask(w, h, 64, inset=10)
    paste_masked(im, shade, m)
    return im


def save(img, name, guid=None):
    path = os.path.join(RES, name)
    img.save(path, "PNG", optimize=True)
    # 同步 meta：从 按钮.png.meta 复制，替换 guid 与 spriteID
    if guid:
        src = os.path.join(RES, "按钮.png.meta")
        txt = open(src, encoding="utf-8").read()
        import re
        txt = re.sub(r"^guid: \w+$", "guid: " + guid, txt, flags=re.M)
        txt = re.sub(r"spriteID: \w+", "spriteID: " + guid[:16] + "0" * 16, txt)
        open(path + ".meta", "w", encoding="utf-8", newline="\n").write(txt)
    kb = os.path.getsize(path) / 1024.0
    print("%-28s %sx%s  %.0f KB" % (name, img.size[0], img.size[1], kb))


if __name__ == "__main__":
    save(make_panel(), "ui_reward_panel.png", "9f2c1a4b6d8e0f1357a9c3b5d7e9f124")
    save(make_btn_jade(), "ui_btn_jade.png", "9f2c1a4b6d8e0f1357a9c3b5d7e9f125")
    save(make_btn_gold(), "ui_btn_gold.png", "9f2c1a4b6d8e0f1357a9c3b5d7e9f126")
    # 侧边栏共用的「确认」按钮（原来是紫色），换成同风格的玉牌
    save(make_btn_jade(500, 176), "按钮.png")
