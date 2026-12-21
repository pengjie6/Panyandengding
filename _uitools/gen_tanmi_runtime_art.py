# -*- coding: utf-8 -*-
"""
补换运行时品牌图与 Biom 背景（探秘突破障碍）。
纯 PIL 本地绘制：无水印、文字可控、尺寸/GUID 不变。
- Assets/Resources/UI/wq_logo.png       1024x1024 启动 Logo
- Assets/Resources/UI/wq_logo_bar.png   1024x320  横幅 Logo
- Assets/_Content/2D/Textures/SkyBox_Mountains.png  1024x1024
- Assets/_Content/2D/Textures/SkyBox_Tropical.png   1024x1024
- Assets/_Content/2D/Textures/SkyBox_Egypt.png      1024x1024
"""
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

random.seed(20261219)
np.random.seed(20261219)

FONT_BD = "C:/Windows/Fonts/msyhbd.ttc"
FONT_RG = "C:/Windows/Fonts/msyh.ttc"

# 色板：丛林绿 / 藤深绿 / 萤火黄
VINE_DARK  = (10, 46, 36)
VINE_DEEP  = (18, 68, 52)
JUNGLE     = (38, 121, 88)
LEAF       = (78, 170, 112)
LEAF_LT    = (126, 205, 145)
FIREFLY    = (250, 222, 92)
FIREFLY_LT = (255, 244, 170)
MIST       = (198, 224, 195)


def font(size, bold=True):
    return ImageFont.truetype(FONT_BD if bold else FONT_RG, size)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


# ---------------- 工具：柔和光晕 ----------------
def glow_layer(size, cx, cy, radius, color, alpha=150):
    layer = Image.new("RGBA", size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for r in range(radius, 0, -max(1, radius // 24)):
        t = 1 - r / radius
        c = color + (int(alpha * (t ** 2) * 0.16),)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=c)
    return layer.filter(ImageFilter.GaussianBlur(radius // 12))


# ---------------- 工具：藤蔓曲线 + 叶片 ----------------
def draw_vine(d, pts, width, color, leaf_every=70, leaf_color=None):
    d.line(pts, fill=color, width=width, joint="curve")
    lc = leaf_color or color
    total = 0
    for i in range(len(pts) - 1):
        x1, y1 = pts[i]; x2, y2 = pts[i + 1]
        seg = math.hypot(x2 - x1, y2 - y1)
        steps = max(1, int(seg / leaf_every))
        for s in range(steps):
            t = (s + 0.5) / steps
            x = x1 + (x2 - x1) * t
            y = y1 + (y2 - y1) * t
            ang = math.atan2(y2 - y1, x2 - x1)
            for side in (-1, 1):
                a = ang + side * 0.9
                L = 16 + (i % 3) * 4
                ex = x + math.cos(a) * L
                ey = y + math.sin(a) * L
                wx = 6; wy = 3
                d.ellipse([ex - wx, ey - wy, ex + wx, ey + wy], fill=lc)


def draw_fireflies(d, n, box, seed_shift=0):
    rnd = random.Random(777 + seed_shift)
    x0, y0, x1, y1 = box
    for _ in range(n):
        x = rnd.uniform(x0, x1); y = rnd.uniform(y0, y1)
        r = rnd.uniform(2, 5)
        d.ellipse([x - r, y - r, x + r, y + r], fill=FIREFLY_LT + (230,))


# ============ 1. 启动 Logo ============
def make_logo():
    S = 1024
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))

    # 圆形徽章（居中偏上）
    cx, cy, R = 512, 330, 232
    badge = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    bd = ImageDraw.Draw(badge)
    # 深绿盘 + 径向渐层
    for r in range(R, 0, -2):
        t = r / R
        col = lerp(JUNGLE, VINE_DARK, t)
        bd.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col + (255,))
    # 双描边圈
    bd.ellipse([cx - R, cy - R, cx + R, cy + R], outline=LEAF_LT + (255,), width=9)
    bd.ellipse([cx - R + 18, cy - R + 18, cx + R - 18, cy + R - 18], outline=FIREFLY + (180,), width=3)

    # 晨光太阳
    sx, sy, sr = 512, 268, 62
    badge.alpha_composite(glow_layer((S, S), sx, sy, 150, FIREFLY, 200))
    bd.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=FIREFLY_LT + (255,))
    bd.ellipse([sx - sr + 12, sy - sr + 12, sx + sr - 12, sy + sr - 12], fill=FIREFLY + (255,))

    # 秘境遗迹崖壁剪影（三级图腾塔）
    def tower(x, top, w, h, col):
        bd.polygon([(x - w/2, cy + 150), (x - w/2, top + 40), (x - w/2 + 14, top),
                    (x + w/2 - 14, top), (x + w/2, top + 40), (x + w/2, cy + 150)], fill=col)
        # 藤蔓纹（横向刻线）
        for yy in range(top + 70, cy + 130, 34):
            bd.line([(x - w/2 + 8, yy), (x + w/2 - 8, yy)], fill=LEAF + (150,), width=3)
    tower(430, 300, 96, 200, VINE_DEEP)
    tower(560, 268, 108, 230, VINE_DARK)
    tower(640, 330, 70, 170, (14, 56, 42))

    # 前景崖沿（起伏藤蔓状，避免直角矩形）
    ledge = [(cx - R + 14, cy + 128)]
    for i in range(9):
        xx = cx - R + 14 + (2 * R - 28) * i / 8
        yy = cy + 118 + (14 if i % 2 else -6)
        ledge.append((xx, yy))
    ledge += [(cx + R - 14, cy + R - 12), (cx - R + 14, cy + R - 12)]
    bd.polygon(ledge, fill=VINE_DEEP + (255,))
    # 崖沿藤蔓高光
    bd.line([(cx - R + 20, cy + 122), (cx + R - 20, cy + 122)], fill=LEAF + (170,), width=4)
    # 藤蔓
    draw_vine(bd, [(cx - R + 30, cy - 120), (cx - 120, cy - 30), (cx - 40, cy + 60), (cx + 90, cy + 110)],
              8, LEAF, 55, LEAF_LT)
    draw_vine(bd, [(cx + R - 20, cy - 90), (cx + 150, cy - 10), (cx + 60, cy + 90)],
              6, LEAF, 50, LEAF_LT)
    draw_fireflies(bd, 16, (cx - R + 30, cy - R + 30, cx + R - 30, cy + R - 30), 1)
    img.alpha_composite(badge)

    # 标题（描边立体）
    d = ImageDraw.Draw(img)
    title = "探秘突破障碍"
    f = font(104)
    bb = d.textbbox((0, 0), title, font=f)
    tw = bb[2] - bb[0]
    tx, ty = (S - tw) / 2 - bb[0], 626
    # 阴影
    d.text((tx + 5, ty + 6), title, font=f, fill=(4, 26, 20, 180))
    # 深绿描边 + 藤绿填充
    d.text((tx, ty), title, font=f, fill=LEAF_LT, stroke_width=10, stroke_fill=VINE_DARK)
    # 萤火高光描边一层
    d.text((tx, ty), title, font=f, fill=LEAF_LT, stroke_width=2, stroke_fill=FIREFLY)

    # slogan
    slogan = "秘境寻踪 · 攀越无界"
    fs = font(44, bold=False)
    bb2 = d.textbbox((0, 0), slogan, font=fs)
    sx2 = (S - (bb2[2] - bb2[0])) / 2 - bb2[0]
    d.text((sx2, 762), slogan, font=fs, fill=FIREFLY_LT)

    # 底部萤火分隔线
    d.line([(330, 838), (694, 838)], fill=FIREFLY + (210,), width=4)
    d.ellipse([508, 832, 516, 844], fill=FIREFLY_LT)

    img.save("Assets/Resources/UI/wq_logo.png")
    print("saved wq_logo.png", img.size)


# ============ 2. 横幅 Logo ============
def make_bar():
    W, H = 1024, 320
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    # 藤蔓石板圆角底板
    pad = 14
    rad = 66
    d.rounded_rectangle([pad, pad, W - pad, H - pad], radius=rad,
                        fill=VINE_DEEP + (255,), outline=LEAF + (255,), width=6)
    d.rounded_rectangle([pad + 10, pad + 10, W - pad - 10, H - pad - 10], radius=rad - 8,
                        outline=FIREFLY + (120,), width=2)

    # 左侧圆形徽章
    cx, cy, R = 146, H / 2, 106
    for r in range(R, 0, -2):
        t = r / R
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=lerp(JUNGLE, VINE_DARK, t) + (255,))
    d.ellipse([cx - R, cy - R, cx + R, cy + R], outline=LEAF_LT + (255,), width=5)
    # 太阳
    d.ellipse([cx - 22, cy - 54, cx + 22, cy - 10], fill=FIREFLY_LT + (255,))
    # 崖壁
    d.polygon([(cx - 62, cy + 62), (cx - 30, cy - 2), (cx - 6, cy + 26),
               (cx + 20, cy - 20), (cx + 62, cy + 62)], fill=VINE_DARK + (255,))
    d.line([(cx - 62, cy + 62), (cx + 62, cy + 62)], fill=LEAF + (220,), width=4)
    draw_fireflies(d, 6, (cx - 70, cy - 70, cx + 70, cy + 60), 3)

    # 分隔藤线
    d.line([(252, 56), (252, 264)], fill=LEAF + (200,), width=4)

    # 标题
    title = "探秘突破障碍"
    f = font(84)
    bb = d.textbbox((0, 0), title, font=f)
    tx, ty = 292, 66 - bb[1]
    d.text((tx + 3, ty + 4), title, font=f, fill=(4, 26, 20, 170))
    d.text((tx, ty), title, font=f, fill=LEAF_LT, stroke_width=8, stroke_fill=VINE_DARK)

    # slogan
    slogan = "探秘突破 · 勇攀秘境"
    fs = font(40, bold=False)
    d.text((296, 196), slogan, font=fs, fill=FIREFLY_LT)

    img.save("Assets/Resources/UI/wq_logo_bar.png")
    print("saved wq_logo_bar.png", img.size)


# ============ 3. Biom 背景（秘境丛林晨光，三种构图）============
def sky_gradient(variant):
    """竖直渐变 + 晨光晕，返回 RGB np 数组。"""
    W = H = 1024
    top = [(216, 232, 176), (196, 224, 170), (208, 228, 180)][variant]
    mid = [(120, 178, 132), (104, 168, 126), (130, 180, 138)][variant]
    bot = [(26, 78, 56), (20, 66, 50), (30, 84, 58)][variant]
    arr = np.zeros((H, W, 3), dtype=np.float32)
    for y in range(H):
        if y < H * 0.45:
            t = y / (H * 0.45)
            c = lerp(top, mid, t)
        else:
            t = (y - H * 0.45) / (H * 0.55)
            c = lerp(mid, bot, t)
        arr[y, :, :] = c
    # 轻微噪声，避免色带
    noise = np.random.normal(0, 2.2, (H, W, 1))
    arr = np.clip(arr + noise, 0, 255)
    return Image.fromarray(arr.astype(np.uint8), "RGB")


def make_biom(variant, path):
    img = sky_gradient(variant).convert("RGBA")
    d = ImageDraw.Draw(img, "RGBA")

    # 晨光光晕（左上方光源）
    img.alpha_composite(glow_layer(img.size, 300, 210, 420, FIREFLY, 130))

    d = ImageDraw.Draw(img, "RGBA")
    H = 1024

    # 远层树林剪影（锯齿树冠）
    def treeline(ybase, amp, color, step, seed):
        rnd = random.Random(seed)
        pts = [(0, H)]
        x = 0
        ys = []
        while x <= 1024 + step:
            ys.append(ybase + rnd.uniform(-amp, amp))
            x += step
        pts += [(i * step, ys[i]) for i in range(len(ys))]
        pts += [(1024, H)]
        d.polygon(pts, fill=color)

    treeline(560, 55, (58, 112, 86, 150), 46, 10 + variant)
    treeline(650, 42, (36, 88, 66, 200), 38, 20 + variant)

    if variant == 0:      # 峡谷遗迹：悬空石台 + 图腾柱
        d.polygon([(0, 1024), (0, 700), (150, 640), (250, 720), (330, 690),
                   (430, 800), (520, 760), (640, 860), (760, 810), (900, 900), (1024, 860), (1024, 1024)],
                  fill=(20, 62, 46, 255))
        # 悬空遗迹台
        d.polygon([(600, 470), (860, 470), (820, 520), (640, 520)], fill=(14, 52, 40, 255))
        for x in (650, 720, 790):
            d.polygon([(x - 16, 470), (x + 16, 470), (x + 10, 400), (x - 10, 400)], fill=(16, 56, 44, 255))
            d.line([(x - 12, 430), (x + 12, 430)], fill=LEAF + (140,), width=3)
    elif variant == 1:    # 雨林瀑布 + 藤桥
        d.polygon([(0, 1024), (0, 720), (180, 660), (340, 740), (520, 700),
                   (700, 780), (880, 720), (1024, 780), (1024, 1024)], fill=(18, 60, 44, 255))
        # 瀑布
        d.polygon([(430, 430), (500, 430), (560, 900), (380, 900)], fill=(190, 224, 210, 150))
        for x in range(400, 560, 26):
            d.line([(x, 460), (x - 20, 880)], fill=(220, 244, 230, 120), width=4)
        # 藤桥
        draw_vine(d, [(60, 600), (300, 660), (600, 660), (940, 590)], 6, (60, 120, 80, 230), 60, LEAF)
    else:                 # 图腾神庙 + 石阶
        d.polygon([(0, 1024), (0, 760), (200, 700), (420, 760), (640, 700),
                   (860, 760), (1024, 720), (1024, 1024)], fill=(20, 64, 46, 255))
        # 神庙阶梯金字塔
        for k in range(5):
            w = 420 - k * 70
            y = 700 - k * 66
            d.polygon([(512 - w/2, y + 66), (512 + w/2, y + 66),
                       (512 + w/2 - 30, y), (512 - w/2 + 30, y)], fill=(16, 54, 42, 255))
        d.rectangle([470, 380, 554, 440], fill=(12, 44, 34, 255))
        # 图腾柱
        for x in (170, 850):
            d.rectangle([x - 22, 520, x + 22, 820], fill=(14, 50, 38, 255))
            for yy in range(540, 810, 42):
                d.line([(x - 20, yy), (x + 20, yy)], fill=LEAF + (150,), width=3)

    # 前景藤蔓 + 蕨叶
    draw_vine(d, [(-20, 980), (180, 900), (360, 960), (560, 880), (820, 950), (1040, 900)],
              10, (26, 84, 60, 255), 60, (50, 130, 88, 255))
    d = ImageDraw.Draw(img, "RGBA")
    draw_fireflies(d, 26, (60, 300, 960, 860), 10 + variant)

    img.convert("RGB").save(path)
    print("saved", path, img.size)


if __name__ == "__main__":
    make_logo()
    make_bar()
    make_biom(0, "Assets/_Content/2D/Textures/SkyBox_Mountains.png")
    make_biom(1, "Assets/_Content/2D/Textures/SkyBox_Tropical.png")
    make_biom(2, "Assets/_Content/2D/Textures/SkyBox_Egypt.png")
    print("ALL DONE")
