# -*- coding: utf-8 -*-
"""修 修改侧边栏按钮图标 (1).png 的「方形底」边缘问题（jiliBtn / 激励按钮）。

症状：这张胶囊按钮图整块画布铺了一层 alpha≈36~43 的橙色光晕，
      于是在游戏里按钮周围能看见一个米色的方形底，像贴纸没抠干净。
（统计：A>0 占 93.9%，而 A>200 只有 84.4% —— 多出来的 9.5% 就是那层底。）

做法：
  1. 用 alpha>200 求出真正的胶囊实心区域；
  2. 形态学闭运算补掉文字/描边造成的空洞；
  3. 轻微羽化 1.2px 保住边缘抗锯齿；
  4. 胶囊外一律把 alpha 归零 —— 只保留胶囊本身和它自己的金色描边。

只改这一张图，尺寸/GUID 不变。
"""
import os

import numpy as np
from PIL import Image, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TARGET = os.path.join(ROOT, "Assets/AdSDK/Resources/修改侧边栏按钮图标 (1).png")
PREVIEW = os.path.join(ROOT, "_uitools/wangchuan")


def clamp_outside(im, solid_thr=200, close_px=13, feather=1.2):
    im = im.convert("RGBA")
    a = np.array(im.getchannel("A"))

    solid = Image.fromarray(((a > solid_thr) * 255).astype(np.uint8), "L")
    # 先在四周补一圈 0 再做形态学 —— 否则 MaxFilter 会贴着画布边界复制边缘，
    # 让膨胀一路顶到边框，腐蚀也收不回来（顶部残留的 alpha≈51 薄带就是这么来的）。
    pad = close_px
    padded = Image.new("L", (solid.width + pad * 2, solid.height + pad * 2), 0)
    padded.paste(solid, (pad, pad))
    m = padded.filter(ImageFilter.MaxFilter(close_px))
    m = m.filter(ImageFilter.MinFilter(close_px))
    if feather > 0:
        m = m.filter(ImageFilter.GaussianBlur(feather))
    m = m.crop((pad, pad, pad + solid.width, pad + solid.height))

    mask = np.array(m).astype(np.float32) / 255.0
    # 硬阈值：胶囊外那层 alpha 40~55 的橙色底必须彻底归零，
    # 否则缩小到 430x215 显示时仍能看见一圈米色薄雾。
    mask = (mask > 0.5).astype(np.float32)
    new_a = np.clip(a.astype(np.float32) * mask, 0, 255).astype(np.uint8)

    out = im.copy()
    out.putalpha(Image.fromarray(new_a, "L"))
    return out, mask


def report(tag, im):
    a = np.array(im.getchannel("A"))
    h, w = a.shape
    corners = [int(a[2, 2]), int(a[2, w - 3]), int(a[h - 3, 2]), int(a[h - 3, w - 3])]
    print("%-8s %s cornerA=%s  A>0%%=%.1f  A>200%%=%.1f"
          % (tag, (w, h), corners, (a > 0).mean() * 100, (a > 200).mean() * 100))


def main():
    im = Image.open(TARGET)
    report("before", im)
    out, _ = clamp_outside(im)
    report("after ", out)
    out.save(TARGET, "PNG")

    # 真实显示尺寸 430x215，放到深青底上放大 2 倍看边缘
    w, h = 430, 215
    small = out.resize((w, h), Image.LANCZOS)
    plate = Image.new("RGBA", (w, h), (14, 48, 44, 255))
    plate.alpha_composite(small)
    plate.convert("RGB").resize((w * 2, h * 2), Image.LANCZOS).save(
        os.path.join(PREVIEW, "sim_jili.png"))

    # 换到浅色底上再看一次，最容易暴露方形底
    plate2 = Image.new("RGBA", (w, h), (236, 232, 220, 255))
    plate2.alpha_composite(small)
    plate2.convert("RGB").resize((w * 2, h * 2), Image.LANCZOS).save(
        os.path.join(PREVIEW, "sim_jili_light.png"))
    print("   sim -> sim_jili.png / sim_jili_light.png")


if __name__ == "__main__":
    main()
