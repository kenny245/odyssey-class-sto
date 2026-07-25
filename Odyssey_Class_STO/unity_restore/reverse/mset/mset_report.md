# B1 mset 解析报告 —— Ships_Fed_Odyssey_Class_01.mset

日期：2026-07-24 ｜ 执行：B1 mset 解析师 ｜ 原文件全程只读，未做任何修改。

---

## 一、任务(1)：编译反编译器 + 同源性验证 —— ✅ 完成，同源铁证

- DotNetZip 依赖缺失，已写最小兼容层 `IonicZlibShim.cs`（只读解压，剥 2 字节 zlib 头走 DeflateStream）；
  另按 C#5 语法修补 `ThreeDColor` 结构体构造函数（`: this()`）。工程副本编译成功：
  `build/JohnCena.MSet/mset2.exe`（78,848 字节，csc 4.8）。
- `mset2.exe -l` 列出 1 个模型定义、2 条记录；完整导出 2 个 OBJ 到 `extracted/`。
- **同源性验证（MD5 字节级一致）**：

| 反编译产物 | 现用模型 | MD5 |
|---|---|---|
| `_Ships_Fed_Odyssey_Class_01_Complete.obj`（24,970v/21,978f） | `Odyssey_Class_LOD0_high.obj` | ae153be0014db3f002fbc6d0f881fb33（**相同**） |
| `_Ships_Fed_Odyssey_Class_01_Complete_00.obj`（13,792v/10,987f） | `Odyssey_Class_LOD1_low.obj` | 868f02b9097af0bd26610428ce3dc7de（**相同**） |

结论：**现用 OBJ 就是该反编译器从该 mset 的直接产物**，LOD0/LOD1 均同源。`_mirrorX` 版本为后续镜像后处理（README 注明 mset 模型镜像存储）。

**重要副产品（精度警告）**：逐分量比对发现 OBJ 顶点坐标只有 7 位有效数字（.NET Framework
Single 格式化只输出 7 位有效数字再补 0，如 -173.345459 被写成 `-173.345500`）。
mset 二进制内是完整 float32，经内嵌 PhysX 网格首顶点 `-173.345458984375` 交叉证实。
**几何重建请以 mset 解析数据为准，OBJ 文本坐标为有损版本**（面索引为整数，无损）。

## 二、任务(2)：mset 二进制格式 —— ✅ 已通读源码并实测成文

完整格式文档见 [mset_format.md](mset_format.md)。要点：文件头（大端，仅首字段小端）→
模型定义（名字+LOD offset 数组+尾部区指针）→ 源文件集（小端，引用 .Geo2/.Lodinfo 两个源文件）→
每 LOD 一条模型记录（固定头 176B + 附加区分组表 + 12 槽位 zlib 数据流 + 记录尾材质名表）→
尾部 PhysX 碰撞网格 → EOF 权威副本块。delta 压缩算法已 1:1 移植并通过全量校验：
**21,978 个面索引与反编译 OBJ 完全一致**。

## 三、任务(3)：逐面材质分组提取 —— ✅ 完成（反编译器不导出，自写解析器挖出）

分组信息不在数据流里（槽 8/9 缺失），而在**模型记录附加区的 tex_idx 分组表**：
40 个零字节 + 常量 `0x86D846FF` + N×(I16 tex_idx, I16 flags, I32 tri_count)，
面按组连续排列，Σtri_count == face_count（两个 LOD 均验证成立）；记录尾部的
材质名表按 tex_idx 顺序给名。EOF 块内含同样两表的权威副本，交叉一致。

### LOD0（24,970v / 21,978f）分层统计

| 组 | 材质名 | 面数 | 面区间 | 顶点区间 |
|---|---|---|---|---|
| 0 | `Ship_Fed_GC_Type6b_Nx` | 18,214 | [0, 18213] | [0, 20522] |
| 1 | `Ship_Fed_Winpods_Type4` | 1,806 | [18214, 20019] | [20523, 22619] |
| 2 | `Ship_Fed_Decals_Type1` | 1,958 | [20020, 21977] | [22620, 24969] |

### LOD1（13,792v / 10,987f）分层统计

| 组 | 材质名 | 面数 | 面区间 | 顶点区间 |
|---|---|---|---|---|
| 0 | `Ship_Fed_GC_Type6b_Nx` | 7,659 | [0, 7658] | [0, 9639] |
| 1 | `Ship_Fed_Winpods_Type4` | 1,426 | [7659, 9084] | [9640, 11474] |
| 2 | `Ship_Fed_Decals_Type1` | 1,902 | [9085, 10986] | [11475, 13791] |

（顶点区间无缝衔接：分组在顶点数组中同样连续分块。）

### 验证结论（对照任务预期）

- **Winpods 层存在** ✅：`Ship_Fed_Winpods_Type4`，LOD0 1,806 面 / LOD1 1,426 面。
- **"Registry/Decals 层约 600 面"** ❌ 与二进制不符：Decals 层（`Ship_Fed_Decals_Type1`）
  实测 LOD0 **1,958** 面、LOD1 **1,902** 面。mset 内不存在独立的 Registry 层，也没有
  第 4 个分组（texture_count=3，Σcount==face_count 已闭合）。若官方图显示 Registry 独立，
  则其分离信息不在 mset 中（应在 .Geo2/.Lodinfo 或贴花系统运行时数据里）。
- **strings 证据勘误**（二进制实锤）：
  1. `$_Ships_...` 的 `$` 是名字长度字节 0x24(36) 的 ASCII 显示，实际模型名为
     `_Ships_Fed_Odyssey_Class_01_Complete`（下划线开头）。
  2. `Ship_Fed_Decals_Type1x` **不存在**：LOD1 名表末尾紧跟尾部 zlib 数据，其头字节
     0x78 恰为 'x'，strings 工具粘连出假字符串。真实材质名全文件仅 3 个
     （LOD0 @376531、LOD1 @600656、EOF 块 @1004478 三处一致）。

产物：`face_material_map.json`（逐面 `face_index→材质名`，LOD0+LOD1 全量）、
`material_stats.json`（上表结构化）、`mset_structure_dump.json`（全结构转储）。

## 四、任务(4)：多 LOD / 挂点结构 —— ✅ LOD 有；❌ 挂点无（均有二进制证据）

- **LOD**：1 个模型定义挂 2 条记录 = **LOD0 + LOD1**（LOD1 顶点 55.2%、面 50.0%）。
  无 LOD2+（offset_count=2）。
- **碰撞网格**：尾部区 zlib 解压出 **PhysX NXS MESH**（头 `NXS 01 MESH`，
  14,439 焊接顶点 / 21,978 三角，与渲染 LOD0 同拓扑同精度顶点），已存
  `tail_decompressed.bin`（745,242 字节）。
- **挂点/硬点**：mset 内**不存在**。证据：① 全文件无 hardpoint/hp_/attach/bone/weapon
  字符串；② 骨骼权重流（槽 8）缺失，无蒙皮结构；③ 模型定义仅 1 个、无挂点子模型；
  ④ 源文件集只引用 .Geo2 与 .Lodinfo。挂点数据应在 `.Lodinfo` 等运行时文件中，不在 mset。

## 五、产出清单（unity_restore/reverse/mset/）

| 文件 | 说明 |
|---|---|
| `mset_format.md` | mset 二进制格式完整文档（含实测偏移） |
| `mset_parse.py` | 全量解析器（含 delta 解码、tex_idx 表、名表、EOF 块、尾部解压） |
| `mset_verify2.py` | 补充验证脚本（精度/UV/顶点色/NXS） |
| `face_material_map.json` | 逐面→材质名映射（LOD0 21,978 项 + LOD1 10,987 项） |
| `material_stats.json` | 分层统计（材质名/面数/面区间/顶点区间） |
| `mset_structure_dump.json` | 文件全结构转储 |
| `tail_decompressed.bin` | 内嵌 PhysX 碰撞网格（NXS MESH） |
| `extracted/*.obj` | 反编译器导出的 LOD0/LOD1 OBJ（与现用模型 MD5 相同） |
| `build/JohnCena.MSet/` | 可编译工程副本（含 IonicZlibShim.cs、mset2.exe） |

补充实测：UV0 范围 U[-5.28, 4.63] V[-1.01, 3.31]（船体平铺，正常）；UV 第 2 套为常量
(0,1) 未使用；顶点色非纯白（141 个唯一值，如 091428FF，可能为 AO/分区着色，可供贴图语义分析）。
