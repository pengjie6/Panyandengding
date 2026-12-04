# -*- coding: utf-8 -*-
"""重做「领取岳晶」按钮贴图（952x307）。

历史：这张图最早是 952x211，被 Simple 拉伸后文字糊成一团；后来改到 952x307 配字距，
文字清楚了，但**边缘还是脏**——金边柔光用了整画布 GaussianBlur，光晕被画布边界一刀切，
留下四边 alpha 60~80 的暖色"雾"，在浅色岩石背景上就是一圈灰黄方框。

这次统一用「超采样 + 光晕只在胶囊内」的画法：
  * 4 倍超采样后 LANCZOS 下采样 → 边缘只有 1~2px 抗锯齿；
  * 所有柔光都乘胶囊遮罩，胶囊外 alpha 严格 0；
  * 保留原来的字号 142 / 字距 16（缩到 244x86 仍然清楚）。
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from drawlib import GOLD, font, new

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "Assets", "AdSDK", "Resources", "领取按钮.png")

W, H = 952, 307
TEXT = "领取岳晶"
SIZE = 142
TRACK = 16

SS = 4
OUT_PAD = 6          # 胶囊距画布边
RIM_DARK = 4
RIM_GOLD = 10

JADE_TOP = (20, 92, 80)
JADE_BOT = (8, 38, 34)
GOLD_HI = (255, 226, 168)
GOLD_MID = (241, 195, 116)
GOLD_LO = (176, 122, 48)
CREAM = (255, 249, 234)

w, h = W * SS, H * SS


def capsule(inset, grow=0):
    m = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(m)
    pad = (inset - grow) * SS
    d.rounded_rectangle((pad, pad, w - 1 - pad, h - 1 - pad),
                        radius=((H - 2 * inset) // 2 + grow) * SS, fill=255)
    return m


def ringimg(inset, width, color):
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    p = inset * SS
    d.rounded_rectangle((p, p, w - 1 - p, h - 1 - p),
                        radius=(H - 2 * inset) // 2 * SS,
                        outline=color, width=max(1, width * SS))
    return layer


def draw_tracked(layer, text, center, size, fill, tracking, stroke=0, stroke_fill=None):
    f = font(size, bold=True)
    d = ImageDraw.Draw(layer)
    widths = [f.getbbox(ch)[2] - f.getbbox(ch)[0] for ch in text]
    total = sum(widths) + tracking * (len(text) - 1)
    x = center[0] - total / 2
    for ch, cw in zip(text, widths):
        bb = f.getbbox(ch)
        d.text((x - bb[0], center[1]), ch, font=f, fill=fill, anchor="lm",
               stroke_width=stroke, stroke_fill=stroke_fill)
        x += cw + tracking


def build():
    canvas = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    mask = capsule(OUT_PAD)

    # ---------- 玉色底 ----------
    t = np.linspace(0, 1, h)[:, None, None]
    a = np.array(JADE_TOP, float)[None, None, :]
    b = np.array(JADE_BOT, float)[None, None, :]
    arr = (a * (1 - t) + b * t)
    arr = np.repeat(arr, w, axis=1)
    body = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB").convert("RGBA")

    # 顶部柔光（纵向平滑，不用椭圆，避免留下弧线）
    yy = np.linspace(0.0, 1.0, h)[:, None]
    ramp = np.clip((0.60 - yy) / 0.60, 0.0, 1.0) ** 1.4 * 46.0
    gloss = Image.new("RGBA", (w, h), (200, 255, 240, 0))
    gloss.putalpha(Image.fromarray(np.repeat(ramp, w, axis=1).astype(np.uint8), "L"))
    body = Image.alpha_composite(body, gloss)
    body.putalpha(mask)
    canvas = Image.alpha_composite(canvas, body)

    # ---------- 金边 ----------
    canvas = Image.alpha_composite(canvas, ringimg(OUT_PAD, RIM_DARK, GOLD_LO + (240,)))
    canvas = Image.alpha_composite(canvas, ringimg(OUT_PAD + RIM_DARK, RIM_GOLD, GOLD_MID + (255,)))
    canvas = Image.alpha_composite(canvas, ringimg(OUT_PAD + RIM_DARK, 3, GOLD_HI + (140,)))

    # ---------- 金边内侧一圈暖光：取消 ----------
    # 16px 的光环在高斯后会在裁切处留下一条硬边（看起来像一条接缝），
    # 这里干脆不做内发光，靠金边本身和玉色渐变撑住质感。

    # ---------- 文字 ----------
    draw_tracked(canvas, TEXT, (W / 2 * SS, H / 2 * SS + 5 * SS), SIZE * SS,
                 (4, 30, 26, 170), TRACK * SS, stroke=9 * SS,
                 stroke_fill=(4, 30, 26, 170))
    draw_tracked(canvas, TEXT, (W / 2 * SS, H / 2 * SS), SIZE * SS,
                 CREAM + (255,), TRACK * SS, stroke=6 * SS,
                 stroke_fill=(10, 38, 34, 255))

    # ---------- 下采样 + 清边 ----------
    out = canvas.resize((W, H), Image.LANCZOS)
    arr = np.array(out).astype(np.int16)
    al = arr[..., 3]
    al = np.where(al < 10, 0, al)
    al = np.where(al > 245, 255, al)
    arr[..., 3] = al
    arr[al == 0, 0:3] = 0
    return Image.fromarray(arr.astype(np.uint8), "RGBA")


def simulate(im):
    for name, (sw, sh) in {"AdConfirm_244x86": (244, 86),
                           "AdSliderBar_333x90": (333, 90)}.items():
        small = im.resize((sw, sh), Image.LANCZOS)
        bg = Image.new("RGBA", (sw, sh), (196, 178, 148, 255))
        bg.alpha_composite(small)
        bg.convert("RGB").resize((sw * 3, sh * 3), Image.NEAREST).save(
            os.path.join(ROOT, "_uitools", "wangchuan", "sim_%s.png" % name))


def main():
    im = build()
    im.save(OUT, "PNG", optimize=True)
    a = np.array(im)[..., 3]
    print("[claim] wrote", OUT, im.size, os.path.getsize(OUT) // 1024, "KB")
    print("  alpha==0:", int((a == 0).sum()), " 半透明:", int(((a > 0) & (a < 245)).sum()),
          " 四角:", [int(a[0, 0]), int(a[0, -1]), int(a[-1, 0]), int(a[-1, -1])])
    simulate(im)


if __name__ == "__main__":
    main()
