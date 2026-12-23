# 釣り (Shorts)

青一色のピクトグラムによる無言コメディ。ポイ捨てした空き缶が、海底の河童から返ってくる。1080x1920 / 60fps / 22 秒のループ構成。

- `tsuri.mp4` … 完成動画
- `render.py` … 映像。時間割は `T`、芝居は `MAN` / `KAP1` / `KAP2`、カメラは `CAMS`
- `sound.py` … 効果音 (すべて計算で合成。外部素材なし)
- `../lib/` … 人形・図形・書き出し (`picto.py`) と効果音 (`synth.py`) の共通部品

```
pip install skia-python numpy scipy pillow   # Linux では libegl1 libgl1 も必要
python render.py v.mp4 && python sound.py a.wav
ffmpeg -i v.mp4 -i a.wav -c:v copy -c:a aac -b:a 256k -movflags +faststart tsuri.mp4
```
