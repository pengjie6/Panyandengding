# -*- coding: utf-8 -*-
"""把攀岩墙做成「山体」—— 第二版，暖色岩层 + 苔藓 + 裂隙。

第一版为什么看起来还是一块灰板：
  * 五条岩层的色差只有 ±5%，在 _BaseColor(1,0.99,0.95) 近白的情况下
    贴上去等于没有；手机小屏 + 环境光一压，就是一片均匀灰。
  * 而且是冷灰绿，跟「山」没关系。

这一版：
  * 暖色花岗岩（#9C8A72 系）+ 高低差 60 级以上的岩层
  * 岩层分界处有真实的层理阴影（AO）
  * 竖向节理裂隙（细、不规则）
  * 崖壁上长苔藓/草（绿，集中在岩层顶部平台上）
  * 全局上亮下暗，暗示天光
  * 无缝（value noise 本身按周期取模）

运行： python _uitools/wangchuan/gen_wall_rock2.py
"""
import os

import numpy as np
from PIL import Image, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MAT_DIR = os.path.join(ROOT, "Assets", "_Content", "Models", "Props", "Obstacles")
TEX_PATH = os.path.join(MAT_DIR, "TEX_Cliff_Rock.png")

SIZE = 1024


def _smooth(t):
    return t * t * (3.0 - 2.0 * t)


def value_noise(size, freq, seed):
    """周期 value noise，天然无缝。"""
    rng = np.random.default_rng(seed)
    grid = rng.random((freq, freq))
    xs = np.arange(size) * freq / size
    i0 = np.floor(xs).astype(int) % freq
    i1 = (i0 + 1) % freq
    tx = _smooth(xs - np.floor(xs))
    a = grid[np.ix_(i0, i0)]
    b = grid[np.ix_(i0, i1)]
    c = grid[np.ix_(i1, i0)]
    d = grid[np.ix_(i1, i1)]
    TX = tx[None, :]
    TY = tx[:, None]
    top = a * (1 - TX) + b * TX
    bot = c * (1 - TX) + d * TX
    return top * (1 - TY) + bot * TY


def fbm(size, seed, base=4, octaves=6, gain=0.5):
    out = np.zeros((size, size))
    amp, norm = 1.0, 0.0
    for i in range(octaves):
        out += value_noise(size, base * 2 ** i, seed + i * 17) * amp
        norm += amp
        amp *= gain
    return out / norm


def ridged(size, seed, base=4, octaves=5):
    """脊状噪声 —— 用来做裂缝/棱线。"""
    out = np.zeros((size, size))
    amp, norm = 1.0, 0.0
    for i in range(octaves):
        n = value_noise(size, base * 2 ** i, seed + i * 31)
        out += (1.0 - np.abs(n - 0.5) * 2.0) ** 2 * amp
        norm += amp
        amp *= 0.5
    return out / norm


def blur(a, r):
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "L")
    return np.array(im.filter(ImageFilter.GaussianBlur(r)), dtype=float)


# 暖色岩层（上→下），sRGB
STRATA = [
    (173, 156, 130),   # 顶部风化层  亮
    (128, 111, 90),    # 深色砂岩
    (166, 148, 120),   # 主岩体
    (104, 90, 74),     # 暗层
    (145, 127, 104),   # 中灰棕
    (117, 103, 86),    # 略带青的基岩
]


def main():
    print("[wall-v2] 生成山体岩壁 ...")
    xs = (np.arange(SIZE) + 0.5) / SIZE
    Y = np.tile(xs[:, None], (1, SIZE))
    X = np.tile(xs[None, :], (SIZE, 1))

    # ---- 1. 岩层：用低频噪声扭曲水平层理，边界柔中带硬 ----------------
    warp_big = fbm(SIZE, 201, base=3, octaves=4) - 0.5
    warp_fine = fbm(SIZE, 202, base=7, octaves=3) - 0.5
    yv = np.mod(Y + warp_big * 0.085 + warp_fine * 0.022, 1.0)

    nb = len(STRATA)
    band_f = yv * nb
    band_i = np.floor(band_f).astype(int) % nb
    frac = band_f - np.floor(band_f)

    rgb = np.zeros((SIZE, SIZE, 3))
    for i, col in enumerate(STRATA):
        rgb[band_i == i] = col

    # ---- 2. 层理阴影：每个分界面下方压一层暗，上方提一点亮 ------------
    # 分界面在 frac≈0 处，用"到边界的距离"做软阴影
    d_edge = np.minimum(frac, 1.0 - frac)          # 0 在边界
    seam = np.clip(1.0 - d_edge / 0.020, 0, 1) ** 1.1
    rgb *= (1.0 - seam[..., None] * 0.34)          # 深缝

    # 层内：靠上的部分受光（正上方光），靠下的部分含蓄
    lift = (0.5 - frac)[..., None]                 # 上 +0.5 下 -0.5
    rgb *= (1.0 + lift * 0.20)

    # ---- 3. 横向色漂移，避免同一条岩层死板 ----------------------------
    drift = fbm(SIZE, 77, base=2, octaves=3) - 0.5
    rgb *= (1.0 + drift[..., None] * 0.26)

    # ---- 4. 块状节理：Voronoi 式棱面，做出砾岩的体积感 ----------------
    # 用三层随机偏移的 ridged 噪声近似不规则块面
    blocks = np.zeros((SIZE, SIZE))
    for s, w in ((11, 0.5), (12, 0.3), (13, 0.2)):
        blocks += ridged(SIZE, 900 + s, base=3, octaves=3) * w
    blocks = blocks - blocks.min()
    blocks /= max(blocks.max(), 1e-6)
    rgb *= (1.0 + (blocks[..., None] - 0.55) * 0.22)

    # ---- 5. 竖向裂隙：拉长的脊噪声阈值化为细线 ------------------------
    # 用 X 低频 / Y 高频 的噪声做出"上下走"的节理
    fx = fbm(SIZE, 401, base=2, octaves=3) - 0.5
    fy = fbm(SIZE, 402, base=16, octaves=2) - 0.5
    crack_src = np.abs(fx * 0.85 + fy * 0.15)
    crack = np.clip(1.0 - crack_src / 0.022, 0, 1) ** 0.8
    crack = np.maximum(crack, 0.0)
    crack_soft = blur(crack * 255, 2) / 255.0
    # 裂隙里是暗的、湿的
    rgb *= (1.0 - np.clip(crack_soft, 0, 1)[..., None] * 0.42)

    # ---- 6. 苔藓 / 草：集中长在岩层顶部的平台上 ----------------------
    moss_src = fbm(SIZE, 1234, base=3, octaves=4)
    # frac 小 = 岩层顶部（因为 y 向下增长，这里取"靠上"）
    ledge = np.clip((0.42 - frac) / 0.42, 0, 1) ** 1.6
    moss_mask = np.clip((moss_src - 0.52) * 3.2, 0, 1) ** 1.35
    moss_mask = moss_mask * (0.30 + 0.70 * ledge)
    moss_mask = np.clip(moss_mask * 1.5, 0, 1)[..., None]

    moss_dark = np.array([74, 92, 48], dtype=float)
    moss_lite = np.array([122, 142, 78], dtype=float)
    mvar = fbm(SIZE, 4321, base=8, octaves=3)[..., None]
    moss = moss_dark * (1 - mvar) + moss_lite * mvar
    rgb = rgb * (1 - moss_mask * 0.92) + moss * (moss_mask * 0.92)

    # ---- 7. 细颗粒 + 细微雨痕 ----------------------------------------
    grit = fbm(SIZE, 91, base=48, octaves=3) - 0.5
    rgb += (grit * 12.0)[..., None]

    streak = fbm(SIZE, 555, base=3, octaves=2)
    streak = np.repeat(streak[:1, :], SIZE, axis=0)   # 竖向拉长
    rgb *= (1.0 + (streak - 0.5)[..., None] * 0.10)

    # ---- 8. 天光：上亮下暗 --------------------------------------------
    vert = np.linspace(1.10, 0.90, SIZE)[:, None, None]
    rgb *= vert

    arr = np.dstack([np.clip(rgb, 0, 255), np.full((SIZE, SIZE, 1), 255.0)])
    im = Image.fromarray(arr.astype(np.uint8), "RGBA").convert("RGB")
    im.save(TEX_PATH, "PNG")

    g = np.array(im.convert("L"), dtype=float)
    print("   ->", TEX_PATH, im.size)
    print("      亮度 min/avg/max = %d / %d / %d   对比度(标准差) = %.1f"
          % (g.min(), g.mean(), g.max(), g.std()))

    # 缩到 96px 看远处效果
    small = im.resize((96, 96), Image.LANCZOS)
    small.save(os.path.join(ROOT, "_uitools", "wangchuan", "preview_wall_small.png"))


if __name__ == "__main__":
    main()
