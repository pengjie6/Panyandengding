using _Content.Data;
using _Content.InGame.Manager;
using _Content.InGame.Managers;
using UnityEngine;
using UnityEngine.UI;

/// <summary>
/// HUD 上「看广告领岳晶」按钮：点一下先弹 <see cref="AdConfirm"/> 的确认框
/// （「看广告领岳晶 +30 / 取消 / 去观看」），玩家点「去观看」才播激励视频，
/// 看完整条视频后发 30 岳晶；点「取消」什么都不做。
///
/// 和通关结算的「双倍领取」是两条独立流程：通关结算仍然由玩家在结算面板上
/// 自己选「普通领取」或「双倍领取」，这里不影响它。
/// </summary>
[DisallowMultipleComponent]
[RequireComponent(typeof(Button))]
public class RewardAdCoinButton : MonoBehaviour
{
    /// <summary>看完整条视频发放的岳晶数量。</summary>
    [SerializeField] private int rewardAmount = 30;

    private Button _button;
    private bool _dialogOpen;

    private void Awake()
    {
        _button = GetComponent<Button>();
        if (_button != null)
            _button.onClick.AddListener(OnClick);
    }

    private void OnDestroy()
    {
        if (_button != null)
            _button.onClick.RemoveListener(OnClick);
    }

    /// <summary>按钮点击：先弹确认框，确认后才播广告。</summary>
    public void OnClick()
    {
        // 弹窗是模态的，这里只是防止同一次点击重复弹
        if (_dialogOpen)
            return;

        _dialogOpen = true;
        AdConfirm.ShowWatchAd(rewardAmount, OnAdWatched, OnCanceled, OnAdFailed);
    }

    /// <summary>看完整条激励视频。</summary>
    private void OnAdWatched()
    {
        _dialogOpen = false;

        PlayerData.Instance.AddCoins(rewardAmount);
        Debug.Log($"[广告] 激励视频观看完成，发放岳晶 +{rewardAmount}");

        PlayCoinParticles();
    }

    /// <summary>点了「取消」。</summary>
    private void OnCanceled()
    {
        _dialogOpen = false;
        Debug.Log("[广告] 玩家取消了观看激励视频");
    }

    /// <summary>广告没看完 / 拉取失败（错误提示由 AdConfirm 负责弹）。</summary>
    private void OnAdFailed(string reason)
    {
        _dialogOpen = false;
        Debug.LogWarning($"[广告] 激励视频未完成：{reason}");
    }

    /// <summary>能接到金币飞向 HUD 的动效就接，接不到也不影响发奖。</summary>
    private void PlayCoinParticles()
    {
        var particles = FindObjectOfType<UiParticleSystem>();
        if (particles == null)
            return;

        var ui = FindObjectOfType<UIManager>();
        if (ui == null || ui.MoneyEndPoint == null)
            return;

        particles.StartCoinParticles(transform.position, ui.MoneyEndPoint.position, 8);
    }
}
