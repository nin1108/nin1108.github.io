"""音の配置。素材の音源は再配布できないため、リポジトリには入れていない (入手先は README.md)"""
import os, subprocess, sys, wave
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
SR = 48000; A = os.environ.get('ISSHO_AUDIO', '.'); C = {}
def load(p):
    if p not in C: C[p] = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(A, p+'.mp3'), '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2)
    return C[p]
class Mix:
    def __init__(s, dur): s.o = 0.; s.N = int(dur*SR); s.sfx = np.zeros((s.N+SR*30, 2), np.float32); s.bgm = np.zeros_like(s.sfx); s.dur = dur
    def E(s, t, name, g=.5, dur=None, off=None, pan=0., fi=.004, fo=.05, loop=False, pitch=1.):
        """効果音。off を省くと鳴り始めの無音を飛ばす"""
        x = load('sfx/'+name); m = np.abs(x).max(1)
        if off is None: off = max(0, np.argmax(m > .06*m.max())/SR-.008)
        x = x[int(off*SR):]
        if pitch != 1: i = np.arange(0, len(x)-1, pitch); j = i.astype(int); x = (x[j]*(1-(i-j))[:, None]+x[j+1]*(i-j)[:, None]).astype(np.float32)
        if loop:
            k = int(.2*SR); o = x.copy()
            while len(o) < int(dur*SR): w = np.linspace(0, 1, k)[:, None]; o = np.concatenate([o[:-k], o[-k:]*(1-w)+x[:k]*w, x[k:]])
            x = o
        if dur: x = x[:int(dur*SR)]
        s.put(t, x, g, pan, fi, fo)
    def put(s, t, x, g=.5, pan=0., fi=.002, fo=.02):
        """計算で作った音 (またはステレオの波形) を置く"""
        x = np.asarray(x, np.float32); x = np.repeat(x[:, None], 2, 1) if x.ndim == 1 else x.copy(); x *= g/(np.abs(x).max()+1e-9); a, b = min(len(x)//2, int(fi*SR)), min(len(x)//2, int(fo*SR))
        if a: x[:a] *= np.linspace(0, 1, a)[:, None]
        if b: x[-b:] *= np.linspace(1, 0, b)[:, None]**1.5
        x *= np.array([min(1, 1-pan), min(1, 1+pan)], np.float32); i = max(0, int((t+s.o)*SR)); s.sfx[i:i+len(x)] += x[:len(s.sfx)-i]
    def M(s, name, t0, t1, off=0., g=1., fi=.05, fo=.4):
        """曲"""
        x = load('bgm/'+name)[int(off*SR):int((off+t1-t0)*SR)].copy(); x *= g*.085/np.sqrt((x**2).mean()); a, b = int(fi*SR), int(fo*SR); x[:a] *= np.linspace(0, 1, a)[:, None]; x[-b:] *= np.linspace(1, 0, b)[:, None]; i = max(0, int((t0+s.o)*SR)); s.bgm[i:i+len(x)] += x[:len(s.bgm)-i]
    def step(m, t, g=.24, pan=0., i=0): m.E(t, 'walk_floor_shoes1', g, .3, .58+.6*(i % 2), pan)
    def steps(m, t0, t1, dt=.36, g=.22, pan=0.):
        for i in range(int((t1-t0)/dt+.01)): m.step(t0+i*dt, g, pan, i)
    def gust(m, t, d, g=.3, **k): m.E(t, 'strong_wind1', g, d, 4, fi=min(.3, d/2), fo=min(.4, d/2), **k)
    def save(s, path):
        N, b = s.N, 1200; e = np.sqrt(np.add.reduceat((s.sfx[:N//b*b]**2).mean(1), np.arange(0, N//b*b, b))/b); k = np.minimum(1, e/.09); g = np.zeros_like(k); v = 0.
        for i, q in enumerate(k): v += (q-v)*(.4 if q > v else .05); g[i] = v
        y = s.bgm[:N]*(1-.4*np.interp(np.arange(N), np.arange(len(g))*b, g))[:, None]+s.sfx[:N]*.95
        def w_(z):
            with wave.open(path, 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(z, -1, 1)*32767).astype('<i2').tobytes())
        def lufs(): r = subprocess.run(['ffmpeg', '-hide_banner', '-i', path, '-af', 'ebur128=framelog=quiet', '-f', 'null', '-'], capture_output=True, text=True).stderr; return float(r.split('I:')[-1].split('LUFS')[0])
        w_(y*.5); y = y*.5*10**((-14.5-lufs())/20); a = np.abs(y); th = .72; y = np.where(a > th, np.sign(y)*(th+(.84-th)*np.tanh((a-th)/(.84-th))), y); y[:96] *= np.linspace(0, 1, 96)[:, None]; y[-96:] *= np.linspace(1, 0, 96)[:, None]; w_(y)
        q = [20*np.log10(np.sqrt((y[i:i+SR]**2).mean())+1e-6) for i in range(0, N-SR//2, SR)]; print(os.path.basename(path), lufs(), 'LUFS |', ' '.join(f'{v:.0f}' for v in q))
# 計算で作る音
def tt(d): return np.arange(int(d*SR))/SR
def mosq(d, f=610, wob=1.):
    """蚊の羽音"""
    t = tt(d); fr = f*(1+.05*wob*np.sin(2*np.pi*1.3*t)+.02*np.sin(2*np.pi*5.1*t)); ph = 2*np.pi*np.cumsum(fr)/SR; return (np.sin(ph)+.5*np.sin(2*ph)+.3*np.sin(3*ph))*(.7+.3*np.sin(2*np.pi*2.1*t))
def sweep(f0, f1, d, c=1.): t = tt(d)/d; return np.sin(2*np.pi*np.cumsum(f0+(f1-f0)*t**c)/SR)*np.hanning(int(d*SR))**.4
def ding(fs, d=1., k=5): t = tt(d); return sum(np.sin(2*np.pi*f*t)*np.exp(-t*k*(1+i*.35))/(1+i*.5) for i, f in enumerate(fs))
def quack(d=.16, f=330): t = tt(d)/d; ph = np.cumsum(f*(1.15-.4*t))/SR; x = np.sign(np.sin(2*np.pi*ph))*.5+2*(ph % 1)-1; return np.convolve(x, np.ones(9)/9, 'same')*np.sin(np.pi*t)**.5*(1+.6*np.sin(2*np.pi*1150*tt(d)))
