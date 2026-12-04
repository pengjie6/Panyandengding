# -*- coding: utf-8 -*-
"""HUD 货币图标：把 View - CurrentMoney 的 MoneyIcon 换成真正的玉币。

之前这枚图标指向 `Icon_Reward_Pass_gold.png`，而这张图被画成了「深色圆角方框 +
山 + 太阳」——在 100x100 的 HUD 尺寸下就是一张风景缩略图，完全不像货币。
这里直接复用 gen_currency_icon 的 jade_coin()，画成方形玉币，
与 HC_CoinIconShiny（金币飞出的粒子图标）保持同一套视觉。

尺寸：原图 256x189（1.35:1），但显示端都是正方形（100x100 / 85 / 250 / 380），
所以改成 256x256 正方形画布，显示时不再被压扁。

全部程序化绘制 => 零积分、无水印。
"""
import os
import sys

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from gen_currency_icon import jade_coin  # noqa: E402

OUT = os.path.join(ROOT, "Assets/_Content/2D/Sprites/Icon_Reward_Pass_gold.png")
PREVIEW_DIR = os.path.join(ROOT, "_uitools/wangchuan")


def main():
    coin = jade_coin(256, 256, detailed=True).convert("RGBA")
    coin.save(OUT, "PNG")
    print("[hud coin] ->", os.path.relpath(OUT, ROOT), coin.size)

    # 100x100 是 HUD 上的真实显示尺寸，放大 4 倍看清晰度
    small = coin.resize((100, 100), Image.LANCZOS)
    plate = Image.new("RGBA", (100, 100), (14, 48, 44, 255))
    plate.alpha_composite(small)
    plate.convert("RGB").resize((400, 400), Image.NEAREST).save(
        os.path.join(PREVIEW_DIR, "sim_hud_coin.png"))
    print("   sim -> sim_hud_coin.png (100x100 -> x4)")


if __name__ == "__main__":
    main()
