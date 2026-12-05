# -*- coding: utf-8 -*-
"""雪山登峰换皮 —— 批量重绘所有使用中的图片（零积分/零水印/本地PIL）。
   铁律：
   1) 只覆盖图片本体，绝不碰 .meta；
   2) 保持原尺寸与原 alpha 轮廓（九宫格/热区/布局不变）；
   3) ima1.png / ima2.png（侧边栏内两张）绝对跳过；
   4) 统一冰蓝白雪山风格，与原深绿橙彻底区分。
"""
import os, json, random, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
random.seed(20261205)

# ---- 雪山主题调色板 ----
ICE_DEEP    = (16, 58, 102)
ICE_MID     = (46, 122, 181)
ICE_LIGHT   = (126, 200, 236)
ICE_PALE    = (206, 236, 250)
SNOW        = (244, 251, 255)
FROST_EDGE  = (176, 222, 245)
SHADOW_BLUE = (10, 42, 76)

FONT_BOLD = 'C:/Windows/Fonts/msyhbd.ttc'
FONT_REG  = 'C:/Windows/Fonts/msyh.ttc'


def hexrgb(c): return c[:3]


def make_gradient(size, top, bottom, vertical=True):
    w, h = size
    img = Image.new('RGB', (w, h))
    px = img.load()
    for y in range(h):
        t = y / max(1, h - 1)
        c = tuple(int(top[i] * (1 - t) + bottom[i] * t) for i in range(3))
        for x in range(w):
            px[x, y] = c
    return img


def snow_speckles(img, alpha_mask, count=60, color=SNOW):
    """在 alpha 区域内撒雪花点，营造雪山氛围。"""
    w, h = img.size
    d = ImageDraw.Draw(img, 'RGBA')
    bb = alpha_mask.getbbox()
    if not bb: return
    for _ in range(count):
        x = random.randint(bb[0], bb[2] - 1)
        y = random.randint(bb[1], bb[3] - 1)
        if alpha_mask.getpixel((x, y)) < 40: continue
        r = random.choice([1, 1, 2, 2, 3])
        d.ellipse([x-r, y-r, x+r, y+r], fill=(*color, random.randint(60, 170)))


def draw_mountain_range(draw, w, h, base_y, color, height_ratio=0.35, seed=0):
    rnd = random.Random(seed)
    pts = [(0, h)]
    x = 0
    peaks = []
    while x < w:
        pw = rnd.randint(max(12, w // 12), max(20, w // 5))
        ph = int(h * height_ratio * rnd.uniform(0.45, 1.0))
        peak_x = min(x + pw // 2, w)
        peaks.append((peak_x, base_y - ph))
        pts.append((x, base_y))
        pts.append((peak_x, base_y - ph))
        x += pw
    pts.append((w, base_y))
    pts.append((w, h))
    draw.polygon(pts, fill=color)
    # 雪顶
    for px, py in peaks:
        s = max(4, w // 40)
        draw.polygon([(px, py), (px - s, py + s), (px + s, py + s)], fill=SNOW)


def apply_shape_recolor(img, kind='button'):
    """保留 alpha 轮廓，内部填充雪山渐变 + 装饰。"""
    if img.mode not in ('RGBA', 'RGB'):
        img = img.convert('RGBA')
    w, h = img.size
    a = img.getchannel('A') if img.mode == 'RGBA' else Image.new('L', (w, h), 255)

    if kind == 'button':
        base = make_gradient((w, h), ICE_MID, ICE_DEEP)
        d = ImageDraw.Draw(base)
        d.line([(0, 2), (w, 2)], fill=ICE_PALE, width=max(1, h // 40))
        img2 = base.convert('RGBA')
        img2.putalpha(a)
        snow_speckles(img2, a, count=max(10, w * h // 4000))
        return img2

    if kind == 'panel':
        base = make_gradient((w, h), ICE_PALE, ICE_LIGHT)
        d = ImageDraw.Draw(base, 'RGBA')
        d.rectangle([0, 0, w - 1, h - 1], outline=(*ICE_DEEP, 180), width=max(2, min(w, h) // 60))
        img2 = base.convert('RGBA')
        img2.putalpha(a)
        return img2

    if kind == 'icon':
        base = make_gradient((w, h), ICE_LIGHT, ICE_MID)
        img2 = base.convert('RGBA')
        img2.putalpha(a)
        # 描边
        d = ImageDraw.Draw(img2, 'RGBA')
        d.ellipse([w*0.1, h*0.1, w*0.9, h*0.9], outline=(*SNOW, 100), width=max(1, w//24))
        return img2

    # 通用形状
    base = make_gradient((w, h), ICE_LIGHT, ICE_MID)
    img2 = base.convert('RGBA')
    img2.putalpha(a)
    return img2


def make_sky_gradient(w, h, variant=0):
    """雪山天空：冰蓝渐变 + 层叠雪峰 + 冷月。"""
    img = make_gradient((w, h), (12, 44, 86), ICE_LIGHT)
    d = ImageDraw.Draw(img, 'RGBA')
    # 冷月 / 冰日
    cx, cy, r = int(w * 0.62), int(h * 0.28), max(20, int(min(w, h) * 0.12))
    d.ellipse([cx-r*2, cy-r*2, cx+r*2, cy+r*2], fill=(190, 230, 250, 40))
    d.ellipse([cx-r, cy-r, cx+r, cy+r], fill=SNOW)
    # 云带（云间主题）
    for i in range(5):
        yy = int(h * (0.30 + i * 0.07))
        d.ellipse([-w*0.1, yy, w*0.45, yy + h*0.10], fill=(220, 240, 252, 60))
        d.ellipse([w*0.55, yy + h*0.02, w*1.1, yy + h*0.12], fill=(220, 240, 252, 50))
    # 远/中/近三层雪峰
    draw_mountain_range(d, w, h, int(h*0.62), (120, 180, 215, 255), 0.30, seed=variant+1)
    draw_mountain_range(d, w, h, int(h*0.78), (66, 140, 190, 255), 0.34, seed=variant+2)
    draw_mountain_range(d, w, h, int(h*0.97), (26, 84, 138, 255), 0.40, seed=variant+3)
    return img


def make_snow_rock(w, h):
    """雪岩贴图：白蓝岩层 + 雪线 + 冰裂纹。"""
    img = make_gradient((w, h), (222, 240, 250), (150, 195, 225))
    d = ImageDraw.Draw(img, 'RGBA')
    rnd = random.Random(77)
    # 岩层带
    y = 0
    while y < h:
        bh = rnd.randint(h//10, h//6)
        shade = rnd.choice([(206,230,244,120), (170,208,232,100), (238,248,254,110)])
        d.rectangle([0, y, w, y+bh], fill=shade)
        d.line([(0, y+bh), (w, y+bh)], fill=(70, 130, 175, 130), width=max(2, h//180))
        y += bh
    # 冰裂纹
    for _ in range(90):
        x, y = rnd.randint(0, w), rnd.randint(0, h)
        ln = rnd.randint(8, 45)
        d.line([(x, y), (x+ln, y+rnd.randint(-ln, ln))], fill=(90, 150, 195, 90), width=1)
    # 雪花
    for _ in range(200):
        x, y = rnd.randint(0, w), rnd.randint(0, h)
        d.ellipse([x, y, x+2, y+2], fill=SNOW + (150,))
    return img


def make_ice_rope(w, h):
    """绳索 -> 冰蓝登山绳。"""
    img = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img, 'RGBA')
    # 竖向编织绳
    cx = w // 2
    for x in range(max(0, cx-w//4), min(w, cx+w//4)):
        t = abs(x - cx) / max(1, w//4)
        c = tuple(int(ICE_LIGHT[i]*(1-t) + ICE_DEEP[i]*t) for i in range(3))
        d.line([(x, 0), (x, h)], fill=c + (255,))
    for y in range(0, h, max(3, h//24)):
        d.line([(cx-w//4, y), (cx+w//4, y+max(2, h//40))], fill=SNOW + (200,), width=2)
    return img


def make_hero(w, h):
    """2D 主角 -> 雪山登峰者（冰蓝冲锋衣+雪镜+冰镐），保持原 alpha 轮廓。"""
    img = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img, 'RGBA')
    s = w / 128.0
    def P(x, y): return (x*s, y*s)
    # 身体（冲锋衣）
    d.rounded_rectangle([P(30,42), P(88,108)], radius=14*s, fill=ICE_MID+(255,))
    d.rounded_rectangle([P(34,46), P(84,78)], radius=10*s, fill=ICE_LIGHT+(255,))
    # 头 + 雪镜
    d.ellipse([P(42,8), P(88,52)], fill=(246, 214, 188, 255))
    d.rounded_rectangle([P(42,22), P(90,38)], radius=6*s, fill=ICE_DEEP+(255,))
    d.rounded_rectangle([P(46,25), P(86,34)], radius=4*s, fill=ICE_PALE+(220,))
    # 帽子
    d.pieslice([P(40,2), P(90,44)], 180, 360, fill=ICE_DEEP+(255,))
    d.ellipse([P(38,40), P(92,50)], fill=SNOW+(255,))
    # 腿
    d.polygon([P(40,105), P(58,105), P(54,128), P(36,128)], fill=ICE_DEEP+(255,))
    d.polygon([P(64,105), P(82,105), P(88,128), P(70,128)], fill=ICE_DEEP+(255,))
    # 冰镐
    d.line([P(96,96), P(108,20)], fill=(180, 210, 230, 255), width=max(2, int(4*s)))
    d.line([P(96,20), P(122,26)], fill=SNOW+(255,), width=max(2, int(5*s)))
    return img


def make_badge(w, h, label):
    """带有 baked 文字的按钮：重绘并换新文字。"""
    img = apply_shape_recolor(Image.new('RGBA', (w, h), (255,255,255,255)), 'button')
    d = ImageDraw.Draw(img, 'RGBA')
    # 圆角矩形底
    d.rounded_rectangle([2, 2, w-3, h-3], radius=min(w, h)//3,
                        fill=ICE_MID+(255,), outline=ICE_PALE+(255,), width=max(2, h//30))
    # 星/雪晶装饰
    cx = int(w*0.85); cy = h//2; r = min(w, h)//5
    d.polygon([(cx, cy-r), (cx+r//3, cy-r//3), (cx+r, cy),
               (cx+r//3, cy+r//3), (cx, cy+r), (cx-r//3, cy+r//3),
               (cx-r, cy), (cx-r//3, cy-r//3)], fill=ICE_PALE+(255,))
    # 文字：自动缩放以完整放入左侧可用区域（留出星星装饰的位置）
    label = '\u770B\u5E7F\u544A\u9886\u51B0\u6676'  # 看广告领冰晶
    avail = w - int(w*0.06) - int(w*0.24)   # 右侧给星饰留空
    fs = max(12, int(h*0.36))
    f = ImageFont.truetype(FONT_BOLD, fs)
    while fs > 10:
        bb = d.textbbox((0, 0), label, font=f)
        if bb[2] - bb[0] <= avail: break
        fs -= 2
        f = ImageFont.truetype(FONT_BOLD, fs)
    d.text((int(w*0.06), cy - fs//2), label, font=f, fill=SNOW+(255,),
           stroke_width=1, stroke_fill=SHADOW_BLUE+(200,))
    return img


def classify(path):
    p = path.lower(); name = os.path.basename(p)
    if 'ima1.png' in name or 'ima2.png' in name: return 'SKIP'
    if 'wq_logo' in name: return 'SKIP'  # 上一轮已换
    if 'character_sample' in name: return 'HERO'
    if 'cliff_rock' in name: return 'ROCK'
    if 'skybox' in name or 'titlebackgrounds' in name or 'hc_skybox' in name: return 'SKY'
    if 'rope' in name: return 'ROPE'
    if 'keytex' in name: return 'KEY'
    if 'outfit_detail' in name: return 'OUTFIT'
    if 'btn_' in name or 'button' in name or '按钮' in name or '领取' in name or '修改侧边栏' in name:
        return 'BUTTON'
    if 'panel' in name or 'frame' in name or '底板' in name or 'cardframe' in name or 'listframe' in name or 'tableframe' in name:
        return 'PANEL'
    if 'icon' in name or 'hat_' in name or 'currency' in name or 'coin' in name or 'crystal' in name or 'crown' in name or 'star' in name:
        return 'ICON'
    return 'SHAPE'


def redesign(src, kind, idx):
    img = Image.open(src)
    orig_mode = img.mode
    w, h = img.size
    if kind == 'HERO': return make_hero(w, h)
    if kind == 'ROCK': return make_snow_rock(w, h).convert(orig_mode if orig_mode == 'RGB' else 'RGBA')
    if kind == 'SKY': return make_sky_gradient(w, h, idx)
    if kind == 'ROPE':
        r = make_ice_rope(w, h)
        return r if orig_mode == 'RGBA' else r.convert(orig_mode)
    if kind == 'OUTFIT':
        r = make_gradient((w, h), ICE_LIGHT, ICE_DEEP)
        return r if orig_mode == 'RGB' else r.convert('RGBA')
    if kind in ('BUTTON', 'PANEL', 'ICON', 'SHAPE', 'KEY'):
        r = apply_shape_recolor(img, 'button' if kind in ('BUTTON','KEY') else
                                'panel' if kind == 'PANEL' else 'icon' if kind == 'ICON' else 'shape')
        # baked 文字按钮单独处理
        name = os.path.basename(src).lower()
        if '修改侧边栏按钮图标' in name:
            return make_badge(w, h, '\u770B\u5E7F\u544A\u9886\u51B0\u6676')  # 看广告领冰晶
        return r
    return img


def main():
    data = json.load(open(os.path.join(ROOT, '_uitools', 'used_precise.json'), encoding='utf-8'))
    items = data['items']
    changed, skipped = [], []
    for i, it in enumerate(items):
        rel = it['path']
        kind = classify(rel)
        if kind == 'SKIP':
            skipped.append((rel, '保持不动'))
            continue
        full = os.path.join(ROOT, rel)
        if not os.path.exists(full):
            skipped.append((rel, '文件不存在'))
            continue
        try:
            out = redesign(full, kind, i)
            # 保持尺寸
            if out.size != Image.open(full).size:
                out = out.resize(Image.open(full).size, Image.LANCZOS)
            out.save(full)
            changed.append((rel, kind))
        except Exception as e:
            skipped.append((rel, '失败: %s' % e))
    print('已重绘:', len(changed))
    for p, k in changed: print('  [%s] %s' % (k, p))
    print('\n跳过:', len(skipped))
    for p, r in skipped: print('  [%s] %s' % (r, p))
    json.dump({'changed': changed, 'skipped': skipped},
              open(os.path.join(ROOT, '_uitools', 'redesign_report.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, indent=2)


if __name__ == '__main__':
    main()
