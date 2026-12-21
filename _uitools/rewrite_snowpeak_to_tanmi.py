# -*- coding: utf-8 -*-
"""把 SnowPeak 三个运行时换皮脚本的「雪山主题」改写为「探秘丛林主题」。
只替换文案字符串（\\u 转义）与颜色数值，保留左值(匹配用原文)、控制流、结构、原始换行不变。
key 全部使用文件中确切的转义字面串，并在替换前断言存在。
"""
BASE = "Assets/_Content/Scripts/Reskin/"

def sub_once(text, old, new, label):
    n = text.count(old)
    assert n > 0, "NOT FOUND [%s]: %r" % (label, old)
    return text.replace(old, new), n

def sub_descending(text, mapping, label):
    """按 key 长度降序替换，避免短 key 命中长 key 的子串；返回新文本与统计"""
    report = []
    for old in sorted(mapping.keys(), key=len, reverse=True):
        n = text.count(old)
        if n == 0:
            report.append("MISS %s x0 -> %s" % (old[:24], mapping[old][:24]))
            continue
        text = text.replace(old, mapping[old])
        report.append("OK   %s x%d" % (old[:24], n))
    print("  [%s]" % label)
    for r in report:
        print("    ", r)
    return text

# ---------- 1) SnowPeakReskin.cs ----------
p1 = BASE + "SnowPeakReskin.cs"
s = open(p1, encoding="utf-8", newline="").read()
# 常量定义：SummitTitle(登峰踏破难关) / BigWord(踏破难关)；按长度降序保证 SummitTitle 优先
s = sub_descending(s, {
    "\\u767B\\u5CF0\\u8E0F\\u7834\\u96BE\\u5173": "\\u63A2\\u79D8\\u7A81\\u7834\\u969C\\u788D",  # 登峰踏破难关 -> 探秘突破障碍
    "\\u8E0F\\u7834\\u96BE\\u5173": "\\u7A81\\u7834\\u969C\\u788D",                              # 踏破难关 -> 突破障碍
}, "Reskin 常量")
# TextMap 右值
s = sub_descending(s, {
    "\\u96EA\\u9014\\u53D7\\u963B": "\\u6500\\u8D8A\\u53D7\\u963B",                              # 雪途受阻 -> 攀越受阻
    "\\u5F00\\u542F\\u767B\\u5CF0\\u5B9D\\u5323\\uFF01": "\\u5F00\\u542F\\u79D8\\u5883\\u5B9D\\u7BB1\\uFF01",  # 开启登峰宝匣！ -> 开启秘境宝箱！
    "\\u96EA\\u5CF0\\u767B\\u9876\\u4E2D": "\\u79D8\\u5883\\u6500\\u722C",                      # 雪峰登顶中 -> 秘境攀爬（后面 ... 保留）
    "\\u96EA\\u5DC5\\u94FA": "\\u79D8\\u5883\\u94FA",                                            # 雪巅铺 -> 秘境铺
    "\\u6D77\\u62D4": "\\u79D8\\u5883",                                                          # 海拔 -> 秘境
    "\\u8D85\\u8D8A\\u96EA\\u7EBF": "\\u6500\\u8D8A\\u65E0\\u754C",                              # 超越雪线 -> 攀越无界
}, "Reskin 文案")
# 颜色数值
s = sub_descending(s, {
    "new Color(0.42f, 0.72f, 0.94f, 1f)": "new Color(0.22f, 0.55f, 0.32f, 1f)",  # snow蓝 -> 丛林绿
    "new Color(0.86f, 0.96f, 1f, 1f)": "new Color(0.75f, 0.92f, 0.72f, 1f)",      # 大字浅蓝 -> 藤叶绿
    "new Color(0.66f, 0.88f, 1f, 1f)": "new Color(0.98f, 0.88f, 0.42f, 1f)",      # 海拔字浅蓝 -> 萤火黄
}, "Reskin 颜色")
s, _ = sub_once(s, "雪山登峰换皮运行时注入器", "探秘突破障碍换皮运行时注入器", "Reskin 头注释")
s, _ = sub_once(s, "岩橙 -> 雪山蓝白", "岩橙 -> 丛林绿", "Reskin 色注释")
open(p1, "w", encoding="utf-8", newline="").write(s)
print("rewritten", p1)

# ---------- 2) SnowPeakNamesReskin.cs ----------
p2 = BASE + "SnowPeakNamesReskin.cs"
s = open(p2, encoding="utf-8", newline="").read()
s = sub_descending(s, {
    # 关卡名右值
    "\\u96EA\\u5CF0\\u521D\\u767B": "\\u79D8\\u5883\\u521D\\u63A2",   # 雪峰初登 -> 秘境初探
    "\\u51B0\\u6676\\u5C0F\\u5F84": "\\u85E4\\u6676\\u5C0F\\u5F84",   # 冰晶小径 -> 藤晶小径
    "\\u82CD\\u96EA\\u56DE\\u5ECA": "\\u53E4\\u6728\\u56DE\\u5ECA",   # 苍雪回廊 -> 古木回廊
    "\\u6D41\\u4E91\\u51B0\\u9636": "\\u6D41\\u87B4\\u77F3\\u9636",   # 流云冰阶 -> 流萤石阶
    "\\u4E91\\u6D77\\u767B\\u821F": "\\u4E91\\u6D77\\u5BFB\\u821F",   # 云海登舟 -> 云海寻舟
    "\\u51B0\\u8C37\\u6D45\\u6EE9": "\\u85E4\\u8C37\\u6D45\\u6EE9",   # 冰谷浅滩 -> 藤谷浅滩
    "\\u76D8\\u96EA\\u56DE\\u65CB": "\\u76D8\\u85E4\\u56DE\\u65CB",   # 盘雪回旋 -> 盘藤回旋
    "\\u677E\\u96EA\\u4F4E\\u8BED": "\\u6797\\u6D66\\u4F4E\\u8BED",   # 松雪低语 -> 林涛低语
    "\\u788E\\u51B0\\u98DE\\u7011": "\\u87B4\\u5149\\u98DE\\u7011",   # 碎冰飞瀑 -> 萤光飞瀑
    "\\u98CE\\u96EA\\u4E91\\u6D8C": "\\u98CE\\u8D77\\u6797\\u6D8C",   # 风雪云涌 -> 风起林涌
    "\\u4E91\\u6D77\\u51B0\\u6865": "\\u4E91\\u6D77\\u85E4\\u6865",   # 云海冰桥 -> 云海藤桥
    "\\u7EDD\\u96EA\\u6808\\u9053": "\\u7EDD\\u58C1\\u85E4\\u9053",   # 绝雪栈道 -> 绝壁藤道
    "\\u7834\\u6653\\u96EA\\u7A0B": "\\u7834\\u6653\\u63A2\\u7A0B",   # 破晓雪程 -> 破晓探程
    "\\u51CC\\u96EA\\u4E4B\\u5DC5": "\\u85E4\\u51A0\\u4E4B\\u5DC5",   # 凌雪之巅 -> 藤冠之巅
    "\\u8E0F\\u7834\\u4E4B\\u5DC5": "\\u79D8\\u5883\\u4E4B\\u5DC5",   # 踏破之巅 -> 秘境之巅
    # 道具/货币/角色名右值
    "\\u51B0\\u6676": "\\u85E4\\u6676",   # 冰晶 -> 藤晶
    "\\u96EA\\u5E01": "\\u53E4\\u5E01",   # 雪币 -> 古币
    "\\u51B0\\u94A5": "\\u85E4\\u94A5",   # 冰钥 -> 藤钥
    "\\u8E0F\\u5CF0": "\\u79D8\\u5883",   # 踏峰 -> 秘境
    "\\u96EA\\u733F": "\\u85E4\\u7334",   # 雪猴 -> 藤猴
    "\\u96EA\\u732B": "\\u85E4\\u732B",   # 雪猫 -> 藤猫
    "\\u51B0\\u9F99": "\\u85E4\\u9F99",   # 冰龙 -> 藤龙
    "\\u96EA\\u718A": "\\u7AF9\\u718A",   # 雪熊 -> 竹熊
    "\\u96EA\\u9E21": "\\u516C\\u9E21",   # 雪鸡 -> 公鸡
    "\\u96EA\\u9F20": "\\u8001\\u9F20",   # 雪鼠 -> 老鼠
}, "Names 文案")
s = sub_descending(s, {
    "new Color(0.05f, 0.18f, 0.32f, 0.9f)": "new Color(0.06f, 0.22f, 0.14f, 0.9f)",  # 描边深蓝->深绿
}, "Names 颜色")
s, _ = sub_once(s, "雪山登峰换皮 · 命名与可读性增强", "探秘突破障碍换皮 · 命名与可读性增强", "Names 头注释")
open(p2, "w", encoding="utf-8", newline="").write(s)
print("rewritten", p2)

# ---------- 3) SnowPeakLegacyTextFix.cs ----------
p3 = BASE + "SnowPeakLegacyTextFix.cs"
s = open(p3, encoding="utf-8", newline="").read()
s = sub_descending(s, {
    "\\u770B\\u5E7F\\u544A\\u9886\\u51B0\\u6676": "\\u770B\\u5E7F\\u544A\\u9886\\u85E4\\u6676",  # 看广告领冰晶 -> 看广告领藤晶
    "\\u767B\\u5CF0\\u8E0F\\u7834\\u96BE\\u5173": "\\u63A2\\u79D8\\u7A81\\u7834\\u969C\\u788D",  # 登峰踏破难关 -> 探秘突破障碍
    "\\u51B0\\u6676": "\\u85E4\\u6676",   # 冰晶 -> 藤晶
}, "Legacy 文案")
s = sub_descending(s, {
    "new Color(0.06f, 0.20f, 0.38f, 1f)": "new Color(0.06f, 0.24f, 0.14f, 1f)",  # 墨蓝 -> 墨绿
}, "Legacy 颜色")
s, _ = sub_once(s, "雪山登峰换皮 · 旧版 UI.Text", "探秘突破障碍换皮 · 旧版 UI.Text", "Legacy 头注释")
s, _ = sub_once(s, "浅蓝底上的白字看不清", "浅色底上的白字看不清", "Legacy 注释2")
open(p3, "w", encoding="utf-8", newline="").write(s)
print("rewritten", p3)
print("DONE")
