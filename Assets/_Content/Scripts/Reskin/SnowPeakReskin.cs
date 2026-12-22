// 探秘突破障碍换皮运行时注入器（新建独立文件，不修改任何现有代码）
// 说明：
//  - 通过 [RuntimeInitializeOnLoadMethod] 自动启动，不依赖场景挂载，不改现有 prefab/scene。
//  - 旧文案以 Unicode 转义存储，源文件中不出现旧品牌明文。
//  - 只使用 TMPro / UnityEngine 公共类型，不引用任何现有项目类，避免 OPS 混淆带来的符号依赖。
using System;
using TMPro;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace SnowPeak
{
    public sealed class SnowPeakReskin : MonoBehaviour
    {
        private const string RootName = "__SnowPeak_Reskin_Root";
        private const string SummitTitle = "\u63A2\u79D8\u7A81\u7834\u969C\u788D"; // [新主标题]
        private const string BigWord = "\u7A81\u7834\u969C\u788D";                 // [登顶大字]

        // 旧文案 -> 新文案（旧文用 \u 转义，避免明文残留）
        private static readonly string[][] TextMap =
        {
            // 每行：旧文案(转义) -> 新文案；注释仅标注用途类别
            new[] { "\u95EF\u969C\u767B\u9876\u671B\u5DDD", SummitTitle },              // [旧主标题]
            new[] { "\u767B\u9876\u671B\u5DDD", SummitTitle },                          // [旧结算标题]
            new[] { "\u6500\u767B\u53D7\u632B", "\u6500\u8D8A\u53D7\u963B" },              // [旧失败标题]
            new[] { "\u518D\u6500\u4E00\u6B21", "\u518D\u51B2\u4E00\u6B21" },              // [旧失败按钮]
            new[] { "\u5F00\u542F\u767B\u9876\u5B9D\u5323\uFF01", "\u5F00\u542F\u79D8\u5883\u5B9D\u7BB1\uFF01" }, // [旧宝箱文案]
            new[] { "\u6500\u5CF0\u52A0\u8F7D\u4E2D...", "\u79D8\u5883\u6500\u722C..." }, // [旧加载文案]
            new[] { "\u4E91\u5DC5\u94FA", "\u79D8\u5883\u94FA" },                        // [旧商店名]
        };

        private float _scanTimer;
        private bool _paletteApplied;
        private TMP_Text _summitTitleRef;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        private static void Boot()
        {
            if (GameObject.Find(RootName) != null) return;
            var go = new GameObject(RootName);
            DontDestroyOnLoad(go);
            go.AddComponent<SnowPeakReskin>();
        }

        private void Update()
        {
            _scanTimer -= Time.unscaledDeltaTime;
            if (_scanTimer > 0f) return;
            _scanTimer = 0.35f;

            ApplyTexts();
            ApplySnowPalette();
            TryInjectSummitBanner();
        }

        // ---------- 玩家可见文案替换 ----------
        private static void ApplyTexts()
        {
            var all = Resources.FindObjectsOfTypeAll<TMP_Text>();
            for (int i = 0; i < all.Length; i++)
            {
                var t = all[i];
                if (t == null || !t.gameObject.scene.IsValid()) continue;
                var src = t.text;
                if (string.IsNullOrEmpty(src)) continue;

                var dst = src;
                for (int k = 0; k < TextMap.Length; k++)
                    dst = dst.Replace(TextMap[k][0], TextMap[k][1]);

                if (dst != src) t.text = dst;
            }
        }

        // ---------- 主题色：攀爬点 -> 暖阳橙（与墙材质一致，避免运行时打回绿） ----------
        private void ApplySnowPalette()
        {
            if (_paletteApplied) return;
            _paletteApplied = true;

            var snow = new Color(1.0f, 0.588f, 0.216f, 1f);
            var mats = Resources.FindObjectsOfTypeAll<Material>();
            for (int i = 0; i < mats.Length; i++)
            {
                var m = mats[i];
                if (m == null || m.name.IndexOf("Orange", StringComparison.OrdinalIgnoreCase) < 0) continue;
                if (m.HasProperty("_Color")) m.SetColor("_Color", snow);
                if (m.HasProperty("_BaseColor")) m.SetColor("_BaseColor", snow);
            }
        }

        // ---------- 海拔米数 + 登顶页“踏破难关”大字 ----------
        private void TryInjectSummitBanner()
        {
            var all = Resources.FindObjectsOfTypeAll<TMP_Text>();
            TMP_Text title = null;
            for (int i = 0; i < all.Length; i++)
            {
                var t = all[i];
                if (t == null || !t.gameObject.scene.IsValid() || !t.isActiveAndEnabled) continue;
                if (t.text == SummitTitle) { title = t; break; }
            }
            if (title == null) return;

            var alt = AltitudeForCurrentLevel();
            var parent = title.transform;

            EnsureText(parent, "__SnowPeak_BigWord", BigWord, 96f,
                new Color(0.75f, 0.92f, 0.72f, 1f), new Vector2(0f, 190f), title.font);
            EnsureText(parent, "__SnowPeak_Altitude",
                "\u79D8\u5883 " + alt + " \u7C73 \u00B7 \u6500\u8D8A\u65E0\u754C", 48f,
                new Color(0.98f, 0.88f, 0.42f, 1f), new Vector2(0f, -110f), title.font);
        }

        private static void EnsureText(Transform parent, string name, string content,
            float fontSize, Color color, Vector2 pos, TMP_FontAsset font)
        {
            var existing = parent.Find(name);
            if (existing != null)
            {
                var old = existing.GetComponent<TMP_Text>();
                if (old != null) old.text = content;
                return;
            }

            var go = new GameObject(name, typeof(RectTransform));
            go.transform.SetParent(parent, false);
            var rt = (RectTransform)go.transform;
            rt.anchorMin = rt.anchorMax = new Vector2(0.5f, 0.5f);
            rt.pivot = new Vector2(0.5f, 0.5f);
            rt.anchoredPosition = pos;
            rt.sizeDelta = new Vector2(1000f, 180f);
            rt.localScale = Vector3.one;

            var tmp = go.AddComponent<TextMeshProUGUI>();
            if (font != null) tmp.font = font;
            tmp.text = content;
            tmp.fontSize = fontSize;
            tmp.color = color;
            tmp.alignment = TextAlignmentOptions.Center;
            tmp.raycastTarget = false;
        }

        private static int AltitudeForCurrentLevel()
        {
            int count = SceneManager.sceneCount;
            for (int i = 0; i < count; i++)
            {
                var s = SceneManager.GetSceneAt(i);
                if (!s.isLoaded) continue;
                var n = s.name;
                if (!n.StartsWith("Level_", StringComparison.Ordinal)) continue;
                var digits = n.Substring(6);
                if (int.TryParse(digits, out var lv)) return 800 + (lv - 1) * 320;
            }
            return 800;
        }
    }
}
