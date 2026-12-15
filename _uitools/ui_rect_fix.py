# -*- coding: utf-8 -*-
"""UI 微调：按 GameObject 名字定位 RectTransform，精确改 sizeDelta / anchoredPosition
用法: python ui_rect_fix.py
"""
import re

def load(path):
    text = open(path, encoding="utf-8", errors="ignore").read()
    docs = re.split(r"^--- !u!(\d+) &(\d+)", text, flags=re.M)
    byid = {}
    order = []
    for i in range(1, len(docs)-2, 3):
        byid[int(docs[i+1])] = [int(docs[i]), docs[i+2]]
        order.append(int(docs[i+1]))
    return text, byid, order

def go_rt(byid, name):
    """按 GameObject 名字找它的 RectTransform fileID"""
    for cid, (cls, body) in byid.items():
        if cls == 1:
            m = re.search(r"m_Name: (.*)", body)
            if m and m.group(1).strip() == name:
                for c in re.findall(r"component: \{fileID: (\d+)\}", body):
                    if int(c) in byid and byid[int(c)][0] == 224:
                        return int(c)
    raise KeyError(name)

def set_field(body, field, x, y=None):
    """在 RectTransform 块内替换 {x,y} 字段"""
    pat = re.compile(field + r": \{x: [-\d.Ee]+, y: [-\d.Ee]+\}")
    new = f"{field}: {{x: {x}, y: {y}}}"
    if not pat.search(body):
        raise ValueError(f"未找到 {field}")
    return pat.sub(new, body, count=1)

def patch(path, changes):
    text, byid, order = load(path)
    for name, fields in changes.items():
        rt = go_rt(byid, name)
        body = byid[rt][1]
        for field, (x, y) in fields.items():
            body = set_field(body, field, x, y)
        byid[rt][1] = body
        print(f"  {name}: {fields}")
    # 重组文件
    out = re.split(r"(^--- !u!\d+ &\d+)", text, flags=re.M)
    # 简化：直接按原 docs 分段重建
    parts = re.split(r"(?m)^(--- !u!\d+ &\d+\n)", text)
    result = [parts[0]]
    # parts: ['', header, body, header, body...]
    idx = 1
    ids_in_order = []
    for i in range(1, len(parts), 2):
        header = parts[i]
        body = parts[i+1]
        m = re.search(r"&(\d+)", header)
        oid = int(m.group(1))
        if oid in byid and byid[oid][0] in (4, 224) and byid[oid][1] != body:
            body = byid[oid][1]
        result.append(header)
        result.append(body)
    open(path, "w", encoding="utf-8", newline="\n").write("".join(result))
    print(f"  => 已写回 {path}")

print("1) 设置按钮 150x150 + 上移")
patch("Assets/_Content/Prefab/UI/View - SettingsButton.prefab", {
    "UIButton - Settings": {"m_SizeDelta": (150, 150)},
    "SettingsIcon":        {"m_SizeDelta": (-45, -45)},
    "Root":                {"m_AnchoredPosition": (0, -54)},
})

print("2) 结算页金币图标改正方")
patch("Assets/_Content/Prefab/UI/View - UICompletedLevel.prefab", {
    "CoinIcon": {"m_SizeDelta": (150, 150)},
})

print("3) AdConfirm 视频角标缩小并放回按钮右下角")
patch("Assets/AdSDK/Resources/AdConfirm.prefab", {
    "icon": {"m_SizeDelta": (48, 32), "m_AnchoredPosition": (95, -30)},
})
print("完成")
