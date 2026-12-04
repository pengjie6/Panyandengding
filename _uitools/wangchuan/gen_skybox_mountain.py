# -*- coding: utf-8 -*-
"""把局内背景（天空盒）从星空换成山体全景。

关键发现：所有关卡场景（Level_0001..0015）的 skybox 都是
`ThirdParty/HC_StarterPack/Materials/HC_SkyBox_03.mat`，它挂的贴图是
`ThirdParty/HC_StarterPack/Textures/HC_SkyBox_03.png` —— 一张 4096x2048 的
深蓝星空银河图（Latitude-Longitude 等距圆柱投影，2:1）。

这张星空和新主题「赤金朝阳·青岳攀登」完全不搭，而且它就是玩家在攀岩时
看到的背景。这里直接重画成同规格的 2:1 全景山体：
    - 上方青蓝天空 → 地平线暖米色（清晨）
    - 一枚暖阳 + 大范围光晕
    - 四层山脊，越远越淡越偏天空色（空气透视），越近越深
    - 山脊之间压雾气带，避免"剪纸"硬边
    - 层内做上亮下暗的立体渐变 + 细颗粒

所有山脊用「整数频率正弦叠加」生成 => 水平方向天然无缝（0°/360° 接得住）。
全部程序化 => 零积分、无水印。

用法：python gen_skybox_mountain.py
"""
import os

import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "Assets/ThirdParty/HC_StarterPack/Textures/HC_SkyBox_03.png")
PREVIEW = os.path.join(ROOT, "_uitools/wangchuan")

W, H = 2048, 1024   # 导入上限就是 2048，再大只会被缩回去、白占包体
HOR = int(H * 0.515)          # 地平线行号


def seamless_profile(n, base, octaves, rng, power=1.0):
    """整数频率正弦叠加 -> 水平方向周期正好等于 n，天然无缝。"""
    prof = np.zeros(n, dtype=np.float32)
    amp = 1.0
    total = 0.0
    for k, a in octaves:
        phase = rng.random() * np.pi * 2
        prof += (np.sin(2 * np.pi * k * np.arange(n) / n + phase) * a).astype(np.float32)
        total += a
    prof /= max(total, 1e-6)
    prof = (prof * 0.5 + 0.5) ** power
    return base * (0.35 + 0.65 * prof)


def lerp(a, b, t):
    return a + (b - a) * t


def main():
    rng = np.random.default_rng(20261203)
    yy = np.arange(H, dtype=np.float32)[:, None] / H
    xx = np.arange(W, dtype=np.float32)[None, :] / W

    # ---------------- sky ----------------
    top = np.array([24, 68, 84], dtype=np.float32)
    mid = np.array([128, 170, 162], dtype=np.float32)
    low = np.array([252, 216, 154], dtype=np.float32)

    t = np.clip(yy / (HOR / H), 0.0, 1.0)
    t2 = t ** 0.75
    sky = np.where(t2[..., None] < 0.5,
                   top + (mid - top) * (t2[..., None] / 0.5),
                   mid + (low - mid) * ((t2[..., None] - 0.5) / 0.5))
    img = np.tile(sky, (1, W, 1)).astype(np.float32)

    # ---------------- sun + glow ----------------
    sun_x = 0.66
    sun_y = 0.135
    dx = np.minimum(np.abs(xx - sun_x), 1.0 - np.abs(xx - sun_x)) * (W / H)  # 修正 2:1 比例
    dy = yy - sun_y
    dist = np.sqrt(dx ** 2 + dy ** 2)

    for sigma, gain, col in ((0.30, 0.26, (255, 190, 122)),
                             (0.12, 0.26, (255, 220, 168)),
                             (0.032, 0.60, (255, 246, 220))):
        g = np.exp(-(dist ** 2) / (2 * sigma ** 2))
        img += g[..., None] * np.array(col, dtype=np.float32) * gain

    # ---------------- clouds ----------------
    def cloud_band(y0, thick, k_list, alpha, col):
        prof = seamless_profile(W, 1.0, k_list, rng, power=1.0)
        cy = y0 + (prof - 0.5) * thick
        d = np.abs(np.arange(H, dtype=np.float32)[:, None] - cy[None, :]) / thick
        m = np.clip(1.0 - d * 1.6, 0, 1) ** 1.6
        m = m * np.clip((prof[None, :] - 0.35) * 2.2, 0, 1)
        return m[..., None] * np.array(col, dtype=np.float32) * alpha

    img += cloud_band(H * 0.30, H * 0.055, [(3, 1.0), (7, .6), (13, .35), (23, .18)],
                      0.30, (255, 248, 236))
    img += cloud_band(H * 0.40, H * 0.045, [(2, 1.0), (5, .7), (11, .4), (19, .2)],
                      0.26, (255, 240, 220))

    # ---------------- mountain ranges ----------------
    # (base, octaves, color, haze toward sky, brightness top->bottom)
    layers = [
        # 最远：几乎融进天空，只留淡影
        (int(H * 0.150), [(2, 1.0), (5, .55), (9, .30), (17, .15)],
         np.array([196, 212, 202], np.float32), 0.86),
        # 远
        (int(H * 0.210), [(3, 1.0), (6, .60), (11, .32), (21, .16)],
         np.array([148, 178, 168], np.float32), 0.66),
        # 中
        (int(H * 0.272), [(2, 1.0), (4, .62), (9, .34), (16, .18)],
         np.array([92, 138, 126], np.float32), 0.44),
        # 近：深青绿岩体
        (int(H * 0.345), [(3, 1.0), (7, .55), (13, .3), (23, .16)],
         np.array([38, 78, 72], np.float32), 0.20),
    ]

    rows = np.arange(H, dtype=np.float32)[:, None]

    for base_h, octs, col, haze in layers:
        prof = seamless_profile(W, 1.0, octs, rng, power=1.25)
        ridge = HOR - base_h * prof[None, :]          # 山脊所在行
        inside = (rows >= ridge) & (rows < HOR + 4)
        depth = np.clip((rows - ridge) / np.maximum(base_h * 0.85, 1.0), 0, 1)

        # 越往下越暗一点点，形成体块感
        shade = (1.0 - depth * 0.22)[..., None]
        body = col * shade

        # 空气透视：把山体颜色混向地平线附近的天空色
        horizon_col = low * 0.92 + mid * 0.08
        body = body * (1.0 - haze) + horizon_col * haze

        # 山脊边缘一条更亮的受光边（很淡，避免硬描边）
        rim = np.clip(1.0 - (rows - ridge) / 5.0, 0, 1)[..., None]
        body = body + rim * np.array([26, 24, 18], np.float32) * (1.0 - haze * 0.7)

        # 层内斜向地层：用第二条无缝曲线做明暗调制，避免大色块发平
        strata = seamless_profile(W, 1.0, [(17, 1.0), (37, .55), (71, .3)], rng, power=1.0)
        band = 0.5 + 0.5 * np.cos(
            2 * np.pi * (rows / (H * 0.075) + strata[None, :] * 0.55))
        body = body * (0.988 + band[..., None] * 0.020)

        m = inside.astype(np.float32)[..., None]
        img = img * (1 - m) + body * m

        # 山脚雾气：让层与层之间不硬切
        fog = np.clip((rows - (HOR - base_h * 0.34)) / (base_h * 0.44), 0, 1)
        fog = (fog ** 1.8) * inside.astype(np.float32)
        img = img * (1 - fog[..., None] * 0.55) + \
            (low * 0.9 + mid * 0.1) * (fog[..., None] * 0.55)

    # ---------------- below horizon ----------------
    below = rows > HOR
    valley_light = low * 0.72 + mid * 0.28
    valley_dark = np.array([58, 92, 86], np.float32)
    g = np.clip((rows - HOR) / (H * 0.22), 0, 1)[..., None]
    ground = valley_light * (1 - g) + valley_dark * g
    gm = below.astype(np.float32)[..., None]
    img = img * (1 - gm) + ground * gm

    # ---------------- grain + vignette ----------------
    grain = rng.normal(0.0, 2.2, (H // 2, W // 2)).astype(np.float32)
    grain = np.array(Image.fromarray(grain).resize((W, H), Image.BICUBIC))
    img = img + grain[..., None]

    # 顶部略压暗，仰视天空更有纵深
    img = img * (1.0 - np.clip((0.16 - yy) / 0.16, 0, 1)[..., None] * 0.10)

    out = np.clip(img, 0, 255).astype(np.uint8)
    im = Image.fromarray(out, "RGB").convert("RGBA")
    im.save(OUT, "PNG")
    print("[skybox] ->", os.path.relpath(OUT, ROOT), im.size)

    # 预览：模拟摄像机水平视角（裁中间一条）
    crop = im.crop((0, int(H * 0.18), W, int(H * 0.86)))
    crop.resize((1200, int(1200 * crop.height / crop.width)), Image.LANCZOS).convert("RGB").save(
        os.path.join(PREVIEW, "preview_skybox.png"))
    print("   preview -> preview_skybox.png")


if __name__ == "__main__":
    main()
