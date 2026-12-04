using UnityEngine;
using UnityEngine.SceneManagement;
using _Content.InGame.UI.Main;

/// <summary>
/// 通关后播放插屏广告（独立脚本，不改动任何现有脚本，运行时自动挂载）。
///
/// 判定方式：通关界面的 <see cref="WinUi.IsShown"/> 由「显示」变成「隐藏 / 被销毁」
/// （= 玩家已经领完奖励，正在进入下一关或小游戏），此时播一次插屏。
/// 这样不会盖住结算面板，也不会打断激励视频的领取流程。
///
/// 抖音平台自身还有两条硬限制（15 秒内启动、两次间隔 30 秒），
/// 这里再叠一层 45 秒冷却，避免小游戏/下一关连续弹两次。
/// </summary>
public class WinInterstitialOnClear : MonoBehaviour
{
    /// <summary>检查通关界面状态的间隔（秒）。</summary>
    private const float PollInterval = 0.35f;

    /// <summary>两次插屏之间的最小间隔（秒）。</summary>
    private const float MinInterval = 45f;

    /// <summary>通关界面收起后，延迟多久再播（等过场动画/加载界面稳定）。</summary>
    private const float ShowDelay = 0.5f;

    private static WinInterstitialOnClear _runner;
    private static float _lastShowTime = -9999f;

    private WinUi _winUi;
    private bool _sawWin;
    private float _nextSearchTime;
    private float _nextPollTime;

    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
    private static void Bootstrap()
    {
        if (_runner != null)
            return;

        var go = new GameObject("[WinInterstitialOnClear]");
        DontDestroyOnLoad(go);
        _runner = go.AddComponent<WinInterstitialOnClear>();
        SceneManager.sceneLoaded += _runner.OnSceneLoaded;

        Debug.Log("[广告] 通关插屏组件已挂载（领完奖励进入下一关时播放）");
    }

    private void OnSceneLoaded(Scene scene, LoadSceneMode mode)
    {
        // 换场景后缓存的通关界面引用会失效，重新找一次
        _winUi = null;
        _nextSearchTime = 0f;
    }

    private void Update()
    {
        if (Time.unscaledTime < _nextPollTime)
            return;

        _nextPollTime = Time.unscaledTime + PollInterval;

        if (_winUi == null && Time.unscaledTime >= _nextSearchTime)
        {
            // 通关界面平时是隐藏的，必须带 includeInactive 才找得到
            var views = FindObjectsOfType<WinUi>(true);
            if (views.Length > 0)
                _winUi = views[0];

            _nextSearchTime = Time.unscaledTime + 1f;
        }

        bool shown = _winUi != null && _winUi.IsShown;

        if (shown)
        {
            _sawWin = true;
            return;
        }

        if (!_sawWin)
            return;

        // 通关界面收起了 —— 玩家已经领完奖励
        _sawWin = false;
        TryShowInterstitial();
    }

    private void TryShowInterstitial()
    {
        if (Time.unscaledTime - _lastShowTime < MinInterval)
        {
            Debug.Log("[广告] 距上次插屏不足 "
                      + MinInterval + " 秒，本次跳过");
            return;
        }

        _lastShowTime = Time.unscaledTime;

        if (AdManager.Instance == null)
        {
            Debug.LogWarning("[广告] 场景里没有 AdManager，跳过通关插屏");
            return;
        }

#if UNITY_EDITOR
        // 编辑器里 TTSDK 是 mock，真正调用会走到空的广告实例上，容易报空引用；只打日志方便验证时机
        Debug.Log("[广告] 编辑器内不实际播放通关插屏（真机才会展示）");
#else
        StartCoroutine(ShowAfterDelay());
#endif
    }

    private System.Collections.IEnumerator ShowAfterDelay()
    {
        yield return new WaitForSecondsRealtime(ShowDelay);

        if (AdManager.Instance == null)
            yield break;

        try
        {
            Debug.Log("[广告] 通关后展示插屏");
            AdManager.Instance.ShowInterstitialAd();
        }
        catch (System.Exception e)
        {
            Debug.LogWarning("[广告] 通关插屏播放异常：" + e.Message);
        }
    }
}
