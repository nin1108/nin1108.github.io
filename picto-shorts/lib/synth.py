"""効果音の合成部品 (外部素材なし)"""
import wave
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
SR = 48000; R = np.random.default_rng(7)
tt = lambda d: np.arange(int(d*SR))/SR
nz = lambda d: R.standard_normal(int(d*SR))
def bp(x, lo, hi, o=2): return sosfilt(butter(o, [lo, hi], 'band', fs=SR, output='sos'), x)
def lp(x, f, o=2): return sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x)
def env(d, a=.004, k=8): t = tt(d); return np.minimum(t/a, 1)*np.exp(-t*k)*np.minimum((d-t)/.01, 1)
def swell(d, p=.5, q=2): t = tt(d)/d; return np.where(t < p, (t/p)**q, ((1-t)/(1-p))**q)
def sweep(f0, f1, d, c=1): t = tt(d)/d; return np.sin(2*np.pi*np.cumsum(f0+(f1-f0)*t**c)/SR)
def norm(x): return x/(np.abs(x).max()+1e-9)
mix = np.zeros((SR*70, 2))
def add(at, x, g=1., pan=0.):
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

def finish(path, dur, wet_gain=.1):
    """軽い響きと音量調整をして wav に書く"""
    m = mix[:int(dur*SR)]; ir = nz(.35)*np.exp(-tt(.35)*16); ir /= np.sqrt((ir**2).sum())
    wet = np.stack([fftconvolve(hp(m[:, c], 250), np.roll(ir, c*37))[:len(m)] for c in (0, 1)], 1)
    y = np.tanh((m+wet*wet_gain)*1.15); y *= .89/np.abs(y).max()
    y[:96] *= np.linspace(0, 1, 96)[:, None]; y[-96:] *= np.linspace(1, 0, 96)[:, None]
    with wave.open(path, 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y*32767).astype('<i2').tobytes())
