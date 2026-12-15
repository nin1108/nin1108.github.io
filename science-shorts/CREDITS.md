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

---

# 第2作「なぜ日本は地震が多いのか」の追加素材

| 用途 | 素材 | 出典 | 利用条件 |
|---|---|---|---|
| 震源（点群） | USGS ComCat 地震カタログ: 世界の M6 以上（2004-01-01〜2013-12-31, 1651回）、日本周辺（北緯20〜50°・東経120〜156°）の M4.5 以上（1995〜2024年, 24,293回） | U.S. Geological Survey, Earthquake Hazards Program <https://earthquake.usgs.gov/fdsnws/event/1/> | 米国政府の公開データ（パブリックドメイン）。出典表記を推奨 |
| プレート境界 | PB2002（Bird, P. 2003, *Geochem. Geophys. Geosyst.* 4(3), 1027, doi:10.1029/2001GC000252）。GIS 化: Hugo Ahlenius (Nordpil) & Peter Bird <https://github.com/fraxen/tectonicplates> | 同左 | Open Data Commons Attribution License 1.0（クレジット表記が必要） |
| 日本付近の高解像度地図 | 上記 NASA Blue Marble から `build_map.py --region japan 118 160 18 52 80` で作成 | NASA Earth Observatory | 同上 |
| ナレーション | VOICEVOX:青山龍星（ノーマル） | 同上 | 動画内（16.9〜19.5秒の右下）と概要欄にクレジット表記が必要 |

## 科学的内容の根拠（地震編）

- 「世界の大きな地震の約1割が日本周辺」: USGS カタログの M6 以上（2004〜2013年）1651回のうち、東経122〜150°・北緯24〜46°の範囲は186回（11.3%）。`scripts/build_quakes.py` で集計し、画面に条件と出典を表示しています。
  - 防災白書などでよく引用される「約2割（18.5%）」は、日本の地震に気象庁の規模を使うなど集計方法が異なり、USGS のデータだけでは再現できないため採用していません。
- 日本の面積は約37.8万km²で、世界の陸地（約1.49億km²）の約0.25%。
- 日本付近の4枚のプレート（太平洋・北米・ユーラシア・フィリピン海）と沈み込み: 地震調査研究推進本部、気象庁の解説。PB2002 ではオホーツク・アムール・沖縄プレートに細分されていますが、映像では日本の教科書で一般的な4枚の呼び方を使っています。
- プレートの速さ: 太平洋プレート 年に約8cm（日本海溝付近）、フィリピン海プレート 年に約3〜5cm（南海トラフ付近）。国土地理院・地震調査研究推進本部の解説より、概数で表示しています。
- 「引きずられた陸のプレートが跳ね返る」のは、プレート境界（海溝型）地震の仕組みです。日本では内陸の活断層による地震も起きますが、20秒の尺のため映像では海溝型を代表として扱っています。

## 模式表現（地震編）

- ベルトコンベア（海のプレート）、しなる板（陸のプレート）、プレートの動きを示す流線、地震波の輪は説明のための模式表現です。
- 震源の点（位置・規模・深さ）とプレート境界線は実データです。冒頭の点は 1995〜2024年の30年分を約2.7秒に早回しで表示しています。終盤に震源から外へ広がるように出る演出は表示の順序だけで、実際の時間変化ではありません。

---

# 第3作「もしも月がなくなったら？」の追加素材

| 用途 | 素材 | 出典 | 利用条件 |
|---|---|---|---|
| 月の表面 | CGI Moon Kit: LRO/LROC WAC カラー合成（`lroc_color_poles_4k.tif`）と LOLA 起伏（`ldem_3_8bit.jpg`） | NASA Scientific Visualization Studio <https://svs.gsfc.nasa.gov/4720> | NASA の素材（原則として著作権の対象外）。クレジット表記「NASA's Scientific Visualization Studio」を推奨 |
| 有明海の高解像度地図 | Blue Marble NG 分割タイル D1（21600×21600, 2004年7月）から `build_map.py --region-hr ariake` で作成 | NASA Earth Observatory | 同上 |
| 潮位（実測ではなく推算値） | 気象庁 潮位表 2025年 大浦（OU, 佐賀県・有明海）の毎時推算潮位 | 気象庁 <https://www.data.jma.go.jp/kaiyou/db/tide/suisan/> | 気象庁ホームページの利用規約（出典の記載で利用可。加工した場合はその旨を記載）。本動画では調和解析で加工しています |
| ナレーション | VOICEVOX:青山龍星（ノーマル） | 同上 | 動画内（16.2〜19.5秒の右下）と概要欄にクレジット表記が必要 |

## 科学的内容の根拠（月編）

- **潮の満ち引き**: 起潮力は月が太陽の約2.2倍（太陽は月の約46%）。月がなければ太陽による潮だけが残ります。
  - 大浦の2025年の毎時推算値1年分に、13分潮を最小二乗で当てはめました（`scripts/build_tide.py`、残差 RMS 12.7cm）。主な分潮の振幅は M2 142.7cm、S2 66.1cm、K1 31.9cm、O1 25.9cm です。
  - 「月がない場合」は、太陽による分潮だけ（S2 + P1 + K1 の太陽寄与 31% + K2 の太陽寄与 32%。比率は Cartwright & Tayler 1971 の平衡潮振幅による）を足し合わせた推定です。
  - 表示した大潮の日の干満差は、実際（推算値）が約5.1m、太陽の潮のみが約1.5mです。平均的な潮で比べても主要分潮の比は S2/M2 ≈ 0.46 なので、ナレーションは「半分以下」としています。
  - 月がなくても海の応答（有明海の共振）は太陽の潮の周期では変わらないとみなす、線形の近似です。
- **地軸の傾きの安定**: 月の潮汐トルクが地軸の歳差運動を速め、ほかの惑星の影響との共鳴を避けることで、傾き（現在 23.4°）の変動を小さく保っていると考えられています（Laskar, Joutel & Robutel 1993, *Nature* 361, 615）。
  - 月がない場合の変動幅には研究による幅があります（Laskar ほか: 0〜85°の混沌的な変動の可能性 / Lissauer, Barnes & Chambers 2012, *Icarus* 217, 77: もっと小さい可能性）。
  - そのため、ナレーションは「揺らぎ、気候が激変する**おそれがあります**」とし、画面に「模式図」「数百万年〜数億年をかけて」と明記しています。

## 模式表現（月編）

- 月が消える演出、コマ（地軸）、コマのまわりを回る月、コマのぐらつき、氷期の拡大・高温化の帯は、すべて説明のための模式表現です。
- 潮位グラフの白い曲線は気象庁の推算値（実データ）、黄色の曲線は上記の方法による推定です。メスシリンダーの水位は、この2本の曲線を早回しで再生したものです。
