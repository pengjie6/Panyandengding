# -*- coding: utf-8 -*-
"""修复被整块填色抹掉图案的按钮：按原图 3 色精确映射，保留图案/文字细节。
深绿底(56,122,78) -> 暖橙底   |  浅绿白图案(184,198,168) -> 奶油白  |  黄点缀(246,224,94) -> 金橙
"""
import os
from PIL import Image

BK = "_Backup/探秘突破障碍_Q版卡通化前_20261221_100620"

# 原色 -> 新色（卡通暖阳配色）
MAP = {
    (56,122,78):   (255,165,70),    # 深绿底 -> 暖橙
    (184,198,168): (255,245,215),   # 浅绿白图案/文字 -> 奶油白
    (246,224,94):  (255,205,70),    # 黄点缀 -> 金橙
}

def map_color(c):
    r,g,b = c[:3]
    # 精确匹配已知色
    if (r,g,b) in MAP: return MAP[(r,g,b)]
    # 接近浅绿白（图案抗锯齿）-> 奶油白
    if r>150 and g>160 and b>140: return (255,245,215)
    # 接近黄（点缀抗锯齿）-> 金橙
    if r>200 and g>190 and b<130: return (255,205,70)
    # 接近深绿底（抗锯齿）-> 暖橙
    if g>r and g>b and r<120: return (255,165,70)
    # 浅蓝白抗锯齿（文字边缘）-> 奶油白
    if r>180 and g>190 and b>200: return (255,245,215)
    return (255,175,85)  # 兜底暖橙

def fix(fname):
    src=os.path.join(BK,"Assets/AdSDK/Resources",fname)
    dst="Assets/AdSDK/Resources/"+fname
    im=Image.open(src).convert("RGBA")
    px=im.load()
    for y in range(im.height):
        for x in range(im.width):
            r,g,b,a=px[x,y]
            if a<5: continue
            nr,ng,nb=map_color((r,g,b))
            px[x,y]=(nr,ng,nb,a)
    im.save(dst)
    print("fixed",fname,im.size)

for f in ["修改侧边栏按钮图标6.png","修改侧边栏按钮图标 (1).png","领取按钮.png"]:
    fix(f)
print("DONE")
