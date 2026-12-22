# -*- coding: utf-8 -*-
"""重绘侧边栏关闭按钮 close (2).png：基于 Q 版卡通化前的原图（有叉叉），
把绿底改成当前暖色主题（深可可棕圆角底 + 奶油白叉叉 + 金橙光点）。
尺寸/alpha 布局/GUID 保持不变。原图备份：_uitools/backup_text_overlay_20261221/
"""
from PIL import Image

SRC = r"_Backup/探秘突破障碍_Q版卡通化前_20261221_100620/Assets/AdSDK/Resources/close (2).png"
DST = "Assets/AdSDK/Resources/close (2).png"

# 当前主题色板
COCOA = (58, 42, 30)        # 深可可棕（圆底）
COCOA_LT = (92, 68, 48)     # 略亮棕（描边层次）
CREAM = (255, 244, 214)     # 奶油白（叉叉）
GOLD = (255, 177, 60)       # 金橙（光点）

im = Image.open(SRC).convert("RGBA")
px = im.load()
w, h = im.size

for y in range(h):
    for x in range(w):
        r, g, b, a = px[x, y]
        if a < 10:
            continue
        # 米白叉叉 (184,198,168) -> 奶油白
        if r > 150 and g > 150 and b > 130:
            px[x, y] = (CREAM[0], CREAM[1], CREAM[2], a)
        # 黄光点 (246,224,94) -> 金橙
        elif r > 200 and g > 180 and b < 140:
            px[x, y] = (GOLD[0], GOLD[1], GOLD[2], a)
        # 绿底 (56,122,78) -> 可可棕（保留明暗层次）
        else:
            # 用原绿色亮度做轻微层次：g 在 100~140 之间
            k = max(0.0, min(1.0, (g - 90) / 60.0))
            cr = int(COCOA[0] + (COCOA_LT[0] - COCOA[0]) * k)
            cg = int(COCOA[1] + (COCOA_LT[1] - COCOA[1]) * k)
            cb = int(COCOA[2] + (COCOA_LT[2] - COCOA[2]) * k)
            px[x, y] = (cr, cg, cb, a)

im.save(DST)
print("saved", DST, im.size)
