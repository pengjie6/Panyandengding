# -*- coding: utf-8 -*-
"""墙/障碍 + 主角皮肤 改 Q版卡通配色（暖阳金橙+翠绿）。
只改 _Color/_BaseColor 数值，保留明暗层次，不动 shader/模型/玩法。"""
import os, re, glob

BASE = "D:/unitystudy/project/攀岩登顶/"

def set_mat_color(path, rgb, also_color=True):
    """替换材质里 _BaseColor(及可选_Color) 的 rgb，保留 a 和结构。"""
    if not os.path.exists(path):
        return False
    t = open(path, encoding="utf-8", newline="").read()
    def repl(m):
        return "_BaseColor: {r: %.6f, g: %.6f, b: %.6f, a: %s}" % (rgb[0],rgb[1],rgb[2],m.group(4))
    t2, n = re.subn(r"_BaseColor: \{r: ([\d.]+), g: ([\d.]+), b: ([\d.]+), a: ([\d.]+)\}", repl, t)
    if also_color:
        def repl2(m):
            return "_Color: {r: %.6f, g: %.6f, b: %.6f, a: %s}" % (rgb[0],rgb[1],rgb[2],m.group(4))
        t2 = re.sub(r"_Color: \{r: ([\d.]+), g: ([\d.]+), b: ([\d.]+), a: ([\d.]+)\}", repl2, t2)
    if n:
        open(path,"w",encoding="utf-8",newline="").write(t2)
    return n>0

def rgb255(*c): return tuple(x/255.0 for x in c)

# ========== 1) 墙/障碍/岩石：暖橙奶油石块 ==========
# 攀爬点 White/White2/Orange/Yellow -> 金橙/奶油层次
wall = {
 "Assets/_Content/Models/Props/WallGrabs/White.mat":   rgb255(255,205,120),  # 奶油金（主攀爬面）
 "Assets/_Content/Models/Props/WallGrabs/White2.mat":  rgb255(235,168,70),   # 暖橙（次级面）
 "Assets/_Content/Models/Props/WallGrabs/Orange.mat":  rgb255(255,150,55),   # 蜜橙（攀爬点，脚本也改这个色）
 "Assets/_Content/Models/Props/WallGrabs/Yellow.mat":  rgb255(255,214,90),   # 柠檬黄
 # 障碍墙体 Wall01/02 -> 奶油石块（浅暖白），藤绿点缀用不同明度
 "Assets/_Content/Models/Props/Obstacles/Wall01.mat":  rgb255(245,222,180),  # 奶油石块亮
 "Assets/_Content/Models/Props/Obstacles/Wall01 1.mat":rgb255(232,205,158),  # 奶油石块中
 "Assets/_Content/Models/Props/Obstacles/Wall01 2.mat":rgb255(250,230,195),  # 奶油石块亮2
 "Assets/_Content/Models/Props/Obstacles/Wall02.mat":  rgb255(238,212,168),  # 奶油石块
 # 环境岩石 -> 暖灰奶油
 "Assets/_Content/Models/Props/Environment/Rock.mat":  rgb255(222,196,150),
 "Assets/_Content/Models/Props/Items/Coin.mat":        rgb255(255,190,60),   # 金币金橙
 "Assets/_Content/Models/Props/Items/Key.mat":         rgb255(255,205,90),
 "Assets/_Content/Models/Props/Ropes/Rope.mat":        rgb255(95,180,105),   # 藤绿绳
}
for p,c in wall.items():
    ok=set_mat_color(BASE+p,c)
    print(("OK  " if ok else "MISS"), p)

# ========== 2) 主角 6 套皮肤：每套一个卡通主色 ==========
# 方案: Body=主色(浅) Torso=主色(深) Jeans=对比色 Sneaker=深/亮点
skins = {
 "CAT":     {"body":(255,170,110),"torso":(240,120,60), "jeans":(70,150,110),"sh1":(255,205,140),"sh2":(210,90,45)},
 "DINO":    {"body":(120,215,140),"torso":(55,165,95),  "jeans":(255,185,80), "sh1":(150,230,165),"sh2":(35,130,70)},
 "MOUSE":   {"body":(255,180,200),"torso":(235,120,165),"jeans":(120,170,230),"sh1":(255,205,220),"sh2":(200,80,130)},
 "PANDA":   {"body":(150,225,215),"torso":(60,175,165), "jeans":(255,190,90), "sh1":(180,240,230),"sh2":(40,140,135)},
 "ROOSTER": {"body":(255,220,110),"torso":(240,165,45), "jeans":(95,180,120),"sh1":(255,235,150),"sh2":(205,120,30)},
 "DEFAULT": {"body":(150,205,250),"torso":(70,145,220),"jeans":(255,185,80), "sh1":(185,225,255),"sh2":(45,105,185)},
}
for skin,cols in skins.items():
    d=f"Assets/_Content/Prefab/CharacterSkins/{skin}/Skin_"
    mapping={
      f"{d}Body_{skin}.mat":cols["body"],
      f"{d}Torso_{skin}.mat":cols["torso"],
      f"{d}Jeans_{skin}.mat":cols["jeans"],
      f"{d}Sneaker_01_{skin}.mat":cols["sh1"],
      f"{d}Sneaker_02_{skin}.mat":cols["sh2"],
    }
    for p,c in mapping.items():
        ok=set_mat_color(BASE+p,rgb255(*c))
        if not ok: print("MISS",p)
    print("OK   皮肤",skin)

# WangChuan 套 -> 暖橙探险装
wc={"WC_Tshirt.mat":(255,160,70),"WC_Jeans.mat":(70,150,110),
    "WC_Shoe.mat":(210,100,50),"WC_Sole.mat":(250,235,210)}
for f,c in wc.items():
    p=f"Assets/_Content/Prefab/CharacterSkins/WangChuan/{f}"
    ok=set_mat_color(BASE+p,rgb255(*c))
    print(("OK  " if ok else "MISS"),"WC",f)

# ========== 3) ProtoMaterials（可能作为关卡原型材质）暖色 ==========
proto={
 "Blue.mat":(120,195,245), "Blue_light.mat":(180,225,255),
 "Green.mat":(110,210,140), "Orange.mat":(255,165,70),
 "Red.mat":(245,120,110), "Yellow.mat":(255,215,90), "Border.mat":(255,205,130),
}
for f,c in proto.items():
    p=f"Assets/_Content/Materils/ProtoMaterials/{f}"
    ok=set_mat_color(BASE+p,rgb255(*c))
    print(("OK  " if ok else "MISS"),"proto",f)

print("ALL DONE")
