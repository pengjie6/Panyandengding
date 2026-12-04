# -*- coding: utf-8 -*-
r"""Replace ALL display text to the 闯障登顶望川 (Jade Summit) theme.
Handles Unity \uXXXX escapes AND literal UTF-8. Also handles colors for legibility.

Text map targets:
  product/game name, currency, shop/chest names, level names,
  win/lose/loading copy, ad copy, share text, code comments.
"""
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
A = os.path.join(ROOT, "Assets")


def esc(s):
    r"""UTF-8 string -> Unity \uXXXX escaped form (uppercase hex)"""
    return "".join(ch if ord(ch) < 128 else "\\u%04X" % ord(ch) for ch in s)


# direct UTF-8 replacements (for .cs and literal files)
TEXT_MAP = [
    # game name / share
    ("晚风轻揽星河", "闯障登顶望川"),
    ("攀岩我最溜", "闯障登顶望川"),
    ("我在攀岩我最溜中取得了高分，快来挑战我吧！", "我在闯障登顶望川登上了高峰，快来超越我吧！"),
    # currency & economy words
    ("星屑", "岳晶"),
    ("星铺", "云巅铺"),
    ("星匣", "登顶宝匣"),
    ("开启星匣！", "开启登顶宝匣！"),
    # status copy
    ("星河加载中...", "攀峰加载中..."),
    ("星河已跨越", "登顶望川"),
    ("星路中断", "攀登受挫"),
    ("再试一次", "再攀一次"),
    ("掠过", "跳过"),
    ("清空", "重置"),
    ("收下", "领走"),
    # ad copy
    ("看视频得岳晶", "看视频得岳晶"),
    ("添加岳晶", "添加岳晶"),
    ("看广告领星屑", "看广告领岳晶"),
    # comment
    ("新 Logo（闯障登顶望川）", "新 Logo（闯障登顶望川）"),
]

# level names → jade-summit climbing theme (15)
LEVEL_MAP = [
    ("晚风初起", "旭日初登"),
    ("星屑小径", "碎晶山径"),
    ("月影回廊", "苍崖回廊"),
    ("流萤台阶", "流云石阶"),
    ("云上轻舟", "云海浮舟"),
    ("银河浅滩", "溪谷浅滩"),
    ("星轨回旋", "盘山回旋"),
    ("夜莺低语", "松涛低语"),
    ("碎星瀑布", "碎晶飞瀑"),
    ("风起星涌", "风起云涌"),
    ("月海浮桥", "云海浮桥"),
    ("星尘回廊", "绝壁栈道"),
    ("长夜拾光", "破晓登程"),
    ("揽星之巅", "凌云之巅"),
    ("星河尽头", "望川之巅"),
]


def apply_to_file(path, pairs):
    """apply pairs of (find_utf8, replace_utf8) in both raw and escaped forms"""
    if not os.path.exists(path):
        return 0, "MISSING"
    raw = open(path, encoding="utf-8", errors="ignore").read()
    orig = raw
    cnt = 0
    for a, b in pairs:
        if a == b:
            continue
        # literal UTF-8
        if a in raw:
            cnt += raw.count(a)
            raw = raw.replace(a, b)
        # \uXXXX escaped (Unity) - both upper and lower hex
        ea, eb = esc(a), esc(b)
        for form in (ea, ea.lower()):
            if form in raw and form != eb:
                cnt += raw.count(form)
                raw = raw.replace(form, eb)
        # mixed: string may already be replaced partially (e.g. 星屑->岳晶 done first)
    if raw != orig:
        open(path, "w", encoding="utf-8", newline="").write(raw)
    return cnt, "OK"


def main():
    all_pairs = TEXT_MAP + LEVEL_MAP
    changed = 0

    # 1) all Unity YAML files under game-relevant dirs
    roots = [
        "Assets/_Content",
        "Assets/AdSDK",
        "Assets/ThirdParty/HC_StarterPack/UI Placeholders",
        "Assets/Scenes",
        "ProjectSettings",
    ]
    exts = (".prefab", ".asset", ".unity", ".controller", ".mat")
    files = []
    for rel in roots:
        base = os.path.join(ROOT, rel)
        if not os.path.isdir(base):
            continue
        for dp, _, fs in os.walk(base):
            for f in fs:
                if f.endswith(exts):
                    files.append(os.path.join(dp, f))
    # ProjectSettings.asset is directly in ProjectSettings
    ps = os.path.join(ROOT, "ProjectSettings", "ProjectSettings.asset")
    if os.path.exists(ps):
        files.append(ps)

    for p in files:
        n, st = apply_to_file(p, all_pairs)
        if n:
            changed += 1
            print("TEXT %-72s %d" % (os.path.relpath(p, ROOT), n))

    # 2) C# scripts (literal UTF-8 only)
    for rel in ["Assets/_Content/Scripts", "Assets/AdSDK/Scripts"]:
        base = os.path.join(ROOT, rel)
        if not os.path.isdir(base):
            continue
        for dp, _, fs in os.walk(base):
            for f in fs:
                if f.endswith(".cs"):
                    p = os.path.join(dp, f)
                    n, st = apply_to_file(p, TEXT_MAP)
                    if n:
                        changed += 1
                        print("CODE %-72s %d" % (os.path.relpath(p, ROOT), n))

    print("DONE files changed:", changed)


if __name__ == "__main__":
    main()
