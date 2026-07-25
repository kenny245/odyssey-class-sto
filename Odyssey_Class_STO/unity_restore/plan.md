# Odyssey 级星舰还原 — 执行计划

## 阶段一：环境自检（已完成）
- Blender MCP：127.0.0.1:9876 连通，Blender 5.2.0 LTS ✅
- Unity MCP：127.0.0.1:6400 连通（MCPForUnity stdio 桥，已用引导脚本强制 stdio 传输并自动启动），Unity 6000.3.20f1，Built-in 管线，Standalone (Win/Mac/Linux)，DX12 ✅
  - 已知问题：UPM 进程在缺 ProgramData 的环境下崩溃 → 已用 launch_unity.bat 修复启动；execute_code 工具 CodeDom 编译有 BOM bug，全程避开。
- 素材清点：OBJ×4 / glTF / hull 4 图 / winpods 4 图 / texwords / 线框图 / 工程图纸 / 游戏实拍图，全部在位 ✅

## 阶段二：Blender（委派 coder 子代理：Blender装配师_Odyssey）
1. 导入 glTF（odyssey mode\star_trek_odyssey_class_starship\scene.gltf），对照工程图纸验证左右舷
2. 网格校验：法线朝外 / 重叠顶点 / UV 边界 / 顶点面数比对基准 24,970v/21,978f
3. 材质：Principled BSDF；_D→BaseColor；_Nx→Normal(Non-Color，alpha 为遮罩)；_S→1-x 推导 Roughness（试 2-3 条曲线）；_L→Emission 5.0 起步；winpods 材质；texwords 舷号贴花（不得反字）
4. 三点半柔光+轮廓光，深灰背景，渲染 正上/正侧/45° 三张 1920×1080
5. 与游戏实拍图对比迭代 ≥2 轮（每轮渲染分别存证）
6. 导出 FBX（应用变换，+Y up，贴图可复制到 unity_restore）+ 保存 .blend

## 阶段三：Unity（阶段二完成后委派 coder 子代理：Unity还原师_Odyssey）
1. FBX + PNG 导入 Assets（可用直接拷贝 + .meta + refresh）
2. 贴图导入设置：_Nx→Normal Map；其余 sRGB；_S 转 smoothness；_L→Emission
3. Standard 材质按 Blender 参数挂图，赋对应子网格
4. 场景：冷白主光+暖补光+蓝轮廓光，相机 45° 全身构图，截图×3
5. 保存场景与预制体 Odyssey_Class_EnterpriseF

## 阶段四：验收
- 顶点/面数一致、无破面翻面、UV 正常
- Aztec 装甲分块清晰、自发光点亮、舷号可读不反
- 三方对比图（Blender/Unity/游戏实拍）
- 交付清单绝对路径
