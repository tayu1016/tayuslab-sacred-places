"""古文書・古い絵図・写真など（ジャパンサーチ API：国立国会図書館や各地の図書館・博物館の資料）→ data/japan/docs/JP-xx.json.gz
社寺の名前で検索し、題名にその名前を含む資料だけを残す。画像（サムネイル）は、利用条件が
パブリックドメイン／CC0／CC BY／CC BY-SA のものだけ記録する（それ以外は資料ページへのリンクのみ）。"""
import json, time, urllib.parse, sys
from collections import defaultdict
from common import http, load_json, save_json

OPEN = {"pdm", "cc0", "ccby", "ccbysa", "ccbync", "ccbyncsa", "ccbynd", "ccbyncnd"}
EMBED_OK = {"pdm", "cc0", "ccby", "ccbysa"}
COMMON_NAMES = {"八幡宮", "八幡神社", "稲荷神社", "神明社", "神明神社", "天満宮", "天神社", "熊野神社", "白山神社", "日吉神社",
                "諏訪神社", "春日神社", "住吉神社", "八坂神社", "愛宕神社", "秋葉神社", "金刀比羅神社", "琴平神社", "山神社", "観音堂", "地蔵堂", "薬師堂"}

def search(kw):
    u = "https://jpsearch.go.jp/api/item/search/jps-cross?" + urllib.parse.urlencode({"keyword": kw, "size": 40})
    return json.loads(http(u, timeout=60)).get("list", [])

def main(limit=None):
    man = load_json("data/manifest.json")
    places = []
    for f in man["files"]:
        if f.startswith("japan/JP-") and f.count("/") == 1:
            for r in load_json("data/" + f):
                if r.get("jw") or r.get("shiki") or r.get("her") or r.get("rank"):
                    score = (3 if r.get("her") else 0) + (2 if r.get("shiki") == 1 else 0) + (1 if r.get("rank") else 0) + (1 if r.get("jw") else 0)
                    places.append((score, r))
    places.sort(key=lambda x: -x[0])
    if limit: places = places[:limit]
    print("places", len(places), flush=True)
    out = defaultdict(dict)
    for i, (_, r) in enumerate(places):
        name = r["n"]
        kw = f"{name} {r.get('city','')}".strip() if name in COMMON_NAMES else name
        try:
            items = search(kw)
        except Exception as e:
            print("skip", name, e); continue
        keep = []
        for x in items:
            c = x.get("common", {})
            title = c.get("title") or ""
            if isinstance(title, list): title = title[0] if title else ""
            if name not in title: continue
            rights = c.get("contentsRightsType") or ""
            thumbs = c.get("thumbnailUrl") or []
            keep.append({"t": title[:120], "u": c.get("linkUrl"), "p": c.get("provider"), "r": rights,
                         "img": thumbs[0] if thumbs and rights in EMBED_OK else None, "y": c.get("temporal") if isinstance(c.get("temporal"), str) else None})
        order = {"pdm": 0, "cc0": 0, "ccby": 1, "ccbysa": 1}
        seen, uniq = set(), []
        for d in sorted(keep, key=lambda d: (order.get(d["r"], 2), 0 if d["img"] else 1)):
            if d["t"] in seen: continue
            seen.add(d["t"]); uniq.append(d)
        keep = uniq[:10]
        if keep:
            out[r.get("pref") or "JP-00"][r["id"]] = [{k: v for k, v in d.items() if v} for d in keep]
        if i % 200 == 0: print(" ", i, sum(len(v) for v in out.values()), flush=True)
        time.sleep(1.0)
    files = {}
    for pref, d in out.items():
        h, size = save_json(f"data/japan/docs/{pref}.json.gz", d, gz=True)
        files[f"japan/docs/{pref}.json.gz"] = {"sha256": h, "bytes": size, "count": len(d), "license": "metadata via Japan Search; per-item rights in r"}
    man = load_json("data/manifest.json"); man["files"].update(files); save_json("data/manifest.json", man)
    print("done", sum(len(d) for d in out.values()))

if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else None)
