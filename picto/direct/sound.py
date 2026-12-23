#!/usr/bin/env python3
"""ダイレクト納付アニメの音。使い方: python3 sound.py 出力フォルダ  (zenbu.wav と音ごとのファイル)"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../lib')); sys.dont_write_bytecode = True
from sfx import *
CLICK = 1.15  # scene.js の T と同じ
bgm(); slides(4.3)
for i, t in enumerate((.42, .55, .66, .8)): put('click', tap(1500 + 170 * (i % 3), .05), t, .035, -.4)  # キーを打つ音
put('click', tap(2100, .04), CLICK - .01, .16); put('click', tap(1300, .05), CLICK + .07, .10); put('click', chime(84, .8), CLICK + .04, .09); put('click', air(.32, 700, 2800, .6), CLICK + .06, .06, .1)
coin(1.38, 1.55, .6); finish(2.15, 3.2)
save_all(sys.argv[1])
