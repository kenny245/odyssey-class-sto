# -*- coding: utf-8 -*-
"""
MSET (Cryptic Model Set) 深度解析器 —— B1 任务
基于 MSET-Decompiler (JohnCena.MSet, C#) 源码 1:1 移植，
并额外解析该工具忽略的：tex_idx 材质分组表、材质名表、文件尾块、尾部 zlib 数据块。
只读操作，不修改原 mset 文件。
"""
import json
import struct
import sys
import zlib
from collections import OrderedDict

MSET_PATH = r"D:\zhuo mian chong wu\Odyssey_Class_STO\raw\models\Ships_Fed_Odyssey_Class_01.mset"
OUT_DIR = r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore\reverse\mset"
OBJ_LOD0 = r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore\reverse\mset\extracted\_Ships_Fed_Odyssey_Class_01_Complete.obj"

STREAM_NAMES = {
    0: "faces(i32x3)", 1: "vertices(f32x3)", 2: "normals(f32x3)",
    3: "binormals(f32x3)", 4: "tangents(f32x3)", 5: "uv0(f32x2)",
    6: "uv1(f32x2)", 7: "colors(u8x4+extra)", 8: "weights(?)",
    9: "mat_indices(?)", 10: "vertices2(f32x3)", 11: "normals2(f32x3)",
}


def be_i16(b, o): return struct.unpack_from(">h", b, o)[0]
def be_i32(b, o): return struct.unpack_from(">i", b, o)[0]
def be_f32(b, o): return struct.unpack_from(">f", b, o)[0]
def le_i16(b, o): return struct.unpack_from("<h", b, o)[0]
def le_i32(b, o): return struct.unpack_from("<i", b, o)[0]


def delta_decompress(src, is_float, stride, count):
    """1:1 移植 DataOperations.DeltaDecompress (I32S 或 F32)"""
    dsize = 4
    tsize = count * stride * dsize
    target = bytearray(tsize)
    x = (2 * count * stride + 7) // 8
    y = 0
    prv_i = [0, 0, 0, 0]
    prv_f = [0.0, 0.0, 0.0, 0.0]
    fscale = float(1 << src[x]); x += 1
    fscaleinv = (1.0 / fscale) if fscale != 0 else 0.0
    cbit = 0
    for _i in range(count):
        for j in range(stride):
            ctype = (src[cbit >> 3] >> (cbit & 7)) & 3
            cbit += 2
            if ctype == 1:
                delta_i = src[x] - 0x7F; x += 1
            elif ctype == 2:
                delta_i = (src[x] | (src[x + 1] << 8)) - 0x7FFF; x += 2
            elif ctype == 3:
                delta_i = struct.unpack_from("<i", src, x)[0]; x += 4
            else:
                delta_i = 0
            if is_float:
                if ctype != 3:
                    delta_f = delta_i * fscaleinv
                else:
                    delta_f = struct.unpack("<f", struct.pack("<i", delta_i))[0]
                prv_f[j] += delta_f
                struct.pack_into("<f", target, y * 4, prv_f[j])
            else:
                prv_i[j] += delta_i + 1
                struct.pack_into("<i", target, y * 4, prv_i[j])
            y += 1
    return bytes(target)


class ModelRecord:
    pass


def parse_name_table(buf, pos, end):
    """从 pos 尝试解析 I16BE count + (I16BE len + ascii)*count，要求恰好收尾于 end。失败返回 None。"""
    try:
        n = be_i16(buf, pos)
        if n <= 0 or n > 64:
            return None
        p = pos + 2
        names = []
        for _ in range(n):
            ln = be_i16(buf, p); p += 2
            if ln <= 0 or p + ln > end:
                return None
            s = buf[p:p + ln].decode("ascii")
            if not all(32 <= c < 127 for c in s.encode("ascii")):
                return None
            names.append(s)
            p += ln
        if p != end:
            return None
        return names
    except Exception:
        return None


def main():
    with open(MSET_PATH, "rb") as f:
        buf = f.read()
    fsize = len(buf)
    print("文件大小: %d bytes" % fsize)

    # ---------- 1. 文件头 ----------
    header_size = le_i32(buf, 0)            # 仅首字段小端
    file_version = be_i32(buf, 4)
    data_crc = be_i32(buf, 8)
    def_count = be_i16(buf, 12)
    print("header_size=%d file_version=%d data_crc=0x%08X model_def_count=%d"
          % (header_size, file_version, data_crc & 0xFFFFFFFF, def_count))

    pos = 14
    defs = []
    for _ in range(def_count):
        nl = be_i16(buf, pos); pos += 2
        name = buf[pos:pos + nl].decode("ascii"); pos += nl
        oc = be_i16(buf, pos); pos += 2
        offsets = []
        for _j in range(oc):
            off = be_i32(buf, pos); ln = be_i32(buf, pos + 4); pos += 8
            offsets.append((off, ln))
        pad = [be_i32(buf, pos + 4 * k) for k in range(3)]; pos += 12
        defs.append({"name": name, "offsets": offsets, "tail3": pad})
        print("模型定义: %s  offsets=%s  尾部3xI32=%s"
              % (name, offsets, ["0x%X" % p for p in pad]))

    # ---------- 2. 源文件集 (小端) ----------
    sf_nl = le_i16(buf, pos); pos += 2
    sf_name = buf[pos:pos + sf_nl].decode("ascii"); pos += sf_nl
    sf_setlen = le_i32(buf, pos); sf_fc = le_i32(buf, pos + 4); pos += 8
    src_files = []
    for _ in range(sf_fc):
        pl = le_i16(buf, pos); pos += 2
        pth = buf[pos:pos + pl].decode("ascii"); pos += pl
        padn = (4 - ((pl + 6) & 3)) & 3
        pos += padn
        ts = le_i32(buf, pos); pos += 4
        src_files.append({"path": pth, "timestamp": ts})
    print("源文件集 '%s' set_length=%d file_count=%d" % (sf_name, sf_setlen, sf_fc))
    for sfi in src_files:
        print("  - %s (ts=0x%08X)" % (sfi["path"], sfi["timestamp"] & 0xFFFFFFFF))
    print("源文件集结束位置: %d (header_size=%d)" % (pos, header_size))

    # ---------- 3. 模型记录 ----------
    models = []
    for d in defs:
        for li, (off, ln) in enumerate(d["offsets"]):
            if off <= 0:
                continue
            m = ModelRecord()
            m.name = d["name"]; m.lod_index = li
            m.master_offset = off; m.record_length = ln
            m.data_size = be_i32(buf, off)
            m.vcount = be_i32(buf, off + 4)
            m.fcount = be_i32(buf, off + 8)
            m.tex_count = be_i32(buf, off + 12)
            m.avg_texel = be_f32(buf, off + 16)
            m.std_texel = be_f32(buf, off + 20)
            m.proc_flags = be_i32(buf, off + 24)
            m.unk1c = be_i32(buf, off + 28)
            m.streams = []
            for k in range(12):
                so = off + 32 + 12 * k
                cs = be_i32(buf, so); us = be_i32(buf, so + 4); of = be_i32(buf, so + 8)
                m.streams.append({"cs": cs, "us": us, "of": of,
                                  "encoded": us > 0, "absent": of <= 0})
            # 附加区：固定头(176B)之后、第一条流之前
            first_of = min(s["of"] for s in m.streams if not s["absent"])
            m.extra_start = off + 176
            m.extra_end = off + first_of
            m.extra = buf[m.extra_start:m.extra_end]
            models.append(m)
            print("\n模型记录 LOD%d @%d len=%d: v=%d f=%d tex=%d avg_texel=%.4f flags=0x%X unk1C=0x%X"
                  % (li, off, ln, m.vcount, m.fcount, m.tex_count, m.avg_texel,
                     m.proc_flags & 0xFFFFFFFF, m.unk1c & 0xFFFFFFFF))
            print("  附加区: [%d, %d) 共 %d 字节" % (m.extra_start, m.extra_end, len(m.extra)))
            for k, s in enumerate(m.streams):
                if s["absent"]:
                    print("  流#%-2d 缺失" % k)
                else:
                    print("  流#%-2d %-22s cs=%-7d us=%-8d of=%-7d %s"
                          % (k, STREAM_NAMES[k], s["cs"], abs(s["us"]), s["of"],
                             "delta编码" if s["encoded"] else "原始存储"))

    # ---------- 4. 附加区内部结构：tex_idx 表 ----------
    for m in models:
        ex = m.extra
        # 结构观察: [N 个零字节][4 字节常量 0x86D846FF][tex_count x (I16 idx, I16 flags, I32 count)]
        magic_pos = ex.find(b"\x86\xd8\x46\xff")
        m.magic_pos = magic_pos
        print("\nLOD%d 附加区 hex: %s" % (m.lod_index, ex.hex()))
        if magic_pos < 0:
            print("  !! 未找到 0x86D846FF 魔数")
            m.tex_entries = []
            continue
        zeros = ex[:magic_pos]
        print("  前导零字节: %d 个 (全零=%s)" % (len(zeros), all(b == 0 for b in zeros)))
        m.magic = ex[magic_pos:magic_pos + 4]
        p = magic_pos + 4
        entries = []
        for t in range(m.tex_count):
            idx = be_i16(ex, p); fl = be_i16(ex, p + 2); cnt = be_i32(ex, p + 4)
            entries.append({"tex_idx": idx, "flags": fl, "tri_count": cnt})
            p += 8
        m.tex_entries = entries
        tail = ex[p:]
        print("  tex_idx 表 (%d 项), 余留字节: %s" % (len(entries), tail.hex()))
        total = 0
        for e in entries:
            print("    tex_idx=%d flags=0x%04X tri_count=%d" % (e["tex_idx"], e["flags"] & 0xFFFF, e["tri_count"]))
            total += e["tri_count"]
        print("    合计 tri_count=%d (应=面数 %d) %s" % (total, m.fcount, "OK" if total == m.fcount else "!! 不符"))

    # ---------- 5. 解压数据流 ----------
    for m in models:
        m.stream_data = {}
        for k, s in enumerate(m.streams):
            if s["absent"]:
                continue
            abspos = m.master_offset + s["of"]
            ln = s["cs"] if s["cs"] != 0 else abs(s["us"])
            raw = buf[abspos:abspos + ln]
            if s["cs"] != 0:
                data = zlib.decompress(raw)
                assert len(data) == abs(s["us"]), "流%d 解压长度不符: %d != %d" % (k, len(data), abs(s["us"]))
            else:
                data = raw
            if s["encoded"]:
                if k == 0:
                    data = delta_decompress(data, False, 3, m.fcount)
                elif k <= 4 or k >= 10:
                    data = delta_decompress(data, True, 3, m.vcount)
                elif k in (5, 6):
                    data = delta_decompress(data, True, 2, m.vcount)
                else:
                    print("  !! 流%d 标记为编码但无解码分支 (C# 原版同样不处理)" % k)
            m.stream_data[k] = data
        # 面/顶点解析
        fd = m.stream_data.get(0)
        m.faces = [struct.unpack_from("<iii", fd, 12 * i) for i in range(m.fcount)]
        vd = m.stream_data.get(1)
        m.verts = [struct.unpack_from("<fff", vd, 12 * i) for i in range(m.vcount)]

    # ---------- 6. 记录尾部材质名表 ----------
    for m in models:
        rec_end = m.master_offset + m.record_length
        last_end = max(m.master_offset + s["of"] + (s["cs"] if s["cs"] else abs(s["us"]))
                       for s in m.streams if not s["absent"])
        m.names = None
        for start in range(last_end, min(last_end + 8, rec_end)):
            r = parse_name_table(buf, start, rec_end)
            if r:
                m.names = r
                m.name_table_at = start
                break
        print("\nLOD%d 材质名表 @%d: %s" % (m.lod_index, getattr(m, "name_table_at", -1), m.names))

    # ---------- 7. 文件尾块 (EOF block) ----------
    # 头部尾部3xI32: [tail_start, tail_size, eof_block_size+tail_size?] —— 以二进制验证
    t3 = defs[0]["tail3"]
    tail_start, tail_size, tail_size2 = t3
    print("\n尾部区块: start=%d size=%d (end=%d), 第三值=%d" % (tail_start, tail_size, tail_start + tail_size, tail_size2))
    eof_pos = tail_start + tail_size
    eof_block = buf[eof_pos:]
    print("EOF 块 [%d, %d) 共 %d 字节: %s..." % (eof_pos, fsize, len(eof_block), eof_block[:16].hex()))
    ep = 0
    eof_f1 = be_i32(eof_block, ep); ep += 4
    eof_f2 = be_i32(eof_block, ep); ep += 4
    eof_texn = be_i16(eof_block, ep); ep += 2
    eof_magic = eof_block[ep:ep + 4]; ep += 4
    eof_entries = []
    for _ in range(eof_texn):
        idx = be_i16(eof_block, ep); fl = be_i16(eof_block, ep + 2); cnt = be_i32(eof_block, ep + 4)
        eof_entries.append({"tex_idx": idx, "flags": fl, "tri_count": cnt})
        ep += 8
    eof_names = parse_name_table(eof_block, ep, len(eof_block))
    print("EOF 块: field1=%d(0x%X) field2=%d(0x%X) tex_count=%d magic=%s"
          % (eof_f1, eof_f1 & 0xFFFFFFFF, eof_f2, eof_f2 & 0xFFFFFFFF, eof_texn, eof_magic.hex()))
    for e in eof_entries:
        print("  tex_idx=%d flags=0x%04X tri_count=%d" % (e["tex_idx"], e["flags"] & 0xFFFF, e["tri_count"]))
    print("  EOF 名表: %s" % eof_names)

    # ---------- 8. 尾部 zlib 数据块解压 ----------
    tail_info = {"offset": tail_start, "claimed_size": tail_size}
    try:
        d = zlib.decompressobj()
        tail_raw = d.decompress(buf[tail_start:])
        consumed = tail_size - len(d.unused_data)
        tail_info.update({"ok": True, "consumed": consumed,
                          "decompressed_size": len(tail_raw),
                          "head_hex": tail_raw[:64].hex()})
        with open(OUT_DIR + r"\tail_decompressed.bin", "wb") as f:
            f.write(tail_raw)
        print("\n尾部 zlib 解压成功: 消耗压缩字节=%d, 解压后=%d 字节, 头64B=%s"
              % (consumed, len(tail_raw), tail_raw[:64].hex()))
        # 尝试识别内容：打印前 256 字节的可读形式
        import string
        printable = set(bytes(string.printable, "ascii"))
        asc = "".join(chr(c) if c in printable else "." for c in tail_raw[:512])
        print("尾部数据前512字节可读形式:\n%s" % asc)
        tail_info["head_ascii"] = asc
    except Exception as ex:
        tail_info.update({"ok": False, "error": str(ex)})
        print("\n尾部 zlib 解压失败: %s" % ex)

    # ---------- 9. 与反编译 OBJ 全量校验 ----------
    m0 = models[0]
    obj_faces = []
    obj_verts = []
    with open(OBJ_LOD0, "r") as f:
        for line in f:
            if line.startswith("v "):
                obj_verts.append(tuple(float(x) for x in line.split()[1:4]))
            elif line.startswith("f "):
                obj_faces.append(tuple(int(t.split("/")[0]) - 1 for t in line.split()[1:4]))
    face_match = (len(obj_faces) == m0.fcount and
                  all(obj_faces[i] == m0.faces[i] for i in range(m0.fcount)))
    vert_match = (len(obj_verts) == m0.vcount and
                  all(abs(obj_verts[i][c] - m0.verts[i][c]) < 5e-7
                      for i in range(m0.vcount) for c in range(3)))
    print("\n与反编译 OBJ 全量校验: 面 %s (%d), 顶点 %s (%d)"
          % ("完全一致" if face_match else "!!不一致", m0.fcount,
             "完全一致(容差5e-7)" if vert_match else "!!不一致", m0.vcount))

    # ---------- 10. 面→材质映射 & 分层统计 ----------
    face_map = OrderedDict()
    stats = OrderedDict()
    for m in models:
        key = "%s_LOD%d" % (m.name, m.lod_index)
        mapping = []
        layers = []
        fi = 0
        for gi, e in enumerate(m.tex_entries):
            mat = m.names[e["tex_idx"]] if m.names and e["tex_idx"] < len(m.names) else ("tex_idx_%d" % e["tex_idx"])
            f0, f1 = fi, fi + e["tri_count"]
            vmin, vmax = None, None
            for fj in range(f0, f1):
                a, b, c = m.faces[fj]
                lo = min(a, b, c); hi = max(a, b, c)
                vmin = lo if vmin is None else min(vmin, lo)
                vmax = hi if vmax is None else max(vmax, hi)
            layers.append({"group_order": gi, "tex_idx": e["tex_idx"], "material": mat,
                           "face_count": e["tri_count"],
                           "face_range": [f0, f1 - 1],
                           "vertex_range": [vmin, vmax]})
            mapping.extend([mat] * e["tri_count"])
            fi = f1
        face_map[key] = mapping
        stats[key] = {"model_name": m.name, "lod_index": m.lod_index,
                      "vertex_count": m.vcount, "face_count": m.fcount,
                      "texture_count": m.tex_count, "layers": layers}
        print("\n%s 分层统计:" % key)
        for L in layers:
            print("  组%d tex_idx=%d 材质=%s 面数=%d 面范围=[%d,%d] 顶点范围=[%d,%d]"
                  % (L["group_order"], L["tex_idx"], L["material"], L["face_count"],
                     L["face_range"][0], L["face_range"][1],
                     L["vertex_range"][0], L["vertex_range"][1]))

    # ---------- 11. 落盘 JSON ----------
    with open(OUT_DIR + r"\face_material_map.json", "w", encoding="utf-8") as f:
        json.dump(face_map, f, ensure_ascii=False)
    with open(OUT_DIR + r"\material_stats.json", "w", encoding="utf-8") as f:
        json.dump(stats, f, ensure_ascii=False, indent=2)

    summary = {
        "file_size": fsize, "header_size": header_size, "file_version": file_version,
        "data_crc": "0x%08X" % (data_crc & 0xFFFFFFFF),
        "model_defs": defs, "source_files": src_files,
        "models": [{"name": m.name, "lod": m.lod_index, "offset": m.master_offset,
                    "length": m.record_length, "vcount": m.vcount, "fcount": m.fcount,
                    "tex_count": m.tex_count,
                    "tex_entries": m.tex_entries, "names": m.names,
                    "streams": m.streams} for m in models],
        "tail_fields": {"tail_start": tail_start, "tail_size": tail_size,
                        "tail_size2": tail_size2, "tail_zlib": tail_info},
        "eof_block": {"pos": eof_pos, "field1": eof_f1, "field2": eof_f2,
                      "tex_count": eof_texn, "magic": eof_magic.hex(),
                      "entries": eof_entries, "names": eof_names},
        "obj_crosscheck": {"faces_exact": face_match, "verts_exact": vert_match},
    }
    with open(OUT_DIR + r"\mset_structure_dump.json", "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)
    print("\nJSON 已写入: face_material_map.json / material_stats.json / mset_structure_dump.json")


if __name__ == "__main__":
    main()
