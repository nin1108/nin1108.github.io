#!/usr/bin/env python3
"""効果音・BGM をすべて数式から合成し、ナレーションとミックスする (外部音源なし・決定論的)。

入力: build/<theme>/timeline.json (効果音キュー, 扇風機の回転数, 風の強さ, 音楽構成)
      build/<theme>/narration/*.wav
出力: build/<theme>/audio/{narration,bgm,sfx,mix}.wav (48kHz / 24bit / ステレオ)
      build/<theme>/audio/sfx/<name>.wav (個別の効果音)
"""
import json, os, sys
import numpy as np
import soundfile as sf
from scipy import signal

SR = 48000
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
theme = sys.argv[1] if len(sys.argv) > 1 else 'elnino'
B = os.path.join(ROOT, 'build', theme)
OUT = os.path.join(B, 'audio'); os.makedirs(os.path.join(OUT, 'sfx'), exist_ok=True)
TL = json.load(open(os.path.join(B, 'timeline.json')))
DUR = TL['duration']
N = int(round(DUR * SR))
rs = np.random.default_rng(1234)


def db(x): return 10 ** (x / 20)
def t_(d): return np.arange(int(d * SR)) / SR
def noise(d, seed): return np.random.default_rng(seed).standard_normal(int(d * SR))
def bp(x, lo, hi, order=2): return signal.sosfilt(signal.butter(order, [lo, hi], 'bandpass', fs=SR, output='sos'), x)
def lp(x, f, order=2): return signal.sosfilt(signal.butter(order, f, 'lowpass', fs=SR, output='sos'), x)
def hp(x, f, order=2): return signal.sosfilt(signal.butter(order, f, 'highpass', fs=SR, output='sos'), x)


def env_points(points, t):
    """timeline.js の env と同じ形式 [[t, v, ease], ...] を時刻配列で評価 (補間は inOutSine 近似)."""
    out = np.full_like(t, points[0][1], dtype=np.float64)
    for (t0, v0, *_), (t1, v1, *_) in zip(points[:-1], points[1:]):
        m = (t >= t0) & (t <= t1)
        u = np.clip((t[m] - t0) / max(1e-6, t1 - t0), 0, 1)
        out[m] = v0 + (v1 - v0) * (-(np.cos(np.pi * u) - 1) / 2)
    out[t > points[-1][0]] = points[-1][1]
    return out


def tvfilter_lp(x, fc, q=0.7):
    """時変ローパス (状態変数フィルタ, サンプル単位でカットオフを変化)."""
    y = np.zeros_like(x); low = band = 0.0
    f = 2 * np.sin(np.pi * np.clip(fc, 20, SR / 6) / SR)
    for i in range(len(x)):
        high = x[i] - low - q * band
        band += f[i] * high; low += f[i] * band
        y[i] = low
    return y


def stereo(x, pan=0.0, width=0.0, seed=0):
    l = x * np.sqrt(0.5 * (1 - pan)); r = x * np.sqrt(0.5 * (1 + pan))
    if width > 0:
        d = int(0.011 * SR * width)
        r = np.concatenate([np.zeros(d), r[:-d]]) if d > 0 else r
    return np.stack([l, r], 1)


def reverb(x, decay=1.6, mix=0.25, seed=7):
    n = int(decay * SR)
    r = np.random.default_rng(seed)
    tt = np.arange(n) / SR
    ir = np.stack([r.standard_normal(n), r.standard_normal(n)], 1) * np.exp(-tt * 6.9 / decay)[:, None]
    ir[:, 0] = lp(ir[:, 0], 6000); ir[:, 1] = lp(ir[:, 1], 6000)
    ir /= np.sqrt((ir ** 2).sum(0, keepdims=True))
    if x.ndim == 1: x = np.stack([x, x], 1)
    wet = np.stack([signal.fftconvolve(x[:, c], ir[:, c])[:len(x)] for c in range(2)], 1)
    return x * (1 - mix) + wet * mix


def norm(x, peak=0.9):
    m = np.abs(x).max()
    return x * (peak / m) if m > 0 else x


# ---------------------------------------------------------------- 効果音
def sfx_whoosh(d=0.55, lo=300, hi=3500, seed=1, big=False):
    t = t_(d); n = noise(d, seed)
    u = t / d
    fc = lo + (hi - lo) * np.sin(np.pi * u) ** 1.5
    x = tvfilter_lp(n, fc, q=0.35) - 0.5 * tvfilter_lp(n, fc * 0.35, q=0.5)
    e = np.sin(np.pi * np.clip(u * 1.15, 0, 1)) ** 2
    x = x * e
    if big:
        sub = np.sin(2 * np.pi * np.cumsum(70 - 35 * u) / SR) * np.exp(-((u - 0.55) / 0.25) ** 2)
        x = x + 0.6 * sub
    pan = np.clip(-0.8 + 1.6 * u, -1, 1)
    return np.stack([x * np.sqrt(0.5 * (1 - pan)), x * np.sqrt(0.5 * (1 + pan))], 1)


def sfx_pop(up=False):
    d = 0.22; t = t_(d)
    f = (260 + 520 * (t / d) ** 0.4) if up else (720 * np.exp(-t * 28) + 230)
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.sin(ph) * np.exp(-t * (18 if not up else 14)) + 0.25 * np.sin(2 * ph) * np.exp(-t * 30)
    x += 0.3 * hp(noise(d, 3), 2000) * np.exp(-t * 120)
    return stereo(x, 0, 0.3)


def sfx_blip():
    d = 0.16; t = t_(d)
    x = (np.sin(2 * np.pi * 1320 * t + 2.5 * np.sin(2 * np.pi * 660 * t)) * 0.6 + np.sin(2 * np.pi * 1980 * t) * 0.3) * np.exp(-t * 32)
    x2 = np.sin(2 * np.pi * 2640 * t) * np.exp(-np.maximum(0, t - 0.05) * 40) * (t > 0.05) * 0.35
    return reverb(stereo(x + x2, 0.1, 0.5), 0.6, 0.25, 3)


def sfx_sub_hit():
    d = 1.2; t = t_(d)
    f = 38 + 60 * np.exp(-t * 9)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 3.2)
    x += 0.5 * lp(noise(d, 5), 400) * np.exp(-t * 20)
    return stereo(np.tanh(1.5 * x), 0, 0)


def sfx_impact():
    d = 2.2; t = t_(d)
    f = 42 + 90 * np.exp(-t * 7)
    boom = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 2.2)
    crack = bp(noise(d, 9), 200, 5000) * np.exp(-t * 14)
    x = np.tanh(1.8 * boom) + 0.45 * crack
    return reverb(stereo(x, 0, 0.4), 2.4, 0.3, 11)


def sfx_impact_small():
    d = 0.5; t = t_(d)
    x = np.sin(2 * np.pi * np.cumsum(55 + 80 * np.exp(-t * 15)) / SR) * np.exp(-t * 9)
    x += 0.5 * bp(noise(d, 21), 300, 3000) * np.exp(-t * 25)
    return stereo(np.tanh(x * 1.4), 0, 0.2)


def sfx_zap(d=0.6, seed=4):
    t = t_(d); r = np.random.default_rng(seed)
    # 不規則な放電パルス + 120Hz の唸り
    x = np.zeros_like(t)
    k = 0
    while k < len(t):
        k += int(r.exponential(0.006) * SR) + 1
        if k >= len(t): break
        L = int(r.uniform(0.0005, 0.004) * SR)
        x[k:k + L] += r.standard_normal(min(L, len(t) - k)) * r.uniform(0.3, 1.0)
    buzz = np.sign(np.sin(2 * np.pi * 120 * t)) * 0.25 + np.sin(2 * np.pi * 240 * t) * 0.15
    flick = (r.random(len(t) // 400 + 1) > 0.3).repeat(400)[:len(t)].astype(float)
    x = hp(x, 900) + bp(buzz * flick, 100, 4000)
    x *= np.exp(-t * 3.5) * (1 - np.exp(-t * 300))
    return reverb(stereo(x, 0.15, 0.6), 0.8, 0.2, 5)


def sfx_sparks(d=0.9, seed=6):
    t = t_(d); r = np.random.default_rng(seed); x = np.zeros_like(t)
    for _ in range(140):
        k = int(min(d * 0.95, r.exponential(0.16)) * SR)
        L = int(0.0015 * SR)
        x[k:k + L] += r.standard_normal(L) * r.uniform(0.2, 1)
    x = hp(x, 2500) * np.exp(-t * 3)
    return stereo(x, 0.2, 0.8)


def sfx_air_rumble(d=1.8, seed=8):
    t = t_(d)
    x = lp(noise(d, seed), 90, 4) * 6 + np.sin(2 * np.pi * 36 * t) * 0.3
    x *= np.sin(np.pi * t / d) ** 2
    return stereo(x, 0, 0.5)


def sfx_riser(d=3.0, seed=10):
    t = t_(d); u = t / d
    n = tvfilter_lp(noise(d, seed), 300 + 5000 * u ** 2, q=0.4)
    tone = np.sin(2 * np.pi * np.cumsum(180 + 520 * u ** 1.6) / SR) * 0.25
    x = (n * 0.8 + tone) * u ** 1.8 * (1 - np.clip((u - 0.92) / 0.08, 0, 1))
    return reverb(stereo(x, 0, 0.7), 1.2, 0.3, 12)


def sfx_scribble(d=0.55, seed=13):
    t = t_(d)
    x = bp(noise(d, seed), 1800, 6000) * (0.5 + 0.5 * np.sin(2 * np.pi * 23 * t) ** 2) * np.sin(np.pi * t / d) ** 0.6
    return stereo(x, -0.2, 0.3)


def sfx_shimmer(d=1.6):
    t = t_(d); x = np.zeros_like(t)
    for i, f in enumerate([1760, 2217, 2637, 3520, 4434]):
        x += np.sin(2 * np.pi * f * t + i) * np.exp(-t * (2.4 + i * 0.4)) / (i + 1.5)
    x *= 0.6 + 0.4 * np.sin(2 * np.pi * 9 * t)
    return reverb(stereo(x, 0, 0.6), 1.8, 0.45, 14)


def sfx_rain(d=3.2, seed=15):
    t = t_(d)
    hiss = bp(noise(d, seed), 2500, 9000) * 0.35
    r = np.random.default_rng(seed + 1); drops = np.zeros_like(t)
    for _ in range(400):
        k = r.integers(0, len(t) - 200); drops[k:k + 120] += r.standard_normal(120) * np.exp(-np.arange(120) / 25) * r.uniform(0.1, 0.6)
    x = (hiss + bp(drops, 1500, 7000)) * np.clip(t / 0.5, 0, 1) * np.clip((d - t) / 0.8, 0, 1)
    return stereo(x, 0, 1.0)


def fan_and_wind():
    """扇風機の回転音 (回転数に追従) と風の音を全尺で生成。故障時はピッチが下がって止まる。"""
    t = np.arange(N) / SR
    rps = env_points(TL['fanRps'], t)
    wind = env_points(TL['wind'], t) if TL.get('wind') else np.zeros_like(t)
    if not rps.any() and not wind.any(): return np.zeros((N, 2))   # 使わないテーマでは計算しない
    bpf = rps * 3                                   # 羽根通過周波数
    ph = 2 * np.pi * np.cumsum(bpf) / SR
    motor_ph = 2 * np.pi * np.cumsum(rps * 7.5) / SR
    level = np.clip(rps / 13, 0, 1)
    hum = (np.sin(motor_ph) * 0.35 + np.sin(2 * motor_ph) * 0.2 + np.sin(3.01 * motor_ph) * 0.1) * level ** 1.2
    chop = (0.6 + 0.4 * np.sin(ph)) * tvfilter_lp(noise(DUR, 31), 300 + 1600 * level, q=0.5) * level * 0.7
    fan = hum + chop
    # 風 (2ch 非相関)
    gust = 0.8 + 0.2 * np.sin(2 * np.pi * 0.7 * t) * np.sin(2 * np.pi * 0.23 * t + 1)
    wl = bp(noise(DUR, 41), 250, 1800) * wind * gust
    wr = bp(noise(DUR, 42), 250, 1800) * wind * gust
    return np.stack([fan * 0.9 + wl * 0.6, fan * 0.9 + wr * 0.6], 1)


def sfx_tick_bed(d=2.7, seed=17):
    """震源が次々に光る: 密度が上がっていく電子的なクリック。"""
    t = t_(d); r = np.random.default_rng(seed); x = np.zeros_like(t)
    k = 0.0
    while k < d - 0.03:
        k += r.exponential(0.05 * (1 - 0.75 * k / d))
        i0 = int(k * SR); L = int(0.018 * SR)
        if i0 + L >= len(t): break
        f = r.uniform(1800, 4200); tt = np.arange(L) / SR
        x[i0:i0 + L] += np.sin(2 * np.pi * f * tt) * np.exp(-tt * 260) * r.uniform(0.3, 1.0)
    return reverb(stereo(x, 0, 0.8), 0.7, 0.25, 18)


def sfx_creak(d=2.3, seed=19):
    """ひずみが溜まる: 低いきしみ + 高まる緊張音。"""
    t = t_(d); u = t / d; r = np.random.default_rng(seed)
    f = 70 + 40 * u + 6 * np.sin(2 * np.pi * 3 * t)
    groan = signal.sawtooth(2 * np.pi * np.cumsum(f) / SR) * (0.4 + 0.6 * (r.random(len(t) // 600 + 1) > 0.4).repeat(600)[:len(t)])
    groan = bp(groan, 80, 900) * u ** 1.5
    hiss = tvfilter_lp(noise(d, seed), 200 + 2500 * u ** 2, q=0.5) * u ** 2 * 0.6
    return reverb(stereo(groan + hiss, 0, 0.5), 1.0, 0.2, 20)


def sfx_quake(d=3.2, seed=23):
    """地鳴り: 割れる音 + 低いうなり (徐々に減衰)。"""
    t = t_(d)
    crack = hp(noise(d, seed), 800) * np.exp(-t * 18) * 0.9
    rumble = lp(noise(d, seed + 1), 120, 4) * 9 * np.exp(-t * 1.1) * (1 - np.exp(-t * 40))
    rumble *= 0.7 + 0.3 * np.sin(2 * np.pi * 7 * t + np.sin(2 * np.pi * 1.3 * t))
    boom = np.sin(2 * np.pi * np.cumsum(34 + 40 * np.exp(-t * 6)) / SR) * np.exp(-t * 1.6)
    return reverb(stereo(np.tanh(1.5 * (rumble + boom)) + crack, 0, 0.6), 2.0, 0.3, 24)


def sfx_line_draw(d=0.9, seed=29):
    t = t_(d); u = t / d
    x = tvfilter_lp(noise(d, seed), 800 + 5000 * u, q=0.3) * np.sin(np.pi * u) ** 0.7
    x += np.sin(2 * np.pi * np.cumsum(500 + 900 * u) / SR) * 0.15 * np.sin(np.pi * u)
    return stereo(x, -0.3 + 0.6 * 0, 0.5)


def sfx_water(d=3.4, seed=31):
    """潮の満ち引き: ゆっくり寄せては返す水音。"""
    t = t_(d)
    swell = 0.55 + 0.45 * np.sin(2 * np.pi * 1.0 * t - 1.2)
    x = tvfilter_lp(noise(d, seed), 350 + 1400 * swell, q=0.4) * swell
    x += 0.25 * bp(noise(d, seed + 1), 2000, 6000) * swell ** 3
    x *= np.clip(t / 0.3, 0, 1) * np.clip((d - t) / 0.6, 0, 1)
    return reverb(stereo(x, 0, 0.9), 1.2, 0.3, 32)


# ---------------------------------------------------------------- コメディ用の効果音
def _tone(f, t): return np.sin(2 * np.pi * np.cumsum(np.broadcast_to(f, t.shape)) / SR)
def _place(d, items):
    x = np.zeros(int(d * SR))
    for t0, y in items:
        i = int(t0 * SR); L = min(len(y), len(x) - i)
        if L > 0: x[i:i + L] += y[:L]
    return x
def _knock(f=900, d=0.09, k=60): t = t_(d); return (_tone(f, t) + 0.5 * _tone(f * 2.7, t)) * np.exp(-t * k)
def _thud(f=70, d=0.25, k=18): t = t_(d); return _tone(f + 90 * np.exp(-t * 40), t) * np.exp(-t * k) + 0.25 * lp(noise(d, 3), 900) * np.exp(-t * 60)
def _slide(a, b, d, vib=0.0): t = t_(d); u = t / d; f = a * (b / a) ** u * (1 + vib * np.sin(2 * np.pi * 9 * t)); return (_tone(f, t) + 0.18 * _tone(2 * f, t)) * np.sin(np.pi * np.clip(u, 0, 1)) ** 0.35
def _boing(f=150, d=0.7): t = t_(d); w = f * (1 + 0.55 * np.sin(2 * np.pi * (15 - 8 * t / d) * t) * np.exp(-t * 2)); return (_tone(w, t) + 0.5 * _tone(2 * w, t) + 0.3 * _tone(3 * w, t)) * np.exp(-t * 5)
def _metal(d=1.0, f=520): t = t_(d); return sum(_tone(f * r, t) * np.exp(-t * (4 + i * 2.2)) / (1 + i * .6) for i, r in enumerate([1, 1.48, 2.09, 2.56, 3.39, 4.7])) + 0.5 * bp(noise(d, 7), 1500, 7000) * np.exp(-t * 60)
def _brass(f, d): t = t_(d); return lp(signal.sawtooth(2 * np.pi * f * t) + signal.sawtooth(2 * np.pi * f * 1.004 * t), 2600) * np.minimum(1, t / .02) * np.minimum(1, (d - t) / .06)
def _poff(d=0.5): t = t_(d); return lp(noise(d, 12), 1100, 2) * 3 * np.exp(-t * 9) * np.minimum(1, t / .01)
def _burst(d, n, lo, hi, L, seed, amp=1.0):
    r = np.random.default_rng(seed); x = np.zeros(int(d * SR))
    for _ in range(n):
        k = int(r.uniform(0, d * .9) * SR); m = int(L * SR); y = r.standard_normal(m) * np.exp(-np.arange(m) / m * 5) * r.uniform(.3, 1); q = min(m, len(x) - k); x[k:k + q] += y[:q]
    return bp(x, lo, hi) * amp
def _mono(x, pan=0, rev=0.0): y = stereo(x, pan, 0.25); return reverb(y, 0.7, rev, 9) if rev else y

COMIC = {
    'steps': lambda: _mono(_place(0.9, [(i * .16, _knock(420 + 60 * (i % 2), .06, 90) + _thud(90, .08, 60)[:int(.06 * SR)]) for i in range(5)])),
    'ding': lambda: _mono(_metal(1.2, 1320) * .6, 0, .2),
    'slide_down': lambda: _mono(_slide(1500, 280, .62, .02), 0, .12), 'slide_up': lambda: _mono(_slide(320, 1700, .55, .02), 0, .12),
    'surprise': lambda: _mono(_place(.5, [(0, _slide(880, 990, .07)), (.08, _slide(1320, 1500, .16))])),
    'crash': lambda: _mono(_place(1.3, [(0, _thud(80, .4, 9)), (.02, _burst(.9, 90, 900, 9000, .03, 5, 2.2)), (.3, _metal(.8, 700) * .4)]), 0, .15),
    'gan': lambda: _mono(_metal(1.4, 330) + np.pad(_thud(75, .4, 10) * 1.6, (0, int(1.4 * SR) - int(.4 * SR))), 0, .18),
    'stomp': lambda: _mono(np.tanh(_thud(48, .7, 7) * 2.4)), 'wood': lambda: _mono(_knock(1150, .12, 45)),
    'rip': lambda: _mono(bp(noise(.4, 14), 900, 7500) * (0.4 + 0.6 * (signal.sawtooth(2 * np.pi * 48 * t_(.4)) > 0)) * np.exp(-t_(.4) * 4)),
    'spring': lambda: _mono(_boing(170, .8)), 'bonk': lambda: _mono(_place(.5, [(0, _knock(310, .3, 16) * 1.3), (0, _thud(110, .3, 16))]), 0, .1),
    'tada': lambda: _mono(_place(1.1, [(0, _brass(392, .11)), (.14, _brass(523.25, .7) * .8), (.14, _brass(659.3, .7) * .7), (.14, _brass(784, .7) * .6)]), 0, .22),
    'birds': lambda: _mono(_place(1.4, [(i * .17, _slide(2600 + 300 * (i % 3), 3300, .09) * .8) for i in range(8)]), .1, .15), 'bird': lambda: _mono(_place(1, [(0, _slide(2400, 3000, .12)), (.18, _slide(2700, 2300, .16)), (.55, _slide(2500, 3100, .12))]), -.3, .25),
    'rewind': lambda: _mono(_place(3.2, [(0, (_tone(700 + 500 * np.sin(2 * np.pi * 11 * t_(3.1)) + 260 * t_(3.1), t_(3.1)) * .5 + .35 * bp(noise(3.1, 6), 1500, 6000)) * np.minimum(1, t_(3.1) / .1) * np.minimum(1, (3.1 - t_(3.1)) / .2))])),
    'peta': lambda: _mono(_place(.2, [(0, lp(noise(.12, 8), 1800) * np.exp(-t_(.12) * 45) * 2), (0, _slide(420, 170, .1))])),
    'conveyor': lambda: _mono(_place(3, [(i * .15, _knock(240 + 30 * (i % 2), .08, 50)) for i in range(18)])),
    'splash': lambda: _mono(_place(1.3, [(0, lp(noise(1.2, 21), 2600) * 2 * np.exp(-t_(1.2) * 5)), (.05, _burst(1.1, 60, 700, 4500, .025, 22, 1.4)), (0, _slide(300, 90, .2))]), 0, .15),
    'pull': lambda: _mono(_slide(230, 340, .3, .06) * .7 + .3 * bp(noise(.3, 4), 300, 1200)), 'stretch': lambda: _mono(_slide(180, 620, 1.2, .05) * (.6 + .4 * np.sin(2 * np.pi * 21 * t_(1.2)))),
    'crack': lambda: _mono(_place(1.3, [(0, _thud(60, .6, 6) * 1.2), (0, _burst(1.2, 40, 400, 6000, .02, 25, 2.4))]), 0, .12),
    'door': lambda: _mono(_place(1.8, [(0, bp(signal.sawtooth(2 * np.pi * np.cumsum(95 + 45 * np.sin(np.pi * t_(1.4) / 1.4)) / SR), 200, 1600) * np.sin(np.pi * t_(1.4) / 1.4)), (1.4, _thud(80, .35, 11) * 1.3)]), 0, .2),
    'spin': lambda: _mono(_place(1.8, [(sum(.07 * 1.13 ** j for j in range(i)), _slide(500, 900, .06) * (1 - i / 14)) for i in range(12)])),
    'push': lambda: _mono(_place(.45, [(0, _slide(120, 210, .3, .08)), (0, .5 * lp(noise(.3, 41), 700) * np.sin(np.pi * t_(.3) / .3))])),
    'angry': lambda: _mono(_place(.5, [(i * .09, _brass(146, .07)) for i in range(4)])),
    'bubbles': lambda: _mono(_place(2.2, [(.1 + i * .17 + .05 * (i % 3), _slide(280 + 60 * (i % 4), 760, .08)) for i in range(11)]), 0, .2),
    'shiver': lambda: _mono(_place(.85, [(i * .045, _knock(1500 + 200 * (i % 2), .03, 130)) for i in range(17)])),
    'trumpet': lambda: _mono(lp(signal.sawtooth(2 * np.pi * np.cumsum(330 + 330 * np.sin(np.pi * np.clip(t_(1.1) / 1.1, 0, 1)) ** .6 + 14 * np.sin(2 * np.pi * 24 * t_(1.1))) / SR), 3200) * np.sin(np.pi * t_(1.1) / 1.1) ** .5, -.3, .25),
    'poff': lambda: _mono(_poff()), 'wind_ice': lambda: _mono(bp(noise(4.5, 51), 500, 1500) * np.sin(np.pi * t_(4.5) / 4.5) * (.6 + .4 * np.sin(2 * np.pi * .9 * t_(4.5)))),
    'fire': lambda: _mono(_burst(1.8, 60, 700, 6000, .008, 52, 1.5) + .15 * lp(noise(1.8, 53), 400)),
    'freeze': lambda: _mono(_place(2.4, [(i * .11, _metal(.5, 1700 + 170 * ((i * 5) % 9)) * .35) for i in range(18)]), 0, .3),
    'drain': lambda: _mono(_place(2.6, [(0, _slide(520, 110, 2.0, .09) * .7), (1.9, _place(.7, [(j * .1, _slide(160, 380, .07)) for j in range(6)]))]), 0, .12),
    'dig': lambda: _mono(bp(noise(.22, 61), 700, 5200) * np.exp(-t_(.22) * 14) * np.minimum(1, t_(.22) / .03)),
    'pop_big': lambda: _mono(_place(.5, [(0, _slide(260, 1200, .07) * 1.2), (0, _thud(130, .25, 18))]), 0, .1),
    'drip': lambda: _mono(_place(1.2, [(i * .28, _slide(1100, 1900, .05)) for i in range(4)]), 0, .3),
    'snore': lambda: _mono(_place(1.0, [(0, bp(signal.sawtooth(2 * np.pi * 62 * t_(.5)), 90, 900) * np.sin(np.pi * t_(.5) / .5)), (.58, .5 * _slide(620, 420, .35))])),
    'clap': lambda: _mono(_burst(1.6, 170, 900, 5000, .012, 71, 1.5) * np.minimum(1, (1.6 - t_(1.6)) / .6), 0, .2),
    'flip': lambda: _mono(_place(.5, [(0, _slide(400, 1300, .22)), (.25, _knock(700, .15, 30) * 1.4)])),
    'radar': lambda: _mono(_place(.9, [(0, _tone(1568, t_(.5)) * np.exp(-t_(.5) * 8)), (.18, .5 * _tone(1568, t_(.5)) * np.exp(-t_(.5) * 9))]), .2, .35),
    'heart': lambda: _mono(np.tanh(_place(.7, [(0, _thud(46, .25, 13) * 2), (.19, _thud(40, .3, 12) * 1.6)]))),
    'brake': lambda: _mono(_slide(1900, 1250, .4, .03) * .6 + .5 * bp(noise(.4, 81), 2000, 6000) * np.exp(-t_(.4) * 5)),
    'sigh': lambda: _mono(bp(noise(.9, 82), 400, 1600) * np.sin(np.pi * t_(.9) / .9) ** 1.5),
    'end': lambda: _mono(_place(1.6, [(0, _brass(392, .16)), (.22, _brass(369.99, .16)), (.44, _brass(349.23, .16)), (.66, _brass(329.63, .7) * (1 + .0) * (.75 + .25 * np.sin(2 * np.pi * 6 * t_(.7))))]), 0, .2),
}


def bgm_comic():
    """無言コメディ風の伴奏: 弾むベースとウッドブロック + ピチカートの旋律。旋律・和音はこの動画用の自作。"""
    M = TL['music']; bpm = M.get('bpm', 116); e8 = 30 / bpm; bar = 8 * e8
    chs = sorted(M.get('chapters', [])); trans = [0, 0, 2, 5, -2, -4, 3]
    N0 = None
    mel = [[4, N0, 7, 4, N0, 0, N0, -1], [1, N0, 4, 1, N0, -3, N0, N0], [2, N0, 5, 2, N0, -3, -1, 0], [-1, N0, 2, 5, N0, N0, 7, N0], [4, N0, 7, 4, N0, 0, N0, 4], [9, N0, 7, N0, 4, N0, 1, N0], [5, 4, 2, N0, -1, N0, 2, N0], [0, N0, N0, 0, N0, N0, N0, N0],
           [5, N0, 9, N0, 12, N0, 9, N0], [6, N0, 9, N0, 12, N0, 9, N0], [7, 4, 0, 4, 7, N0, 12, N0], [10, 9, 7, 4, 1, N0, N0, N0], [2, 4, 5, N0, 9, N0, 5, N0], [7, 5, 2, N0, -1, N0, -5, N0], [0, N0, 4, N0, 0, N0, -5, N0], [0, N0, N0, N0, 0, N0, N0, N0]]
    ch = [(0, [0, 4, 7]), (9, [1, 4, 9]), (2, [2, 5, 9]), (7, [2, 5, 11]), (0, [0, 4, 7]), (9, [1, 4, 9]), (7, [2, 5, 11]), (0, [0, 4, 7]), (5, [0, 5, 9]), (6, [0, 6, 9]), (7, [0, 4, 7]), (9, [1, 4, 7]), (2, [2, 5, 9]), (7, [2, 5, 11]), (0, [0, 4, 7]), (0, [0, 4, 7])]
    out = np.zeros((N + SR * 2, 2)); cache = {}
    def pluck(f, kind):
        k = (round(f, 2), kind)
        if k in cache: return cache[k]
        d = {'piz': .32, 'cel': .7, 'stab': .13, 'bass': .3}[kind]; t = t_(d)
        if kind == 'piz': x = sum(np.sin(2 * np.pi * f * h * t) * np.exp(-t * (11 + 7 * h)) / h ** 1.1 for h in range(1, 7)) + .12 * bp(noise(d, 3), 800, 4000) * np.exp(-t * 130)
        elif kind == 'cel': x = np.sin(2 * np.pi * f * 2 * t) * np.exp(-t * 6) + .35 * np.sin(2 * np.pi * f * 8 * t) * np.exp(-t * 16)
        elif kind == 'stab': x = lp(signal.square(2 * np.pi * f * t, .35), 1800) * np.exp(-t * 16) * .5
        else: x = lp(np.sin(2 * np.pi * f * t) + .5 * signal.sawtooth(2 * np.pi * f * t), 480) * np.exp(-t * 9) * np.minimum(1, t / .006) * 1.6
        x = x * np.minimum(1, (d - t) / .02); cache[k] = x; return x
    def add(t0, x, g, pan):
        i = int(t0 * SR); L = min(len(x), len(out) - i)
        if L > 0: out[i:i + L, 0] += x[:L] * g * np.sqrt(.5 * (1 - pan)); out[i:i + L, 1] += x[:L] * g * np.sqrt(.5 * (1 + pan))
    wood = _knock(1250, .08, 70); wood2 = _knock(820, .08, 70); hat = hp(noise(.04, 77), 7000) * np.exp(-t_(.04) * 110)
    # 章の頭で小節を数え直す (看板が落ちる所から曲が始まる)
    starts = [0.0] + chs + [DUR]; C5 = 523.25
    for s, (a, b) in enumerate(zip(starts[:-1], starts[1:])):
        tr = 2 ** (trans[s % 7] / 12); ice = s == 5; j = 0
        while a + j * bar < b - .05:
            t0 = a + j * bar; root, cd = ch[j % 16]; m = mel[j % 16]
            sw = lambda i: t0 + (i + (.18 if i % 2 else 0)) * e8
            rootf = 65.41 * 2 ** (((root + 5) % 12 - 5) / 12) * tr
            for i in range(8):
                tt = sw(i)
                if tt >= b - .03: break
                if m[i] is not None and j >= (1 if s == 0 else 0): add(tt, pluck(C5 * 2 ** (m[i] / 12) * tr, 'cel' if ice else 'piz'), .34 if ice else .5, .15)
                if i in (0, 4): add(tt, pluck(rootf * (1 if i == 0 else 1.4983), 'bass'), .5 if not ice else .3, -.05)
                if i in (2, 6) and not ice:
                    for c in cd: add(tt, pluck(261.63 * 2 ** (c / 12) * tr, 'stab'), .17, -.25)
                if i % 2: add(tt, wood if i % 4 == 1 else wood2, .10 if ice else .16, .35)
                elif s in (2, 3, 4, 6): add(tt, hat, .10, -.35)
            j += 1
    out = out[:N]; t = np.arange(N) / SR
    g = env_points([[0, .8], [DUR - 5.2, .8], [DUR - 4.4, 0]], t)
    for c, d in M.get('cuts', []): g = g * env_points([[0, 1], [c, 1], [c + .03, 0], [c + d, 0], [c + d + .08, 1], [DUR, 1]], t)   # 「間」で音楽を止める
    return reverb(out * g[:, None], .9, .12, 21)


BUILDERS = {
    'whoosh': lambda: sfx_whoosh(0.5, 400, 4200, 1), 'whoosh_big': lambda: sfx_whoosh(0.8, 250, 3200, 2, True),
    'pop': lambda: sfx_pop(False), 'pop_out': lambda: sfx_pop(True), 'blip': sfx_blip, 'sub_hit': sfx_sub_hit,
    'impact': sfx_impact, 'impact_small': sfx_impact_small, 'zap': sfx_zap, 'sparks': sfx_sparks,
    'air_rumble': sfx_air_rumble, 'riser': sfx_riser, 'scribble': sfx_scribble, 'shimmer': sfx_shimmer, 'rain': sfx_rain,
    'water': sfx_water, 'tick_bed': sfx_tick_bed, 'creak': sfx_creak, 'quake': sfx_quake, 'line_draw': sfx_line_draw,
    **COMIC,
    'wind': None, 'motor_start': None, 'motor_stop': None,   # 連続音として fan_and_wind() で生成
}


# ---------------------------------------------------------------- BGM (ミニマルな電子音楽)
def bgm():
    M = TL.get('music', {})
    bpm = M.get('bpm', 120); beat = 60 / bpm
    t = np.arange(N) / SR
    out = np.zeros((N, 2))
    A = 55.0
    # コード進行 (2 秒ごと): Am - F - C - G
    prog = [[0, 3, 7], [-4, 0, 3], [3, 7, 10], [-2, 2, 5]]
    def chord_at(tt): return prog[int(tt // 2.0) % 4]
    brk, reb, hit, calm, end = M.get('breakAt', 7), M.get('rebuild', 9), M.get('hit', 13.25), M.get('calm', 16), M.get('end', DUR)
    LONG = M.get('long', False)
    if LONG:  # 長尺: 4 秒ごとのコード、章ごとに転調、章タイトルで盛り上がる穏やかな構成
        chs = sorted(M.get('chapters', []))
        trans = [0, -2, 3, 5, -4, 2, 0, 3]
        def chord_at(tt):
            k = sum(1 for c in chs if tt >= c)
            return [x + trans[k % len(trans)] for x in prog[int(tt // 4.0) % 4]]
    # 全体のエネルギー曲線
    energy = env_points([[0, 0.55], [3.0, 0.7], [brk, 0.75], [brk + 0.4, 0.15], [reb, 0.2], [hit - 0.05, 0.75], [hit, 1.0], [calm, 0.8], [end - 0.4, 0.75], [end, 0.0]], t)
    # パッド
    pad = np.zeros(N)
    for i in range(0, N, SR // 2):
        tt = i / SR; ch = chord_at(tt)
        seg = slice(i, min(N, i + SR // 2))
        ts = t[seg]
        for k, semi in enumerate(ch):
            f = A * 4 * 2 ** (semi / 12)
            for det in (-0.12, 0.12):
                pad[seg] += signal.sawtooth(2 * np.pi * f * (1 + det / 100) * ts + k) * 0.08
    pad = lp(pad, 1400, 2)
    # 8 分のベース (オフビートでサイドチェイン風に揺らす)
    bass = np.zeros(N)
    step = beat / 2
    for j in range(int(DUR / step) + 1):
        t0 = j * step; i0 = int(t0 * SR)
        if i0 >= N: break
        root = chord_at(t0)[0]
        f = A * 2 ** (root / 12) * (2 if j % 2 else 1)
        L = min(N - i0, int(step * SR * 0.9)); ts = np.arange(L) / SR
        bass[i0:i0 + L] += (signal.sawtooth(2 * np.pi * f * ts) * 0.5 + np.sin(2 * np.pi * f * ts)) * np.exp(-ts * 7)
    bass = lp(bass, 700, 2) * 0.55
    bass_gate = env_points([[0, 1], [brk, 1], [brk + 0.3, 0], [reb + 1.0, 0], [hit - 2.0, 0.7], [hit, 1]], t)
    # 16 分のアルペジオ (プラック)
    arp = np.zeros(N); s16 = beat / 4
    pattern = [0, 1, 2, 1, 2, 0, 1, 2]
    for j in range(int(DUR / s16) + 1):
        t0 = j * s16; i0 = int(t0 * SR)
        if i0 >= N: break
        ch = chord_at(t0); semi = ch[pattern[j % 8]] + (12 if (j // 8) % 2 else 0)
        f = A * 8 * 2 ** (semi / 12)
        L = min(N - i0, int(0.25 * SR)); ts = np.arange(L) / SR
        arp[i0:i0 + L] += (np.sin(2 * np.pi * f * ts) + 0.3 * np.sin(4 * np.pi * f * ts)) * np.exp(-ts * 22) * 0.28
    arp_gate = env_points([[0, 0], [2.9, 0], [3.4, 1], [brk, 1], [brk + 0.1, 0], [hit - 0.01, 0], [hit, 1], [end - 0.3, 1], [end, 0]], t)
    # ハイハット
    hat = np.zeros(N); hn = hp(noise(0.05, 77), 7000)
    for j in range(int(DUR / s16) + 1):
        i0 = int(j * s16 * SR)
        if i0 + len(hn) >= N: break
        hat[i0:i0 + len(hn)] += hn * np.exp(-np.arange(len(hn)) / SR * 90) * (0.5 if j % 2 else 0.25)
    hat_gate = env_points([[0, 0.6], [brk, 0.6], [brk + 0.1, 0], [reb + 1.5, 0], [hit - 1, 0.5], [hit, 1]], t)
    # キック (4 つ打ち, ビルド以降)
    kick = np.zeros(N); kd = 0.35; kt = np.arange(int(kd * SR)) / SR
    kshape = np.sin(2 * np.pi * np.cumsum(45 + 100 * np.exp(-kt * 30)) / SR) * np.exp(-kt * 9)
    for j in range(int(DUR / beat) + 1):
        i0 = int(j * beat * SR)
        if i0 + len(kshape) >= N: break
        kick[i0:i0 + len(kshape)] += kshape
    kick_gate = env_points([[0, 0.0], [hit - 0.01, 0.0], [hit, 0.8], [calm, 0.5], [end, 0.5]], t)
    if LONG:
        pts = [[0, 0.0], [1.5, 0.55]]
        for c in chs: pts += [[c - 0.6, 0.5], [c + 0.3, 0.95], [c + 4.5, 0.62], [c + 7.0, 0.5]]
        pts += [[end - 3.0, 0.65], [end, 0.0]]
        pts = sorted(pts, key=lambda p: p[0])
        energy = env_points(pts, t)
        bass_gate = np.full_like(t, 0.55); arp_gate = env_points([[0, 0], [3.0, 0.0], [5.0, 0.6], [end - 1, 0.6], [end, 0]], t)
        hat_gate = np.full_like(t, 0.25)
        kp = [[0, 0]]
        for c in chs: kp += [[c - 0.01, 0], [c, 0.55], [c + 5.0, 0.0]]
        kick_gate = env_points(kp, t)
    # 故障時のテープストップ (ピッチを落として止める)
    mus = pad * 0.9 + bass * bass_gate + arp * arp_gate + hat * hat_gate * 0.5 + kick * kick_gate
    i_b = int(brk * SR); L = int(0.45 * SR)
    if M.get('tapeStop', True) and i_b + L <= N:
        seg = mus[i_b:i_b + L].copy()
        rate = np.linspace(1, 0.05, L); pos = np.cumsum(rate)
        mus[i_b:i_b + L] = np.interp(pos, np.arange(L), seg) * np.linspace(1, 0, L) ** 0.5
    # 低音ドローン (緊張感)
    drone = np.sin(2 * np.pi * 55 * t) * 0.18 * env_points([[0, 0], [brk + 0.2, 0], [brk + 0.6, 1], [hit, 1], [hit + 0.3, 0.3]], t) * (0 if LONG else 1)
    mus = (mus + drone) * energy
    out = stereo(mus, 0, 0.6)
    return reverb(out, 1.4, 0.18, 21)


# ---------------------------------------------------------------- ナレーション
def narration():
    out = np.zeros(N)
    for ln in TL['narration']['lines']:
        x, sr = sf.read(os.path.join(B, 'narration', ln['id'] + '.wav'))
        if x.ndim > 1: x = x.mean(1)
        x = signal.resample_poly(x, SR, sr)
        # 声の明瞭化: 低域カット + 軽いプレゼンス + コンプ
        x = hp(x, 90)
        x = x + 0.25 * bp(x, 2500, 5000)
        x = np.tanh(x / (np.abs(x).max() + 1e-9) * 1.6) / np.tanh(1.6)
        i0 = int(ln['start'] * SR)
        L = min(len(x), N - i0)
        out[i0:i0 + L] += x[:L]
    return out


def main():
    nar = narration()
    # SFX 合成
    sfx = np.zeros((N, 2))
    for k, fn in BUILDERS.items():
        if fn is None: continue
        sf.write(os.path.join(OUT, 'sfx', k + '.wav'), norm(fn(), 0.9), SR, subtype='PCM_24')
    cache = {}
    for t0, name, gain in TL['sfx']:
        if name not in BUILDERS: print('警告: 未定義の効果音', name)
        fn = BUILDERS.get(name)
        if fn is None: continue
        if name not in cache: cache[name] = norm(fn(), 0.9)
        x = cache[name] * db(gain)
        i0 = int(t0 * SR); L = min(len(x), N - i0)
        if L > 0: sfx[i0:i0 + L] += x[:L]
    fw = fan_and_wind()
    sfx += norm(fw, 0.9) * db(-15)
    music = norm(bgm_comic() if TL.get('music', {}).get('comic') else bgm(), 0.9)
    # ナレーションに合わせた BGM のダッキング
    vo_env = np.abs(nar)
    vo_env = signal.sosfiltfilt(signal.butter(1, 6, 'lowpass', fs=SR, output='sos'), vo_env)
    duck = 1 - 0.55 * np.clip(vo_env / (vo_env.max() * 0.25), 0, 1)
    music *= duck[:, None]
    nar_st = np.stack([nar, nar], 1)
    mix = nar_st * db(-3) + music * db(TL.get('music', {}).get('gainDb', -12.5)) + sfx * db(-6)
    # マスター: ソフトリミッター
    mix = np.tanh(mix * 1.1) / 1.1
    mix = mix * (0.95 / np.abs(mix).max())
    for name, x in [('narration', nar_st), ('bgm', music), ('sfx', sfx), ('mix', mix)]:
        sf.write(os.path.join(OUT, name + '.wav'), norm(x, 0.95) if name != 'mix' else x, SR, subtype='PCM_24')
    print('audio written', OUT)


if __name__ == '__main__':
    main()
