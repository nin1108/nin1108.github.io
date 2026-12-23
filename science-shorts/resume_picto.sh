#!/usr/bin/env bash
# 「日本列島の誕生」ピクトグラム版の続き: 残りの描画 → 音の合成 → 書き出し → 章分割
#   bash resume_picto.sh
# 描画済みの区間 (build/japan_birth_picto/segs/seg_*.mp4) は飛ばし、無い区間だけ描く。
# build/ が消えた新しい環境でも、リポジトリの音声と字幕データから全区間を描き直して完成できる。
set -euo pipefail
cd "$(dirname "$0")"; T=japan_birth_picto; B=build/$T
PY=${PYTHON:-python3}; [ -x /opt/ssvenv/bin/python ] && PY=${PYTHON:-/opt/ssvenv/bin/python}   # numpy / scipy / soundfile が必要
[ -d node_modules/three ] || npm ci
mkdir -p "$B/narration" "$B/segs"
for f in audio/japan_birth/voice/*.wav; do [ -f "$B/narration/$(basename "$f")" ] || cp "$f" "$B/narration/"; done
[ -f "$B/narration.json" ] || cp out/japan_birth_subtitles.json "$B/narration.json"
rm -f "$B"/segs/*.part.mp4                     # 途中で止まった書きかけの区間
node scripts/render.mjs --theme $T --segments 300 --workers "${WORKERS:-3}" --out "$B/segs"
N=$(ls "$B"/segs/seg_*.mp4 | wc -l); [ "$N" -eq 29 ] || { echo "区間が足りません: $N/29"; exit 1; }
"$PY" scripts/audio.py $T
CRF=17 bash scripts/encode_long.sh $T
