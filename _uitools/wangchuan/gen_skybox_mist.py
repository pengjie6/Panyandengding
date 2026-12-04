# -*- coding: utf-8 -*-
"""Regenerate SkyBox_Mountains.png so the background stops looking like flat
paper cut-outs.

The old one was 3 solid polygons with hard edges; against the dark scene the
edges read as "crudely cropped" shapes. This version: gradient sky, sun glow,
five ridgelines with atmospheric haze (far layers fade into the sky), soft mist
bands between them, and organic fbm silhouettes instead of straight lines.

Same file name + same 1024x1024 size, procedural => free, no watermark.
Run: python _uitools/wangchuan/gen_skybox_mist.py
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "Assets", "_Content", "2D", "Textures",
                   "SkyBox_Mountains.png")
S = 1024


# ---------------------------------------------------------------------------
def smooth_noise_1d(n, octaves=4, seed=0):
    rng = np.random.default_rng(seed)
    out = np.zeros(n)
    amp, norm = 1.0, 0.0
    for o in range(octaves):
        k = 4 * 2 ** o
        pts = rng.normal(0, 1, k)
        x = np.linspace(0, k, n, endpoint=False)
        i0 = np.floor(x).astype(int) % k
        i1 = (i0 + 1) % k
        t = x - np.floor(x)
        t = t * t * (3 - 2 * t)
        out += (pts[i0] * (1 - t) + pts[i1] * t) * amp
        norm += amp
        amp *= 0.5
    out /= norm
    return out / (np.abs(out).max() + 1e-6)


def ridge_line(n, base_y, amp, seed, roughness=1.0):
    n1 = smooth_noise_1d(n, 5, seed)
    n2 = smooth_noise_1d(n, 3, seed + 99)
    y = base_y - (n1 * amp * roughness + n2 * amp * 0.45)
    return y


def main():
    # --- sky: dusk teal at top -> warm dawn near the horizon ---
    yy = np.linspace(0, 1, S)[:, None]
    top = np.array([26, 74, 80], dtype=float)
    mid = np.array([152, 176, 150], dtype=float)
    low = np.array([250, 214, 152], dtype=float)

    t = np.clip(yy / 0.66, 0, 1)
    sky = top[None, None, :] + (mid - top)[None, None, :] * t[..., None]
    t2 = np.clip((yy - 0.55) / 0.45, 0, 1)
    sky = sky * (1 - t2[..., None]) + low[None, None, :] * t2[..., None]
    img = np.repeat(sky, S, axis=1)

    def to_img(a):
        return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGB")

    im = to_img(img)

    # --- sun: warm gaussian glow added in float, plus a small bright core ---
    arr = np.array(im).astype(float)
    gy, gx = np.mgrid[0:S, 0:S]
    sx, sy = S * 0.62, S * 0.28

    def add_glow(sigma, gain, col):
        g = np.exp(-(((gx - sx) ** 2 + (gy - sy) ** 2) / (2.0 * sigma ** 2)))
        return arr + g[..., None] * np.array(col, dtype=float) * gain

    arr = add_glow(S * 0.34, 0.55, (255, 198, 132))
    arr = add_glow(S * 0.13, 0.55, (255, 226, 178))
    core = np.exp(-(((gx - sx) ** 2 + (gy - sy) ** 2) / (2.0 * (S * 0.030) ** 2)))
    arr = arr + core[..., None] * np.array([255, 244, 214], dtype=float) * 1.0
    im = to_img(arr)

    # --- ridgelines: far -> near, each hazier the further it is ---
    layers = [
        # (base_y, amp, colour, haze, roughness, blur)
        (0.46, 0.15, (176, 206, 190), 0.66, 0.85, 2.0),
        (0.54, 0.17, (132, 176, 164), 0.46, 1.00, 1.4),
        (0.62, 0.19, (86, 142, 134), 0.28, 1.15, 1.0),
        (0.71, 0.20, (44, 100, 96), 0.13, 1.25, 0.6),
        (0.83, 0.20, (20, 66, 62), 0.05, 1.35, 0.0),
    ]

    for idx, (base, amp, col, haze, rough, blur) in enumerate(layers):
        yline = ridge_line(S, base * S, amp * S, 1000 + idx * 7, rough)

        mask = Image.new("L", (S, S), 0)
        md = ImageDraw.Draw(mask)
        poly = [(0, S)] + [(x, float(yline[x])) for x in range(S)] + [(S, S)]
        md.polygon(poly, fill=255)
        if blur:
            mask = mask.filter(ImageFilter.GaussianBlur(blur))

        # atmospheric perspective: blend the layer towards the sky behind it
        layer = Image.new("RGB", (S, S), tuple(int(c) for c in col))
        blended = Image.blend(layer, im, haze)
        im = Image.composite(blended, im, mask)

        # mist band sitting on top of this ridge
        if idx < len(layers) - 1:
            mist = Image.new("L", (S, S), 0)
            mid = ImageDraw.Draw(mist)
            for x in range(0, S, 4):
                cy = float(yline[x])
                mid.ellipse((x - 90, cy - 26, x + 90, cy + 30), fill=22)
            mist = mist.filter(ImageFilter.GaussianBlur(26))
            mlayer = Image.new("RGB", (S, S), (226, 228, 208))
            im = Image.composite(mlayer, im, mist)

    # --- gentle vignette so the HUD reads on top ---
    vig = Image.new("L", (S, S), 0)
    vd = ImageDraw.Draw(vig)
    vd.ellipse((-S * 0.35, -S * 0.45, S * 1.35, S * 1.25), fill=255)
    vig = vig.filter(ImageFilter.GaussianBlur(160))
    dark = Image.new("RGB", (S, S), (14, 38, 38))
    im = Image.composite(im, dark, vig)

    im.save(OUT, "PNG")
    print("[skybox] ->", OUT, im.size)


if __name__ == "__main__":
    main()
