#!/usr/bin/env python3
"""PNG 連番からコンタクトシート (確認用) を作る: contact_sheet.py <dir> <out.jpg> [cols] [width]"""
import sys, glob, os
from PIL import Image, ImageDraw
d, out = sys.argv[1], sys.argv[2]
cols = int(sys.argv[3]) if len(sys.argv) > 3 else 5
tw = int(sys.argv[4]) if len(sys.argv) > 4 else 300
fs = sorted(glob.glob(os.path.join(d, 'f_*.png')))
th = int(tw * 1920 / 1080)
rows = (len(fs) + cols - 1) // cols
sheet = Image.new('RGB', (cols * tw, rows * th), (20, 20, 20))
dr = ImageDraw.Draw(sheet)
for i, f in enumerate(fs):
    im = Image.open(f).convert('RGB').resize((tw, th), Image.LANCZOS)
    x, y = (i % cols) * tw, (i // cols) * th
    sheet.paste(im, (x, y))
    n = int(os.path.basename(f)[2:7])
    dr.text((x + 6, y + 6), f'{n} ({n/60:.2f}s)', fill=(255, 255, 0))
sheet.save(out, quality=88)
