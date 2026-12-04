# -*- coding: utf-8 -*-
"""Remap leftover purple/night-theme UI colors to the 青岳朝阳 (jade+amber) palette.
Only touches Image/Text m_Color and TMP m_fontColor32/gradient in UI prefabs & scenes,
plus MainScene. Keeps alpha identical so layout/visibility is unchanged.

Rule: any color where blue clearly dominates green (leftover purple/violet) is
hue-shifted to jade; very bright lavender -> mint/gold highlight.
"""
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
A = os.path.join(ROOT, "Assets")

# explicit map for the known leftovers (r,g,b)->(r,g,b) in 0..1
EXACT = {
    ("0.4", "0.3", "0.74"):  ("0.06", "0.4", "0.36"),
    ("0.36", "0.28", "0.68"): ("0.08", "0.36", "0.32"),
    ("0.2", "0.22", "0.42"):  ("0.05", "0.24", "0.22"),
    ("0.16", "0.15", "0.32"): ("0.04", "0.18", "0.16"),
    ("0.78", "0.7", "1"):    ("0.94", "0.86", "0.62"),
    ("0.42", "0.34", "0.72"): ("0.08", "0.4", "0.34"),
    ("0.26", "0.17", "0.52"): ("0.05", "0.3", "0.26"),
    ("0.2", "0.18", "0.38"):  ("0.05", "0.22", "0.2"),
    ("0.62", "0.54", "1"):    ("0.86", "0.92", "0.74"),
    ("0.28", "0.22", "0.6"):  ("0.06", "0.32", "0.28"),
    ("0.42", "0.26", "0.72"): ("0.06", "0.38", "0.3"),
    ("0.42", "0.3", "0.74"):  ("0.06", "0.4", "0.34"),
    ("0.72", "0.6", "1"):     ("0.9", "0.94", "0.76"),
    ("0.66", "0.78", "1"):    ("0.6", "0.88", "0.78"),
    ("0.55", "0.38", "0.95"): ("0.1", "0.42", "0.34"),
}

# generic fallback: purple => jade
def generic(r, g, b):
    if b > g + 0.12 and b > 0.3:
        return ("%.3f" % (min(r, 0.3) * 0.4),
                "%.3f" % (max(g, 0.35)),
                "%.3f" % (max(g, 0.35) * 0.85))
    return None


COLOR_RE = re.compile(
    r'(m_Color|m_fontColor):\s*\{r:\s*([\d.]+),\s*g:\s*([\d.]+),\s*b:\s*([\d.]+),\s*a:\s*([^}]+)\}')


def fix_text(t):
    cnt = 0

    def repl(m):
        nonlocal cnt
        key = (m.group(2), m.group(3), m.group(4))
        if key in EXACT:
            nr, ng, nb = EXACT[key]
            cnt += 1
            return "%s: {r: %s, g: %s, b: %s, a: %s}" % (
                m.group(1), nr, ng, nb, m.group(5))
        g = generic(float(key[0]), float(key[1]), float(key[2]))
        if g:
            cnt += 1
            return "%s: {r: %s, g: %s, b: %s, a: %s}" % (
                m.group(1), g[0], g[1], g[2], m.group(5))
        return m.group(0)

    return COLOR_RE.sub(repl, t), cnt


def main():
    roots = [
        "Assets/_Content/Prefab/UI",
        "Assets/AdSDK/Resources",
        "Assets/ThirdParty/HC_StarterPack/UI Placeholders",
    ]
    files = []
    for rel in roots:
        base = os.path.join(ROOT, rel)
        for dp, _, fs in os.walk(base):
            for f in fs:
                if f.endswith(".prefab"):
                    files.append(os.path.join(dp, f))
    main_scene = os.path.join(A, "_Content", "Scenes", "MainScene.unity")
    if os.path.exists(main_scene):
        files.append(main_scene)

    total = 0
    for p in files:
        t = open(p, encoding="utf-8", errors="ignore").read()
        new, n = fix_text(t)
        if n:
            open(p, "w", encoding="utf-8", newline="").write(new)
            total += n
            print("COLOR %-70s %d" % (os.path.relpath(p, ROOT), n))
    print("DONE colors changed:", total)


if __name__ == "__main__":
    main()
