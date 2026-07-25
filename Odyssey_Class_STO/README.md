# Star Trek Online — Odyssey 级星舰 逆向资源包

从本机《Star Trek Online》客户端（Live 服务器版本，piggs 封包）中完整逆向提取的
**Odyssey 级（奥德赛级，进取号 NCC-1701-F 所属级别）星舰**模型与贴图资源。
提取日期：2026-07-23。仅供个人学习与研究使用，资源版权归 Cryptic Studios / 完美世界所有。

## 目录结构

```
Odyssey_Class_STO\
├─ models\                      模型文件
│  ├─ obj\
│  │  ├─ Odyssey_Class_LOD0_high.obj          高模 24,970 顶点 / 21,978 三角面
│  │  ├─ Odyssey_Class_LOD0_high_mirrorX.obj  高模（X 轴镜像修正版）
│  │  ├─ Odyssey_Class_LOD1_low.obj           低模 13,792 顶点 / 10,987 三角面
│  │  └─ Odyssey_Class_LOD1_low_mirrorX.obj   低模（X 轴镜像修正版）
│  ├─ ply\                      同两个 LOD 的 PLY 格式（二进制）
│  ├─ bridge\                   附赠：Odyssey 舰桥内饰 70 个 OBJ 部件
│  └─ odyssey_wireframe_preview.png           模型线框预览图
│
├─ textures\                    贴图文件（PNG 为顶层 mip；dds\ 子目录为含完整 mip 链的 DDS）
│  ├─ hull\        船体材质 4 张（2048×2048）：_D 漫反射 / _L 自发光灯光 / _Nx 法线 / _S 高光
│  ├─ winpods\     舷窗与逃生舱 4 张（1024×1024，同 D/L/Nx/S 四通道）
│  ├─ texwords\    舰名舷号贴花 2 张（含 "NCC-97000" 字样）
│  ├─ referenced\  模型引用的共享材质（Winpods_Type4 ×3、GalaxyClass_Type6b ×3）
│  ├─ ui\          57 张游戏内 UI 图（舰船选择照、商店图标/预览、血条、军衔图标等）
│  └─ bonus\       31 张彩蛋（乌托邦船厂 Odyssey 全套四视图工程图纸、舰徽、
│                            Odyssey 舰桥内饰贴图 29 张）
│
└─ raw\                         全部原始游戏文件（未转换的 .mset/.wtex/.htex）+ manifest.tsv 清单
```

## 使用说明

- **模型镜像问题**：Cryptic 引擎的 mset 模型以镜像方式存储。`obj\` 下同时提供原始导出
  与 `_mirrorX`（X 轴镜像+翻转面序）两个版本；导入 Blender 等软件后如发现左右舷文字/
  细节反了，换用另一个版本或自行沿单轴镜像即可。
- **贴图通道**：_D=Diffuse 漫反射、_Nx=Normal 法线（alpha 通道含额外遮罩数据）、
  _S=Specular 高光、_L=Lights 自发光（引擎/舷窗灯光）。
- 黑色块斑为未使用的 UV 区域（alpha=0），属正常现象。
- 模型与贴图的绑定关系：游戏内通过材质系统把 `Ship_Mat_Fed_Odyssey_Type1_*`
  系列贴图指定到该模型；mset 内默认材质名为 Ship_Fed_GC_Type6b_Nx /
  Ship_Fed_Winpods_Type4 / Ship_Fed_Decals_Type1（见 raw\manifest 与 referenced\）。

## 逆向技术路线（工具链）

1. 自研纯 Python HOGG 解包器（按 Gibbed.Cryptic 开源格式移植）→ 从 bins.hogg /
   texture*.hogg 提取原始文件。
2. 贴图为 Crunch(crnlib)压缩且 STO 魔改了容器（偏移基准+mip 逆序），官方 crunch 与
   Noesis 均无法解码 → 按 crn_decomp.h 移植纯 Python CRN 解码器，自动识别 STO 布局，
   转码为 DDS 后由 Pillow 输出 PNG。
3. 模型用 PlumberTaskForce MSET-Decompiler（.NET Framework 4.8 csc 编译，修补
   DotNetZip 依赖为 BCL DeflateStream）反编译为 OBJ/PLY。
