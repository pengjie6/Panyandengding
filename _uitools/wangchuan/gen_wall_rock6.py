# -*- coding: utf-8 -*-
"""山体岩壁贴图 v6 —— 断续的层理缝。

v5 已经像岩石了，但层理缝是一条贯穿整幅的黑色硬线，像用铅笔画的。
真实层理是时断时续的：有的地方张开成缝，有的地方只有颜色过渡。

v6 改动：
  * 缝的深度用一层低频噪声调制 -> 断续、深浅不一
  * 缝变柔和（更宽的衰减、更浅的落差）
  * 层理厚度不均匀
  * 去掉会产生竖向"折痕"的 ridged 低频肋

运行： python _uitools/wangchuan/gen_wall_rock6.py
"""
import os

import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MAT_DIR = os.path.join(ROOT, "Assets", "_Content", "Models", "Props", "Obstacles")
TEX_PATH = os.path.join(MAT_DIR, "TEX_Cliff_Rock.png")
PREVIEW = os.path.join(ROOT, "_uitools", "wangchuan", "preview_wall_v6.png")

SIZE = 1024


def _smooth(t):
    return t * t * (3.0 - 2.0 * t)


def noise2(size, fx, fy, seed):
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
    a, b = grid[np.ix_(iy0, ix0)], grid[np.ix_(iy0, ix1)]
    c, d = grid[np.ix_(iy1, ix0)], grid[np.ix_(iy1, ix1)]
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


BANDS = [
    ([182, 171, 152], 1.00),
    ([137, 125, 108], 0.92),
    ([170, 158, 138], 1.04),
    ([112, 102,  87], 0.88),
    ([157, 146, 127], 0.98),
    ([ 97,  89,  76], 0.84),
]


def main():
    print("[wall-v6] ...")
    Y, X = np.mgrid[0:SIZE, 0:SIZE] / SIZE
    nb = len(BANDS)

    # ---------------- 层理几何 ----------------
    # 双尺度扭曲：低频决定大轮廓，中频决定边界毛糙
    warp = ((fbm2(SIZE, 2, 4, 304, octaves=4) - 0.5) * 0.070 +
            (fbm2(SIZE, 6, 10, 305, octaves=3) - 0.5) * 0.022)

    # 层厚不均匀：把 y 先做一次单调挤压
    squeeze = 0.55 * (fbm2(SIZE, 1, 2, 306, octaves=2) - 0.5)
    yv = np.mod(Y + warp + squeeze * 0.30, 1.0)

    bf = yv * nb
    bi = np.floor(bf).astype(int) % nb
    bt = bf - np.floor(bf)

    terrace = bt ** 2.6
    dist = np.minimum(bt, 1.0 - bt)

    # 缝：只在一部分位置张开
    open_mask = fbm2(SIZE, 3, 5, 307, octaves=4)
    open_mask = np.clip((open_mask - 0.34) * 2.2, 0, 1)      # 0..1，断续
    seam = np.exp(-dist / 0.013) * open_mask

    # ---------------- 溶蚀凹坑 ----------------
    pit = fbm2(SIZE, 7, 7, 308, octaves=4)
    pit = np.clip((0.52 - pit) * 2.4, 0, 1) ** 1.25
    pit2 = fbm2(SIZE, 17, 17, 309, octaves=3)
    pit2 = np.clip((0.50 - pit2) * 2.6, 0, 1) ** 1.4

    big = fbm2(SIZE, 2, 3, 310, octaves=4) - 0.5
    mid = fbm2(SIZE, 10, 10, 311, octaves=3) - 0.5
    vdetail = (fbm2(SIZE, 6, 2, 312, octaves=3) - 0.5)   # 竖向缓变，不做脊

    H = (big * 1.05 +
         terrace * 1.20 -
         seam * 0.55 -
         pit * 0.90 -
         pit2 * 0.38 +
         vdetail * 0.30 +
         mid * 0.20)

    # ---------------- 光照 ----------------
    gy, gx = np.gradient(H)
    s = 24.0
    nx, ny = -gx * s, gy * s
    nz = np.ones_like(H)
    ln = np.sqrt(nx * nx + ny * ny + nz * nz)
    nx, ny, nz = nx / ln, ny / ln, nz / ln

    L = np.array([-0.48, 0.56, 0.68])
    L /= np.linalg.norm(L)
    lam = np.clip(nx * L[0] + ny * L[1] + nz * L[2], 0, 1)
    sky = np.clip(ny, 0, 1)

    shade = np.clip(0.42 + lam * 0.72 + sky * 0.16, 0, 1.55)
    shade *= (1.0 - seam * 0.30)

    # ---------------- 颜色 ----------------
    rgb = np.zeros((SIZE, SIZE, 3))
    mul = np.ones((SIZE, SIZE))
    for i, (col, m) in enumerate(BANDS):
        sel = bi == i
        rgb[sel] = col
        mul[sel] = m

    drift = fbm2(SIZE, 3, 3, 313, octaves=3) - 0.5
    rgb *= (1.0 + drift[..., None] * 0.15)

    out = rgb * (shade * mul)[..., None]

    # ---------------- 苔藓 ----------------
    moss_src = fbm2(SIZE, 7, 7, 314, octaves=4)
    ledge = np.clip(1.0 - bt / 0.42, 0, 1) ** 1.4
    slope_up = np.clip((ny - 0.22) / 0.40, 0, 1)
    mm = np.clip((moss_src - 0.50) * 3.2, 0, 1) ** 1.15
    mm = np.clip(mm * slope_up * (0.18 + 0.82 * ledge) * 1.7, 0, 1)[..., None]
    mvar = fbm2(SIZE, 14, 14, 315, octaves=3)[..., None]
    moss = (np.array([64, 82, 40]) * (1 - mvar) +
            np.array([114, 136, 66]) * mvar)
    out = out * (1 - mm) + moss * mm * (0.55 + shade[..., None] * 0.45)

    out += ((noise2(SIZE, 280, 280, 316) - 0.5) * 7.0)[..., None]
    out = np.clip(out, 0, 255)

    im = Image.fromarray(
        np.dstack([out, np.full((SIZE, SIZE, 1), 255.0)]).astype(np.uint8),
        "RGBA").convert("RGB")
    im.save(TEX_PATH, "PNG")
    im.save(PREVIEW)

    g = np.array(im.convert("L"), dtype=float)
    print("   lum %d/%d/%d std=%.1f" % (g.min(), g.mean(), g.max(), g.std()))
    im.resize((150, 150), Image.LANCZOS).save(
        os.path.join(ROOT, "_uitools", "wangchuan", "preview_wall_v6_small.png"))


if __name__ == "__main__":
    main()
