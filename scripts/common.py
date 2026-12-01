"""共通：Wikidata / Overpass などへの問い合わせ（礼儀正しく、間をあけて、再試行つき）"""
import json, time, urllib.parse, urllib.request, urllib.error, gzip, hashlib, os, pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
UA = "tayuslab-sacred-places/0.1 (+https://github.com/tayu1016/tayuslab-sacred-places)"

def http(url, data=None, timeout=300, tries=6, headers=None):
    h = {"User-Agent": UA, "Accept-Encoding": "gzip"}
    if headers: h.update(headers)
    for i in range(tries):
        try:
            req = urllib.request.Request(url, data=data, headers=h)
            with urllib.request.urlopen(req, timeout=timeout) as r:
                b = r.read()
                if r.headers.get("Content-Encoding") == "gzip": b = gzip.decompress(b)
                return b
        except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError, ConnectionError) as e:
            code = getattr(e, "code", None)
            if code in (400, 404): raise
            wait = min(120, 5 * (2 ** i))
            print(f"  retry {i+1} after {wait}s ({e})", flush=True)
            time.sleep(wait)
    raise RuntimeError("giving up: " + url[:120])

def sparql(q):
    b = http("https://query.wikidata.org/sparql", data=urllib.parse.urlencode({"query": q, "format": "json"}).encode(),
             headers={"Content-Type": "application/x-www-form-urlencoded", "Accept": "application/sparql-results+json"})
    return json.loads(b)["results"]["bindings"]

def qid(uri): return uri.rsplit("/", 1)[-1]

def save_json(path, obj, gz=False):
    path = ROOT / path
    path.parent.mkdir(parents=True, exist_ok=True)
    raw = json.dumps(obj, ensure_ascii=False, separators=(",", ":")).encode()
    if gz: raw = gzip.compress(raw, 9, mtime=0)
    path.write_bytes(raw)
    return hashlib.sha256(raw).hexdigest(), len(raw)

def load_json(path):
    p = ROOT / path
    raw = p.read_bytes()
    if p.suffix == ".gz": raw = gzip.decompress(raw)
    return json.loads(raw)

def labels(qids, langs=("ja", "en")):
    """QID → {ja, en}（Wikidata API、50件ずつ）"""
    out, ids = {}, sorted(set(qids))
    for i in range(0, len(ids), 50):
        chunk = ids[i:i + 50]
        u = "https://www.wikidata.org/w/api.php?" + urllib.parse.urlencode(
            {"action": "wbgetentities", "ids": "|".join(chunk), "props": "labels", "languages": "|".join(langs), "format": "json"})
        r = json.loads(http(u))
        for k, v in r.get("entities", {}).items():
            out[k] = {l: v.get("labels", {}).get(l, {}).get("value") for l in langs}
        time.sleep(0.3)
    return out
