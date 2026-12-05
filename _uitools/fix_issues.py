# -*- coding: utf-8 -*-
"""精准修复换皮后的问题：
   1) baked 文字按钮重写（领取岳晶 -> 领取冰晶；菜单图标6 恢复为菜单图标）
   2) 所有图标恢复原 alpha 形状（去掉误画的椭圆描边）
   3) TEX_Rope 恢复不透明 alpha
   4) 功能性渐变/阴影图恢复原 alpha 但染冰蓝色
   铁律：只覆盖图片本体，.meta 不动；ima1/ima2 不动。
"""
import os, json
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
BAK = os.path.join(ROOT, '_bak_ui_20261205')
FONT_BOLD = 'C:/Windows/Fonts/msyhbd.ttc'

ICE_DEEP = (16, 58, 102)
ICE_MID = (46, 122, 181)
ICE_LIGHT = (126, 200, 236)
SNOW = (244, 251, 255)


def recolor_keep_alpha(path, top, bottom):
    """保留原 alpha 轮廓与透明渐变，只重填 RGB 为雪山渐变。"""
    full = os.path.join(ROOT, path)
    bak = os.path.join(BAK, path)
    im = Image.open(bak).convert('RGBA')
    orig_mode = Image.open(bak).mode
    w, h = im.size
    a = im.getchannel('A')  # 原 alpha 完全保留

    grad = Image.new('RGBA', (w, h))
    px = grad.load()
    for y in range(h):
        t = y / max(1, h - 1)
        c = tuple(int(top[i] * (1 - t) + bottom[i] * t) for i in range(3)) + (255,)
        for x in range(w):
            px[x, y] = c
    grad.putalpha(a)
    out = grad if orig_mode == 'RGBA' else grad.convert(orig_mode)
    out.save(full)
    return path


def make_text_button(path, label, bg_top=ICE_MID, bg_bot=ICE_DEEP):
    """重绘带 baked 文字的按钮：雪山蓝底 + 白色新文字。"""
    full = os.path.join(ROOT, path)
    bak = os.path.join(BAK, path)
    im = Image.open(bak).convert('RGBA')
    w, h = im.size
    a = im.getchannel('A')

    # 用原 alpha 做蓝白渐变底
    grad = Image.new('RGBA', (w, h))
    px = grad.load()
    for y in range(h):
        t = y / max(1, h - 1)
        c = tuple(int(bg_top[i] * (1 - t) + bg_bot[i] * t) for i in range(3)) + (255,)
        for x in range(w):
            px[x, y] = c
    grad.putalpha(a)
    d = ImageDraw.Draw(grad, 'RGBA')

    # 自动缩放字号，文字居中，留边距
    avail = int(w * 0.88)
    fs = max(14, int(h * 0.42))
    f = ImageFont.truetype(FONT_BOLD, fs)
    while fs > 10:
        bb = d.textbbox((0, 0), label, font=f)
        if bb[2] - bb[0] <= avail: break
        fs -= 2
        f = ImageFont.truetype(FONT_BOLD, fs)
    bb = d.textbbox((0, 0), label, font=f)
    tw = bb[2] - bb[0]
    x = (w - tw) // 2
    y = (h - fs) // 2 - bb[1] // 2
    d.text((x, y), label, font=f, fill=SNOW + (255,),
           stroke_width=max(1, fs // 18), stroke_fill=ICE_DEEP + (220,))
    grad.save(full)
    return path


def main():
    fixed = []

    # ---- 1) 带文字按钮 ----
    fixed.append(make_text_button('Assets/AdSDK/Resources/\u9886\u53D6\u6309\u94AE.png',
                                  '\u9886\u53D6\u51B0\u6676'))  # 领取按钮 -> 领取冰晶
    # 修改侧边栏按钮图标6 原本是菜单图标，恢复原 alpha + 染冰蓝（去掉误加的文字）
    fixed.append(recolor_keep_alpha('Assets/AdSDK/Resources/\u4FEE\u6539\u4FA7\u8FB9\u680F\u6309\u94AE\u56FE\u68076.png',
                                    ICE_LIGHT, ICE_MID))

    # ---- 2) TEX_Rope：恢复不透明（原图 RGB 无 alpha）----
    rope = 'Assets/_Content/2D/Textures/TEX_Rope.png'
    full = os.path.join(ROOT, rope)
    bak = os.path.join(BAK, rope)
    orig = Image.open(bak)
    w, h = orig.size
    # 冰蓝绳身 + 白雪高光，保持不透明
    im = Image.new('RGBA', (w, h))
    d = ImageDraw.Draw(im, 'RGBA')
    cx = w // 2
    half = max(2, w // 4)
    for x in range(w):
        t = min(1.0, abs(x - cx) / float(half))
        c = tuple(int(ICE_LIGHT[i] * (1 - t) + ICE_DEEP[i] * t) for i in range(3)) + (255,)
        d.line([(x, 0), (x, h)], fill=c)
    for y in range(0, h, max(3, h // 20)):
        d.line([(cx - half, y), (cx + half, y + max(2, h // 40))], fill=SNOW + (255,), width=max(1, w // 40))
    out = im.convert(orig.mode)
    out.save(full)
    fixed.append(rope)

    # ---- 3) 图标类：恢复原 alpha，去掉误画椭圆描边 ----
    icons = [
        'Assets/ThirdParty/HC_StarterPack/UI sprites/Icons&Objects/HC_Crown.png',
        'Assets/ThirdParty/HC_StarterPack/UI sprites/Icons&Objects/HC_PauseIcon.png',
        'Assets/ThirdParty/HC_StarterPack/UI sprites/Icons&Objects/HC_RestartIcon_2.png',
        'Assets/ThirdParty/HC_StarterPack/UI sprites/Icons&Objects/HC_SettingsGearIcon.png',
        'Assets/ThirdParty/HC_StarterPack/UI sprites/Icons&Objects/HC_SettingsIcon_Outline.png',
        'Assets/ThirdParty/HC_StarterPack/UI sprites/Icons&Objects/HC_ShopCartIcon.png',
        'Assets/ThirdParty/HC_StarterPack/UI sprites/Icons&Objects/HC_Star.png',
        'Assets/ThirdParty/HC_StarterPack/UI sprites/Icons&Objects/Pictoicon_Tap.Png',
        'Assets/_Content/2D/Icons/Hat_MOUSE.png',
        'Assets/_Content/2D/LoadingIcon.png',
        'Assets/_Content/2D/Sprites/Icon_ImageIcon_Glod02.png',
        'Assets/_Content/2D/Sprites/Icon_ShopIcon_Gold2.png',
        'Assets/_Content/2D/Sprites/Icon_ShopIcon_Gold4.png',
        'Assets/ThirdParty/HC_StarterPack/UI sprites/Icons&Objects/HC_VideoAdIcon_hardshadow_0.5K.png',
    ]
    for p in icons:
        if os.path.exists(os.path.join(BAK, p)):
            fixed.append(recolor_keep_alpha(p, ICE_LIGHT, ICE_MID))

    # ---- 4) 功能性渐变/遮罩/阴影：恢复原 alpha 渐变，只染冰蓝 ----
    functional = [
        'Assets/ThirdParty/Joystick Pack/Sprites/All Axis Backgrounds/AllAxis_Outline.png',
        'Assets/ThirdParty/Joystick Pack/Sprites/Handles/Handle_Plain.png',
        'Assets/_Content/2D/HC_CircleInnerFade_02.png',
        'Assets/ThirdParty/HC_StarterPack/UI sprites/SimpleShapes/HC_VerticalGradient.png',
        'Assets/_Content/2D/HC_CircleStretched_upward.png',
        'Assets/ThirdParty/HC_StarterPack/UI sprites/Icons&Objects/HC_Radial_Shine.png',
        'Assets/ThirdParty/HC_StarterPack/UI sprites/SimpleShapes/HC_SoftShadow.png',
        'Assets/ThirdParty/HC_StarterPack/UI sprites/SimpleShapes/HC_CircleInnerFade.png',
        'Assets/ThirdParty/HC_StarterPack/UI sprites/SimpleShapes/HC_CircleStretched.png',
    ]
    for p in functional:
        if os.path.exists(os.path.join(BAK, p)):
            # 阴影类保持暗色调但偏蓝，其他保持亮冰蓝
            if 'Shadow' in p:
                fixed.append(recolor_keep_alpha(p, (30, 70, 110), (12, 42, 76)))
            else:
                fixed.append(recolor_keep_alpha(p, ICE_LIGHT, ICE_MID))

    print('修复完成:', len(fixed))
    for p in fixed:
        print('  ', p)
    json.dump(fixed, open(os.path.join(ROOT, '_uitools', 'fixed_images.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, indent=2)


if __name__ == '__main__':
    main()
