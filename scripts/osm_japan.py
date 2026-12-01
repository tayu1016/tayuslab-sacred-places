"""日本の神社・お寺を OpenStreetMap（Overpass API）から取得（ODbL）→ raw/osm/JP-xx.json"""
import json, time, urllib.parse
from common import http, ROOT

ENDPOINTS = ["https://overpass-api.de/api/interpreter", "https://overpass.private.coffee/api/interpreter",
             "https://overpass.kumi.systems/api/interpreter"]

def fetch(iso):
    q = f"""[out:json][timeout:600];
area["ISO3166-2"="{iso}"][admin_level=4]->.a;
nwr["amenity"="place_of_worship"]["religion"~"^(shinto|buddhist)$"](area.a);
out center tags;"""
    last = None
    for ep in ENDPOINTS:
        try:
            return json.loads(http(ep, data=urllib.parse.urlencode({"data": q}).encode(), timeout=900, tries=3))
        except Exception as e:
            last = e; print("  endpoint failed", ep, e, flush=True)
    raise last

def main():
    d = ROOT / "raw/osm"; d.mkdir(parents=True, exist_ok=True)
    for n in range(1, 48):
        iso = f"JP-{n:02d}"
        p = d / f"{iso}.json"
        if p.exists() and p.stat().st_size > 100: continue
        r = fetch(iso)
        els = [{"t": e["type"][0], "id": e["id"], "lat": e.get("lat", e.get("center", {}).get("lat")),
                "lon": e.get("lon", e.get("center", {}).get("lon")), "tags": e.get("tags", {})} for e in r.get("elements", [])]
        p.write_text(json.dumps(els, ensure_ascii=False))
        print(iso, len(els), flush=True)
        time.sleep(8)

if __name__ == "__main__":
    main()
