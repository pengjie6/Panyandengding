// 探秘突破障碍换皮 · 通关奖励页暖色主题（新建独立文件，不修改任何现有代码）
// 背景：通关奖励页 View - UICompletedLevel 的 Image 颜色在 prefab 里是深青绿
//       （Background/Gradient/Rays/ClaimButton 等），与「闯障登顶望川」等分支完全一致，撞风格。
// 方案：运行时按对象名精确改色为当前 Q 版主题（暖阳金橙 / 奶油黄 / 翠绿 / 深可可），
//       不改 prefab/.meta；中文全 \u 转义，只依赖 UnityEngine.UI 公共 API，规避 OPS 混淆。
using System;
using UnityEngine;
using UnityEngine.UI;

namespace SnowPeak
{
    public sealed class SnowPeakRewardTheme : MonoBehaviour
    {
        private const string RootName = "__SnowPeak_RewardTheme_Root";
        private const string ViewName = "View - UICompletedLevel";

        // 当前 Q 版主题色板
        private static readonly Color WarmOrange = new Color(1.00f, 0.694f, 0.235f, 1f); // 暖阳金橙
        private static readonly Color Cream = new Color(1.00f, 0.914f, 0.659f, 1f);      // 奶油黄
        private static readonly Color Green = new Color(0.247f, 0.749f, 0.435f, 1f);     // 翠绿
        private static readonly Color Cocoa = new Color(0.227f, 0.165f, 0.118f, 1f);     // 深可可

        // 需要改色的深青绿原值（用于精确匹配，避免误伤其它颜色）
        private static readonly Color[] OldTeals =
        {
            new Color(0.05f, 0.30f, 0.26f, 1f),
            new Color(0.06f, 0.40f, 0.36f, 1f),
            new Color(0.04f, 0.18f, 0.16f, 1f),
            new Color(0.05f, 0.22f, 0.20f, 1f),
            new Color(0.08f, 0.36f, 0.32f, 1f),
            new Color(0.00f, 0.00f, 0.00f, 0.54509807f),
        };

        private float _timer;
        private bool _applied;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        private static void Boot()
        {
            if (GameObject.Find(RootName) != null) return;
            var go = new GameObject(RootName);
            DontDestroyOnLoad(go);
            go.AddComponent<SnowPeakRewardTheme>();
        }

        private void Update()
        {
            if (_applied) return;
            _timer -= Time.unscaledDeltaTime;
            if (_timer > 0f) return;
            _timer = 0.3f;
            TryApply();
        }

        private void TryApply()
        {
            var all = Resources.FindObjectsOfTypeAll<RectTransform>();
            RectTransform view = null;
            for (int i = 0; i < all.Length; i++)
            {
                var rt = all[i];
                if (rt != null && rt.gameObject.scene.IsValid() && rt.name == ViewName)
                {
                    view = rt;
                    break;
                }
            }
            if (view == null) return;
            _applied = true;

            var images = view.GetComponentsInChildren<Image>(true);
            for (int i = 0; i < images.Length; i++)
            {
                var img = images[i];
                var name = img.gameObject.name;
                var c = img.color;

                // 主背景（深青绿/黑遮罩）-> 暖可可棕
                if (name == "Background" && IsOld(c))
                    img.color = new Color(Cocoa.r, Cocoa.g, Cocoa.b, c.a);
                // 渐变层 -> 暖金橙（保留原 alpha）
                else if (name == "Gradient" && IsOld(c))
                    img.color = new Color(WarmOrange.r, WarmOrange.g, WarmOrange.b, c.a);
                // 放射线 -> 奶油黄（浅暖光）
                else if (name == "Rays")
                    img.color = new Color(Cream.r, Cream.g, Cream.b, 0.35f);
                // 领取按钮底色 -> 翠绿
                else if (name == "ClaimButton" && IsOld(c))
                    img.color = new Color(Green.r, Green.g, Green.b, c.a);
                // 皇冠 -> 暖金橙
                else if (name == "Crown")
                    img.color = WarmOrange;
            }
        }

        private static bool IsOld(Color c)
        {
            for (int i = 0; i < OldTeals.Length; i++)
            {
                var o = OldTeals[i];
                if (Mathf.Abs(c.r - o.r) < 0.02f && Mathf.Abs(c.g - o.g) < 0.02f &&
                    Mathf.Abs(c.b - o.b) < 0.02f && Mathf.Abs(c.a - o.a) < 0.02f)
                    return true;
            }
            return false;
        }
    }
}
