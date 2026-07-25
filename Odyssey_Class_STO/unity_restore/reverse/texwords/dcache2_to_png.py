#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
dcache2_to_png.py - STO texWords.hogg .Dcache2 -> DDS/PNG 转换器
基于二进制证据的格式解析:
  [0x00] u32 files1_blk_end (=字符串区结束偏移, 下称 BLK)
  [0x04] u16 len=6 + "Files1"
  [0x0C] u32 strings_area_size
  [0x10] u32 num_strings (观测=3)
  字符串记录 x N: u16 len + bytes + pad到4字节 + u32 timestamp/hash
    str0 = Bin/Texwords.Bin
    str1 = 字体路径 (如 Fonts/Fonts/Feb_____Hd.Font)
    str2 = 材质路径 (Texts/English/Texture_Library/Dynamic/<Family>.Ms)
  [BLK] 纹理头块 44 字节:
    u32 =40, u32 =36, u32 mip0_size, u32 mips_tail_size,
    u32 fmt (5=DXT1, 7=DXT5), u32 w, u32 h, u32 w2, u32 h2,
    u32 unk0 (=0), u32 unk1 (=1)
  [BLK+44] mip0 数据 (mip0_size 字节) + mip1..mipN (mips_tail_size 字节)
"""
import os
import struct
import sys
from io import BytesIO

from PIL import Image


def parse_dcache2(path):
    with open(path, 'rb') as f:
        d = f.read()
    blk = struct.unpack_from('<I', d, 0)[0]
    n = struct.unpack_from('<I', d, 0x10)[0]
    pos = 0x14
    strs = []
    for _ in range(n):
        ln = struct.unpack_from('<H', d, pos)[0]
        pos += 2
        strs.append(d[pos:pos + ln].decode('ascii', 'replace'))
        pos += ln
        pos = (pos + 3) & ~3
        pos += 4  # timestamp/hash
    f1, f2, mip0_size, tail_size, fmt = struct.unpack_from('<IIIII', d, blk)
    w, h, w2, h2, unk0, unk1 = struct.unpack_from('<IIIIII', d, blk + 20)
    assert f1 == 40 and f2 == 36, f'bad tex hdr {f1}/{f2}'
    pix_ofs = blk + 44
    assert pix_ofs + mip0_size + tail_size == len(d), \
        f'size mismatch: {pix_ofs}+{mip0_size}+{tail_size} != {len(d)}'
    return {
        'strings': strs, 'fmt': fmt, 'w': w, 'h': h, 'w2': w2, 'h2': h2,
        'unk0': unk0, 'unk1': unk1, 'mip0_size': mip0_size,
        'tail_size': tail_size, 'pix_ofs': pix_ofs, 'data': d,
    }


def mip_sizes(w, h, fmt):
    """fmt5=DXT1(8B/块) fmt7=DXT5(16B/块); 返回各层大小列表直到1x1"""
    bsz = 8 if fmt == 5 else 16
    out = []
    cw, ch = w, h
    while True:
        out.append(max(1, (cw + 3) // 4) * max(1, (ch + 3) // 4) * bsz)
        if cw == 1 and ch == 1:
            break
        cw = max(1, cw // 2)
        ch = max(1, ch // 2)
    return out


def make_dds(w, h, fmt, mips):
    fourcc = b'DXT1' if fmt == 5 else b'DXT5'
    flags = 0x1 | 0x2 | 0x4 | 0x1000 | 0x20000 | 0x80000
    hdr = b'DDS '
    hdr += struct.pack('<I', 124)
    hdr += struct.pack('<I', flags)
    hdr += struct.pack('<I', h)
    hdr += struct.pack('<I', w)
    hdr += struct.pack('<I', len(mips[0]))
    hdr += struct.pack('<I', 0)
    hdr += struct.pack('<I', len(mips))
    hdr += b'\0' * 44
    hdr += struct.pack('<I', 32)
    hdr += struct.pack('<I', 0x4)
    hdr += fourcc
    hdr += b'\0' * 20
    hdr += struct.pack('<I', 0x1000 | 0x400000 | 0x8)
    hdr += struct.pack('<IIII', 0, 0, 0, 0)
    return hdr + b''.join(mips)


def convert(path, out_dds_dir, out_png_dir):
    info = parse_dcache2(path)
    sizes = mip_sizes(info['w'], info['h'], info['fmt'])
    assert sizes[0] == info['mip0_size'], \
        f"mip0 {sizes[0]} != {info['mip0_size']}"
    assert sum(sizes) == info['mip0_size'] + info['tail_size'], \
        f"total {sum(sizes)} != {info['mip0_size'] + info['tail_size']}"
    mips = []
    ofs = info['pix_ofs']
    for sz in sizes:
        mips.append(info['data'][ofs:ofs + sz])
        ofs += sz
    dds = make_dds(info['w'], info['h'], info['fmt'], mips)
    base = os.path.basename(path).replace('#', '__').replace('.Dcache2', '')
    dds_path = os.path.join(out_dds_dir, base + '.dds')
    with open(dds_path, 'wb') as f:
        f.write(dds)
    img = Image.open(BytesIO(dds))
    img.load()
    png_path = os.path.join(out_png_dir, base + '.png')
    img.convert('RGBA').save(png_path)
    return info, dds_path, png_path, len(sizes)


def main():
    in_dir = sys.argv[1]
    out_dds_dir = sys.argv[2]
    out_png_dir = sys.argv[3]
    os.makedirs(out_dds_dir, exist_ok=True)
    os.makedirs(out_png_dir, exist_ok=True)
    for fn in sorted(os.listdir(in_dir)):
        if not fn.endswith('.Dcache2'):
            continue
        info, dp, pp, nmip = convert(os.path.join(in_dir, fn),
                                     out_dds_dir, out_png_dir)
        fmtname = 'DXT1' if info['fmt'] == 5 else 'DXT5'
        font = info['strings'][1] if len(info['strings']) > 1 else '?'
        print(f"OK {fn[:52]:<54} {info['w']}x{info['h']} {fmtname} "
              f"mips={nmip} font={font}")


if __name__ == '__main__':
    main()
