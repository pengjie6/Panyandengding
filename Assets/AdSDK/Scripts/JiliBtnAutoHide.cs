using _Content.InGame.UI.Misc;
using Doozy.Engine.UI;
using UnityEngine;

/// <summary>
/// HUD 上「看广告领岳晶」按钮（jiliBtn）的自动避让：
/// 打开「设置」面板（Doozy UIView「View - SettingsMenu」/ SettingsUi）时，
/// 把 jiliBtn 淡出并禁止点击，避免挡住设置面板；
/// 面板关闭后自动淡回原样。
///
/// 独立文件，不改动任何现有脚本：
/// 运行时启动一个常驻轮询器（0.25s 一次），
/// 找到场景里的 SettingsUi 和 RewardAdCoinButton（含未激活），
/// 用运行时附加的 CanvasGroup 做淡入淡出——不动按钮自身的 active 状态，
/// 避免和其它系统的显隐逻辑打架。
/// </summary>
public class JiliBtnAutoHide : MonoBehaviour
{
    private const float PollInterval = 0.25f;   // 轮询间隔
    private const float FadeSpeed = 6f;         // 淡入淡出速度（每秒）

    private static JiliBtnAutoHide _instance;

    private SettingsUi _settingsUi;
    private RewardAdCoinButton _jiliBtn;
    private CanvasGroup _jiliCg;
    private float _pollCd;
    private bool _wasOpen;

    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
    private static void Bootstrap()
    {
        if (_instance != null) return;
        var go = new GameObject("JiliBtnAutoHide_Runner");
        DontDestroyOnLoad(go);
        _instance = go.AddComponent<JiliBtnAutoHide>();
    }

    private void Update()
    {
        _pollCd -= Time.unscaledDeltaTime;
        if (_pollCd <= 0f)
        {
            _pollCd = PollInterval;
            Poll();
        }

        if (_jiliCg == null) return;

        bool open = IsSettingsOpen();
        float target = open ? 0f : 1f;
        float a = Mathf.MoveTowards(_jiliCg.alpha, target, Time.unscaledDeltaTime * FadeSpeed);
        _jiliCg.alpha = a;
        _jiliCg.blocksRaycasts = a > 0.5f;
        _jiliCg.interactable = a > 0.5f;

        if (open != _wasOpen)
        {
            _wasOpen = open;
            Debug.Log("[JiliHide] 设置面板 " + (open ? "打开 -> 隐藏 jiliBtn" : "关闭 -> 恢复 jiliBtn"));
        }
    }

    private void Poll()
    {
        if (_settingsUi == null)
        {
            var su = FindObjectsOfType<SettingsUi>(true);
            if (su != null && su.Length > 0) _settingsUi = su[0];
        }
        if (_jiliBtn == null)
        {
            var bs = FindObjectsOfType<RewardAdCoinButton>(true);
            if (bs != null && bs.Length > 0)
            {
                _jiliBtn = bs[0];
                _jiliCg = _jiliBtn.GetComponent<CanvasGroup>();
                if (_jiliCg == null) _jiliCg = _jiliBtn.gameObject.AddComponent<CanvasGroup>();
                _jiliCg.alpha = 1f;
                _jiliCg.blocksRaycasts = true;
            }
        }
    }

    /// <summary>设置面板当前是否处于「显示中 / 已显示」状态。</summary>
    private bool IsSettingsOpen()
    {
        if (_settingsUi == null) return false;
        var view = _settingsUi.GetComponent<UIView>();
        if (view == null) return false;
        return view.Visibility == VisibilityState.Visible || view.Visibility == VisibilityState.Showing;
    }
}
