# STO 官方文件深度逆向计划（v2）

## 背景与现状
- 已还原：OBJ 高模（无材质分组）、2048² 贴图→4K 重制、双端场景
- **丢失的信息**（本计划要找回的）：
  ① mset 原始材质/子网格分组（Hull/Registry/Winpods 官方分面语义）
  ② TexWord 贴花系统定义（舷号/舰名的官方锚点与生成方式）
  ③ _L 自发光 alpha 语义（航行灯闪烁遮罩）与 _S/_Nx 官方用法
  ④ 2023 重制版 Odyssey（如存在于当前客户端）
- 客户端：`D:\steam\steamapps\common\Star Trek Online\Star Trek Online\Live\`（pigss 11 个 hogg 全量 + cache\texWords.hogg 69MB）
- 已有工具（前次工作区 `_odyssey_extract\tools\`，全部实测可用）：
  - `hogg.py`（纯 Python HOGG 解包器，list/extract）
  - `mset_src\MSET-Decompiler-master\`（C# .NET4.6 源码）
  - `C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe`（可编译）
  - 全包清单 `_odyssey_extract\work\*_listing.txt`

## 阶段 A：侦察与小验证（Orchestrator 亲自，快速）
1. `hogg.py list` 核对 texWords.hogg 内容结构（TexWord 资源格式）
2. mset 二进制 strings 扫描：找材质名/贴图名/分组名证据
3. 浏览 MSET-Decompiler 源码结构，确定分组信息是否在格式中、是否被导出器丢弃
4. 用 hogg.py 在 bins/data 清单中搜 Odyssey 材质定义文件（Ship_Mat_Fed_Odyssey*）
5. 搜 2023 重制版线索（新 mset/新材质名/Remaster）

## 阶段 B：三路并行深挖（coder 子代理）
### B1「mset 解析师」
- 用 csc 编译 MSET-Decompiler，反编译 `raw\models\Ships_Fed_Odyssey_Class_01.mset`
- 对比输出 OBJ 与我们现用 OBJ（顶点/面/UV 是否同源同构）
- **核心**：读反编译器源码搞清 mset 格式；若格式含子网格/材质名/层信息而导出器丢弃，用 Python 自写解析器把**逐面所属子网格/材质名**挖出来，产出 face→group 映射表（JSON）
- 顺带：检查 mset 是否含多 LOD、碰撞体、挂点（hardpoint）等额外结构
### B2「TexWord 分析师」
- 用 hogg.py 全量解包 `cache\texWords.hogg` 到工作目录
- 识别 TexWord 资源格式（二进制/XML？字体图集？），找出 Odyssey/Federation 舷号相关定义
- 目标产出：舷号文字的**官方内容、字体、颜色、（如有）锚点/投影定义**
- 产出可替代 texwords 贴图的高清文字资源（如能提取字体/矢量定义，重绘 NCC-97000 / NCC-1701-F 高清贴花）
### B3「材质语义分析师」
- 在 bins/bins2/bins3/data/object hoggs 中定位 Odyssey 材质定义（Ship_Mat_Fed_Odyssey_Type1 等）
- 解析材质文件格式，提取：各贴图槽语义、_L 的 alpha 闪烁遮罩定义、_S 的官方用途、Winpods 与船壳的关系（何时/如何应用）、Type6/Odyssey(2023) 材质是否存在
- 产出：官方材质组成说明书（Markdown）

## 阶段 C：整合应用（视 B 组成果）
- 用 B1 的 face→group 映射：修正 Blender 材质分组（Registry/Winpods 官方归位）
- 用 B2 的 TexWord 成果：舷号按官方定义重做（锚点/内容/字体）
- 用 B3 的语义说明：校正 _L/_S 用法（如有错误）
- 若发现 2023 重制版资源：评估是否提取并替换升级
- 双端重渲 + 与官方图三方对比

## 阶段 D：交付
- 逆向发现报告（格式文档化：mset 结构、TexWord 结构、材质结构）
- 更新后的工程文件与渲染验证
- 可复用工具沉淀到 `_odyssey_extract\tools\` 或 unity_restore

## 约束
- 只读客户端文件；所有产出写入 `D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore\` 或 `_odyssey_extract\work\`
- 每步失败原样报错；逆向结论必须有二进制/官方图双重证据，禁止猜测当结论
