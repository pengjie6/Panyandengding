using _Content.InGame.Manager;
using _Content.InGame.Managers;
using Common.UI;
using DG.Tweening;
using Doozy.Engine.UI;
using TMPro;
using UnityEngine;

namespace _Content.InGame.UI.Main
{
	public class FailedUi : UIViewWrapper
	{
		[SerializeField] private UIButton _restartButton;
		[SerializeField] private TextMeshProUGUI _rewardText;
		[SerializeField] private RectTransform _particlsStartPosition;
		private int _reward;

		public override void ShowView(bool force = false)
		{
			base.ShowView(force);
			// 失败时展示抖音插屏广告（抖音平台有启动 15s / 间隔 30s 频控，未到间隔时不会真正展示）
			AdManager.Instance?.ShowInterstitialAd();
			UpdateInfo();
		}

		private void UpdateInfo()
		{
			_reward = 5;
			_restartButton.EnableButton();
			_rewardText.text = $"+{_reward}";
		}

		public void Restart()
		{
			_restartButton.DisableButton();
			UiParticleSystem.Instance.StartCoinParticles(_particlsStartPosition.position,
				UIManager.Instance.MoneyEndPoint.position);
			DOVirtual.DelayedCall(1f, () => { GameplayManager.Instance.AddCoinsToData(_reward); });
			DOVirtual.DelayedCall(2f, () => { GameManager.Instance.RestartAfterDefeat(); });
		}
	}
}