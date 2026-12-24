"""Shorts 5 本の音。使い方: ISSHO_AUDIO=素材フォルダ python sound.py 出力フォルダ
素材の音源は再配布できないため、リポジトリには入れていない。入手先は README.md を参照。"""
import os, subprocess, sys, wave
import numpy as np
import kasa, atogofun, pizza, rusuban, fusen
SR = 48000; A = os.environ['ISSHO_AUDIO']; C = {}
def load(p):
    if p not in C: C[p] = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(A, p+'.mp3'), '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2)
    return C[p]
class Mix:
    def __init__(s, dur): s.N = int(dur*SR); s.sfx = np.zeros((s.N+SR*30, 2), np.float32); s.bgm = np.zeros_like(s.sfx); s.dur = dur
    def E(s, t, name, g=.5, dur=None, off=None, pan=0., fi=.004, fo=.05, loop=False, pitch=1.):
        x = load('sfx/'+name); m = np.abs(x).max(1)
        if off is None: off = max(0, np.argmax(m > .06*m.max())/SR-.008)
        x = x[int(off*SR):]
        if pitch != 1: i = np.arange(0, len(x)-1, pitch); j = i.astype(int); x = (x[j]*(1-(i-j))[:, None]+x[j+1]*(i-j)[:, None]).astype(np.float32)
        if loop:
            k = int(.2*SR); o = x.copy()
            while len(o) < int(dur*SR): w = np.linspace(0, 1, k)[:, None]; o = np.concatenate([o[:-k], o[-k:]*(1-w)+x[:k]*w, x[k:]])
            x = o
        if dur: x = x[:int(dur*SR)]
        x = x.copy(); x *= g/(np.abs(x).max()+1e-9); a, b = min(len(x)//2, int(fi*SR)), min(len(x)//2, int(fo*SR))
        if a: x[:a] *= np.linspace(0, 1, a)[:, None]
        if b: x[-b:] *= np.linspace(1, 0, b)[:, None]**1.5
        x *= np.array([min(1, 1-pan), min(1, 1+pan)], np.float32); i = max(0, int(t*SR)); s.sfx[i:i+len(x)] += x[:len(s.sfx)-i]
    def M(s, name, t0, t1, off=0., g=1., fi=.05, fo=.4):
        x = load('bgm/'+name)[int(off*SR):int((off+t1-t0)*SR)].copy(); x *= g*.085/np.sqrt((x**2).mean()); a, b = int(fi*SR), int(fo*SR); x[:a] *= np.linspace(0, 1, a)[:, None]; x[-b:] *= np.linspace(1, 0, b)[:, None]; i = int(t0*SR); s.bgm[i:i+len(x)] += x[:len(s.bgm)-i]
    def save(s, path):
        N, b = s.N, 1200; e = np.sqrt(np.add.reduceat((s.sfx[:N//b*b]**2).mean(1), np.arange(0, N//b*b, b))/b); k = np.minimum(1, e/.09); g = np.zeros_like(k); v = 0.
        for i, q in enumerate(k): v += (q-v)*(.4 if q > v else .05); g[i] = v
        y = s.bgm[:N]*(1-.4*np.interp(np.arange(N), np.arange(len(g))*b, g))[:, None]+s.sfx[:N]*.95
        def w_(z):
            with wave.open(path, 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(z, -1, 1)*32767).astype('<i2').tobytes())
        def lufs(): r = subprocess.run(['ffmpeg', '-hide_banner', '-i', path, '-af', 'ebur128=framelog=quiet', '-f', 'null', '-'], capture_output=True, text=True).stderr; return float(r.split('I:')[-1].split('LUFS')[0])
        w_(y*.5); y = y*.5*10**((-14.5-lufs())/20); a = np.abs(y); th = .75; y = np.where(a > th, np.sign(y)*(th+(.86-th)*np.tanh((a-th)/(.86-th))), y); y[:96] *= np.linspace(0, 1, 96)[:, None]; y[-96:] *= np.linspace(1, 0, 96)[:, None]; w_(y); print(os.path.basename(path), lufs(), 'LUFS')
def step(m, t, g=.24, pan=0., i=0): m.E(t, 'walk_floor_shoes1', g, .3, .58+.6*(i % 2), pan)
def gust(m, t, d, g=.3, **k): m.E(t, 'strong_wind1', g, d, 4, fi=min(.3, d/2), fo=min(.4, d/2), **k)

def m_kasa():
    m = Mix(kasa.DUR); D = (0, kasa.D2, kasa.D3, kasa.D4); m.M('comicalpizzicato', 0, 7.75, 0, 1., .05, .15); m.M('comicalpizzicato', 7.8, 7.8+4.3, 0, .9, .05, .5); m.M('ohisamatoosanpo', 7.8+7.7, kasa.DUR, 3, 1.05, .5, .35)
    for a in D: m.E(a+.03, 'sp_celesta', .22); m.E(a+.12, 'open_bedroom_door', .34, pan=-.4)
    for i in range(3): step(m, .5+i*.36, i=i); step(m, D[1]+.45+i*.38, i=i); step(m, D[3]+.5+i*.36, i=i)
    m.E(1.05, 'by_chance', .3); m.E(1.6, 'rain_loop', .42, 1.65, .3, fo=.25); m.E(1.62, 'surprise', .2, .5); m.E(2.05, 'run_thru_puddle', .5, .9, .6, -.2); m.E(2.98, 'close_door', .55, pan=-.4)
    a = D[1]; m.E(a+.18, 'put_up_umbrella', .45, .6); m.E(a+1.0, 'by_chance', .24, pan=.4); m.E(a+1.55, 'sp_glock', .3); m.E(a+1.6, 'sp_minmin', .3, 1.1, fi=.1, fo=.1); m.E(a+2.0, 'crow1', .22, .7, pan=.4)
    a = D[2]; m.E(a+.12, 'run1', .3, .5, .5); m.E(a+.42, 'poyo', .3); m.E(a+.5, 'rain_loop', .48, 1.2, .3, fo=.2); m.E(a+.82, 'run_thru_puddle', .5, .45, .6); m.E(a+1.32, 'close_door', .6, pan=-.4)
    a = D[3]; m.E(a+.35, 'whistle2', .16, 1.1); m.E(a+1.0, 'by_chance', .3); m.E(a+1.95, 'rain_loop', .42, 2.0, .3, fo=.5); m.E(a+2.12, 'put_up_umbrella', .8); m.E(a+2.18, 'sp_glock', .45); m.E(a+2.42, 'surprise', .32, .6); m.E(a+3.2, 'thunder1', .42, 1.2, fo=.5); gust(m, a+3.7, 2.4, .62)
    m.E(a+4.4, 'flapping_wings', .3, 1.4, pan=.2); m.E(a+6.3, 'poyo', .55); m.E(a+6.0, 'sp_soyokaze', .24, 2.6, fi=.3, fo=.5); m.E(a+7.3, 'put_cup_on_table', .2); m.E(a+7.55, 'pop_into_head1', .3, .6); m.E(a+7.95, 'sp_celesta', .36); m.E(a+8.0, 'rain_loop', .14, 2.2, .3, fi=.2, fo=.7); m.E(a+8.5, 'marimba', .36, 2.0, fo=.6); m.E(a+9.0, 'sp_glock', .3); gust(m, a+9.0, 1.2, .22); m.E(a+10.15, 'poyo', .4); m.E(a+10.25, 'open_bedroom_door', .32, pan=-.4); m.E(a+11.3, 'close_bedroom_door', .4, pan=-.4); m.E(a+10.4, 'warbler1', .22, 1.0, pan=.4); return m
def m_atogofun():
    m = Mix(atogofun.DUR); m.M('nukiashisashiashi', 0, 7.9, 9, .95, .1, .1); m.M('hiyokonokakekko', 9.75, 11.5, 0, 1.15, .02, .08); m.M('nukiashisashiashi', 13.2, atogofun.DUR, 30, .85, .4, .1)
    m.E(0, 'insects_sing_in_fall1', .07, 7.5, 5, fo=.5); m.E(.12, 'click', .3); m.E(.62, 'click', .26); m.E(1.0, 'click', .26); m.E(1.4, 'put_heavy_box', .8); m.E(1.44, 'poka', .4); m.E(1.5, 'cat3a', .24, pan=.5)
    for a in (2.9, 3.75, 4.6, 5.9, 6.7): m.E(a-.03, 'clock_ticking', .5, .42, 0, pitch=2.2); m.E(a, 'by_chance', .16)
    m.E(5.36, 'put_cell_phone', .5); m.E(5.42, 'snoring', .4, .5); m.E(6.0, 'sparrows', .2, 3.7, fi=.3, fo=.4); m.E(7.05, 'put_cell_phone', .4); m.E(7.3, 'snoring', .4, .65); m.E(7.95, 'alarm_clock_ring', .75, .8, 1, fo=.03); m.E(8.0, 'cat1a', .3, pan=.5); m.E(8.7, 'stamp', .3, .3); m.E(8.95, 'snoring', .4, .7); m.E(9.1, 'clock_ticking', .5, .6, 0, pitch=3.0); m.E(9.72, 'surprise', .6)
    m.E(9.95, 'start_running', .5, 1.5, fo=.2); m.E(11.5, 'type_in1', .16, 1.0); m.E(11.6, 'snoring', .4, .95); m.E(12.66, 'put_heavy_box', .85); m.E(12.7, 'idiot', .16, .5, 0); m.E(13.25, 'crow1', .3, 1.2, pan=-.4)
    for i in range(4): step(m, 13.35+i*.36, .24, 0, i)
    m.E(15.0, 'put_large_bag', .7); m.E(15.02, 'poyo', .3); m.E(15.15, 'insects_sing_in_fall1', .08, 3.4, 14, fi=.2); m.E(15.2, 'snoring', .3, .4); m.E(15.6, 'mobile_vibration1', .5, .6, .2, .4); m.E(17.4, 'click', .36); m.E(17.7, 'by_chance', .18); return m
def m_pizza():
    T = pizza.T; m = Mix(pizza.DUR); m.M('noranekonokuchibue', 0, 6.95, 0, 1.1, .05, .1); m.M('ukiukilalala', T['bell']+.3, T['last'], 0, 1.05, .15, .08); m.M('noranekonokuchibue', T['last']+.7, pizza.DUR, 128-1.9-20, .8, .5, .2)
    gust(m, 0, 1.6, .3); gust(m, T['last']+.6, 1.8, .3); 
    for i in range(7): m.E(T['handL']+i*.17, 'click', .3); m.E(T['handR']+i*.09, 'click', .26)
    m.E(T['handL'], 'large_drum1', .26, .8); m.E(T['handR'], 'large_drum1', .26, .8); m.E(T['sl'], 'sp_glock', .5); gust(m, T['go'], .3, .4); m.E(T['hit'], 'hit_house_wall1', .6); m.E(T['hit'], 'poka', .5)
    for i in range(3): a = T['jan']+i*.82; m.E(a+.02, 'large_drum1', .15, .3); m.E(a+.2, 'large_drum1', .15, .3); m.E(a+.4, 'stamp', .5, .3); m.E(a+.4, 'by_chance', .3)
    m.E(T['win'], 'party_popper1', .5); m.E(T['win'], 'fanfare1', .4, 1.0, fo=.3); m.E(7.82, 'by_chance', .2, pan=.4); m.E(8.12, 'poyo', .24, pan=.5)
    m.E(T['grab'], 'put_empty_plate', .4) ; m.E(T['gone'], 'surprise', .4, .6)
    m.E(T['up']+.35, 'soft_serve_cone1', .5, 1.35, pan=.2, fo=.2); m.E(T['down']-.35, 'cat_sweet_voice2', .5, pan=.3); m.E(T['down']+.12, 'crow1', .34, .95, fo=.2); m.E(T['up']-.2, 'clock_ticking', .22, 2.9, 0, fo=.2); m.E(T['laugh'], 'poyo', .2); m.E(T['laugh']+.1, 'short_clap2', .3, .55, fo=.2)
    m.E(T['bell'], 'door_chime1', .6, 1.0); m.E(T['box'], 'put_cardboard_box', .7); m.E(T['box']+.03, 'op_box_of_sweets1', .4, .5); m.E(T['box']+.1, 'sp_celesta', .4)
    for i in range(7): m.E(T['eat']+i*.42, 'eat_crunchy_chips1', .5, .3, .25+.1*(i % 3), (-.3, .3)[i % 2]); m.E(T['eat']+i*.42, 'poyo', .16, pitch=1+.08*i)
    m.E(T['last'], 'large_drum1', .28, 1.); return m
def m_rusuban():
    T = rusuban.T; m = Mix(rusuban.DUR); m.M('haruoomoukokoro', .9, T['run']+.1, 1, .85, .8, .3); m.M('hiyokonokakekko', T['run'], T['open'], 0, .95, .03, .1); m.M('ohisamatoosanpo', T['open']+.25, rusuban.DUR, 0, 1.1, .05, .5)
    m.E(.1, 'maltese_dog1', .4, pan=-.2); m.E(.0, 'sparrows', .12, 1.4, fo=.4); [step(m, .55+i*.3, .3, .3, i) for i in range(3)]; m.E(T['shut'], 'close_door', .75, pan=.3); m.E(2.1, 'take_me1', .3, 1.0, pan=-.1)
    m.E(T['split']-.05, 'by_chance', .16); m.E(3.1, 'type_in1', .2, 1.1); m.E(T['split'], 'clock_ticking', .4, 5.0, 0, loop=True); m.E(T['sigh']+.2, 'sp_soyokaze', .2, .8, fi=.1, fo=.3); m.E(T['nap'], 'snoring', .2, 1.1)
    m.E(T['six'], 'dinner_chime', .3, .7, fo=.2); m.E(T['six']+.02, 'pop_into_head1', .4, .6); m.E(T['run']+.03, 'start_running', .5, 2.6, fo=.2, loop=True); m.E(9.65, 'maltese_dog1', .4); m.E(10.2, 'maltese_dog1', .42); [step(m, 10.45+i*.17, .22+.06*i, .3, i) for i in range(5)]
    m.E(T['open'], 'open_bedroom_door', .6, pan=.3); m.E(T['open']+.1, 'dog1a', .5, .8); m.E(T['jump']+.28, 'poyo', .4); m.E(T['jump']+.35, 'maltese_dog6', .4, 1.2); m.E(T['jump']+.3, 'sp_celesta', .4); m.E(12.3, 'close_bedroom_door', .3, pan=.3)
    m.E(T['heli'], 'flapping_wings', .5, 2.3, fo=.3, loop=True); m.E(T['heli']+.1, 'sp_glock', .3); m.E(T['heli']+1.0, 'maltese_dog1', .3); m.E(T['land'], 'put_large_bag', .5); m.E(T['land']+.3, 'play_with_me', .3, 1.0); m.E(T['night'], 'insects_sing_in_fall1', .12, 1.3, 8, fi=.2, fo=.3); m.E(T['night']+.1, 'snoring', .22, 1.0)
    m.E(T['dawn']+.05, 'warbler1', .26, 2.0, pan=-.4); m.E(T['end']+.3, 'open_bedroom_door', .4, pan=.3); m.E(T['end']+.9, 'maltese_dog1', .3); return m
def m_fusen():
    T = fusen.T; m = Mix(fusen.DUR); m.M('odekakebiyori', 0, 2.0, 0, .8, .05, .4); m.M('dozikkomarch', T['sh'], T['near'], 0, 1.1, .1, .4); m.M('odekakebiyori', T['get'], T['fall']-.0, 30, 1.0, .03, .06); m.M('odekakebiyori', T['cheer']-.05, fusen.DUR, 34, 1.05, .05, .5)
    m.E(0, 'sparrows', .12, 3.6, fo=.5); m.E(T['go']+.02, 'surprise', .2, .4); gust(m, T['go']+.1, 1.0, .18); m.E(T['stuck'], 'balloon_bounce', .5); m.E(T['stuck']+.1, 'cat1a', .3, pan=.2); m.E(T['cry']+.2, 'sniffle', .4); m.E(3.0, 'sniffle', .36)
    for i in range(2): m.E(T['jump']+i*.45, 'poyo', .34); m.E(T['jump']+.42+i*.45, 'stamp', .24, .25)
    for i, k in enumerate(('sh', 'r', 'b', 'g')): m.E(T[k]+.3, 'poyo', .5, pitch=1+.14*i); m.E(T[k]+.34, 'stamp', .36, .3)
    for k in ('r', 'b'): m.E(T[k]-.72, 'run1', .36, .65, .5, .3); m.E(T[k]-.1, 'pop_into_head1', .24, .4)
    [step(m, T['g']-.7+i*.2, .26, .3, i) for i in range(4)]; m.E(T['g']-.1, 'pop_into_head1', .24, .4); m.E(T['g']+.36, 'large_drum1', .28, .9); m.E(T['near'], 'heartbeats', .5, 1.3, 0); m.E(T['cat']+.1, 'cat3a', .36, pan=.2); m.E(T['cat']+.3, 'balloon_bounce', .3); m.E(T['get'], 'sp_glock', .5); m.E(T['get']+.02, 'cheers2', .3, .8, fo=.3)
    m.E(T['wob'], 'limp', .4, .6); m.E(T['fall'], 'drop1', .5, .6, fo=.08); m.E(T['land'], 'put_heavy_box', .9); m.E(T['land']+.02, 'hit_house_wall1', .7); m.E(T['land']+.15, 'idiot', .22, .9, 0, fo=.3); gust(m, T['land']+.1, 1.0, .12); m.E(T['gather']-.1, 'poyo', .3); m.E(T['cheer'], 'cheers1', .5, 1.9, 3, fi=.05, fo=.7); m.E(T['cheer'], 'party_popper1', .4); m.E(T['cheer']+.1, 'applause', .4, 2.0, 5, fi=.1, fo=.8)
    m.E(T['bye']+.1, 'sp_higurashi', .16, 2.2, fi=.4, fo=.6); [step(m, T['walk']+.2+i*.34, .18, 0, i) for i in range(6)]; m.E(18.4, 'sparrows', .12, 1.75, 2, fi=.3); return m
if __name__ == '__main__':
    for n in sys.argv[2:] or ('kasa', 'atogofun', 'pizza', 'rusuban', 'fusen'): globals()['m_'+n]().save(f'{sys.argv[1]}/s5_{n}.wav')
