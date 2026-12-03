# -*- coding: utf-8 -*-
"""重做：更融入环境的 Logo（无实心圆盘/无硬金环）+ 高清侧边栏与广告按钮。"""
import os, math, random
import numpy as np
from PIL import Image, ImageFilter, ImageDraw, ImageFont

A = "D:/unitystudy/project/55/Assets/"
ART = "D:/unitystudy/project/55/_uitools/gen/art/"
GEN = "D:/unitystudy/project/55/_uitools/gen/"
FONT_B = "C:/Windows/Fonts/msyhbd.ttc"

CREAM = (255, 246, 228)
GOLD = (255, 208, 136)
VIOLET = (150, 108, 226)

_SKY = None


def sky_gray():
    """夜空亮度图，用来给底板加星云纹理（与其它 UI 同一套材质感）。"""
    global _SKY
    if _SKY is None:
        p = ART + "skybox.png"
        _SKY = Image.open(p).convert("L") if os.path.exists(p) else Image.new("L", (256, 256), 128)
    return _SKY


def nebula(w, h, lo=0.86, hi=1.12):
    a = sky_gray().resize((w, h), Image.BICUBIC)
    v = np.asarray(a, np.float32) / 255.0
    v = (v - v.min()) / max(1e-5, v.max() - v.min())
    return lo + (hi - lo) * v ** 0.85


def spaced_text(img, text, font, center, fill, glow=None, glow_r=0, spacing=0,
                stroke=0, stroke_fill=(28, 18, 52)):
    """带字间距的文字（外发光 + 描边）。"""
    W, H = img.size
    mask = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(mask)
    widths = [d.textlength(c, font=font) for c in text]
    total = sum(widths) + spacing * (len(text) - 1)
    x = center[0] - total / 2.0
    for c, w in zip(text, widths):
        d.text((x, center[1]), c, font=font, fill=255, anchor="lm")
        x += w + spacing

    out = img
    if glow is not None and glow_r > 0:
        g = mask.filter(ImageFilter.GaussianBlur(glow_r)).point(lambda v: int(v * 0.9))
        gl = Image.new("RGBA", (W, H), tuple(glow) + (255,))
        gl.putalpha(g)
        out = Image.alpha_composite(out, gl)
    if stroke > 0:
        st = Image.new("L", (W, H), 0)
        ds = ImageDraw.Draw(st)
        x = center[0] - total / 2.0
        for c, w in zip(text, widths):
            for ox in range(-stroke, stroke + 1):
                for oy in range(-stroke, stroke + 1):
                    if ox * ox + oy * oy <= stroke * stroke:
                        ds.text((x + ox, center[1] + oy), c, font=font, fill=255, anchor="lm")
            x += w + spacing
        sl = Image.new("RGBA", (W, H), tuple(stroke_fill) + (255,))
        sl.putalpha(st)
        out = Image.alpha_composite(out, sl)
    tl = Image.new("RGBA", (W, H), tuple(fill) + (255,))
    tl.putalpha(mask)
    return Image.alpha_composite(out, tl)


def soft_blob(img, cx, cy, rx, ry, color, alpha, blur, power=1.5):
    W, H = img.size
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    t = ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2
    a = np.clip(1 - t, 0, 1) ** power * alpha
    ai = Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(blur))
    layer = Image.new("RGBA", (W, H), tuple(color) + (0,))
    layer.putalpha(ai)
    return Image.alpha_composite(img, layer)


def orbit_arc(img, R, start, end, width, color, peak=0.55, power=0.9):
    """带两端淡出的细弧线（像光轨，不是封闭圆环）。"""
    W, H = img.size
    cx = cy = W / 2.0
    m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m).arc([cx - R, cy - R, cx + R, cy + R], start, end, fill=255, width=width)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    ang = np.degrees(np.arctan2(yy - cy, xx - cx))          # -180..180
    s, e = start % 360, end % 360
    if e <= s:
        e += 360
    a360 = ang % 360
    t = (a360 - s) / max(1e-5, (e - s))
    t = np.where(t < 0, t + 360.0 / max(1e-5, (e - s)), t)
    t = np.clip(t, 0, 1)
    ramp = np.abs(np.sin(np.pi * t)) ** power
    arr = np.asarray(m, np.float32) / 255.0 * ramp * peak
    ai = Image.fromarray(np.clip(arr * 255, 0, 255).astype(np.uint8)).filter(
        ImageFilter.GaussianBlur(max(1, width * 0.35)))
    layer = Image.new("RGBA", (W, H), tuple(color) + (0,))
    layer.putalpha(ai)
    return Image.alpha_composite(img, layer)


def sparkles(img, n, seed, area=0.55):
    W, H = img.size
    rnd = random.Random(seed)
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for _ in range(n):
        x = rnd.uniform(W * 0.06, W * 0.94)
        y = rnd.uniform(H * 0.08, H * area)
        r = rnd.uniform(0.8, 2.6) * (W / 1024.0)
        a = rnd.randint(110, 235)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 250, 236, a))
        if r > 1.6 * (W / 1024.0):
            arm = r * 4.2
            d.line([(x - arm, y), (x + arm, y)], fill=(255, 246, 226, int(a * 0.30)), width=1)
            d.line([(x, y - arm), (x, y + arm)], fill=(255, 246, 226, int(a * 0.30)), width=1)
    return Image.alpha_composite(img, layer)


def emblem(size=1024):
    """融合式 Logo：没有实心圆盘、没有闭合金环，靠光晕与文字直接落在夜空里。"""
    S = size
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))

    # 1) 极柔暗晕，只为压住背景保证字能看清，看不出形状
    img = soft_blob(img, S * 0.5, S * 0.665, S * 0.46, S * 0.245,
                    (10, 9, 26), 0.38, S * 0.072, power=1.20)
    img = soft_blob(img, S * 0.5, S * 0.30, S * 0.30, S * 0.28,
                    (12, 12, 34), 0.30, S * 0.075, power=1.6)

    # 2) 月亮外的大范围冷光
    img = soft_blob(img, S * 0.5, S * 0.295, S * 0.30, S * 0.30,
                    (168, 196, 255), 0.30, S * 0.085, power=2.0)
    img = soft_blob(img, S * 0.5, S * 0.295, S * 0.135, S * 0.135,
                    (255, 232, 186), 0.42, S * 0.030, power=2.0)

    # 3) 月牙
    mr = S * 0.108
    mx, my = S * 0.5, S * 0.295
    moon_l = Image.new("L", (S, S), 0)
    md = ImageDraw.Draw(moon_l)
    md.ellipse([mx - mr, my - mr, mx + mr, my + mr], fill=255)
    md.ellipse([mx - mr + mr * 0.46, my - mr - mr * 0.20,
                mx + mr + mr * 0.46, my + mr - mr * 0.20], fill=0)
    moon_l = moon_l.filter(ImageFilter.GaussianBlur(S * 0.0016))
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)
    grad = np.clip((yy - (my - mr)) / (2 * mr), 0, 1)
    top = np.array([255, 251, 238], np.float32)
    bot = np.array([246, 226, 186], np.float32)
    mcol = top[None, None, :] * (1 - grad[..., None]) + bot[None, None, :] * grad[..., None]
    mo = np.dstack([mcol, np.asarray(moon_l, np.float32)]).astype(np.uint8)
    img = Image.alpha_composite(img, Image.fromarray(mo, "RGBA"))

    # 4) 两道淡光轨（不闭合，像环绕的星轨）
    img = orbit_arc(img, S * 0.395, 196, 344, max(2, int(S * 0.0045)), (255, 214, 150), peak=0.55)
    img = orbit_arc(img, S * 0.435, 18, 132, max(2, int(S * 0.0035)), (206, 196, 255), peak=0.35)

    # 5) 风带
    for i, (yy0, amp, al) in enumerate(((0.455, 0.030, 78), (0.500, 0.045, 52))):
        path = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        pd = ImageDraw.Draw(path)
        pts = []
        for x in range(int(S * 0.14), int(S * 0.87), 2):
            t = (x - S * 0.14) / (S * 0.73)
            y = S * yy0 + math.sin(t * 2.6 + i * 1.3) * S * amp
            pts.append((x, y))
        pd.line(pts, fill=(255, 246, 230, al), width=max(2, int(S * 0.0042)), joint="curve")
        img = Image.alpha_composite(img, path.filter(ImageFilter.GaussianBlur(S * 0.0035)))

    img = sparkles(img, 70, 77, area=0.52)

    # 6) 标题
    f1 = ImageFont.truetype(FONT_B, int(S * 0.106))
    img = spaced_text(img, "晚风轻揽星河", f1, (S * 0.5, S * 0.635), CREAM,
                      glow=GOLD, glow_r=int(S * 0.030), spacing=int(S * 0.006),
                      stroke=max(1, int(S * 0.0045)), stroke_fill=(26, 16, 48))
    f2 = ImageFont.truetype(FONT_B, int(S * 0.040))
    img = spaced_text(img, "星河之上 · 慢慢攀", f2, (S * 0.5, S * 0.742), (208, 220, 255),
                      glow=VIOLET, glow_r=int(S * 0.014), spacing=int(S * 0.010))
    return img


# ---------------------------------------------------------------- 按钮
def _ss(size, factor=3):
    return (int(size[0] * factor), int(size[1] * factor)), factor


def draw_menu_circle(target=384):
    """侧边栏三条杠圆钮：目标尺寸 200x200 显示，出 384 高清。"""
    (W, H), k = _ss((target, target), 3)
    S = W
    bg = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    # 圆形底
    mask = Image.new("L", (S, S), 0)
    ImageDraw.Draw(mask).ellipse([0, 0, S - 1, S - 1], fill=255)
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)
    g = np.clip((yy / S) * 0.75 + (xx / S) * 0.25, 0, 1)
    top = np.array([78, 62, 136], np.float32)
    bot = np.array([26, 22, 58], np.float32)
    col = top[None, None, :] * (1 - g[..., None]) + bot[None, None, :] * g[..., None]
    col *= nebula(S, S, 0.90, 1.10)[..., None]
    # 左上高光
    hl = np.clip(1 - (np.sqrt((xx - S * 0.33) ** 2 + (yy - S * 0.28) ** 2) / (S * 0.62)), 0, 1) ** 2.0
    col = np.clip(col + hl[..., None] * 34, 0, 255)
    arr = np.dstack([col, np.asarray(mask, np.float32)]).astype(np.uint8)
    bg = Image.fromarray(arr, "RGBA")

    # 外金环 + 内高光细线
    ring = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    rd = ImageDraw.Draw(ring)
    rw = max(3, int(S * 0.026))
    rd.ellipse([rw * 0.5, rw * 0.5, S - rw * 0.5, S - rw * 0.5], outline=(255, 210, 146, 245), width=rw)
    rd.ellipse([rw * 2.0, rw * 2.0, S - rw * 2.0, S - rw * 2.0],
               outline=(255, 250, 236, 70), width=max(1, int(S * 0.004)))
    bg = Image.alpha_composite(bg, ring)

    # 三条杠
    d = ImageDraw.Draw(bg)
    for i, yf in enumerate((0.335, 0.50, 0.665)):
        half = S * (0.255 - 0.030 * abs(i - 1))
        bh = S * 0.058
        d.rounded_rectangle([S / 2 - half, S * yf - bh / 2, S / 2 + half, S * yf + bh / 2],
                            radius=bh / 2, fill=(255, 242, 216, 255))
    # 轻微外发光
    glow = bg.filter(ImageFilter.GaussianBlur(S * 0.012))
    glow.putalpha(glow.getchannel('A').point(lambda v: int(v * 0.45)))
    out = Image.alpha_composite(glow, bg)
    return out.resize((target, target), Image.LANCZOS)


def draw_ad_pill(target=(600, 500)):
    """激励视频长条按钮：目标显示 300x250，按 1.2:1 出图，避免被拉扁/拉糊。"""
    (W, H), k = _ss(target, 3)
    bg = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    x0, x1 = W * 0.015, W * 0.985
    py0, py1 = H * 0.215, H * 0.785
    rad = (py1 - py0) / 2

    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).rounded_rectangle([x0, py0, x1, py1], radius=rad, fill=255)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    g = np.clip((yy - py0) / max(1, (py1 - py0)), 0, 1)
    top = np.array([74, 58, 128], np.float32)
    bot = np.array([24, 20, 52], np.float32)
    col = top[None, None, :] * (1 - g[..., None]) + bot[None, None, :] * g[..., None]
    col *= nebula(W, H, 0.88, 1.12)[..., None]
    hl = np.clip(1 - (np.sqrt((xx - W * 0.30) ** 2 + (yy - py0 - (py1 - py0) * 0.2) ** 2)
                      / (W * 0.55)), 0, 1) ** 2.2
    col = np.clip(col + hl[..., None] * 26, 0, 255)
    bg = Image.fromarray(np.dstack([col, np.asarray(mask, np.float32)]).astype(np.uint8), "RGBA")

    # 金边
    ring = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    rd = ImageDraw.Draw(ring)
    lw = max(3, int(H * 0.016))
    rd.rounded_rectangle([x0 + lw / 2, py0 + lw / 2, x1 - lw / 2, py1 - lw / 2],
                         radius=rad - lw / 2, outline=(255, 206, 140, 250), width=lw)
    bg = Image.alpha_composite(bg, ring)

    # 左侧四角星
    h = py1 - py0
    d = ImageDraw.Draw(bg)
    sy = (py0 + py1) / 2
    sr = h * 0.205
    sx = x0 + rad * 0.75
    pts = []
    for i in range(8):
        a = math.pi / 4 * i - math.pi / 2
        rr = sr if i % 2 == 0 else sr * 0.34
        pts.append((sx + rr * math.cos(a), sy + rr * math.sin(a)))
    d.polygon(pts, fill=(255, 236, 182, 255))

    # 文字：星星右侧到金边之间自适应字号居中
    tx0 = sx + sr + h * 0.10
    tx1 = x1 - rad * 0.72
    tx = (tx0 + tx1) / 2
    avail = tx1 - tx0
    text = "看广告领星屑"
    fsize = int(h * 0.56)
    while fsize > 10:
        f = ImageFont.truetype(FONT_B, fsize)
        sp = int(fsize * 0.07)
        total = sum(d.textlength(c, font=f) for c in text) + sp * (len(text) - 1)
        if total <= avail * 0.93:
            break
        fsize -= 2
    bg = spaced_text(bg, text, f, (tx, sy), (255, 246, 230),
                     glow=(96, 66, 156), glow_r=int(h * 0.11),
                     spacing=sp,
                     stroke=max(1, int(H * 0.0032)), stroke_fill=(22, 14, 44))
    glow = bg.filter(ImageFilter.GaussianBlur(H * 0.004))
    glow.putalpha(glow.getchannel('A').point(lambda v: int(v * 0.5)))
    out = Image.alpha_composite(glow, bg)
    return out.resize(target, Image.LANCZOS)


def emblem_bar(size=(1024, 320)):
    """开局后贴顶部的横向标牌：月牙 + 游戏名 + 一道细光（3.2:1，缩小也看得清）。"""
    W, H = size
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    cx, cy, r = W * 0.145, H * 0.50, H * 0.285

    # 文字区柔暗底（完全落在画布内，不产生硬边）
    img = soft_blob(img, W * 0.60, H * 0.50, W * 0.30, H * 0.185,
                    (10, 9, 26), 0.36, H * 0.085, power=1.2)
    # 月亮冷光
    img = soft_blob(img, cx, cy, r * 1.40, r * 1.40, (168, 196, 255), 0.22, H * 0.07, power=2.0)
    img = soft_blob(img, cx, cy, r * 1.05, r * 1.05, (255, 232, 186), 0.34, H * 0.05, power=2.0)

    # 月牙
    ml = Image.new("L", (W, H), 0)
    md = ImageDraw.Draw(ml)
    md.ellipse([cx - r, cy - r, cx + r, cy + r], fill=255)
    md.ellipse([cx - r + r * 0.46, cy - r - r * 0.20, cx + r + r * 0.46, cy + r - r * 0.20], fill=0)
    ml = ml.filter(ImageFilter.GaussianBlur(H * 0.004))
    g = np.clip((np.mgrid[0:H, 0:W][0].astype(np.float32) - (cy - r)) / (2 * r), 0, 1)
    top = np.array([255, 251, 238], np.float32)
    bot = np.array([246, 226, 186], np.float32)
    mc = top[None, None, :] * (1 - g[..., None]) + bot[None, None, :] * g[..., None]
    img = Image.alpha_composite(img, Image.fromarray(
        np.dstack([mc, np.asarray(ml, np.float32)]).astype(np.uint8), "RGBA"))

    # 标题（月亮右侧，自适应字号，不越界）
    tx0 = W * 0.255
    text = "晚风轻揽星河"
    meas = ImageDraw.Draw(img)
    fsize, sp, total = 20, 0, 0
    for cand in range(int(H * 0.44), 20, -2):
        f = ImageFont.truetype(FONT_B, cand)
        sp = int(cand * 0.11)
        total = sum(meas.textlength(c, font=f) for c in text) + sp * (len(text) - 1)
        fsize = cand
        if tx0 + total <= W * 0.955:
            break
    f = ImageFont.truetype(FONT_B, fsize)
    img = spaced_text(img, text, f, (tx0 + total / 2, H * 0.455), CREAM,
                      glow=GOLD, glow_r=int(H * 0.10), spacing=sp,
                      stroke=max(1, int(H * 0.013)), stroke_fill=(26, 16, 48))

    # 标题下的细光（两端淡出）
    line = Image.new("L", (W, H), 0)
    x0, x1 = tx0 + W * 0.006, tx0 + total - W * 0.004
    ImageDraw.Draw(line).rounded_rectangle(
        [x0, H * 0.735, x1, H * 0.735 + max(2, int(H * 0.020))], radius=H * 0.011, fill=255)
    ln = np.asarray(line, np.float32) / 255.0
    xs = np.arange(W)
    ramp = np.clip(np.sin(np.pi * np.clip((xs - x0) / max(1, (x1 - x0)), 0, 1)), 0, 1) ** 0.7
    ln = ln * ramp[None, :]
    li = Image.fromarray((np.clip(ln, 0, 1) * 190).astype(np.uint8)).filter(
        ImageFilter.GaussianBlur(max(1, H * 0.010)))
    lay = Image.new("RGBA", (W, H), (255, 214, 150, 0))
    lay.putalpha(li)
    img = Image.alpha_composite(img, lay)

    img = sparkles(img, 14, 31, area=0.9)

    # 四边羽化，保证边缘 alpha 归零（避免出现方框）
    A = np.asarray(img.getchannel("A"), np.float32) / 255.0
    ys, xs2 = np.mgrid[0:H, 0:W].astype(np.float32)
    mx, my = W * 0.030, H * 0.075
    fx = np.clip(np.minimum(xs2, (W - 1) - xs2) / mx, 0, 1)
    fy = np.clip(np.minimum(ys, (H - 1) - ys) / my, 0, 1)
    A = A * np.minimum(fx, fy)
    img.putalpha(Image.fromarray((np.clip(A, 0, 1) * 255).astype(np.uint8)))
    return img

def main():
    e = emblem(1024)
    os.makedirs(A + "Resources/UI", exist_ok=True)
    e.save(A + "Resources/UI/wq_logo.png")
    e.save(GEN + "wq_logo_soft.png")
    print("logo ok")

    emblem_bar((1024, 320)).save(A + "Resources/UI/wq_logo_bar.png")
    print("bar ok")

    draw_menu_circle(384).save(A + "AdSDK/Resources/修改侧边栏按钮图标6.png")
    print("circle ok")
    draw_ad_pill((600, 500)).save(A + "AdSDK/Resources/修改侧边栏按钮图标 (1).png")
    print("pill ok")


if __name__ == "__main__":
    main()
