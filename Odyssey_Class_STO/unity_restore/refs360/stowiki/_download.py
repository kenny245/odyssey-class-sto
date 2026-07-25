# -*- coding: utf-8 -*-
"""批量下载 stowiki Odyssey 官方图，PIL 验证并记录分辨率。失败重试2次后换代理，仍失败记录跳过。"""
import json, time, urllib.request, urllib.parse, urllib.error, csv
from pathlib import Path
from PIL import Image

DIR = Path(r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore\refs360\stowiki")
PROXY = "http://127.0.0.1:7890"
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) KimiWork-RefCollector/1.0"
TIMEOUT = 45

links = json.loads((DIR / "_links.json").read_text(encoding="utf-8"))

# 视角/内容中文标注（基于官方 caption 与文件名）
GALLERY_CN = {
    "Ent_f_blog_011212a.jpg": "企业号-F 官方博客宣传图（右舷前侧视角）",
    "Odyssey_class_multiple_angles.jpg": "多角度组合官方渲染图（前/后/侧/俯多视角）",
    "Odyssey_bridge.jpg": "舰桥内部场景",
    "Odyssey_class_1.jpg": "深空场景",
    "Odyssey_class_2.jpg": "深空场景",
    "Odyssey_class_3.jpg": "火星轨道场景",
    "Odyssey_class_4.jpg": "火星船坞（干船坞）场景",
    "Odyssey_class_5.jpg": "地球轨道场景",
    "Odyssey_class_6.jpg": "火星轨道场景",
    "Odyssey_class_7.jpg": "地球空间站（Earth Spacedock）场景",
    "Odyssey_class_8.jpg": "乌托邦平原舰队船厂（Utopia Planitia）场景",
    "Odyssey_class_9.jpg": "深空场景",
    "Odyssey_class_10.jpg": "深空场景",
    "USS_Odyssey.jpg": "原型舰 U.S.S. Odyssey 试航（侧视）",
    "WIP1.jpg": "辅助艇/舰载艇 2011 WIP 开发截图",
    "WIP2.jpg": "碟部（人字形/V形）分离模式 2011 WIP 开发截图",
    "Odyssey_Star_Cruiser_-_Assimilated_Borg_Technology.png": " assimilated Borg 套装 2016 版模型截图",
}
VARIANT_CN = {
    "Odyssey_T5": "T5 Odyssey 星际巡洋舰 标准变体（前侧视）",
    "Odyssey_T5_aft": "T5 Odyssey 星际巡洋舰 标准变体（尾视）",
    "Odyssey_Aquarius_T5": "T5 Odyssey-Aquarius 变体（前侧视）",
    "Odyssey_Aquarius_T5_aft": "T5 Odyssey-Aquarius 变体（尾视）",
    "Sojourner_T6": "T6 Sojourner 作战星际巡洋舰变体（前侧视）",
    "Sojourner_T6_aft": "T6 Sojourner 作战星际巡洋舰变体（尾视）",
    "Yorktown_T6": "T6 Yorktown 科学星际巡洋舰变体（前侧视）",
    "Yorktown_T6_aft": "T6 Yorktown 科学星际巡洋舰变体（尾视）",
    "Yorktown_Mirror": "镜像宇宙 Yorktown 星际巡洋舰变体（前侧视）",
    "Yorktown_Mirror_aft": "镜像宇宙 Yorktown 星际巡洋舰变体（尾视）",
    "Endeavour_T6": "T6 Endeavour 战术星际巡洋舰变体（前侧视）",
    "Endeavour_T6_aft": "T6 Endeavour 战术星际巡洋舰变体（尾视）",
    "Lexington_T6": "T6 Lexington 无畏巡洋舰变体（前侧视）",
    "Lexington_T6_aft": "T6 Lexington 无畏巡洋舰变体（尾视）",
    "Lexington_Mirror": "镜像宇宙 Lexington 无畏巡洋舰变体（前侧视）",
    "Lexington_Mirror_aft": "镜像宇宙 Lexington 无畏巡洋舰变体（尾视）",
    "Verity_T6": "T6 Verity 指挥无畏巡洋舰变体（前侧视）",
    "Verity_T6_aft": "T6 Verity 指挥无畏巡洋舰变体（尾视）",
}
EXTRA_CN = {
    "Shipshot_Cruiser_Odessey": "官方舰船档案照（右舷正视渲染，信息框用图）",
    "Fed_Ship_Odyssey": "官方舰船照 Odyssey（游戏内渲染）",
    "Fed_Ship_Fleet_Odyssey": "官方舰船照 舰队版 Odyssey 其一",
    "Fed_Ship_Fleet_Odyssey_2": "官方舰船照 舰队版 Odyssey 其二",
    "Verity_comic": "U.S.S. Verity（《皮卡德》前传漫画形象）",
    "Ody_patch": "Odyssey 级舰徽/任务补丁",
}

def build_opener(use_proxy: bool):
    if use_proxy:
        return urllib.request.build_opener(urllib.request.ProxyHandler({"http": PROXY, "https": PROXY}))
    return urllib.request.build_opener(urllib.request.ProxyHandler({}))

def fetch(url: str):
    """直连2次 -> 代理2次。返回 (bytes|None, via, attempts)"""
    attempts = []
    for use_proxy in (False, True):
        for i in range(2):
            tag = ("代理" if use_proxy else "直连") + f"#{i+1}"
            try:
                req = urllib.request.Request(url, headers={"User-Agent": UA})
                with build_opener(use_proxy).open(req, timeout=TIMEOUT) as r:
                    data = r.read()
                if len(data) > 500:  # 过短多半是错误页
                    return data, ("proxy" if use_proxy else "direct"), tag
                attempts.append(f"{tag}:响应过短({len(data)}B)")
            except Exception as e:
                attempts.append(f"{tag}:{type(e).__name__} {str(e)[:80]}")
            time.sleep(1.5)
    return None, None, "; ".join(attempts)

records = []
todo = []
for g in links["gallery"]:
    fn = urllib.parse.unquote(g["url"].split("/")[-1])
    todo.append({"cat": "Official画廊", "key": fn, "url": g["url"], "file": fn,
                 "note": GALLERY_CN.get(fn, g.get("caption", ""))})
for v in links["variants"]:
    fn = urllib.parse.unquote(v["url"].split("/")[-1])
    todo.append({"cat": "变体图", "key": v["key"], "url": v["url"], "file": fn,
                 "note": VARIANT_CN.get(v["key"], "")})
for e in links["extra"]:
    fn = urllib.parse.unquote(e["url"].split("/")[-1])
    todo.append({"cat": "补充官方图", "key": e["key"], "url": e["url"], "file": fn,
                 "note": EXTRA_CN.get(e["key"], "")})

print(f"待下载: {len(todo)} 张")
ok_n = fail_n = 0
for i, item in enumerate(todo, 1):
    dest = DIR / item["file"]
    if dest.exists() and dest.stat().st_size > 500:
        data_status, via, att = "已存在跳过下载", "cache", ""
    else:
        data, via, att = fetch(item["url"])
        if data is None:
            records.append({**item, "status": "失败跳过", "via": "", "size": 0,
                            "width": "", "height": "", "err": att})
            fail_n += 1
            print(f"[{i}/{len(todo)}] 失败 {item['file']} :: {att[:120]}")
            continue
        dest.write_bytes(data)
        data_status, att = "下载成功", ""
    # PIL 验证
    try:
        with Image.open(dest) as im:
            im.verify()
        with Image.open(dest) as im:
            w, h = im.size
        records.append({**item, "status": data_status, "via": via, "size": dest.stat().st_size,
                        "width": w, "height": h, "err": att})
        ok_n += 1
        print(f"[{i}/{len(todo)}] OK {item['file']} {w}x{h} {dest.stat().st_size//1024}KB ({via})")
    except Exception as e:
        records.append({**item, "status": "下载但校验失败", "via": via, "size": dest.stat().st_size,
                        "width": "", "height": "", "err": f"PIL:{e}"})
        fail_n += 1
        print(f"[{i}/{len(todo)}] 校验失败 {item['file']} :: {e}")
    time.sleep(0.6)

# 写 manifest
with open(DIR / "manifest.csv", "w", newline="", encoding="utf-8-sig") as f:
    wr = csv.DictWriter(f, fieldnames=["cat", "key", "file", "note", "width", "height", "size", "status", "via", "url", "err"])
    wr.writeheader()
    for r in records:
        wr.writerow(r)
(DIR / "_manifest.json").write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"\n完成: 成功 {ok_n} / 失败 {fail_n} / 共 {len(todo)}")
