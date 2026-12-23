"""効果音をすべて計算で作る (外部素材なし)。使い方: python sound.py out.wav"""
import sys, wave
import numpy as np
from scipy.signal import butter, sosfilt
from render import T, DUR, INS, TOTAL, F
SR = 48000; R = np.random.default_rng(7)
mix = np.zeros((int(TOTAL*SR)+SR*3, 2))
tt = lambda d: np.arange(int(d*SR))/SR
nz = lambda d: R.standard_normal(int(d*SR))
def bp(x, lo, hi, o=2): return sosfilt(butter(o, [lo, hi], 'band', fs=SR, output='sos'), x)
def lp(x, f, o=2): return sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x)
def env(d, a=.004, k=8): t = tt(d); return np.minimum(t/a, 1)*np.exp(-t*k)*np.minimum((d-t)/.01, 1)
def swell(d, p=.5, q=2): t = tt(d)/d; return np.where(t < p, (t/p)**q, ((1-t)/(1-p))**q)
def sweep(f0, f1, d, c=1): t = tt(d)/d; return np.sin(2*np.pi*np.cumsum(f0+(f1-f0)*t**c)/SR)
def norm(x): return x/(np.abs(x).max()+1e-9)
def add(at, x, g=1., pan=0.):
    at += INS*(at >= T['new']-.05)                       # 差し込んだ場面のぶん後ろへ
    i = int(at*SR); n = min(len(x), len(mix)-i)
    mix[i:i+n, 0] += x[:n]*g*np.sqrt((1-pan)/2)*1.414; mix[i:i+n, 1] += x[:n]*g*np.sqrt((1+pan)/2)*1.414

def beep(d=.09, f=2000): t = tt(d); return (np.sin(2*np.pi*f*t)+.25*np.sin(4*np.pi*f*t))*np.minimum(1, np.minimum(t, d-t)/.004)
def tick(f=1000): return np.sin(2*np.pi*f*tt(.07))*env(.07, .001, 60)+.4*bp(nz(.07), 2000, 7000)*env(.07, .0005, 200)
def tok(f=330, d=.25): return norm(sweep(f*1.5, f, d, .15)*env(d, .001, 24)+.25*bp(nz(d), 600, 4000)*env(d, .0005, 120))
def whoosh(d, lo, hi, p=.5):
    x = nz(d); t = tt(d)/d; out = np.zeros_like(x); m = 14
    for k in range(m):
        c = lo*(hi/lo)**(k/(m-1)); w = np.exp(-((np.interp(t, [0, p, 1], [0, 1, .35])-k/(m-1))/.16)**2); out += bp(x, c*.75, min(c*1.3, 20000))*w
    return norm(out*swell(d, p, 1.5))
def pour(d):
    x = bp(nz(d), 500, 5200)*.12+bp(nz(d), 200, 900)*.12; t = tt(d); x *= 1+.35*np.sin(2*np.pi*11*t+np.sin(t*23)*2)
    for _ in range(int(d*42)):
        at = R.uniform(0, d-.08); f = R.uniform(420, 1500); dd = R.uniform(.02, .06); b = sweep(f, f*1.5, dd)*np.sin(np.pi*tt(dd)/dd)*R.uniform(.05, .22)
        i = int(at*SR); x[i:i+len(b)] += b
    return x
def boom(d=1.5, f=95):
    x = sweep(f*1.7, 32, d, .3)*env(d, .002, 3.6)*1.1+lp(nz(d), 900)*env(d, .002, 6)*2.2+bp(nz(d), 900, 7000)*env(d, .001, 11)*.7
    return np.tanh(norm(x)*2.6)
def debris(d, n):
    x = np.zeros(int(d*SR))
    for _ in range(n):
        at = R.beta(1.4, 2.2)*(d-.12); f = R.uniform(260, 1500); c = (np.sin(2*np.pi*f*tt(.1))*.6+bp(nz(.1), 700, 5000)*.7)*env(.1, .001, 55)*R.uniform(.1, .5); i = int(at*SR); x[i:i+len(c)] += c
    return x
def ding(fs, d=1.0, k=5): t = tt(d); return norm(sum(np.sin(2*np.pi*f*t)*np.exp(-t*k*(1+i*.35))/(1+i*.5) for i, f in enumerate(fs)))*np.minimum(t/.002, 1)*np.minimum((d-t)/.02, 1)
def shakin(): return .7*ding([2637, 3951, 5274, 7040, 8372], 1.1, 5)+.4*norm(hp(nz(1.1), 6000)*env(1.1, .001, 16))
def chirp(f): 
    x = [sweep(f, f*1.32, .05), sweep(f*1.3, f*.92, .07)]; return np.concatenate([np.r_[q*np.sin(np.pi*tt(len(q)/SR)[:len(q)]/(len(q)/SR)), np.zeros(int(.03*SR))] for q in x])
def slurp(d):
    x = whoosh(d, 700, 4200, .75); t = tt(d); r = .55+.45*np.sin(2*np.pi*np.cumsum(38+34*t/d)/SR); y = x*r+.35*norm(bp(nz(d), 1800, 3600))*r**2*swell(d, .8, 1)
    i = int(.045*SR); y = np.r_[y, np.zeros(i)]; y[-2*i:-i] += norm(sweep(500, 1700, .045))[:i]*.7*np.hanning(i); return norm(y)
def gulp(): return sweep(210, 420, .11, 2)*np.sin(np.pi*tt(.11)/.11)
def poof(): return norm(lp(nz(.9), 1400)*env(.9, .006, 6)*1.6+sweep(170, 55, .9, .4)*env(.9, .003, 9)*.5+hp(nz(.9), 3500)*swell(.9, .12, 1.4)*.08)

# --- 並べる
add(0, pour(T['lid']-.14)*np.minimum(1, (T['lid']-.14-tt(T['lid']-.14))/.05), .75, -.1)
add(T['lid']+.08, tok(190, .22), .7); add(T['lid']+.08, bp(nz(.06), 1500, 6000)*env(.06, .001, 70), .16)
add(T['wide'], whoosh(.2, 400, 2600), .22)
for k in (0, .13): add(T['wide']+.12+k, beep(), .2)
add(T['black'], tok(120, .2), .5); add(T['black'], beep(.05, 900), .1)
for at, f, p in ((.12, 3900, -.5), (.27, 4300, -.4), (.42, 3700, 0), (.62, 4500, .2), (.74, 4100, .3), (.98, 3800, .5), (1.12, 4400, .6)): add(T['out']+at, chirp(f), .11, p)
add(T['pan'], whoosh(.95, 180, 1400), .3)
add(T['peek']+.02, shakin(), .3); add(T['peek'], norm(sweep(260, 900, .09)*np.hanning(int(.09*SR))), .3)
add(T['zoom'], whoosh(.55, 250, 3600, .7), .55)
for k, at in enumerate(np.arange(T['room']+.28, T['c3']-.1, .45)):
    if min(abs(at-T['one']), abs(at-T['ten'])) > .16: add(at, tick(1050 if k % 2 else 860), .22, .1)
for k in ('one', 'ten'): add(T[k], tok(260 if k == 'one' else 390), .5)
for i, k in enumerate(('c3', 'c2', 'c1')): add(T[k], beep(.12), .26+i*.04); add(T[k], tok(80, .3), .5+.12*i); add(T[k]+.08, debris(.4, 7+5*i), .5, -.5)
add(T['c3'], norm(sweep(90, 520, T['boom']-T['c3'], 2.4)*tt(T['boom']-T['c3'])**2), .1)
add(T['zero'], beep(.2, 2600), .34)
add(T['boom'], boom(), .95, -.12); add(T['boom']+.06, boom(.9, 60), .45); add(T['boom']+.12, debris(1.1, 60), .75, -.3)
add(T['boom']+.05, whoosh(.45, 500, 3000, .3), .3, .5); add(T['boom']+.6, tok(130, .25), .55, .4); add(T['boom']+.95, tok(1200, .08), .12, 0); add(T['boom']+1.02, tok(1500, .08), .09, 0)
at = T['boom']+.42
while at < T['q']+.35: [add(at+j*.1, beep(.06), .1) for j in (0, 1)]; at += .4
add(T['q'], ding([988, 2960, 4930], .5, 9), .34, .4); add(T['q']+.09, ding([1319, 3950], .5, 9), .3, .4)
add(T['q']+.35, whoosh(.16, 400, 1600), .2, -.4)
add(T['dash']-.03, whoosh(.2, 900, 7000, .4), .6, -.2); add(T['dash']+.2, norm(sweep(380, 1150, .1)*np.hanning(int(.1*SR))), .4, -.3); add(T['dash']+.22, whoosh(.2, 400, 2200), .22, .4)
add(T['eat']+.1, slurp(.42), .5, -.3); add(T['eat']+.7, slurp(.48), .55, -.3)
for i in range(3): add(T['eat']+1.48+i*.15, gulp(), .5, -.3)
add(T['eat']+.55, whoosh(.15, 300, 1500), .15, .4); add(T['eat']+1.42, tok(100, .3), .5, .4)
add(T['done']+.05, norm(bp(nz(.42), 700, 3800)*swell(.42, .15, 1.5)), .22, -.3)
add(T['put']+.13, tok(420, .16), .6); add(T['bow']+.05, norm(bp(nz(.12), 900, 5000)*env(.12, .0005, 50)), .5, -.3); add(T['bow']+.25, whoosh(.2, 300, 1200), .14, -.3)
add(T['smoke'], poof(), .75, -.3); add(T['smoke']+.1, whoosh(.35, 700, 5000, .3), .22, -.3)
add(T['look']+.02, ding([1396, 2110, 3790, 5620], 1.7, 2.3), .3)
add(T['flip'], whoosh(.14, 400, 1800), .18, .2); add(T['flip']+.3, whoosh(.14, 400, 1800), .18, .2)
add(T['flip']+.88, norm(sweep(700, 1900, .07)*np.hanning(int(.07*SR))), .34)
add(T['new']-.02, whoosh(.18, 600, 5000), .35, .2); add(T['new']+.08, shakin(), .4, .2)
for i, f in enumerate((1047, 1319, 1568, 2093)): add(T['new']+.1+i*.055, ding([f, f*2, f*3], .7, 6), .16, .2)
n = DUR-T['pour']; p = pour(n); g = np.interp(tt(n), [0, .03, 1.0, 1.05, 2.85, 3.2], [0, 1, 1, .4, .4, 1]); add(T['pour'], p*g, .75, -.1)
for i, k in enumerate(('d1', 'd2', 'd3')):
    add(T[k], boom(.7, 80), .5+.12*i, (-.5, 0, .5)[i]); add(T[k], tok((150, 178, 212)[i], .3), .6, (-.5, 0, .5)[i])
    if i: add(T[k]+.1, debris(.7, 18), .5, (-.5, 0, .5)[i])
add(T['q2'], ding([988, 2960, 4930], .5, 9), .34, .4); add(T['q2']+.09, ding([1319, 3950], .5, 9), .3, .4)
add(T['back']-.02, whoosh(.4, 250, 3200, .6), .4)

# --- 差し込み: 棚から新しいカップ麺を出してくる (時刻は差し込みの頭から)
R0, R = R, np.random.default_rng(11)      # 乱数を分けて、ほかの音を変えない
def put(at, x, g, pan):
    i = int(at*SR); n = min(len(x), len(mix)-i); mix[i:i+n, 0] += x[:n]*g*np.sqrt((1-pan)/2)*1.414; mix[i:i+n, 1] += x[:n]*g*np.sqrt((1+pan)/2)*1.414
put(T['new']+F['idea']+.03, ding([1568, 3136], .4, 10), .28, .2)
put(T['new']+F['toss']+.02, whoosh(.3, 400, 2600, .35), .3, -.3); put(T['new']+F['toss']+.44, ding([610, 1690, 3300], .35, 13), .3, -.8); put(T['new']+F['toss']+.54, tok(900, .1), .14, -.8)
for u, f in ((F['walk']+.1, 150), (F['step']+.08, 165), (F['reach']+.04, 150)): put(T['new']+u, tok(f, .14), .42, .3)
put(T['new']+F['open'], norm(sweep(260, 700, .09)*np.hanning(int(.09*SR))), .32, .5); put(T['new']+F['open'], whoosh(.16, 300, 1900), .26, .5); put(T['new']+F['open']+.1, shakin(), .2, .4)
put(T['new']+F['grab']+.1, norm(sweep(380, 1050, .09)*np.hanning(int(.09*SR))), .4, .4); put(T['new']+F['pull'], whoosh(.14, 400, 2000), .2, .3)
put(T['new']+F['close']+.08, tok(120, .24), .6, .5); put(T['new']+F['turn']+.1, tok(165, .14), .36, .2); put(T['new']+F['sit']+.12, tok(105, .22), .45, .1)

R = R0
# 軽い部屋鳴り + 仕上げ
ir = nz(.35)*np.exp(-tt(.35)*16); ir /= np.sqrt((ir**2).sum())
from scipy.signal import fftconvolve
wet = np.stack([fftconvolve(hp(mix[:, c], 250), np.roll(ir, c*37))[:len(mix)] for c in (0, 1)], 1)
y = np.tanh((mix+wet*.1)*1.15)[:int(TOTAL*SR)]
y *= .89/np.abs(y).max()
# ブラックの一瞬は無音に近づけ、つなぎ目のプツ音を防ぐ
y[:96] *= np.linspace(0, 1, 96)[:, None]; y[-96:] *= np.linspace(1, 0, 96)[:, None]
with wave.open(sys.argv[1], 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y*32767).astype('<i2').tobytes())
