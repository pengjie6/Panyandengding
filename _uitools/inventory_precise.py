# -*- coding: utf-8 -*-
"""精确盘点：只统计被【游戏运行场景/游戏prefab/Resources/_Content】引用的图片。"""
import os, re, json, collections

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
ASSETS = os.path.join(ROOT, 'Assets')

# 图片 GUID
guid2img = {}
for dp, dns, fns in os.walk(ASSETS):
    for fn in fns:
        if fn.lower().endswith(('.png', '.jpg', '.jpeg', '.tga', '.psd', '.bmp')):
            meta = os.path.join(dp, fn + '.meta')
            if not os.path.exists(meta): continue
            try: s = open(meta, encoding='utf-8', errors='ignore').read()
            except Exception: continue
            m = re.search(r'^guid:\s*([0-9a-f]{32})', s, re.M)
            if m: guid2img[m.group(1)] = os.path.relpath(os.path.join(dp, fn), ROOT).replace('\\','/')

# 游戏运行时的消费者：主场景 + 关卡场景 + 游戏prefab + Resources + 材质 + 代码引用
def is_game_consumer(rel):
    r = rel.lower()
    if r.startswith('assets/_content/'): return True
    if r.startswith('assets/resources/'): return True
    if r.startswith('assets/adsdk/'): return True
    if r.startswith('assets/gui pro kit'): return True
    if r.startswith('assets/thirdparty/hc_starterpack'): return True
    if r.startswith('assets/thirdparty/joystick pack'): return True
    return False

consumers = []
for dp, dns, fns in os.walk(ASSETS):
    for fn in fns:
        if fn.lower().endswith(('.unity', '.prefab', '.mat', '.asset', '.controller', '.anim', '.cs')):
            rel = os.path.relpath(os.path.join(dp, fn), ROOT).replace('\\','/')
            if is_game_consumer(rel):
                consumers.append((rel, os.path.join(dp, fn)))

ref_src = collections.defaultdict(set)
pat_guid = re.compile(r'\b[0-9a-f]{32}\b')
for rel, full in consumers:
    try: s = open(full, encoding='utf-8', errors='ignore').read()
    except Exception: continue
    for g in pat_guid.findall(s):
        if g in guid2img: ref_src[g].add(rel)

# 直接按文件名的代码引用（Resources.Load 等）
for rel, full in consumers:
    if not rel.endswith('.cs'): continue
    try: s = open(full, encoding='utf-8', errors='ignore').read()
    except Exception: continue
    for p, img in guid2img.items():
        base = os.path.splitext(os.path.basename(img))[0]
        if re.search(r'[\'"]' + re.escape(base) + r'[\'"]', s):
            ref_src[p].add(rel + ' [code-name]')

used = sorted(((guid2img[g], len(src), sorted(src)) for g, src in ref_src.items()), key=lambda x:(-x[1], x[0]))

out = {'count':len(used), 'items':[{'path':p,'ref':n,'by':s} for p,n,s in used]}
with open(os.path.join(ROOT,'_uitools','used_precise.json'),'w',encoding='utf-8') as f:
    json.dump(out,f,ensure_ascii=False,indent=2)

print('游戏相关消费者文件数:', len(consumers))
print('精确引用的图片数:', len(used))
for p,n,s in used:
    print('[%2d] %s' % (n,p))
