# -*- coding: utf-8 -*-
"""在 Unity YAML 场景/预制体中按名字或组件GUID查对象，打印 RectTransform 参数"""
import re, sys

def load_docs(path):
    text = open(path, encoding="utf-8", errors="ignore").read()
    docs = re.split(r"^--- !u!(\d+) &(\d+)", text, flags=re.M)
    # docs: ['', '1', 'id', body, '1', 'id', body...]
    out = []
    for i in range(1, len(docs) - 2, 3):
        out.append((int(docs[i]), int(docs[i+1]), docs[i+2]))
    return out

def cls_name(cls):
    return {1:"GameObject",4:"Transform",114:"MonoScript引用",224:"CanvasRenderer",1140000:"..."}.get(cls, str(cls))

def main(path, queries):
    docs = load_docs(path)
    # 组件挂接表: GameObject body -> m_Component list
    gameobjs = {}   # id -> (name, body, [comp ids])
    transforms = {} # id -> body
    monos = {}      # script guid -> [component ids]
    for cls, oid, body in docs:
        if cls == 1:
            m = re.search(r"m_Name: (.*)", body)
            name = m.group(1).strip() if m else ""
            comps = re.findall(r"component: \{fileID: (\d+)\}", body)
            gameobjs[oid] = (name, body, comps)
        elif cls == 4:
            transforms[oid] = body
        elif cls == 114:
            g = re.search(r"m_Script: \{fileID: \d+, guid: ([0-9a-f]{32})", body)
            if g:
                monos.setdefault(g.group(1), []).append(oid)

    for q in queries:
        if re.fullmatch(r"[0-9a-f]{32}", q):
            # 按脚本 guid 反查
            cids = monos.get(q, [])
            for cid in cids:
                # 找挂它的 GameObject
                for gid, (name, gb, comps) in gameobjs.items():
                    if str(cid) in comps:
                        print(f"\n[脚本{q[:8]}] 挂在 GameObject '{name}' (id {gid})")
                        _print_go(gid, gameobjs, transforms)
        else:
            for gid, (name, gb, comps) in gameobjs.items():
                if name == q:
                    print(f"\n== GameObject '{name}' (id {gid}) ==")
                    _print_go(gid, gameobjs, transforms)

def _print_go(gid, gameobjs, transforms):
    name, gb, comps = gameobjs[gid]
    print(f"  组件: {comps}")
    for c in comps:
        if c in transforms:
            t = transforms[c]
            for key in ("m_AnchorMin","m_AnchorMax","m_AnchoredPosition","m_SizeDelta","m_Pivot","m_LocalScale","m_LocalPosition"):
                m = re.search(key + r": \{[^}]*\}|^    " + key + r":.*", t, re.M)
                if m: print(f"  [{c}] {m.group(0).strip()}")
            # 父节点
            m = re.search(r"m_Father: \{fileID: (\d+)\}", t)
            if m:
                fid = m.group(1)
                if fid in transforms:
                    n = re.search(r"m_LocalEulerAnglesHint", transforms[fid])
                    print(f"  father transform: {fid}")
        else:
            print(f"  [{c}] 非Transform组件")

if __name__ == "__main__":
    path = sys.argv[1]
    main(path, sys.argv[2:])
