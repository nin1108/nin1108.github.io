#!/usr/bin/env python3
"""振替納税アニメの音をすべて計算で作る。使い方: python3 sound.py 出力フォルダ  (zenbu.wav と音ごとのファイル)"""
import os, sys, wave
import numpy as np
SR, DUR = 48000, 5.0
n = int(SR * DUR); rng = np.random.default_rng(3); STEMS = {}
DAY, BANK, COIN, FLY, CHECK, CHEER, OUT = .95, 1.05, 1.3, .7, 2.0, 3.2, 4.3  # scene.js の T と同じ
def put(g, x, t, v=1., pan=0.):
    i = int(t * SR); m = min(len(x), n - i); a = (pan + 1) * np.pi / 4; s = STEMS.setdefault(g, np.zeros((n, 2)))
    if m > 0: s[i:i + m, 0] += x[:m] * v * np.cos(a) * 1.414; s[i:i + m, 1] += x[:m] * v * np.sin(a) * 1.414
def T(d): return np.arange(int(d * SR)) / SR
def fade(x, a=.004, b=.03):
    x = x.copy(); a, b = int(a * SR), min(len(x), int(b * SR)); x[:a] *= np.linspace(0, 1, a); x[-b:] *= np.linspace(1, 0, b); return x
def f(m): return 440 * 2 ** ((m - 69) / 12)
def mallet(m, d=1.6, soft=1.): t = T(d); return fade((np.sin(2 * np.pi * f(m) * t) + .28 * soft * np.sin(2 * np.pi * f(m) * 4 * t) * np.exp(-t * 14) + .12 * np.sin(2 * np.pi * f(m) * 2 * t)) * np.exp(-t * 4.2 / d), .005, .1)
def chime(m, d=1.8): t = T(d); return fade(sum(a * np.sin(2 * np.pi * f(m) * r * t) * np.exp(-t * (2.4 + 1.6 * r) / d) for r, a in ((1, 1), (2, .3), (3, .14), (5.4, .05))), .003, .1)
def air(d, lo, hi, peak=.5):
    x = np.fft.rfft(rng.standard_normal(int(d * SR))); q = np.fft.rfftfreq(int(d * SR), 1 / SR); x = np.fft.irfft(x / (1 + (lo / np.maximum(q, 1)) ** 4) / (1 + (q / hi) ** 4), int(d * SR)); u = np.linspace(0, 1, len(x))
    return x / np.abs(x).max() * np.where(u < peak, np.sin(np.pi / 2 * u / peak), np.cos(np.pi / 2 * (u - peak) / (1 - peak))) ** 2
def tap(fr, d=.09): t = T(d); return fade(np.sin(2 * np.pi * fr * t * (1 + .4 * np.exp(-t * 90))) * np.exp(-t * 55), .001)

# BGM: ゆったりした和音と、まばらな木琴
chords = [(0.05, (48, 55, 60, 64, 71)), (1.95, (41, 53, 57, 60, 64)), (3.1, (48, 55, 60, 64, 67))]
for i, (t0, c) in enumerate(chords):
    d = (chords[i + 1][0] if i + 1 < len(chords) else 4.85) - t0 + (.6 if i < 2 else 0); t = T(d); e = np.clip(t / .3, 0, 1) * np.clip((d - t) / .7, 0, 1); e = e * e * (3 - 2 * e)
    for k, m in enumerate(c): put('bgm', (np.sin(2 * np.pi * f(m) * t) + .35 * np.sin(2 * np.pi * f(m) * 2.003 * t) * .6 + .5 * np.sin(2 * np.pi * f(m) * 1.003 * t)) * e, t0, .034, (-.5, .3, -.2, .5, 0)[k])
for t0, m in [(.2, 67), (.5, 71), (.8, 76), (1.5, 74), (2.6, 72), (2.85, 74), (3.7, 79), (4.0, 76)]: put('bgm', mallet(m, 1.5, .6), t0, .062, .25 * np.sin(m))
# 効果音
put('slide', air(.95, 180, 1200, .25), 0, .20, .2); put('slide', air(.72, 180, 1300, .75), OUT, .17, -.2)
put('calendar', tap(960), DAY, .15); put('calendar', chime(79, 1.), DAY + .03, .12); put('calendar', chime(84, 1.), DAY + .1, .08)
put('bank', mallet(60, 1.), BANK + .05, .12, .3)
put('coin', air(.7, 400, 1900, .6), COIN, .07, .35)
for k, m in enumerate((88, 93)): put('coin', chime(m, .7), COIN + FLY - .02 + .05 * k, .09, .35)
for k, m in enumerate((72, 76, 79, 84, 88)): put('complete', chime(m, 2.4), CHECK + .05 + .055 * k, .15, (-.1, .3, .1, .4, .2)[k])
put('complete', thump := fade(np.sin(2 * np.pi * (70 + 60 * np.exp(-T(.25) * 30)) * T(.25)) * np.exp(-T(.25) * 16)), CHECK, .3, .2)
put('cheer', air(.3, 500, 2600, .7), CHEER - .2, .13, -.4); put('cheer', thump, CHEER + .05, .32, -.3)
for k, m in enumerate((79, 84, 91)): put('cheer', chime(m, 1.8), CHEER + .06 + .06 * k, .12, -.3)
put('cheer', thump, CHEER + .66, .16, -.3)

mix = sum(STEMS.values()); gain = .8 / np.abs(mix).max(); out = sys.argv[1]; os.makedirs(out, exist_ok=True)
def save(name, x):
    with wave.open(os.path.join(out, name + '.wav'), 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x * gain, -1, 1) * 32767).astype('<i2').tobytes())
save('zenbu', mix)
for k, s in STEMS.items():
    on = np.nonzero(np.abs(s).max(1) * gain > 1e-4)[0]; a = on[0] * 60 // SR; b = min(n, on[-1] + 480); save(k, s[a * SR // 60:b]); print(k, a, -(-(b - a * SR // 60) * 60 // SR))
