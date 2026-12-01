"""英語・日本語の名前がない祈りの場所を、現地語の名前で補う → data/world/XX.json.gz に追加"""
import re, time
from collections import defaultdict
from common import sparql, qid, save_json, load_json, ROOT
from wd_world import GROUPS, countries

def main():
    cmap = countries()
    add = defaultdict(dict)
    for g, classes in GROUPS.items():
        for cls in classes:
            for cn, iso in cmap.items():
                if g in ("shinto", "buddhist") and iso == "JP": continue
                q = f"""SELECT ?s ?c (SAMPLE(?l) AS ?name) WHERE {{ ?s wdt:P31 wd:{cls}; wdt:P17 wd:{cn}; wdt:P625 ?c; rdfs:label ?l.
                  FILTER NOT EXISTS {{ ?s rdfs:label ?e FILTER(lang(?e)="en" || lang(?e)="ja") }} }} GROUP BY ?s ?c"""
                try:
                    rows = sparql(q)
                except Exception as e:
                    print("skip", g, iso, e, flush=True); continue
                for r in rows:
                    m = re.match(r"Point\(([-\d.]+) ([-\d.]+)\)", r["c"]["value"])
                    if not m: continue
                    s = qid(r["s"]["value"])
                    add[iso][s] = {"id": "wd:" + s, "n": r["name"]["value"], "k": g, "la": round(float(m.group(2)), 5), "lo": round(float(m.group(1)), 5)}
                time.sleep(0.2)
            print(g, cls, sum(len(v) for v in add.values()), flush=True)
    total = 0
    for iso, d in add.items():
        p = f"data/world/{iso}.json.gz"
        cur = load_json(p) if (ROOT / p).exists() else []
        ids = {x["id"] for x in cur}
        cur += [x for x in d.values() if x["id"] not in ids]
        cur.sort(key=lambda x: (x["la"], x["lo"]))
        save_json(p, cur, gz=True); total += len(d)
    print("added", total)

if __name__ == "__main__":
    main()
