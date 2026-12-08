# -*- coding: utf-8 -*-
"""扫描 Unity 工程未引用资源
1. 收集 Assets 下所有资源的 GUID
2. 从构建场景(依据 ProjectSettings/EditorBuildSettings.asset) + Resources 出发，
   沿 prefab/mat/asset/controller/anim 传递引用
3. 输出未被引用的资源清单（按大小排序）
"""
import os, re, sys, json

ROOT = r"D:\unitystudy\project\攀岩登顶"
ASSETS = os.path.join(ROOT, "Assets")
REF_EXT = {".unity", ".prefab", ".asset", ".mat", ".controller", ".anim",
           ".playable", ".overrideController", ".mask", ".rendertexture", ".cubemap"}
GUID_RE = re.compile(r"guid:\s*([0-9a-f]{32})")

def read_meta_guid(path):
    try:
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            m = GUID_RE.search(f.read(4096))
            return m.group(1) if m else None
    except Exception:
        return None

def collect_assets():
    assets = {}   # guid -> (path, size)
    for dirpath, dirnames, filenames in os.walk(ASSETS):
        dirnames[:] = [d for d in dirnames if d != ".DS_Store"]
        for fn in filenames:
            if fn.endswith(".meta"):
                guid = read_meta_guid(os.path.join(dirpath, fn))
                if guid:
                    real = os.path.join(dirpath, fn[:-5])
                    try: size = os.path.getsize(real)
                    except OSError: size = 0
                    assets[guid] = (real, size)
    return assets

def build_scene_guids():
    guids = set()
    eb = os.path.join(ROOT, "ProjectSettings", "EditorBuildSettings.asset")
    with open(eb, "r", encoding="utf-8") as f:
        for m in re.finditer(r"guid:\s*([0-9a-f]{32})", f.read()):
            guids.add(m.group(1))
    return guids

def main():
    assets = collect_assets()
    ext = {os.path.splitext(p)[1].lower() for p, _ in assets.values()}

    # 引用容器文件: unity/prefab/asset/mat/... => 里面出现过的 guid 都算引用
    referenced = set(build_scene_guids())          # 构建场景本身
    frontier = [g for g in referenced if g in assets]
    visited = set()
    ref_in_file = re.compile(r"\{guid:\s*([0-9a-f]{32})")  # YAML 里 fileID 引用
    ref_plain = GUID_RE

    while frontier:
        g = frontier.pop()
        if g in visited or g not in assets: continue
        visited.add(g)
        path = assets[g][0]
        e = os.path.splitext(path)[1].lower()
        if e not in REF_EXT and e != ".prefab":
            continue
        try:
            with open(path, "r", encoding="utf-8", errors="ignore") as f:
                text = f.read()
        except Exception:
            continue
        for m in GUID_RE.finditer(text):
            rg = m.group(1)
            if rg in assets and rg not in visited:
                frontier.append(rg)

    # Resources 目录下的资源全部视为被引用
    for g, (p, s) in assets.items():
        if os.sep + "Resources" + os.sep in p:
            visited.add(g)

    unused = {g: (p, s) for g, (p, s) in assets.items() if g not in visited}
    # 过滤纯代码/编辑器内容
    def is_code_or_meta(p):
        e = os.path.splitext(p)[1].lower()
        return e in (".cs", ".dll", ".so", ".a", ".asmdef", ".json", ".md", ".txt", ".shader", ".hlsl", ".cginc")

    heavy = [(s, p) for g, (p, s) in unused.items()
             if not is_code_or_meta(p) and s > 20_000]
    heavy.sort(reverse=True)
    print(f"资源总数: {len(assets)}  被引用: {len(visited)}  未引用: {len(unused)}")
    print("\n== 未引用且 >20KB 的资源（按大小降序, 前80）==")
    total = 0
    for s, p in heavy[:80]:
        rel = os.path.relpath(p, ROOT)
        print(f"{s/1024:9.1f} KB  {rel}")
        total += s
    print(f"\n前80合计: {total/1024/1024:.1f} MB")
    print(f"未引用资源总大小(排除代码类): "
          f"{sum(s for s, p in heavy)/1024/1024:.1f} MB, 共 {len(heavy)} 个")

    with open(os.path.join(ROOT, "_uitools", "unused_assets.json"), "w", encoding="utf-8") as f:
        json.dump([{"path": os.path.relpath(p, ROOT), "size": s} for s, p in heavy], f, ensure_ascii=False, indent=1)

if __name__ == "__main__":
    main()
