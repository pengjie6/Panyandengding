# -*- coding: utf-8 -*-
"""反查真正被游戏使用的图片资源：从场景/prefab/材质/资源中搜索图片 GUID 引用。
   只读脚本，不修改任何文件。"""
import os, re, json, collections

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
ASSETS = os.path.join(ROOT, 'Assets')

# 1. 收集所有图片的 GUID
guid2img = {}
for dp, dns, fns in os.walk(ASSETS):
    for fn in fns:
        if fn.lower().endswith(('.png', '.jpg', '.jpeg', '.tga', '.psd', '.bmp')):
            meta = os.path.join(dp, fn + '.meta')
            if not os.path.exists(meta):
                continue
            try:
                s = open(meta, encoding='utf-8', errors='ignore').read()
            except Exception:
                continue
            m = re.search(r'^guid:\s*([0-9a-f]{32})', s, re.M)
            if m:
                guid2img[m.group(1)] = os.path.relpath(os.path.join(dp, fn), ROOT).replace('\\', '/')

print('图片总数(有meta):', len(guid2img))

# 2. 读取所有"可能引用图片"的文本文件（游戏相关范围）
consumer_ext = ('.unity', '.prefab', '.mat', '.asset', '.controller', '.anim',
                '.playable', '.overridecontroller', '.spriteatlas', '.cs')
consumers = []
for dp, dns, fns in os.walk(ASSETS):
    for fn in fns:
        if fn.lower().endswith(consumer_ext):
            consumers.append(os.path.join(dp, fn))

# 引用来源归类
ref_src = collections.defaultdict(set)   # guid -> set(consumer relpath)
pat_guid = re.compile(r'\b[0-9a-f]{32}\b')
for c in consumers:
    try:
        s = open(c, encoding='utf-8', errors='ignore').read()
    except Exception:
        continue
    if not s:
        continue
    for g in pat_guid.findall(s):
        if g in guid2img:
            ref_src[g].add(os.path.relpath(c, ROOT).replace('\\', '/'))

used = {g: p for g, p in guid2img.items() if g in ref_src}
print('被 GUID 引用的图片:', len(used))

# 3. 分类
def classify(p):
    low = p.lower()
    if low.startswith('assets/ad_sdk/') or low.startswith('assets/adsdk/'):
        return 'AdSDK'
    if low.startswith('assets/_content/'):
        if '/2d/' in low or '/icons' in low or '/logos' in low or '/sprites' in low:
            return 'Content_2D'
        if '/textures' in low or '/materials' in low or '/materils' in low:
            return 'Content_Tex'
        if '/vfx' in low or '/particle' in low:
            return 'Content_VFX'
        return 'Content_Other'
    if low.startswith('assets/resources'):
        return 'Resources'
    if low.startswith('assets/gui pro kit') or low.startswith('assets/thirdparty/hc_starterpack'):
        return 'ThirdPartyUI'
    if low.startswith('assets/doozy'):
        return 'Doozy'
    if low.startswith('assets/feel'):
        return 'Feel'
    if low.startswith('assets/plugins'):
        return 'Plugins'
    return 'Other'

cats = collections.defaultdict(list)
for g, p in used.items():
    cats[classify(p)].append((p, len(ref_src[g]), sorted(ref_src[g])))

out = {
    'total_images': len(guid2img),
    'used_count': len(used),
    'categories': {},
}
with open(os.path.join(ROOT, '_uitools', 'used_images.json'), 'w', encoding='utf-8') as f:
    for cat, items in sorted(cats.items()):
        items.sort(key=lambda x: (-x[1], x[0]))
        out['categories'][cat] = [
            {'path': p, 'ref_count': n, 'referenced_by': src[:6]} for p, n, src in items
        ]
        print('\n===== %s (%d) =====' % (cat, len(items)))
        for p, n, src in items:
            print('  [%d] %s' % (n, p))
    json.dump(out, f, ensure_ascii=False, indent=2)

print('\n结果已写入 _uitools/used_images.json')
