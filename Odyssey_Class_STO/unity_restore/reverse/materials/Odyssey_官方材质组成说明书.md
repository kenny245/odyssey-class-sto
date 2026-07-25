# Odyssey 级星舰 官方材质组成说明书（逆向还原）

> 数据来源：STO 当前客户端 `Star Trek Online/Live/piggs/`（只读提取）。
> 全部结论均附二进制偏移或贴图目检证据；未验证项明确标注。
> 整理：B3 材质语义分析师　日期：2026-07-24

---

## 0. 总览：Odyssey 船体使用两套世代材质

| 世代 | 船体（Hull） | 窗舱（Winpods） | 贴花（Decals） | 证据 |
|---|---|---|---|---|
| 2013 原版（geo 内建 texword 默认） | `Ship_Fed_Gc_Type6b_Nx`（银河级 Type6 家族共享贴图） | `Ship_Fed_Winpods_Type4` | `Ship_Fed_Decals_Type1`（LOD1 别名 `…Type1x`） | mset 内 texword 表 @376544 / @600669 / @1004517 |
| 2023 重制（Enterprise-F，服装材质覆盖） | `Ship_Mat_Fed_Odyssey_Type1`（专属 2048² 贴图） | `Ship_Fed_Winpods_Typeodyssey` | 沿用 Decalmap 体系（未发现有 Odyssey 专属贴花贴图） | Materials.bin @4541572 / @4576352；时间戳 2023-05 |

关键架构结论（二进制证据）：

1. **船模几何只有一份**：`bin\geobin\ol\e\1\S\F\O\Ships_Fed_Odyssey_Class_01.mset`，hogg 时间戳 **2023-07-05**（重制期重新导出，texword 引用保持旧名）。
2. **texword → 材质**：mset 内每个模型挂 3 个 texword（见 §3），与 `Materials.bin` 中同名 `.Material` 对应。
3. **官方材质定义编译存放于** `bin\Materials.bin`（17.5 MB，21 762 个 .Material 条目）与 `bin\CostumeMaterial.bin`（3.4 MB，.Cmat 服装材质覆盖）；**客户端内不存在 .mat / XML 文本材质文件**（搜索范围见 §7）。
4. **依赖表** `bin\MaterialDepsOLSlow.bin` @609754 明确列出：
   `…/Ships/Fed/Odyssey/Ships_Fed_Odyssey_Class_01.Geo2 → Ship_Fed_Gc_Type6b_Nx, Ship_Fed_Winpods_Type4, Ship_Fed_Decals_Type1`（无 Type1x）。
   同一三件套也是 Armitage / Avenger / Bellerophon 等 2409 时代联邦船的共用配置（同文件多处记录）。

---

## 1. 材质记录逐项解析（Materials.bin 原始记录）

记录结构（十六进制实证）：`[u16 路径长][路径.Material][00 00][u16 名长][材质名][00][u16 长 贴图/模板字符串…]`，无计数前缀，以下一条 `.Material` 路径结束。

### 1.1 船壳 `Ship_Fed_Gc_Type6b_Nx`（2013 默认）

- 记录 @4527920：**仅路径+名称，0 条内联贴图**（同型 `_Lightened` @4528020 亦然；`_Off` @4528140 含 1 张贴图 `Ship_Fed_Galaxyclass_Type6b_Off_D`）。
- 对比同族 `Ship_Fed_Gc_Type6v_Nx` @4528320：内联贴图 `[Type6v2_D, Type6v2_L, Type6v_Nx]`，证明该格式确实内联贴图——Type6b_Nx 的"空记录"是真实数据而非解析遗漏。
- 推论（标注为**推论**）：基础材质的贴图绑定走贴图材质条目 `Materials/Costumes/Ships/Fed/Galaxyclass/Ship_Fed_Galaxyclass_Type6b_D.Material`（Files1 列表 @4520760 起）与服装 `.Cmat` 覆盖链；`MaterialDepsCLSlow.bin` 中 Fc4 船体 geo 依赖直接出现 `Ship_Fed_Galaxyclass_Type6b_D`。
- **着色器语义（强证据）**：材质索引区（@14.8M）中 `Ship_Fed_Gc_Type6b_Nx` 条目指针 0x3aace0 指向名为 **`Nicktest_Lumi_Vertex_Blend`** 的着色器图（@3845390 起），顺序解析出以下节点（全部二进制原文）：
  - `Lumi_Oscillator_Blink_Color1` —— 闪烁振荡器（航行灯/频闪驱动）
  - `Diffusemap` 引脚注释原文：**`Alpha = Lumi Height Mask`** —— _D alpha = 发光高度混合遮罩
  - `Lumi_Diffuse_Multiply`、`Heightmapblend Lumi`、`Color0 Lumi`（注释 "Vertex Color"）、`Lumi_Color_Lerp`、`Lumi_Color_Whites` —— 顶点色驱动的发光混合系统
  - `Spec_Colormap`、`Normalmap Texturenormaldxt5nm`、`Reflectionsampler`
- 贴图实体（texture3.hogg，2013 时间戳）：
  - `Ship_Fed_Galaxyclass_Type6b_D.wtex/.htex`（512/1024，漫反射；alpha=高度遮罩，目检为全幅灰度舱板图）
  - 共享族贴图：`Ship_Fed_Galaxyclass_Type6_L/_N/_Nx/_S`（_N 512² 未压缩 DDS，_L alpha 含闪烁遮罩，见 §5）
  - `Ship_Fed_Galaxyclass_Type6b_Off_D`（"灯光熄灭"变体）

### 1.2 贴花 `Ship_Fed_Decals_Type1` / 别名 `Type1x`

记录 @4496936（逐字节证据）：

```
Materials/Costumes/Ships/Fed/Decals/Ship_Fed_Decals_Type1.Material
  名称     Ship_Fed_Decals_Type1
  模板     Ship_Decals_Master_Template
  选项     Luminosity
  贴图槽   Ship_Fed_Decalmap_01_L      ← 发光
           Ship_Fed_Decalmap_01_N      ← 法线
           Ship_Fed_Decalmap_01        ← 漫反射（无后缀即 _D）
```

- 损坏变体 `Ship_Fed_Decals_Type1_Damage` @4497144：模板 `Ship_Decals_Master_Template_Damage_Vertex_Blend_01`，参数串 `Detailmap_Tint_Color, Detailmap_Texscrollscale, Detailmap, Detail_Blend, Alpha_Blend, Blendmap, Blendmap_Texscrollscale`。
- **`Ship_Fed_Decals_Type1x` 在全部客户端材质库中不存在**（Materials.bin / CostumeMaterial.bin / texWords.bin 精确搜索均 0 命中）；它只出现在 Odyssey mset 的 LOD1 texword 表 @600716。**结论：Type1x 是未解析别名，运行时依赖表（MaterialDepsOLSlow）只登记 Type1；还原时全部贴花面用 Type1 即可。**
- 贴图目检（`Ship_Fed_Decalmap_01` 512²）：星际舰队三角徽章多色变体（黄/红/镜像）、UFP 文字条 "STARSHIP UNITED FEDERATION OF PLANETS"、红蓝饰带；`_N` 为 256² 纯平法线（全图 ≈128,128,255）；`_L` 仅个别像素非黑。

### 1.3 窗舱 `Ship_Fed_Winpods_Type4` 全套

| 材质记录 @ | 内联贴图（原始顺序） | 贴图实体（texture3） | 时间戳 |
|---|---|---|---|
| `…Winpods/Ship_Fed_Winpods_Type4.Material` @4569132 | `_D, _L, _N` | D 512² DXT5、L 512²、N 256² | 2013-04/05 |
| `…Type4_Off.Material` @4569312 | （无内联贴图） | — | — |
| `…Type4_Spot.Material` @4569416 | `Spot_N, Spot_L, Spot_D` | D/L 512²、N 256² | 2016-11 |
| `…Type4_Spot_Mirror_Red.Material` @4569620 | `Red_N, Red_D` | D 512²、N 256² | — |
| `…Type4_Spot_Mirror_Yellow.Material` @4569836 | `Yellow_D` | D 512²（共用 Red 的 N） | — |

目检：Type4_D = 多排舷窗框图形 + 右下角一大片**实心暖白区**（均匀发光窗采样区）；Spot 变体含白色聚光灯罩形（spotlight 透镜遮罩）与红/黄镜像宇宙配色排。

### 1.4 2023 重制材质（当前客户端已实装）

- `Materials/Costumes/Ships/Fed/Odyssey/Ship_Mat_Fed_Odyssey_Type1.Material` @4541572：
  贴图槽顺序 **`Type1_D, Type1_Nx, Type1_S, Type1_L`**（另有 `_Mirror_Red` 变体记录，仅名称）。
- `Materials/Costumes/Ships/Fed/Winpods/Ship_Fed_Winpods_Typeodyssey.Material` @4576352：
  贴图槽 `Typeodyssey_D, _L, _Nx, _S`（记录末尾另有 `…_SM` 字符串）。
- 服装覆盖链（CostumeMaterial.bin，.Cmat = {名称, 路径, ID "M.xxxxxx"}）：
  `Ship_Mat_Fed_Odyssey_Type1.Cmat`（Defs/.../Ship_Fed/）、`…_Type1_Fb3`、`…_Type1_Mirror_Red`、`Ship_Mat_Fed_Odyssey_Type1_And_Ae1`（Ship_Ae1）、`Ship_Fed_Winpods_Typeodyssey.Cmat`（Ship_Fed_Winpods）。
- 贴图实体与目检（htex 高分辨率版）：
  - `Ship_Mat_Fed_Odyssey_Type1_D` **2048²**：白色新一代舱板；alpha = 全幅舱板高度/混合遮罩（与 `Alpha = Lumi Height Mask` 语义一致）
  - `_L` 2048²：仅 曲速引擎巴萨德蓝环、红/绿航行灯、引擎格栅红蓝发光区 非黑；**alpha 见 §5**
  - `_Nx` / `_S` 2048²；`Ship_Fed_Winpods_TypeOdyssey_*` 1024²（D=深色窗框排，S=斑斓高光噪声）
  - 时间戳：船壳套 **2023-05-16**，Winpods 套 **2023-05-31**（hogg 记录）

---

## 2. mset 内的 texword 引用（几何侧证据）

`Ships_Fed_Odyssey_Class_01.mset` 含 3 张 texword 表，格式 `[u16 计数=3][u8 长+字符串]×3`：

| 表偏移 | 归属 | 内容 |
|---|---|---|
| @376544 | LOD0（24 970 顶点 / 21 978 面，模型结构 @286） | GC_Type6b_Nx, Winpods_Type4, Decals_Type1 |
| @600669 | LOD1（13 792 顶点 / 10 987 面，模型结构 @376603） | GC_Type6b_Nx, Winpods_Type4, **Decals_Type1x** |
| @1004517 | 文件尾第三表（_00 简化模型） | GC_Type6b_Nx, Winpods_Type4, Decals_Type1 |

## 3. 面级材质分组（LOD0，21,978 三角面）

mset 面按材质连续分组（OBJ 面序 = mset 面序，已用 UV/三维分布验证）：

| 面范围 | 面数 | 材质 | 验证 |
|---|---|---|---|
| 0 – 20 878 | 20 879 | 船壳 `GC_Type6b_Nx` | UV 大幅平铺（\|u\|≤5.2），全船壳体 |
| 20 879 – 21 427 | **549** | 窗舱 `Winpods_Type4` | UV 集中于 u 0.0386–0.0479 / v 0.577–0.602（≈单点），该处 `_L` = 暖黄 (117,103,79)——每个小舷窗面片采样同一"均匀发光窗"像素区；三维上为 ~25 簇分布全船（俯视图见 inspect/tailgroups_topview.png） |
| 21 428 – 21 977 | **550** | 贴花 `Decals_Type1(x)` | UV 落入 Decalmap 文字/徽章区（采样 (0.1,0.7) = 红色三角徽 alpha 255）；三维聚集于碟部前缘两侧与引擎上表面（注册号/舰名位置） |

## 4. Winpods Type4 与船壳的配套关系（任务 4 结论）

- **Winpods 是独立于船壳的"悬浮窗片"层**：549 面（≈274 个舷窗 quad）覆盖船壳之上，采样 winpods 贴图的均匀发光像素区，产生全船暖色舷窗灯光；船壳本体不含舷窗贴图。
- 配套规则：船壳面组用 `GC_Type6b_Nx`（2023 覆盖为 `Ship_Mat_Fed_Odyssey_Type1`），舷窗面组用 `Winpods_Type4`（2023 覆盖为 `Winpods_Typeodyssey`），注册号/徽章面组用 `Decals_Type1`。
- **2023 注意**：`Winpods_TypeOdyssey_L` 的发光带布局与旧 Type4 不同（亮区 y 0.447–0.714），旧窗片 UV (0.04,0.60) 在新 _L 上为黑——即 2023 重制的舷窗发光走新 UV/新窗片（同一 mset 2023-07 重导出），直接用旧窗片 UV 配新 _L 会不亮，需以新贴图亮区重映射或按官方图重排。**（此条为贴图布局对比推论，几何侧 UV 未变已在同一 mset 中确认。）**

## 5. `_L` alpha 闪烁遮罩语义（直接证据）

1. 着色器图含 `Lumi_Oscillator_Blink_Color1` 节点（Materials.bin @3845304 字符串原文）。
2. `_L` alpha 通道统计（Python 像素级）：
   - `Ship_Mat_Fed_Odyssey_Type1_L`（2048²）：非零 alpha 仅 2,927 像素，包围盒 x 0.2393–0.3062 / y 0.7832–0.8159；
   - `Ship_Fed_GalaxyClass_Type6_L`（1024²）：1,008 像素（值=255），包围盒几乎相同（x 0.2363–0.3057 / y 0.7812–0.8154）——两代贴图共用同一 UV 语义布局。
3. 该区域 RGB 目检（inspect/…_blinkregion.png）：**左红右绿航行灯 + 一条白色频闪条**。
4. 结论：**_L alpha = 闪烁遮罩**。alpha>0 的发光像素（航行灯/频闪灯）由 Lumi_Oscillator_Blink 驱动做周期闪烁；alpha=0 的发光像素（巴萨德、引擎格栅、舷窗）常亮。`_D` alpha 则是全幅"发光高度混合遮罩"（舱板高度图，供顶点色发光混合，非闪烁）。

## 6. 2023 重制核查结论（任务 3）

**当前客户端包含 2023 重制资源，证据链：**

- Odyssey 专属船壳材质 `Ship_Mat_Fed_Odyssey_Type1_{D,Nx,S,L}`：hogg 时间戳 **2023-05-16**（与《皮卡德》S3 / Enterprise-F 上线节点吻合）；
- `Ship_Fed_Winpods_TypeOdyssey_*`：2023-05-31；
- 船模 mset：2023-07-05 重新导出（几何沿用，texword 名不变）；
- 服装材质定义 `Ship_Mat_Fed_Odyssey_Type1*.Cmat`、`Ship_Fed_Winpods_Typeodyssey.Cmat` 存在于 CostumeMaterial.bin；
- 旁证：UI 背景含 `…_Enterprise_F_01..06.wtex`；`Geo_Ship_Fed_Fb2_*decals_Type1_2023.mset` 等 2023 贴花 geo 存在。
- 未发现以 "remaster" 命名的新船模/geo；重制 = **同 geo + 新贴图 + .Cmat 覆盖**。

## 7. 材质定义文件搜索范围与结论（任务 2 简化版）

| 搜索位置 | 结果 |
|---|---|
| bins.hogg（55,498 条目清单） | 命中并解析：`bin\Materials.bin`（17.5 MB，21,762 材质记录）、`bin\CostumeMaterial.bin`（3.4 MB，.Cmat 覆盖）、`bin\MaterialDepsCLSlow.bin` / `MaterialDepsOLSlow.bin`（geo→材质/贴图依赖）、`bin\MaterialProfileData.bin`、`bin\texWords.bin`（仅 UI 文字词，无本目标） |
| data.hogg（19,484 条目清单） | 无船体材质定义；仅着色器档案（`shaders\D3D\D3D11.MaterialProfile`、`.phl/.op/.hlsl`）与动态文字 .Texword |
| texture/texture2/texture3.hogg | 仅 .wtex/.htex 贴图（本任务全部命中于 texture3） |
| bins2 / bins3 / object / dynamic / character.hogg | **均为 65,630 字节空壳**（文件头一致，0 文件列出）——当前客户端内容全部并入 bins.hogg(9.6 GB)/data/sound/texture 系 |
| `Ship_Mat_Fed_Odyssey*` / `*.mat` / XML 材质描述 | 文本形态不存在；官方定义即上述编译 bin（已按记录级解析） |

## 8. 交付物清单（本目录）

- `png/`（26 张，512²）与 `png_hi/`（12 张，1024²/2048²）：CRN/DXT5 解码贴图；`wtex/`、`htex/` 为原始提取件
- `inspect/`：目检拼图（sheet_hull_D / sheet_winpods / sheet_decals / sheet_hull_SNx）、_L 与 _D alpha 通道图、闪烁区放大图、窗舱/贴花面组三维分布图（tailgroups_topview.png）
- `material_records.json` / `cmat_records.json`：Materials.bin / CostumeMaterial.bin 记录级提取原文
- 本说明书：`Odyssey_官方材质组成说明书.md`
