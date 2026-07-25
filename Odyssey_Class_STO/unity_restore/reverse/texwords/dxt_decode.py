#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
dxt_decode.py - 纯 Python DXT1/DXT5 解码器 (用于验证 Dcache2 真实 alpha)
DXT1: c0<=c1 时 index3 = 透明 (1-bit alpha)
DXT5: 独立 alpha 块 (a0,a1 + 16x3bit 索引), 颜色块同 DXT1 4 色模式
"""
import struct
import sys
from PIL import Image


def rgb565(v):
    r = (v >> 11) & 31
    g = (v >> 5) & 63
    b = v & 31
    return ((r << 3) | (r >> 2), (g << 2) | (g >> 4), (b << 3) | (b >> 2))


def decode_dxt1(data, w, h):
    px = bytearray(w * h * 4)
    for by in range(0, h, 4):
        for bx in range(0, w, 4):
            ofs = (by // 4) * (w // 4) * 8 + (bx // 4) * 8
            c0, c1, idx = struct.unpack_from('<HHI', data, ofs)
            r0, g0, b0 = rgb565(c0)
            r1, g1, b1 = rgb565(c1)
            if c0 > c1:
                pal = [(r0, g0, b0, 255), (r1, g1, b1, 255),
                       ((2 * r0 + r1) // 3, (2 * g0 + g1) // 3,
                        (2 * b0 + b1) // 3, 255),
                       ((r0 + 2 * r1) // 3, (g0 + 2 * g1) // 3,
                        (b0 + 2 * b1) // 3, 255)]
            else:
                pal = [(r0, g0, b0, 255), (r1, g1, b1, 255),
                       ((r0 + r1) // 2, (g0 + g1) // 2, (b0 + b1) // 2, 255),
                       (0, 0, 0, 0)]
            for i in range(16):
                p = pal[(idx >> (2 * i)) & 3]
                x, y = bx + i % 4, by + i // 4
                if x < w and y < h:
                    o = (y * w + x) * 4
                    px[o:o + 4] = bytes(p)
    return bytes(px)


def decode_dxt5(data, w, h):
    px = bytearray(w * h * 4)
    for by in range(0, h, 4):
        for bx in range(0, w, 4):
            ofs = (by // 4) * (w // 4) * 16 + (bx // 4) * 16
            a0, a1 = data[ofs], data[ofs + 1]
            abits = int.from_bytes(data[ofs + 2:ofs + 8], 'little')
            c0, c1, idx = struct.unpack_from('<HHI', data, ofs + 8)
            if a0 > a1:
                atab = [a0, a1] + [
                    ((7 - i) * a0 + i * a1) // 7 for i in range(1, 7)]
            else:
                atab = [a0, a1] + [
                    ((5 - i) * a0 + i * a1) // 5 for i in range(1, 5)] + [0, 255]
            r0, g0, b0 = rgb565(c0)
            r1, g1, b1 = rgb565(c1)
            pal = [(r0, g0, b0), (r1, g1, b1),
                   ((2 * r0 + r1) // 3, (2 * g0 + g1) // 3, (2 * b0 + b1) // 3),
                   ((r0 + 2 * r1) // 3, (g0 + 2 * g1) // 3, (b0 + 2 * b1) // 3)]
            for i in range(16):
                a = atab[(abits >> (3 * i)) & 7]
                r, g, b = pal[(idx >> (2 * i)) & 3]
                x, y = bx + i % 4, by + i // 4
                if x < w and y < h:
                    o = (y * w + x) * 4
                    px[o:o + 4] = bytes((r, g, b, a))
    return bytes(px)


def main():
    import dcache2_to_png as dc
    in_dir, out_dir = sys.argv[1], sys.argv[2]
    import os
    os.makedirs(out_dir, exist_ok=True)
    for fn in sorted(os.listdir(in_dir)):
        if not fn.endswith('.Dcache2'):
            continue
        info = dc.parse_dcache2(os.path.join(in_dir, fn))
        d = info['data']
        mip0 = d[info['pix_ofs']:info['pix_ofs'] + info['mip0_size']]
        w, h = info['w'], info['h']
        if info['fmt'] == 5:
            px = decode_dxt1(mip0, w, h)
        else:
            px = decode_dxt5(mip0, w, h)
        img = Image.frombytes('RGBA', (w, h), px)
        base = fn.replace('#', '__').replace('.Dcache2', '')
        img.save(os.path.join(out_dir, base + '.png'))
        # 统计
        n = w * h
        n_trans = sum(1 for i in range(3, len(px), 4) if px[i] == 0)
        n_solid = sum(1 for i in range(3, len(px), 4) if px[i] == 255)
        n_mid = n - n_trans - n_solid
        # 不透明像素颜色直方图 (量化到 16 级)
        from collections import Counter
        cc = Counter()
        for i in range(0, len(px), 4):
            if px[i + 3] > 128:
                cc[(px[i] // 16 * 16, px[i + 1] // 16 * 16,
                    px[i + 2] // 16 * 16)] += 1
        top = cc.most_common(3)
        # 不透明像素 bbox
        xs, ys = [], []
        for y in range(h):
            for x in range(w):
                if px[(y * w + x) * 4 + 3] > 128:
                    xs.append(x)
                    ys.append(y)
        bbox = (min(xs), min(ys), max(xs), max(ys)) if xs else None
        print(f"{fn[:50]:<52} transp={n_trans * 100 // n:>3}% solid={n_solid * 100 // n:>3}% mid={n_mid * 100 // n:>3}% bbox={bbox} top={top}")


if __name__ == '__main__':
    main()
