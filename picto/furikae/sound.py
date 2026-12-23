#!/usr/bin/env python3
"""振替納税アニメの音。使い方: python3 sound.py 出力フォルダ  (zenbu.wav と音ごとのファイル)"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../lib')); sys.dont_write_bytecode = True
from sfx import *
DAY = .95  # scene.js の T と同じ
bgm(); slides(4.3)
put('calendar', tap(960), DAY, .15); put('calendar', chime(79, 1.), DAY + .03, .12); put('calendar', chime(84, 1.), DAY + .1, .08)
coin(1.05, 1.3, .7); finish(2.0, 3.2)
save_all(sys.argv[1])
