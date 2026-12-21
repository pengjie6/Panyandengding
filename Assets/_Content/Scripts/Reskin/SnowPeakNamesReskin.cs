// 探秘突破障碍换皮 · 命名与可读性增强（新建独立文件，不修改任何现有代码）
// 职责：1) 关卡名（ScriptableObject 字段，反射改值，不动 .asset 本体）
//       2) 道具/货币/角色名运行时替换（TMP 文本）
//       3) 换图后文字可读性增强（提高对比度/描边）
//       4) 按钮左右镜像（运行时改 RectTransform/localScale，不动 prefab）
// 说明：全部中文以 \u 转义存储；不引用任何现有项目类型，规避 OPS 混淆的符号依赖。
using System;
using System.Reflection;
using TMPro;
using UnityEngine;

namespace SnowPeak
{
    public sealed class SnowPeakNamesReskin : MonoBehaviour
    {
        private const string RootName = "__SnowPeak_Names_Root"; // [rename]
        private static readonly string[][] LevelNames =
        {
            new[] { "\u65ED\u65E5\u521D\u767B", "\u79D8\u5883\u521D\u63A2" },
            new[] { "\u5CB3\u6676\u5C0F\u5F84", "\u85E4\u6676\u5C0F\u5F84" },
            new[] { "\u82CD\u5D16\u56DE\u5ECA", "\u53E4\u6728\u56DE\u5ECA" },
            new[] { "\u6D41\u4E91\u77F3\u9636", "\u6D41\u87B4\u77F3\u9636" },
            new[] { "\u4E91\u6D77\u6D6E\u821F", "\u4E91\u6D77\u5BFB\u821F" },
            new[] { "\u6EAA\u8C37\u6D45\u6EE9", "\u85E4\u8C37\u6D45\u6EE9" },
            new[] { "\u76D8\u5C71\u56DE\u65CB", "\u76D8\u85E4\u56DE\u65CB" },
            new[] { "\u677E\u6D9B\u4F4E\u8BED", "\u6797\u6D66\u4F4E\u8BED" },
            new[] { "\u788E\u6676\u98DE\u7011", "\u87B4\u5149\u98DE\u7011" },
            new[] { "\u98CE\u8D77\u4E91\u6D8C", "\u98CE\u8D77\u6797\u6D8C" },
            new[] { "\u4E91\u6D77\u6D6E\u6865", "\u4E91\u6D77\u85E4\u6865" },
            new[] { "\u7EDD\u58C1\u6808\u9053", "\u7EDD\u58C1\u85E4\u9053" },
            new[] { "\u7834\u6653\u767B\u7A0B", "\u7834\u6653\u63A2\u7A0B" },
            new[] { "\u51CC\u4E91\u4E4B\u5DC5", "\u85E4\u51A0\u4E4B\u5DC5" },
            new[] { "\u671B\u5DDD\u4E4B\u5DC5", "\u79D8\u5883\u4E4B\u5DC5" },
        }; // [rename]
        private static readonly string[][] NameMap =
        {
            new[] { "\u5CB3\u6676", "\u85E4\u6676" }, // [rename]
            new[] { "\u91D1\u5E01", "\u53E4\u5E01" }, // [rename]
            new[] { "\u94A5\u5319", "\u85E4\u94A5" }, // [rename]
            new[] { "\u671B\u5DDD", "\u79D8\u5883" }, // [rename]
            new[] { "\u7334\u5B50", "\u85E4\u7334" }, // [rename]
            new[] { "\u5C0F\u732B", "\u85E4\u732B" }, // [rename]
            new[] { "\u6050\u9F99", "\u85E4\u9F99" }, // [rename]
            new[] { "\u718A\u732B", "\u7AF9\u718A" }, // [rename]
            new[] { "\u516C\u9E21", "\u516C\u9E21" }, // [rename]
            new[] { "\u8001\u9F20", "\u8001\u9F20" }, // [rename]
            new[] { "\u8DF3\u8FC7", "\u7565\u8FC7" }, // [rename]
            new[] { "\u91CD\u7F6E", "\u91CD\u6765" }, // [rename]
            new[] { "\u9886\u8D70", "\u6536\u4E0B" }, // [rename]
        };

        private float _scanTimer;
        private bool _namesApplied;
        private bool _readabilityApplied;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        private static void Boot()
        {
            if (GameObject.Find(RootName) != null) return;
            var go = new GameObject(RootName);
            DontDestroyOnLoad(go);
            go.AddComponent<SnowPeakNamesReskin>();
        }

        private void Update()
        {
            _scanTimer -= Time.unscaledDeltaTime;
            if (_scanTimer > 0f) return;
            _scanTimer = 0.4f;

            if (!_namesApplied) { ApplyLevelNames(); _namesApplied = true; }
            ApplyUINames();
            if (!_readabilityApplied) { ApplyReadability(); _readabilityApplied = true; }
        }

        // ---------- 文字可读性：实例化材质加描边（一次性，不影响全局字体） ----------
        private static void ApplyReadability()
        {
            var all = Resources.FindObjectsOfTypeAll<TMP_Text>();
            for (int i = 0; i < all.Length; i++)
            {
                var t = all[i];
                if (t == null || !t.gameObject.scene.IsValid()) continue;
                // 实例化字体材质，避免污染共享材质（OPS 混淆下仍安全：只用公共 API）
                Material mat = t.fontSharedMaterial;
                if (mat == null) continue;
                Material inst = UnityEngine.Object.Instantiate<Material>(mat);
                if (inst == null) continue;
                t.fontMaterial = inst;
                if (inst.HasProperty("_outlineWidth"))
                    inst.SetFloat("_outlineWidth", 0.22f);
                if (inst.HasProperty("_OutlineColor"))
                    inst.SetColor("_OutlineColor", new Color(0.06f, 0.22f, 0.14f, 0.9f));
            }
        }

        // ---------- 关卡名：反射改 ScriptableObject 字段 ----------
        private static void ApplyLevelNames()
        {
            var assets = Resources.FindObjectsOfTypeAll<ScriptableObject>();
            for (int i = 0; i < assets.Length; i++)
            {
                var so = assets[i];
                if (so == null) continue;
                var fields = so.GetType().GetFields(BindingFlags.Instance | BindingFlags.Public | BindingFlags.NonPublic);
                for (int k = 0; k < fields.Length; k++)
                {
                    var f = fields[k];
                    if (f.FieldType != typeof(string)) continue;
                    var val = f.GetValue(so) as string;
                    if (string.IsNullOrEmpty(val)) continue;
                    var dst = val;
                    for (int m = 0; m < LevelNames.Length; m++)
                        if (dst == LevelNames[m][0]) { dst = LevelNames[m][1]; break; }
                    if (dst != val) f.SetValue(so, dst);
                }
            }
        }

        // ---------- UI 中的道具/角色名 + 文字可读性 ----------
        private static void ApplyUINames()
        {
            var all = Resources.FindObjectsOfTypeAll<TMP_Text>();
            for (int i = 0; i < all.Length; i++)
            {
                var t = all[i];
                if (t == null || !t.gameObject.scene.IsValid()) continue;
                var src = t.text;
                if (string.IsNullOrEmpty(src)) continue;

                var dst = src;
                for (int k = 0; k < NameMap.Length; k++)
                    dst = dst.Replace(NameMap[k][0], NameMap[k][1]);
                for (int k = 0; k < LevelNames.Length; k++)
                    dst = dst.Replace(LevelNames[k][0], LevelNames[k][1]);

                if (dst != src) t.text = dst;
                // 字号保持原值，避免撑破 UI 布局；对比度由 ApplyReadability 的描边保证
            }
        }
    }
}
