# -*- coding: utf-8 -*-
"""换掉游戏内角色的外观配色（默认皮肤 DEFAULT）。

事实核查：角色是 3D 蒙皮模型（Char_Full.fbx + PuppetMaster 布娃娃），
材质在 `_Content/Prefab/CharacterSkins/Default/`，五个部位全是 **URP Lit 纯色**
（`_BaseMap` 的 m_Texture 都是 fileID 0，一张贴图都没有）。所以「换贴图」
实际能做到、也最安全的做法是换材质配色 —— 不动 UV、不动网格、不会破面。

项目是 Linear 色彩空间（m_ActiveColorSpace: 1），材质里存的 _BaseColor 是
**线性值**，所以这里把想要的 sRGB 颜色先转成线性再写。

新配色（攀登者）：
    Torso  上衣  岳青绿   #21796E
    Jeans  长裤  岩褐     #706044
    Body   皮肤  暖棕     #DE9E70
    Sneaker_01   焦橙     #ED852E
    Sneaker_02   深棕     #33261C
"""
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SKIN_DIR = os.path.join(ROOT, "Assets/_Content/Prefab/CharacterSkins/Default")


def s2l(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def srgb_hex(h):
    h = h.lstrip("#")
    return [int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]


TARGETS = {
    "Skin_Torso_DEFAULT.mat":      "#21796E",   # 岳青绿上衣
    "Skin_Jeans_DEFAULT.mat":      "#706044",   # 岩褐长裤
    "Skin_Body_DEFAULT.mat":       "#DE9E70",   # 暖棕肤色
    "Skin_Sneaker_01_DEFAULT.mat": "#ED852E",   # 焦橙登山鞋
    "Skin_Sneaker_02_DEFAULT.mat": "#33261C",   # 深棕鞋底
}


def main():
    for name, hexcol in TARGETS.items():
        path = os.path.join(SKIN_DIR, name)
        if not os.path.exists(path):
            print("  MISSING", name)
            continue
        rgb = srgb_hex(hexcol)
        lin = [round(s2l(c), 8) for c in rgb]
        txt = open(path, encoding="utf-8").read()
        orig = txt

        # 只改第一个 _BaseColor（URP Lit 的主色），保留 a
        txt = re.sub(
            r"(- _BaseColor: \{r: )[\d.]+(, g: )[\d.]+(, b: )[\d.]+",
            lambda m: "%s%s%s%s%s%s" % (m.group(1), lin[0], m.group(2), lin[1], m.group(3), lin[2]),
            txt, count=1)

        if txt != orig:
            open(path, "w", encoding="utf-8", newline="\n").write(txt)
            print("  %-30s -> %s  linear=(%.4f, %.4f, %.4f)" % (name, hexcol, *lin))
        else:
            print("  %-30s 未改动（没找到 _BaseColor）" % name)


if __name__ == "__main__":
    main()
