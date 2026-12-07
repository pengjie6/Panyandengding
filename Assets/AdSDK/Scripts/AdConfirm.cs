using System;
using UnityEngine;
using UnityEngine.UI;

/// <summary>
/// 激励广告弹窗：「添加金币 100 / 返回 / 确认」
/// 确认 -> 播放抖音激励视频 -> 看完整回调 onCompleted；
/// 返回 -> 回调 onCancel（领取普通奖励）；
/// 广告没看完 / 拉取失败 -> 回调 onFail（同样按普通奖励兜底）。
/// </summary>
public class AdConfirm : MonoBehaviour
{
    private static AdConfirm instance;

    [SerializeField] private Button btnClose;
    [SerializeField] private Button btnConfirm;
    [SerializeField] private Text valueText;
    [SerializeField] private Text tipsText;

    private Action onCompleted;
    private Action onCancel;
    private Action<string> onFail;
    private bool processing;

    /// <param name="onCompleted">看完激励视频</param>
    /// <param name="onCancel">点「返回」，不看广告</param>
    /// <param name="onFail">广告未完成 / 失败</param>
    /// <param name="rewardValue">弹窗上展示的奖励数值，小于 0 表示不修改预制体里的默认值</param>
    /// <param name="customTips">自定义提示文案；null 表示沿用默认的「看广告双倍领取」（通关翻倍场景）</param>
    public static void Show(Action onCompleted, Action onCancel = null, Action<string> onFail = null, int rewardValue = -1, string customTips = null)
    {
        if (instance == null)
        {
            // 加载 AdConfirm 预制体
            GameObject prefab = Resources.Load<GameObject>("AdConfirm");
            if (prefab == null)
            {
                Debug.LogError("AdConfirm 预制体未找到，请确保其位于 Resources 文件夹中。");
                onFail?.Invoke("广告弹窗加载失败");
                return;
            }

            GameObject adConfirmInstance = Instantiate(prefab);
            instance = adConfirmInstance.GetComponent<AdConfirm>();

            if (instance == null)
            {
                Debug.LogError("AdConfirm 脚本未附加到预制体上，请检查预制体设置。");
                Destroy(adConfirmInstance);
                onFail?.Invoke("广告弹窗初始化失败");
                return;
            }
        }

        instance.processing = false;
        instance.onCompleted = onCompleted;
        instance.onCancel = onCancel;
        instance.onFail = onFail;
        instance.SetRewardValue(rewardValue, customTips);
        instance.gameObject.SetActive(true);
    }

    private void Awake()
    {
        if (instance != null && instance != this)
        {
            Destroy(gameObject);
            return;
        }

        instance = this;
        gameObject.SetActive(false);
        FindTexts();
        btnClose?.onClick.AddListener(this.OnClose);
        btnConfirm?.onClick.AddListener(this.OnConfirm);
    }

    /// <summary>
    /// 预制体里的文本没有序列化引用，按名字兜底查找一次。
    /// </summary>
    private void FindTexts()
    {
        if (tipsText == null)
            tipsText = FindTextByName("tips (1)");

        if (valueText == null)
            valueText = FindTextByName("value");
    }

    private Text FindTextByName(string name)
    {
        foreach (var t in GetComponentsInChildren<Text>(true))
        {
            if (t.gameObject.name == name)
                return t;
        }

        return null;
    }

    private void SetRewardValue(int rewardValue, string customTips = null)
    {
        if (rewardValue < 0)
            return;

        FindTexts();
        if (valueText != null)
            valueText.text = rewardValue.ToString();
        if (tipsText != null)
            tipsText.text = string.IsNullOrEmpty(customTips) ? "看广告双倍领取" : customTips;
    }

    /// <summary>
    /// 关闭弹窗并清空回调（奖励已经发过时用来兜底，避免弹窗卡住）。
    /// </summary>
    public static void Hide()
    {
        if (instance == null)
            return;

        instance.ClearCallbacks();
        instance.gameObject.SetActive(false);
    }

    private void OnClose()
    {
        if (processing)
            return;

        var cancel = this.onCancel;
        this.ClearCallbacks();
        this.gameObject.SetActive(false);
        cancel?.Invoke();
    }

    private void OnConfirm()
    {
        if (processing)
            return;

        this.processing = true;

#if UNITY_EDITOR
        // 编辑器里 TTSDK 是 mock 不会回调，直接模拟看完广告
        var done = this.onCompleted;
        this.ClearCallbacks();
        this.gameObject.SetActive(false);
        done?.Invoke();
#else
        if (AdManager.Instance == null)
        {
            Debug.LogError("[广告] 场景里没有 AdManager，无法播放广告");
            this.OnAdError("广告服务未初始化");
            return;
        }

        AdManager.Instance.ShowRewardedVideoAd(this.OnAdWatched, this.OnAdError);
#endif
    }

    private void OnAdWatched()
    {
        Debug.Log("广告观看完成");
        var done = this.onCompleted;
        this.ClearCallbacks();
        this.gameObject.SetActive(false);
        done?.Invoke();
    }

    private void OnAdError(string errorMessage)
    {
        Debug.LogError($"广告播放失败: {errorMessage}");

        var fail = this.onFail;
        this.ClearCallbacks();
        this.gameObject.SetActive(false);
        this.ShowErrorTip();
        fail?.Invoke(errorMessage);
    }

    private void ClearCallbacks()
    {
        this.processing = false;
        this.onCompleted = null;
        this.onCancel = null;
        this.onFail = null;
    }

    private void ShowErrorTip()
    {
        // 加载 AdError 预制体
        GameObject adErrorPrefab = Resources.Load<GameObject>("AdError");
        if (adErrorPrefab == null)
        {
            Debug.LogError("AdError 预制体未找到，请确保其位于 Resources 文件夹中。");
            return;
        }

        GameObject adErrorInstance = Instantiate(adErrorPrefab, transform.position, Quaternion.identity);
        Destroy(adErrorInstance, 1.5f);
    }
}
