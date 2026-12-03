# -*- coding: utf-8 -*-
"""把用到的 UI/贴图全部替换成「晚风轻揽星河」夜景主题（程序化绘制 + 已有 AI 素材）。"""
import os, math, random
import numpy as np
from PIL import Image, ImageFilter, ImageDraw, ImageFont, ImageEnhance

A = "D:/unitystudy/project/55/Assets/"
ART = "D:/unitystudy/project/55/_uitools/gen/art/"
BACKUP = "D:/unitystudy/project/55/_ui_backup/images/"

NIGHT_LOW = np.array([24, 20, 48], dtype=np.float32)
NIGHT_MID = np.array([74, 56, 128], dtype=np.float32)
GOLD = np.array([255, 208, 136], dtype=np.float32)
CREAM = np.array([255, 248, 232], dtype=np.float32)
MOON = np.array([176, 210, 255], dtype=np.float32)

FONT_B = "C:/Windows/Fonts/msyhbd.ttc"

_SKY = None


def load(rel):
    p = BACKUP + rel
    if not os.path.exists(p):
        p = A + rel
    try:
        return Image.open(p).convert("RGBA")
    except Exception:
        from psd_tools import PSDImage
        return PSDImage.open(p).composite().convert("RGBA")


def save(rel, im):
    if rel.lower().endswith(".psd"):
        png = rel[:-4] + ".png"
        im.save(A + png)
        return png
    im.save(A + rel)
    return rel


def get_sky():
    global _SKY
    if _SKY is None:
        p = ART + "skybox.png"
        _SKY = Image.open(p).convert("L") if os.path.exists(p) else None
    return _SKY


def nebula(w, h, lo=0.80, hi=1.0, blur=0.0):
    sky = get_sky()
    if sky is None:
        return np.ones((h, w), dtype=np.float32)
    a = sky.resize((w, h), Image.BICUBIC)
    if blur:
        a = a.filter(ImageFilter.GaussianBlur(blur))
    v = np.asarray(a, dtype=np.float32) / 255.0
    v = (v - v.min()) / max(1e-5, v.max() - v.min())
    return (lo + (hi - lo) * v ** 0.8).astype(np.float32)


def alpha_np(im):
    return np.asarray(im.getchannel("A"), dtype=np.float32) / 255.0


def rim_mask(alpha, px=2):
    a = Image.fromarray((alpha * 255).astype(np.uint8))
    inner = a.filter(ImageFilter.MinFilter(px * 2 + 1))
    rim = np.asarray(a, dtype=np.float32) - np.asarray(inner, dtype=np.float32)
    return np.clip(rim / 255.0, 0, 1)


def inner_band(alpha, inset=3, width=2):
    a = Image.fromarray((alpha * 255).astype(np.uint8))
    inner = a.filter(ImageFilter.MinFilter(inset * 2 + 1))
    band = np.asarray(inner, dtype=np.float32) - np.asarray(
        inner.filter(ImageFilter.MinFilter(width * 2 + 1)), dtype=np.float32)
    return np.clip(band / 255.0, 0, 1)


def glow_layer(alpha, radius, color, strength):
    a = Image.fromarray((alpha * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(radius))
    arr = np.asarray(a, dtype=np.float32) / 255.0
    layer = np.zeros(arr.shape + (3,), dtype=np.float32)
    layer[:] = color[None, None, :]
    return layer, np.clip(arr * strength, 0, 1)


def add_sparkles(rgb, alpha, n=8, seed=7, color=CREAM, strength=0.85):
    rnd = random.Random(seed)
    h, w = alpha.shape
    ys, xs = np.where(alpha > 0.85)
    if len(xs) == 0:
        return rgb
    for _ in range(n):
        i = rnd.randrange(len(xs))
        cx, cy = xs[i], ys[i]
        r = rnd.uniform(0.7, 1.4)
        y0, y1 = max(0, int(cy - r * 3)), min(h, int(cy + r * 3) + 1)
        x0, x1 = max(0, int(cx - r * 3)), min(w, int(cx + r * 3) + 1)
        yy, xx = np.mgrid[y0:y1, x0:x1]
        if yy.size == 0:
            continue
        d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
        fall = np.clip(1 - d / (r * 3), 0, 1) ** 2 * strength
        sub = rgb[yy, xx]
        rgb[yy, xx] = sub + (color[None, None, :] - sub) * fall[..., None]
    return rgb


def compose(rgb, alpha, glow_color=GOLD, glow_strength=0.0, glow_radius=6, rim=None):
    h, w = alpha.shape
    canvas = np.zeros((h, w, 3), dtype=np.float32)
    a_out = alpha.copy()
    if glow_strength > 0:
        g_rgb, g_a = glow_layer(alpha, glow_radius, glow_color, glow_strength)
        canvas = canvas * (1 - g_a[..., None]) + g_rgb * g_a[..., None]
        a_out = np.clip(a_out + g_a * 0.75, 0, 1)
    canvas = canvas * (1 - alpha[..., None]) + rgb * alpha[..., None]
    if rim is not None:
        rm = rim_mask(alpha, 1)
        canvas = canvas * (1 - rm[..., None]) + np.array(rim, dtype=np.float32)[None, None, :] * rm[..., None]
    out = np.dstack([np.clip(canvas, 0, 255), np.clip(a_out, 0, 1) * 255]).astype(np.uint8)
    return Image.fromarray(out, "RGBA")


def duotone_arr(im, low=NIGHT_LOW, high=GOLD, gamma=1.0):
    rgb = np.asarray(im.convert("RGB"), dtype=np.float32) / 255.0
    lum = rgb @ np.array([0.299, 0.587, 0.114], dtype=np.float32)
    lum = np.clip(lum, 0, 1) ** gamma
    return np.clip(low[None, None, :] + (high - low)[None, None, :] * lum[..., None], 0, 255)


def vertical_gradient(w, h, top, bottom):
    t = (np.mgrid[0:h, 0:w][0] / max(1, h - 1))[..., None]
    return np.array(top, np.float32)[None, None, :] * (1 - t) + np.array(bottom, np.float32)[None, None, :] * t


# ---------------- 配方 ----------------

def glass(im):
    w, h = im.size
    a = alpha_np(im)
    yy, xx = np.mgrid[0:h, 0:w]
    t = yy / max(1, h - 1)
    base = 1.02 - 0.26 * t
    rad = np.sqrt(((xx - w * 0.30) / max(1, w)) ** 2 + ((yy - h * 0.12) / max(1, h)) ** 2)
    base += np.clip(1 - rad * 1.9, 0, 1) ** 2 * 0.22
    base -= 0.12 * np.clip((t - 0.60) / 0.40, 0, 1)
    base *= nebula(w, h, 0.90, 1.0)
    rgb = np.clip(base, 0, 1)[..., None] * 255.0
    rgb = rgb * 0.90 + CREAM[None, None, :] * 0.10
    inner = inner_band(a, 3, 2)
    rgb = rgb * (1 - inner[..., None] * 0.35)
    rnd = np.random.RandomState(11)
    dots = (rnd.rand(h, w) > 0.9962) & (a > 0.85)
    rgb[dots] = np.clip(rgb[dots] * 0.4 + 255 * 0.6, 0, 255)
    return compose(rgb, a, rim=CREAM * 0.95)


def frame(im):
    w, h = im.size
    a = alpha_np(im)
    rgb = np.full((h, w, 3), 74.0, dtype=np.float32)
    rgb *= nebula(w, h, 0.75, 1.08)[..., None]
    rm = rim_mask(a, 2)
    rgb = rgb * (1 - rm[..., None]) + 250.0 * rm[..., None]
    return compose(rgb, a, rim=None)


def soft(im, gamma=0.95):
    a = alpha_np(im) ** gamma
    out = np.zeros(a.shape + (4,), dtype=np.uint8)
    out[..., :3] = 255
    out[..., 3] = (np.clip(a, 0, 1) * 255).astype(np.uint8)
    return Image.fromarray(out, "RGBA")


def grad(im):
    w, h = im.size
    a = alpha_np(im)
    yy = np.mgrid[0:h, 0:w][0]
    v = (1.02 - 0.38 * (yy / max(1, h - 1))) * 255.0
    rgb = np.repeat(v[..., None], 3, axis=2)
    return compose(rgb, a, rim=None)


def icon(im, seed=5, sparkles=6):
    """剪影不变，内部换成「夜金渐变 + 星尘」，并保留原有明暗细节。"""
    w, h = im.size
    a = alpha_np(im)
    lum = np.asarray(im.convert("L"), dtype=np.float32) / 255.0
    lum = 0.42 + 0.58 * lum          # 黑描边也抬成暗紫，不会死在背景里
    g = vertical_gradient(w, h, (250, 206, 140), (132, 92, 214))
    g *= nebula(w, h, 0.86, 1.10)[..., None]
    rgb = np.clip(g * (0.62 + 0.40 * lum)[..., None], 0, 240)
    rgb = add_sparkles(rgb, a, n=sparkles, seed=seed)
    return compose(rgb, a, MOON, 0.60, max(2, int(min(w, h) * 0.04)), rim=CREAM * 0.9)


def art_fill(im, art_path, seed=3, brightness=1.0):
    w, h = im.size
    a = alpha_np(im)
    art = Image.open(art_path).convert("RGB")
    scale = max(w / art.width, h / art.height)
    art = art.resize((max(w, int(art.width * scale)), max(h, int(art.height * scale))), Image.LANCZOS)
    left = (art.width - w) // 2
    top = (art.height - h) // 2
    art = art.crop((left, top, left + w, top + h))
    arr = np.asarray(art, dtype=np.float32) * brightness
    lum = arr.mean() / 255.0
    if lum < 0.62:
        arr = arr * (0.62 / max(lum, 0.05)) ** 0.75
    arr = np.clip(arr, 0, 255)
    rgb = add_sparkles(arr, a, n=6, seed=seed)
    return compose(rgb, a, GOLD, 0.35, max(3, int(min(w, h) * 0.03)), rim=CREAM * 0.85)


def art_or(im, key, **kw):
    p = ART + key + ".png"
    if os.path.exists(p):
        return art_fill(im, p, **kw)
    return icon(im, seed=abs(hash(key)) % 97, sparkles=4)


def texture_grade(im, low=NIGHT_MID, high=GOLD):
    rgb = duotone_arr(im.convert("RGB"), low, high, gamma=1.0)
    return Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8)).convert("RGB")


def dewatermark(im):
    im = im.convert("RGB")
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
    return im


def loading_ring(im):
    """加载图标：星轨圆环 + 三颗星（全新图形）。"""
    w, h = im.size
    a = np.ones((h, w), dtype=np.float32)
    d = Image.new("L", (w, h), 0)
    dr = ImageDraw.Draw(d)
    pad = max(4, int(min(w, h) * 0.12))
    lw = max(4, int(min(w, h) * 0.09))
    dr.ellipse([pad, pad, w - pad, h - pad], outline=60, width=lw)
    dr.arc([pad, pad, w - pad, h - pad], start=-95, end=25, fill=255, width=lw)
    hr = lw * 0.62
    cx = w / 2 + (w / 2 - pad) * math.cos(math.radians(25))
    cy = h / 2 + (h / 2 - pad) * math.sin(math.radians(25))
    dr.ellipse([cx - hr, cy - hr, cx + hr, cy + hr], fill=255)
    a = np.asarray(d, dtype=np.float32) / 255.0
    a = np.asarray(Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.6)),
                   dtype=np.float32) / 255.0
    yy, xx = np.mgrid[0:h, 0:w]
    ang = np.arctan2(yy - h / 2, xx - w / 2)
    t = (ang + math.pi) / (2 * math.pi)
    top = np.array([255, 214, 150], np.float32)
    bot = np.array([150, 104, 226], np.float32)
    g = top[None, None, :] * (1 - t[..., None]) + bot[None, None, :] * t[..., None]
    g *= nebula(w, h, 0.9, 1.1)[..., None]
    rnd = np.random.RandomState(9)
    sp = (rnd.rand(h, w) > 0.9992) & (a > 0.5)
    g[sp] = 255
    return compose(g, a, GOLD, 0.7, max(2, int(min(w, h) * 0.06)), rim=CREAM)


def flat_disc(im, color):
    im2 = im.convert("RGBA")
    w, h = im2.size
    a = np.asarray(im2.getchannel("A"), dtype=np.float32) / 255.0
    if a.min() > 0.99:
        d = Image.new("L", (w, h), 0)
        ImageDraw.Draw(d).ellipse([1, 1, w - 2, h - 2], fill=255)
        a = np.asarray(d, dtype=np.float32) / 255.0
    rgb = np.zeros((h, w, 3), dtype=np.float32)
    rgb[:] = np.array(color, dtype=np.float32)
    return compose(rgb, a, np.array(color, float), 0.45, 5, rim=CREAM * 0.7)


def night_panel(im):
    w, h = im.size
    a = alpha_np(im)
    g = vertical_gradient(w, h, (46, 38, 84), (20, 18, 44))
    g *= nebula(w, h, 0.72, 1.16)[..., None]
    rim = rim_mask(a, 2)
    g = g * (1 - rim[..., None]) + GOLD[None, None, :] * rim[..., None] * 0.95
    inner = inner_band(a, 5, 1)
    g = g * (1 - inner[..., None] * 0.45)
    rnd = np.random.RandomState(3)
    dots = (rnd.rand(h, w) > 0.9945) & (a > 0.9)
    g[dots] = np.clip(g[dots] * 0.35 + 255 * 0.65, 0, 255)
    return compose(g, a, GOLD, 0.30, 10)


def draw_text_center(im, text, size, color, shadow=None, dx=0):
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype(FONT_B, size)
    bb = d.textbbox((0, 0), text, font=f)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    x = (im.width - tw) / 2 - bb[0] + dx
    y = (im.height - th) / 2 - bb[1]
    if shadow:
        for ox, oy in ((0, 2), (1, 1), (-1, 1), (1, 0), (-1, 0)):
            d.text((x + ox, y + oy), text, font=f, fill=shadow + (160,))
    d.text((x, y), text, font=f, fill=color + (255,))
    return im


def gold_pill(im, wide=False):
    w, h = im.size
    a = alpha_np(im)
    top = (168, 126, 232) if wide else (146, 106, 214)
    bot = (62, 44, 116) if wide else (48, 34, 92)
    g = vertical_gradient(w, h, top, bot)
    g *= nebula(w, h, 0.88, 1.10)[..., None]
    yy = np.mgrid[0:h, 0:w][0]
    hi = np.clip(1 - (yy / max(1, h)) * 4.0, 0, 1) ** 2
    g = g + (255 - g) * (hi * 0.55)[..., None]
    rim = rim_mask(a, 2)
    g = g * (1 - rim[..., None]) + CREAM[None, None, :] * rim[..., None]
    return compose(g, a, GOLD, 0.55, 8, rim=None)


def ad_pill(im):
    w, h = im.size
    a = alpha_np(im)
    g = vertical_gradient(w, h, (58, 46, 108), (26, 22, 54))
    g *= nebula(w, h, 0.78, 1.15)[..., None]
    rim = rim_mask(a, 2)
    g = g * (1 - rim[..., None]) + GOLD[None, None, :] * rim[..., None]
    out = compose(g, a, GOLD, 0.45, 6, rim=None).convert("RGBA")
    d = ImageDraw.Draw(out)
    cx, cy, r = 24, h / 2, 8
    pts = []
    for i in range(8):
        ang = math.pi / 4 * i - math.pi / 2
        rr = r if i % 2 == 0 else r * 0.42
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    d.polygon(pts, fill=(255, 232, 170, 255))
    draw_text_center(out, "看广告领星屑", 24, (255, 244, 224), shadow=(60, 40, 100), dx=10)
    return out


def menu_circle(im):
    w, h = im.size
    a = alpha_np(im)
    yy, xx = np.mgrid[0:h, 0:w]
    cx, cy = w / 2, h / 2
    rad = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / max(1, (min(w, h) / 2))
    g = vertical_gradient(w, h, (80, 62, 138), (28, 24, 58))
    g *= np.clip(1.15 - 0.35 * rad ** 2, 0, 1.3)[..., None]
    g *= nebula(w, h, 0.85, 1.1)[..., None]
    rim = rim_mask(a, 2)
    g = g * (1 - rim[..., None]) + GOLD[None, None, :] * rim[..., None]
    out = compose(g, a, GOLD, 0.5, 7, rim=None).convert("RGBA")
    d = ImageDraw.Draw(out)
    for i, y0 in enumerate((h * 0.33, h * 0.50, h * 0.67)):
        ww = w * (0.46 - 0.07 * abs(i - 1))
        d.rounded_rectangle([cx - ww / 2, y0 - 4.5, cx + ww / 2, y0 + 4.5], radius=4.5,
                            fill=(255, 240, 214, 255))
    return out


def skybox(im):
    art = ART + "skybox.png"
    if os.path.exists(art):
        src = dewatermark(Image.open(art).convert("RGB"))
        src = ImageEnhance.Color(src).enhance(1.12)
        arr = np.asarray(src, dtype=np.float32)
        arr[..., 0] = np.clip(arr[..., 0] * 1.06 + 10, 0, 255)
        arr[..., 1] = np.clip(arr[..., 1] * 0.96, 0, 255)
        arr[..., 2] = np.clip(arr[..., 2] * 1.04 + 14, 0, 255)
        src = Image.fromarray(arr.astype(np.uint8))
        return src.resize(im.size, Image.LANCZOS).filter(ImageFilter.GaussianBlur(1.0))
    return texture_grade(im, NIGHT_LOW, np.array([120, 96, 190], float)).convert("RGB")


def biome(im, idx):
    art = ART + "skybox.png"
    if os.path.exists(art):
        src = dewatermark(Image.open(art).convert("RGB")).resize(im.size, Image.LANCZOS)
        arr = np.asarray(src, dtype=np.float32)
        mult = [(1.02, 1.02, 1.10), (1.10, 0.96, 1.04), (1.14, 0.98, 0.92), (0.96, 1.06, 1.12)][idx % 4]
        arr = arr * np.array(mult, np.float32)[None, None, :]
        out = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.6))
        ov = Image.new("RGB", im.size, (22, 18, 46))
        return Image.blend(out, ov, 0.30)
    return texture_grade(im)


HCS = "ThirdParty/HC_StarterPack/UI sprites/"
GPS = "GUI PRO Kit - Simple Casual/Sprite/Component/"
GP3 = "ThirdParty/GUI PRO Kit - Simple Casual/Sprite/Component/"

RECIPES = [
    ("AdSDK/Resources/侧边栏 (2).png", lambda im: icon(im, 21)),
    ("AdSDK/Resources/侧边栏底板.png", night_panel),
    ("AdSDK/Resources/修改侧边栏按钮图标 (1).png", ad_pill),
    ("AdSDK/Resources/修改侧边栏按钮图标6.png", menu_circle),
    ("AdSDK/Resources/按钮.png", lambda im: gold_pill(im)),
    ("AdSDK/Resources/领取按钮.png", lambda im: gold_pill(im, wide=True)),

    (HCS + "Buttons/HC_Button04.png", glass),
    (HCS + "Buttons/HC_Button03_hardshadow.png", glass),
    (HCS + "Buttons/HC_Button04_Outline.png", frame),
    (HCS + "Buttons/HC_RoundedOutlineInnerShadow_Black.psd", frame),
    (HCS + "Buttons/HC_RoundedShadow_Outline.psd", frame),
    (HCS + "SimpleShapes/HC_Superellipse.png", glass),
    (HCS + "SimpleShapes/HC_CircleSolid_64.png", soft),
    (HCS + "SimpleShapes/HC_CircleInnerFade.psd", soft),
    (HCS + "SimpleShapes/HC_CircleStretched.png", soft),
    (HCS + "SimpleShapes/HC_SoftShadow.psd", soft),
    (HCS + "SimpleShapes/HC_VerticalGradient.psd", grad),
    (HCS + "Icons&Objects/HC_Radial_Shine.png", soft),
    (HCS + "Icons&Objects/HC_Explosion_01.psd", soft),
    (HCS + "Backgrounds/HC_TitleBackgrounds01.png", glass),
    (GP3 + "Frame/Frame_Custom/BasicFrame_Oval_63_White.png", frame),
    (GP3 + "Frame/Frame_Demo_Dark/BasicFrame_Rectangle02_s_Gray.png", frame),
    (GPS + "Frame/Frame_Demo_Light/ListFrame07.png", frame),
    (GPS + "Frame/Frame_Demo_Light/CardFrame02,03_Focus.png", frame),
    (GPS + "Frame/Frame_Demo_Light/TableFrame04_1.png", glass),
    (GPS + "Button/Button_Custom/Btn_Rectangle03_White1.png", glass),
    ("_Content/2D/HC_CircleInnerFade_02.psd", soft),
    ("_Content/2D/HC_CircleStretched_upward.png", soft),

    (HCS + "Currency/HC_CoinIconShiny.png", lambda im: art_or(im, "coin")),
    ("_Content/2D/Sprites/Icon_Reward_Pass_gold.png", lambda im: art_or(im, "coin")),
    ("_Content/2D/Sprites/Icon_ImageIcon_Glod01_s.png", lambda im: art_or(im, "coin")),
    ("_Content/2D/Sprites/Icon_ImageIcon_Glod02.png", lambda im: art_or(im, "coin")),
    (GPS + "Icon_ItemIcons_(x2)/ItemIcons_256/itemicon_coin_gold_dollar.png", lambda im: art_or(im, "coin")),
    ("_Content/2D/Sprites/Icon_Key_Gold.png", lambda im: art_or(im, "key")),
    ("_Content/2D/Sprites/Icon_ImageIcon_Gift_Purple.png", lambda im: art_or(im, "chest")),
    ("_Content/2D/Sprites/Icon_ShopIcon_Gold2.png", lambda im: art_or(im, "chest")),
    ("_Content/2D/Sprites/Icon_ShopIcon_Gold4.png", lambda im: art_or(im, "chest")),
    (HCS + "Icons&Objects/HC_Crown.png", lambda im: art_or(im, "crown")),
    (HCS + "Icons&Objects/HC_Skull.psd", lambda im: art_or(im, "fail")),
    (HCS + "Icons&Objects/HC_ShopCartIcon.png", lambda im: art_or(im, "cart")),
    (HCS + "Icons&Objects/HC_SettingsIcon_Outline.psd", lambda im: art_or(im, "settings")),
    (HCS + "Icons&Objects/Pictoicon_Tap.Png", lambda im: art_or(im, "tap")),
    (HCS + "Icons&Objects/HC_FatCross.png", lambda im: icon(im, 31, 4)),
    ("_Content/2D/LoadingIcon.psd", loading_ring),
    ("GUI PRO Kit - Casual Game/ResourcesData/Sprite/Demo/Demo_Character/Character_Sample05_m.png",
     lambda im: art_or(im, "hero")),

    ("_Content/2D/Icons/Hat_DEFAULT.png", lambda im: art_or(im, "hat_default")),
    ("_Content/2D/Icons/Hat_CAT.png", lambda im: art_or(im, "hat_cat")),
    ("_Content/2D/Icons/Hat_DINO.png", lambda im: art_or(im, "hat_dino")),
    ("_Content/2D/Icons/Hat_MOUSE.png", lambda im: art_or(im, "hat_mouse")),
    ("_Content/2D/Icons/Hat_PANDA.png", lambda im: art_or(im, "hat_panda")),
    ("_Content/2D/Icons/Hat_ROOSTER.png", lambda im: art_or(im, "hat_rooster")),

    ("Doozy/Examples/Textures/Shapes/CircleFull@48px.png", lambda im: flat_disc(im, (198, 172, 255))),
    ("Doozy/Examples/Textures/Shapes/SquareFull@48px.png", lambda im: flat_disc(im, (255, 214, 150))),

    ("_Content/2D/Textures/TEX_Rope.psd", lambda im: texture_grade(im)),
    ("_Content/Models/Props/Items/KeyTEX.psd", lambda im: texture_grade(im, GOLD * 0.55, CREAM)),
    ("ThirdParty/HC_StarterPack/Textures/HC_SkyBox_03.psd", skybox),
    ("_Content/2D/Textures/SkyBox_Mountains.psd", lambda im: biome(im, 0)),
    ("_Content/2D/Textures/SkyBox_City.psd", lambda im: biome(im, 1)),
    ("_Content/2D/Textures/SkyBox_Egypt.psd", lambda im: biome(im, 2)),
    ("_Content/2D/Textures/SkyBox_Tropical.psd", lambda im: biome(im, 3)),
]


def main():
    for rel, fn in RECIPES:
        p = A + rel
        if not os.path.exists(p):
            print("MISSING", rel)
            continue
        try:
            im = load(rel)
            out = fn(im)
            if out.mode != "RGBA":
                out = out.convert("RGBA")
            if out.size != im.size:
                out = out.resize(im.size, Image.LANCZOS)
            save(rel, out)
            print("ok", rel)
        except Exception as e:
            print("ERR", rel, repr(e)[:120])


main()
