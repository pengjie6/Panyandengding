# -*- coding: utf-8 -*-
"""山体岩壁贴图 v7 —— 只有部分层界形成岩檐，且沿横向断续。

v6 的黑线来自"台阶"本身：每一层结束时高度场都陡降一次，五次一样，
所以看到五条贯穿全图的暗线。真实岩壁不是这样的 —— 有的层界张开成
岩檐，有的只是颜色变化，而且同一条岩檐也会时有时无。

v7：
  * 每层界有自己的落差 drop（0 = 不形成岩檐）
  * drop 再乘一层低频掩膜 -> 岩檐沿横向时断时续
  * 层理缝更淡
  * 加强中频凹凸，避免远景糊成一片

运行： python _uitools/wangchuan/gen_wall_rock7.py
"""
import os

import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MAT_DIR = os.path.join(ROOT, "Assets", "_Content", "Models", "Props", "Obstacles")
TEX_PATH = os.path.join(MAT_DIR, "TEX_Cliff_Rock.png")
PREVIEW = os.path.join(ROOT, "_uitools", "wangchuan", "preview_wall_v7.png")

SIZE = 1024
NB = 6
DROPS = [0.00, 0.26, 0.04, 0.32, 0.00, 0.16]      # 每层界落差（0=不成檐）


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


def gblur(a, sigma):
    """float 高斯模糊（可平铺），避免 8bit 量化产生色阶带。"""
    r = int(max(1, round(sigma * 3)))
    x = np.arange(-r, r + 1, dtype=float)
    k = np.exp(-(x ** 2) / (2 * sigma * sigma))
    k /= k.sum()
    out = np.zeros_like(a)
    padded = np.concatenate([a[:, -r:], a, a[:, :r]], axis=1)
    for i, w in enumerate(k):
        out += padded[:, i:i + a.shape[1]] * w
    padded = np.concatenate([out[-r:, :], out, out[:r, :]], axis=0)
    out2 = np.zeros_like(a)
    for i, w in enumerate(k):
        out2 += padded[i:i + a.shape[0], :] * w
    return out2


BANDS = [
    [172, 162, 145],
    [148, 136, 118],
    [176, 165, 146],
    [134, 123, 106],
    [163, 152, 133],
    [128, 117, 100],
]


def main():
    print("[wall-v7] ...")
    Y, X = np.mgrid[0:SIZE, 0:SIZE] / SIZE

    warp = ((fbm2(SIZE, 2, 4, 404, octaves=4) - 0.5) * 0.065 +
            (fbm2(SIZE, 7, 11, 405, octaves=3) - 0.5) * 0.020)
    yv = np.mod(Y + warp, 1.0)

    bf = yv * NB
    bi = np.floor(bf).astype(int) % NB
    bt = bf - np.floor(bf)

    # 每层基座高度（累加）
    base = np.zeros(NB)
    for i in range(1, NB):
        base[i] = base[i - 1] + 1.0 - DROPS[i - 1]

    # 岩檐只在层顶、且沿横向断续
    openmask = np.clip((fbm2(SIZE, 3, 6, 406, octaves=4) - 0.32) * 2.0, 0, 1)
    drop_arr = np.array(DROPS)
    win = np.clip((bt - 0.45) / 0.55, 0, 1) ** 1.2

    H_strata = base[bi] + bt - drop_arr[bi] * win * (0.35 + 0.65 * openmask)

    # ---------------- 溶蚀凹坑 & 起伏 ----------------
    pit = fbm2(SIZE, 7, 7, 407, octaves=4)
    pit = np.clip((0.52 - pit) * 2.5, 0, 1) ** 1.2
    pit2 = fbm2(SIZE, 16, 16, 408, octaves=3)
    pit2 = np.clip((0.50 - pit2) * 2.7, 0, 1) ** 1.35

    big = fbm2(SIZE, 2, 3, 409, octaves=4) - 0.5
    mid = fbm2(SIZE, 11, 11, 410, octaves=3) - 0.5
    vd = fbm2(SIZE, 7, 2, 411, octaves=3) - 0.5

    H = (H_strata * 1.15 +
         big * 0.95 +
         pit * -1.05 +
         pit2 * -0.50 +
         vd * 0.38 +
         mid * 0.26)

    # ---------------- 光照 ----------------
    # 先把高度场轻微模糊一次，抹掉 1px 宽的硬边
    # 注意：必须用 float 卷积，走 8bit 会产生等高线状的色阶
    H = gblur(H, 1.6)

    gy, gx = np.gradient(H)
    s = 26.0
    nx, ny = -gx * s, gy * s
    nz = np.ones_like(H)
    ln = np.sqrt(nx * nx + ny * ny + nz * nz)
    nx, ny, nz = nx / ln, ny / ln, nz / ln

    L = np.array([-0.48, 0.56, 0.68])
    L /= np.linalg.norm(L)
    lam = np.clip(nx * L[0] + ny * L[1] + nz * L[2], 0, 1)
    sky = np.clip(ny, 0, 1)
    shade = np.clip(0.44 + lam * 0.70 + sky * 0.15, 0, 1.55)

    # ---------------- 颜色 ----------------
    rgb = np.zeros((SIZE, SIZE, 3))
    for i in range(NB):
        rgb[bi == i] = BANDS[i]

    drift = fbm2(SIZE, 3, 3, 412, octaves=3) - 0.5
    rgb *= (1.0 + drift[..., None] * 0.16)

    out = rgb * shade[..., None]

    # ---------------- 苔藓：长在岩檐平台上 ----------------
    moss_src = fbm2(SIZE, 7, 7, 413, octaves=4)
    ledge = np.clip(1.0 - bt / 0.38, 0, 1) ** 1.5
    slope_up = np.clip((ny - 0.20) / 0.42, 0, 1)
    mm = np.clip((moss_src - 0.50) * 3.2, 0, 1) ** 1.15
    mm = np.clip(mm * slope_up * (0.15 + 0.85 * ledge) * 1.9, 0, 1)[..., None]
    mvar = fbm2(SIZE, 14, 14, 414, octaves=3)[..., None]
    moss = (np.array([62, 80, 38]) * (1 - mvar) +
            np.array([112, 134, 64]) * mvar)
    out = out * (1 - mm) + moss * mm * (0.55 + shade[..., None] * 0.45)

    # 整体偏暖一点，和游戏里的土黄地面/黄昏天光统一
    out[..., 0] *= 1.035
    out[..., 2] *= 0.945

    out += ((noise2(SIZE, 130, 130, 415) - 0.5) * 7.0)[..., None]
    out = np.clip(out, 0, 255)

    im = Image.fromarray(
        np.dstack([out, np.full((SIZE, SIZE, 1), 255.0)]).astype(np.uint8),
        "RGBA").convert("RGB")
    im.save(TEX_PATH, "PNG", optimize=True)
    im.save(PREVIEW)
    g = np.array(im.convert("L"), dtype=float)
    print("   lum %d/%d/%d std=%.1f" % (g.min(), g.mean(), g.max(), g.std()))
    im.resize((150, 150), Image.LANCZOS).save(
        os.path.join(ROOT, "_uitools", "wangchuan", "preview_wall_v7_small.png"))


if __name__ == "__main__":
    main()
