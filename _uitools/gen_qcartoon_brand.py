# -*- coding: utf-8 -*-
"""
Q版可爱角色风 —— 核心品牌图重画（暖阳金橙 + 翠绿）。
与另外两个分支（深墨绿徽章 / 雪山蓝徽章）彻底区分：
  - 取消圆形徽章+山形模板，改为"Q版小探险家角色 + 圆润气泡字 + 暖色橡胶描边"
  - 主色：暖阳金橙 #FFB13C / 奶油黄 #FFE9A8 / 翠绿 #3FBF6F / 深可可描边 #3A2A1E
纯 PIL 本地绘制，无水印、文字可控、尺寸/GUID 不变。
"""
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

random.seed(1221)
np.random.seed(1221)

FONT_BD = "C:/Windows/Fonts/msyhbd.ttc"
FONT_RG = "C:/Windows/Fonts/msyh.ttc"

# ---- 暖阳金橙 + 翠绿 色板 ----
ORANGE   = (255, 177, 60)
ORANGE_D = (232, 138, 34)
CREAM    = (255, 233, 168)
CREAM_LT = (255, 248, 220)
GREEN    = (63, 191, 111)
GREEN_D  = (35, 145, 80)
GREEN_LT = (138, 224, 160)
BROWN    = (58, 42, 30)     # 橡胶粗描边（可可色）
WHITE    = (255, 255, 255)
PINK     = (255, 150, 150)
SKY      = (140, 214, 250)
PURPLE   = (170, 130, 220)


def font(sz, bold=True):
    return ImageFont.truetype(FONT_BD if bold else FONT_RG, sz)


def stroke_text(d, xy, text, f, fill, outline=BROWN, w=8, shadow=True):
    x, y = xy
    if shadow:
        d.text((x + w//2, y + w//2 + 3), text, font=f, fill=(0, 0, 0, 70))
    d.text((x, y), text, font=f, fill=fill, stroke_width=w, stroke_fill=outline)


def outline_shape(d, xy, fill, outline=BROWN, w=8):
    d.polygon(xy, fill=fill, outline=outline, width=w)


# ============ Q版小探险家（可复用角色）============
def draw_explorer(d, cx, cy, scale=1.0, hat="default", arm_pose="up"):
    """在 (cx,cy) 画一个 Q 版探险家，scale 控制大小。cy 为角色中心。"""
    S = scale
    def E(box, fill, out=BROWN, w=6):
        b = [cx + (box[0]-512)*S, cy + (box[1]-512)*S, cx + (box[2]-512)*S, cy + (box[3]-512)*S]
        d.ellipse(b, fill=fill, outline=out, width=max(2,int(w*S)))
    def poly(pts, fill, out=BROWN, w=6):
        p = [(cx + (x-512)*S, cy + (y-512)*S) for x, y in pts]
        d.polygon(p, fill=fill)
        d.line(p + [p[0]], fill=out, width=max(2,int(w*S)), joint="curve")

    # 身体（背包背心）
    poly([(452, 470), (572, 470), (582, 560), (442, 560)], ORANGE)
    # 腿
    poly([(470, 555), (498, 555), (496, 612), (466, 612)], GREEN_D)
    poly([(526, 555), (554, 555), (558, 612), (528, 612)], GREEN_D)
    # 鞋
    E((452, 600, 502, 626), BROWN, BROWN, 2)
    E((522, 600, 572, 626), BROWN, BROWN, 2)
    # 手臂
    if arm_pose == "up":
        poly([(452, 478), (430, 470), (392, 420), (408, 408), (462, 462)], CREAM)
        poly([(572, 478), (594, 470), (632, 420), (616, 408), (562, 462)], CREAM)
        E((382, 398, 420, 430), CREAM)   # 手
        E((604, 398, 642, 430), CREAM)
    else:
        poly([(452, 478), (424, 496), (404, 540), (422, 550), (466, 502)], CREAM)
        poly([(572, 478), (600, 496), (620, 540), (602, 550), (558, 502)], CREAM)
        E((394, 528, 430, 560), CREAM)
        E((594, 528, 630, 560), CREAM)
    # 头（大圆）
    E((420, 330, 604, 500), CREAM_LT, BROWN, 8)
    # 耳朵
    E((408, 400, 434, 440), CREAM_LT, BROWN, 5)
    E((590, 400, 616, 440), CREAM_LT, BROWN, 5)
    # 眼睛（大眼睛）
    E((452, 398, 482, 436), WHITE, BROWN, 3)
    E((542, 398, 572, 436), WHITE, BROWN, 3)
    E((462, 408, 476, 430), BROWN, BROWN, 1)
    E((552, 408, 566, 430), BROWN, BROWN, 1)
    E((466, 410, 472, 416), WHITE, WHITE, 1)  # 高光
    E((556, 410, 562, 416), WHITE, WHITE, 1)
    # 腮红
    E((438, 438, 466, 454), PINK, PINK, 1)
    E((558, 438, 586, 454), PINK, PINK, 1)
    # 嘴（笑）
    d.arc([cx + (484-512)*S, cy + (440-512)*S, cx + (540-512)*S, cy + (470-512)*S],
          start=15, end=165, fill=BROWN, width=max(2,int(4*S)))
    # 帽子
    draw_hat(d, cx, cy, S, hat)


def draw_hat(d, cx, cy, S, hat):
    def poly(pts, fill, out=BROWN, w=6):
        p = [(cx + (x-512)*S, cy + (y-512)*S) for x, y in pts]
        d.polygon(p, fill=fill); d.line(p + [p[0]], fill=out, width=max(2,int(w*S)), joint="curve")
    def E(box, fill, out=BROWN, w=5):
        b = [cx + (box[0]-512)*S, cy + (box[1]-512)*S, cx + (box[2]-512)*S, cy + (box[3]-512)*S]
        d.ellipse(b, fill=fill, outline=out, width=max(2,int(w*S)))
    if hat == "cat":
        poly([(438, 350), (452, 288), (486, 326), (512, 280), (540, 326), (574, 288), (586, 350)], BROWN)
        poly([(446, 344), (458, 300), (486, 332), (512, 296), (540, 332), (566, 300), (578, 344)], ORANGE)
        E((420, 336, 604, 372), ORANGE_D)
    elif hat == "dino":
        poly([(430, 348), (448, 300), (470, 320), (492, 276), (520, 312), (548, 280), (580, 322), (596, 348)], GREEN_D)
        poly([(470, 320), (492, 276), (510, 314)], GREEN_LT)
        E((424, 338, 600, 370), GREEN)
    elif hat == "mouse":
        E((424, 250, 468, 330), PINK); E((556, 250, 600, 330), PINK)
        E((430, 334, 594, 374), PURPLE)
    elif hat == "panda":
        E((436, 272, 476, 328), BROWN); E((548, 272, 588, 328), BROWN)
        E((428, 334, 596, 374), WHITE)
    elif hat == "rooster":
        poly([(452, 340), (470, 280), (512, 300), (554, 280), (572, 340)], ORANGE)
        E((502, 262, 526, 298), CREAM)   # 萤火灯
        E((424, 334, 600, 370), ORANGE_D)
    else:  # default 探险帽
        E((420, 332, 604, 372), ORANGE_D)
        poly([(446, 332), (462, 268), (562, 268), (578, 332)], ORANGE)
        d.line([(446, 320), (578, 320)], fill=GREEN_D, width=6)


# ============ 1. 启动 Logo（彻底换构图）============
def make_logo():
    S = 1024
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    # 暖色阳光放射背景气泡
    for r in range(430, 0, -14):
        t = r / 430
        col = tuple(int(CREAM_LT[i] + (CREAM[i]-CREAM_LT[i])*t) for i in range(3))
        d.ellipse([512-r, 470-r, 512+r, 470+r], fill=col+(230,))
    # 点点装饰
    for _ in range(26):
        x = random.randint(90, 934); y = random.randint(70, 900)
        r = random.randint(3, 9)
        c = random.choice([ORANGE, GREEN, SKY, PURPLE])
        d.ellipse([x-r, y-r, x+r, y+r], fill=c+(200,))

    # Q版小探险家（举双手）
    draw_explorer(d, 512, 430, scale=1.5, hat="cat", arm_pose="up")

    # 标题（圆润粗描边 + 金橙渐变感）
    title = "探秘突破障碍"
    f = font(112)
    bb = d.textbbox((0, 0), title, font=f)
    tw = bb[2]-bb[0]
    tx, ty = (S-tw)//2 - bb[0], 690
    # 橡胶投影
    d.text((tx+8, ty+10), title, font=f, fill=(0,0,0,60))
    d.text((tx, ty), title, font=f, fill=ORANGE, stroke_width=14, stroke_fill=BROWN)
    d.text((tx, ty), title, font=f, fill=CREAM_LT, stroke_width=3, stroke_fill=ORANGE_D)

    # slogan 胶囊气泡
    slogan = "秘境寻踪 · 攀越无界"
    fs = font(46, bold=False)
    bb2 = d.textbbox((0, 0), slogan, font=fs)
    sw = bb2[2]-bb2[0]
    sx, sy = (S-sw)//2-bb2[0], 838
    d.rounded_rectangle([sx-34, sy-10, sx+sw+34, sy+66], radius=38, fill=GREEN, outline=BROWN, width=6)
    d.text((sx, sy), slogan, font=fs, fill=WHITE)

    img.save("Assets/Resources/UI/wq_logo.png")
    print("saved wq_logo.png", img.size)


# ============ 2. 横幅 Logo ============
def make_bar():
    W, H = 1024, 320
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # 橙色圆角气泡底
    d.rounded_rectangle([12, 12, W-12, H-12], radius=90, fill=ORANGE, outline=BROWN, width=9)
    d.rounded_rectangle([26, 26, W-26, H-26], radius=76, fill=CREAM_LT, outline=ORANGE_D, width=4)
    for _ in range(12):
        x = random.randint(40, W-40); y = random.randint(30, H-30); r = random.randint(3, 7)
        d.ellipse([x-r, y-r, x+r, y+r], fill=random.choice([GREEN, SKY, ORANGE])+(220,))

    # 左侧 Q 版角色（小）
    draw_explorer(d, 148, 168, scale=0.55, hat="cat", arm_pose="up")

    # 标题
    title = "探秘突破障碍"
    f = font(80)
    bb = d.textbbox((0, 0), title, font=f)
    tx, ty = 258, 52-bb[1]
    d.text((tx+5, ty+6), title, font=f, fill=(0,0,0,60))
    d.text((tx, ty), title, font=f, fill=ORANGE, stroke_width=11, stroke_fill=BROWN)
    d.text((tx, ty), title, font=f, fill=CREAM_LT, stroke_width=2, stroke_fill=ORANGE_D)

    slogan = "秘境寻踪 · 攀越无界"
    fs = font(38, bold=False)
    d.text((262, 196), slogan, font=fs, fill=GREEN_D)
    img.save("Assets/Resources/UI/wq_logo_bar.png")
    print("saved wq_logo_bar.png", img.size)


# ============ 3. Q版卡通风天空背景 ============
def cartoon_sky(variant, out_path=None):
    """明亮卡通风背景：渐变天空 + 圆润云朵 + 卡通树/山 + 阳光。"""
    W = H = 1024
    # 天空渐变（暖阳）
    top = [(255, 214, 150), (150, 218, 250), (255, 196, 160), (255, 205, 140)][variant]
    mid = [(255, 236, 190), (198, 235, 252), (255, 224, 190), (255, 230, 175)][variant]
    bot = [(150, 214, 140), (120, 200, 150), (168, 210, 130), (140, 205, 135)][variant]
    arr = np.zeros((H, W, 3), dtype=np.float32)
    for y in range(H):
        if y < H*0.55:
            t = y/(H*0.55); c = [top[i]+(mid[i]-top[i])*t for i in range(3)]
        else:
            t = (y-H*0.55)/(H*0.45); c = [mid[i]+(bot[i]-mid[i])*t for i in range(3)]
        arr[y,:,:] = c
    arr = np.clip(arr + np.random.normal(0,1.5,(H,W,1)), 0, 255)
    img = Image.fromarray(arr.astype(np.uint8), "RGB").convert("RGBA")
    d = ImageDraw.Draw(img, "RGBA")

    # 太阳（暖阳金橙）+ 光晕
    sx, sy, sr = 810, 180, 92
    for r in range(200, 0, -10):
        t = 1-r/200
        d.ellipse([sx-r, sy-r, sx+r, sy+r], fill=CREAM_LT+(int(t*14),))
    d.ellipse([sx-sr, sy-sr, sx+sr, sy+sr], fill=ORANGE+(255,), outline=WHITE+(230,), width=8)

    # 圆润云朵
    def cloud(cx, cy, sc, alpha=230):
        for dx, dy, r in [(-60,0,44),(0,-22,60),(66,0,48),(0,14,58)]:
            d.ellipse([cx+(dx-r)*sc, cy+(dy-r)*sc, cx+(dx+r)*sc, cy+(dy+r)*sc], fill=WHITE+(alpha,))
    cloud(220, 160, 1.0); cloud(560, 110, 0.7); cloud(400, 300, 0.55, 190)

    # 远景圆润山丘（卡通）
    def hills(ybase, amp, color, step):
        rnd = random.Random(50+variant)
        pts=[(0,H)]
        x=0
        while x<=1024+step:
            pts.append((x, ybase+rnd.uniform(-amp,amp))); x+=step
        pts.append((1024,H))
        d.polygon(pts, fill=color)
    hills(720, 45, GREEN_LT+(210,), 130)
    hills(810, 35, GREEN+(235,), 100)

    if variant == 0:   # 秘境入口：卡通藤蔓拱门 + 圆树
        for tx in (140, 880):
            d.ellipse([tx-70, 640, tx+70, 900], fill=GREEN_D+(255,))
            d.ellipse([tx-95, 590, tx+95, 760], fill=GREEN+(255,), outline=GREEN_D, width=5)
        d.arc([300, 560, 724, 1000], start=180, end=360, fill=ORANGE_D+(255,), width=34)
    elif variant == 1:  # 卡通瀑布 + 圆石
        d.rounded_rectangle([420, 430, 590, 940], radius=60, fill=(170,225,245,220))
        for x in range(440,580,30): d.line([(x,470),(x-14,900)], fill=WHITE+(150,), width=6)
        for x,y,r in [(170,880,60),(820,900,70),(700,820,40)]:
            d.ellipse([x-r,y-r,x+r,y+r], fill=GREEN_D+(255,), outline=BROWN+(180,), width=4)
    else:  # 卡通图腾柱 + 圆树
        for x in (240, 780):
            d.rounded_rectangle([x-38,560,x+38,940], radius=18, fill=ORANGE_D+(255,), outline=BROWN+(200,), width=5)
            for yy in (640, 740, 840):
                d.ellipse([x-30,yy-16,x+30,yy+16], fill=CREAM+(255,), outline=BROWN+(160,), width=3)
        d.ellipse([440,760,584,940], fill=GREEN+(255,), outline=GREEN_D, width=5)

    # 前景草地
    d.polygon([(0,1024),(0,940),(260,905),(560,950),(820,915),(1024,950),(1024,1024)], fill=GREEN_D+(255,))
    # 小花
    for _ in range(18):
        x=random.randint(40,984); y=random.randint(930,1010)
        c=random.choice([CREAM, PINK, WHITE])
        d.ellipse([x-7,y-7,x+7,y+7], fill=c+(255,))
        d.ellipse([x-2,y-2,x+2,y+2], fill=ORANGE+(255,))
    dest = out_path if out_path else path_out[variant]
    img.convert("RGB").save(dest)
    print("saved", dest, img.size)


# ============ 4. AppIcon（Q版角色 + 暖色）============
def make_appicon():
    for name in ["AppIcon_Bake.png", "AppIcon_final.png"]:
        S=512
        img=Image.new("RGBA",(S,S),(0,0,0,0)); d=ImageDraw.Draw(img)
        # 暖色圆角方底
        d.rounded_rectangle([16,16,S-16,S-16],radius=120,fill=ORANGE,outline=BROWN,width=12)
        d.rounded_rectangle([34,34,S-34,S-34],radius=104,fill=CREAM_LT,outline=ORANGE_D,width=5)
        for _ in range(14):
            x=random.randint(50,462); y=random.randint(50,462); r=random.randint(3,8)
            d.ellipse([x-r,y-r,x+r,y+r],fill=random.choice([GREEN,SKY,ORANGE])+(220,))
        draw_explorer(d, 256, 268, scale=0.78, hat="cat", arm_pose="up")
        img.save("Assets/_Content/2D/Icons/AppIcon/"+name)
        print("saved",name,img.size)


# ============ 5. 六顶帽子（Q版，保留外轮廓）============
def make_hats():
    hats={"Hat_CAT.png":"cat","Hat_DINO.png":"dino","Hat_DEFAULT.png":"default",
          "Hat_MOUSE.png":"mouse","Hat_PANDA.png":"panda","Hat_ROOSTER.png":"rooster"}
    for name,ht in hats.items():
        S=512
        img=Image.new("RGBA",(S,S),(0,0,0,0)); d=ImageDraw.Draw(img)
        # 保留原外圆环轮廓
        d.ellipse([40,40,S-40,S-40],fill=CREAM_LT,outline=BROWN,width=14)
        d.ellipse([62,62,S-62,S-62],outline=ORANGE,width=6)
        # 只画帽子（放大）
        draw_hat(d, 256, 300, S=1.7, hat=ht)
        img.save("Assets/_Content/2D/Icons/"+name)
        print("saved",name,img.size)


path_out = ["Assets/_Content/2D/Textures/SkyBox_City.png",
            "Assets/_Content/2D/Textures/SkyBox_Mountains.png",
            "Assets/_Content/2D/Textures/SkyBox_Tropical.png",
            "Assets/_Content/2D/Textures/SkyBox_Egypt.png"]
# 4 张背景各用独立 variant，Biom 轮换有区分度
# 但 cartoon_sky 内部只处理 0/1/2 三种构图，用 seed 扰动区分同构图的两张
sky_variant = [0, 1, 2, 0]

if __name__ == "__main__":
    make_logo()
    make_bar()
    for i in range(4):
        cartoon_sky(sky_variant[i], path_out[i])
    make_appicon()
    make_hats()
    print("BRAND DONE")
