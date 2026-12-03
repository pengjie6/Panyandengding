# -*- coding: utf-8 -*-
"""批量替换文案、文本颜色与 UI 染色，让整体变成「星河夜色」主题。"""
import os, re, glob

ROOT = "D:/unitystudy/project/55/Assets/"
TARGETS = []
for pat in ["_Content/Prefab/UI/**/*.prefab", "AdSDK/Resources/*.prefab"]:
    TARGETS += glob.glob(os.path.join(ROOT, pat), recursive=True)

TEXT_MAP = [
    ("开启神秘宝箱！", "开启星匣！"),
    ("关卡完成！", "星河已跨越"),
    ("挑战失败", "星路中断"),
    ("加载中...", "星河加载中..."),
    ("添加金币", "添加星屑"),
    ("看广告获得奖励", "看视频得星屑"),
    ("继续", "再试一次"),
    ("领取", "收下"),
    ("商店", "星铺"),
    ("金币", "星屑"),
    ("清除", "清空"),
    ("跳过", "掠过"),
]

COLOR_MAP = [
    ((1.0, 0.71, 0.0, 1.0), (1.0, 0.80, 0.38, 1.0)),
    ((1.0, 0.76, 0.0, 1.0), (1.0, 0.80, 0.38, 1.0)),
    ((1.0, 0.63, 0.11, 1.0), (1.0, 0.78, 0.42, 1.0)),
    ((0.63, 0.94, 1.0, 1.0), (0.78, 0.70, 1.0, 1.0)),
    ((0.31, 0.8, 1.0, 1.0), (0.42, 0.34, 0.72, 1.0)),
    ((0.08, 0.47, 0.8, 1.0), (0.10, 0.10, 0.24, 1.0)),
    ((0.0, 0.94, 1.0, 0.45), (1.0, 0.82, 0.5, 0.30)),
    ((0.29, 0.41, 0.55, 1.0), (0.20, 0.22, 0.42, 1.0)),
    ((0.91, 0.91, 0.91, 1.0), (0.86, 0.88, 1.0, 1.0)),
    ((0.08, 0.67, 0.56, 1.0), (0.11, 0.10, 0.26, 1.0)),
    ((0.0, 1.0, 0.5, 1.0), (0.09, 0.08, 0.20, 1.0)),
    ((0.9, 0.34, 0.61, 1.0), (0.56, 0.38, 0.95, 1.0)),
    ((0.0, 0.52, 0.5, 1.0), (0.26, 0.17, 0.52, 1.0)),
    ((0.81, 1.0, 0.4, 0.36), (1.0, 0.86, 0.55, 0.30)),
    ((1.0, 0.97, 0.0, 1.0), (1.0, 0.86, 0.42, 1.0)),
    ((0.0, 0.71, 0.37, 1.0), (0.20, 0.18, 0.38, 1.0)),
    ((0.46, 0.24, 0.8, 1.0), (0.42, 0.26, 0.72, 1.0)),
    ((0.31, 0.25, 0.8, 1.0), (0.28, 0.22, 0.60, 1.0)),
    ((0.99, 0.36, 0.41, 1.0), (0.95, 0.55, 0.62, 1.0)),
    ((1.0, 0.33, 0.36, 1.0), (0.62, 0.42, 0.95, 1.0)),
    ((1.0, 0.6, 0.0, 1.0), (1.0, 0.76, 0.34, 1.0)),
    ((1.0, 0.85, 0.0, 1.0), (0.72, 0.60, 1.0, 1.0)),
    ((0.46, 0.92, 0.88, 1.0), (0.66, 0.78, 1.0, 1.0)),
    ((1.0, 0.68, 0.12, 1.0), (0.55, 0.38, 0.95, 1.0)),
    ((0.13, 0.88, 0.0, 1.0), (1.0, 0.78, 0.36, 1.0)),
    ((0.28, 0.78, 1.0, 1.0), (0.42, 0.36, 0.86, 1.0)),
    ((0.55, 0.48, 1.0, 0.55), (0.62, 0.54, 1.0, 0.45)),
    ((0.44, 0.11, 0.05, 1.0), (1.0, 0.96, 0.88, 1.0)),
    ((0.2, 0.2, 0.2, 1.0), (1.0, 0.96, 0.88, 1.0)),
    ((0.2, 0.41, 0.33, 1.0), (0.93, 0.91, 1.0, 1.0)),
]

CREAM = (1.0, 0.96, 0.88, 1.0)


def fmt(c):
    return "{r: %s, g: %s, b: %s, a: %s}" % tuple(("%g" % v) for v in c)


def lum(c):
    return 0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]


changed_files = []


def process(path):
    src = open(path, encoding='utf-8', errors='ignore').read()
    out = src
    # 文案
    def esc(t):
        return "".join(ch if ord(ch) < 128 else "\\u%04X" % ord(ch) for ch in t)

    for a, b in TEXT_MAP:
        for x, y in ((a, b), (esc(a), esc(b))):
            out = out.replace('"%s"' % x, '"%s"' % y)
    # 染色（按数值就近匹配，Unity 存的是 gamma 空间浮点）
    def snap(m):
        pre = m.group(1)
        vals = tuple(float(m.group(i)) for i in range(2, 6))
        best, bd = None, 0.035
        for old, new in COLOR_MAP:
            d = max(abs(vals[i] - old[i]) for i in range(4))
            if d < bd:
                best, bd = new, d
        return pre + fmt(best) if best else m.group(0)

    out = re.sub(r"(m_Color: |m_fontColor: )\{r: ([-\d.]+), g: ([-\d.]+), b: ([-\d.]+), a: ([-\d.]+)\}",
                 snap, out)
    # 文本颜色（暗色文字改成暖白）
    def fix_text(m):
        block = m.group(0)
        if "m_fontColor:" not in block:
            return block
        c = re.search(r"m_fontColor: \{r: ([-\d.]+), g: ([-\d.]+), b: ([-\d.]+), a: ([-\d.]+)\}", block)
        if not c:
            return block
        vals = tuple(float(x) for x in c.groups())
        if lum(vals) >= 0.55:
            return block
        block = re.sub(r"m_fontColor: \{[^}]*\}", fmt(CREAM), block)
        block = re.sub(r"m_fontColor32:\s*\n?\s*\{[^}]*\}",
                       "{r: 255, g: 245, b: 224, a: 255}", block)
        return block
    out = re.sub(r"--- !u!114 &[^\n]*\n(?:.*\n)*?(?=--- !u!|\Z)", fix_text, out)

    def fix_legacy(m):
        block = m.group(0)
        if "m_FontData" not in block:
            return block
        c = re.search(r"m_Color: \{r: ([-\d.]+), g: ([-\d.]+), b: ([-\d.]+), a: ([-\d.]+)\}", block)
        if not c:
            return block
        vals = tuple(float(x) for x in c.groups())
        if lum(vals) >= 0.55:
            return block
        return re.sub(r"m_Color: \{[^}]*\}", fmt(CREAM), block, count=1)
    out = re.sub(r"--- !u!114 &[^\n]*\n(?:.*\n)*?(?=--- !u!|\Z)", fix_legacy, out)

    if out != src:
        open(path, 'w', encoding='utf-8').write(out)
        changed_files.append(os.path.basename(path))


for p in TARGETS:
    try:
        process(p)
    except Exception as e:
        print("ERR", p, e)

print("changed prefabs:", len(changed_files))
for c in changed_files:
    print(" ", c)

# 关卡名
lv = ROOT + "_Content/Levels/Levels List.asset"
names = ["晚风初起", "星屑小径", "月影回廊", "流萤台阶", "云上轻舟",
         "银河浅滩", "星轨回旋", "夜莺低语", "碎星瀑布", "风起星涌",
         "月海浮桥", "星尘回廊", "长夜拾光", "揽星之巅", "星河尽头"]
s = open(lv, encoding='utf-8', errors='ignore').read()
for i, nm in enumerate(names, start=1):
    s = s.replace("- _levelName: Level %d\n" % i, "- _levelName: %s\n" % nm)
open(lv, 'w', encoding='utf-8').write(s)
print("levels renamed")

# 应用名
ps = "D:/unitystudy/project/55/ProjectSettings/ProjectSettings.asset"
t = open(ps, encoding='utf-8', errors='ignore').read()
t = t.replace("productName: Puppet Climb 3D", "productName: 晚风轻揽星河")
open(ps, 'w', encoding='utf-8').write(t)
print("productName updated")
