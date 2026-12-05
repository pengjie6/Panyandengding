using UnityEngine;
using UnityEngine.UI;
using UnityEngine.SceneManagement;

namespace WanFeng
{
    /// <summary>
    /// 启动 Logo（闯障登顶望川）
    /// 需求：只在「游戏启动后第一次进来」的这一个画面里，居中显示一次；其它任何时候都不出现。
    ///  - 整个启动过程只创建一次（static 标记），进关 / 重开 / 回主菜单都不会再弹
    ///  - 不再缩到顶部变成小标牌
    ///  - 玩家第一次碰屏幕（真正上手）后淡出销毁，之后永久消失
    ///  - 至少完整显示 1.2 秒，不会闪一下就没
    ///
    /// 实现：运行时自建 Overlay Canvas（sortingOrder 30000，压在所有 HUD 之上），
    /// 不依赖场景里的任何 UI，也不做「被遮挡就隐藏」的判断（那会让它在某些界面上完全不显示）。
    /// </summary>
    public class LogoInjector : MonoBehaviour
    {
        private const string SpriteBig = "UI/wq_logo";
        private const string RootName = "WQ_Logo_Root";
        private const string MenuSceneName = "MainScene";

        private const int SortingOrder = 30000;       // 顶部 HUD / 弹窗之上

        private const float BigWidthFrac = 0.52f;     // 占屏宽比例
        private const float BigWidthMin = 220f;
        private const float BigWidthMax = 900f;
        private const float AlphaBig = 0.97f;

        private const float FadeInTime = 0.40f;
        private const float FadeOutTime = 0.40f;
        private const float HoldTime = 1.2f;          // 淡入后至少完整显示的时间
        private const float MaxLife = 12f;            // 兜底：玩家一直不动，最多停留这么久

        // 每次启动只显示一次
        private static bool _spawned;

        private RectTransform _bigRt;
        private CanvasGroup _bigCg;
        private GameObject _canvasGo;

        private float _alpha;
        private float _hold = HoldTime;
        private float _life;
        private float _bob;
        private bool _dismissed;
        private bool _consumed;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        private static void Bootstrap()
        {
            _spawned = false;   // 每次启动进入 Play / 真机启动，重置一次
            SceneManager.sceneLoaded -= OnSceneLoaded;
            SceneManager.sceneLoaded += OnSceneLoaded;
            TryInject(SceneManager.GetActiveScene());
        }

        private static void OnSceneLoaded(Scene scene, LoadSceneMode mode)
        {
            // 只在主场景创建，且整个启动过程只创建一次；关卡是 Additive 加载，不重弹
            TryInject(scene);
        }

        private static void TryInject(Scene scene)
        {
            if (_spawned) return;
            if (!scene.IsValid() || scene.name != MenuSceneName) return;
            if (GameObject.Find(RootName) != null) { _spawned = true; return; }

            Sprite spBig = Resources.Load<Sprite>(SpriteBig);
            if (spBig == null)
            {
                Debug.LogWarning("[Logo] 未找到 Resources/" + SpriteBig);
                return;
            }

            var canvasGo = new GameObject("WQ_Logo_Canvas", typeof(Canvas), typeof(CanvasScaler));
            var canvas = canvasGo.GetComponent<Canvas>();
            canvas.renderMode = RenderMode.ScreenSpaceOverlay;
            canvas.sortingOrder = SortingOrder;

            var scaler = canvasGo.GetComponent<CanvasScaler>();
            scaler.uiScaleMode = CanvasScaler.ScaleMode.ConstantPixelSize;
            scaler.scaleFactor = 1f;
            scaler.referencePixelsPerUnit = 100f;

            // root 必须铺满整个屏幕，否则子物体的居中锚点会跑偏
            var root = new GameObject(RootName, typeof(RectTransform));
            var rootRt = (RectTransform)root.transform;
            rootRt.SetParent(canvasGo.transform, false);
            rootRt.anchorMin = Vector2.zero;
            rootRt.anchorMax = Vector2.one;
            rootRt.pivot = new Vector2(0.5f, 0.5f);
            rootRt.offsetMin = Vector2.zero;
            rootRt.offsetMax = Vector2.zero;
            rootRt.localScale = Vector3.one;

            var anim = root.AddComponent<LogoInjector>();
            anim._canvasGo = canvasGo;
            anim._bigRt = MakeImage(root.transform, "WQ_Logo_Big", spBig, out anim._bigCg);

            canvasGo.layer = root.layer = 5; // UI
            _spawned = true;

            Debug.Log("[Logo] 启动 Logo 已创建并居中显示（只显示这一次）");
            anim.Apply();
        }

        private static RectTransform MakeImage(Transform parent, string name, Sprite sprite,
                                               out CanvasGroup cg)
        {
            var go = new GameObject(name, typeof(RectTransform), typeof(CanvasGroup), typeof(Image));
            go.transform.SetParent(parent, false);
            go.layer = 5;

            var rt = (RectTransform)go.transform;
            rt.anchorMin = new Vector2(0.5f, 0.5f);
            rt.anchorMax = new Vector2(0.5f, 0.5f);
            rt.pivot = new Vector2(0.5f, 0.5f);
            rt.localScale = Vector3.one;
            rt.anchoredPosition = Vector2.zero;
            rt.sizeDelta = new Vector2(100f, 100f);

            var img = go.GetComponent<Image>();
            img.sprite = sprite;
            img.preserveAspect = true;
            img.raycastTarget = false;   // 不挡点击，玩家点哪儿都能收起
            img.type = Image.Type.Simple;

            cg = go.GetComponent<CanvasGroup>();
            cg.alpha = 0f;
            cg.blocksRaycasts = false;
            cg.interactable = false;
            return rt;
        }

        private void Update()
        {
            float dt = Time.unscaledDeltaTime;
            _bob += dt;

            if (_consumed) return;

            if (!_dismissed)
            {
                _life += dt;

                // 只等「玩家第一次碰屏幕」——这是真正上手的那一刻，收起后就永久不再出现
                bool touched = Input.GetMouseButtonDown(0) || Input.touchCount > 0;
                if ((touched || _life > MaxLife) && _hold <= 0f) _dismissed = true;
            }

            // 淡入 / 保持 / 淡出
            if (_dismissed)
                _alpha = Mathf.MoveTowards(_alpha, 0f, dt / FadeOutTime);
            else
            {
                _alpha = Mathf.MoveTowards(_alpha, AlphaBig, dt / FadeInTime);
                if (_alpha >= AlphaBig) _hold -= dt;
            }

            Apply();

            // 淡出完成 -> 整个 canvas 销毁，本次启动不再出现
            if (_dismissed && _alpha <= 0.001f)
            {
                _consumed = true;
                if (_canvasGo != null) Destroy(_canvasGo);
            }
        }

        private void Apply()
        {
            if (_bigRt == null) return;

            float sw = Screen.width;
            float bigW = Mathf.Clamp(sw * BigWidthFrac, BigWidthMin, BigWidthMax);

            _bigRt.sizeDelta = new Vector2(bigW, bigW);
            // 严格居中，只有 ±3px 的缓慢呼吸，不做任何位移/缩放动画
            _bigRt.anchoredPosition = new Vector2(0f, Mathf.Sin(_bob * 1.1f) * 3f);
            _bigRt.localScale = Vector3.one;

            if (_bigCg != null) _bigCg.alpha = _alpha;
        }
    }
}
