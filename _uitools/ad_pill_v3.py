# -*- coding: utf-8 -*-
"""激励视频长条按钮 v3：字更大、更清晰。

问题：v2 版本星星占掉近一半宽度，6 个中文被压到很小（≈胶囊高的 14%），
      再加上整图模糊后叠加，边缘发虚 → 看不清。
做法：星星缩小并贴左，右侧留白收紧，字号按可用宽度最大化（目标 0.62*胶囊高），
      描边加粗、去掉整图模糊层，只保留文字外发光。
输出 860x430（2:1），显示 430x215 → 2 倍超采样。
"""
import sys, math
sys.path.insert(0, "D:/unitystudy/project/55/_uitools")
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from logo_soft import FONT_B, nebula, spaced_text

OUT = "D:/unitystudy/project/55/Assets/AdSDK/Resources/修改侧边栏按钮图标 (1).png"


def draw_pill(W=860, H=430):
    x0, x1 = 0, W - 1
    y0, y1 = 0, H - 1
    rad = H / 2.0

    # 胶囊底：靛蓝渐变 + 星云纹理
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).rounded_rectangle([x0, y0, x1, y1], radius=rad, fill=255)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    g = np.clip(yy / float(H), 0, 1)
    top = np.array([80, 62, 138], np.float32)
    bot = np.array([26, 21, 56], np.float32)
    col = top[None, None, :] * (1 - g[..., None]) + bot[None, None, :] * g[..., None]
    col *= nebula(W, H, 0.9, 1.10)[..., None]
    hl = np.clip(1 - (np.sqrt((xx - W * 0.26) ** 2 + (yy - H * 0.28) ** 2) / (W * 0.52)), 0, 1) ** 2.2
    col = np.clip(col + hl[..., None] * 30, 0, 255)
    img = Image.fromarray(np.dstack([col, np.asarray(mask, np.float32)]).astype(np.uint8), "RGBA")

    # 金边
    ring = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    rd = ImageDraw.Draw(ring)
    lw = max(4, int(H * 0.018))
    rd.rounded_rectangle([lw / 2, lw / 2, W - 1 - lw / 2, H - 1 - lw / 2],
                         radius=rad - lw / 2, outline=(255, 206, 140, 255), width=lw)
    img = Image.alpha_composite(img, ring)

    # 左侧四角星（缩小，靠近左边缘）
    d = ImageDraw.Draw(img)
    sy = H * 0.5
    sr = H * 0.165
    sx = rad * 0.62
    pts = []
    for i in range(8):
        a = math.pi / 4 * i - math.pi / 2
        rr = sr if i % 2 == 0 else sr * 0.32
        pts.append((sx + rr * math.cos(a), sy + rr * math.sin(a)))
    d.polygon(pts, fill=(255, 236, 182, 255))
    # 星星柔光（径向渐变，避免椭圆模糊出现同心环）
    rmax = sr * 2.2
    dist = np.sqrt((xx - sx) ** 2 + (yy - sy) ** 2)
    fall = np.clip(1 - dist / rmax, 0, 1) ** 2.0
    halo = Image.fromarray(np.dstack([
        np.full((H, W), 255, np.uint8),
        np.full((H, W), 214, np.uint8),
        np.full((H, W), 150, np.uint8),
        (fall * 60).astype(np.uint8),
    ]), "RGBA")
    img = Image.alpha_composite(img, halo)

    # 文字：星星右侧到金边内侧，字号最大化
    text = "看广告领星屑"
    tx0 = sx + sr + H * 0.09
    tx1 = W - rad * 0.40
    tc = (tx0 + tx1) / 2.0
    avail = tx1 - tx0

    fsize = int(H * 0.62)
    sp = 0
    f = ImageFont.truetype(FONT_B, fsize)
    while fsize > 12:
        f = ImageFont.truetype(FONT_B, fsize)
        sp = int(fsize * 0.04)
        total = sum(f.getlength(c) for c in text) + sp * (len(text) - 1)
        if total <= avail:
            break
        fsize -= 2

    img = spaced_text(img, text, f, (tc, sy), (255, 248, 234),
                      glow=(104, 72, 168), glow_r=int(H * 0.075),
                      spacing=sp,
                      stroke=max(2, int(H * 0.0055)), stroke_fill=(24, 16, 48))
    return img


if __name__ == "__main__":
    from PIL import ImageFilter  # noqa
    im = draw_pill()
    im.save(OUT)
    print("saved", OUT, im.size)
