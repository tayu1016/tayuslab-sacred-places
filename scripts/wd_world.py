"""世界の祈りの場所（Wikidata、CC0）→ data/world/XX.json.gz（国ごと）
名前・位置・種類だけの地図用データ。種類はおおまかなグループにまとめる。"""
import time
from collections import defaultdict
from common import sparql, qid, save_json, load_json, ROOT

GROUPS = {
    "church": ["Q16970", "Q2977", "Q108325", "Q163687", "Q44613"],
    "mosque": ["Q32815"], "synagogue": ["Q34627"], "hindu": ["Q842402"], "buddhist": ["Q5393308"],
    "sikh": ["Q337986"], "jain": ["Q2613100"], "taoist": ["Q1151612"], "chinese": ["Q2680845"],
    "confucian": ["Q618618"], "bahai": ["Q1568313"], "shinto": ["Q845945"],
}
BIG = {"Q16970", "Q32815", "Q44613"}   # 件数が多いので国ごとに分ける

def countries():
    rows = sparql('SELECT ?c ?iso WHERE { ?c wdt:P297 ?iso. FILTER NOT EXISTS { ?c wdt:P576 ?e } }')
    return {qid(r["c"]["value"]): r["iso"]["value"] for r in rows}

def fetch(cls, cn=None):
    flt = f"wdt:P17 wd:{cn}" if cn else "wdt:P17 ?cn"
    q = f"""SELECT ?s ?c ?cn ?en ?ja WHERE {{ ?s wdt:P31 wd:{cls}; wdt:P625 ?c; {flt}.
      OPTIONAL{{?s rdfs:label ?en FILTER(lang(?en)="en")}} OPTIONAL{{?s rdfs:label ?ja FILTER(lang(?ja)="ja")}} }}"""
    rows = sparql(q)
    for r in rows:
        if cn: r["cn"] = {"value": "http://www.wikidata.org/entity/" + cn}
    return rows

def main():
    cmap = countries()
    print("countries", len(cmap), flush=True)
    out = defaultdict(dict)
    for g, classes in GROUPS.items():
        for cls in classes:
            parts = [fetch(cls, cn) for cn in cmap] if cls in BIG else [fetch(cls)]
            n = 0
            for rows in parts:
                for r in rows:
                    iso = cmap.get(qid(r["cn"]["value"]))
                    if not iso or (g == "shinto" and iso == "JP") or (g == "buddhist" and iso == "JP"): continue
                    import re
                    m = re.match(r"Point\(([-\d.]+) ([-\d.]+)\)", r["c"]["value"])
                    if not m: continue
                    s = qid(r["s"]["value"])
                    name = (r.get("en") or r.get("ja") or {}).get("value")
                    if not name: continue
                    rec = out[iso].setdefault(s, {"id": "wd:" + s, "n": name, "k": g, "la": round(float(m.group(2)), 5), "lo": round(float(m.group(1)), 5)})
                    if r.get("ja"): rec["ja"] = r["ja"]["value"]
                    n += 1
                if cls in BIG: time.sleep(0.3)
            print(g, cls, n, flush=True)
            time.sleep(2)
    man = load_json("data/manifest.json") if (ROOT / "data/manifest.json").exists() else {"files": {}}
    total = 0
    for iso, d in sorted(out.items()):
        lst = sorted(d.values(), key=lambda x: (x["la"], x["lo"]))
        h, size = save_json(f"data/world/{iso}.json.gz", lst, gz=True)
        man["files"][f"world/{iso}.json.gz"] = {"sha256": h, "bytes": size, "count": len(lst), "license": "CC0 (Wikidata)"}
        total += len(lst)
    save_json("data/manifest.json", man)
    print("world total", total, "countries", len(out))

if __name__ == "__main__":
    main()
