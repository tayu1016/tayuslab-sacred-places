"""日本語版ウィキペディアの冒頭の解説（CC BY-SA 4.0）→ data/japan/text/JP-xx.json.gz
記事ごとに出典 URL と取得日を持たせる。アプリでは必ず「出典：ウィキペディア」とリンクを表示する。"""
import json, time, urllib.parse, datetime
from collections import defaultdict
from common import http, ROOT, load_json, save_json

def extracts(titles):
    u = "https://ja.wikipedia.org/w/api.php?" + urllib.parse.urlencode({
        "action": "query", "prop": "extracts|info", "exintro": 1, "explaintext": 1, "exsectionformat": "plain",
        "inprop": "url", "redirects": 1, "format": "json", "titles": "|".join(titles)})
    r = json.loads(http(u))
    out = {}
    norm = {n["from"]: n["to"] for n in r.get("query", {}).get("normalized", [])}
    redir = {n["from"]: n["to"] for n in r.get("query", {}).get("redirects", [])}
    pages = {p.get("title"): p for p in r.get("query", {}).get("pages", {}).values()}
    for t in titles:
        tt = redir.get(norm.get(t, t), norm.get(t, t))
        p = pages.get(tt)
        if p and p.get("extract"):
            out[t] = {"t": p["extract"].strip()[:1200], "u": p.get("fullurl"), "rev": p.get("lastrevid")}
    return out

def main():
    today = datetime.date.today().isoformat()
    man = load_json("data/manifest.json")
    by_pref = defaultdict(dict)
    todo = []
    for f in man["files"]:
        if not f.startswith("japan/JP-"): continue
        for r in load_json("data/" + f):
            if r.get("jw"): todo.append((r["pref"] if r.get("pref") else "JP-00", r["id"], r["jw"]))
    print("articles", len(todo), flush=True)
    from concurrent.futures import ThreadPoolExecutor
    def one(item):
        pref, rid, title = item
        time.sleep(0.25)
        try:
            u = "https://ja.wikipedia.org/api/rest_v1/page/summary/" + urllib.parse.quote(title.replace(" ", "_"), safe="")
            j = json.loads(http(u, timeout=60, tries=5))
            t = (j.get("extract") or "").strip()
            if not t: return None
            return pref, rid, {"t": t[:1200], "u": j.get("content_urls", {}).get("desktop", {}).get("page"), "rev": j.get("revision"), "d": today}
        except Exception:
            return None
    done = 0
    with ThreadPoolExecutor(max_workers=2) as ex:
        for r in ex.map(one, todo):
            done += 1
            if r: by_pref[r[0]][r[1]] = r[2]
            if done % 2000 == 0: print(" ", done, flush=True)
    files = {}
    for pref, d in by_pref.items():
        h, size = save_json(f"data/japan/text/{pref}.json.gz", d, gz=True)
        files[f"japan/text/{pref}.json.gz"] = {"sha256": h, "bytes": size, "count": len(d), "license": "CC BY-SA 4.0"}
    man["files"].update(files)
    save_json("data/manifest.json", man)
    print("done", sum(len(d) for d in by_pref.values()), sum(f["bytes"] for f in files.values()))

if __name__ == "__main__":
    main()
