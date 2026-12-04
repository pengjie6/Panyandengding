# -*- coding: utf-8 -*-
"""Scan CURRENTLY referenced images in the Unity project.
Read-only. Writes _uitools/current_images.json.

Uses .meta GUID -> asset path mapping, then searches all .unity/.prefab/.mat/.asset
for those GUIDs. Also records runtime Resources.Load sprite names.
"""
import json
import os
import re
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, "Assets")
OUT = os.path.join(ROOT, "_uitools", "current_images.json")

IMG_EXT = (".png", ".jpg", ".jpeg", ".psd", ".tga", ".bmp", ".gif")


def build_guid_map():
    g2p = {}
    for dirpath, _dirs, files in os.walk(ASSETS):
        for f in files:
            if not f.lower().endswith(IMG_EXT):
                continue
            full = os.path.join(dirpath, f)
            meta = full + ".meta"
            if not os.path.exists(meta):
                continue
            try:
                txt = open(meta, encoding="utf-8", errors="ignore").read()
            except Exception:
                continue
            m = re.search(r"^guid:\s*([0-9a-f]{32})", txt, re.M)
            if m:
                g2p[m.group(1)] = os.path.relpath(full, ASSETS).replace("\\", "/")
    return g2p


def scan_refs(g2p):
    refs = {g: [] for g in g2p}
    text_ext = (".unity", ".prefab", ".mat", ".asset")
    for dirpath, _dirs, files in os.walk(ASSETS):
        for f in files:
            if not f.lower().endswith(text_ext):
                continue
            full = os.path.join(dirpath, f)
            try:
                txt = open(full, encoding="utf-8", errors="ignore").read()
            except Exception:
                continue
            rel = os.path.relpath(full, ASSETS).replace("\\", "/")
            for g in set(re.findall(r"[0-9a-f]{32}", txt)):
                if g in refs:
                    refs[g].append(rel)
    return refs


def main():
    g2p = build_guid_map()
    refs = scan_refs(g2p)
    rows = []
    for g, p in sorted(g2p.items(), key=lambda kv: kv[1]):
        if not refs[g]:
            continue
        full = os.path.join(ASSETS, p.replace("/", os.sep))
        size = ""
        if os.path.exists(full):
            try:
                with Image.open(full) as im:
                    size = "%dx%d" % im.size
            except Exception:
                size = "?"
        rows.append({
            "path": p,
            "guid": g,
            "size": size,
            "refs": sorted(refs[g]),
        })
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(rows, fh, ensure_ascii=False, indent=1)
    print("CURRENT REFERENCED IMAGES:", len(rows))
    for i, r in enumerate(rows):
        tag = "[AD]" if r["path"].startswith("AdSDK/") else "    "
        print("%2d %s %-10s %-72s refs=%d" %
              (i, tag, r["size"], r["path"], len(r["refs"])))


if __name__ == "__main__":
    main()
