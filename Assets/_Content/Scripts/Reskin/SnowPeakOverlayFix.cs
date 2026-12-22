// 探秘突破障碍换皮 · 文字遮挡与可读性修复（新建独立文件，不修改任何现有代码）
// 背景：
//  1) 通关奖励页 SnowPeakReskin 注入的 __SnowPeak_BigWord（突破障碍）大字被 380x380 的皇冠挡住，
//     只露出「突」「碍」两字，看着像遮挡错误；标题横幅已完整显示游戏名，该大字属重复装饰 → 隐藏。
//  2) 侧边栏弹窗 cebianPanel 的 4 段说明文字被换成浅奶油白（1,0.96,0.88），在浅背景上看不清 → 改深可可色。
// 只依赖 UnityEngine.UI / Transform 公共 API，中文全 \u 转义，规避 OPS 混淆。
using System;
using UnityEngine;
using UnityEngine.UI;

namespace SnowPeak
{
    public sealed class SnowPeakOverlayFix : MonoBehaviour
    {
        private const string RootName = "__SnowPeak_OverlayFix_Root";
        private const string BigWordName = "__SnowPeak_BigWord";
        private const string SidePanelName = "cebianPanel";

        // 深可可墨色（浅底上的正文）
        private static readonly Color InkDark = new Color(0.18f, 0.12f, 0.08f, 1f);

        // 侧边栏里的标题/说明文字关键词（子串匹配，避免换肤改字后整段失配）
        private static readonly string[] SideTextKeys =
        {
            "\u4FA7\u8FB9\u680F",       // 侧边栏
            "\u70B9\u51FB",             // 点击
            "\u524D\u5F80",             // 前往
        };

        private float _timer;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        private static void Boot()
        {
            if (GameObject.Find(RootName) != null) return;
            var go = new GameObject(RootName);
            DontDestroyOnLoad(go);
            go.AddComponent<SnowPeakOverlayFix>();
        }

        private void Update()
        {
            _timer -= Time.unscaledDeltaTime;
            if (_timer > 0f) return;
            _timer = 0.35f;

            FixHiddenBigWord();
            FixSidePanelText();
        }

        // 通关页：隐藏被皇冠遮挡的重复大字
        private static void FixHiddenBigWord()
        {
            var all = Resources.FindObjectsOfTypeAll<Transform>();
            for (int i = 0; i < all.Length; i++)
            {
                var t = all[i];
                if (t != null && t.gameObject.scene.IsValid() && t.name == BigWordName)
                    t.gameObject.SetActive(false);
            }
        }

        // 侧边栏：浅字改深字
        private static void FixSidePanelText()
        {
            var all = Resources.FindObjectsOfTypeAll<Transform>();
            Transform panel = null;
            for (int i = 0; i < all.Length; i++)
            {
                var t = all[i];
                if (t != null && t.gameObject.scene.IsValid() && t.name == SidePanelName)
                {
                    panel = t;
                    break;
                }
            }
            if (panel == null) return;

            var texts = panel.GetComponentsInChildren<Text>(true);
            for (int i = 0; i < texts.Length; i++)
            {
                var txt = texts[i];
                var s = txt.text;
                if (string.IsNullOrEmpty(s)) continue;
                for (int k = 0; k < SideTextKeys.Length; k++)
                {
                    if (s.IndexOf(SideTextKeys[k], StringComparison.Ordinal) >= 0)
                    {
                        txt.color = InkDark;
                        break;
                    }
                }
            }
        }
    }
}
