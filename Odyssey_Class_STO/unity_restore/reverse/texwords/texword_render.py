#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
texword_render.py - 用官方字形图集 + .font 度量复现 TexWord 渲染管线
验证方法: 复刻官方缓存 NCC-1701-F 并做像素 IoU 对比
"""
import re
import sys
from PIL import Image

ATLAS = 'font_atlas_feb_hd.png'
FONT = 'extracted_defs/fonts/FEB_____HD.font'


def load_font(path):
    d = open(path, 'rb').read().decode('latin1')
    glyphs = {}
    for m in re.finditer(
            r'Glyph\s+Codepoint (\d+)\s+Texpos\s+(\d+),\s*(\d+)\s+'
            r'Size\s+(\d+),\s*(\d+)\s+Xadvance (\d+)', d):
        cp, tx, ty, w, h, xa = map(int, m.groups())
        glyphs[cp] = (tx, ty, w, h, xa)
    fs = int(re.search(r'^Fontsize (\d+)', d, re.M).group(1))
    sp = int(re.search(r'^Spread (\d+)', d, re.M).group(1))
    return glyphs, fs, sp


def layout(text, glyphs):
    """按 Xadvance 排版, 返回 (总宽, 列表[(glyph, x)])"""
    x = 0
    items = []
    for ch in text:
        cp = ord(ch)
        g = glyphs.get(cp)
        if g is None:
            g = glyphs.get(32)  # 缺字用空格
        items.append((g, x))
        x += g[4]
    return x, items


def render(text, layer_w, layer_h, out_size=(1024, 1024), pos=(2, 433),
           fg=(10, 10, 10), shadow=(116, 116, 116), shadow_mag=2,
           threshold=128):
    atlas = Image.open(ATLAS)
    glyphs, fontsize, spread = load_font(FONT)
    raw_w, items = layout(text, glyphs)
    raw_h = max(g[3] for g, _ in items)
    # 原始排版画布
    raw = Image.new('L', (raw_w, raw_h), 0)
    for g, x in items:
        tx, ty, w, h, xa = g
        raw.paste(atlas.crop((tx, ty, tx + w, ty + h)), (x, 0))
    # Auto size: 水平撑满 layer_w, 若高度超 layer_h 则按高度缩
    scale = layer_w / raw_w
    if raw_h * scale > layer_h:
        scale = layer_h / raw_h
    new_w, new_h = round(raw_w * scale), round(raw_h * scale)
    big = raw.resize((new_w, new_h), Image.BILINEAR)
    # SDF 阈值化 -> 硬边 alpha
    alpha = big.point(lambda v: 255 if v > threshold else 0)
    # 合成到 1024x1024: 层内垂直居中于 (pos.y, pos.y+layer_h)
    canvas_a = Image.new('L', out_size, 0)
    ox = pos[0] + (layer_w - new_w) // 2
    oy = pos[1] + (layer_h - new_h) // 2
    canvas_a.paste(alpha, (ox, oy))
    # DropShadow: alpha 偏移 mag, 用 max(spread) 方式
    sh = Image.new('L', out_size, 0)
    sh.paste(canvas_a, (shadow_mag, shadow_mag))
    sh = Image.eval(sh, lambda v: v)  # copy
    from PIL import ImageChops
    shadow_a = ImageChops.lighter(
        ImageChops.subtract(sh, canvas_a), Image.new('L', out_size, 0))
    # 最终 RGBA: 阴影层在下, 文字层在上
    out = Image.new('RGBA', out_size, (0, 0, 0, 0))
    sh_img = Image.new('RGBA', out_size, shadow + (255,))
    out.paste(sh_img, (0, 0), shadow_a)
    fg_img = Image.new('RGBA', out_size, fg + (255,))
    out.paste(fg_img, (0, 0), canvas_a)
    return out, canvas_a


def iou(a_path, b_img):
    a = Image.open(a_path).convert('RGBA')
    b = b_img
    import numpy as np
    aa = np.array(a)[:, :, 3] > 128
    bb = np.array(b)[:, :, 3] > 128
    inter = (aa & bb).sum()
    union = (aa | bb).sum()
    return inter / union, inter, union


if __name__ == '__main__':
    img, alpha = render('NCC-1701-F', 1023, 140)
    img.save('render_1701f_first.png')
    score, inter, union = iou(
        'png_alpha/Ship_Fed_Idtextwordsb__english_Ncc-1701-f.png', img)
    print(f'IoU vs 官方: {score:.4f} (inter={inter}, union={union})')
