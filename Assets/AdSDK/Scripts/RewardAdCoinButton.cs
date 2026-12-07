using System.Collections;
using _Content.Data;
using UnityEngine;
using UnityEngine.UI;

/// <summary>
/// 主页「看广告领星屑」按钮（MainScene 里的 jiliBtn）的运行时挂接器。
/// 独立文件、零侵入：不改动场景和现有脚本，启动后自动找到 jiliBtn，
/// 在它原有的持久点击回调之外追加一条运行时回调——
/// 弹 AdConfirm 确认框（数值 30），看完抖音激励视频发 30 金币（星屑）。
/// jiliBtn 原有的持久回调（把广告弹窗 SetActive(true)）与本回调共用同一个
/// AdConfirm 单例，先后执行互不冲突：本回调的 Show 会补齐回调并刷新数值。
/// </summary>
public static class RewardAdCoinButtonBootstrap
{
    /// <summary>看完一支激励视频发放的金币（星屑）数量。</summary>
    internal const int RewardAmount = 30;

    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
    private static void Init()
    {
        var host = new GameObject("RewardAdCoinButtonBootstrap");
        Object.DontDestroyOnLoad(host);
        host.AddComponent<RewardAdCoinButtonRuntime>();
    }
}

public class RewardAdCoinButtonRuntime : MonoBehaviour
{
    private Button _button;
    private bool _dialogOpen;

    private void Start()
    {
        StartCoroutine(FindButton());
    }

    /// <summary>
    /// jiliBtn 在常驻的 MainScene 里；每帧找一次直到找到，兼容场景加载时序。
    /// </summary>
    private IEnumerator FindButton()
    {
        while (_button == null)
        {
            foreach (var b in Resources.FindObjectsOfTypeAll<Button>())
            {
                if (b != null && b.gameObject.name == "jiliBtn" && b.gameObject.scene.IsValid())
                {
                    _button = b;
                    break;
                }
            }

            if (_button == null)
                yield return null;
        }

        _button.onClick.AddListener(OnClick);
        Debug.Log("[广告] 已挂接主页激励按钮 jiliBtn（看广告领 30 星屑）");
    }

    private void OnClick()
    {
        if (_dialogOpen)
            return;

        _dialogOpen = true;
        AdConfirm.Show(
            () =>
            {
                _dialogOpen = false;
                PlayerData.Instance.AddCoins(RewardAdCoinButtonBootstrap.RewardAmount);
                Debug.Log($"[广告] 主页激励视频完成，发放 {RewardAdCoinButtonBootstrap.RewardAmount} 星屑");
            },
            () => _dialogOpen = false,
            reason =>
            {
                _dialogOpen = false;
                Debug.LogWarning($"[广告] 主页激励视频未完成（{reason}），不发放奖励");
            },
            RewardAdCoinButtonBootstrap.RewardAmount,
            "领取30");
    }
}
