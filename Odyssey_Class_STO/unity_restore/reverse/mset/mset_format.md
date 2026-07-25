# Cryptic MSET 二进制格式文档（逆向整理）

> 依据：(a) MSET-Decompiler（JohnCena.MSet，C#/.NET 4.6）源码逐行分析；(b) 对
> `Ships_Fed_Odyssey_Class_01.mset`（1,004,576 字节）的二进制实测。所有偏移均为该文件实测值。
> 解析器：`mset_parse.py`（Python 1:1 移植，含 C# 版未实现的扩展结构）。

## 0. 总体布局

```
[0]                文件头（变长，首字段小端，其余大端）
[header_size]      源文件集（全小端）
[def.offset[i]]    模型记录 × N（每个 offset 一条完整记录 = 一个 LOD）
[tail_start]       尾部数据区：zlib 压缩的 PhysX 碰撞网格（NXS MESH）
[tail_start+size]  EOF 块：尾部区元数据 + 材质分组表/材质名表副本
EOF
```

实测值：header_size=82；LOD0 记录 @286（长 376,317）；LOD1 记录 @376,603（长 224,125）；
尾部区 @600,728（403,738 字节）；EOF 块 @1,004,466（110 字节）；文件尾 1,004,576。

## 1. 文件头（大端，仅首字段小端）

| 偏移(实测) | 类型 | 端序 | 含义 | 实测值 |
|---|---|---|---|---|
| 0 | I32 | **LE** | header_size | 82 |
| 4 | I32 | BE | file_version | 13 |
| 8 | I32 | BE | data_crc | 0x08EBE869 |
| 12 | I16 | BE | 模型定义数 | 1 |

随后为每个模型定义（本文件 1 个）：

| 字段 | 类型 | 端序 | 实测 |
|---|---|---|---|
| name_len | I16 | BE | 36（0x24，恰是 ASCII '$'，strings 工具会误拼出 `$` 前缀） |
| name | ASCII×name_len | — | `_Ships_Fed_Odyssey_Class_01_Complete` |
| offset_count | I16 | BE | 2（= LOD 数） |
| offsets[offset_count] | (I32 offset, I32 length) | BE | (286, 376317)、(376603, 224125) |
| tail[3] | I32×3 | BE | [600728, 403738, 403848] |

- `offsets` 中每个非 0 项指向一条完整模型记录 → **同一名字的多个 offset 就是多级 LOD**。
- `tail[3]`（C# 源码误标为 Padding）实测语义：tail[0]=尾部数据区文件偏移（=最后一条模型记录末尾），
  tail[1]=尾部区压缩大小，tail[2]=tail[1]+110（110=EOF 块长度）。

## 2. 源文件集（全小端）

| 字段 | 类型 | 实测 |
|---|---|---|
| set_name_len | I16 LE | 6 |
| set_name | ASCII | `Files1` |
| set_length | I32 LE | 192 |
| file_count | I32 LE | 2 |
| files[file_count] | 见下 | — |

每个源文件：`I16LE path_len` + `ASCII path` + 填充 `((4-((path_len+6)&3))&3)` 字节 + `I32LE timestamp`。

实测 2 项（纯引用，内容不内嵌）：
1. `Object_Library/Environment/1_Assets/Ships/Fed/Odyssey/Ships_Fed_Odyssey_Class_01.Geo2`（ts=0x579BC1AF）
2. `Object_Library/Environment/1_Assets/Ships/Fed/Odyssey/Ships_Fed_Odyssey_Class_01.Lodinfo`（ts=0x532A1EAB）

## 3. 模型记录（每条 = 一个 LOD；全大端）

固定头 176 字节 = 8 字段（32B）+ 12 组流描述符（144B）：

| 偏移 | 类型 | 含义 | LOD0 实测 |
|---|---|---|---|
| +0 | I32 | data_size（记录结构+数据大小） | 376245 |
| +4 | I32 | vertex_count | 24970 |
| +8 | I32 | face_count（三角面数） | 21978 |
| +12 | I32 | texture_count（tex_idx 分组数） | 3 |
| +16 | F32 | average_texel_density | 0xC14525C8 |
| +20 | F32 | stddev_texel_density | 0 |
| +24 | I32 | process_time_flags | 1 |
| +28 | I32 | unknown_1C | 0 |
| +32 | 12×(I32 cs, I32 us, I32 of) | 数据流描述符 | 见 §4 |

描述符语义：
- `cs` = 压缩大小（zlib）；`cs==0 && us!=0` 表示未压缩直存；`of<=0` 表示该流缺失。
- `us` = 解压后大小；**us>0 表示还需 delta 解码（编码态），us<0 表示解压后即最终数据**。
- `of` = 相对本记录起始（master_offset）的偏移。

### 3.1 附加区（固定头之后、第一条流之前，实测恒为 68 字节）

```
[40 字节全 0]                      ← 用途未知（两个 LOD 均全零）
[4 字节 0x86D846FF]                ← 常量/校验值，记录内与 EOF 块中完全一致
[tex_idx 分组表 texture_count×8B]  ← 材质分组核心
```

tex_idx 表项（大端）：`I16 tex_idx` + `I16 flags(=0)` + `I32 tri_count`。
**所有表项 tri_count 之和 == face_count**（C# 注释亦如此描述）。面按组连续排列：
第 g 组占据面区间 `[Σcount[0..g-1], Σcount[0..g] )`。

LOD0 实测（记录内 @466）：

| tex_idx | flags | tri_count | 面区间 |
|---|---|---|---|
| 0 | 0 | 18214 | [0, 18213] |
| 1 | 0 | 1806 | [18214, 20019] |
| 2 | 0 | 1958 | [20020, 21977] |

### 3.2 数据流（12 槽位，zlib 压缩或直存）

| 槽 | 内容 | 元素 | delta 参数 | 本文件状态 |
|---|---|---|---|---|
| 0 | 三角面索引 | I32×3/面 | I32,stride3,fc | 有（delta） |
| 1 | 顶点 | F32×3/顶点 | F32,3,vc | 有（raw zlib） |
| 2 | 法线 | F32×3 | F32,3,vc | 有（delta） |
| 3 | 副法线 | F32×3 | F32,3,vc | 有（delta） |
| 4 | 切线 | F32×3 | F32,3,vc | 有（delta） |
| 5 | UV 第 1 套 | F32×2 | F32,2,vc | 有（delta） |
| 6 | UV 第 2 套 | F32×2 | F32,2,vc | 有但为常量 (0,1)，未使用 |
| 7 | 顶点色 | U8×4 | 不 delta | 有（raw zlib，恰 vc×4 字节） |
| 8 | 骨骼权重 | — | — | **缺失**（of=0） |
| 9 | 逐面材质索引 | — | — | **缺失**（of=0；分组由 §3.1 tex_idx 表承担） |
| 10/11 | 第二套顶点/法线 | F32×3 | — | 缺失 |

### 3.3 delta 解码（1:1 移植自 DataOperations.DeltaDecompress）

- 位标记区：`(2*count*stride+7)/8` 字节，每元素 2bit（字节内 LSB 优先）。
- 其后 1 字节比例指数：`fscale = 1<<exp`（仅 F32 用）。
- 每元素按 2bit 类型读增量：0→0；1→I8−0x7F；2→I16−0x7FFF；3→I32 原值（F32 时为原始 float 位）。
- 累加：I32 系 `prev[j] += delta + 1`（三角索引经典 +1 压缩）；F32 系 `prev[j] += delta / fscale`。
- 输出小端字节流。

### 3.4 记录尾部材质名表

最后一条流结束之后紧接：`I16BE name_count` + `name_count × (I16BE len + ASCII name)`，
且恰好结束于记录末尾（`master_offset + record_length`）。
**tex_idx 表的 tex_idx 按序索引此名表** → 得到每组的材质名。

LOD0 实测 @376531（72 字节）：`Ship_Fed_GC_Type6b_Nx` / `Ship_Fed_Winpods_Type4` / `Ship_Fed_Decals_Type1`。
LOD1 实测 @600656（72 字节）：同上 3 名（LOD1 名表后紧接尾部区，其 zlib 头字节 0x78='x'
会被 strings 工具粘成 `...Type1x` 的假字符串）。

## 4. 尾部数据区（@[tail[0]], 长 tail[1]）

zlib（78 DA）压缩数据，实测解压后 745,242 字节，头 8 字节为 `4E 58 53 01 4D 45 53 48`
= **"NXS" + 0x01 + "MESH"**（PhysX 2.x 烘焙碰撞网格，legacy NXU binary）。
随后小端：I32 15、I32 0、I32 2、I32 vertexCount=14439、I32 triCount=21978，
顶点数组（F32×3，与渲染网格全精度顶点一致，焊接后 14,439 个），再后为三角索引等。
→ **mset 内嵌物理碰撞网格**；与渲染 LOD0 同拓扑（21,978 三角）。

## 5. EOF 块（尾部区之后，110 字节，全大端）

| 字段 | 实测 |
|---|---|
| I32 tail_compressed_size | 403738（=tail[1]） |
| I32 tail_decompressed_size | 745242（与实测解压长度一致） |
| I16 tex_count | 3 |
| 4B 常量 | 0x86D846FF |
| tex_idx 表 | 与 LOD0 记录内一致（18214/1806/1958） |
| I16 name_count + 名表 | 同 LOD0 三个材质名 |

即 EOF 块 = 尾部区元数据 + LOD0 材质分组/命名的权威副本（可交叉校验用）。

## 6. 已知陷阱

1. **.NET Framework Single 格式化精度坑**：C# 工具用 `"0.000000"` 格式化 float 写 OBJ，
   .NET Framework 仅输出 7 位有效数字、其余补 0（如 -173.345459 → `-173.345500`）。
   **OBJ 中的顶点/法线/UV 是有损的**；全精度数据在 mset 二进制里（经 NXS 内嵌顶点交叉证实）。
   面索引为整数不受影响。
2. strings 假象：`$` 前缀来自名字长度字节 0x24；`Type1x` 来自后续 zlib 头 0x78='x'。
3. 双端序混用：仅文件头首字段与源文件集为小端，其余结构字段一律大端；流内几何数据为小端。
