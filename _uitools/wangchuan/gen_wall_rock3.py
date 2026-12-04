# -*- coding: utf-8 -*-
"""山体岩壁贴图 v3 —— 高度场 + 光照烘焙。

前两版失败原因：
  v1 色差 ±5%，等于没有；
  v2 用"画线"的方式加裂隙，出来是一条条手绘波浪线，像背景幕布。

v3 换思路：先造一个真正的高度场（Voronoi 节理 + 岩层阶地 + 分形起伏），
再用方向光把高度场烘成明暗，最后按坡度和高度长苔藓。
这样出来的凹凸是"算出来的"，不是"画上去的"，放大缩小都不会像涂鸦。

全程程序化 => 免费、无水印。

运行： python _uitools/wangchuan/gen_wall_rock3.py
"""
import os

import numpy as np
from PIL import Image, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MAT_DIR = os.path.join(ROOT, "Assets", "_Content", "Models", "Props", "Obstacles")
TEX_PATH = os.path.join(MAT_DIR, "TEX_Cliff_Rock.png")
PREVIEW = os.path.join(ROOT, "_uitools", "wangchuan", "preview_wall_v3.png")

SIZE = 1024


# --------------------------------------------------------------------------
# 可平铺噪声
# --------------------------------------------------------------------------
def _smooth(t):
    return t * t * (3.0 - 2.0 * t)


def value_noise(size, freq, seed):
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
    TX, TY = tx[None, :], tx[:, None]
    return ((a * (1 - TX) + b * TX) * (1 - TY) +
            (c * (1 - TX) + d * TX) * TY)


def fbm(size, seed, base=4, octaves=6, gain=0.5):
    out = np.zeros((size, size))
    amp, norm = 1.0, 0.0
    for i in range(octaves):
        out += value_noise(size, base * 2 ** i, seed + i * 17) * amp
        norm += amp
        amp *= gain
    return out / norm


def voronoi(size, cells, seed, wx, wy):
    """可平铺 Voronoi，返回 (f1, f2, cell_id)。"""
    rng = np.random.default_rng(seed)
    step = 1.0 / cells
    pts = []
    cid = 0
    for gy in range(cells):
        for gx in range(cells):
            pts.append(((gx + 0.08 + rng.random() * 0.84) * step,
                        (gy + 0.08 + rng.random() * 0.84) * step, cid))
            cid += 1

    f1 = np.full((size, size), 9.0)
    f2 = np.full((size, size), 9.0)
    ids = np.zeros((size, size), dtype=np.int32)
    for sx, sy, c in pts:
        dx = np.abs(wx - sx)
        dx = np.minimum(dx, 1.0 - dx)
        dy = np.abs(wy - sy)
        dy = np.minimum(dy, 1.0 - dy)
        d = dx * dx + dy * dy
        m = d < f1
        f2 = np.where(m, f1, np.minimum(f2, d))
        f1 = np.where(m, d, f1)
        ids = np.where(m, c, ids)
    return np.sqrt(f1), np.sqrt(f2), ids


def blur(a, r):
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "L")
    return np.array(im.filter(ImageFilter.GaussianBlur(r)), dtype=float)


def norm01(a):
    a = a - a.min()
    return a / max(a.max(), 1e-9)


# --------------------------------------------------------------------------
# 岩层配色（sRGB）
# --------------------------------------------------------------------------
BAND_COLORS = np.array([
    [176, 160, 134],
    [134, 117,  95],
    [166, 149, 122],
    [110,  96,  79],
    [152, 134, 110],
    [ 96,  84,  70],
], dtype=float)

N_BANDS = len(BAND_COLORS)


def main():
    print("[wall-v3] 高度场 + 光照烘焙 ...")
    xs = (np.arange(SIZE) + 0.5) / SIZE
    X = np.tile(xs[None, :], (SIZE, 1))
    Y = np.tile(xs[:, None], (1, SIZE))

    # ---- 域扭曲，让所有结构不那么规整 --------------------------------
    wx = np.mod(X + (fbm(SIZE, 11, base=3, octaves=4) - 0.5) * 0.055, 1.0)
    wy = np.mod(Y + (fbm(SIZE, 12, base=3, octaves=4) - 0.5) * 0.035, 1.0)

    # ---- 节理网络（地质裂缝） ---------------------------------------
    f1, f2, cid = voronoi(SIZE, 11, 7, wx, wy)
    crack_w = 0.010
    frac_gap = f2 - f1                                   # 0 在缝上
    crevice = np.exp(-np.clip(frac_gap, 0, 1) / crack_w)  # 1 在缝里
    # 缝的深浅随机化，避免每条都一样
    rng = np.random.default_rng(3)
    depth_map = rng.random(11 * 11)[cid]
    crevice = crevice * (0.55 + 0.45 * depth_map)

    # 岩块本体的高度（每块高低不同）
    block_h = (rng.random(11 * 11)[cid] - 0.5)

    # ---- 岩层阶地：每层往上顶起，层界处陡降 ---------------------------
    strata_warp = (fbm(SIZE, 21, base=2, octaves=4) - 0.5)
    yv = np.mod(Y + strata_warp * 0.075, 1.0)
    band_f = yv * N_BANDS
    band_i = np.floor(band_f).astype(int) % N_BANDS
    band_t = band_f - np.floor(band_f)

    # 层内缓慢抬升，到层界突然掉下去 => 形成横向的台阶/岩檐
    terrace = band_t ** 2.2

    # ---- 组合高度场 --------------------------------------------------
    h_big = fbm(SIZE, 31, base=4, octaves=5) - 0.5
    h_mid = fbm(SIZE, 32, base=12, octaves=4) - 0.5
    h_fine = fbm(SIZE, 33, base=40, octaves=3) - 0.5

    H = (h_big * 1.00 +
         h_mid * 0.34 +
         h_fine * 0.10 +
         block_h * 0.45 +
         terrace * 1.35 -
         crevice * 0.95)

    # ---- 由高度场算法线 -------------------------------------------------
    gy, gx = np.gradient(H)
    strength = 42.0                      # 越大越"平"
    nx = -gx * strength
    ny = gy * strength                   # 图像 y 向下 => 世界"上"是 -y
    nz = np.ones_like(H)
    ln = np.sqrt(nx * nx + ny * ny + nz * nz)
    nx, ny, nz = nx / ln, ny / ln, nz / ln

    # 方向光：左上前方
    L = np.array([-0.52, 0.60, 0.61])
    L = L / np.linalg.norm(L)
    lam = np.clip(nx * L[0] + ny * L[1] + nz * L[2], 0, 1)

    # 天光（法线朝上 = 更亮），模拟天空漫射
    sky = np.clip(ny, 0, 1)

    shade = 0.30 + lam * 0.86 + sky * 0.22
    shade = np.clip(shade, 0, 1.65)

    # 缝隙 AO
    ao = 1.0 - np.clip(crevice, 0, 1) * 0.55
    shade = shade * ao

    print("   高度场/法线 ok，光照 range %.2f-%.2f" % (shade.min(), shade.max()))

    # ---- 基础颜色：按岩层取色，再叠色漂移 ------------------------------
    rgb = np.zeros((SIZE, SIZE, 3))
    for i in range(N_BANDS):
        rgb[band_i == i] = BAND_COLORS[i]

    drift = (fbm(SIZE, 41, base=2, octaves=3) - 0.5)
    rgb *= (1.0 + drift[..., None] * 0.14)

    # 高处略暖、低处略冷（空气透视的微缩版）
    warm = np.clip((Y - 0.45), -0.5, 0.5)
    rgb[..., 0] *= (1.0 + warm * 0.10)
    rgb[..., 2] *= (1.0 - warm * 0.07)

    # ---- 上色 --------------------------------------------------------
    out = rgb * shade[..., None]

    # ---- 苔藓：坡度朝上 + 在层顶平台 + 噪声掩膜 ----------------------
    moss_src = fbm(SIZE, 51, base=5, octaves=4)
    ledge = np.clip(1.0 - band_t / 0.55, 0, 1) ** 1.4          # 层顶为主
    slope_up = np.clip((ny - 0.30) / 0.45, 0, 1)               # 朝上才长
    moss_mask = np.clip((moss_src - 0.50) * 3.0, 0, 1) ** 1.2
    moss_mask = moss_mask * slope_up * (0.25 + 0.75 * ledge)
    moss_mask = np.clip(moss_mask * 1.7, 0, 1)[..., None]

    mvar = fbm(SIZE, 52, base=14, octaves=3)[..., None]
    moss = (np.array([70, 88, 44]) * (1 - mvar) +
            np.array([124, 146, 74]) * mvar)
    out = out * (1 - moss_mask) + moss * moss_mask * (0.55 + shade[..., None] * 0.45)

    # ---- 细颗粒 ------------------------------------------------------
    grit = (value_noise(SIZE, 256, 61) - 0.5) * 9.0
    out += grit[..., None]

    out = np.clip(out, 0, 255)
    arr = np.dstack([out, np.full((SIZE, SIZE, 1), 255.0)])
    im = Image.fromarray(arr.astype(np.uint8), "RGBA").convert("RGB")
    im.save(TEX_PATH, "PNG")

    g = np.array(im.convert("L"), dtype=float)
    print("   ->", TEX_PATH)
    print("      亮度 min/avg/max = %d / %d / %d  std=%.1f"
          % (g.min(), g.mean(), g.max(), g.std()))

    # 预览：原尺寸 + 缩到 128px 看远景
    small = im.resize((160, 160), Image.LANCZOS)
    prev = Image.new("RGB", (SIZE + 200, SIZE), (30, 30, 30))
    prev.paste(im, (0, 0))
    prev.paste(small, (SIZE + 20, 20))
    prev.save(PREVIEW)


if __name__ == "__main__":
    main()
