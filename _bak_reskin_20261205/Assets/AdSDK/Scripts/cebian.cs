using System;
using UnityEngine;
using UnityEngine.UI;
using TTSDK;
using TTSDK.UNBridgeLib.LitJson;

/// <summary>
/// 「前往侧边栏」按钮：唤起抖音小游戏侧边栏。
/// 该脚本必须挂在 cebianPanel 根节点上（预制体里已挂好并绑定 btn_Go），
/// 否则按钮没有任何监听，点下去既不会跳转也不会报错。
/// 抖音开发者工具不支持 navigateToScene，请用手机扫码预览验证。
/// </summary>
public class cebian : MonoBehaviour
{
    //前往按钮
    public Button btn_Go;

    private bool wired;
    private bool navigating;

    private void Awake()
    {
        // 预制体里没绑定时，按层级自动找一次：cebianPanel/box/go
        if (btn_Go == null)
        {
            Transform go = transform.Find("box/go");
            if (go != null)
                btn_Go = go.GetComponent<Button>();
        }

        if (btn_Go == null)
        {
            Debug.LogError("[侧边栏] 未找到「前往侧边栏」按钮（box/go），面板上的跳转不可用");
            return;
        }

        if (!wired)
        {
            wired = true;
            btn_Go.onClick.RemoveListener(NavigateToSideBar);
            btn_Go.onClick.AddListener(NavigateToSideBar);
        }
    }

    /// <summary>
    /// 跳转到侧边栏
    /// </summary>
    public void NavigateToSideBar()
    {
        // 防止连点重复唤起
        if (navigating)
            return;
        navigating = true;

        Debug.Log("[侧边栏] 点击前往侧边栏，开始唤起");

        // 抖音开发者工具不支持 navigateToScene，只有真机抖音里才有效
        try
        {
            var sys = TT.GetSystemInfo();
            if (sys != null && sys.platform == "devtools")
                Debug.LogWarning("[侧边栏] 当前在抖音开发者工具中，navigateToScene 不受支持，请用手机扫码预览验证");
        }
        catch (Exception)
        {
            // 编辑器下 TTSDK 为 mock，取不到系统信息，忽略
        }

        try
        {
            var data = new JsonData
            {
                ["scene"] = "sidebar",
            };
            TT.NavigateToScene(data,
                () =>
                {
                    navigating = false;
                    Debug.Log("[侧边栏] navigate to scene success");
                    // 已经切到抖音侧边栏，把引导面板关掉，回来时不挡操作
                    gameObject.SetActive(false);
                },
                () =>
                {
                    Debug.Log("[侧边栏] navigate to scene complete");
                },
                (errCode, errMsg) =>
                {
                    navigating = false;
                    Debug.LogError($"[侧边栏] navigate to scene error, errCode:{errCode}, errMsg:{errMsg}");
                });
        }
        catch (Exception e)
        {
            navigating = false;
            Debug.LogError("[侧边栏] 跳转到侧边栏异常: " + e);
        }
    }
}
