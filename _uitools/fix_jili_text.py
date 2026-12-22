# -*- coding: utf-8 -*-
"""把 jiliBtn 图上烘焙的旧文字"看广告领冰晶"改成"看广告领藤晶"（新主题）。
保持原图位置/大小/配色，只换"冰"->"藤"两字，其余不动以最大程度保留字形。"""
from PIL import Image, ImageDraw, ImageFont

P = "Assets/AdSDK/Resources/修改侧边栏按钮图标 (1).png"
FONT = "C:/Windows/Fonts/msyhbd.ttc"
CREAM = (255,245,215,255)
ORANGE = (255,165,70,255)

im = Image.open(P).convert("RGBA")
d = ImageDraw.Draw(im)

# 文字区 bbox: x52-811, y173-278 (7字)
# "看广告领冰晶" 每字约 108px。要改的是第6字"冰"(索引5) 和保留"晶"
# 但"冰"->"藤"字形宽度不同，采用整行重绘更整齐
text = "看广告领藤晶"
f = None
for size in range(110, 70, -2):
    ft = ImageFont.truetype(FONT, size)
    bb = d.textbbox((0,0), text, font=ft)
    w = bb[2]-bb[0]; h = bb[3]-bb[1]
    if w <= 770:
        f = ft; break
if f is None: f = ImageFont.truetype(FONT, 72)

bb = d.textbbox((0,0), text, font=f)
w = bb[2]-bb[0]; h = bb[3]-bb[1]
# 原文字中心
cx = (52+811)/2; cy = (173+278)/2
x = cx - w/2 - bb[0]
y = cy - h/2 - bb[1]

# 先把原文字区域擦成暖橙底（用底色覆盖）
d.rectangle([44, 165, 819, 286], fill=ORANGE)
# 重画文字：奶油白 + 轻微描边（模拟原图粗体）
d.text((x, y), text, font=f, fill=CREAM, stroke_width=2, stroke_fill=(255,225,160,255))

im.save(P)
print("recolored text:", text, "font size used")
