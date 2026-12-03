using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;
using UnityEngine.EventSystems;
using UnityEngine.SceneManagement;
using _Content.InGame.Managers;
using _Content.InGame.Characters;

namespace WanFeng
{
    /// <summary>
    /// 新 Logo（晚风轻揽星河）：
    /// 关卡开始前是一张大图，放在画面正中当主视觉；
    /// 玩家真正上手（第一次操作角色）后，一边缩小一边收到顶部，变成横向小标牌；
    /// 进入下一关会重新展开回正中。
    ///
    /// 实现：运行时自建一个 Overlay Canvas（sortingOrder 50）——
    /// 这是这个项目里唯一被验证能稳定显示的方式；
    /// 之前试过 ScreenSpaceCamera Canvas 和挂主摄像机的 SpriteRenderer 都会不显示。
    /// Canvas 的 RectTransform 必须铺满屏，否则顶部锚点会跑到屏幕中间。
    /// </summary>
    public class LogoInjector : MonoBehaviour
    {
        private const string SpriteBig = "UI/wq_logo";
        private const string SpriteBar = "UI/wq_logo_bar";
        private const string RootName = "WQ_Logo_Root";
        private const string MenuSceneName = "MainScene";

        // 大徽记
        private const float BigWidthFrac = 0.52f;     // 占屏宽比例
        private const float BigWidthMin = 220f;
        private const float BigWidthMax = 900f;
        private const float AlphaBig = 0.97f;

        // 顶部小标牌
        private const float BarWidthFrac = 0.42f;     // 占屏宽比例（高≈7.7% 屏高，不压 1-5 关卡数字条）
        private const float BarWidthMin = 180f;
        private const float BarWidthMax = 640f;
        private const float BarTopPadFrac = 0.015f;   // 离屏幕顶部
        private const float BarAspect = 1024f / 320f; // w/h = 3.2
        private const float AlphaBar = 0.95f;

        private const float AnimDuration = 0.65f;

        private RectTransform _bigRt;
        private RectTransform _barRt;
        private CanvasGroup _bigCg;
        private CanvasGroup _barCg;

        private float _fade;
        private float _shrink;      // 0 = 正中大徽记, 1 = 顶部小标牌
        private float _bob;
        private bool _started;
        private bool _logged;
        private float _searchCd;

        // 被别的界面挡住时隐藏
        private static readonly List<RaycastResult> Hits = new List<RaycastResult>();
        private readonly Vector2[] _pts = new Vector2[5];
        private PointerEventData _ped;
        private float _uiCheckCd;
        private float _hide;          // 0 = 正常显示, 1 = 完全隐藏
        private string _blocker;
        private string _lastBlockerLogged;

        private GameplayManager _gameplay;
        private PuppetController _puppet;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        private static void Bootstrap()
        {
            SceneManager.sceneLoaded -= OnSceneLoaded;
            SceneManager.sceneLoaded += OnSceneLoaded;
            TryInject(SceneManager.GetActiveScene());
        }

        private static void OnSceneLoaded(Scene scene, LoadSceneMode mode)
        {
            TryInject(scene);
        }

        private static void TryInject(Scene scene)
        {
            if (!scene.IsValid() || scene.name != MenuSceneName) return;
            if (GameObject.Find(RootName) != null) return;

            Sprite spBig = Resources.Load<Sprite>(SpriteBig);
            Sprite spBar = Resources.Load<Sprite>(SpriteBar);
            if (spBig == null)
            {
                Debug.LogWarning("[Logo] 未找到 Resources/" + SpriteBig);
                return;
            }

            // 自建 Overlay Canvas：不依赖场景里的 UI，也不会被广告 Canvas 盖住
            var canvasGo = new GameObject("WQ_Logo_Canvas", typeof(Canvas), typeof(CanvasScaler));
            var canvas = canvasGo.GetComponent<Canvas>();
            canvas.renderMode = RenderMode.ScreenSpaceOverlay;
            canvas.sortingOrder = 50;

            var scaler = canvasGo.GetComponent<CanvasScaler>();
            scaler.uiScaleMode = CanvasScaler.ScaleMode.ConstantPixelSize;
            scaler.scaleFactor = 1f;
            scaler.referencePixelsPerUnit = 100f;

            // 关键：root 必须铺满整个屏幕，否则子物体的 top 锚点会落到屏幕中间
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
            anim._bigRt = MakeImage(root.transform, "WQ_Logo_Big", spBig, out anim._bigCg, false);
            if (spBar != null)
                anim._barRt = MakeImage(root.transform, "WQ_Logo_Bar", spBar, out anim._barCg, true);

            // 只让标准 UI 层 + 顶层排序，保证一定画在所有东西上面
            canvasGo.layer = root.layer = 5; // UI

            Debug.Log("[Logo] Overlay Canvas 已创建（sortingOrder=50, 大徽记 + "
                      + (spBar != null ? "顶部标牌" : "无标牌") + "）");
            anim.Apply();
        }

        private static RectTransform MakeImage(Transform parent, string name, Sprite sprite,
                                               out CanvasGroup cg, bool topAnchored)
        {
            var go = new GameObject(name, typeof(RectTransform), typeof(CanvasGroup), typeof(Image));
            go.transform.SetParent(parent, false);
            go.layer = 5;

            var rt = (RectTransform)go.transform;
            if (topAnchored)
            {
                rt.anchorMin = new Vector2(0.5f, 1f);
                rt.anchorMax = new Vector2(0.5f, 1f);
                rt.pivot = new Vector2(0.5f, 1f);
            }
            else
            {
                rt.anchorMin = new Vector2(0.5f, 0.5f);
                rt.anchorMax = new Vector2(0.5f, 0.5f);
                rt.pivot = new Vector2(0.5f, 0.5f);
            }
            rt.localScale = Vector3.one;
            rt.anchoredPosition = Vector2.zero;
            rt.sizeDelta = new Vector2(100f, 100f);

            var img = go.GetComponent<Image>();
            img.sprite = sprite;
            img.preserveAspect = true;
            img.raycastTarget = false;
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
            _fade = Mathf.Min(1f, _fade + dt * 1.6f);

            // 缓查找，避免每帧 FindObjectOfType
            _searchCd -= dt;
            if (_searchCd <= 0f)
            {
                _searchCd = 0.5f;
                if (_gameplay == null) _gameplay = FindObjectOfType<GameplayManager>();
                if (_puppet == null) _puppet = FindObjectOfType<PuppetController>();
            }

            // 真正的「开始玩」= 关卡进行中且玩家已经操作过角色。
            // 关卡刚载入（还没点屏幕）保持正中大徽记，点下去之后才收到顶部。
            if (_gameplay != null && _gameplay.State == GameplayManager.GameState.InProgress)
            {
                if (!_started && _puppet != null && _puppet.FirstInputHappened)
                {
                    _started = true;
                }
                else if (_started && _puppet != null && !_puppet.FirstInputHappened)
                {
                    _started = false;   // 新一关开局：重新展开回正中
                }
            }

            _shrink = Mathf.MoveTowards(_shrink, _started ? 1f : 0f, dt / AnimDuration);
            _bob += dt;

            // 打开商店 / 侧边栏 / 设置等界面时，别让 logo 压在面板上
            _uiCheckCd -= dt;
            if (_uiCheckCd <= 0f)
            {
                _uiCheckCd = 0.12f;
                _blocker = FindBlocker();
            }
            _hide = Mathf.MoveTowards(_hide, _blocker != null ? 1f : 0f, dt * 6f);

            Apply();
        }

        /// <summary>
        /// 屏幕中心被某个"大面积不透明的 UI 图"盖住时，返回它的名字。
        /// 面板都是「全屏压暗底 + 内容」，所以只要中心附近有一大块半透明以上的图就算被挡住；
        /// HUD 上的按钮、计数框都很小，不会误判。
        /// </summary>
        private string FindBlocker()
        {
            var es = EventSystem.current;
            if (es == null) return null;
            if (_ped == null) _ped = new PointerEventData(es);

            float sw = Screen.width;
            float sh = Screen.height;
            _pts[0] = new Vector2(sw * 0.5f, sh * 0.5f);
            _pts[1] = new Vector2(sw * 0.5f, sh * 0.62f);
            _pts[2] = new Vector2(sw * 0.5f, sh * 0.38f);
            _pts[3] = new Vector2(sw * 0.30f, sh * 0.50f);
            _pts[4] = new Vector2(sw * 0.70f, sh * 0.50f);

            int covered = 0;
            string name = null;
            for (int i = 0; i < _pts.Length; i++)
            {
                _ped.position = _pts[i];
                Hits.Clear();
                es.RaycastAll(_ped, Hits);
                for (int h = 0; h < Hits.Count; h++)
                {
                    var g = Hits[h].gameObject.GetComponent<Graphic>();
                    if (g == null || !g.raycastTarget) continue;
                    if (g.color.a < 0.5f) continue;
                    if (!AncestorAlphaOk(g.transform)) continue;
                    if (!IsBigGraphic(g)) continue;

                    covered++;
                    if (name == null) name = Hits[h].gameObject.name;
                    break;
                }
            }

            if (covered < 3) return null;

            if (name != _lastBlockerLogged)
            {
                _lastBlockerLogged = name;
                Debug.Log("[Logo] 被界面遮挡，暂时隐藏：" + name);
            }
            return name;
        }

        private static bool AncestorAlphaOk(Transform t)
        {
            while (t != null)
            {
                var cg = t.GetComponent<CanvasGroup>();
                if (cg != null && cg.alpha < 0.5f) return false;
                t = t.parent;
            }
            return true;
        }

        private static bool IsBigGraphic(Graphic g)
        {
            var canvas = g.canvas;
            if (canvas == null) return false;
            var rootRt = canvas.rootCanvas.transform as RectTransform;
            if (rootRt == null) return false;

            Vector2 rs = rootRt.rect.size;
            if (rs.x < 2f || rs.y < 2f) return false;

            Vector2 es = g.rectTransform.rect.size;
            float ratio = (Mathf.Abs(es.x) / rs.x) * (Mathf.Abs(es.y) / rs.y);
            return ratio >= 0.22f;
        }

        private void Apply()
        {
            float sw = Screen.width;
            float sh = Screen.height;

            float bigW = Mathf.Clamp(sw * BigWidthFrac, BigWidthMin, BigWidthMax);
            float barW = Mathf.Clamp(sw * BarWidthFrac, BarWidthMin, BarWidthMax);
            float barH = barW / BarAspect;
            float topPad = Mathf.Clamp(sh * BarTopPadFrac, 6f, 48f);

            float e = Mathf.SmoothStep(0f, 1f, _shrink);
            float vis = 1f - _hide;   // 有面板打开时整体淡出，不挡内容

            // 大徽记目标点：正中 (0,0) → 顶部标牌中心 (0, sh/2 - topPad - barH/2)
            float targetY = sh * 0.5f - topPad - barH * 0.5f;

            if (_bigRt != null)
            {
                // 尺寸：大 → 收到跟标牌同宽
                float w = Mathf.Lerp(bigW, barW * 0.9f, e);
                _bigRt.sizeDelta = new Vector2(w, w);

                float bob = Mathf.Sin(_bob * 1.1f) * Mathf.Lerp(sh * 0.006f, 0f, e);
                _bigRt.anchoredPosition = new Vector2(0f, Mathf.Lerp(0f, targetY, e) + bob);

                // 呼吸感（收缩时停掉，避免和位移打架）
                float s = 1f + Mathf.Sin(_bob * 0.85f) * Mathf.Lerp(0.006f, 0f, e);
                _bigRt.localScale = new Vector3(s, s, 1f);

                if (_bigCg != null)
                    _bigCg.alpha = _fade * AlphaBig * Mathf.Clamp01(1f - e * 1.35f) * vis;
            }

            if (_barRt != null)
            {
                float be = Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(0.45f, 1f, e));
                float pop = Mathf.Lerp(0.92f, 1f, be);
                _barRt.sizeDelta = new Vector2(barW * pop, barH * pop);
                _barRt.anchoredPosition = new Vector2(0f, -topPad);
                if (_barCg != null)
                    _barCg.alpha = _fade * AlphaBar * be * vis;
            }

            if (!_logged && _fade >= 1f)
            {
                _logged = true;
                Debug.Log("[Logo] 已显示 屏=" + (int)sw + "x" + (int)sh
                          + " 大徽记宽=" + (int)bigW
                          + " 标牌宽=" + (int)barW
                          + " canvasSortingOrder=50");
            }
        }
    }
}
