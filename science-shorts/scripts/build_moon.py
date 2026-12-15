#!/usr/bin/env python3
"""NASA SVS CGI Moon Kit の画像を描画用に変換する (カラー 4096x2048 JPEG + 起伏 1024x512)。"""
import os
import numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = os.path.join(ROOT, 'assets', 'raw', 'moon'); O = os.path.join(ROOT, 'assets', 'build')
a = np.asarray(Image.open(os.path.join(R, 'lroc_color_poles_4k.tif')))
if a.dtype != np.uint8: a = (a / (65535 if a.max() > 255 else 255) * 255).astype(np.uint8)
Image.fromarray(a[..., :3]).convert('RGB').save(os.path.join(O, 'moon_color.jpg'), quality=92)
Image.open(os.path.join(R, 'ldem_3_8bit.jpg')).convert('L').save(os.path.join(O, 'moon_bump.jpg'), quality=92)
print('moon textures written')
