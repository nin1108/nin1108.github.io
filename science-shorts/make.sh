#!/usr/bin/env bash
# 一括制作: 素材取得 → 地図/海面水温テクスチャ → ナレーション → フレーム描画 → 音響 → MP4
# 使い方: ./make.sh [theme] [workers]
set -euo pipefail
THEME=${1:-elnino}; WORKERS=${2:-3}
cd "$(dirname "$0")"
PY=${PY:-/opt/ssvenv/bin/python}        # numpy / scipy / pillow / netCDF4 / pyshp / soundfile
TTS_PY=${TTS_PY:-/opt/ttsvenv/bin/python} # Python 3.12 + kokoro + misaki[ja] (Kokoro は 3.13 未対応)
[ -f assets/raw/bmng_topo_bathy_200407_21600.jpg ] || ./scripts/fetch_assets.sh
[ -f assets/build/map_meta.json ] || $PY scripts/build_map.py
[ -f assets/build/sst_meta.json ] || $PY scripts/build_sst.py
[ -f assets/build/quakes.json ] || $PY scripts/build_quakes.py
[ -f assets/build/tide_OU.json ] || $PY scripts/build_tide.py OU 2025
[ -f assets/build/moon_color.jpg ] || $PY scripts/build_moon.py
grep -q map_detail_ariake assets/build/map_meta.json || $PY scripts/build_map.py --region-hr ariake bmng_D1_200407.jpg 90 90 129.3 131.3 32.3 33.8 240
grep -q map_detail_japan assets/build/map_meta.json || $PY scripts/build_map.py --region japan 118 160 18 52 80
ENGINE=$($PY -c "import json,sys;print(json.load(open('themes/$THEME/script.json')).get('engine','kokoro'))")
if [ "$ENGINE" = voicevox ]; then $PY scripts/tts_voicevox.py "$THEME"; else $TTS_PY scripts/tts.py "$THEME"; fi
node scripts/render.mjs --theme "$THEME" --out "build/$THEME/frames" --workers "$WORKERS"
$PY scripts/audio.py "$THEME"
./scripts/encode.sh "$THEME"
$PY scripts/export_text.py "$THEME"
