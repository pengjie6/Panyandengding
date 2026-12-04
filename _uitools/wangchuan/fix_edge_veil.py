# -*- coding: utf-8 -*-
"""把「边缘被画布切断」的柔光收到 0，避免贴图四边出现一条硬直线。

适用：ui_reward_panel.png（1284x1070）
  * 主面板不透明实体在 x 26..1258 / y 26..1044；
  * 26px 的外圈本来是投影柔光，但被画布边界一刀切：
    上边 alpha 8..37、下边 101..72，收尾是**硬边**，
    在浅色背景上能看到一条笔直的截断线。
  * 处理：最外 26px 内把 alpha 线性压到 0（正好只作用于柔光区，不动实体）。
"""
import os
import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FILES = [
    os.path.join(ROOT, "Assets", "AdSDK", "Resources", "ui_reward_panel.png"),
]
FADE = 26


def fix(path):
    im = Image.open(path).convert("RGBA")
    arr = np.array(im).astype(np.float64)
    a = arr[..., 3]
    h, w = a.shape
    dx = np.minimum(np.arange(w), np.arange(w)[::-1])
    dy = np.minimum(np.arange(h), np.arange(h)[::-1])
    ramp = np.minimum(np.minimum(dx[None, :], dy[:, None]) / float(FADE), 1.0)
    arr[..., 3] = np.clip(a * ramp, 0, 255)
    arr[np.round(arr[..., 3]) == 0, 0:3] = 0
    out = Image.fromarray(arr.round().astype(np.uint8), "RGBA")
    out.save(path, "PNG", optimize=True)
    b = np.array(out)[..., 3]
    print(" fixed", os.path.basename(path),
          "四边 max:", int(b[0].max()), int(b[-1].max()), int(b[:, 0].max()), int(b[:, -1].max()),
          " size", os.path.getsize(path) // 1024, "KB")


if __name__ == "__main__":
    for f in FILES:
        fix(f)
