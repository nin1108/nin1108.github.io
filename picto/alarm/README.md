# アラームで起きるピクトグラム

約 5 秒のオリジナル ピクトグラムアニメ (`alarm.mp4`、1920×1080・60fps・音あり)。画像・音の素材は使わず、すべてコードで描いています。

- `scene.js` … 絵と動き。出来事の時刻は先頭の `T`、ポーズは `pose`、カメラは `cam` で調整します。
- `sound.py` … 効果音の生成 (numpy)。時刻は `scene.js` の `T` に合わせてあります。
- `render.cjs` … 書き出し: `node render.cjs alarm.mp4` (Playwright・ffmpeg・python3 が必要、約 1 分)
- `picto_alarm_ymm4.zip` … YMM4 (ゆっくりMovieMaker4) のプロジェクト一式。使い方は中の `readme.txt`。
- `ymm4/` … その生成スクリプト: `node ymm4/build.cjs 出力フォルダ`
