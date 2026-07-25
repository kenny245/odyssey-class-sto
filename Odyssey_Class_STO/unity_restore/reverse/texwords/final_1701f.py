#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
final_1701f.py - 正式 NCC-1701-F 样本生产 + DXT1 编码 + Dcache2 重打包闭环验证
规则(二进制证据反推): Auto Size scale=min(层宽/文字宽, 层高/68), 层内居中,
SDF 阈值 128 硬边, DropShadow (+2,+2) 色 116,116,116, 文字色 10,10,10
"""
import re
import struct
import numpy as np
from PIL import Image

import dcache2_to_png as dc

ATLAS = 'font_atlas_feb_hd.png'
FONT = 'extracted_defs/fonts/FEB_____HD.font'
# Idtextwordsb 家族参数 (来自 Ship_Fed_Idtextwordsb.Texword 官方定义)
LAYER_W, LAYER_H, POS_X, POS_Y = 1023, 140, 2, 433
FG = (10, 10, 10)
SHADOW = (116, 116, 116)
TEMPLATE = 'extracted/Ship_Fed_Idtextwordsb#english_Ncc-1701-f.Dcache2'


def load_glyphs():
    d = open(FONT, 'rb').read().decode('latin1')
    glyphs = {}
    for m in re.finditer(
            r'Glyph\s+Codepoint (\d+)\s+Texpos\s+(\d+),\s*(\d+)\s+'
            r'Size\s+(\d+),\s*(\d+)\s+Xadvance (\d+)', d):
        cp, tx, ty, w, h, xa = map(int, m.groups())
        glyphs[cp] = (tx, ty, w, h, xa)
    return glyphs


def render_rgba(text):
    atlas = Image.open(ATLAS)
    glyphs = load_glyphs()
    items = []
    x = 0
    for ch in text:
        g = glyphs[ord(ch)]
        items.append((g, x))
        x += g[4]
    raw = Image.new('L', (x, 68), 0)
    for g, gx in items:
        tx, ty, w, h, xa = g
        raw.paste(atlas.crop((tx, ty, tx + w, ty + h)), (gx, 0))
    scale = min(LAYER_W / x, LAYER_H / 68)
    nw, nh = round(x * scale), round(68 * scale)
    big = np.array(raw.resize((nw, nh), Image.BILINEAR)) > 128
    canvas = np.zeros((1024, 1024), bool)
    x0 = POS_X + (LAYER_W - nw) // 2
    # 垂直规则(实证): 墨区中心 = 层中心 - 7.5px; 位图盒内墨区 y 15..53, 中心 34
    ink_c = 34 * scale
    y0 = round(POS_Y + LAYER_H / 2 - 7.5 - ink_c)
    cx0, cx1 = max(0, x0), min(1024, x0 + nw)
    canvas[y0:y0 + nh, cx0:cx1] = big[:, cx0 - x0:cx0 - x0 + cx1 - cx0]
    sh = np.zeros_like(canvas)
    sh[2:, 2:] = canvas[:-2, :-2]
    rgba = np.zeros((1024, 1024, 4), np.uint8)
    rgba[sh] = SHADOW + (255,)
    rgba[canvas] = FG + (255,)
    return rgba


def rgb565(r, g, b):
    r, g, b = int(r), int(g), int(b)
    return ((r * 31 + 127) // 255 << 11) | \
           ((g * 63 + 127) // 255 << 5) | ((b * 31 + 127) // 255)


def encode_dxt1(rgba):
    """DXT1 编码: 透明块用 c0<=c1 + idx3; 不透明块取块内两主色插值"""
    h, w = rgba.shape[:2]
    out = bytearray()
    for by in range(0, h, 4):
        for bx in range(0, w, 4):
            blk = rgba[by:by + 4, bx:bx + 4]
            alphas = blk[:, :, 3]
            n_t = (alphas == 0).sum()
            if n_t == 16:  # 全透明
                out += struct.pack('<HHI', 0, 0, 0xFFFFFFFF)
                continue
            opaque = blk[alphas > 0][:, :3].astype(np.int32)
            # 主色: 黑(文字)/灰(阴影) 两类 -> 端点直接取最暗/最亮
            lum = opaque.sum(axis=1)
            c_lo = opaque[lum.argmin()]
            c_hi = opaque[lum.argmax()]
            v_lo = rgb565(*c_lo)
            v_hi = rgb565(*c_hi)
            if n_t == 0:  # 全不透明: 4 色模式 c0>c1
                if v_lo == v_hi:
                    out += struct.pack('<HHI', v_lo, v_lo, 0)
                    continue
                c0, c1 = max(v_lo, v_hi), min(v_lo, v_hi)
                r0, g0, b0 = (c0 >> 11) & 31, (c0 >> 5) & 63, c0 & 31
                r1, g1, b1 = (c1 >> 11) & 31, (c1 >> 5) & 63, c1 & 31
                pal = [(r0, g0, b0), (r1, g1, b1),
                       ((2 * r0 + r1) // 3, (2 * g0 + g1) // 3, (2 * b0 + b1) // 3),
                       ((r0 + 2 * r1) // 3, (g0 + 2 * g1) // 3, (b0 + 2 * b1) // 3)]
                idx = 0
                for i in range(16):
                    px = blk[i // 4, i % 4]
                    p5 = rgb565(px[0], px[1], px[2])
                    pr, pg, pb = (p5 >> 11) & 31, (p5 >> 5) & 63, p5 & 31
                    dists = [(pr - p[0]) ** 2 + (pg - p[1]) ** 2 + (pb - p[2]) ** 2
                             for p in pal]
                    idx |= dists.index(min(dists)) << (2 * i)
                out += struct.pack('<HHI', c0, c1, idx)
            else:  # 含透明: 3 色+透明模式 c0<=c1
                c0, c1 = min(v_lo, v_hi), max(v_lo, v_hi)
                if c0 == c1:
                    c1 = c0 + 1 if c0 < 0xFFFF else c0 - 1
                    if c1 < c0:
                        c0, c1 = c1, c0
                r0, g0, b0 = (c0 >> 11) & 31, (c0 >> 5) & 63, c0 & 31
                r1, g1, b1 = (c1 >> 11) & 31, (c1 >> 5) & 63, c1 & 31
                pal = [(r0, g0, b0), (r1, g1, b1),
                       ((r0 + r1) // 2, (g0 + g1) // 2, (b0 + b1) // 2)]
                idx = 0
                for i in range(16):
                    px = blk[i // 4, i % 4]
                    if px[3] == 0:
                        idx |= 3 << (2 * i)
                        continue
                    p5 = rgb565(px[0], px[1], px[2])
                    pr, pg, pb = (p5 >> 11) & 31, (p5 >> 5) & 63, p5 & 31
                    dists = [(pr - p[0]) ** 2 + (pg - p[1]) ** 2 + (pb - p[2]) ** 2
                             for p in pal]
                    idx |= dists.index(min(dists)) << (2 * i)
                out += struct.pack('<HHI', c0, c1, idx)
    return bytes(out)


def downsample(rgba):
    h, w = rgba.shape[:2]
    small = rgba.reshape(h // 2, 2, w // 2, 2, 4).astype(np.float32).mean(axis=(1, 3))
    return small.astype(np.uint8)


def build_dcache2(template_path, rgba):
    info = dc.parse_dcache2(template_path)
    d = info['data']
    head = d[:info['pix_ofs']]  # 头部(含字符串与纹理头)直接复用
    # mip 链
    levels = [rgba]
    while levels[-1].shape[0] > 1:
        levels.append(downsample(levels[-1]))
    mips = b''.join(encode_dxt1(lv) for lv in levels)
    assert len(mips) == info['mip0_size'] + info['tail_size']
    return head + mips


if __name__ == '__main__':
    rgba = render_rgba('NCC-1701-F')
    Image.fromarray(rgba).save('sample_NCC-1701-F_final.png')
    print('已产 PNG 样本')
    blob = build_dcache2(TEMPLATE, rgba)
    with open('sample_NCC-1701-F_repacked.Dcache2', 'wb') as f:
        f.write(blob)
    print('已重打包 Dcache2:', len(blob), '字节')
    # 闭环验证: 用自己的解析器+解码器读回
    import dxt_decode
    info = dc.parse_dcache2('sample_NCC-1701-F_repacked.Dcache2')
    mip0 = blob[info['pix_ofs']:info['pix_ofs'] + info['mip0_size']]
    back = dxt_decode.decode_dxt1(mip0, 1024, 1024)
    Image.frombytes('RGBA', (1024, 1024), back).save('sample_NCC-1701-F_roundtrip.png')
    off = np.array(Image.open(
        'png_alpha/Ship_Fed_Idtextwordsb__english_Ncc-1701-f.png').convert('RGBA'))[:, :, 3] > 128
    mine = np.frombuffer(back, np.uint8).reshape(1024, 1024, 4)[:, :, 3] > 128
    i = (mine & off).sum()
    u = (mine | off).sum()
    print(f'往返解码 vs 官方缓存 IoU = {i / u:.4f}')
