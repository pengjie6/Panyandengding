// 探秘突破障碍换皮 · 旧版 UI.Text 可读性与文案修复（新建独立文件，不修改任何现有代码）
// 背景：AdConfirm 等弹窗用的是旧版 UnityEngine.UI.Text（非 TMP），
//       浅色底上的白字看不清；且文案里仍有旧名。本脚本运行时统一处理。
// 铁律：中文全用 \u 转义；不引用任何现有项目类型；不动 prefab / .meta / OPS。
using System;
using UnityEngine;
using UnityEngine.UI;

namespace SnowPeak
{
    public sealed class SnowPeakLegacyTextFix : MonoBehaviour
    {
        private const string RootName = "__SnowPeak_LegacyText_Root";

        // 旧 -> 新文案
        private static readonly string[][] TextMap =
        {
            new[] { "\u5CB3\u6676", "\u85E4\u6676" },                          // 岳晶->藤晶 [rename]
            new[] { "\u770B\u5E7F\u544A\u9886\u5CB3\u6676", "\u770B\u5E7F\u544A\u9886\u85E4\u6676" }, // 看广告领岳晶->看广告领藤晶 [rename]
            new[] { "\u767B\u9876\u671B\u5DDD", "\u63A2\u79D8\u7A81\u7834\u969C\u788D" }, // [rename]
        };

        // 深色文字（用于浅蓝底上）；深蓝按钮上的白字保持不动
        private static readonly Color InkDark = new Color(0.06f, 0.24f, 0.14f, 1f);

        private float _scanTimer;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        private static void Boot()
        {
            if (GameObject.Find(RootName) != null) return;
            var go = new GameObject(RootName);
            DontDestroyOnLoad(go);
            go.AddComponent<SnowPeakLegacyTextFix>();
        }

        private void Update()
        {
            _scanTimer -= Time.unscaledDeltaTime;
            if (_scanTimer > 0f) return;
            _scanTimer = 0.35f;
            Apply();
        }

        private static void Apply()
        {
            var all = Resources.FindObjectsOfTypeAll<Text>();
            for (int i = 0; i < all.Length; i++)
            {
                var t = all[i];
                if (t == null || !t.gameObject.scene.IsValid()) continue;
                var src = t.text;
                if (!string.IsNullOrEmpty(src))
                {
                    var dst = src;
                    for (int k = 0; k < TextMap.Length; k++)
                        dst = dst.Replace(TextMap[k][0], TextMap[k][1]);
                    if (dst != src) t.text = dst;
                }

                // 可读性增强：只对通关奖励面板的两处浅字改深色（按对象名 + 内容双重判定）。
                // 避免误伤深蓝按钮上的白字或其它 UI。
                var n = t.gameObject.name;
                bool isTips = n == "tips" || n == "tips (1)";
                var now = t.text;
                bool isRewardPane = now == "\u901A\u5173\u5956\u52B1" ||                    // 通关奖励
                                    now.StartsWith("\u770B\u5B8C\u6574\u89C6\u9891", StringComparison.Ordinal); // 看完整视频
                if (isTips && isRewardPane) t.color = InkDark;
            }
        }
    }
}
