# -*- coding: utf-8 -*-
"""生成场景卡、Logo、启动图（全部本地绘制，无水印）。"""
import os, math, random
import numpy as np
from PIL import Image, ImageFilter, ImageDraw, ImageFont, ImageChops

A = "D:/unitystudy/project/55/Assets/"
ART = "D:/unitystudy/project/55/_uitools/gen/art/"
GEN = "D:/unitystudy/project/55/_uitools/gen/"
FONT_B = "C:/Windows/Fonts/msyhbd.ttc"
FONT_K = "C:/Windows/Fonts/simkai.ttf"

CREAM = (255, 246, 228)
GOLD = (255, 208, 136)
VIOLET = (150, 108, 226)
DEEP = (16, 14, 36)


_CLEAN = None


def _clean_sky():
    global _CLEAN
    if _CLEAN is not None:
        return _CLEAN
    im = Image.open(ART + "skybox.png").convert("RGB")
    w, h = im.size
    x0, y0 = int(w * 0.66), int(h * 0.875)
    bw, bh = w - x0, h - y0
    src = im.crop((max(0, x0 - bw), y0, x0, h)).transpose(Image.FLIP_LEFT_RIGHT)
    src = src.filter(ImageFilter.GaussianBlur(1.5))
    mask = Image.new("L", (bw, bh), 0)
    d = ImageDraw.Draw(mask)
    for i in range(bw):
        d.line([(i, 0), (i, bh)], fill=int(255 * min(1, i / max(1, bw * 0.25))))
    im.paste(src, (x0, y0), mask)
    _CLEAN = im
    return im


def sky(w, h, zoom=1.0, ox=0.0, oy=0.0):
    src = _clean_sky().copy()
    sw, sh = int(src.width * zoom), int(src.height * zoom)
    src = src.resize((sw, sh), Image.LANCZOS)
    x = int((sw - w) * (0.5 + ox))
    y = int((sh - h) * (0.5 + oy))
    x = max(0, min(sw - w, x))
    y = max(0, min(sh - h, y))
    return src.crop((x, y, x + w, y + h))


def vgrad(w, h, top, bottom, gamma=1.0):
    t = (np.mgrid[0:h, 0:w][0] / max(1, h - 1)) ** gamma
    return np.array(top, np.float32)[None, None, :] * (1 - t[..., None]) + \
        np.array(bottom, np.float32)[None, None, :] * t[..., None]


def moon(img, cx, cy, r, color=(255, 240, 208), glow=2.6):
    w, h = img.size
    yy, xx = np.mgrid[0:h, 0:w]
    d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
    arr = np.asarray(img, np.float32)
    halo = np.clip(1 - d / (r * glow), 0, 1) ** 2.2
    arr = arr + (np.array(color, np.float32)[None, None, :] - arr) * (halo * 0.55)[..., None]
    disc = np.clip((r - d) / 1.5, 0, 1)
    arr = arr * (1 - disc[..., None]) + np.array(color, np.float32)[None, None, :] * disc[..., None]
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))


def ridge(img, base, amp, freq, seed, color, blur=1.2):
    w, h = img.size
    rnd = np.random.RandomState(seed)
    xs = np.arange(w)
    y = np.zeros(w, np.float32)
    for k in range(1, 6):
        y += (rnd.uniform(0.4, 1.0) / k) * np.sin(2 * math.pi * (freq * k) * xs / w + rnd.uniform(0, 6.28))
    y = y / np.abs(y).max()
    ys = (base + y * amp).astype(int)
    layer = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(layer)
    for x in range(w):
        d.line([(x, int(ys[x])), (x, h)], fill=255)
    if blur:
        layer = layer.filter(ImageFilter.GaussianBlur(blur))
    out = np.asarray(img, np.float32)
    m = np.asarray(layer, np.float32)[..., None] / 255.0
    return Image.fromarray(np.clip(out * (1 - m) + np.array(color, np.float32)[None, None, :] * m, 0, 255).astype(np.uint8))


def stars(img, n, seed, color=(255, 250, 235), size=1.15):
    w, h = img.size
    rnd = random.Random(seed)
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for _ in range(n):
        x, y = rnd.uniform(0, w), rnd.uniform(0, h * 0.82)
        r = rnd.uniform(0.6, size + 1.2)
        a = rnd.randint(120, 255)
        d.ellipse([x - r, y - r, x + r, y + r], fill=color + (a,))
        if r > 1.4:
            d.line([(x - r * 3, y), (x + r * 3, y)], fill=color + (int(a * 0.35),), width=1)
            d.line([(x, y - r * 3), (x, y + r * 3)], fill=color + (int(a * 0.35),), width=1)
    return Image.alpha_composite(img.convert("RGBA"), layer)


def mist(img, y0, hgt, alpha=90, color=(214, 226, 255), seed=1):
    w, h = img.size
    band = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(band)
    rnd = random.Random(seed)
    for i in range(6):
        yy = y0 + i * hgt / 6 + rnd.uniform(-4, 4)
        d.ellipse([-w * 0.2 + rnd.uniform(-40, 40), yy, w * 1.2, yy + hgt * 0.55],
                  fill=int(alpha * (0.55 + 0.45 * (1 - i / 6))))
    band = band.filter(ImageFilter.GaussianBlur(hgt * 0.35))
    out = img.convert("RGBA")
    lay = Image.new("RGBA", (w, h), color + (255,))
    lay.putalpha(band)
    return Image.alpha_composite(out, lay)


def text_with_glow(img, text, font, center, fill=(255, 246, 228), glow=GOLD, glow_r=16, stroke=0,
                   stroke_fill=(60, 36, 96), spacing=0):
    w, h = img.size
    mask = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(mask)
    bb = d.textbbox((0, 0), text, font=font, spacing=spacing)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    x = center[0] - tw / 2 - bb[0]
    y = center[1] - th / 2 - bb[1]
    d.text((x, y), text, font=font, fill=255, spacing=spacing)
    # 外发光
    g = mask.filter(ImageFilter.GaussianBlur(glow_r))
    g = g.point(lambda v: int(v * 0.85))
    gl = Image.new("RGBA", (w, h), glow + (255,))
    gl.putalpha(g)
    out = Image.alpha_composite(img.convert("RGBA"), gl)
    # 描边
    if stroke:
        st = Image.new("L", (w, h), 0)
        ds = ImageDraw.Draw(st)
        for ox in range(-stroke, stroke + 1):
            for oy in range(-stroke, stroke + 1):
                if ox * ox + oy * oy <= stroke * stroke:
                    ds.text((x + ox, y + oy), text, font=font, fill=255, spacing=spacing)
        sl = Image.new("RGBA", (w, h), stroke_fill + (255,))
        sl.putalpha(st)
        out = Image.alpha_composite(out, sl)
    tl = Image.new("RGBA", (w, h), fill + (255,))
    tl.putalpha(mask)
    return Image.alpha_composite(out, tl), (x, y, tw, th)


def scenic(w, h, seed, moon_pos=(0.74, 0.20), ridge_scale=1.0, tone=1.0, zoom=1.15):
    img = sky(w, h, zoom=zoom, oy=0.08)
    img = img.convert("RGB")
    img = moon(img, w * moon_pos[0], h * moon_pos[1], min(w, h) * 0.075)
    img = stars(img, int(w * h / 5200), seed).convert("RGB")
    # 远山 / 近山
    img = ridge(img, h * (0.62 + 0.02 * ridge_scale), h * 0.045 * ridge_scale, 1.1, seed + 1,
                (44, 36, 82), blur=1.6)
    img = ridge(img, h * (0.74 + 0.02 * ridge_scale), h * 0.055 * ridge_scale, 1.7, seed + 2,
                (30, 26, 62), blur=1.2)
    img = ridge(img, h * (0.86 + 0.01 * ridge_scale), h * 0.04 * ridge_scale, 2.6, seed + 3,
                (18, 16, 40), blur=0.8)
    img = mist(img, h * 0.62, h * 0.16, 70, seed=seed + 4).convert("RGB")
    # 暖色底部氛围
    arr = np.asarray(img.convert("RGB"), np.float32)
    arr = arr * np.array([1.0 * tone, 0.98, 1.03], np.float32)[None, None, :]
    arr = np.clip(arr, 0, 255)
    img = Image.fromarray(arr.astype(np.uint8))
    return img


def emblem(size=512):
    """透明底 Logo 徽记：月牙 + 星河圆盘 + 标题字。"""
    S = size
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cx, cy, R = S / 2, S / 2, S * 0.47
    # 圆盘
    disc = Image.new("L", (S, S), 0)
    ImageDraw.Draw(disc).ellipse([cx - R, cy - R, cx + R, cy + R], fill=255)
    disc = disc.filter(ImageFilter.GaussianBlur(0.8))
    inner = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    bg = sky(S, S, zoom=1.0).convert("RGBA")
    arr = np.asarray(bg.convert("RGB"), np.float32)
    arr *= 0.72
    arr = arr * 0.55 + vgrad(S, S, (30, 24, 62), (12, 11, 30)) * 0.45
    bg = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert("RGBA")
    inner = Image.composite(bg, inner, disc)
    img = Image.alpha_composite(img, inner)
    # 月牙
    m = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    md = ImageDraw.Draw(m)
    mx, my, mr = S * 0.5, S * 0.315, S * 0.115
    md.ellipse([mx - mr, my - mr, mx + mr, my + mr], fill=(255, 240, 205, 255))
    md.ellipse([mx - mr + mr * 0.48, my - mr - mr * 0.18, mx + mr + mr * 0.48, my + mr - mr * 0.18],
               fill=(0, 0, 0, 0))
    halo = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    hd = ImageDraw.Draw(halo)
    hd.ellipse([mx - mr * 2.4, my - mr * 2.4, mx + mr * 2.4, my + mr * 2.4], fill=(255, 226, 170, 55))
    halo = halo.filter(ImageFilter.GaussianBlur(S * 0.03))
    img = Image.alpha_composite(img, halo)
    img = Image.alpha_composite(img, m)
    # 风带
    for i, (yy, amp) in enumerate(((0.44, 0.035), (0.50, 0.055))):
        path = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        pd = ImageDraw.Draw(path)
        pts = []
        for x in range(int(S * 0.12), int(S * 0.9), 3):
            t = (x - S * 0.12) / (S * 0.78)
            y = S * yy + math.sin(t * 2.4 + i) * S * amp
            pts.append((x, y))
        pd.line(pts, fill=(255, 246, 228, 120), width=max(2, int(S * 0.006)), joint="curve")
        path = path.filter(ImageFilter.GaussianBlur(S * 0.004))
        img = Image.alpha_composite(img, path)
    # 星点
    img = stars(img, 90, 77)
    # 金环
    ring = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    rd = ImageDraw.Draw(ring)
    rw = max(3, int(S * 0.012))
    rd.ellipse([cx - R, cy - R, cx + R, cy + R], outline=(255, 214, 150, 235), width=rw)
    rd.ellipse([cx - R + rw * 2, cy - R + rw * 2, cx + R - rw * 2, cy + R - rw * 2],
               outline=(255, 246, 228, 60), width=1)
    img = Image.alpha_composite(img, ring)
    # 标题
    f = ImageFont.truetype(FONT_B, int(S * 0.105))
    img, _ = text_with_glow(img, "晚风轻揽星河", f, (cx, S * 0.655), fill=CREAM, glow=GOLD,
                            glow_r=int(S * 0.03), stroke=0)
    f2 = ImageFont.truetype(FONT_B, int(S * 0.045))
    img, _ = text_with_glow(img, "踏星而上", f2, (cx, S * 0.755), fill=(226, 238, 255), glow=VIOLET,
                            glow_r=int(S * 0.016))
    return img


def store_icon(size=600, seed=5):
    img = scenic(size, size, seed, moon_pos=(0.72, 0.24), zoom=1.2).convert("RGBA")
    # 顶部压暗，保证文字可读
    over = Image.new("RGBA", (size, size), (10, 8, 24, 0))
    mask = Image.new("L", (size, size), 0)
    d = ImageDraw.Draw(mask)
    for y in range(size):
        v = int(150 * max(0.0, 1 - y / (size * 0.55)) ** 1.4)
        d.line([(0, y), (size, y)], fill=v)
    over.putalpha(mask)
    img = Image.alpha_composite(img, over)
    f = ImageFont.truetype(FONT_B, int(size * 0.155))
    img, _ = text_with_glow(img, "晚风轻揽星河", f, (size / 2, size * 0.22), fill=CREAM, glow=GOLD,
                            glow_r=int(size * 0.045), stroke=4, stroke_fill=(44, 24, 78))
    f2 = ImageFont.truetype(FONT_B, int(size * 0.055))
    img, _ = text_with_glow(img, "星河之上 · 慢慢攀", f2, (size / 2, size * 0.325), fill=(236, 242, 255),
                            glow=VIOLET, glow_r=int(size * 0.016))
    return img


def splash(size=600, seed=11):
    img = scenic(size, size, seed, moon_pos=(0.77, 0.36), ridge_scale=1.25, zoom=1.35).convert("RGBA")
    # 漂浮星灯
    rnd = random.Random(seed + 5)
    glow = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    for _ in range(14):
        x = rnd.uniform(size * 0.08, size * 0.92)
        y = rnd.uniform(size * 0.42, size * 0.92)
        r = rnd.uniform(size * 0.004, size * 0.011)
        gd.ellipse([x - r * 3, y - r * 3, x + r * 3, y + r * 3], fill=(255, 226, 170, 40))
        gd.ellipse([x - r, y - r, x + r, y + r], fill=(255, 242, 210, 220))
    glow = glow.filter(ImageFilter.GaussianBlur(size * 0.006))
    img = Image.alpha_composite(img, glow)
    img = stars(img, 60, seed + 3)
    f = ImageFont.truetype(FONT_B, int(size * 0.132))
    img, _ = text_with_glow(img, "晚风轻揽星河", f, (size / 2, size * 0.13), fill=CREAM, glow=GOLD,
                            glow_r=int(size * 0.04), stroke=4, stroke_fill=(38, 22, 70))
    f2 = ImageFont.truetype(FONT_B, int(size * 0.052))
    img, _ = text_with_glow(img, "一步一星光", f2, (size / 2, size * 0.225), fill=(238, 244, 255),
                            glow=VIOLET, glow_r=int(size * 0.014))
    return img


def splash_ai(size=600):
    """用 AI 夜景做启动图底，重新排版标题。"""
    art = ART + "splash_bg.png"
    src = Image.open(art).convert("RGB")
    # 去水印
    w, h = src.size
    x0, y0 = int(w * 0.66), int(h * 0.875)
    bw, bh = w - x0, h - y0
    patch = src.crop((max(0, x0 - bw), y0, x0, h)).transpose(Image.FLIP_LEFT_RIGHT)
    patch = patch.filter(ImageFilter.GaussianBlur(1.5))
    mask = Image.new("L", (bw, bh), 0)
    d = ImageDraw.Draw(mask)
    for i in range(bw):
        d.line([(i, 0), (i, bh)], fill=int(255 * min(1, i / max(1, bw * 0.25))))
    src.paste(patch, (x0, y0), mask)
    img = src.resize((size, size), Image.LANCZOS).convert("RGBA")
    # 顶部压暗
    over = Image.new("RGBA", (size, size), (10, 8, 24, 0))
    m2 = Image.new("L", (size, size), 0)
    d2 = ImageDraw.Draw(m2)
    for y in range(size):
        d2.line([(0, y), (size, y)], fill=int(140 * max(0.0, 1 - y / (size * 0.5)) ** 1.3))
    over.putalpha(m2)
    img = Image.alpha_composite(img, over)
    f = ImageFont.truetype(FONT_B, int(size * 0.125))
    img, _ = text_with_glow(img, "晚风轻揽星河", f, (size / 2, size * 0.105), fill=CREAM, glow=GOLD,
                            glow_r=int(size * 0.038), stroke=4, stroke_fill=(36, 20, 66))
    f2 = ImageFont.truetype(FONT_B, int(size * 0.048))
    img, _ = text_with_glow(img, "一步一星光", f2, (size / 2, size * 0.232), fill=(234, 240, 255),
                            glow=VIOLET, glow_r=int(size * 0.014))
    return img


def main():
    # 1) 生物群系卡片
    variants = [(3, (0.74, 0.20), 1.0, 1.0), (5, (0.24, 0.24), 1.15, 1.04),
                (7, (0.62, 0.16), 1.3, 1.08), (9, (0.36, 0.30), 0.9, 0.96)]
    names = ["SkyBox_Mountains", "SkyBox_City", "SkyBox_Egypt", "SkyBox_Tropical"]
    for (seed, mp, rs, tone), nm in zip(variants, names):
        img = scenic(1024, 1024, seed, moon_pos=mp, ridge_scale=rs, tone=tone)
        img.save(A + "_Content/2D/Textures/%s.png" % nm)
        print("card", nm)

    # 2) Logo 徽记（透明，透明底用于游戏内展示）
    e = emblem(512)
    e.save(GEN + "wq_logo.png")
    os.makedirs(A + "Resources/UI", exist_ok=True)
    e.save(A + "Resources/UI/wq_logo.png")
    print("emblem ok")

    # 3) 商店/启动图
    store_icon(600).convert("RGBA").save(A + "AdSDK/Resources/logo.png")
    if os.path.exists(ART + "splash_bg.png"):
        splash_ai(600).convert("RGBA").save(A + "AdSDK/Resources/雪落无声闯关600.png")
    else:
        splash(600).convert("RGBA").save(A + "AdSDK/Resources/雪落无声闯关600.png")
    print("store/splash ok")


main()
