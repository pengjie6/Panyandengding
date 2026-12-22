# -*- coding: utf-8 -*-
"""为 ThirdParty 的 5 张蓝色 HC 通用素材画暖色替换图（放 _Content/2D/Sprites）。
用原图 alpha 遮罩保留形状，蓝色系像素 -> 暖橙系（保留明暗层次）。不改 ThirdParty。
"""
import os, glob
import numpy as np
from PIL import Image

SRC = "Assets/ThirdParty/HC_StarterPack/UI sprites"
DST = "Assets/_Content/2D/Sprites"

# (原文件名, 新文件名) — 用 COLOR 模式映射
PAIRS = [
 ("Backgrounds/HC_TitleBackgrounds01.png", "Tanmi_TitleBackground.png"),
 ("Buttons/HC_Button04.png", "Tanmi_Button04.png"),
 ("Buttons/HC_Button04_Outline.png", "Tanmi_Button04_Outline.png"),
 ("Buttons/HC_Button03_hardshadow.png", "Tanmi_Button03_HardShadow.png"),
 ("SimpleShapes/HC_VerticalGradient.png", "Tanmi_VerticalGradient.png"),
]

def blue_to_warm(im):
    """把蓝色系像素映射到暖橙系，保留亮度层次与 alpha。"""
    a = np.asarray(im.convert("RGBA")).copy()
    rgb = a[:,:,:3].astype(np.float32)
    # 用亮度(luma)做新的暖橙渐变：暗->深橙棕, 亮->奶油黄
    luma = (rgb[:,:,0]*0.299 + rgb[:,:,1]*0.587 + rgb[:,:,2]*0.114)/255.0
    # 归一化到 0-1 的合理范围（原蓝色 luma 多在 0.2-0.9）
    t = np.clip((luma-0.1)/0.8, 0, 1)
    # 暗部 (150,70,30) -> 亮部 (255,215,130)
    dark = np.array([150,70,30], dtype=np.float32)
    light = np.array([255,215,130], dtype=np.float32)
    new = dark[None,None,:] + (light-dark)[None,None,:]*t[:,:,None]
    a[:,:,:3] = np.clip(new,0,255).astype(np.uint8)
    return Image.fromarray(a,"RGBA")

for rel, newname in PAIRS:
    src = os.path.join(SRC, rel)
    im = Image.open(src)
    out = blue_to_warm(im)
    out.save(os.path.join(DST, newname))
    print("saved", newname, out.size)
print("DONE")
