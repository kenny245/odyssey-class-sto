# Yorktown 级舰桥

本包提取自《Star Trek Online》Live 客户端 `ST.374.20261101a.22`（修订号 90051）。游戏地图为 `Fed_Yorktown_01_Bridge`，舰桥专属模型为 `Yorktown_Bridge_01.mset`。[官方舰桥介绍](https://www.arcgames.com/en/corp-news/detail/11556303-three-new-starship-bridges%21)

**在 Blender 中查看舰桥**

下载并打开 [Yorktown_Bridge.blend](Yorktown_Bridge.blend)。场景内嵌所用贴图，已用 Blender 5.2 打开并渲染。舰桥主体、座椅、控制台、舱门和涡轮升降机按游戏地图里的 544 条静态实例记录布置，共用 107 种网格。

![从舰长席后方看向主屏幕的 Blender 渲染](Yorktown_Bridge_preview.png)

场景保留了每个实例的游戏模型名、地图单元和记录序号。Blender 中的屏幕显示静态画面，着色和照明为便于查看所作的近似。相机和预览灯光在独立集合中。游戏内的舰桥选取画面可供对照。[游戏内预览图](textures/ui/Fed_Yorktown_01_Bridge.png)

## 提取内容

| 资源 | 数量 | 位置 |
| --- | ---: | --- |
| Yorktown 专属 OBJ | 225 | [舰桥模型](models/bridge)，含 123 个命名部件的各级细节与碰撞网格 |
| 舰桥引用的星际舰队共享 OBJ | 72 | [共享模型](models/shared)，包括座椅、舱门、走廊构件、标识和涡轮升降机 |
| 表面贴图 PNG | 102 | [材质贴图](textures/surfaces)，包括地毯、金属、座椅、LCARS 屏幕及动画图集 |
| 舰桥界面 PNG | 7 | [界面图](textures/ui)，包括舰桥选取图、5 张对话背景和通信视窗边框 |
| 原始 MSET | 7 | [模型容器](raw/models)，包括专属模型和 6 个共享容器 |
| 原始 WTEX 与 HTEX | 184 | [原始纹理](raw/textures)，保留各自的 mip 层和通道 |
| 原始地图文件 | 24 | [地图数据](raw/map)，包括场景实例、依赖、漫反射与镜面探针、地图快照 |

编辑单件模型时，从 [舰桥 LOD0](models/bridge/LOD0) 或 [共享 LOD0](models/shared/LOD0) 选择 OBJ，保持文件与 `models/materials.mtl`、`textures/` 的相对位置。碰撞体位于 [collision](models/bridge/collision)。原始 MSET 还含有其他细节层级和可切换部件，因此单件模型清单比 Blender 场景使用的网格多。

## 来源与核验

模型来自 `bins.hogg`，使用本仓库的 MSET-Decompiler 导出。每个 OBJ 的顶点数、三角面数和按面划分的材质组均已与 MSET 记录核对。场景位置和材质替换读取自 `World_Default_Entries.Hogg`，模型名通过同一地图的 `world_cells_shared.info` 解析。[模型清单](models.tsv) · [原始实例坐标与材质替换](placements.json)

贴图来自 `texture.hogg`、`texture2.hogg` 和 `texture3.hogg`。PNG 取本机可用的最高分辨率层，保留原始通道。部分漫反射图的 Alpha 是材质遮罩，查看底色时应单独看 RGB。材质表列出了模型与地图中的材质名、关联贴图，以及静态预览采用的底色和自发光贴图。[贴图清单与尺寸](textures.tsv) · [材质对应表](materials.tsv)

原始文件清单记录了每个文件的来源封包、客户端内部路径、提取字节数和 SHA-256，可用同版本客户端核对。[原始文件清单](manifest.tsv)

游戏美术资产及相关商标归各自权利人所有。
