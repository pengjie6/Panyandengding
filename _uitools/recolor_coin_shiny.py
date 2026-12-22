# -*- coding: utf-8 -*-
"""把 HC_CoinIconShiny.png（蓝色水晶币）重上色为 Q 版金橙金币风。
只调整蓝色系像素的色相到暖金橙，保留形状/alpha/高光，GUID 与尺寸不变。
原图已备份：_uitools/backup_coinshiny_20261221/
"""
from PIL import Image
import colorsys

SRC = "Assets/ThirdParty/HC_StarterPack/UI sprites/Currency/HC_CoinIconShiny.png"

# 目标色板：暖阳金橙 + 深可可描边
TARGET_HUE = 33 / 360.0        # 金橙色相
DARK_TARGET = (58, 42, 30)     # 深可可描边色

img = Image.open(SRC).convert("RGBA")
px = img.load()
w, h = img.size

for y in range(h):
    for x in range(w):
        r, g, b, a = px[x, y]
        if a == 0:
            continue
        hh, ss, vv = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
        hue_deg = hh * 360
        # 蓝色系（含深蓝描边/浅蓝高光环）才处理
        if 180 <= hue_deg <= 260:
            if vv < 0.35:
                # 很暗的描边像素 → 深可可棕
                nr, ng, nb = DARK_TARGET
                # 保留一点原明暗层次
                k = vv / 0.35
                nr, ng, nb = int(nr * k + 255 * (1 - k) * 0.15), int(ng * k + 233 * (1 - k) * 0.1), int(nb * k)
                px[x, y] = (min(nr, 255), min(ng, 255), min(nb, 255), a)
            else:
                # 蓝色主体 → 明亮金橙，大幅提饱和提亮，做出暖阳币面
                new_v = min(1.0, vv * 1.15 + 0.14)
                nr, ng, nb = colorsys.hsv_to_rgb(TARGET_HUE, max(ss * 1.6, 0.82), new_v)
                # 高亮区（浅蓝高光环）偏奶油黄，更有 Q 版光泽
                if vv > 0.8:
                    nr, ng, nb = colorsys.hsv_to_rgb(46 / 360.0, 0.55, new_v)
                px[x, y] = (int(nr * 255), int(ng * 255), int(nb * 255), a)
        # 白色/非蓝色像素（钻石高光等）保持不变

img.save(SRC)
print("recolored", SRC, img.size)
