# tayuslab-sacred-places

日本の神社・お寺と、世界の祈りの場所・神話の神々についての、だれでも使える公開データです。
アプリ「Fortune」（SyngularailFortune）の神社・お寺の地図、御朱印帳、神さま・仏さま図鑑で使っています。

Open data about Shinto shrines and Buddhist temples in Japan, and places of worship and mythological deities around the world.
Used by the Fortune app (shrine & temple map, goshuin book, deity encyclopedia).

## データの出どころとライセンス / Sources and licenses

データは「層」ごとに分けてあり、層ごとにライセンスが異なります。使うときは、それぞれの条件に従ってください。
Data is split into layers, each with its own license. Please follow the terms of each layer.

| 層 / Layer | 出どころ / Source | ライセンス / License | ファイル / Files |
|---|---|---|---|
| 事実（名前・位置・御祭神・本尊・宗派・式内社・文化財など） | [Wikidata](https://www.wikidata.org/) | CC0 1.0 | `data/japan/JP-xx.json.gz`（`src` に `wikidata`） |
| 位置・名前（Wikidata にないもの・補完） | [OpenStreetMap](https://www.openstreetmap.org/) | ODbL 1.0 — © OpenStreetMap contributors | 同上（`src` に `osm`） |
| 解説文（冒頭の要約） | [ウィキペディア日本語版](https://ja.wikipedia.org/) | CC BY-SA 4.0（記事ごとに URL を記載） | `data/japan/text/JP-xx.json.gz` |
| 古典・古文書の参照 | 古事記・日本書紀・風土記・延喜式など（原文は著作権切れ）／国立国会図書館・ジャパンサーチの資料へのリンク | 原文はパブリックドメイン。資料の画像は各資料の利用条件に従う（リンクのみの場合あり） | 予定 |

- OpenStreetMap 由来のデータを含むファイルは ODbL に従い、利用時は「© OpenStreetMap contributors」の表示が必要です。
- ウィキペディア由来の解説文を使うときは、記事名と URL、CC BY-SA 4.0 の表示が必要です。
- 詳しくは [LICENSES.md](LICENSES.md) と [ATTRIBUTION.md](ATTRIBUTION.md) を見てください。

## 作り方 / How to rebuild

```
make all      # すべて取り直して作る（数時間かかります）
make japan    # 日本の神社・お寺だけ
```

スクリプトは `scripts/` にあり、Python 3 の標準ライブラリだけで動きます。各サービスへは間をあけて、名前（User-Agent）を名乗って問い合わせます。

## 形式 / Format

`data/manifest.json` に、各ファイルのバージョン・件数・大きさ・SHA-256 があります。
`data/japan/JP-13.json.gz` は gzip した JSON 配列で、1件はおおむね次の形です（空の項目は省略）。

```json
{"id":"wd:Q1046046","n":"明治神宮","kana":"めいじじんぐう","k":"shrine","la":35.6764,"lo":139.6993,
 "pref":"JP-13","city":"渋谷区","dei":["明治天皇","昭憲皇太后"],"rank":["官幣大社"],"her":[],
 "texts":[],"shiki":0,"jw":"明治神宮","wd":"Q1046046","osm":"w123","src":["wikidata","osm"]}
```

- `k`: shrine（神社）/ temple（寺院）
- `shiki`: 1 = 式内社（延喜式神名帳）、2 = 論社
- `dei`: 御祭神・本尊、`zukan`: アプリの図鑑の id
- `texts`: この社寺が記されている古典・史料（Wikidata の「記載のある資料」）
- `jw` / `ew`: ウィキペディア日本語版・英語版の記事名

## 免責 / Disclaimer

公開データをもとにした情報で、誤りや古い情報が含まれることがあります。正確な情報は各神社・寺院にお問い合わせください。
Data may contain errors. Please contact each shrine or temple for authoritative information.
