// 探秘突破障碍换皮 · 结算页标题兜底修正（新建独立文件，不修改任何现有代码）
// 背景：SnowPeakNamesReskin（望川->秘境）与 SnowPeakReskin（登顶望川->探秘突破障碍）
//       都在 AfterSceneLoad 启动并按帧扫描，若前者先执行，会把「登顶望川」先改成「登顶秘境」，
//       导致后者的整串匹配失效，结算页一直显示错误旧名。
// 方案：持续幂等扫描，把两种中间态统一纠正为当前游戏名；中文全部用 \u 转义，规避编码/OPS 问题。
using System;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace SnowPeak
{
    public sealed class SnowPeakTitleFix : MonoBehaviour
    {
        private const string RootName = "__SnowPeak_TitleFix_Root";
        private const string Target = "\u63A2\u79D8\u7A81\u7834\u969C\u788D"; // 探秘突破障碍

        private static readonly string[][] TitleMap =
        {
            new[] { "\u767B\u9876\u79D8\u5883", Target },             // 登顶秘境（中间态）
            new[] { "\u95EF\u969C\u767B\u9876\u79D8\u5883", Target }, // 闯障登顶秘境
            new[] { "\u767B\u9876\u671B\u5DDD", Target },             // 登顶望川（漏网原文）
            new[] { "\u95EF\u969C\u767B\u9876\u671B\u5DDD", Target }, // 闯障登顶望川（漏网原文）
        };

        private float _timer;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        private static void Boot()
        {
            if (GameObject.Find(RootName) != null) return;
            var go = new GameObject(RootName);
            DontDestroyOnLoad(go);
            go.AddComponent<SnowPeakTitleFix>();
        }

        private void Update()
        {
            _timer -= Time.unscaledDeltaTime;
            if (_timer > 0f) return;
            _timer = 0.3f;

            var tmpAll = Resources.FindObjectsOfTypeAll<TMP_Text>();
            for (int i = 0; i < tmpAll.Length; i++)
            {
                var t = tmpAll[i];
                if (t == null || !t.gameObject.scene.IsValid()) continue;
                Fix(t.text, s => t.text = s);
            }

            var uiAll = Resources.FindObjectsOfTypeAll<Text>();
            for (int i = 0; i < uiAll.Length; i++)
            {
                var t = uiAll[i];
                if (t == null || !t.gameObject.scene.IsValid()) continue;
                Fix(t.text, s => t.text = s);
            }
        }

        private static void Fix(string src, Action<string> setter)
        {
            if (string.IsNullOrEmpty(src)) return;
            var dst = src;
            for (int k = 0; k < TitleMap.Length; k++)
                dst = dst.Replace(TitleMap[k][0], TitleMap[k][1]);
            if (dst != src) setter(dst);
        }
    }
}
