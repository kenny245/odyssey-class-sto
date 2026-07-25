#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""param_scan.py - 扫描 scale_x/scale_y/y偏移/阈值 最大化与官方缓存的 IoU"""
import re
import numpy as np
from PIL import Image

ATLAS = 'font_atlas_feb_hd.png'
FONT = 'extracted_defs/fonts/FEB_____HD.font'
OFFICIAL = 'png_alpha/Ship_Fed_Idtextwordsb__english_Ncc-1701-f.png'


def load_font(path):
    d = open(path, 'rb').read().decode('latin1')
    glyphs = {}
    for m in re.finditer(
            r'Glyph\s+Codepoint (\d+)\s+Texpos\s+(\d+),\s*(\d+)\s+'
            r'Size\s+(\d+),\s*(\d+)\s+Xadvance (\d+)', d):
        cp, tx, ty, w, h, xa = map(int, m.groups())
        glyphs[cp] = (tx, ty, w, h, xa)
    return glyphs


atlas = Image.open(ATLAS)
glyphs = load_font(FONT)
off = np.array(Image.open(OFFICIAL).convert('RGBA'))[:, :, 3] > 128

text = 'NCC-1701-F'
items = []
x = 0
for ch in text:
    g = glyphs[ord(ch)]
    items.append((g, x))
    x += g[4]
raw_w, raw_h = x, 68
raw = Image.new('L', (raw_w, raw_h), 0)
for g, gx in items:
    tx, ty, w, h, xa = g
    raw.paste(atlas.crop((tx, ty, tx + w, ty + h)), (gx, 0))
raw_np = np.array(raw)

best = (0, None)
for sx10 in range(186, 216, 2):          # scale_x 1.86..2.16
    for sy10 in range(186, 246, 2):      # scale_y 1.86..2.46
        nw, nh = round(raw_w * sx10 / 100), round(raw_h * sy10 / 100)
        big = np.array(raw.resize((nw, nh), Image.BILINEAR)) > 128
        for y0 in range(440, 462, 2):    # 顶边位置
            canvas = np.zeros((1024, 1024), bool)
            x0 = (1024 - nw) // 2
            if y0 + nh > 1024:
                continue
            cx0, cx1 = max(0, x0), min(1024, x0 + nw)
            sx0, sx1 = cx0 - x0, cx0 - x0 + (cx1 - cx0)
            if cx1 <= cx0:
                continue
            canvas[y0:y0 + nh, cx0:cx1] = big[:, sx0:sx1]
            # 阴影 +2,+2
            sh = np.zeros_like(canvas)
            sh[2:, 2:] = canvas[:-2, :-2]
            full = canvas | sh
            inter = (full & off).sum()
            union = (full | off).sum()
            score = inter / union
            if score > best[0]:
                best = (score, (sx10 / 100, sy10 / 100, y0, x0))
print('best IoU:', best[0], 'params scale_x/scale_y/y0/x0 =', best[1])
