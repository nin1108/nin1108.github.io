# Science Shorts — 衛星地図 × 3D の縦型科学解説動画エンジン

実在の地球観測データ（NASA Blue Marble / NOAA OISST / Natural Earth）を背景に、
3D オブジェクト・データ可視化・発光エフェクト・テロップ・ナレーション・効果音を
**フレーム単位で決定論的に** 合成し、1080×1920 / 60fps の MP4 を書き出す制作一式です。
同じフレーム番号なら何度レンダリングしても同じ絵・同じ音になります。

第 1 作: **「エルニーニョ現象はなぜ起きるのか」（20 秒）** → `out/elnino_1080x1920_60fps.mp4`（テーマ `elnino`）

第 2 作: **「なぜ日本は地震が多いのか」（20 秒）** → `out/quake_1080x1920_60fps.mp4`（テーマ `quake`。USGS 震源カタログ・PB2002 プレート境界・3D ベルトコンベア）

第 3 作: **「もしも月がなくなったら？」（20 秒）** → `out/moon_1080x1920_60fps.mp4`（テーマ `moon`。NASA の月テクスチャ・気象庁の潮位推算値の調和解析・3D メスシリンダーとコマ）

第 4 作（横動画）: **「日本列島の誕生」（約4分45秒, 1920×1080, 30fps）** → 全体版 `out/japan_birth_1920x1080_30fps.mp4`（リポジトリには容量の都合で章ごとの分割版 `out/japan_birth_chapters/` を収録）

第 4 作・ピクトグラム版: **「日本列島の誕生」** → `out/japan_birth_picto_1920x1080_30fps.mp4`（テーマ `japan_birth_picto`。ナレーションと実測地図は元のまま、大半をピクトグラム人形のコントに置き換え、BGM・効果音も作り直した版）

### ピクトグラム版のしくみ

| ファイル | 役割 |
|---|---|
| `src/engine/picto.js` | 人型の骨格・約 50 種のポーズ・歩き/走り・「!?」や汗などの漫画記号・地層の床 |
| `src/engine/picto_props.js` | 看板・マンモス・火山島・浮き輪などの小道具（すべて図形で描画、画像素材なし） |
| `themes/japan_birth_picto/scenes.js` | 振り付け。`add(開始, 終了, 描画)` が全画面コント、`M(開始, 終了, 描画)` が地図の上のステッカー、`f(時刻, 効果音, dB)` が音、`q(時刻, 秒)` がブレを付ける区間 |
| `themes/japan_birth_picto/timeline.js` | 元テーマを読み込み、上のコントを重ねる |
| `src/picto_preview.html?t=12,13.5,…&cols=4` | 地図なしで場面だけを一覧表示する開発用ページ（ローカルサーバーで開く） |

再レンダリング（ナレーションは元テーマのものを使う）:

```
mkdir -p build/japan_birth_picto && cp -r build/japan_birth/narration build/japan_birth/narration.json build/japan_birth_picto/
node scripts/render.mjs --theme japan_birth_picto --segments 300 --workers 4 --out build/japan_birth_picto/segs
python scripts/audio.py japan_birth_picto && bash scripts/encode_long.sh japan_birth_picto
```

## 納品物

| ファイル | 内容 |
|---|---|
| `out/elnino_1080x1920_60fps.mp4` | 完成動画（H.264 High 2 パス 平均 24Mbps / 60fps / AAC 48kHz 320kbps / -14 LUFS） |
| `out/elnino_narration.md` | ナレーション原稿（開始時刻・尺・話速つき）。声は VOICEVOX:青山龍星（ノーマル） |
| `out/elnino_subtitles.srt` / `.json` | 字幕データ（音素の発話時刻に同期） |
| `audio/elnino/` | ナレーション・BGM・効果音・ミックス（`mix_norm.wav` = -14 LUFS 版）の各ステム（WAV 48kHz/24bit）、`voice/` に行ごとの音声、`sfx/` に個別の効果音 |
| `out/elnino_timeline.json` | 描画に使ったタイムライン（効果音キュー・字幕タイミング） |
| `out/elnino_contact_sheet.jpg` | 完成動画から抽出した確認用の静止画 |
| `assets/build/` | 加工済みの地図・海面水温テクスチャ（`scripts/build_*.py` で再生成可） |
| `CREDITS.md` | 素材の出典と利用条件、科学的根拠、模式表現と実測の区別 |

## 構成

```
science-shorts/
├─ make.sh                   一括制作 (素材 → テクスチャ → ナレーション → 描画 → 音響 → MP4)
├─ themes/<theme>/
│   ├─ script.json           ナレーション原稿・字幕の区切り・開始時刻・最大尺
│   └─ timeline.js           カメラ・3D・エフェクト・ラベル・キーワード・効果音キューの全データ
├─ src/
│   ├─ index.html            1080×1920 のステージ (WebGL + 2D Canvas + テロップ DOM)
│   ├─ main.js               window.renderFrame(f) — フレーム番号から全要素を決定
│   └─ engine/
│       ├─ util.js           イージング (easeOutExpo / cubic-bezier(0.22,1,0.36,1) 等)・乱数・キーフレーム
│       ├─ map.js            衛星地図タイル / 海面水温レイヤー / 地表デカール (GLSL)
│       ├─ fan.js            手続き的 3D 扇風機 (PBR: 樹脂・塗装金属・クローム、羽根の残像)
│       ├─ objects.js        3D 雨雲
│       ├─ quakes.js         震源の点群 (規模・深さで色分け、出現アニメーション)
│       ├─ conveyor.js       3D ベルトコンベア / しなって跳ね返る板
│       ├─ props.js          月 / メスシリンダー (潮位計) / コマ (地軸)。timeline.js の props[].update で自由に制御
│       └─ fx.js             風の流線・電流・火花・煙・手書き楕円・地図ラベル・雨・陽炎・湧昇
└─ scripts/
    ├─ fetch_assets.sh       実データのダウンロード
    ├─ build_map.py          Blue Marble → メルカトル図法 + Natural Earth 海岸線で海を色補正
    ├─ build_sst.py          OISST 日別 → 月平均の平年差テクスチャ + カラーマップ
    ├─ build_quakes.py       USGS 震源カタログ + PB2002 プレート境界 → quakes.json (日本周辺の割合も集計)
    ├─ build_tide.py         気象庁の潮位推算値を調和解析し「太陽の潮のみ」を推定 → tide_<地点>.json
    ├─ tts_voicevox.py       VOICEVOX (既定: 青山龍星 ノーマル) でナレーション合成、モーラ長から字幕タイミング算出
    ├─ tts.py                Kokoro-82M 版 (script.json の engine を kokoro にすると使用)
    ├─ render.mjs            ヘッドレス Chromium で 1 フレームずつ描画 (並列・モーションブラー)
    ├─ audio.py              効果音・BGM の合成とミックス (ダッキング・リミッター)
    ├─ encode.sh             2 パス loudnorm + 2 パス H.264 で最終 MP4
    ├─ export_text.py        原稿 Markdown / SRT / JSON の書き出し
    └─ contact_sheet.py      確認用のコンタクトシート
```

## 必要環境

- Node.js 18+ と Playwright（Chromium。WebGL は SwiftShader で動作し GPU 不要）
- Python 3.13（numpy, scipy, pillow, netCDF4, pyshp, soundfile）
- Python 3.12（ナレーション用: `torch`(CPU) `kokoro>=0.9` `misaki[ja]` `soundfile`、`python -m unidic download`）
- FFmpeg（libx264, AAC）
- VOICEVOX CORE 0.16（`pip install voicevox_core-0.16.0-cp310-abi3-manylinux_2_34_x86_64.whl` と、公式ダウンローダ `download-linux-x64 --exclude c-api -o /opt/vvx/vc` で ONNX Runtime・辞書・音声モデルを取得。ダウンローダが表示する利用規約に同意が必要。場所は環境変数 `VOICEVOX_DIR`）
- 話者は `script.json` の `voicevox.speaker` / `style` で変更（男性の例: 青山龍星・玄野武宏・白上虎太郎・剣崎雌雄）。動画と概要欄に `VOICEVOX:<キャラクター名>` の表記が必要

```bash
npm install                                   # three, @fontsource/noto-sans-jp, pngjs
python3 -m venv /opt/ssvenv && /opt/ssvenv/bin/pip install numpy scipy pillow netCDF4 pyshp soundfile
uv venv -p python3.12 /opt/ttsvenv && VIRTUAL_ENV=/opt/ttsvenv uv pip install torch --index-url https://download.pytorch.org/whl/cpu \
  && VIRTUAL_ENV=/opt/ttsvenv uv pip install "kokoro>=0.9" "misaki[ja]" soundfile && /opt/ttsvenv/bin/python -m unidic download
./make.sh elnino 3                            # 3 並列で描画 (4 コア CPU で約 6 分)
```

部分的な確認: `node scripts/render.mjs --theme elnino --out build/elnino/preview --frames 0,300,600 --noblur`

## 新しいテーマを作る

1. `themes/elnino` を複製して `themes/<new>` を作る。
2. `script.json` の `lines`（原稿・字幕の区切り・開始時刻・最大尺）を書き換える。
3. `timeline.js` を書き換える。主な項目:
   - `camera.keys` … `{t, v:{lon, lat, w, pitch}, ease}`。`w` は画面幅に映る経度幅（小さいほど寄り）、`pitch` は俯角。
     高速移動は 0.35〜0.8 秒で `outExpo`、通常は 0.8〜1.5 秒で `premium`(cubic-bezier(0.22,1,0.36,1))、保持区間は `inOutSine` で毎秒 1〜3% のプッシュイン。
   - `camera.shakes` … 衝撃時のシェイク（0.1〜0.2 秒）。
   - `fan` … 3D オブジェクトの位置・大きさ・回転数エンベロープ・故障時刻。別の物体にする場合は `engine/fan.js` を参考に部品ごとに作る。
   - `streams`（流線）/ `decals`（地表の発光パッチ: warm・cold・dry）/ `sst`（データレイヤーのリビール）/
     `electric`・`sparks`・`smoke` / `ellipses`（手書き楕円）/ `labels`（水色の地名ラベル）/ `keywords`（中央の極太キーワード）/
     `clouds`・`rain`・`heat`（天候アイコン）/ `legend`・`caption` / `wipe`。
   - `props` … 3D 小道具 `{make, init(o, api), update(o, t, api)}`、`overlays` … 2D 描画関数 `(ctx, glow, t, api, props)`。テーマ固有の動きはここに関数で書ける。
   - `sfx` … `[秒, 効果音名, dB]`。効果音名は `scripts/audio.py` の `BUILDERS` を参照。`music` で BGM の構成点を指定。
4. データレイヤーを差し替える場合は `scripts/build_sst.py` を参考に、地図と同じ座標系（x = 経度を -330〜30 に展開、y = メルカトル Y[度]）のテクスチャを作る。
5. `./make.sh <new>`。

## デザイン仕様（共通）

- 色: 深海 #052B3B / 海洋 #08465B / 浅瀬 #19788C / 冷気 #38BDF8 / 発光ブルー #2563FF / 高温 #FF4D21 / 発光レッド #FF2020 / 黄 #FFD447 / 字幕 #FFFFFF
- ナレーション字幕: Noto Sans JP Bold 64px・白・画面上端から 70%・中央揃え・ドロップシャドウ・フェード
- 地名・補足: 水色・半透明・発光、地図座標に追従（投影計算で毎フレーム配置）
- メインキーワード: Noto Sans JP Black 150px・白文字・青グロー・立体影。スライドイン + 拡大 + ブラー + 108%→100% のオーバーシュート
- 3D オブジェクトの出現: 0→108%→100%（0.34 秒）。光源は地図の陰影と同じ北西上方。接地影 + シャドウマップ
- モーションブラー: カメラ速度に応じて 2〜6 サンプルのサブフレームを平均（シャッター角 180°）

## 制作時の品質確認

- 参考動画を 0.5 秒ごとに抽出して構成・カメラ・エフェクト・テロップ配置を分析。
- 全 1200 フレームを描画後、0.5 秒ごとのコンタクトシートと拡大切り出しで確認し、
  地図端の黒帯・データレイヤーの深度競合・扇風機の白飛び・世界地図での見切れなどを修正して再レンダリング。
- ナレーションは音声認識（faster-whisper small）で聞き取れることを確認。
- ラウドネスは ffmpeg ebur128 で計測し、ナレーションに対して BGM は約 -15dB 以下になるよう調整。

## 横動画・長尺の作り方（第4作で追加）

- `script.json` に `"width": 1920, "height": 1080, "fps": 30, "duration": "auto"` を指定すると横画面・長尺モードになる。
  - 各行の `start` を省略すると、前の行の終わり＋`gap` 秒で自動配置される。章の最初の行には `"chapter": n` と長めの `gap` を付ける。
  - `tts` に読み方を調整した文（ひらがな・読点）を書くと、字幕は `text` のまま音声だけ変えられる。
- `timeline.js` の `chapters`（章タイトル）、`props`（独自の 3D: `make` に関数を渡せる）、`overlays`（2D 描画）で章ごとの演出を組む。
- 描画は `node scripts/render.mjs --theme <名前> --out build/<名前>/segs --segments 300 --workers 3`。
  - 300 フレームごとに直接 MP4 化するので、画像の連番でディスクを使わない。途中で止めても、完成済みのセグメントは飛ばして再開できる。
- 書き出しは `./scripts/encode_long.sh <名前>`。全体版（2 パス・平均 12Mbps）と、章ごとの分割版（`out/<名前>_chapters/`）を作る。
- 「日本列島の誕生」のデータは `scripts/build_japan.py` で作成する（付加体の分布・標高と水深・日本の切り抜き・GPS 速度）。
