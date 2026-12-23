# ネコと棚 (Shorts)

オレンジ一色のピクトグラムによる無言コメディ。棚の物を次々に落とす黒ネコと、全部受け止めようとする男の話。1080x1920 / 60fps / 21.6 秒のループ構成。

- `neko.mp4` … 完成動画
- `render.py` … 映像。時間割は `T`、芝居は `MAN` / `CAT`、品物の動きは `item_at`、カメラは `cam`
- `sound.py` … 効果音とネコの声 (すべて計算で合成。外部素材なし)
- `../lib/` … 人形・図形・書き出し (`picto.py`) と効果音 (`synth.py`) の共通部品

```
pip install skia-python numpy scipy pillow   # Linux では libegl1 libgl1 も必要
python render.py v.mp4 && python sound.py a.wav
ffmpeg -i v.mp4 -i a.wav -c:v copy -c:a aac -b:a 256k -movflags +faststart neko.mp4
```
