using System;
using System.Collections;
using _Content.Data;
using _Content.InGame.UI.Misc;
using Common.UI;
using Doozy.Engine.Touchy;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
//电子邮件puhalskijsemen@gmail.com
//源码网站 开vpn全局模式打开 http://web3incubators.com/
//电报https://t.me/gamecode999
//网页客服 http://web3incubators.com/kefu.html
namespace _Content.InGame.Managers
{
	public class Bootstrapper: MonoBehaviour
	{
		[SerializeField] private UIViewWrapper _loading;
		private void Awake()
		{
			Application.targetFrameRate = 60;
			
			PlayerData.Instance.LastTimeBeforeStart = PlayerData.Instance.LastSavedTime;
			PlayerData.Instance.StartTime = DateTime.UtcNow;
		}
		
		private void OnApplicationPause(bool pauseStatus)
		{
			if (!pauseStatus)
			{
				TouchDetector.Instance.DetectTouch();
			}
		}

		private void OnApplicationFocus(bool focusStatus)
		{
			if (focusStatus)
				SetSettings();
		}

		private void OnEnable()
		{
			SetRenderScale();
			PrivacyAndTermsAccepted(false);
			if (_loading != null)
				_loading.ShowView(true);
		}

		private void SetRenderScale()
		{
			var pipelineAsset = GraphicsSettings.currentRenderPipeline as UniversalRenderPipelineAsset;
			if (pipelineAsset != null)
			{
				pipelineAsset.renderScale = 1f;
			}

			//DynamicResolutionScaling.Instance.RecalcRenderScaleAfterTime(2f);
		}
		
		public void PrivacyAndTermsAccepted(bool buttonClicked)
		{
			if (buttonClicked && !PlayerData.Instance.PrivacyAndTermsAccepted)
			{
				PlayerData.Instance.PrivacyAndTermsAccepted = true;
				PlayerData.Instance.Save();
			}
			
			StartCoroutine(StartGame());
		}

		private IEnumerator StartGame()
		{
			yield return new WaitForSeconds(0.1f);
			SetSettings();
			yield return new WaitForSeconds(0.4f);
			GameManager.Instance.StartGame();
		}

		private void SetSettings()
		{
			SettingsUi.SetMusicToManagers(PlayerData.Instance.MusicOn);
			SettingsUi.SetSoundToManagers(PlayerData.Instance.SoundOn);
			SettingsUi.SetVibrationToManagers(PlayerData.Instance.VibrationOn, false);
		}

		public static void ShowPrivacy()
		{
			Application.OpenURL("https://devgame.me/policy");
		}
	}
}