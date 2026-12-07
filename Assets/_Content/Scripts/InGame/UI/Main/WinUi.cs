using System.Collections;
using _Content.Data;
using _Content.InGame.Manager;
using _Content.InGame.Managers;
using Common.UI;
using DG.Tweening;
using Doozy.Engine.UI;
using TMPro;
using UnityEngine;

namespace _Content.InGame.UI.Main
{
	public class WinUi : UIViewWrapper
	{
		[SerializeField] private UIButton _claimButton;
		[SerializeField] private TextMeshProUGUI _coinsCountText;
		[SerializeField] private GameObject _keysObject;
		[SerializeField] private RectTransform _particlsStartPosition;
		[SerializeField] private RectTransform _keyParticlesStartPosition;
		private int _reward;
		private bool _claiming;
		private bool _rewardGranted;
		private Coroutine _adTimeout;

		public override void ShowView(bool force = false)
		{
			base.ShowView(force);
			// 通关时展示抖音插屏广告（抖音平台有启动 15s / 间隔 30s 频控，未到间隔时不会真正展示）
			AdManager.Instance?.ShowInterstitialAd();
			StopAdTimeout();
			_claiming = false;
			_rewardGranted = false;
			UpdateInfo();
		}

		private void UpdateInfo()
		{
			_reward = GameplayManager.Instance.GetRewardForLevel();
			_coinsCountText.text = $"+{_reward}";
			_keysObject.SetActive(GameplayManager.Instance.CurrentLevelKeys > 0);
			_claimButton.EnableButton();
		}

		/// <summary>
		/// 领取按钮：先播放抖音激励视频，看完整金币翻倍；
		/// 广告没看完 / 拉取失败时按普通奖励发放，保证流程不会卡住。
		/// </summary>
		public void OnClaimButton()
		{
			if (_claiming)
				return;

			_claiming = true;
			_claimButton.DisableButton();
			PlayRewardedVideo();
		}

		private void PlayRewardedVideo()
		{
			// 兜底：广告长时间无回调时按普通奖励发放
			_adTimeout = StartCoroutine(AdTimeout());

			// 弹「看视频奖励翻倍」确认框：
			// 确认 -> 看完激励视频 -> 双倍；返回 / 广告失败 -> 普通奖励
			AdConfirm.Show(
				() => GrantReward(2),
				() => GrantReward(1),
				reason =>
				{
					Debug.LogWarning($"[广告] 激励视频未完成（{reason}），按普通奖励发放");
					GrantReward(1);
				},
				_reward);
		}

		/// <summary>
		/// 兜底：广告长时间没有回调（拉取卡住等）时按普通奖励发放，避免玩家卡在结算界面。
		/// 用 realtime 等待，因为播广告期间 Time.timeScale = 0。
		/// </summary>
		private IEnumerator AdTimeout()
		{
			yield return new WaitForSecondsRealtime(60f);
			if (!_rewardGranted)
			{
				Debug.LogWarning("[广告] 激励视频 60 秒无回调，按普通奖励发放");
				GrantReward(1);
			}
		}

		private void StopAdTimeout()
		{
			if (_adTimeout != null)
			{
				StopCoroutine(_adTimeout);
				_adTimeout = null;
			}
		}

		private void GrantReward(int multiplier)
		{
			if (_rewardGranted)
				return;

			_rewardGranted = true;
			StopAdTimeout();
			AdConfirm.Hide();

			int coins = _reward * multiplier;
			_coinsCountText.text = $"+{coins}";
			Debug.Log($"[广告] 发放通关奖励 x{multiplier}：{coins} 金币");

			UiParticleSystem.Instance.StartCoinParticles(_particlsStartPosition.position,
				UIManager.Instance.MoneyEndPoint.position);
			DOVirtual.DelayedCall(1f, () => { GameplayManager.Instance.AddCoinsToData(coins); });

			if (GameplayManager.Instance.CurrentLevelKeys > 0)
			{
				UiParticleSystem.Instance.StartKeyParticle(_keyParticlesStartPosition.position,
					UIManager.Instance.KeyEndPosition.position);
				DOVirtual.DelayedCall(1f, () => { GameplayManager.Instance.AddKeyToSave(); });
			}

			if (PlayerData.Instance.CurrentLevelsToPlay.Count == 1)
			{
				DOVirtual.DelayedCall(2f, () => { GameManager.Instance.ShowBonusGame(); });
			}
			else
			{
				DOVirtual.DelayedCall(2f, () => { GameManager.Instance.RestartAfterWinning(); });
			}
		}
	}
}
