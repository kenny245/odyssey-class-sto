# -*- coding: utf-8 -*-
"""解析 stowiki 两个页面的 HTML，提取 Official Images 画廊与变体图直链。"""
import re, json, html as htmllib
from pathlib import Path

BASE = "https://stowiki.net"
DIR = Path(r"D:\zhuo mian chong wu\Odyssey_Class_STO\unity_restore\refs360\stowiki")

def full_url_from_thumb(thumb: str) -> str:
    """/w/images/.../thumb/h/hh/name/120px-name -> /w/images/.../h/hh/name"""
    m = re.match(r"(/w/images/Wiki_Images/sto_images/)thumb/([0-9a-f]/[0-9a-f]{2})/(.+?)/[^/]+$", thumb)
    if m:
        return BASE + m.group(1) + m.group(2) + "/" + m.group(3)
    if thumb.startswith("/"):
        return BASE + thumb
    return thumb

def parse_gallery(html_text: str):
    """提取 <ul class="gallery ..."> 块里的 (文件url, 标题)，保持顺序。"""
    items = []
    # 找到 gallery 区块
    for gal in re.findall(r'<ul class="gallery[^"]*">(.*?)</ul>', html_text, re.S):
        for li in re.findall(r'<li class="gallerybox"[^>]*>(.*?)</li>', gal, re.S):
            mimg = re.search(r'<img[^>]+src="([^"]+)"', li)
            mtxt = re.search(r'<p[^>]*>(.*?)</p>', li, re.S)
            if mimg:
                cap = ""
                if mtxt:
                    cap = re.sub(r"<[^>]+>", "", mtxt.group(1))
                    cap = htmllib.unescape(cap).strip()
                items.append({"thumb": mimg.group(1), "caption": cap})
    return items

def parse_by_filenames(html_text: str, patterns):
    """按文件名模式在整页中查找 thumb src（用于变体图/shipshot）。"""
    found = {}
    for src in re.findall(r'src="([^"]*Wiki_Images[^"]*)"', html_text):
        for key, pat in patterns.items():
            if re.search(pat, src) and key not in found:
                found[key] = src
    return found

out = {"gallery": [], "variants": [], "extra": []}

# ---------- 页面1: Odyssey_Star_Cruiser ----------
h1 = (DIR / "page_star_cruiser.html").read_text(encoding="utf-8", errors="replace")
gal = parse_gallery(h1)
for it in gal:
    it["url"] = full_url_from_thumb(it["thumb"])
    it["source_page"] = "Odyssey_Star_Cruiser"
out["gallery"] = gal

# ---------- 页面2: Odyssey_class ----------
h2 = (DIR / "page_class.html").read_text(encoding="utf-8", errors="replace")

# 变体图（两个页面合并，按 Odyssey 家族筛选）
variant_pats = {
    "Odyssey_T5":                r"Ship_Variant_-_FED_-_Odyssey_Star_Cruiser_%28T5%29",
    "Odyssey_T5_aft":            r"Ship_Variant_-_FED_-_Odyssey_Star_Cruiser_aft_%28T5%29",
    "Odyssey_Aquarius_T5":       r"Ship_Variant_-_FED_-_Odyssey_Star_Cruiser_Aquarius_%28T5%29",
    "Odyssey_Aquarius_T5_aft":   r"Ship_Variant_-_FED_-_Odyssey_Star_Cruiser_Aquarius_aft_%28T5%29",
    "Sojourner_T6":              r"Ship_Variant_-_FED_-_Sojourner_Operations_Star_Cruiser_%28T6%29",
    "Sojourner_T6_aft":          r"Ship_Variant_-_FED_-_Sojourner_Operations_Star_Cruiser_aft_%28T6%29",
    "Yorktown_T6":               r"Ship_Variant_-_FED_-_Yorktown_Science_Star_Cruiser_%28T6%29",
    "Yorktown_T6_aft":           r"Ship_Variant_-_FED_-_Yorktown_Science_Star_Cruiser_aft_%28T6%29",
    "Endeavour_T6":              r"Ship_Variant_-_FED_-_Endeavour_Tactical_Star_Cruiser_%28T6%29",
    "Endeavour_T6_aft":          r"Ship_Variant_-_FED_-_Endeavour_Tactical_Star_Cruiser_aft_%28T6%29",
    "Verity_T6":                 r"Ship_Variant_-_FED_-_Verity_Command_Dreadnought_Cruiser\.png",
    "Verity_T6_aft":             r"Ship_Variant_-_FED_-_Verity_Command_Dreadnought_Cruiser_aft_%28T6%29",
    "Lexington_Mirror":          r"Ship_Variant_-_FED_-_Lexington_Dreadnought_Cruiser_%28Mirror%29\.png",
    "Lexington_Mirror_aft":      r"Ship_Variant_-_FED_-_Lexington_Dreadnought_Cruiser_aft_%28Mirror%29\.png",
    "Lexington_T6":              r"Ship_Variant_-_FED_-_Lexington_Dreadnought_Cruiser\.png",
    "Lexington_T6_aft":          r"Ship_Variant_-_FED_-_Lexington_Dreadnought_Cruiser_aft\.png",
    "Yorktown_Mirror":           r"Ship_Variant_-_FED_-_Yorktown_Star_Cruiser_%28Mirror%29\.png",
    "Yorktown_Mirror_aft":       r"Ship_Variant_-_FED_-_Yorktown_Star_Cruiser_aft_%28Mirror%29\.png",
}
v1 = parse_by_filenames(h1, variant_pats)
v2 = parse_by_filenames(h2, variant_pats)
merged = dict(v1)
for k, v in v2.items():
    merged.setdefault(k, v)
for key, thumb in merged.items():
    # 校验：_aft key 对应文件名必须含 _aft；非 _aft key 不得含 _aft
    fname = thumb.split("/")[-1]
    if key.endswith("_aft") and "_aft" not in fname:
        continue
    if not key.endswith("_aft") and "_aft" in fname:
        continue
    out["variants"].append({
        "key": key,
        "url": full_url_from_thumb(thumb),
        "source_page": "Odyssey_Star_Cruiser/Odyssey_class",
    })

# ---------- 额外官方图：舰桥/船型照/徽章 ----------
extra_pats = {
    "Shipshot_Cruiser_Odessey": r"sto_images/7/7d/Shipshot_Cruiser_Odessey\.png$",
    "Fed_Ship_Odyssey":         r"Fed_Ship_Odyssey\.jpg",
    "Fed_Ship_Fleet_Odyssey":   r"Fed_Ship_Fleet_Odyssey\.jpg",
    "Fed_Ship_Fleet_Odyssey_2": r"Fed_Ship_Fleet_Odyssey_2\.jpg",
    "Verity_comic":             r"thumb/1/1a/Verity\.png",
    "Ody_patch":                r"Ody_patch\.png",
}
e1 = parse_by_filenames(h1, extra_pats)
e2 = parse_by_filenames(h2, extra_pats)
emerged = dict(e1)
for k, v in e2.items():
    emerged.setdefault(k, v)
for key, thumb in emerged.items():
    out["extra"].append({
        "key": key,
        "url": full_url_from_thumb(thumb),
        "source_page": "Odyssey_Star_Cruiser/Odyssey_class",
    })

(DIR / "_links.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"gallery: {len(out['gallery'])}")
for i, g in enumerate(out["gallery"], 1):
    print(f"  {i:2d}. {g['caption']!r} -> {g['url']}")
print(f"variants: {len(out['variants'])}")
for v in out["variants"]:
    print(f"  {v['key']} -> {v['url']}")
print(f"extra: {len(out['extra'])}")
for e in out["extra"]:
    print(f"  {e['key']} -> {e['url']}")
