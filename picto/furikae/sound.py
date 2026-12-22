#!/usr/bin/env python3
"""振替納税アニメの音をすべて計算で作る。使い方: python3 sound.py 出力フォルダ  (zenbu.wav と音ごとのファイル)"""
import os, sys, wave
import numpy as np
SR, DUR = 48000, 15.7
n = int(SR * DUR); rng = np.random.default_rng(3); STEMS = {}
CAL, DAY, BANK, DOC, COIN, FLY, CHECK, MSG, ARR, MUG, CHEER, OUT = 2.3, (3.2, 3.75, 4.3), 4.8, 5.0, (5.7, 6.35, 7.0), 1.0, 8.2, 9.1, 10.0, 11.35, 12.35, 14.1  # scene.js の T と同じ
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
chords = [(0.2, (48, 55, 60, 64, 71)), (4.0, (45, 52, 60, 64, 67)), (7.8, (41, 53, 57, 60, 64)), (10.0, (43, 50, 59, 62, 65)), (12.3, (48, 55, 60, 64, 67))]
for i, (t0, c) in enumerate(chords):
    d = (chords[i + 1][0] if i + 1 < len(chords) else 15.5) - t0 + .9; t = T(d); e = np.clip(t / .7, 0, 1) * np.clip((d - t) / 1.1, 0, 1); e = e * e * (3 - 2 * e)
    for k, m in enumerate(c): put('bgm', (np.sin(2 * np.pi * f(m) * t) + .35 * np.sin(2 * np.pi * f(m) * 2.003 * t) * .6 + .5 * np.sin(2 * np.pi * f(m) * 1.003 * t)) * e, t0, .034, (-.5, .3, -.2, .5, 0)[k])
for t0, m in [(.6, 67), (1.1, 71), (1.6, 76), (2.6, 74), (3.6, 71), (4.2, 72), (4.7, 76), (5.2, 79), (6.2, 76), (7.2, 72), (7.9, 69), (9.0, 72), (9.5, 76), (10.2, 74), (10.7, 71), (11.2, 74), (11.7, 77), (13.2, 79), (13.7, 76), (14.2, 72)]: put('bgm', mallet(m, 1.5, .6), t0, .062, .25 * np.sin(m))
# 効果音
put('slide', air(1.7, 180, 1100, .25), 0, .20, .2); put('slide', air(1.6, 180, 1200, .75), OUT, .17, -.2)
put('calendar', air(.4, 900, 4200, .3), CAL, .06); [put('calendar', tap(900 + 60 * i), d, .15) for i, d in enumerate(DAY)]; put('calendar', chime(79, 1.4), DAY[2] + .12, .13); put('calendar', chime(84, 1.4), DAY[2] + .22, .09)
put('bank', mallet(60, 1.4), BANK, .13, .3); put('bank', mallet(67, 1.4), BANK + .12, .11, .3); put('bank', air(.5, 900, 4000, .3), DOC, .05, .3)
for i, c in enumerate(COIN):
    put('coin', air(1.0, 400, 1900, .6), c, .06, .35)
    for k, m in enumerate((88, 93)): put('coin', chime(m + 2 * i, .7), c + FLY + .055 * k, .085, .35)
for k, m in enumerate((72, 76, 79, 84, 88)): put('complete', chime(m, 2.4), CHECK + .07 * k, .15, (-.1, .3, .1, .4, .2)[k])
put('complete', thump := fade(np.sin(2 * np.pi * (70 + 60 * np.exp(-T(.25) * 30)) * T(.25)) * np.exp(-T(.25) * 16)), CHECK, .3, .2)
put('notice', air(.9, 500, 2400, .5), MSG, .08, 0); put('notice', chime(83, 1.0), ARR, .12, -.4); put('notice', chime(88, 1.2), ARR + .13, .12, -.4)
put('mug', tap(520, .1), MUG, .22, -.2); put('mug', tap(1400, .06), MUG + .004, .07, -.2)
put('cheer', air(.3, 500, 2600, .7), CHEER - .2, .13, -.4); put('cheer', thump, CHEER + .05, .32, -.3)
for k, m in enumerate((79, 84, 91)): put('cheer', chime(m, 1.8), CHEER + .06 + .06 * k, .12, -.3)
put('cheer', thump, CHEER + .78, .16, -.3)

mix = sum(STEMS.values()); gain = .8 / np.abs(mix).max(); out = sys.argv[1]; os.makedirs(out, exist_ok=True)
def save(name, x):
    with wave.open(os.path.join(out, name + '.wav'), 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x * gain, -1, 1) * 32767).astype('<i2').tobytes())
save('zenbu', mix)
for k, s in STEMS.items():
    on = np.nonzero(np.abs(s).max(1) * gain > 1e-4)[0]; a = on[0] * 60 // SR; b = min(n, on[-1] + 480); save(k, s[a * SR // 60:b]); print(k, a, -(-(b - a * SR // 60) * 60 // SR))
