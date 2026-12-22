# -*- coding: utf-8 -*-
"""Q版卡通风图标批量重画：读取原图 alpha 遮罩（保留精确轮廓），
内部换暖阳金橙+翠绿卡通渐变 + 深可可描边 + 高光，尺寸不变。
覆盖 Sprites15 / 2D根3 / GUI Kit两套白名单 / AdSDK UI18。
"""
import os, glob
import numpy as np
from PIL import Image, ImageFilter

BK = "_Backup/探秘突破障碍_Q版卡通化前_20261221_100620"

ORANGE=(255,177,60); ORANGE_D=(232,138,34); GOLD=(255,200,80)
CREAM=(255,233,168); CREAM_LT=(255,248,220)
GREEN=(63,191,111); GREEN_D=(35,145,80); GREEN_LT=(138,224,160)
BROWN=(58,42,30); SKY=(140,214,250); PINK=(255,150,150); PURPLE=(170,130,220)

# 每个图标的配色（顶色, 底色, 描边）—— 统一卡通风，按类别分色
def palette_for(path):
    n = os.path.basename(path).lower()
    if "gem" in n: return GREEN_LT, GREEN_D, BROWN        # 水晶 -> 翠绿宝晶
    if "gift" in n: return ORANGE, ORANGE_D, BROWN        # 礼盒 -> 暖橙礼盒
    if "gold" in n or "glod" in n or "coin" in n: return GOLD, ORANGE_D, BROWN  # 金币 -> 金橙古币
    if "key" in n: return CREAM, ORANGE, BROWN            # 钥匙 -> 金铜钥匙
    if "pass" in n: return GREEN, GREEN_D, BROWN          # 通行证 -> 翠绿
    if "chest" in n: return ORANGE, GREEN_D, BROWN        # 宝箱 -> 橙绿
    if "frame" in n or "border" in n: return CREAM_LT, GREEN, BROWN  # 边框 -> 奶油藤框
    if "button" in n or "btn" in n or "按钮" in n: return ORANGE, ORANGE_D, BROWN
    if "panel" in n or "底板" in n or "侧边" in n: return CREAM_LT, GREEN, BROWN
    if "coin" in n: return GOLD, ORANGE_D, BROWN
    return ORANGE, GREEN, BROWN   # 默认暖橙+绿

def recolor(path):
    src = os.path.join(BK, path)
    if not os.path.exists(src):
        return False
    im = Image.open(src).convert("RGBA")
    alpha = im.getchannel("A")
    a = np.asarray(alpha).astype(np.float32)/255.0
    if a.max() < 0.02:
        return False
    W,H = im.size
    top, bot, edge = palette_for(path)

    # 竖直渐变填充
    yy = np.linspace(0,1,H).reshape(H,1)
    grad = np.zeros((H,W,3), dtype=np.float32)
    for c in range(3):
        grad[:,:,c] = top[c]*(1-yy) + bot[c]*yy

    # 高光：左上到中部的柔光
    Y,X = np.mgrid[0:H,0:W]
    hl = np.clip(1.0 - ((X-W*0.32)/(W*0.7))**2 - ((Y-H*0.28)/(H*0.6))**2, 0, 1)*0.28
    for c in range(3):
        grad[:,:,c] = np.clip(grad[:,:,c] + hl*(255-grad[:,:,c]), 0, 255)

    # 描边：alpha 膨胀减原 alpha
    am = np.asarray(alpha)
    dil = np.asarray(alpha.filter(ImageFilter.MaxFilter(5)))
    outline = np.clip(dil.astype(int)-am.astype(int), 0, 255)
    out_rgb = np.zeros((H,W,4), dtype=np.uint8)
    out_rgb[:,:,:3] = grad.astype(np.uint8)
    out_rgb[:,:,3] = am
    out = Image.fromarray(out_rgb, "RGBA")
    # 叠加描边（在 alpha 边缘外侧画深色）
    edge_rgba = np.zeros((H,W,4), dtype=np.uint8)
    edge_rgba[:,:,:3] = edge; edge_rgba[:,:,3] = outline
    out.alpha_composite(Image.fromarray(edge_rgba,"RGBA"))
    out.save(path)
    return True

# 1) Sprites 15
sprites = ['Icon_ImageIcon_GemGold','Icon_ImageIcon_Gift_Blue','Icon_ImageIcon_Gift_Purple',
 'Icon_ImageIcon_Glod01_l','Icon_ImageIcon_Glod01_l_d','Icon_ImageIcon_Glod01_s','Icon_ImageIcon_Glod02',
 'Icon_Key_Gold','Icon_Reward_Pass_gold','Icon_ShopIcon_Gold0','Icon_ShopIcon_Gold1','Icon_ShopIcon_Gold2',
 'Icon_ShopIcon_Gold3','Icon_ShopIcon_Gold4','Icon_ShopIcon_SpecialChest']
# 2) 2D 根 3
root3 = ['HC_CircleInnerFade_02.png','HC_CircleStretched_upward.png','LoadingIcon.png']
paths = ['Assets/_Content/2D/Sprites/'+n+'.png' for n in sprites] + ['Assets/_Content/2D/'+n for n in root3]
# 3) GUI Kit 两套白名单
for base in ['Assets/GUI PRO Kit - Simple Casual/Sprite/Component','Assets/ThirdParty/GUI PRO Kit - Simple Casual/Sprite/Component']:
    for pat in ['Frame/**/*.png','Icon_ItemIcons_(x2)/**/*.png','Icon_ItemIcons_(x2)/*.png']:
        paths += glob.glob(base+'/'+pat, recursive=True)
# 4) AdSDK UI 18（排除豁免）
excl={'ima1.png','ima2.png','logo.png','登峰踏破难关cbl.png','雪落无声闯关600.png'}
for f in os.listdir('Assets/AdSDK/Resources'):
    if f.lower().endswith('.png') and f not in excl:
        paths.append('Assets/AdSDK/Resources/'+f)

paths = sorted(set(paths))
ok=0; miss=0
for p in paths:
    if recolor(p): ok+=1
    else: miss+=1
print("重画:",ok,"  跳过(备份缺失):",miss)
