# -*- coding: utf-8 -*-
"""验证：所有静态 prefab 中文文案，是否都能被新建脚本的映射表替换。"""
import re, glob, os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))

texts = set()
for f in glob.glob(os.path.join(ROOT, 'Assets/_Content/Prefab/UI/*.prefab')):
    s = open(f, encoding='utf-8', errors='ignore').read()
    for m in re.finditer(r'm_text:\s*"([^"]+)"', s):
        t = m.group(1)
        try:
            dec = t.encode().decode('unicode_escape')
        except Exception:
            dec = t
        if re.search(r'[\u4e00-\u9fff]', dec):
            texts.add(dec)

print('静态中文文案:', sorted(texts))

maps = {}
for f in glob.glob(os.path.join(ROOT, 'Assets/_Content/Scripts/Reskin/*.cs')):
    s = open(f, encoding='utf-8').read()
    for m in re.finditer(r'new\[\]\s*\{\s*"((?:\\u[0-9a-fA-F]{4}|[^"])+)"\s*,\s*"((?:\\u[0-9a-fA-F]{4}|[^"])+)"', s):
        a = re.sub(r'\\u([0-9a-fA-F]{4})', lambda x: chr(int(x.group(1), 16)), m.group(1))
        b = re.sub(r'\\u([0-9a-fA-F]{4})', lambda x: chr(int(x.group(1), 16)), m.group(2))
        maps[a] = b

print('映射表条目:', len(maps))
print()

def will_change(t):
    return any(a and a in t for a in maps)

missing = []
for t in sorted(texts):
    flag = 'OK  ' if will_change(t) else 'MISS'
    print('%s %s' % (flag, t))
    if not will_change(t):
        missing.append(t)

print()
print('未覆盖文案:', missing if missing else '无 —— 全部会被运行时替换 ✓')
