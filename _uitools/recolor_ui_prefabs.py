# -*- coding: utf-8 -*-
"""把 6 个与望川分支相同的 UI prefab 配色改成暖橙卡通风。
只改 m_Color 数值，结构/guid/引用不变。"""
import os, re

BASE = "Assets/_Content/Prefab/UI/"
files = ["View - BonusBoxes.prefab","View - CheatsUi.prefab","View - CurrentMoney.prefab",
         "View - Loading.prefab","View - ShopButton.prefab","View - UIShop.prefab"]

# 旧主题色 -> 暖橙卡通色（按 RGB 精确匹配，保留 alpha）
# 深绿系 -> 暖橙/深橙；深蓝系 -> 深可可棕/暖褐；浅蓝 -> 奶油白
COLORMAP = {
 # 深绿 -> 暖橙
 "0.08, g: 0.4, b: 0.34":   "1, g: 0.62, b: 0.22",
 "0.06, g: 0.4, b: 0.36":   "1, g: 0.55, b: 0.18",
 "0.06, g: 0.4, b: 0.34":   "1, g: 0.58, b: 0.20",
 "0.08, g: 0.36, b: 0.32":  "1, g: 0.5, b: 0.16",
 "0.05, g: 0.24, b: 0.22":  "0.75, g: 0.32, b: 0.1",
 # 深蓝/藏青 -> 深可可棕/暖褐
 "0.1, g: 0.1, b: 0.24":    "0.36, g: 0.2, b: 0.12",
 "0.09, g: 0.08, b: 0.2":   "0.32, g: 0.18, b: 0.12",
 "0.11, g: 0.1, b: 0.26":   "0.4, g: 0.23, b: 0.14",
 # 浅蓝/亮蓝 -> 奶油白/暖白
 "0.86, g: 0.88, b: 1":     "1, g: 0.95, b: 0.85",
 "0.86, g: 0.88, b: 0.74":  "1, g: 0.95, b: 0.85",
 "0.6666666, g: 0.99290115, b: 1": "1, g: 0.92, b: 0.7",
}

for f in files:
    p = BASE + f
    t = open(p, encoding="utf-8", newline="").read()
    total = 0
    for old, new in COLORMAP.items():
        pat = "m_Color: {r: " + old
        n = t.count(pat)
        if n:
            t = t.replace(pat, "m_Color: {r: " + new)
            total += n
    open(p, "w", encoding="utf-8", newline="").write(t)
    print(f"{f}: 改色 {total} 处")
print("DONE")
