"""世界の神話の神々（Wikidata、CC0）→ data/deities/deities.json.gz
神話（体系）ごとに分け、家族関係・司るもの・性別・まつられている場所などを持たせる。
religion_living: いまも信仰されている宗教の神・聖者は true（アプリでは占いの演出に使わない／姿絵を作らない場合あり）"""
import time, re
from collections import defaultdict
from common import sparql, qid, save_json, labels

# 神（Q178885）の下位クラスのうち、神話ごとのもの
def classes():
    rows = sparql('''SELECT ?c (COUNT(?s) AS ?n) WHERE { ?c wdt:P279 wd:Q178885. ?s wdt:P31 ?c. } GROUP BY ?c HAVING(COUNT(?s) >= 8) ORDER BY DESC(?n)''')
    return [(qid(r["c"]["value"]), int(r["n"]["value"])) for r in rows]

PROPS = {"father": "P22", "mother": "P25", "spouse": "P26", "child": "P40", "sibling": "P3373",
         "domain": "P2925", "gender": "P21", "myth": "P1080", "religion": "P140", "symbol": "P4185", "worshipped": "P1049", "image": "P18"}

def main():
    cls = classes()
    print("classes", len(cls), flush=True)
    items = {}
    for c, n in cls:
        for r in sparql(f'''SELECT ?s ?en ?ja WHERE {{ ?s wdt:P31 wd:{c}.
            OPTIONAL{{?s rdfs:label ?en FILTER(lang(?en)="en")}} OPTIONAL{{?s rdfs:label ?ja FILTER(lang(?ja)="ja")}} }}'''):
            s = qid(r["s"]["value"])
            it = items.setdefault(s, {"id": s, "cls": set()})
            it["cls"].add(c)
            if r.get("en"): it["en"] = r["en"]["value"]
            if r.get("ja"): it["ja"] = r["ja"]["value"]
        time.sleep(0.5)
    print("deities", len(items), flush=True)
    ids = list(items)
    for i in range(0, len(ids), 300):
        vals = " ".join("wd:" + x for x in ids[i:i + 300])
        for name, p in PROPS.items():
            for r in sparql(f"SELECT ?s ?v WHERE {{ VALUES ?s {{ {vals} }} ?s wdt:{p} ?v }}"):
                v = r["v"]["value"]
                items[qid(r["s"]["value"])].setdefault(name, set()).add(qid(v) if "entity/" in v else v.rsplit("/", 1)[-1])
        time.sleep(0.5)
    refs = set(c for c, _ in cls)
    for it in items.values():
        for k in ("domain", "gender", "myth", "religion", "symbol", "worshipped"):
            refs |= it.get(k, set())
    lab = labels(refs)
    out = []
    for it in items.values():
        rec = {"id": "wd:" + it["id"], "en": it.get("en"), "ja": it.get("ja"),
               "system": sorted((lab.get(c) or {}).get("en") or c for c in it["cls"])}
        for k in ("father", "mother", "spouse", "child", "sibling"):
            if it.get(k): rec[k] = sorted("wd:" + x for x in it[k] if x in items)
        for k in ("domain", "gender", "myth", "religion", "symbol", "worshipped"):
            if it.get(k): rec[k] = sorted({((lab.get(x) or {}).get("ja") or (lab.get(x) or {}).get("en") or x) for x in it[k]})
        if it.get("image"): rec["img"] = sorted(it["image"])[0]
        out.append({k: v for k, v in rec.items() if v})
    out.sort(key=lambda r: (r["system"][0] if r.get("system") else "", r.get("en") or ""))
    print(save_json("data/deities/deities.json.gz", out, gz=True), len(out))
    save_json("data/deities/systems.json", sorted({s for r in out for s in r.get("system", [])}))

if __name__ == "__main__":
    main()
