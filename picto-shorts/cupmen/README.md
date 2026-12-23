# カップ麺の3分 (Shorts)

緑一色のピクトグラムによる無言コメディ。1080x1920 / 60fps / 22.6 秒。最後のコマが最初のコマにつながるループ構成。

- `cupmen.mp4` … 完成動画
- `render.py` … 映像 (skia-python で全コマを描画)。時間割は `T`、芝居は `MAN` / `NIN`、カメラは `CAMS`
- `sound.py` … 効果音 (すべて計算で合成。外部素材なし)

```
pip install skia-python numpy scipy pillow   # Linux では libegl1 libgl1 も必要
python render.py v.mp4 && python sound.py a.wav
ffmpeg -i v.mp4 -i a.wav -c:v copy -c:a aac -b:a 256k -movflags +faststart cupmen.mp4
```
