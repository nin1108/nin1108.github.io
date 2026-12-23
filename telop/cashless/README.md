# キャッシュレス納付のテロップ動画

納付方法を、ショート動画をフリックするような動きで見せる 15 秒の動画 (`mihon.mp4`、音なし)。

- `cashless_ymm4.zip` … 渡す用の一式 (プロジェクト・見本・書体)。使い方は中の `readme.txt`
- `build.py` … 台本と動き。`python3 build.py` で `cashless.ymmp` を作る
- `render.py` … `cashless.ymmp` を読んで見本と zip を作る: `python3 render.py NotoSansJP-Bold.ttf` (Pillow・numpy・ffmpeg が必要)
- 書体は Google Fonts の Noto Sans JP Bold (SIL OFL 1.1)
