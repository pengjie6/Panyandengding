# -*- coding: utf-8 -*-
"""诊断重绘后的图片问题：alpha 异常 / 功能性贴图被误改 / 带文字按钮。"""
import os, json
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
d = json.load(open(os.path.join(ROOT, '_uitools', 'redesign_report.json'), encoding='utf-8'))
changed = [p for p, k in d['changed']]

# 功能性关键词：这些图通常是渐变/遮罩/阴影/软边，不该用纯色渐变重绘
FUNC_KEYS = ['fade', 'gradient', 'shadow', 'inner', 'stretch', 'soft', 'radial',
             'glow', 'shine', 'outline', 'hollow', 'solid', 'mask', 'vignette',
             'circle', 'square', 'shape', 'flat', '1x1', 'dot', 'handle', 'axis']

print('%-4s %-7s %-11s %-9s %s' % ('IDX', 'MODE', 'ALPHA', 'TRANSP', 'PATH'))
issues = []
for i, rel in enumerate(changed):
    cur = os.path.join(ROOT, rel)
    bak = os.path.join(ROOT, '_bak_ui_20261205', rel)
    try:
        im = Image.open(cur).convert('RGBA')
        bim = Image.open(bak).convert('RGBA')
    except Exception as e:
        print('ERR', rel, e); continue
    a = im.getchannel('A')
    ba = bim.getchannel('A')
    amin, amax = a.getextrema()
    hist = a.histogram()
    trans = hist[0] / float(im.width * im.height) * 100
    btrans = ba.histogram()[0] / float(bim.width * bim.height) * 100
    name = os.path.basename(rel).lower()
    isfunc = any(k in name for k in FUNC_KEYS)
    # 异常判定
    flag = ''
    if amin == amax == 255 and btrans > 5:
        flag = 'ALPHA_LOST'      # 原本有透明，现在全不透明
    elif trans > 99:
        flag = 'ALL_TRANSPARENT' # 几乎全透明
    elif isfunc and im.width >= 32:
        flag = 'FUNC_MASK'       # 功能性贴图被重绘
    if flag:
        issues.append((rel, flag, trans, btrans))
    print('%-4d %-7s %3d-%3d %5.1f%%->%5.1f%% %s %s' %
          (i, 'RGBA', amin, amax, btrans, trans, flag or '', rel))

print('\n===== 疑似问题汇总 (%d) =====' % len(issues))
for rel, flag, tr, btr in issues:
    print('[%s] 透明%.1f%%->%.1f%% %s' % (flag, btr, tr, rel))
json.dump([{'path': r, 'flag': f, 'trans': t, 'btrans': bt} for r, f, t, bt in issues],
          open(os.path.join(ROOT, '_uitools', 'diagnose_issues.json'), 'w', encoding='utf-8'),
          ensure_ascii=False, indent=2)
