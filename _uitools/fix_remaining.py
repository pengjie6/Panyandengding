# -*- coding: utf-8 -*-
"""第二轮精准修复：菜单图标、绳子横纹、领取按钮文字残影。"""
import os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
BAK = os.path.join(ROOT, '_bak_ui_20261205')
FONT = 'C:/Windows/Fonts/msyhbd.ttc'
ICE_DEEP = (16, 58, 102); ICE_MID = (46, 122, 181)
ICE_LIGHT = (126, 200, 236); SNOW = (244, 251, 255)

# ---- 1. 菜单图标6：圆形冰蓝底 + 雪白三角 + 三条杠 ----
p = os.path.join(ROOT, 'Assets/AdSDK/Resources/\u4FEE\u6539\u4FA7\u8FB9\u680F\u6309\u94AE\u56FE\u68076.png')
bak = Image.open(os.path.join(BAK, 'Assets/AdSDK/Resources/\u4FEE\u6539\u4FA7\u8FB9\u680F\u6309\u94AE\u56FE\u68076.png')).convert('RGBA')
w, h = bak.size
a = bak.getchannel('A')
# 蓝渐变圆底
grad = Image.new('RGBA', (w, h))
px = grad.load()
for y in range(h):
    t = y / max(1, h - 1)
    c = tuple(int(ICE_MID[i] * (1-t) + ICE_DEEP[i] * t) for i in range(3)) + (255,)
    for x in range(w): px[x, y] = c
grad.putalpha(a)
d = ImageDraw.Draw(grad, 'RGBA')
cx, cy = w // 2, h // 2
# 雪白三角（在圆内上方）
tri_s = w // 12
d.polygon([(cx, cy - h//4), (cx - tri_s, cy - h//4 + tri_s), (cx + tri_s, cy - h//4 + tri_s)], fill=SNOW + (255,))
# 三条横杠
for i, yy in enumerate([cy - h//10, cy + h//20, cy + h//7]):
    bar_w = w // 4 if i == 0 else w // 5
    d.rounded_rectangle([cx - bar_w, yy - h//40, cx + bar_w, yy + h//40],
                        radius=h//40, fill=ICE_PALE if False else ICE_LIGHT + (255,))
grad.save(p)
print('修复: 菜单图标6')

# ---- 2. 绳子：横向纹理，不透明 ----
p = os.path.join(ROOT, 'Assets/_Content/2D/Textures/TEX_Rope.png')
bak = Image.open(os.path.join(BAK, 'Assets/_Content/2D/Textures/TEX_Rope.png'))
w, h = bak.size
im = Image.new('RGBA', (w, h))
d = ImageDraw.Draw(im, 'RGBA')
# 横向条纹：每行一个颜色，从上到下明暗交替（模拟绳索编织）
for y in range(h):
    t = (y % 24) / 24.0
    wave = 0.5 + 0.5 * __import__('math').sin(y * 0.35)
    c = tuple(int(ICE_LIGHT[i] * (1 - wave) + ICE_DEEP[i] * wave) for i in range(3)) + (255,)
    d.line([(0, y), (w, y)], fill=c)
# 叠加细横向高光线
for y in range(0, h, 12):
    d.line([(0, y), (w, y)], fill=SNOW + (70,), width=1)
out = im.convert(bak.mode)
out.save(p)
print('修复: 绳子(横向纹理)')

# ---- 3. 领取按钮：清掉原白字再画新字 ----
p = os.path.join(ROOT, 'Assets/AdSDK/Resources/\u9886\u53D6\u6309\u94AE.png')
bak = Image.open(os.path.join(BAK, 'Assets/AdSDK/Resources/\u9886\u53D6\u6309\u94AE.png')).convert('RGBA')
w, h = bak.size
a = bak.getchannel('A')
# 蓝渐变底
grad = Image.new('RGBA', (w, h))
px = grad.load()
for y in range(h):
    t = y / max(1, h - 1)
    c = tuple(int(ICE_MID[i] * (1-t) + ICE_DEEP[i] * t) for i in range(3)) + (255,)
    for x in range(w): px[x, y] = c
grad.putalpha(a)
d = ImageDraw.Draw(grad, 'RGBA')
label = '\u9886\u53D6\u51B0\u6676'  # 领取冰晶
fs = int(h * 0.42)
f = ImageFont.truetype(FONT, fs)
bb = d.textbbox((0, 0), label, font=f)
tw = bb[2] - bb[0]
x = (w - tw) // 2; y = (h - fs) // 2 - bb[1] // 2
# 先画深色底衬（覆盖可能残留），再画白字
d.rounded_rectangle([x-8, y-8, x+tw+8, y+fs+8], radius=10, fill=ICE_DEEP + (200,))
d.text((x, y), label, font=f, fill=SNOW + (255,))
grad.save(p)
print('修复: 领取按钮(清残影)')
