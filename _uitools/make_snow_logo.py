# -*- coding: utf-8 -*-
"""生成雪山蓝白风格启动 Logo：登峰踏破难关（1024x1024 RGBA，透明背景）。
   输出：_uitools/wq_logo_snow.png —— 生成后再覆盖 Assets/Resources/UI/wq_logo.png 本体。
"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter

S = 1024
SS = 3  # 超采样倍数
W = S * SS

# ---- 雪山蓝白配色 ----
DEEP_NAVY   = (11, 42, 74, 255)      # 圆章深海军蓝底
NAVY_2      = (18, 62, 104, 255)
ICE_BLUE    = (126, 205, 238, 255)   # 冰蓝
ICE_LIGHT   = (214, 240, 252, 255)   # 淡冰蓝
SNOW_WHITE  = (247, 252, 255, 255)   # 雪白
MOUNTAIN_B  = (86, 160, 208, 255)    # 山体蓝
MOUNTAIN_D  = (48, 118, 170, 255)    # 山体暗面
GOLD_REMIND = (255, 226, 160, 255)   # 仅作极小点缀（日/星）
TITLE_FILL  = (240, 250, 255, 255)   # 标题字雪白
TITLE_EDGE  = (9, 74, 132, 255)      # 标题描边深蓝
SHADOW      = (4, 24, 48, 120)

FONT_MAIN = "C:/Windows/Fonts/msyhbd.ttc"       # 微软雅黑粗体
FONT_SUB  = "C:/Windows/Fonts/msyhbd.ttc"       # 微软雅黑粗体（中文渲染更清晰）


def p(v):
    return int(v * SS)


def font(path, size):
    return ImageFont.truetype(path, p(size))


def ellipse(d, box, fill=None, outline=None, width=1):
    d.ellipse([p(x) for x in box], fill=fill, outline=outline, width=p(width))


def polygon(d, pts, fill):
    d.polygon([(p(x), p(y)) for x, y in pts], fill=fill)


def text_center(d, xy, txt, fnt, fill, stroke=0, stroke_fill=None, anchor="mm"):
    d.text((p(xy[0]), p(xy[1])), txt, font=fnt, fill=fill,
           anchor=anchor, stroke_width=p(stroke) if stroke else 0,
           stroke_fill=stroke_fill)


def main():
    img = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    d = ImageDraw.Draw(img, "RGBA")

    # ===== 1. 圆形徽章（雪山蓝白） =====
    cx, cy, r = 512, 300, 232
    # 外发光
    glow = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow, "RGBA")
    ellipse(gd, (cx-r-14, cy-r-14, cx+r+14, cy+r+14), fill=(96, 190, 235, 60))
    glow = glow.filter(ImageFilter.GaussianBlur(p(16)))
    img = Image.alpha_composite(img, glow)
    d = ImageDraw.Draw(img, "RGBA")

    # 金色外环 -> 冰蓝外环
    ellipse(d, (cx-r-6, cy-r-6, cx+r+6, cy+r+6), fill=ICE_BLUE)
    ellipse(d, (cx-r, cy-r, cx+r, cy+r), fill=DEEP_NAVY)
    # 内层深蓝渐变感：叠一圈稍亮的蓝环
    ellipse(d, (cx-r+8, cy-r+8, cx+r-8, cy+r-8), outline=NAVY_2, width=3)
    ellipse(d, (cx-r+16, cy-r+16, cx+r-16, cy+r-16), outline=(120, 200, 240, 90), width=2)

    # 冷日/月（原橙色太阳 -> 冰蓝白月）
    ellipse(d, (cx-58, cy-118, cx+58, cy-2), fill=ICE_LIGHT)
    ellipse(d, (cx-46, cy-106, cx+46, cy-14), fill=(235, 248, 255, 255))

    # 雪山：主峰 + 侧峰
    # 侧峰（暗蓝）
    polygon(d, [(cx-196, cy+96), (cx-96, cy-18), (cx-30, cy+96)], MOUNTAIN_D)
    # 主峰（蓝）
    polygon(d, [(cx-150, cy+104), (cx+10, cy-72), (cx+190, cy+104)], MOUNTAIN_B)
    polygon(d, [(cx+10, cy-72), (cx+190, cy+104), (cx+10, cy+104)], MOUNTAIN_D)
    # 主峰雪冠（白）
    polygon(d, [(cx+10, cy-72), (cx-42, cy-10), (cx-20, cy-22), (cx-4, cy-2),
                (cx+22, cy-30), (cx+48, cy-8), (cx+70, cy+16), (cx+10, cy-4)], SNOW_WHITE)
    # 侧峰雪冠
    polygon(d, [(cx-96, cy-18), (cx-126, cy+22), (cx-104, cy+12), (cx-84, cy+30), (cx-66, cy+8)], ICE_LIGHT)
    # 雪线（底边积雪）
    polygon(d, [(cx-196, cy+96), (cx+190, cy+104), (cx+190, cy+110), (cx-196, cy+110)], SNOW_WHITE)

    # 底部横线
    d.line([(p(cx-150), p(cy+140)), (p(cx+150), p(cy+140))], fill=ICE_BLUE, width=p(5))
    ellipse(d, (cx-8, cy+132, cx+8, cy+148), fill=SNOW_WHITE)

    # ===== 2. 主标题：登峰踏破难关 =====
    f_title = font(FONT_MAIN, 112)
    title = "登峰踏破难关"
    ty = 660
    # 阴影
    text_center(d, (cx+4, ty+6), title, f_title, SHADOW, stroke=0)
    # 描边 + 填充
    text_center(d, (cx, ty), title, f_title, TITLE_FILL, stroke=13, stroke_fill=TITLE_EDGE)

    # ===== 3. 副标题 =====
    f_sub = font(FONT_SUB, 52)
    text_center(d, (cx, 780), "踏破千障 · 登顶见曙光", f_sub, ICE_LIGHT,
                stroke=5, stroke_fill=NAVY_2)

    # 底部装饰线
    d.line([(p(cx-210), p(836)), (p(cx+210), p(836))], fill=ICE_BLUE, width=p(4))
    ellipse(d, (cx-7, cy+0, cx+7, cy+0), fill=ICE_BLUE)  # 占位，无害

    # 缩小回 1024
    out = img.resize((S, S), Image.LANCZOS)
    out.save("_uitools/wq_logo_snow.png")
    print("saved _uitools/wq_logo_snow.png", out.size, out.mode)


if __name__ == "__main__":
    main()
