# 素材の出典と利用条件

| 用途 | 素材 | 出典 | 利用条件 |
|---|---|---|---|
| 背景の衛星地図 | Blue Marble Next Generation w/ Topography and Bathymetry（2004年7月, 21600×10800, 500m） | NASA Earth Observatory（Reto Stöckli, NASA Goddard Space Flight Center） <https://science.nasa.gov/earth/earth-observatory/blue-marble-next-generation/base-topography-bathymetry> | NASA の画像は原則として著作権の対象外。クレジット表記「NASA Earth Observatory」を推奨 |
| 海岸線・陸地マスク | Natural Earth 1:10m Land / Lakes | <https://www.naturalearthdata.com/> | パブリックドメイン |
| 海面水温の平年差（ヒートマップ） | NOAA/NCEI 1/4° Daily OISST v2.1（AVHRR-only）変数 `anom`, 2015-11-01〜2015-11-30 の 30 日平均。平年値は 1971〜2000 年の OI.v2 SST | Huang, B. et al. (2021) *J. Climate* 34, 2923–2939, doi:10.1175/JCLI-D-20-0166.1 / データ: doi:10.25921/RE9P-PT57 <https://www.ncei.noaa.gov/products/optimum-interpolation-sst> | 米国政府の公開データ（利用制限なし）。出典表記を推奨 |
| ナレーション音声 | **VOICEVOX:青山龍星**（ノーマル）— VOICEVOX CORE 0.16 で合成 | <https://voicevox.hiroshiba.jp/> / キャラクター利用規約 <https://voicevox.hiroshiba.jp/term/> | VOICEVOX 利用規約・青山龍星の利用規約に従う。**動画内（16.5〜19.5秒の右下）と投稿の概要欄に「VOICEVOX:青山龍星」のクレジット表記が必要** |
| ナレーション音声（旧版・代替） | Kokoro-82M（`jm_kumo`）— `scripts/tts.py`。`script.json` の `engine` を `kokoro` にすると使用 | <https://huggingface.co/hexgrad/Kokoro-82M> | Apache License 2.0 |
| 日本語の読み（G2P） | misaki[ja] + UniDic 3.1.0 | <https://github.com/hexgrad/misaki> / <https://clrd.ninjal.ac.jp/unidic/> | Apache 2.0 / BSD・GPL・LGPL のトリプルライセンス |
| フォント | Noto Sans JP Bold / Black（@fontsource/noto-sans-jp 5.1.0） | Google Fonts | SIL Open Font License 1.1 |
| 3D 描画 | three.js r170 | <https://threejs.org/> | MIT License |
| BGM・効果音 | `scripts/audio.py` で数式から合成（サンプル音源は不使用） | 本プロジェクトのオリジナル | 自由に利用可 |
| 3D 扇風機・雨雲 | `src/engine/fan.js` / `objects.js` で手続き的に生成 | 本プロジェクトのオリジナル | 自由に利用可 |

## 科学的内容の根拠

- エルニーニョ現象の定義（太平洋赤道域の日付変更線付近から南米沿岸にかけて海面水温が平年より高くなる）: 気象庁「エルニーニョ／ラニーニャ現象とは」、NOAA Climate.gov "ENSO Blog"。
- 貿易風が暖かい表層水を西へ運び、南米沖では冷たい水が湧き上がる（平常時）: 同上。
- 2015年11月の Niño3.4 海域（5°S〜5°N, 170°W〜120°W）の OISST 平年差の平均は約 +3.0℃（`build_sst.py` の出力。平年値 1971〜2000 年）。1997〜98 年と並ぶ強いエルニーニョでした。
- 世界の天候への影響（ペルー沿岸の大雨、米国南部の多雨（冬）、インドネシア・ニューギニア周辺とオーストラリア東部の少雨・干ばつ）: NOAA Climate Prediction Center "ENSO impacts"、オーストラリア気象局（BoM）。季節・年によって現れ方は異なるため、映像では「起こりやすい傾向」と注記しています。

## 模式表現（実測ではないもの）

- 3〜6 秒の「暖かい海水」（橙色の帯）と「冷たい海水」（青い発光・波紋）、白い風の流線、9〜13 秒の暖水の東進を示す橙色の流線は **説明のための模式表現** です。
- 9〜20 秒のヒートマップは **実測データ（NOAA OISST 2015年11月平均）** です。画面上部に凡例と出典を表示しています。暖水域が東へ広がる様子は、実測の最終状態を東へ向かって順に表示するアニメーション（およびゲインを 0.5→1.0 倍に上げる演出）で、時間変化そのものの実測ではありません。
