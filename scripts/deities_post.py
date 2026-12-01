"""神々のデータに「いまも信仰されているか」「姿絵を作らないか」の印をつける（アプリの使い分け用）"""
from common import load_json, save_json

FIX = {"Q979507": "Hindu deity", "Q104439732": "Hindu deity"}
LIVING_SYSTEMS = {"Hindu deity", "kami", "Bodhisattva", "Buddhist deity", "Taoist deity", "orisha", "Kamuy", "immortal", "Meitei deities"}
LIVING_REL = {"ヒンドゥー教", "仏教", "神道", "道教", "ジャイナ教", "シク教", "ヨルバの宗教", "アイヌ"}
ANICONIC_REL = {"イスラム教", "ユダヤ教", "バハイ教", "Islam", "Judaism"}

def main():
    d = load_json("data/deities/deities.json.gz")
    for r in d:
        r["system"] = sorted({FIX.get(s, s) for s in r.get("system", [])})
        rel = set(r.get("worshipped", [])) | set(r.get("religion", []))
        if set(r["system"]) & LIVING_SYSTEMS or rel & LIVING_REL: r["living"] = True
        if rel & ANICONIC_REL: r["aniconic"] = True
    print(save_json("data/deities/deities.json.gz", d, gz=True), len(d), sum(1 for r in d if r.get("living")), sum(1 for r in d if r.get("aniconic")))
    save_json("data/deities/systems.json", sorted({s for r in d for s in r.get("system", [])}))

if __name__ == "__main__":
    main()
