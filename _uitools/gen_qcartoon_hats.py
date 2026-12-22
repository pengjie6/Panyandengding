# -*- coding: utf-8 -*-
"""Q版卡通帽子 6 顶：保留原图轮廓（梯形帽身 + 顶部特征），暖阳金橙+翠绿卡通风。
透明底，512x512，GUID 不变。"""
from PIL import Image, ImageDraw
import random
random.seed(61)

BROWN=(58,42,30); ORANGE=(255,177,60); ORANGE_D=(232,138,34)
CREAM=(255,233,168); GREEN=(63,191,111); GREEN_D=(35,145,80)
GREEN_LT=(138,224,160); PINK=(255,150,150); SKY=(140,214,250)
PURPLE=(170,130,220); WHITE=(255,255,255)

def hat_base(d, body):
    """梯形帽身（原图轮廓）：上窄下宽 + 帽檐外扩"""
    # 帽檐（底部外扩椭圆）
    d.ellipse([92, 330, 420, 420], fill=ORANGE_D, outline=BROWN, width=9)
    # 梯形帽身
    d.polygon([(178, 218), (334, 218), (392, 348), (120, 348)], fill=body, outline=BROWN, width=9)
    # 帽身横向装饰带
    d.line([(150, 300), (362, 300)], fill=CREAM, width=12)
    d.line([(150, 300), (362, 300)], fill=BROWN, width=3)

def make(name, kind):
    S=512
    img=Image.new("RGBA",(S,S),(0,0,0,0)); d=ImageDraw.Draw(img)
    # 淡淡的原图圆形轮廓（浅奶油，保持与原图一致的圆环感）
    d.ellipse([44,44,S-44,S-44], fill=(255,248,220,26), outline=(255,240,200,90), width=6)

    if kind=="cat":
        # 猫耳（两只尖角，对应原图）
        d.polygon([(150,224),(196,96),(232,206)], fill=ORANGE, outline=BROWN, width=9)
        d.polygon([(280,206),(316,96),(362,224)], fill=ORANGE, outline=BROWN, width=9)
        d.polygon([(168,206),(196,124),(216,198)], fill=PINK, outline=BROWN, width=4)
        d.polygon([(296,198),(316,124),(344,206)], fill=PINK, outline=BROWN, width=4)
        hat_base(d, ORANGE)
    elif kind=="dino":
        # 恐龙背鳍/角
        for x,h in [(180,120),(256,150),(332,120)]:
            d.polygon([(x-30,220),(x,220-h),(x+30,220)], fill=GREEN, outline=BROWN, width=7)
        hat_base(d, GREEN)
        # 图腾纹
        for yy in (250,275):
            d.line([(168,yy),(344,yy)], fill=CREAM, width=5)
    elif kind=="mouse":
        # 大圆耳
        d.ellipse([70,110,206,250], fill=PINK, outline=BROWN, width=9)
        d.ellipse([306,110,442,250], fill=PINK, outline=BROWN, width=9)
        d.ellipse([100,140,176,216], fill=(255,190,190), outline=BROWN, width=4)
        d.ellipse([336,140,412,216], fill=(255,190,190), outline=BROWN, width=4)
        hat_base(d, PURPLE)
    elif kind=="panda":
        d.ellipse([100,116,180,196], fill=BROWN, outline=BROWN, width=6)
        d.ellipse([332,116,412,196], fill=BROWN, outline=BROWN, width=6)
        hat_base(d, WHITE)
    elif kind=="rooster":
        # 鸡冠 + 萤火灯
        for x in (170,220,270,320):
            d.ellipse([x-22,120,x+22,196], fill=ORANGE, outline=BROWN, width=6)
        d.ellipse([232,86,280,134], fill=CREAM, outline=BROWN, width=6)  # 萤火灯
        hat_base(d, ORANGE)
    else:  # default 探险帽
        # 顶部圆帽冠
        d.ellipse([168,130,344,240], fill=ORANGE, outline=BROWN, width=9)
        hat_base(d, ORANGE_D)
        # 探险帽饰带扣
        d.rounded_rectangle([232,286,280,314], radius=8, fill=GREEN, outline=BROWN, width=5)

    img.save("Assets/_Content/2D/Icons/"+name)
    print("saved", name)

for n,k in [("Hat_CAT.png","cat"),("Hat_DINO.png","dino"),("Hat_DEFAULT.png","default"),
            ("Hat_MOUSE.png","mouse"),("Hat_PANDA.png","panda"),("Hat_ROOSTER.png","rooster")]:
    make(n,k)
print("HATS DONE")
