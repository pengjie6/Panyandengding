# -*- coding: utf-8 -*-
"""Final verification for the 闯障登顶望川 UI overhaul."""
import json
import os
import re
import subprocess
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
A = os.path.join(ROOT, "Assets")

print("=" * 60)
print("1) IMAGE SIZE + WATERMARK CHECK")
rows = json.load(open(os.path.join(ROOT, "_uitools", "game_images.json"), encoding="utf-8"))
size_bad = 0
for r in rows:
    p = os.path.join(A, r["path"].replace("/", os.sep))
    if not os.path.exists(p):
        print("  MISSING", r["path"]); size_bad += 1; continue
    im = Image.open(p)
    ow, oh = [int(x) for x in r["size"].split("x")]
    if im.size != (ow, oh):
        print("  SIZE", r["path"], r["size"], im.size); size_bad += 1
    if os.path.getsize(p) < 200:
        print("  TINY", r["path"]); size_bad += 1
print("  size/tiny problems:", size_bad)

print("=" * 60)
print("2) OLD TEXT REMAINS (Chinese display strings)")
def dec(s):
    return re.sub(r"\\u([0-9a-fA-F]{4})", lambda m: chr(int(m.group(1), 16)), s)
old_terms = ["晚风", "星河", "星屑", "星铺", "星匣", "攀岩我最溜",
             "初起", "流萤", "银河", "拾光", "揽星", "夜莺", "轻舟", "尽头"]
remains = []
for dp, _, fs in os.walk(os.path.join(A, "_Content")):
    for f in fs:
        if f.endswith((".prefab", ".asset", ".unity")):
            p = os.path.join(dp, f)
            t = dec(open(p, encoding="utf-8", errors="ignore").read())
            for term in old_terms:
                if term in t:
                    remains.append((os.path.relpath(p, ROOT), term))
print("  old-term hits:", len(remains))
for p, term in sorted(remains)[:12]:
    print("   ", p, "->", term)

print("=" * 60)
print("3) LOGO FILE INTEGRITY")
for rel in ["Resources/UI/wq_logo.png", "Resources/UI/wq_logo_bar.png"]:
    p = os.path.join(A, rel.replace("/", os.sep))
    print("  ", rel, "exists=", os.path.exists(p),
          "size=", Image.open(p).size if os.path.exists(p) else "-")

print("=" * 60)
print("4) GIT STATUS")
r = subprocess.run(["git", "status", "--short"], cwd=ROOT,
                   capture_output=True, text=True, encoding="utf-8")
lines = r.stdout.splitlines()
print("  changed files:", len(lines))
mod = [l for l in lines if l.startswith(" M")]
print("  modified:", len(mod), " untracked:", len(lines) - len(mod))
# count by area
import collections
areas = collections.Counter()
for l in lines:
    path = l[3:].strip()
    areas[path.split("/")[0] if "/" in path else path] += 1
for k, v in areas.most_common():
    print("   ", k, v)
print("=" * 60)
print("VERIFY DONE")
