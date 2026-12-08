# -*- coding: utf-8 -*-
"""直接修改 Unity 贴图 meta：为 WebGL 平台添加 ASTC_6x6 压缩覆盖
- 先备份所有将被修改的 meta 到 _ui_backup/meta_patch_<时间戳>/
- 已有 WebGL 条目的 patch 之，没有的插入新条目
- 同时把背景音乐 quality 1.0 -> 0.45
用法: python patch_meta_astc.py          # 执行
      python patch_meta_astc.py verify   # 只检查不修改
"""
import os, re, shutil, sys

ROOT = r"D:\unitystudy\project\攀岩登顶"
ASSETS = os.path.join(ROOT, "Assets")
ASTC_6x6 = 50
WEBGL_ENTRY = """  - serializedVersion: 3
    buildTarget: WebGL
    maxTextureSize: 2048
    resizeAlgorithm: 0
    textureFormat: {fmt}
    textureCompression: 1
    compressionQuality: 50
    crunchedCompression: 0
    allowsAlphaSplitting: 0
    overridden: 1
    androidETC2FallbackOverride: 0
    forceMaximumCompressionQuality_BC6H_BC7: 0
"""

def should_skip(path):
    p = path.replace("\\", "/").lower()
    name = os.path.splitext(os.path.basename(p))[0]
    if "/fonts/" in p: return True
    if "sdf" in name: return True
    if "areatex" in name or "searchtex" in name: return True
    if "noise" in name: return True
    if p.endswith((".psd", ".blend", ".blend1")): return True
    if "/editor/" in p: return True
    return False

def collect_texture_metas():
    metas = []
    for root in ("_Content", "ThirdParty/HC_StarterPack"):
        base = os.path.join(ASSETS, root.replace("/", os.sep))
        for dirpath, _, files in os.walk(base):
            for fn in files:
                if fn.lower().endswith((".png", ".jpg", ".jpeg", ".tga", ".tif", ".tiff")):
                    m = os.path.join(dirpath, fn) + ".meta"
                    if os.path.exists(m) and not should_skip(os.path.join(dirpath, fn)):
                        metas.append(m)
    return metas

def patch_text(text, fmt):
    """返回 (新文本, 动作)"""
    # 已有 WebGL 条目?
    idx = text.find("buildTarget: WebGL")
    if idx != -1:
        # 找到该条目起点（本行所在的 "- serializedVersion"）
        entry_start = text.rfind("  - serializedVersion", 0, idx)
        if entry_start == -1:
            return text, "格式异常"
        entry_end = text.find("  - serializedVersion", idx)
        if entry_end == -1:
            entry_end = len(text)
        entry = text[entry_start:entry_end]
        new_entry = re.sub(r"textureFormat: -?\d+", f"textureFormat: {fmt}", entry)
        new_entry = re.sub(r"overridden: \d", "overridden: 1", new_entry)
        new_entry = re.sub(r"compressionQuality: \d+", "compressionQuality: 50", new_entry)
        return text[:entry_start] + new_entry + text[entry_end:], "patch"
    # 插入新条目: 放在 platformSettings: 行后
    m = re.search(r"^  platformSettings:\s*$", text, re.M)
    if not m:
        return text, "无platformSettings"
    insert_at = m.end() + 1
    return text[:insert_at] + WEBGL_ENTRY.format(fmt=fmt) + text[insert_at:], "insert"

def main():
    verify = len(sys.argv) > 1 and sys.argv[1] == "verify"
    metas = collect_texture_metas()
    print(f"待处理贴图 meta: {len(metas)} 个")

    if not verify:
        ts = "20261207_1725"
        backup = os.path.join(ROOT, "_ui_backup", "meta_patch_" + ts)
        os.makedirs(backup, exist_ok=True)

    stats = {"patch": 0, "insert": 0, "格式异常": 0, "无platformSettings": 0, "unchanged": 0}
    problems = []
    for m in metas:
        rel = os.path.relpath(m, ASSETS)
        try:
            with open(m, "r", encoding="utf-8") as f:
                text = f.read()
        except Exception as e:
            problems.append((rel, str(e))); continue
        new_text, action = patch_text(text, ASTC_6x6)
        if new_text != text:
            stats[action] += 1
            if not verify:
                dst = os.path.join(backup, rel + ".bak")
                os.makedirs(os.path.dirname(dst), exist_ok=True)
                shutil.copy2(m, dst)
                with open(m, "w", encoding="utf-8", newline="\n") as f:
                    f.write(new_text)
        else:
            stats["unchanged"] += 1

    print("统计:", stats)
    if problems: print("异常:", problems[:10])

    # 音频
    music = os.path.join(ASSETS, "_Content", "Sounds", "Casual Level LOOP.wav.meta")
    with open(music, "r", encoding="utf-8") as f:
        t = f.read()
    if "quality: 0.45" not in t:
        new_t = t.replace("quality: 1\n", "quality: 0.45\n")
        if new_t != t:
            if not verify:
                dst = os.path.join(backup, "_Content_Sounds_LOOP.wav.meta.bak")
                shutil.copy2(music, dst)
                with open(music, "w", encoding="utf-8", newline="\n") as f:
                    f.write(new_t)
            print("音频 quality 已改为 0.45")
    else:
        print("音频已是 0.45")

    # 恢复说明
    if not verify:
        print(f"\n备份目录: {backup}  (恢复=把 .bak 去掉后缀复制回原路径)")

if __name__ == "__main__":
    main()
