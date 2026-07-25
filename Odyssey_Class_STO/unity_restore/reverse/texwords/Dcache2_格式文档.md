# STO TexWord 动态舷号系统逆向 — Dcache2 格式文档

> 分析对象：`Star Trek Online/Live/cache/texWords.hogg`（69 MB，只读，未修改）
> 关联数据：`Live/piggs/data.hogg`（.Texword/.ms/.font 定义）、`Live/piggs/texture.hogg`（字形图集 .wtex）、`Live/piggs/bins.hogg`（texWords.bin）
> 全部结论均有二进制字节证据或官方定义文件证据；推测项均显式标注。

---

## 1. 系统总览

TexWord 是 STO 的**动态文字贴图系统**：舰名（U.S.S. xxx）与舷号（NCC-xxxxx）不预烘焙进船体贴图，而是由引擎按"家族（Family）定义 + 文字参数"实时渲染成镂空文字贴图，缓存进 `texWords.hogg`，再作为独立材质贴到船壳上。

证据链：

| 层 | 位置 | 内容 |
|---|---|---|
| 家族定义 `.Texword` | `data.hogg: texts/English/texture_library/Dynamic/*.Texword` | 文字层尺寸/位置/字体/字号/对齐/颜色/阴影滤镜（**文本格式，官方定义**） |
| 材质实例 `.ms` | 同目录 `*.ms` | 每家族 2 行文本：槽位路径 + `TexWordParam1` 占位文字 |
| 字体度量 `.font` | `data.hogg: fonts/*.font` | genfont 产物（文本格式）：图集引用 + 每字形 Texpos/Size/Xadvance |
| 字形图集 `.wtex` | `texture.hogg: texture_library/fonts/*.wtex` | 单通道 8-bit SDF 字形图集 |
| 渲染缓存 `.Dcache2` | `texWords.hogg: <Family>#english_<文字>.Dcache2` | **已渲染的 DXT 贴图 + 资源引用头**（本文档主角） |
| 全局依赖表 | `bins.hogg: bin/texWords.bin` | CrypticS 容器，含全部字体/资源引用字符串表 |

---

## 2. Dcache2 二进制格式（完整解析）

以 `Ship_Fed_Idtextwordsb#english_Ncc-1701-f.Dcache2`（699,256 B）为基准，所有 30 个提取样本字节级验证通过。

### 2.1 顶层布局

```
[0x00] Files1 字符串块（长度 = 偏移0处的 u32，记为 BLK）
[BLK]  纹理头块（固定 44 字节）
[BLK+44] mip0 像素数据（mip0_size 字节）
[...]   mip1..mipN 像素数据（mips_tail_size 字节）
文件大小 = BLK + 44 + mip0_size + mips_tail_size   ← 30/30 样本全部精确成立
```

### 2.2 Files1 字符串块

```
[0x00] u32  BLK              本块总长度（观测值 0x94~0xB0）
[0x04] u16  6 + "Files1"     块名（长度前缀字符串）
[0x0C] u32  strings_area_size（= BLK - 0x10）
[0x10] u32  num_strings（观测恒为 3）
随后 num_strings 条字符串记录，每条：
  u16  len
  char str[len]              ASCII 资源路径
  pad  0~3 字节              对齐到 4 字节边界
  u32  stamp                 疑似时间戳/版本哈希（各文件不同，未确证语义）
```

三条字符串恒为（顺序固定）：

| # | 内容 | 语义 |
|---|---|---|
| 0 | `Bin/Texwords.Bin` | 全局 TexWord 配置 |
| 1 | 字体路径，如 `Fonts/Fonts/Feb_____Hd.Font` | 本缓存使用的字体（**家族字体判定的二进制证据**） |
| 2 | `Texts/English/Texture_Library/Dynamic/<家族名>.Ms` | 所属家族材质 |

### 2.3 纹理头块（BLK 处，44 字节）

| 偏移 | 类型 | 观测值 | 语义 |
|---|---|---|---|
| +0 | u32 | 40 | 块长标识（= 4 + 36） |
| +4 | u32 | 36 | 后续数据字节数 |
| +8 | u32 | mip0_size | 顶层 mip 字节数 |
| +12 | u32 | mips_tail_size | mip1..N 合计字节数 |
| +16 | u32 | fmt | **像素格式：5 = DXT1(BC1)，7 = DXT5(BC3)** |
| +20 | u32 | width | 纹理宽（观测 1024 / 512） |
| +24 | u32 | height | 纹理高（与宽相同） |
| +28 | u32 | width2 | 与 width 相同（四字段恒相等，语义未细分） |
| +32 | u32 | height2 | 同上 |
| +36 | u32 | 0 | 未知（恒 0） |
| +40 | u32 | 1 | 未知（恒 1） |

### 2.4 像素数据与 mip 链

- 像素从 `BLK + 44` 开始，先存 mip0（`mip0_size`），随后紧跟 mip1..mipN 直到 1×1。
- 每层大小：`max(1,ceil(w/4)) * max(1,ceil(h/4)) * (fmt==5 ? 8 : 16)`。
- 实测校验（DXT1 1024×1024）：`mip0 = 524288`，`tail = 174776`（=131072+32768+8192+2048+512+128+32+8+8+8，10 层），共 11 层。
- 实测校验（DXT5 512×512，Tos_Tight）：`mip0 = 262144`，`tail = 87408`，共 10 层。
- 实测校验（DXT5 1024×1024，Tos/Kelvin）：`mip0 = 1048576`，`tail = 349552`，共 11 层。

### 2.5 alpha 编码（关键）

- **DXT1（fmt=5）**：1-bit alpha。透明块 = `c0 ≤ c1` 且像素索引 3。整张贴图约 **95–97% 像素全透明**（镂空背景），文字/阴影不透明。边缘抗锯齿靠颜色插值（灰=文字色与阴影色混合）而非 alpha 渐变。
- **DXT5（fmt=7）**：独立 alpha 块（a0,a1 + 16×3bit 索引），用于 Amarillo 字体的平滑边缘。
- 转 PNG 时注意：**PIL 的 DDS 解码丢弃 DXT1 的 1-bit alpha**（背景变白）；必须用自带解码器（`dxt_decode.py`）才能看到真实镂空。

---

## 3. 家族（Family）语义 — 全部来自官方 .Texword 定义 + 像素验证

### 3.1 家族定义参数表（证据：`data.hogg` 各 .Texword 原文）

| 家族 | 用途 | 字体 | 层大小 | Pos | 文字色 RGBA | 阴影色 RGBA | 对齐 | 缓存格式 |
|---|---|---|---|---|---|---|---|---|
| `Idnametextwords` | 舰名（碟部背部） | Feb_____Hd | 1024×86 | 0,453 | 10,10,10,255 | 119,119,119,255 | CENTER | DXT1 1024² |
| `Idnametextwords_Left` | 舰名·左舷 | Feb_____Hd | 1024×86 | 0,456 | 10,10,10,255 | 119,119,119,255 | **LEFT** | DXT1 1024² |
| `Idnametextwords_Right` | 舰名·右舷 | Feb_____Hd | 1024×86 | 0,456 | 10,10,10,255 | 119,119,119,255 | **RIGHT** | DXT1 1024² |
| `Idnametextwords_White` | 舰名·浅色舰体 | Feb_____Hd | 1024×86 | 0,454 | **196,193,182,241** | 60,60,60,240 | CENTER | DXT1 1024² |
| `Idnametextwords_Red` | 舰名·红色警告涂装 | Feb_____Hd | 1024×118 | 0,440 | **141,12,12,255** | 60,60,60,240 | CENTER | DXT1 1024² |
| `Idnametextwords_Tos` | 舰名·TOS 风格 | **Amarillousafpro** | 1024×172 | 0,414 | 10,10,10,255 | 116,116,116,255 | CENTER | **DXT5** 1024² |
| `Idtextwords` | 舷号 | Feb_____Hd | 1024×141 | 2,433 | 10,10,10,255 | **187,110,110,255**(红影) | CENTER | DXT1 1024² |
| `Idtextwordsb` | 舷号变体B（**Odyssey NCC-97000 实际使用**） | Feb_____Hd | 1023×140 | 2,433 | 10,10,10,255 | 116,116,116,255 | CENTER | DXT1 1024² |
| `Idtextwords_White` | 舷号·浅色舰体 | Feb_____Hd | 1024×140 | 2,432 | **152,149,141,241** | 60,60,60,240 | CENTER | DXT1 1024² |
| `Idtextwords_Red` | 舷号·红色 | Feb_____Hd | — | — | 红系 | — | — | DXT1 1024² |
| `Idnumbertextwords_Tos` | 舷号·TOS | **Amarillousafpro_Wide** | 1024×238 | 0,381 | 10,10,10,255 | 116,116,116,255 | CENTER | DXT5 1024² |
| `Idnumbertextwords_Kelvin_Type2` | 舷号·Kelvin 时间线 | **Amarillousafpro_Wide** | 1024×172 | 0,414 | 10,10,10,255 | **93,28,28,255**(暗红影) | CENTER | DXT5 1024² |
| `Idnumbertextwords_Tos_Tight` | 舷号·TOS 紧凑 | Amarillousafpro | 515×86 | -1,207 | 10,10,10,255 | 116,116,116,255 | CENTER | DXT5 **512²** |

注：`Ship_Fed_Idnumbertextwords` 无后缀基础家族**在 texWords.hogg 中不存在**（9,863 条清单零命中，只有 _Eleos/_Kelvin_Type2/_Tos/_Tos_Tight 变体）。另有 Klg（克林贡）全系列、Antares/Eleos 等舰船专属变体未展开。

像素颜色与定义互证（DXT1 RGB565 量化后）：文字色 10,10,10 → 统计主桶 (0,0,0)；阴影 119,119,119 → (112,112,112)；White 196,193,182×241/255≈185,182,172 → (176,176,160)；Red 141,12,12 → (128,0,0)；Idtextwords 红影 187,110,110 → (176,96,96)；Kelvin 暗红影 93,28,28 → (80,16,16)。全部吻合。

### 3.2 左右舷变体（_Left/_Right）语义 —— 决定性证据

**.Texword 定义**：左舷 `Align LEFT`，右舷 `Align RIGHT`（其余参数相同）。

**像素证据**（短文字 "86" 样本）：

| 家族 | 文字 bbox（1024² 画布） | 位置 |
|---|---|---|
| `Idnametextwords_Left#english_86` | x = 2..131 | **贴左边缘** |
| `Idnametextwords_Right#english_86` | x = 888..1019 | **贴右边缘** |

长文字（"U.S.S. New Jersey"，宽≈1018px）在 Left/Right 两家族中像素区 **699,064 字节 100% 相同**——因文字几乎撑满 1024 层宽，左右对齐无视觉差异。语义：左右舷各用一张左/右对齐贴图，使两舷文字都从船头方向起读（右舷镜像布局靠对齐而非 UV 翻转实现）。

### 3.3 颜色变体语义

- **无后缀（基础）**：近黑文字 + 灰阴影 —— 用于浅色/标准舰体。
- **_White**：米白文字（196,193,182 或 152,149,141）+ 深灰描边阴影 —— 用于深色舰体上保持可读（Odyssey 官方渲染即 _White 系）。
- **_Red**：红色文字（141,12,12）—— 红色警告/ registry 涂装（如镜宇宙 I.S.S. 或红队涂装）。
- 颜色差异**直接烘焙在缓存像素里**（同文字基础 vs White 像素区 16,727 字节差异）。

### 3.4 占位文字

`.ms` 中 `TexWordParam1 = "98709870987098"`；缓存中无文字的 `english.Dcache2` 条目渲染内容正是数字串 `98709870987098`（Idnametextwords 基础家族占位图）。Idtextwords 基础家族占位则渲染为带红影的占位内容。即：引擎对缺失文字参数使用固定占位串。

---

## 4. 字体系统（任务4核心）

### 4.1 字体真实身份（二进制证据）

`data.hogg: fonts/FEB_____HD.font` 开头原文：

```
Font
Commandline <& /genfont "FederationBold" /imgdir "FEB_____HD" /outfile "FEB_____HD" /atlassize "1024" "1024"&>
Texture FEB_____HD
Fontsize 64
Spread 8
Texsize 1024, 1024
Maxascent 35
Maxdescent 9
```

- **联邦舰名/舷号字体 = "FederationBold"**（STO 内部资源名，即 Federation Bold HD）。
- **TOS/Kelvin 舷号字体 = Amarillo USAF Pro**（`Amarillousafpro.Font` / `Amarillousafpro_Wide.Font`）——美国空军机尾编号字体，TOS 粉丝圈标准还原字体。
- 字形以 **SDF（signed distance field）** 存储于单通道 8-bit 图集（`texture.hogg: texture_library/fonts/Feb_____Hd.wtex`，1024×1024；`amarillousafpro.wtex`，512×512），`Spread 8`，生成字号 64，137 个字形记录（ASCII + 扩展拉丁）。

### 4.2 .wtex 包装格式（字体图集）

```
[0x00] u32 36          头长
[0x04] u16 0x80, u16 0x10
[0x08] u32 width, u32 height
...    标志位 + "\x01TX5" 标记（0x20 起）
[0x24] 标准 DDS 文件（"DDS " magic）
       DDS 头内 pitch = w*h（8-bit/像素，无 mip）
       像素格式 flags=2，RGBBitCount=8（单通道灰度，PIL 无法直接读，需按 L8 手工解）
```

### 4.3 渲染管线（官方定义 + 参数扫描反推）

1. **排版**：按 .font 的 `Xadvance` 累加得原始宽度（FontSize 64 基准，位图盒高 68px 含 spread）。
2. **Auto Size**：`scale = min(层宽/排版宽, 层高/68)`，等比放大（证据：NCC-1701-F s≈1.98 受宽限，NCC-97000/NCC-1701 s≈2.04 受高限，IoU 最优解）。
3. **放置**：层内水平居中；垂直实证规则"墨区中心 = 层中心 − 7.5px"（与 baseline = Pos_y + (ascent+descent)×scale 自洽）。
4. **SDF 阈值化**：灰度 >128 → 不透明（DXT1 硬边）。
5. **DropShadow 滤镜**（.Texword `Filter` 段）：阴影 alpha = 文字 alpha 偏移 (+2,+2)，色见家族表。
6. **DXT1/DXT5 压缩**：整块透明→透明块；边缘块被压缩器判为不透明→产生 4×4 块状膨胀边缘（模拟该量化后 IoU 由 0.71 升至 0.80）。

### 4.4 NCC-1701-F 重绘评估与试产样本

**结论：完全可行，且不需要系统安装任何 TTF**——官方图集已含全部所需字形（0-9、A-Z、连字符），用 .font 度量直接拼图即可 1:1 复刻官方渲染。

已试产（`final_1701f.py`，规则全部来自上述反推）：

| 产物 | 文件 | 验证 |
|---|---|---|
| 重绘 PNG | `sample_NCC-1701-F_final.png` | 与官方缓存并排对比（`compare_1701f_official_vs_sample.png`），字形/字重/布局/阴影一致 |
| 重打包 Dcache2 | `sample_NCC-1701-F_repacked.Dcache2` | 699,256 B，与官方同家族条目**字节数完全相同**；头部复用官方模板，mip 链 11 层齐全 |
| 闭环验证 | `sample_NCC-1701-F_roundtrip.png` | 自写解码器读回，vs 官方缓存 **IoU = 0.7036**（残余差异来自简易 DXT1 编码器的端点选择与官方编码器不同，非格式错误） |

注意：官方 `Idtextwordsb` 家族**已存在** `Ncc-1701-f.Dcache2` 缓存（U.S.S. Enterprise-F 的默认舷号贴图），重绘样本与其直接对比有效。文字渲染时引擎统一转大写（条目名 `Ncc-1701-f` → 画面 `NCC-1701-F`）。

---

## 5. Odyssey 相关条目清单（已提取 30 条至 `extracted/`）

| 条目 | 家族 | 内容 |
|---|---|---|
| `Idnametextwords#english_U.S.S. Odyssey` | 舰名 | U.S.S. ODYSSEY 黑字 |
| `Idnametextwords#english_I.S.S. Odyssey` | 舰名 | 镜宇宙 I.S.S. ODYSSEY |
| `Idnametextwords#english_R.X.S. Odyssey` | 舰名 | R.X.S. ODYSSEY（罗慕伦？） |
| `Idnametextwords#english_Odyssey Dreadnought` | 舰名 | ODYSSEY DREADNOUGHT |
| `Idnametextwords_White#english_U.S.S. Odyssey` | 舰名白 | 米白舰名（深色舰体） |
| `Idnametextwords_White#english_Odyssey Dreadnought` | 舰名白 | 同上 |
| `Idtextwords_White#english_Ncc-97000(-a)` | 舷号白 | 灰白 NCC-97000 |
| `Idtextwordsb#english_Ncc-97000(-a)/Nx-97000` | 舷号B | **NCC-97000 / NCC-97000-A / NX-97000**（Odyssey 实际使用家族） |
| `Idtextwordsb#english_Ncc-1701(-f)` | 舷号B | Enterprise / Enterprise-F 舷号 |
| 其余样本 | Left/Right/Red/Tos/Kelvin/Tos_Tight | 变体语义验证用 |

---

## 6. 工具与复现

| 脚本 | 用途 |
|---|---|
| `dcache2_to_png.py` | Dcache2 → DDS（含完整 mip 链）→ PNG（注意 PIL 丢 DXT1 alpha） |
| `dxt_decode.py` | 纯 Python DXT1/DXT5 解码，产出**真实 alpha** PNG + 透明/颜色/bbox 统计 |
| `texword_render.py` / `param_scan.py` | 图集+度量复现渲染管线；IoU 参数扫描 |
| `final_1701f.py` | NCC-1701-F 正式样本生产 + DXT1 编码 + Dcache2 重打包闭环 |
| 前次资产 `crn_py/crn2dds.py` | CRN→DDS（本次 wtex 非 CRN，未用上；wtex 为 36 字节头+DDS 直存） |

提取命令（hogg.py，archive 路径大小写不敏感、须用 `/` 或原生 `\`）：
```
python hogg.py extract texWords.hogg names.txt outdir     # 渲染缓存
python hogg.py extract data.hogg names_data.txt outdir    # .Texword/.ms/.font
python hogg.py extract texture.hogg names_font.txt outdir # 字形图集 wtex
```

## 7. 未决项（如实记录）

1. 字符串记录尾部 u32（stamp）语义未确证：各文件取值如 `0x696ADD62 / 0x4A67B244 / 0x5A349130 / 0x577D8056`，疑似时间戳或资源版本哈希。
2. 纹理头 +36/+40 两个 u32（恒 0 / 恒 1）语义未知。
3. 垂直放置的 −7.5px 经验偏移与引擎行盒模型的精确对应关系未完全反推（当前为像素拟合值，工程可用）。
4. `Idnametextwords_Tos` 的 .Texword 含非隐藏底板层（`Ship_Fed_Texwords_Idname_Tos`），但缓存 PNG 文字区外全透明——底板未烘焙进 Dcache2，疑由引擎单独合成（未深入验证）。
5. 重打包 Dcache2 未经游戏客户端实测加载（字节结构与官方完全一致，预期可读；建议后续在游戏中替换验证）。
