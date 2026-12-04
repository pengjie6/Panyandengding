# -*- coding: utf-8 -*-
"""Redraw the currency icons (岳晶) so they read as MONEY at HUD size.

The old coin was a gold ring with a dark mountain glyph inside -> at ~40 px it
looked like a photo/gallery thumbnail. New design: a round jade coin with a
faceted crystal on the face (round silhouette = currency, crystal = 岳晶).

Outputs (original sizes kept, GUIDs untouched):
    AdSDK-independent HUD coin : ThirdParty/HC_StarterPack/UI sprites/Currency/HC_CoinIconShiny.png  128
    shop / skin shop           : _Content/2D/Sprites/Icon_ImageIcon_Glod01_s.png   63x65
                                 _Content/2D/Sprites/Icon_ImageIcon_Glod01_l.png  100x107
                                 _Content/2D/Sprites/Icon_ImageIcon_Glod01_l_d.png 100x106
All procedural => no credits, no watermark.
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from drawlib import GOLD, AMBER, MINT

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SS = 4  # supersampling

GOLD_LT = (255, 226, 158)
JADE_DK = (9, 62, 54)
JADE_MD = (38, 140, 116)
JADE_LT = (132, 226, 192)
ICE = (226, 255, 243)


def jade_coin(w, h, detailed=True):
    W, H = w * SS, h * SS
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx, cy = W / 2, H / 2
    R = min(W, H) * 0.47

    # gold rim (two tones => lit top-left, shaded bottom-right)
    d.ellipse((cx - R, cy - R, cx + R, cy + R), fill=GOLD)
    d.ellipse((cx - R * 1.005, cy - R * 1.005, cx + R * 0.55, cy + R * 0.55),
              fill=GOLD_LT)
    d.ellipse((cx - R * .82, cy - R * .82, cx + R * .82, cy + R * .82),
              fill=JADE_DK)

    # jade face with a subtle vertical gradient
    face = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    fd = ImageDraw.Draw(face)
    fd.ellipse((cx - R * .76, cy - R * .76, cx + R * .76, cy + R * .76),
               fill=JADE_MD)
    grad = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(grad)
    for i in range(24):
        t = i / 23.0
        y0 = cy - R * .76 + R * 1.52 * t
        y1 = cy - R * .76 + R * 1.52 * (t + 1 / 23.0)
        col = (int(12 + 40 * (1 - t)), int(96 + 60 * (1 - t)),
               int(82 + 54 * (1 - t)), int(90 * (1 - t ** 0.7)))
        gd.rectangle((0, y0, W, y1 + 1), fill=col)
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).ellipse((cx - R * .76, cy - R * .76,
                                  cx + R * .76, cy + R * .76), fill=255)
    face = Image.composite(Image.alpha_composite(face, grad), face, mask)
    im.paste(face, (0, 0), face)

    d = ImageDraw.Draw(im)
    # inner hairline
    d.ellipse((cx - R * .80, cy - R * .80, cx + R * .80, cy + R * .80),
              outline=(255, 232, 170, 200), width=max(2, int(R * .035)))

    # ---- crystal: classic cut gem, flat crown + pointed pavilion ----
    r = R * 0.54
    crater_l = (cx - r * 0.80, cy - r * 0.12)
    crown_l = (cx - r * 0.40, cy - r * 0.66)
    crown_r = (cx + r * 0.40, cy - r * 0.66)
    crater_r = (cx + r * 0.80, cy - r * 0.12)
    tip = (cx, cy + r * 0.98)

    # body
    d.polygon([crown_l, crown_r, crater_r, tip, crater_l], fill=JADE_MD)
    # pavilion facets
    d.polygon([crater_l, tip, (cx, cy - r * 0.12)], fill=(52, 170, 142, 255))
    d.polygon([crater_r, tip, (cx, cy - r * 0.12)], fill=(26, 116, 98, 255))
    # crown facets
    d.polygon([crown_l, crown_r, (cx, cy - r * 0.18)], fill=JADE_LT)
    d.polygon([crown_l, crater_l, (cx, cy - r * 0.18)], fill=(96, 208, 176, 255))
    d.polygon([crown_r, crater_r, (cx, cy - r * 0.18)], fill=(64, 186, 158, 255))
    # specular sliver
    d.polygon([(cx - r * 0.06, cy - r * 0.60), (cx + r * 0.06, cy - r * 0.58),
               (cx + r * 0.03, cy + r * 0.30), (cx - r * 0.02, cy + r * 0.28)],
              fill=ICE + (240,))
    # silhouette line
    d.line([crown_l, crown_r, crater_r, tip, crater_l, crown_l],
           fill=(255, 222, 150, 230), width=max(2, int(R * .042)))

    if detailed:
        # sparkle
        sx, sy, sr = cx + R * .58, cy - R * .58, R * .17
        d.polygon([(sx, sy - sr), (sx + sr * .30, sy - sr * .30),
                   (sx + sr, sy), (sx + sr * .30, sy + sr * .30),
                   (sx, sy + sr), (sx - sr * .30, sy + sr * .30),
                   (sx - sr, sy), (sx - sr * .30, sy - sr * .30)],
                  fill=(255, 255, 255, 235))

    # soft outer glow ring so it pops on the dark HUD
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse((cx - R, cy - R, cx + R, cy + R),
                                 outline=(255, 214, 130, 120),
                                 width=max(2, int(R * .08)))
    glow = glow.filter(ImageFilter.GaussianBlur(R * .08))
    im = Image.alpha_composite(glow, im)

    return im.resize((w, h), Image.LANCZOS)


def main():
    jobs = [
        ("Assets/ThirdParty/HC_StarterPack/UI sprites/Currency/HC_CoinIconShiny.png", 128, 128, True),
        ("Assets/_Content/2D/Sprites/Icon_ImageIcon_Glod01_s.png", 63, 65, False),
        ("Assets/_Content/2D/Sprites/Icon_ImageIcon_Glod01_l.png", 100, 107, True),
        ("Assets/_Content/2D/Sprites/Icon_ImageIcon_Glod01_l_d.png", 100, 106, True),
    ]
    for rel, w, h, det in jobs:
        p = os.path.join(ROOT, rel)
        if not os.path.exists(p):
            print("  !! missing", p)
            continue
        im = jade_coin(w, h, det)
        im.save(p, "PNG")
        print("   ->", rel, im.size)

    # what the player sees on the HUD (~40 px)
    src = Image.open(os.path.join(
        ROOT, "Assets/ThirdParty/HC_StarterPack/UI sprites/Currency/HC_CoinIconShiny.png"))
    bg = Image.new("RGBA", (40, 40), (16, 52, 46, 255))
    bg.alpha_composite(src.convert("RGBA").resize((40, 40), Image.LANCZOS))
    bg.convert("RGB").resize((160, 160), Image.NEAREST).save(
        os.path.join(ROOT, "_uitools/wangchuan/sim_coin40.png"))
    print("   sim -> sim_coin40.png")


if __name__ == "__main__":
    main()
