# -*- coding: utf-8 -*-
"""补充验证：顶点6位小数比对、UV/颜色统计、NXS物理网格头解析。"""
import struct
import zlib

MSET = r"D:\zhuo mian chong wu\Odyssey_Class_STO\raw\models\Ships_Fed_Odyssey_Class_01.mset"
OBJ = r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore\reverse\mset\extracted\_Ships_Fed_Odyssey_Class_01_Complete.obj"

buf = open(MSET, "rb").read()

# LOD0 流#1 顶点: abs = 286 + 20905, cs=163243, raw us=-299640
raw = buf[286 + 20905: 286 + 20905 + 163243]
vd = zlib.decompress(raw)
assert len(vd) == 299640
obj_v = []
with open(OBJ) as f:
    for line in f:
        if line.startswith("v "):
            obj_v.append(line.split()[1:4])
n = len(obj_v)
mismatch = 0
for i in range(n):
    fx, fy, fz = struct.unpack_from("<fff", vd, 12 * i)
    for c, s in enumerate((fx, fy, fz)):
        if abs(float(obj_v[i][c]) - s) > 1e-6:  # OBJ 6 位小数 ⇒ 容差 1e-6
            mismatch += 1
            if mismatch <= 5:
                print("顶点%d 分量%d: obj=%s mset=%.9f" % (i, c, obj_v[i][c], s))
print("顶点比对: %d/%d, 容差1e-6 内不一致分量数=%d %s" % (n, n, mismatch, "→ 一致" if mismatch == 0 else ""))

# 面流(delta) 已在主脚本验证全等；此处验证 UV0/UV1/颜色
def delta(src, stride, count):
    target = bytearray(count * stride * 4)
    x = (2 * count * stride + 7) // 8
    fscale = float(1 << src[x]); x += 1
    inv = 1.0 / fscale if fscale else 0.0
    prv = [0.0] * 4
    cbit = 0; y = 0
    for _ in range(count):
        for j in range(stride):
            ct = (src[cbit >> 3] >> (cbit & 7)) & 3; cbit += 2
            if ct == 1: di = src[x] - 0x7F; x += 1
            elif ct == 2: di = (src[x] | (src[x + 1] << 8)) - 0x7FFF; x += 2
            elif ct == 3: di = struct.unpack_from("<i", src, x)[0]; x += 4
            else: di = 0
            df = di * inv if ct != 3 else struct.unpack("<f", struct.pack("<i", di))[0]
            prv[j] += df
            struct.pack_into("<f", target, y * 4, prv[j]); y += 1
    return bytes(target)

VC = 24970
# UV0: abs=286+325913 cs=48289 us=85136 enc
d = zlib.decompress(buf[286 + 325913: 286 + 325913 + 48289]); uv0 = delta(d, 2, VC)
us_ = [struct.unpack_from("<ff", uv0, 8 * i) for i in range(VC)]
umin = min(p[0] for p in us_); umax = max(p[0] for p in us_)
vmin = min(p[1] for p in us_); vmax = max(p[1] for p in us_)
print("UV0 范围: U=[%.4f, %.4f] V=[%.4f, %.4f]" % (umin, umax, vmin, vmax))
# UV1: abs=286+374202 cs=39 us=12488 enc
d = zlib.decompress(buf[286 + 374202: 286 + 374202 + 39]); uv1 = delta(d, 2, VC)
flat = all(struct.unpack_from("<ff", uv1, 8 * i) == (0.0, 0.0) for i in range(VC))
print("UV1(第二套UV): 全零=%s" % flat)
# 颜色: abs=286+374241 cs=2004 raw 99880
cd = zlib.decompress(buf[286 + 374241: 286 + 374241 + 2004])
assert len(cd) == 99880
uniq = set()
for i in range(0, len(cd), 4):
    uniq.add(cd[i:i + 4])
print("顶点颜色: 唯一值数量=%d, 前5种=%s" % (len(uniq), [u.hex() for u in list(uniq)[:5]]))

# NXS 物理网格头
tail = open(r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore\reverse\mset\tail_decompressed.bin", "rb").read()
print("\nNXS 头: magic=%s ver=0x%02X chunk=%s" % (tail[:3], tail[3], tail[4:8]))
v = struct.unpack_from("<IIII", tail, 8)
print("随后4xI32LE: %s" % (v,))
# 猜测: [15, 0, 2, ?] 之后 vertexCount / triangleCount
vc, tc = struct.unpack_from("<II", tail, 24)
print("@24: vertexCount=%d triangleCount=%d" % (vc, tc))
fx, fy, fz = struct.unpack_from("<fff", tail, 32)
print("首顶点=(%.6f, %.6f, %.6f)  (OBJ 首顶点 = -173.345500, 148.829900, 1018.858000)" % (fx, fy, fz))
# 尾部结构: 顶点数组后应有索引
print("NXS 总长=%d, 若 verts(14439*12) + tris(21978*12): %d" % (len(tail), 32 + vc * 12 + tc * 12))
