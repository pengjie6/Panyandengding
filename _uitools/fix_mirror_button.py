# -*- coding: utf-8 -*-
"""修复：
  1) 按钮图「看广告领冰晶」边缘未裁剪 —— 严格用原图 alpha 蒙版保留圆角外形
  2) 文字反了 —— 根源是运行时脚本对含 Button 的对象做了 localScale.x=-1 镜像，
     把 baked 文字也翻了。这里同时关闭该镜像（改脚本）。
"""
import os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
BAK = os.path.join(ROOT, '_bak_ui_20261205')

# ---- 1. 重画按钮：严格保留原 alpha 圆角蒙版 ----
rel = 'Assets/AdSDK/Resources/\u4FEE\u6539\u4FA7\u8FB9\u680F\u6309\u94AE\u56FE\u6807 (1).png'
bak = Image.open(os.path.join(BAK, rel)).convert('RGBA')
w, h = bak.size
alpha = bak.getchannel('A')  # 原 alpha：圆角外形，四角透明

# 在 alpha 有效范围内填冰蓝渐变
grad = Image.new('RGBA', (w, h), (0, 0, 0, 0))
px = grad.load()
for y in range(h):
    t = y / float(h - 1)
    c = (int(46*(1-t) + 16*t), int(122*(1-t) + 58*t), int(181*(1-t) + 102*t), 255)
    for x in range(w):
        px[x, y] = c
grad.putalpha(alpha)

d = ImageDraw.Draw(grad, 'RGBA')
# 顶部高光线（沿圆角内沿）
d.arc([8, 8, w-8, h-8], start=180, end=360, fill=(206, 236, 250, 200), width=3)
# 星星装饰（左侧）
cx, cy, r = 105, h//2, 42
d.polygon([(cx, cy-r), (cx+r//3, cy-r//3), (cx+r, cy), (cx+r//3, cy+r//3),
           (cx, cy+r), (cx-r//3, cy+r//3), (cx-r, cy), (cx-r//3, cy-r//3)],
          fill=(220, 240, 252, 255))
# 文字（新名，正常方向，不镜像）
label = '\u770B\u5E7F\u544A\u9886\u51B0\u6676'  # 看广告领冰晶
fs = int(h * 0.34)
f = ImageFont.truetype('C:/Windows/Fonts/msyhbd.ttc', fs)
bb = d.textbbox((0, 0), label, font=f)
tw = bb[2] - bb[0]
x = cx + r + 30
y = (h - fs) // 2 - bb[1] // 2
d.text((x, y), label, font=f, fill=(244, 251, 255, 255),
       stroke_width=1, stroke_fill=(16, 58, 102, 200))

grad.save(os.path.join(ROOT, rel))
# 四角必须透明
chk = grad.getpixel((0, 0))
print('重画按钮完成，左上角像素:', chk, '(应为透明)')
grad.thumbnail((600, 600)); grad.save('_uitools/btn_fixed_zoom.png')

# ---- 2. 关闭运行时按钮镜像 ----
script = os.path.join(ROOT, 'Assets/_Content/Scripts/Reskin/SnowPeakNamesReskin.cs')
s = open(script, encoding='utf-8').read()
s = s.replace('if (!_mirrorApplied) { ApplyButtonMirror(); _mirrorApplied = true; }',
              '// 按钮镜像已关闭：镜像会把 baked 文字一起翻转导致倒字\n            // if (!_mirrorApplied) { ApplyButtonMirror(); _mirrorApplied = true; }')
open(script, 'w', encoding='utf-8').write(s)
print('已关闭运行时按钮镜像')
