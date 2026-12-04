# -*- coding: utf-8 -*-
"""重画激励按钮「看广告领岳晶」——目标：边缘绝对干净。

旧图的问题（都被量化验证过）：
  1. `radial()` 生成的琥珀色径向光晕直接叠到了整张画布上，胶囊外侧留下
     alpha 36~71 的暖色"雾"，也就是用户看到的脏边；
  2. 金色描边 12px 宽 + 内侧 3px 细线，缩小到 113px 显示后变成毛刺和摩尔纹；
  3. 贴图 860x430 关掉了 mipmap，7.6 倍缩小产生严重锯齿。

做法：
  * 4 倍超采样绘制后 LANCZOS 下采样 → 边缘只有 1~2px 的抗锯齿；
  * 所有光晕都乘上胶囊遮罩，胶囊外 alpha 严格为 0；
  * 单圈金边 + 暗色外轮廓，去掉内侧细线（缩小后看不见反而添乱）；
  * 下采样后再做一次 alpha 硬阈值，杜绝残留的微弱半透明。
"""

import os
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import drawlib as L

SS = 4                      # 超采样倍数
W, H = 860, 430             # 输出尺寸（必须与原图一致，prefab 里是 430x215）
OUT = 6                     # 胶囊距画布边距
RIM_DARK = 4                # 暗色外轮廓宽度
RIM_GOLD = 13               # 金边宽度
JADE_TOP = (26, 98, 86)
JADE_BOT = (10, 42, 38)
GOLD_HI = (255, 226, 168)
GOLD_MID = (241, 195, 116)
GOLD_LO = (186, 132, 56)
CREAM = (250, 243, 226)

w, h = W * SS, H * SS


def capsule_mask(inset):
    m = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(m)
    d.rounded_rectangle((inset * SS, inset * SS, w - 1 - inset * SS, h - 1 - inset * SS),
                        radius=(H - 2 * inset) // 2 * SS, fill=255)
    return m


def ring(inset, width, color):
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.rounded_rectangle((inset * SS, inset * SS, w - 1 - inset * SS, h - 1 - inset * SS),
                        radius=(H - 2 * inset) // 2 * SS,
                        outline=color, width=max(1, width * SS))
    return layer


def build():
    canvas = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    # ---------- 1. 玉色底（垂直渐变 + 顶部柔光） ----------
    body = L.vgrad(w, h, JADE_TOP, JADE_BOT, alpha=255)

    # 顶部柔光：纵向平滑渐变（不能用椭圆，椭圆边界会在按钮里留下一道弧线）
    yy = np.linspace(0.0, 1.0, h)[:, None]
    ramp = np.clip((0.55 - yy) / 0.55, 0.0, 1.0) ** 1.5 * 58.0
    gloss = np.repeat(ramp, w, axis=1)
    gloss_img = Image.new("RGBA", (w, h), (206, 255, 240, 0))
    gloss_img.putalpha(Image.fromarray(gloss.astype(np.uint8), "L"))
    body = Image.alpha_composite(body, gloss_img)

    mask = capsule_mask(OUT)
    body.putalpha(Image.composite(body.getchannel("A"), Image.new("L", (w, h), 0), mask))
    canvas = Image.alpha_composite(canvas, body)

    # ---------- 2. 金边 ----------
    # 暗色外轮廓（压住边缘，浅背景下才不飘）
    canvas = Image.alpha_composite(canvas, ring(OUT, RIM_DARK, GOLD_LO + (235,)))
    # 主金边
    canvas = Image.alpha_composite(canvas, ring(OUT + RIM_DARK, RIM_GOLD, GOLD_MID + (255,)))
    # 金边外沿一条极细的高光，做出金属厚度（严格贴在同一胶囊轮廓上）
    canvas = Image.alpha_composite(canvas, ring(OUT + RIM_DARK, 3, GOLD_HI + (150,)))

    # ---------- 3. 四角星（右侧） ----------
    d = ImageDraw.Draw(canvas)
    sx, sy, sr = W * 0.795, H * 0.5, H * 0.275
    k = sr * 0.30
    pts = [(sx, sy - sr), (sx + k * 0.9, sy - k * 0.9), (sx + sr, sy),
           (sx + k * 0.9, sy + k * 0.9), (sx, sy + sr),
           (sx - k * 0.9, sy + k * 0.9), (sx - sr, sy),
           (sx - k * 0.9, sy - k * 0.9)]
    pts = [(x * SS, y * SS) for x, y in pts]
    d.line(pts + [pts[0]], fill=(178, 122, 44, 255), width=int(3.2 * SS), joint="curve")
    d.polygon(pts, fill=(255, 208, 116, 255))

    # ---------- 4. 文字 ----------
    txt = "看广告领岳晶"
    size = L.fit_text(txt, W * 0.50, 176, bold=True, min_size=40)
    L.text_center(canvas, txt, (W * 0.372 * SS, H * 0.5 * SS), size * SS,
                  CREAM + (255,), bold=True, stroke=max(3, size // 15) * SS,
                  stroke_fill=(9, 38, 33, 255))

    # ---------- 5. 下采样 + 清理 ----------
    out = canvas.resize((W, H), Image.LANCZOS)
    arr = np.array(out).astype(np.int16)
    a = arr[..., 3]
    a = np.where(a < 10, 0, a)
    a = np.where(a > 245, 255, a)
    arr[..., 3] = a
    arr[a == 0, 0:3] = 0
    return Image.fromarray(arr.astype(np.uint8), "RGBA")


if __name__ == "__main__":
    root = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
    dst = os.path.join(root, "Assets", "AdSDK", "Resources", "修改侧边栏按钮图标 (1).png")
    im = build()
    im.save(dst, "PNG", optimize=True)
    print("saved", dst, im.size, os.path.getsize(dst) // 1024, "KB")

    # 质检：边缘 alpha 必须严格 0
    a = np.array(im)[..., 3]
    print("alpha==0 像素:", int((a == 0).sum()), " 半透明(1..245):", int(((a > 0) & (a < 245)).sum()))
    corners = [int(a[0, 0]), int(a[0, -1]), int(a[-1, 0]), int(a[-1, -1])]
    print("四角 alpha:", corners)
