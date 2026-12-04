# -*- coding: utf-8 -*-
"""山体岩壁贴图 v4 —— 垂直节理 + 水平层理。

v3 的问题：Voronoi 均质小格 -> 一眼鹅卵石墙，不是山。

v4 结构（太行山/张家界那种层状石灰岩崖壁）：
  * 主结构：竖直方向的侵蚀沟槽（各向异性噪声，x 高频 / y 低频）
  * 次结构：5~6 条水平层理面，层界处有阴影线和轻微错台
  * 大形：低频起伏，让整面墙有大块的转折面，不是平的
  * 苔藓：只长在朝上的小平台和层理边缘
  * 全部由高度场算法线 + 方向光烘焙，凹凸是算出来的

运行： python _uitools/wangchuan/gen_wall_rock4.py
"""
import os

import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MAT_DIR = os.path.join(ROOT, "Assets", "_Content", "Models", "Props", "Obstacles")
TEX_PATH = os.path.join(MAT_DIR, "TEX_Cliff_Rock.png")
PREVIEW = os.path.join(ROOT, "_uitools", "wangchuan", "preview_wall_v4.png")

SIZE = 1024


# --------------------------------------------------------------------------
def _smooth(t):
    return t * t * (3.0 - 2.0 * t)


def noise2(size, fx, fy, seed):
    """各向异性可平铺 value noise。"""
    rng = np.random.default_rng(seed)
    grid = rng.random((fy, fx))
    xs = np.arange(size) * fx / size
    ys = np.arange(size) * fy / size
    ix0 = np.floor(xs).astype(int) % fx
    ix1 = (ix0 + 1) % fx
    iy0 = np.floor(ys).astype(int) % fy
    iy1 = (iy0 + 1) % fy
    tx = _smooth(xs - np.floor(xs))[None, :]
    ty = _smooth(ys - np.floor(ys))[:, None]
    a = grid[np.ix_(iy0, ix0)]
    b = grid[np.ix_(iy0, ix1)]
    c = grid[np.ix_(iy1, ix0)]
    d = grid[np.ix_(iy1, ix1)]
    return ((a * (1 - tx) + b * tx) * (1 - ty) +
            (c * (1 - tx) + d * tx) * ty)


def fbm2(size, fx, fy, seed, octaves=5, gain=0.5):
    out = np.zeros((size, size))
    amp, norm = 1.0, 0.0
    for i in range(octaves):
        out += noise2(size, max(1, fx * 2 ** i), max(1, fy * 2 ** i),
                      seed + i * 19) * amp
        norm += amp
        amp *= gain
    return out / norm


def ridged2(size, fx, fy, seed, octaves=4, gain=0.55):
    out = np.zeros((size, size))
    amp, norm = 1.0, 0.0
    for i in range(octaves):
        n = noise2(size, max(1, fx * 2 ** i), max(1, fy * 2 ** i), seed + i * 23)
        out += (1.0 - np.abs(n - 0.5) * 2.0) ** 2.4 * amp
        norm += amp
        amp *= gain
    return out / norm


def norm01(a):
    a = a - a.min()
    return a / max(a.max(), 1e-9)


# 层理配色（sRGB）—— 暖灰石灰岩
BAND_COLORS = np.array([
    [178, 168, 148],
    [141, 129, 110],
    [167, 155, 134],
    [120, 110,  94],
    [156, 145, 124],
    [104,  95,  82],
], dtype=float)
N_BANDS = len(BAND_COLORS)


def main():
    print("[wall-v4] 垂直节理 + 水平层理 ...")
    Y, X = np.mgrid[0:SIZE, 0:SIZE] / SIZE

    # ---- 1. 竖直侵蚀沟槽：x 高频、y 低频，形成上下贯通的明暗条带 ------
    groove = ridged2(SIZE, 13, 1, 101, octaves=4)
    groove2 = ridged2(SIZE, 31, 2, 102, octaves=3)
    vfurrow = norm01(groove * 0.72 + groove2 * 0.28)

    # 沟槽的疏密不均匀：用一层低频噪声去调制宽度
    density = fbm2(SIZE, 3, 2, 103, octaves=3)
    vfurrow = vfurrow * (0.7 + 0.6 * density)

    # ---- 2. 水平层理：轻微错台 + 层界阴影 -----------------------------
    warp = fbm2(SIZE, 2, 4, 104, octaves=4) - 0.5
    yv = np.mod(Y + warp * 0.055, 1.0)
    band_f = yv * N_BANDS
    band_i = np.floor(band_f).astype(int) % N_BANDS
    band_t = band_f - np.floor(band_f)

    # 层内缓升、层顶陡降 -> 台阶
    terrace = band_t ** 2.6

    # 层界细阴影：只压很窄一条
    dist = np.minimum(band_t, 1.0 - band_t)
    seam = np.clip(1.0 - dist / 0.008, 0, 1) ** 0.7

    # ---- 3. 大形与碎屑 ------------------------------------------------
    big = fbm2(SIZE, 2, 3, 105, octaves=4) - 0.5
    mid = fbm2(SIZE, 9, 9, 106, octaves=4) - 0.5
    fine = noise2(SIZE, 160, 160, 107) - 0.5

    H = (big * 1.15 +
         vfurrow * 1.55 +
         terrace * 1.25 -
         seam * 1.10 +
         mid * 0.26 +
         fine * 0.035)

    # ---- 4. 法线 & 光照 -------------------------------------------------
    gy, gx = np.gradient(H)
    s = 30.0
    nx, ny = -gx * s, gy * s
    nz = np.ones_like(H)
    ln = np.sqrt(nx * nx + ny * ny + nz * nz)
    nx, ny, nz = nx / ln, ny / ln, nz / ln

    L = np.array([-0.55, 0.52, 0.65])
    L /= np.linalg.norm(L)
    lam = np.clip(nx * L[0] + ny * L[1] + nz * L[2], 0, 1)
    sky = np.clip(ny, 0, 1)

    shade = np.clip(0.34 + lam * 0.80 + sky * 0.20, 0, 1.60)
    shade *= (1.0 - seam * 0.30)
    shade *= (1.0 - np.clip(vfurrow - 0.55, 0, 1) * 0.30)   # 沟底更暗

    # ---- 5. 底色 --------------------------------------------------------
    rgb = np.zeros((SIZE, SIZE, 3))
    for i in range(N_BANDS):
        rgb[band_i == i] = BAND_COLORS[i]

    drift = fbm2(SIZE, 2, 2, 108, octaves=3) - 0.5
    rgb *= (1.0 + drift[..., None] * 0.16)

    out = rgb * shade[..., None]

    # ---- 6. 苔藓：朝上的平台 + 层理边缘 ---------------------------------
    moss_src = fbm2(SIZE, 6, 6, 109, octaves=4)
    ledge = np.clip(1.0 - band_t / 0.40, 0, 1) ** 1.5
    slope_up = np.clip((ny - 0.28) / 0.40, 0, 1)
    mm = np.clip((moss_src - 0.52) * 3.0, 0, 1) ** 1.1
    mm = np.clip(mm * slope_up * (0.18 + 0.82 * ledge) * 1.8, 0, 1)[..., None]

    mvar = fbm2(SIZE, 16, 16, 110, octaves=3)[..., None]
    moss = (np.array([68, 86, 42]) * (1 - mvar) +
            np.array([118, 140, 70]) * mvar)
    out = out * (1 - mm) + moss * mm * (0.5 + shade[..., None] * 0.5)

    # ---- 7. 颗粒 --------------------------------------------------------
    out += ((noise2(SIZE, 300, 300, 111) - 0.5) * 8.0)[..., None]
    out = np.clip(out, 0, 255)

    arr = np.dstack([out, np.full((SIZE, SIZE, 1), 255.0)])
    im = Image.fromarray(arr.astype(np.uint8), "RGBA").convert("RGB")
    im.save(TEX_PATH, "PNG")

    g = np.array(im.convert("L"), dtype=float)
    print("   ->", TEX_PATH)
    print("      亮度 min/avg/max = %d / %d / %d  std=%.1f"
          % (g.min(), g.mean(), g.max(), g.std()))

    small = im.resize((160, 160), Image.LANCZOS)
    prev = Image.new("RGB", (SIZE + 200, SIZE), (30, 30, 30))
    prev.paste(im, (0, 0))
    prev.paste(small, (SIZE + 20, 20))
    prev.save(PREVIEW)


if __name__ == "__main__":
    main()
