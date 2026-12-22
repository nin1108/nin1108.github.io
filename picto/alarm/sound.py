#!/usr/bin/env python3
"""効果音をすべて計算で作る (素材は不使用)。
使い方: python3 sound.py out.wav [音ごとに分けたファイルの出力先フォルダ]"""
import os, sys, wave
import numpy as np
SR, DUR = 48000, 5.4
n = int(SR * DUR); L = np.zeros(n); R = np.zeros(n); rng = np.random.default_rng(7)
# scene.js の T と同じ
TICK, RING, JOLT, LAND1, SLAM, LEAP, LAND2, SUN = .86, 1.0, 1.09, 1.72, 2.5, 3.14, 3.68, 3.95

STEMS, group = {}, 'sleep'
def put(sig, t, g=1.0, pan=0.0):
    i = int(t * SR); m = min(len(sig), n - i)
    if m > 0:
        a = (pan + 1) * np.pi / 4
        s = np.stack([sig[:m] * g * np.cos(a) * 1.414, sig[:m] * g * np.sin(a) * 1.414])
        L[i:i + m] += s[0]; R[i:i + m] += s[1]
        STEMS.setdefault(group, np.zeros((2, n)))[:, i:i + m] += s
def T(d): return np.arange(int(d * SR)) / SR
def band(x, lo, hi):
    F = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    return np.fft.irfft(F / (1 + (lo / np.maximum(f, 1)) ** 4) / (1 + (f / hi) ** 4), len(x))
def noise(d, lo, hi):
    x = band(rng.standard_normal(int(d * SR)), lo, hi); return x / np.abs(x).max()
def sweep(f): return np.sin(2 * np.pi * np.cumsum(f) / SR)
def fade(x, a=.003, b=.01):
    a, b = int(a * SR), int(b * SR); x = x.copy(); x[:a] *= np.linspace(0, 1, a); x[-b:] *= np.linspace(1, 0, b); return x
def whoosh(d, f0, f1, peak=.5):  # 帯域が動く風切り音
    x = rng.standard_normal(int(d * SR)); u = np.linspace(0, 1, len(x)); fc = f0 * (f1 / f0) ** np.sin(np.pi * u / 2)
    lo = bp = 0.; out = np.empty_like(x)
    for i in range(len(x)):
        k = 2 * np.sin(np.pi * fc[i] / SR); lo += k * bp; bp += k * (x[i] - lo - .9 * bp); out[i] = bp
    e = np.where(u < peak, (u / peak) ** 2, ((1 - u) / (1 - peak)) ** 1.6); return out / np.abs(out).max() * e
def thud(f0, f1, d): t = T(d); return fade(sweep(f1 + (f0 - f1) * np.exp(-t * 28)) * np.exp(-t * 5 / d))
def bell(f, d, parts=((1, 1), (2.76, .5), (5.4, .25), (8.93, .12))):
    t = T(d); return fade(sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t * (4 + 2 * r) / d) for r, a in parts), .001)

# 寝息と秒針
for t0, d, lo, hi, g in ((.02, .5, 250, 900, .05), (.53, .42, 500, 1700, .035)):
    x = noise(d, lo, hi) * np.sin(np.pi * np.linspace(0, 1, int(d * SR))) ** 1.5; put(x, t0, g, .1)
for t0, f, g in ((.02, 2300, .10), (.36, 1900, .12), (TICK, 2500, .26)):
    t = T(.05); put((np.sin(2 * np.pi * f * t) * .6 + noise(.05, 1500, 9000) * .8) * np.exp(-t * 130), t0, g, .3)
put(fade(thud(300, 190, .06)), TICK, .18, .3)

group = 'alarm'
# ベル: ハンマーが左右の鐘を交互に打つ
d = SLAM - RING; ring = np.zeros(int((d + .3) * SR)); step = 1 / 29
for k in range(int(d / step)):
    f = 1980 if k % 2 else 2260
    b = bell(f * (1 + rng.normal(0, .0012)), .26, ((1, 1), (1.51, .55), (2.37, .7), (3.6, .4), (4.9, .22))) * rng.uniform(.8, 1)
    i = int(k * step * SR); m = min(len(b), len(ring) - i); ring[i:i + m] += b[:m]
    c = noise(.012, 2500, 12000) * np.linspace(1, 0, 576); m = min(576, len(ring) - i); ring[i:i + m] += c[:m] * .7
ring /= np.abs(ring).max(); i = int(d * SR); ring[i:] *= np.exp(-np.arange(len(ring) - i) / SR * 70)
put(np.tanh(ring * 1.6), RING, .36, .28)
echo = band(ring, 300, 3500); put(echo, RING + .023, .10, -.6)

group = 'jump'
# 飛び起きる: びよーん + 毛布
t = T(.5); f = 210 + 420 * (1 - np.exp(-t * 9)) ; vib = 1 + .09 * np.sin(2 * np.pi * (24 - 20 * t) * t)
put(fade((sweep(f * vib) + .35 * sweep(2 * f * vib)) * np.exp(-t * 4.6), .004, .05), JOLT, .30)
put(whoosh(.42, 350, 2400, .3), JOLT, .34, -.15)
put(whoosh(.3, 700, 260, .6), 1.62, .13, -.3)
group = 'land'
put(thud(150, 62, .26), LAND1, .55); put(noise(.12, 200, 1500) * np.exp(-T(.12) * 34), LAND1, .20)
t = T(.3); put(fade(sweep(340 + 70 * np.sin(2 * np.pi * 9 * t)) * np.exp(-t * 14)), LAND1 + .02, .10)  # ばねの軋み
group = 'slap'
# 振りかぶって、叩く
put(whoosh(.17, 500, 3800, .8), SLAM - .15, .42, .1)
put(thud(210, 46, .42), SLAM, 1.0, .1); put(noise(.16, 300, 7000) * np.exp(-T(.16) * 32), SLAM, .62, .15)
for f, g in ((520, .22), (873, .18), (1391, .13)): put(bell(f, .2), SLAM + .004, g, .25)
put(bell(1980, .5) * .7 + bell(2260, .5) * .4, 2.865, .13, .3)  # 復活して「チン」
group = 'flip'
# 宙返り → 着地
put(whoosh(.52, 420, 2600, .45), LEAP - .02, .40, 0)
t = T(.36); put(fade(sweep(380 + 620 * np.sin(np.pi * t / .36)) * np.sin(np.pi * t / .36)), LEAP + .06, .07, -.1)
put(thud(165, 55, .3), LAND2, .72, -.1); put(noise(.14, 200, 2600) * np.exp(-T(.14) * 30), LAND2, .24, -.1)
group = 'morning'
# カーテン → 朝日
x = whoosh(.42, 1500, 3600, .6) * (1 + .5 * np.sin(2 * np.pi * 34 * T(.42))); put(x, 3.63, .16, -.2)
notes = [523.25, 659.25, 783.99, 987.77, 1174.66, 1567.98]
for k, f in enumerate(notes): put(bell(f, 1.25 - k * .06, ((1, 1), (2, .35), (3, .16), (4.2, .06))), SUN + .02 + k * .055, .16, (-.5, .4, -.2, .5, -.4, .2)[k])
t = T(DUR - SUN); env = np.sin(np.pi * np.clip(t / (DUR - SUN), 0, 1)) ** .8
for f, p in ((261.63, -.4), (392.0, .4), (493.88, -.2), (659.25, .3)): put((np.sin(2 * np.pi * f * t) + .5 * np.sin(2 * np.pi * f * 1.004 * t)) * env, SUN, .045, p)
for t0, f, p in ((4.22, 3300, -.6), (4.33, 3700, -.55), (4.42, 3500, -.5), (4.74, 4100, .6), (4.84, 3800, .6), (5.08, 3400, -.2), (5.17, 3900, -.1)):
    t = T(.075); put(fade(sweep(f + 900 * np.sin(np.pi * t / .075) - 6000 * t) * np.sin(np.pi * t / .075) ** 1.3), t0, .075, p)
put(bell(783.99, .4, ((1, 1), (2, .3))) , 5.1, .13); put(bell(1046.5, .3, ((1, 1), (2, .3))), 5.17, .15)

mix = raw = np.stack([L, R], 1)
mix = np.tanh(mix * 1.15) ; mix *= .84 / np.abs(mix).max()
k = int(.12 * SR); mix[-k:] *= np.linspace(1, 0, k)[:, None]
def save(path, x):
    with wave.open(path, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype('<i2').tobytes())
save(sys.argv[1], mix)
if len(sys.argv) > 2:  # 重ねると元の音と同じになるように分ける
    os.makedirs(sys.argv[2], exist_ok=True)
    gain = np.divide(mix, raw, out=np.zeros_like(raw), where=np.abs(raw) > 1e-7)
    for name, s in STEMS.items():
        x = s.T * gain; on = np.nonzero(np.abs(x).max(1) > 1e-4)[0]
        a = int(on[0] / SR * 60) * SR // 60; b = min(n, on[-1] + 480)  # 60fps のコマの頭から
        save(os.path.join(sys.argv[2], name + '.wav'), x[a:b]); print(name, a * 60 // SR, -(-(b - a) * 60 // SR))
