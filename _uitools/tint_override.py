# -*- coding: utf-8 -*-
"""按对象名精确调整按钮/面板底色，保证浅色文字对比度。"""
import os, re, glob

ROOT = "D:/unitystudy/project/55/Assets/"
FILES = glob.glob(ROOT + "_Content/Prefab/UI/**/*.prefab", recursive=True) + \
        glob.glob(ROOT + "AdSDK/Resources/*.prefab")

OVERRIDE = {
    "ClaimButton": (0.40, 0.30, 0.74, 1.0),
    "RestartButton": (0.40, 0.30, 0.74, 1.0),
    "Button - Claim": (0.40, 0.30, 0.74, 1.0),
    "Button - BuySkin": (0.40, 0.30, 0.74, 1.0),
    "ButtonShop": (0.36, 0.28, 0.68, 1.0),
    "Title": (0.36, 0.28, 0.68, 1.0),
    "Button - ExitButton": (0.42, 0.30, 0.74, 1.0),
    "Panel": (0.16, 0.15, 0.32, 1.0),
    "SkinUi": (0.10, 0.09, 0.20, 1.0),
    "TableFrame": (0.16, 0.15, 0.32, 1.0),
}


def fmt(c):
    return "{r: %s, g: %s, b: %s, a: %s}" % tuple(("%g" % v) for v in c)


def process(path):
    txt = open(path, encoding='utf-8', errors='ignore').read()
    docs = re.split(r"(?=--- !u!)", txt)
    # 文件名ID -> 名字
    names = {}
    for d in docs:
        m = re.match(r"--- !u!1 &(\d+)", d)
        if m:
            nm = re.search(r"m_Name: (.*)", d)
            if nm:
                names[m.group(1)] = nm.group(1).strip()
    changed = False
    for i, d in enumerate(docs):
        if not d.startswith("--- !u!114"):
            continue
        g = re.search(r"m_GameObject: \{fileID: (\d+)\}", d)
        if not g:
            continue
        nm = names.get(g.group(1))
        if nm not in OVERRIDE:
            continue
        if "m_Sprite:" not in d:
            continue
        new = OVERRIDE[nm]
        d2 = re.sub(r"m_Color: \{[^}]*\}", "m_Color: " + fmt(new), d, count=1)
        if d2 != d:
            docs[i] = d2
            changed = True
    if changed:
        open(path, 'w', encoding='utf-8').write("".join(docs))
        print("updated", os.path.basename(path))


for f in FILES:
    process(f)
