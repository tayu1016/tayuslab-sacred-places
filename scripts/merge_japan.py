"""Wikidata と OpenStreetMap を合わせて、都道府県ごとのデータを作る → data/japan/JP-xx.json.gz と manifest"""
import json, math, re, sys, unicodedata, importlib.util
from collections import defaultdict
from common import ROOT, load_json, save_json, labels, qid

spec = importlib.util.spec_from_file_location("ref", ROOT / "scripts/deity_keys.py")
ref = importlib.util.module_from_spec(spec); spec.loader.exec_module(ref)

SHIKINAI, RONSHA = "Q134917286", "Q135022904"
MANUAL_LABELS = {"Q10519939": "阿弥陀三尊", "Q10514059": "蔵王権現", "Q1051960": "彦火火出見尊", "Q10016750": "天目一箇神"}
VARIANTS = str.maketrans("國澤濱嶋嶌齋齊廣櫻龍邊邉寶瀧髙﨑嵜淺靈藏冨ヶヵ", "国沢浜島島斎斉広桜竜辺辺宝滝高崎崎浅霊蔵富ケケ")

def norm(s):
    s = unicodedata.normalize("NFKC", s or "").translate(VARIANTS)
    s = re.sub(r"[\s・（）()「」『』]", "", s)
    return s

def meters(a1, o1, a2, o2):
    x = (o2 - o1) * math.cos(math.radians((a1 + a2) / 2)) * 111320
    y = (a2 - a1) * 110540
    return math.hypot(x, y)

def coord(s):
    m = re.match(r"Point\(([-\d.]+) ([-\d.]+)\)", s or "")
    return (float(m.group(2)), float(m.group(1))) if m else (None, None)

def split(v): return [x.rsplit("/", 1)[-1] for x in (v or "").split("|") if x]

def main():
    wd = load_json("raw/wd_japan.json")
    # 参照される項目の名前
    refs = set()
    for r in wd:
        for f in ("types", "deities", "religions", "heritage", "sources", "orders", "ranks", "courts"):
            refs.update(split(r.get(f)))
    lab = labels(refs)
    # 名前の取得に失敗しやすい項目（Wikidata のラベル）を手で補う
    for q, ja in MANUAL_LABELS.items():
        if not (lab.get(q) or {}).get("ja"): lab[q] = {**(lab.get(q) or {}), "ja": ja}
    L = lambda q: (lab.get(q) or {}).get("ja") or (lab.get(q) or {}).get("en") or q

    recs, by_pref = {}, defaultdict(list)
    for r in wd:
        la, lo = coord(r.get("coord"))
        types = split(r.get("types"))
        deis = split(r.get("deities"))
        dlabels = [L(d) for d in deis]
        zukan = {k for dl in dlabels for key, k in ref.KEYS if key in dl and dl not in ref.SKIP}
        if "senju" in zukan: zukan.discard("kannon")
        if "daikokuten" in zukan: zukan.discard("daikoku")
        zukan = sorted(zukan)
        rec = {
            "id": "wd:" + r["s"], "n": r.get("ja") or r.get("en") or "", "en": r.get("en"), "kana": r.get("kana"),
            "k": "temple" if r["kind"] == "temple" else "shrine", "la": la and round(la, 6), "lo": lo and round(lo, 6),
            "pref": r.get("pref"), "city": r.get("city"), "addr": r.get("address"),
            "shiki": 1 if SHIKINAI in types else (2 if RONSHA in types else 0),
            "types": [L(t) for t in types if t not in ("Q845945", "Q5393308")],
            "dei": [d for d in dlabels if d not in ref.SKIP], "zukan": zukan,
            "rel": [L(x) for x in split(r.get("religions"))], "order": [L(x) for x in split(r.get("orders"))],
            "rank": [L(x) for x in split(r.get("ranks"))], "court": [L(x) for x in split(r.get("courts"))],
            "her": [L(x) for x in split(r.get("heritage"))], "texts": [L(x) for x in split(r.get("sources"))],
            "inc": (r.get("inception") or "")[:4].lstrip("+") or None, "web": r.get("website"),
            "kgu": r.get("kokugakuin"), "img": split(r.get("image"))[0] if r.get("image") else None,
            "jw": r.get("jawiki"), "ew": r.get("enwiki"), "wd": r["s"], "osm": None, "src": ["wikidata"],
        }
        recs[rec["id"]] = rec
    # OSM
    wd_by_q = {r["wd"]: r for r in recs.values()}
    grid = defaultdict(list)
    for r in recs.values():
        if r["la"]: grid[(int(r["la"] * 100), int(r["lo"] * 100))].append(r)
    added = merged = 0
    for p in sorted((ROOT / "raw/osm").glob("JP-*.json")):
        iso = p.stem
        for e in json.loads(p.read_text()):
            t = e["tags"]; name = t.get("name") or t.get("name:ja") or ""
            kind = "temple" if t.get("religion") == "buddhist" else "shrine"
            hit = wd_by_q.get(t.get("wikidata", ""))
            if not hit and e["lat"] and name:
                gx, gy = int(e["lat"] * 100), int(e["lon"] * 100)
                cands = [r for dx in (-1, 0, 1) for dy in (-1, 0, 1) for r in grid[(gx + dx, gy + dy)]]
                nn = norm(name)
                for r in cands:
                    if meters(e["lat"], e["lon"], r["la"], r["lo"]) <= 150 and (norm(r["n"]) == nn or nn in norm(r["n"]) or norm(r["n"]) in nn) and len(nn) >= 2:
                        hit = r; break
            osmid = f"{e['t']}{e['id']}"
            if hit:
                merged += 1
                hit["osm"] = hit["osm"] or osmid
                if "osm" not in hit["src"]: hit["src"].append("osm")
                if not hit["la"] and e["lat"]: hit["la"], hit["lo"] = round(e["lat"], 6), round(e["lon"], 6)
                hit["pref"] = hit["pref"] or iso
                if not hit["kana"] and t.get("name:ja-Hira"): hit["kana"] = t["name:ja-Hira"]
                if not hit["order"] and t.get("denomination"): hit["order"] = [t["denomination"]]
                continue
            if not name or not e["lat"]: continue
            added += 1
            rec = {"id": "osm:" + osmid, "n": name, "en": t.get("name:en"), "kana": t.get("name:ja-Hira") or t.get("name:ja_kana"),
                   "k": kind, "la": round(e["lat"], 6), "lo": round(e["lon"], 6), "pref": iso, "city": t.get("addr:city"),
                   "addr": None, "shiki": 0, "types": [], "dei": [], "zukan": [], "rel": [], "order": [t["denomination"]] if t.get("denomination") else [],
                   "rank": [], "court": [], "her": [], "texts": [], "inc": None, "web": t.get("website"), "kgu": None, "img": None,
                   "jw": (t.get("wikipedia") or "").replace("ja:", "") if (t.get("wikipedia") or "").startswith("ja:") else None,
                   "ew": None, "wd": t.get("wikidata"), "osm": osmid, "src": ["osm"]}
            recs[rec["id"]] = rec
    # 都道府県がわからないものは、いちばん近い（20km 以内の）社寺の都道府県にする
    known = [r for r in recs.values() if r["pref"] and r["la"]]
    kgrid = defaultdict(list)
    for r in known: kgrid[(int(r["la"] * 5), int(r["lo"] * 5))].append(r)
    fixed = 0
    for r in recs.values():
        if r["pref"] or not r["la"]: continue
        gx, gy = int(r["la"] * 5), int(r["lo"] * 5)
        cands = [x for dx in (-1, 0, 1) for dy in (-1, 0, 1) for x in kgrid[(gx + dx, gy + dy)]]
        if cands:
            b = min(cands, key=lambda x: meters(r["la"], r["lo"], x["la"], x["lo"]))
            if meters(r["la"], r["lo"], b["la"], b["lo"]) < 20000: r["pref"] = b["pref"]; fixed += 1
    print("pref fixed by nearest", fixed)
    for r in recs.values():
        # 空の値は省いて小さく
        by_pref[r["pref"] or "JP-00"].append({k: v for k, v in r.items() if v not in (None, [], "", 0) or k in ("k",)})
    manifest = load_json("data/manifest.json") if (ROOT / "data/manifest.json").exists() else {"files": {}}
    manifest["version"] = __import__("datetime").date.today().isoformat()
    manifest["files"] = {k: v for k, v in manifest["files"].items() if not (k.startswith("japan/JP-") and k.count("/") == 1)}
    for pref, lst in sorted(by_pref.items()):
        lst.sort(key=lambda x: (x.get("la") or 0, x.get("lo") or 0))
        h, size = save_json(f"data/japan/{pref}.json.gz", lst, gz=True)
        las = [x["la"] for x in lst if x.get("la")]; los = [x["lo"] for x in lst if x.get("lo")]
        bbox = [min(las), min(los), max(las), max(los)] if las else None
        manifest["files"][f"japan/{pref}.json.gz"] = {"sha256": h, "bytes": size, "count": len(lst), "bbox": bbox,
                                                      "license": "CC0 (Wikidata) + ODbL (© OpenStreetMap contributors)"}
    save_json("data/manifest.json", manifest)
    tot = sum(len(v) for v in by_pref.values())
    print(f"total {tot} (wikidata {len(wd)}, osm merged {merged}, osm-only {added}), files {len(by_pref)}, bytes {sum(f['bytes'] for f in manifest['files'].values())}")

if __name__ == "__main__":
    main()
