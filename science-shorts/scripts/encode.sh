#!/usr/bin/env bash
# PNG 連番 + ミックス音声 → 最終 MP4 (H.264 High / 60fps / 1080x1920 / AAC 48kHz)
# ラウドネスは 2 パスの loudnorm で -14 LUFS / TP -1.0 dB に揃える (SNS 向け)。
set -euo pipefail
THEME=${1:-elnino}
ROOT=$(cd "$(dirname "$0")/.." && pwd)
B="$ROOT/build/$THEME"
OUT="$ROOT/out/${THEME}_1080x1920_60fps.mp4"
mkdir -p "$ROOT/out"
TITLE=$(python3 -c "import json;print(json.load(open('$ROOT/themes/$THEME/script.json'))['title'])")

# 1) ラウドネス測定 → 線形ゲインで正規化
J=$(ffmpeg -hide_banner -nostats -i "$B/audio/mix.wav" -af loudnorm=I=-14:TP=-1.0:LRA=11:print_format=json -f null - 2>&1 | sed -n '/^{/,/^}/p')
MI=$(echo "$J" | python3 -c 'import json,sys;d=json.load(sys.stdin);print(d["input_i"])')
MTP=$(echo "$J" | python3 -c 'import json,sys;d=json.load(sys.stdin);print(d["input_tp"])')
MLRA=$(echo "$J" | python3 -c 'import json,sys;d=json.load(sys.stdin);print(d["input_lra"])')
MTH=$(echo "$J" | python3 -c 'import json,sys;d=json.load(sys.stdin);print(d["input_thresh"])')
OFF=$(echo "$J" | python3 -c 'import json,sys;d=json.load(sys.stdin);print(d["target_offset"])')
ffmpeg -y -hide_banner -loglevel error -i "$B/audio/mix.wav" \
  -af "loudnorm=I=-14:TP=-1.0:LRA=11:measured_I=$MI:measured_TP=$MTP:measured_LRA=$MLRA:measured_thresh=$MTH:offset=$OFF:linear=true,aresample=48000" \
  -c:a pcm_s24le "$B/audio/mix_norm.wav"

# 2) 映像: 2 パス VBR (平均 24Mbps / 最大 32Mbps) — 高精細な地図テクスチャを崩さないための高ビットレート
VF="format=yuv420p,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv"
X264="-c:v libx264 -preset slow -profile:v high -level 5.1 -tune film -b:v 24M -maxrate 32M -bufsize 48M -g 120 -bf 3 -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709"
cd "$B"
ffmpeg -y -hide_banner -loglevel error -framerate 60 -i frames/f_%05d.png -vf "$VF" $X264 -pass 1 -passlogfile "$B/x264" -an -f mp4 /dev/null
ffmpeg -y -hide_banner -loglevel error -framerate 60 -i frames/f_%05d.png -i audio/mix_norm.wav -vf "$VF" $X264 -pass 2 -passlogfile "$B/x264" \
  -c:a aac -b:a 320k -ar 48000 -ac 2 -shortest -movflags +faststart \
  -metadata title="$TITLE" "$OUT"
rm -f "$B"/x264*.log*
echo "$OUT"
