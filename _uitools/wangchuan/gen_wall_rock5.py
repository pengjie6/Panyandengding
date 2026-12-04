# -*- coding: utf-8 -*-
"""山体岩壁贴图 v5 —— 层理台阶 + 溶蚀凹坑（不再"画线"）。

前几版共同毛病：结构是"画"上去的（波浪线 / 鹅卵石格 / 木纹条），一眼假。
v5 只做两件事：造高度场，然后打光。所有明暗都来自凹凸本身。

高度场 = 层理台阶（横向，强） + 溶蚀凹坑（不规则，中） + 大起伏 + 竖向缓肋
颜色   = 按层理分带取暖灰岩色，苔藓只长在朝上的平台面上

运行： python _uitools/wangchuan/gen_wall_rock5.py
"""
import os

import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MAT_DIR = os.path.join(ROOT, "Assets", "_Content", "Models", "Props", "Obstacles")
TEX_PATH = os.path.join(MAT_DIR, "TEX_Cliff_Rock.png")
PREVIEW_DIR = os.path.join(ROOT, "_uitools", "wangchuan")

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


def fbm2(size, fx, fy, seed, octaves=5, gain=0.5, ridge=False):
    out = np.zeros((size, size))
    amp, norm = 1.0, 0.0
    for i in range(octaves):
        n = noise2(size, max(1, fx * 2 ** i), max(1, fy * 2 ** i), seed + i * 19)
        if ridge:
            n = (1.0 - np.abs(n - 0.5) * 2.0) ** 2.0
        out += n * amp
        norm += amp
        amp *= gain
    return out / norm


def norm01(a):
    a = a - a.min()
    return a / max(a.max(), 1e-9)


BANDS = [
    ([181, 170, 150], 1.00),
    ([139, 126, 107], 0.90),
    ([169, 157, 136], 1.05),
    ([114, 103,  87], 0.86),
    ([158, 147, 126], 0.98),
    ([ 99,  90,  77], 0.82),
]


def build(variant=1):
    Y, X = np.mgrid[0:SIZE, 0:SIZE] / SIZE

    # ---------- 层理 ----------
    warp = fbm2(SIZE, 2, 5, 204, octaves=4) - 0.5
    yv = np.mod(Y + warp * (0.05 if variant == 1 else 0.085), 1.0)
    nb = len(BANDS)
    bf = yv * nb
    bi = np.floor(bf).astype(int) % nb
    bt = bf - np.floor(bf)

    terrace = bt ** (2.4 if variant == 1 else 3.0)
    dist = np.minimum(bt, 1.0 - bt)
    seam = np.exp(-dist / (0.0075 if variant == 1 else 0.010))

    # ---------- 溶蚀凹坑（不规则、多尺度） ----------
    pit = fbm2(SIZE, 7, 7, 205, octaves=4)
    pit = np.clip((0.52 - pit) * 2.4, 0, 1) ** 1.3
    pit2 = fbm2(SIZE, 18, 18, 206, octaves=3)
    pit2 = np.clip((0.50 - pit2) * 2.6, 0, 1) ** 1.4

    # ---------- 竖向缓肋 ----------
    rib = fbm2(SIZE, 4, 1, 207, octaves=3, ridge=True)

    big = fbm2(SIZE, 2, 3, 208, octaves=4) - 0.5
    mid = fbm2(SIZE, 10, 10, 209, octaves=3) - 0.5

    H = (big * 1.10 +
         terrace * 1.30 -
         seam * (0.85 if variant == 1 else 0.60) -
         pit * 0.95 -
         pit2 * 0.40 +
         rib * 0.42 +
         mid * 0.22)

    # ---------- 法线 & 光照 ----------
    gy, gx = np.gradient(H)
    s = 26.0 if variant == 1 else 20.0
    nx, ny = -gx * s, gy * s
    nz = np.ones_like(H)
    ln = np.sqrt(nx * nx + ny * ny + nz * nz)
    nx, ny, nz = nx / ln, ny / ln, nz / ln

    L = np.array([-0.50, 0.55, 0.67])
    L /= np.linalg.norm(L)
    lam = np.clip(nx * L[0] + ny * L[1] + nz * L[2], 0, 1)
    sky = np.clip(ny, 0, 1)

    shade = np.clip(0.36 + lam * 0.78 + sky * 0.18, 0, 1.55)
    shade *= (1.0 - seam * 0.22)

    # ---------- 颜色 ----------
    rgb = np.zeros((SIZE, SIZE, 3))
    bandmul = np.ones((SIZE, SIZE))
    for i, (col, mul) in enumerate(BANDS):
        m = bi == i
        rgb[m] = col
        bandmul[m] = mul

    drift = fbm2(SIZE, 3, 3, 210, octaves=3) - 0.5
    rgb *= (1.0 + drift[..., None] * 0.15)

    out = rgb * (shade * bandmul)[..., None]

    # ---------- 苔藓 ----------
    moss_src = fbm2(SIZE, 7, 7, 211, octaves=4)
    ledge = np.clip(1.0 - bt / 0.45, 0, 1) ** 1.4
    slope_up = np.clip((ny - 0.25) / 0.40, 0, 1)
    mm = np.clip((moss_src - 0.50) * 3.2, 0, 1) ** 1.15
    mm = np.clip(mm * slope_up * (0.20 + 0.80 * ledge) * 1.7, 0, 1)[..., None]
    mvar = fbm2(SIZE, 14, 14, 212, octaves=3)[..., None]
    moss = (np.array([66, 84, 40]) * (1 - mvar) +
            np.array([116, 138, 68]) * mvar)
    out = out * (1 - mm) + moss * mm * (0.55 + shade[..., None] * 0.45)

    out += ((noise2(SIZE, 280, 280, 213) - 0.5) * 7.0)[..., None]
    return np.clip(out, 0, 255)


def main():
    for v in (1, 2):
        print("[wall-v5] variant", v, "...")
        out = build(v)
        im = Image.fromarray(
            np.dstack([out, np.full((SIZE, SIZE, 1), 255.0)]).astype(np.uint8),
            "RGBA").convert("RGB")
        im.save(os.path.join(PREVIEW_DIR, "preview_wall_v5_%d.png" % v))
        g = np.array(im.convert("L"), dtype=float)
        print("   lum %d/%d/%d std=%.1f" % (g.min(), g.mean(), g.max(), g.std()))
        small = im.resize((150, 150), Image.LANCZOS)
        small.save(os.path.join(PREVIEW_DIR, "preview_wall_v5_%d_small.png" % v))

    # v1 作为正式版
    out = build(1)
    im = Image.fromarray(
        np.dstack([out, np.full((SIZE, SIZE, 1), 255.0)]).astype(np.uint8),
        "RGBA").convert("RGB")
    im.save(TEX_PATH, "PNG")
    print("   ->", TEX_PATH)


if __name__ == "__main__":
    main()
