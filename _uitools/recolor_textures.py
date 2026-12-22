# -*- coding: utf-8 -*-
"""重画真正决定外观的 3D 贴图（材质颜色乘贴图，改颜色没用必须改贴图）。
- TEX_Cliff_Rock.png 1024x1024：冰蓝雪层 -> 暖奶油石块 + 藤绿苔藓（保留横条纹结构）
- TEX_Outfit_Detail.png 256x256：蓝色渐变 -> 暖橙探险装渐变
- TEX_Rope.png 1024x1024：-> 藤绿绳
- KeyTEX.png 32x16：-> 金橙钥匙
"""
import numpy as np
from PIL import Image, ImageDraw
import random
random.seed(1221)

# ===== 1) 墙贴图：暖奶油石块 + 藤绿苔藓横纹 =====
def cliff_rock():
    W=H=1024
    arr=np.zeros((H,W,3),dtype=np.float32)
    # 6 条横带（岩层），暖奶油色系明暗交替
    band_colors=[(250,232,196),(238,214,176),(252,236,205),(230,205,170),(246,225,188),(236,210,172)]
    nb=6; bh=H//nb
    for y in range(H):
        bi=min(y//bh,nb-1)
        base=band_colors[bi]
        # 带内轻微渐变
        t=(y%bh)/bh
        c=[base[i]*(1-0.06*t) for i in range(3)]
        arr[y,:,:]=c
    # 带边界深一点的缝（藤绿灰）
    for i in range(1,nb):
        y=i*bh
        for dy in range(-2,3):
            yy=min(H-1,max(0,y+dy))
            k=1-0.18*abs(dy)/3
            arr[yy,:,:]*=k
    # 裂纹线段（保留原图细裂线感，改暖灰）
    img=Image.fromarray(np.clip(arr,0,255).astype(np.uint8),'RGB')
    d=ImageDraw.Draw(img,'RGBA')
    for _ in range(90):
        x=random.randint(0,W); y=random.randint(0,H)
        L=random.randint(12,50); ang=random.uniform(0,6.28)
        x2=x+L*np.cos(ang); y2=y+L*np.sin(ang)
        d.line([(x,y),(x2,y2)],fill=(180,150,105,90),width=1)
    # 苔藓点（藤绿）
    for _ in range(60):
        x=random.randint(0,W); y=random.randint(0,H); r=random.randint(3,14)
        d.ellipse([x-r,y-r,x+r,y+r],fill=(95,175,115,45))
    img.save('Assets/_Content/Models/Props/Obstacles/TEX_Cliff_Rock.png')
    print('saved TEX_Cliff_Rock.png',img.size)

# ===== 2) 主角服装贴图：暖橙渐变 =====
def outfit_detail():
    W=H=256
    arr=np.zeros((H,W,3),dtype=np.float32)
    top=(255,190,110); bot=(230,120,50)
    for y in range(H):
        t=y/(H-1)
        arr[y,:,:]=[top[i]+(bot[i]-top[i])*t for i in range(3)]
    Image.fromarray(arr.astype(np.uint8),'RGB').save('Assets/_Content/Prefab/CharacterSkins/WangChuan/TEX_Outfit_Detail.png')
    print('saved TEX_Outfit_Detail.png',(W,H))

# ===== 3) 绳子贴图：藤绿 =====
def rope():
    p='Assets/_Content/2D/Textures/TEX_Rope.png'
    im=Image.open(p).convert('RGBA')
    a=np.asarray(im).copy()
    rgb=a[:,:,:3].astype(np.float32)
    # 原贴图按亮度映射为藤绿深浅
    lum=rgb.mean(axis=2)
    t=np.clip(lum/255.0,0,1)
    a[:,:,0]=(70+60*t).astype(np.uint8)
    a[:,:,1]=(150+70*t).astype(np.uint8)
    a[:,:,2]=(85+50*t).astype(np.uint8)
    Image.fromarray(a,'RGBA').save(p)
    print('saved TEX_Rope.png',im.size)

# ===== 4) 钥匙贴图：金橙 =====
def keytex():
    p='Assets/_Content/Models/Props/Items/KeyTEX.png'
    im=Image.open(p).convert('RGBA')
    a=np.asarray(im).copy()
    rgb=a[:,:,:3].astype(np.float32)
    lum=rgb.mean(axis=2); t=np.clip(lum/255.0,0,1)
    a[:,:,0]=(230+25*t).astype(np.uint8)
    a[:,:,1]=(160+50*t).astype(np.uint8)
    a[:,:,2]=(50+40*t).astype(np.uint8)
    Image.fromarray(a,'RGBA').save(p)
    print('saved KeyTEX.png',im.size)

if __name__=='__main__':
    cliff_rock(); outfit_detail(); rope(); keytex()
    print('TEXTURES DONE')
