"""日本の神社・お寺を Wikidata から取得（CC0）→ raw/wd_japan.json
項目ごとに「クラス全体 × 1つのプロパティ」で問い合わせる（重い結合を避けるため）"""
import time
from collections import defaultdict
from common import sparql, qid, save_json

CLASSES = {"shrine": "Q845945", "temple": "Q5393308"}
BASE = "?s wdt:P31/wdt:P279* wd:{cls}; wdt:P17 wd:Q17."
SINGLE = {  # 名前: パターン（?v に値）
    "ja": '?s rdfs:label ?v FILTER(lang(?v)="ja")', "en": '?s rdfs:label ?v FILTER(lang(?v)="en")',
    "kana": "?s wdt:P1814 ?v", "coord": "?s wdt:P625 ?v", "city_id": "?s wdt:P131 ?v",
    "inception": "?s wdt:P571 ?v", "website": "?s wdt:P856 ?v", "kokugakuin": "?s wdt:P13677 ?v",
    "address": "?s wdt:P6375 ?v", "image": "?s wdt:P18 ?v", "official": "?s wdt:P1448 ?v", "corp": "?s wdt:P3225 ?v",
    "jawiki": "?a schema:about ?s; schema:isPartOf <https://ja.wikipedia.org/>; schema:name ?v",
    "enwiki": "?a schema:about ?s; schema:isPartOf <https://en.wikipedia.org/>; schema:name ?v",
}
MULTI = {"types": "P31", "deities": "P825", "religions": "P140", "heritage": "P1435", "sources": "P1343",
         "orders": "P611", "ranks": "P13723", "courts": "P14005"}

def run(cls, pat):
    return sparql(f"SELECT ?s ?v WHERE {{ {BASE.format(cls=cls)} {pat} }}")

def main():
    out = defaultdict(dict)
    for kind, cls in CLASSES.items():
        for r in sparql(f"SELECT DISTINCT ?s WHERE {{ {BASE.format(cls=cls)} }}"):
            s = qid(r["s"]["value"]); prev = out[s].get("kind")
            out[s]["s"] = s; out[s]["kind"] = "both" if prev and prev != kind else kind
        print(kind, "ids", flush=True)
        for name, pat in SINGLE.items():
            rows = run(cls, pat)
            for r in rows:
                s = qid(r["s"]["value"]); out[s].setdefault(name, r["v"]["value"])
            print(" ", kind, name, len(rows), flush=True); time.sleep(1)
        for name, prop in MULTI.items():
            rows = run(cls, f"?s wdt:{prop} ?v")
            for r in rows:
                s = qid(r["s"]["value"]); out[s].setdefault(name, set()).add(qid(r["v"]["value"]))
            print(" ", kind, name, len(rows), flush=True); time.sleep(1)
    # 市区町村 → 都道府県
    cities = sorted({qid(v["city_id"]) for v in out.values() if v.get("city_id")})
    pref, cname = {}, {}
    for i in range(0, len(cities), 300):
        vals = " ".join("wd:" + c for c in cities[i:i + 300])
        for r in sparql(f'SELECT ?c ?iso ?l WHERE {{ VALUES ?c {{ {vals} }} OPTIONAL{{ ?c wdt:P131* ?p. ?p wdt:P300 ?iso FILTER(STRSTARTS(?iso,"JP-")) }} OPTIONAL{{ ?c rdfs:label ?l FILTER(lang(?l)="ja") }} }}'):
            c = qid(r["c"]["value"])
            if "iso" in r: pref[c] = r["iso"]["value"]
            if "l" in r: cname[c] = r["l"]["value"]
        time.sleep(1)
    lst = []
    for v in out.values():
        c = qid(v["city_id"]) if v.get("city_id") else None
        v["pref"] = pref.get(c) if c else None
        v["city"] = cname.get(c) if c else None
        for k in MULTI:
            if k in v: v[k] = "|".join(sorted(v[k]))
        lst.append(v)
    print(save_json("raw/wd_japan.json", lst), len(lst), "with pref", sum(1 for v in lst if v["pref"]))

if __name__ == "__main__":
    main()
