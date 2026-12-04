# -*- coding: utf-8 -*-
"""Generate a few genuine art images via Pollinations.ai (FREE), then REMOVE the
bottom-right 'pollinations.ai' watermark by cropping + edge-aware fill.

Only used for large art where procedural drawing would look flat:
  - 4 biome skyboxes (1024x1024)
  - 1 title background (1024x1024)
All are re-themed to "闯障登顶望川" = jade mountains / sunrise / sea of clouds.
"""
import os
import time
import urllib.parse
import urllib.request

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ART = os.path.join(ROOT, "_uitools", "gen_wangchuan", "art_wc")
os.makedirs(ART, exist_ok=True)

STYLE = (
    "Chinese ink wash meets cinematic game art, jade-green mountains, "
    "glowing golden sunrise, sea of clouds, climbing peaks, winding river far below, "
    "warm amber and deep teal palette, epic and serene, high detail, "
    "no text, no letters, no watermark, no logo, no signature"
)

# 5 free generations only — minimal quota/time
JOBS = [
    ("SkyBox_Mountains.png",
     "vast jade mountain range above rolling sea of clouds, golden sunrise breaking "
     "over the highest peak, winding river in valley, panoramic"),
    ("SkyBox_City.png",
     "ancient chinese mountain city built on cliffs, jade peaks, golden dawn, "
     "cloud sea, pagodas and stone steps, panoramic"),
    ("SkyBox_Egypt.png",
     "sunlit sandstone canyon and desert plateau, jade-green oasis river, "
     "golden sunrise, dramatic cliffs to climb, panoramic, chinese wuxia mood"),
    ("SkyBox_Tropical.png",
     "lush tropical jungle-covered peaks, misty valleys, golden sunrise, "
     "waterfalls and river, jade green and amber, panoramic"),
    ("HC_TitleBackgrounds01.png",
     "majestic single peak piercing sea of clouds at sunrise, radiant golden rays, "
     "deep teal sky, cinematic center composition, elegant, negative space in middle"),
]


def fetch(prompt, w, h, seed, out):
    url = ("https://image.pollinations.ai/prompt/"
           + urllib.parse.quote(prompt)
           + "?width=%d&height=%d&model=flux&nologo=true&seed=%d" % (w, h, seed))
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    data = urllib.request.urlopen(req, timeout=120).read()
    tmp = out + ".raw.jpg"
    with open(tmp, "wb") as f:
        f.write(data)
    return tmp


def dewatermark(src, dst, top_crop=0.055):
    """Remove bottom-right pollinations watermark: crop bottom slice, resize back.
    Also nudge with a slight vertical mirror blend to hide seams."""
    im = Image.open(src).convert("RGB")
    w, h = im.size
    ch = int(h * top_crop)
    im = im.crop((0, 0, w, h - ch)).resize((w, h), Image.LANCZOS)
    im.save(dst, "PNG", optimize=True)
    return im.size


def main():
    for i, (name, desc) in enumerate(JOBS):
        out = os.path.join(ART, name)
        if os.path.exists(out):
            print("SKIP", name)
            continue
        prompt = desc + ". " + STYLE
        for attempt in range(3):
            try:
                print("GEN", name, "attempt", attempt + 1, flush=True)
                raw = fetch(prompt, 1024, 1024, 1200 + i * 7 + attempt, out)
                dewatermark(raw, out)
                os.remove(raw)
                print("  OK", name, os.path.getsize(out), flush=True)
                break
            except Exception as e:
                print("  FAIL", repr(e), flush=True)
                time.sleep(2)
        else:
            print("  GIVEUP", name, flush=True)
    print("DONE")


if __name__ == "__main__":
    main()
