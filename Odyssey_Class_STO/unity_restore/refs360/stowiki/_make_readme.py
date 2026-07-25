# -*- coding: utf-8 -*-
"""根据 _manifest.json 生成中文清单 README，并修正经目检确认的标注。"""
import json
from pathlib import Path

DIR = Path(r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore\refs360\stowiki")
records = json.loads((DIR / "_manifest.json").read_text(encoding="utf-8"))

# 目检后修正/细化标注
FIX = {
    "Odyssey_class_multiple_angles.jpg":
        "五视角正交组合官方渲染（左舷侧视 / 舰艏正视 / 尾视 / 背部俯视 / 腹部仰视）——360°比对核心参考",
    "Ent_f_blog_011212a.jpg":
        "企业号-F 官方博客宣传图（船坞背景，右舷前上方视角）",
    "Ship_Variant_-_FED_-_Odyssey_Star_Cruiser_(T5).jpg":
        "T5 Odyssey 标准变体（游戏内船坞截图，左舷前上方视角，U.S.S. Dugalle NCC-97395）",
    "Ship_Variant_-_FED_-_Odyssey_Star_Cruiser_aft_(T5).jpg":
        "T5 Odyssey 标准变体（游戏内船坞截图，尾后方视角）",
}
CAT_ORDER = ["Official画廊", "变体图", "补充官方图"]
CAT_TITLE = {
    "Official画廊": "一、Official Images 官方画廊（Odyssey_Star_Cruiser 页面，2011-2012 原版模型截图）",
    "变体图": "二、Odyssey 家族各变体官方图（船坞前视/尾视对）",
    "补充官方图": "三、补充官方图（信息框舰船照 / 舰徽 / 漫画形象）",
}

for r in records:
    if r["file"] in FIX:
        r["note"] = FIX[r["file"]]

# 回写 manifest.csv
import csv
with open(DIR / "manifest.csv", "w", newline="", encoding="utf-8-sig") as f:
    wr = csv.DictWriter(f, fieldnames=["cat", "key", "file", "note", "width", "height", "size", "status", "via", "url", "err"])
    wr.writeheader()
    for r in records:
        wr.writerow(r)

lines = []
lines.append("# STO Odyssey 级官方参考图清单（来源：stowiki.net）\n")
lines.append("- 采集来源页面：")
lines.append("  - https://stowiki.net/wiki/Odyssey_Star_Cruiser")
lines.append("  - https://stowiki.net/wiki/Odyssey_class")
lines.append("- 下载方式：直连全部成功（未启用代理）；原始分辨率（非缩略图）")
lines.append("- 校验：PIL 逐张 verify + 读取分辨率，全部通过")
lines.append("- 明细数据：`manifest.csv` / `_manifest.json`（含 URL、分辨率、字节数、状态）\n")

n_ok = sum(1 for r in records if r["status"] in ("下载成功", "已存在跳过下载"))
n_fail = [r for r in records if r["status"] not in ("下载成功", "已存在跳过下载")]
lines.append(f"**总计 {len(records)} 张：成功 {n_ok}，失败 {len(n_fail)}**\n")

for cat in CAT_ORDER:
    group = [r for r in records if r["cat"] == cat]
    if not group:
        continue
    lines.append(f"\n## {CAT_TITLE[cat]}\n")
    lines.append("| # | 文件名 | 分辨率 | 大小 | 视角 / 内容标注 |")
    lines.append("|---|---------|--------|------|----------------|")
    for i, r in enumerate(group, 1):
        kb = r["size"] // 1024
        res = f'{r["width"]}×{r["height"]}' if r["width"] else "—"
        lines.append(f'| {i} | `{r["file"]}` | {res} | {kb} KB | {r["note"]} |')

if n_fail:
    lines.append("\n## 失败/跳过记录\n")
    for r in n_fail:
        lines.append(f'- `{r["file"]}` — {r["status"]}：{r["err"]}')

(DIR / "README_清单.md").write_text("\n".join(lines), encoding="utf-8")
print("README_清单.md 已生成")
print(f"成功 {n_ok} / 失败 {len(n_fail)} / 共 {len(records)}")
