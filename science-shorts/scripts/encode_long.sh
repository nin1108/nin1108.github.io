#!/usr/bin/env bash
# 長尺 (セグメント描画) 用の最終書き出し:
#   1) セグメント MP4 を連結  2) 音声を 2 パス loudnorm (-14 LUFS)  3) 全体版 (2 パス H.264, 平均 12Mbps)
#   4) 章ごとの分割版 (各 100MB 未満を目安) — 章の区切りは timeline.json の chapters から
set -euo pipefail
THEME=${1:?theme}
ROOT=$(cd "$(dirname "$0")/.." && pwd); B="$ROOT/build/$THEME"; O="$ROOT/out"; mkdir -p "$O/${THEME}_chapters"
SPEC="$ROOT/themes/$THEME/script.json"
W=$(python3 -c "import json;print(json.load(open('$SPEC')).get('width',1920))"); H=$(python3 -c "import json;print(json.load(open('$SPEC')).get('height',1080))")
FPS=$(python3 -c "import json;print(json.load(open('$SPEC')).get('fps',30))"); TITLE=$(python3 -c "import json;print(json.load(open('$SPEC'))['title'])")
# 1) 連結
ls "$B"/segs/seg_*.mp4 | sort | sed "s/^/file '/; s/$/'/" > "$B/segs.txt"
ffmpeg -y -hide_banner -loglevel error -f concat -safe 0 -i "$B/segs.txt" -c copy "$B/video_concat.mp4"
# 2) ラウドネス
J=$(ffmpeg -hide_banner -nostats -i "$B/audio/mix.wav" -af loudnorm=I=-14:TP=-1.0:LRA=11:print_format=json -f null - 2>&1 | sed -n '/^{/,/^}/p')
get() { echo "$J" | python3 -c "import json,sys;print(json.load(sys.stdin)['$1'])"; }
ffmpeg -y -hide_banner -loglevel error -i "$B/audio/mix.wav" \
  -af "loudnorm=I=-14:TP=-1.0:LRA=11:measured_I=$(get input_i):measured_TP=$(get input_tp):measured_LRA=$(get input_lra):measured_thresh=$(get input_thresh):offset=$(get target_offset):linear=true,aresample=48000" \
  -c:a pcm_s24le "$B/audio/mix_norm.wav"
# 3) 全体版
OUT="$O/${THEME}_${W}x${H}_${FPS}fps.mp4"
cd "$B"
if [ -n "${CRF:-}" ]; then   # 画質固定 (平らな絵が多いピクトグラム版など): CRF=17 bash scripts/encode_long.sh <theme>
  ffmpeg -y -hide_banner -loglevel error -i video_concat.mp4 -i audio/mix_norm.wav -c:v libx264 -preset medium -profile:v high -level 4.2 -tune animation \
    -crf "$CRF" -maxrate 16M -bufsize 32M -g $((FPS*4)) -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 \
    -map 0:v -map 1:a -c:a aac -b:a 320k -ar 48000 -ac 2 -shortest -movflags +faststart -metadata title="$TITLE" "$OUT"
else
X264="-c:v libx264 -preset slow -profile:v high -level 4.2 -tune film -b:v 12M -maxrate 16M -bufsize 32M -g $((FPS*4)) -bf 3 -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709"
ffmpeg -y -hide_banner -loglevel error -i video_concat.mp4 $X264 -pass 1 -passlogfile "$B/x264" -an -f mp4 /dev/null
ffmpeg -y -hide_banner -loglevel error -i video_concat.mp4 -i audio/mix_norm.wav $X264 -pass 2 -passlogfile "$B/x264" \
  -map 0:v -map 1:a -c:a aac -b:a 320k -ar 48000 -ac 2 -shortest -movflags +faststart -metadata title="$TITLE" "$OUT"
fi
rm -f "$B"/x264*.log*
echo "$OUT"
# 4) 章ごとの分割版 (区切りで正確に切るため再エンコード)
python3 - "$B/timeline.json" > "$B/chapters.txt" <<'PY'
import json, sys
d = json.load(open(sys.argv[1])); cs = [c['t0'] - 0.4 for c in d.get('chapters', [])]
pts = [0.0] + cs + [d['duration']]
names = ['00_opening'] + [f"{i+1:02d}_{c['title']}" for i, c in enumerate(d.get('chapters', []))]
for n, a, b in zip(names, pts[:-1], pts[1:]): print(f"{a:.3f} {b:.3f} {n}")
PY
while read -r A Bt NAME; do
  ffmpeg -nostdin -y -hide_banner -loglevel error -ss "$A" -to "$Bt" -i "$OUT" -c:v libx264 -preset slow -crf 17 -maxrate 14M -bufsize 28M -pix_fmt yuv420p \
    -c:a aac -b:a 256k -movflags +faststart "$O/${THEME}_chapters/${NAME}.mp4"
done < "$B/chapters.txt"
ls -la "$O/${THEME}_chapters"
