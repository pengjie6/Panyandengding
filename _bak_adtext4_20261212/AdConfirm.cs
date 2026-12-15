using System;
using UnityEngine;
using UnityEngine.UI;

/// <summary>
/// 激励视频确认弹窗，两种用法共用同一个预制体：
/// 1) 通关结算 <see cref="Show"/>：「通关奖励 +N」「普通领取 / 双倍领取」；
///    双倍领取 -> 看完整条视频 -> onCompleted（翻倍），普通领取 -> onCancel（原奖励），
///    广告失败 -> onFail（按原奖励兜底），不强制看广告。
/// 2) HUD 免费岳晶 <see cref="ShowWatchAd"/>：「看广告领岳晶 +N」「取消 / 去观看」；
///    点「去观看」才播视频，看完整条才回调 onCompleted 发奖励，点「取消」什么都不发。
/// </summary>
public class AdConfirm : MonoBehaviour
{
    private static AdConfirm instance;

    [SerializeField] private Button btnClose;
    [SerializeField] private Button btnConfirm;
    [SerializeField] private Text valueText;
    [SerializeField] private Text tipsText;
    [SerializeField] private Text descText;

    // 两个按钮上的文字（预制体里没序列化，运行时按子节点取）
    private Text confirmLabel;
    private Text closeLabel;

    private Action onCompleted;
    private Action onCancel;
    private Action<string> onFail;
    private bool processing;

    /// <summary>
    /// 通关结算用：「通关奖励 +N / 普通领取 / 双倍领取」。
    /// </summary>
    /// <param name="onCompleted">看完激励视频</param>
    /// <param name="onCancel">点「普通领取」，不看广告</param>
    /// <param name="onFail">广告未完成 / 失败</param>
    /// <param name="rewardValue">弹窗上展示的奖励数值，小于 0 表示不修改预制体里的默认值</param>
    public static void Show(Action onCompleted, Action onCancel = null, Action<string> onFail = null, int rewardValue = -1)
    {
        var dialog = EnsureInstance();
        if (dialog == null)
        {
            onFail?.Invoke("广告弹窗加载失败");
            return;
        }

        dialog.processing = false;
        dialog.onCompleted = onCompleted;
        dialog.onCancel = onCancel;
        dialog.onFail = onFail;
        dialog.SetRewardValue(rewardValue);
        dialog.gameObject.SetActive(true);
    }

    /// <summary>
    /// HUD「看广告领岳晶」用：先弹这个确认框，点「去观看」才播激励视频，
    /// 看完整条视频后才回调 onCompleted（发奖励）；点「取消」什么都不做。
    /// </summary>
    /// <param name="rewardAmount">提示里展示的岳晶数量</param>
    /// <param name="onCompleted">看完整条视频（发奖励）</param>
    /// <param name="onCancel">点「取消」</param>
    /// <param name="onFail">广告未完成 / 拉取失败</param>
    public static void ShowWatchAd(int rewardAmount, Action onCompleted, Action onCancel = null,
        Action<string> onFail = null)
    {
        var dialog = EnsureInstance();
        if (dialog == null)
        {
            onFail?.Invoke("广告弹窗加载失败");
            return;
        }

        dialog.processing = false;
        dialog.onCompleted = onCompleted;
        dialog.onCancel = onCancel;
        dialog.onFail = onFail;
        dialog.SetWatchAdValue(rewardAmount);
        dialog.gameObject.SetActive(true);
    }

    /// <summary>取（或创建）全局唯一的弹窗实例。</summary>
    private static AdConfirm EnsureInstance()
    {
        if (instance != null)
            return instance;

        GameObject prefab = Resources.Load<GameObject>("AdConfirm");
        if (prefab == null)
        {
            Debug.LogError("AdConfirm 预制体未找到，请确保其位于 Resources 文件夹中。");
            return null;
        }

        GameObject adConfirmInstance = Instantiate(prefab);
        instance = adConfirmInstance.GetComponent<AdConfirm>();

        if (instance == null)
        {
            Debug.LogError("AdConfirm 脚本未附加到预制体上，请检查预制体设置。");
            Destroy(adConfirmInstance);
            return null;
        }

        return instance;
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

        if (descText == null)
            descText = FindTextByName("tips");

        if (confirmLabel == null && btnConfirm != null)
            confirmLabel = btnConfirm.GetComponentInChildren<Text>(true);

        if (closeLabel == null && btnClose != null)
            closeLabel = btnClose.GetComponentInChildren<Text>(true);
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

    /// <summary>通关结算：奖励 +N，按钮是「普通领取 / 双倍领取」。</summary>
    private void SetRewardValue(int rewardValue)
    {
        FindTexts();

        // 数值这一行默认是关的，展示弹窗时打开
        if (valueText != null)
        {
            valueText.gameObject.SetActive(true);
            if (rewardValue >= 0)
                valueText.text = "+" + rewardValue;
        }

        if (tipsText != null)
            tipsText.text = "通关奖励";

        if (descText != null)
            descText.text = rewardValue >= 0
                ? $"看完整视频，再得 {rewardValue} 岳晶"
                : "看完整视频，奖励翻倍";

        // 两行显示，一眼看懂「要看广告才能双倍」
        SetButtonLabels("普通领取", "看广告\n双倍领取");
    }

    /// <summary>HUD 的免费岳晶：奖励 +N，按钮是「取消 / 去观看」。</summary>
    private void SetWatchAdValue(int rewardAmount)
    {
        FindTexts();

        if (valueText != null)
        {
            valueText.gameObject.SetActive(true);
            valueText.text = "+" + rewardAmount;
        }

        if (tipsText != null)
            tipsText.text = "看广告领岳晶";

        if (descText != null)
            descText.text = "看完整视频，立即到账";

        SetButtonLabels("取消", "看广告\n领取");
    }

    private void SetButtonLabels(string closeText, string confirmText)
    {
        if (closeLabel != null)
            closeLabel.text = closeText;

        if (confirmLabel != null)
        {
            confirmLabel.text = confirmText;

            // 布局：[视频图标][文字]，文字区域从图标右侧开始（左缩进 54、右缩进 12），
            // 这样即使文案较长也会被 Best Fit 压缩到按钮内，绝不溢出气泡框
            RectTransform rt = confirmLabel.rectTransform;
            rt.anchorMin = Vector2.zero;
            rt.anchorMax = Vector2.one;
            rt.offsetMin = new Vector2(54f, 8f);
            rt.offsetMax = new Vector2(-12f, -8f);

            // Best Fit 自动缩字兜底（两行文案也能完整落在按钮内）
            confirmLabel.lineSpacing = 0.9f;
            confirmLabel.alignment = TextAnchor.MiddleCenter;
            confirmLabel.resizeTextForBestFit = true;
            confirmLabel.resizeTextMinSize = 16;
            confirmLabel.resizeTextMaxSize = 38;
        }

        // 视频广告小图标：固定放在按钮左侧、文字前面（不随文案变化）
        if (btnConfirm != null)
        {
            Transform icon = btnConfirm.transform.Find("icon");
            if (icon != null)
            {
                // 预制体里该节点默认隐藏，运行时强制激活保证广告标识可见
                icon.gameObject.SetActive(true);

                RectTransform irt = icon as RectTransform;
                if (irt != null)
                {
                    irt.anchorMin = new Vector2(0f, 0.5f);
                    irt.anchorMax = new Vector2(0f, 0.5f);
                    irt.pivot = new Vector2(0.5f, 0.5f);
                    irt.localScale = Vector3.one; // 预制体里曾被缩放到 0.2，导致图标只有 8x6 像素看不见
                    irt.sizeDelta = new Vector2(44f, 30f);
                    irt.anchoredPosition = new Vector2(28f, 0f);
                }
            }
        }
    }

    /// <summary>
    /// 关闭弹窗并重置回调（奖励已经发过时用来兜底，避免弹窗卡住）。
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
