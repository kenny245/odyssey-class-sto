# -*- coding: utf-8 -*-
"""STO fandom wiki Odyssey 级官方图批量下载器 (curl 版)
直连失败重试 2 次 -> 换代理 127.0.0.1:7890 -> 仍失败记录跳过
"""
import json, os, subprocess, sys, time, urllib.parse

BASE = "https://sto.fandom.com/wiki/Special:FilePath/"
OUT = os.path.dirname(os.path.abspath(__file__))
PROXY = "http://127.0.0.1:7890"
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36")

FILES = [
    # --- Odyssey Star Cruiser 页: 概念/官方渲染 1~10 + 多角度 ---
    *[(f"Odyssey class {i}.jpg", f"Odyssey_class_{i}", "concept") for i in range(1, 11)],
    ("Odyssey class multiple angles.jpg", "Odyssey_class_multiple_angles", "concept"),
    # --- Ship Variant 系列 (用户指定) ---
    ("Ship Variant - FED - Odyssey Star Cruiser (T5).jpg",          "Ship_Variant_-_FED_-_Odyssey_Star_Cruiser_(T5)", "ship_variant"),
    ("Ship Variant - FED - Odyssey Star Cruiser aft (T5).jpg",      "Ship_Variant_-_FED_-_Odyssey_Star_Cruiser_aft_(T5)", "ship_variant"),
    ("Ship Variant - FED - Odyssey Star Cruiser Aquarius (T5).jpg", "Ship_Variant_-_FED_-_Odyssey_Star_Cruiser_Aquarius_(T5)", "ship_variant"),
    ("Ship Variant - FED - Odyssey Star Cruiser Aquarius aft (T5).jpg", "Ship_Variant_-_FED_-_Odyssey_Star_Cruiser_Aquarius_aft_(T5)", "ship_variant"),
    ("Ship Variant - FED - Sojourner Operations Star Cruiser (T6).jpg",     "Ship_Variant_-_FED_-_Sojourner_Operations_Star_Cruiser_(T6)", "ship_variant"),
    ("Ship Variant - FED - Sojourner Operations Star Cruiser aft (T6).jpg", "Ship_Variant_-_FED_-_Sojourner_Operations_Star_Cruiser_aft_(T6)", "ship_variant"),
    ("Ship Variant - FED - Yorktown Science Star Cruiser (T6).png",     "Ship_Variant_-_FED_-_Yorktown_Science_Star_Cruiser_(T6)", "ship_variant"),
    ("Ship Variant - FED - Yorktown Science Star Cruiser aft (T6).png", "Ship_Variant_-_FED_-_Yorktown_Science_Star_Cruiser_aft_(T6)", "ship_variant"),
    ("Ship Variant - FED - Endeavour Tactical Star Cruiser (T6).jpg",     "Ship_Variant_-_FED_-_Endeavour_Tactical_Star_Cruiser_(T6)", "ship_variant"),
    ("Ship Variant - FED - Endeavour Tactical Star Cruiser aft (T6).jpg", "Ship_Variant_-_FED_-_Endeavour_Tactical_Star_Cruiser_aft_(T6)", "ship_variant"),
    ("Ship Variant - FED - Lexington Dreadnought Cruiser.png",      "Ship_Variant_-_FED_-_Lexington_Dreadnought_Cruiser", "ship_variant"),
    ("Ship Variant - FED - Lexington Dreadnought Cruiser aft.png",  "Ship_Variant_-_FED_-_Lexington_Dreadnought_Cruiser_aft", "ship_variant"),
    # --- 补充: 同属官方 Ship Variant 系列 (镜像宇宙 / Verity) ---
    ("Ship Variant - FED - Yorktown Star Cruiser (Mirror).png",     "Ship_Variant_-_FED_-_Yorktown_Star_Cruiser_(Mirror)", "ship_variant_extra"),
    ("Ship Variant - FED - Yorktown Star Cruiser aft (Mirror).png", "Ship_Variant_-_FED_-_Yorktown_Star_Cruiser_aft_(Mirror)", "ship_variant_extra"),
    ("Ship Variant - FED - Lexington Dreadnought Cruiser (Mirror).png",     "Ship_Variant_-_FED_-_Lexington_Dreadnought_Cruiser_(Mirror)", "ship_variant_extra"),
    ("Ship Variant - FED - Lexington Dreadnought Cruiser aft (Mirror).png", "Ship_Variant_-_FED_-_Lexington_Dreadnought_Cruiser_aft_(Mirror)", "ship_variant_extra"),
    ("Ship Variant - FED - Verity Command Dreadnought Cruiser.png",         "Ship_Variant_-_FED_-_Verity_Command_Dreadnought_Cruiser", "ship_variant_extra"),
    ("Ship Variant - FED - Verity Command Dreadnought Cruiser aft (T6).png","Ship_Variant_-_FED_-_Verity_Command_Dreadnought_Cruiser_aft_(T6)", "ship_variant_extra"),
    # --- 补充: 官方概览图 ---
    ("OdysseyClassOverview.png", "OdysseyClassOverview", "extra"),
]

MAGIC = [(b"\xff\xd8\xff", ".jpg"), (b"\x89PNG\r\n\x1a\n", ".png"), (b"RIFF", ".webp"), (b"GIF8", ".gif")]

def sniff(path):
    with open(path, "rb") as f:
        head = f.read(16)
    for m, ext in MAGIC:
        if head[:len(m)] == m:
            return ext
    return None

def curl_fetch(url, dest, use_proxy):
    cmd = ["curl", "-s", "-L", "--max-time", "90", "-A", UA, "-o", dest, "-w", "%{http_code}"]
    if use_proxy:
        cmd += ["--proxy", PROXY]
    cmd.append(url)
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
    return r.stdout.strip()

results = []
for wiki_name, stem, group in FILES:
    url = BASE + urllib.parse.quote(wiki_name.replace(" ", "_"), safe="()_-.")
    tmp = os.path.join(OUT, stem + ".part")
    status, note, final_name = "FAIL", "", stem
    for attempt, use_proxy in [(1, False), (2, False), (3, True)]:
        tag = f"attempt{attempt}({'proxy' if use_proxy else 'direct'})"
        try:
            code = curl_fetch(url, tmp, use_proxy)
            if os.path.exists(tmp) and os.path.getsize(tmp) > 0:
                ext = sniff(tmp)
                if ext:
                    final_name = stem + ext
                    os.replace(tmp, os.path.join(OUT, final_name))
                    status = "OK"
                    note = f"{tag}, http={code}, {ext}, {os.path.getsize(os.path.join(OUT, final_name))}B"
                    break
                note = f"{tag}: http={code} 非图片内容({os.path.getsize(tmp)}B)"
            else:
                note = f"{tag}: http={code} 空响应"
        except Exception as e:
            note = f"{tag}: {type(e).__name__} {e}"
        if os.path.exists(tmp):
            os.remove(tmp)
        time.sleep(2)
    if os.path.exists(tmp):
        os.remove(tmp)
    results.append({"wiki_name": wiki_name, "file": final_name, "group": group,
                    "status": status, "note": note, "source_url": url})
    print(f"[{status}] {final_name} <- {note}", flush=True)

with open(os.path.join(OUT, "_download_log.json"), "w", encoding="utf-8") as f:
    json.dump(results, f, ensure_ascii=False, indent=2)

ok = sum(1 for r in results if r["status"] == "OK")
print(f"\n=== 完成: {ok}/{len(results)} 成功 ===")
sys.exit(0)
