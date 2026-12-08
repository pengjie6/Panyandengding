# -*- coding: utf-8 -*-
"""分析 Unity WebGL 构建 webgl.data 内部资源体积
用法: python analyze_webgl_data.py <webgl.data 路径>
输出: 按类型汇总 + Top 50 最大对象
"""
import sys, os, collections
import UnityPy

def fmt(n):
    for u in ("B", "KB", "MB"):
        if n < 1024 or u == "MB":
            return f"{n:8.2f} {u}" if u == "MB" else f"{n:8.0f} {u}"
        n /= 1024.0
    return f"{n:8.2f} MB"

def main(path):
    env = UnityPy.load(path)
    by_type = collections.Counter()
    cnt_type = collections.Counter()
    objs = []
    for obj in env.objects:
        t = obj.type.name
        size = getattr(obj, "byte_size", 0) or 0
        by_type[t] += size
        cnt_type[t] += 1
        objs.append((size, t, obj))
    total = sum(by_type.values())
    print(f"总对象体积: {fmt(total)}  对象数: {len(objs)}")
    print("\n== 按类型汇总 ==")
    for t, s in by_type.most_common():
        print(f"{fmt(s):>14}  x{cnt_type[t]:<5} {t}")

    print("\n== Top 50 最大对象 ==")
    objs.sort(key=lambda x: -x[0])
    for size, t, obj in objs[:50]:
        name = ""
        extra = ""
        try:
            data = obj.read()
            name = getattr(data, "m_Name", "") or getattr(data, "name", "")
            if t == "Texture2D":
                extra = f"{data.m_Width}x{data.m_Height} fmt={data.m_TextureFormat}"
            elif t == "AudioClip":
                try:
                    res = data.m_Resource.m_Source
                    extra = os.path.basename(str(res))
                except Exception:
                    pass
        except Exception as e:
            name = f"<读取失败: {type(e).__name__}>"
        print(f"{fmt(size):>14}  [{t:<12}] {name}  {extra}")

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else
         r"D:\unitystudy\project\攀岩登顶\tt-minigame\webgl\Build\webgl.data")
