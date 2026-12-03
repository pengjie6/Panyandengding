import os, time, urllib.parse, urllib.request, io, sys
from PIL import Image

OUT = r"D:/unitystudy/project/55/_uitools/gen/art"
os.makedirs(OUT, exist_ok=True)

BASE = ("dreamy fantasy night, deep indigo and violet, silver moonlight, glowing stardust, "
        "soft wind ribbons, ethereal atmosphere, hand-painted mobile game art, highly detailed, "
        "no text, no letters, no watermark, no logo")

JOBS = [
    ("skybox", 1536, 768, "seamless equirectangular panorama of a dreamy night sky, deep indigo and violet nebula, milky way band, thousands of tiny stars, soft silver moon glow, wispy clouds, fantasy game skybox"),
    ("logo_art", 768, 768, "circular emblem, a silver crescent moon gently embraced by flowing wind ribbons, surrounded by tiny golden stars, deep indigo background with nebula glow, elegant symmetrical composition, fantasy game logo emblem"),
    ("splash_bg", 768, 768, "dreamy night landscape, misty mountains under a starry galaxy sky, a floating stone path leading upward, a small glowing lantern, wispy clouds and fireflies, fantasy mobile game splash art"),
    ("coin", 512, 512, "glowing round coin made of starlight, crescent moon engraved on it, golden and violet, sparkling dust, game currency icon, centered, deep indigo background"),
    ("key", 512, 512, "ornate key made of starlight and silver, crescent moon shaped head, glowing violet gem, game item icon, centered, deep indigo background"),
    ("chest", 512, 512, "glowing treasure chest of dark wood and gold overflowing with tiny stars, magical violet glow, game reward icon, centered, deep indigo background"),
    ("crown", 512, 512, "elegant crown of golden stars and a crescent moon, glowing, game achievement icon, centered, deep indigo background"),
    ("fail", 512, 512, "glowing violet crystal orb with a soft sleeping face glowing inside, ethereal, game failure icon, centered, deep indigo background"),
    ("cart", 512, 512, "small mystical lantern shop stall with hanging star charms, warm gold glow, game shop icon, centered, deep indigo background"),
    ("settings", 512, 512, "crescent moon merged with a mechanical gear, silver and violet glow, game settings icon, centered, deep indigo background"),
    ("tap", 512, 512, "glowing fingertip touching a ripple of starlight with sparkles, game tutorial tap icon, centered, deep indigo background"),
    ("loading", 512, 512, "spiral galaxy swirl of violet and gold stardust, glowing, game loading icon, centered, deep indigo background"),
    ("hero", 512, 512, "cute little wooden puppet wind spirit with glowing eyes, floating in night sky, starry cape, chibi, game character portrait, centered, deep indigo background"),
    ("reward_bar", 1024, 256, "wide horizontal button bar, glowing gold and violet gradient, ornate silver filigree edges, soft light bloom, game ui button, empty center"),
    ("ad_pill", 640, 384, "wide horizontal dark indigo pill button with warm gold rim light and subtle star texture, empty center, game ui button"),
    ("btn_pill", 768, 256, "wide horizontal glowing violet pill button with gold rim light, soft inner glow, game ui button, empty center"),
    ("sidebar_icon", 512, 512, "circular menu icon with three horizontal star lines, silver on deep violet, glowing rim, game ui icon, centered"),
    ("panel_bg", 768, 696, "rounded rectangular ui panel, deep indigo glass with violet nebula gradient, thin gold border, soft glow, game ui frame, empty, nothing inside"),
    ("hat_cat", 512, 512, "cute cat ear hat for a small wooden puppet, starry night colors, glowing trim, game cosmetic item icon, centered, deep indigo background"),
    ("hat_dino", 512, 512, "cute little dragon hood hat for a small wooden puppet, starry night colors, glowing trim, game cosmetic item icon, centered, deep indigo background"),
    ("hat_mouse", 512, 512, "cute mouse ear hood hat for a small wooden puppet, starry night colors, glowing trim, game cosmetic item icon, centered, deep indigo background"),
    ("hat_panda", 512, 512, "cute panda hood hat for a small wooden puppet, starry night colors, glowing trim, game cosmetic item icon, centered, deep indigo background"),
    ("hat_rooster", 512, 512, "cute rooster crest hat for a small wooden puppet, starry night colors, glowing trim, game cosmetic item icon, centered, deep indigo background"),
    ("hat_default", 512, 512, "simple elegant starry night pointed hat for a small wooden puppet, glowing trim, game cosmetic item icon, centered, deep indigo background"),
]


def fetch(name, w, h, prompt, seed):
    q = urllib.parse.quote(prompt + ", " + BASE)
    url = ("https://image.pollinations.ai/prompt/%s?width=%d&height=%d&seed=%d&nologo=true&model=flux"
           % (q, w, h, seed))
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=180) as r:
        data = r.read()
    im = Image.open(io.BytesIO(data))
    im.load()
    return im.convert('RGB')


def main():
    log = open(os.path.join(OUT, 'log.txt'), 'a', encoding='utf-8')
    for i, (name, w, h, p) in enumerate(JOBS):
        path = os.path.join(OUT, name + '.png')
        if os.path.exists(path) and os.path.getsize(path) > 5000:
            continue
        for attempt in range(8):
            try:
                im = fetch(name, w, h, p, 1000 + i * 37)
                im.save(path, quality=95)
                log.write('%s ok %s\n' % (name, im.size)); log.flush()
                print(name, 'ok', im.size, flush=True)
                break
            except Exception as e:
                msg = str(e)[:160]
                log.write('%s try%d fail %s\n' % (name, attempt, msg)); log.flush()
                print(name, 'retry', attempt, msg, flush=True)
                time.sleep(50)
        time.sleep(50)
    log.write('DONE\n'); log.flush()
    print('ALL DONE', flush=True)


main()
