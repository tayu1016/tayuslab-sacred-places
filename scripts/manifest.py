"""data/ のファイルを見て manifest.json を作り直す（件数・大きさ・SHA-256・範囲・ライセンス）"""
import datetime, gzip, hashlib, json
from common import ROOT

LIC = {"japan/text/": "CC BY-SA 4.0 (Wikipedia)", "japan/docs/": "metadata via Japan Search; per-item rights in r",
       "japan/": "CC0 (Wikidata) + ODbL (© OpenStreetMap contributors)", "world/": "CC0 (Wikidata)", "deities/": "CC0 (Wikidata)"}

def main():
    files = {}
    for p in sorted((ROOT / "data").rglob("*.json.gz")):
        rel = str(p.relative_to(ROOT / "data"))
        raw = p.read_bytes()
        obj = json.loads(gzip.decompress(raw))
        e = {"sha256": hashlib.sha256(raw).hexdigest(), "bytes": len(raw), "count": len(obj),
             "license": next(v for k, v in LIC.items() if rel.startswith(k))}
        if isinstance(obj, list):
            las = [x["la"] for x in obj if isinstance(x, dict) and x.get("la") is not None]
            los = [x["lo"] for x in obj if isinstance(x, dict) and x.get("lo") is not None]
            if las: e["bbox"] = [min(las), min(los), max(las), max(los)]
        files[rel] = e
    m = {"version": datetime.date.today().isoformat(), "files": files}
    (ROOT / "data/manifest.json").write_text(json.dumps(m, ensure_ascii=False, separators=(",", ":")))
    print(len(files), "files", sum(f["bytes"] for f in files.values()), "bytes")

if __name__ == "__main__":
    main()
