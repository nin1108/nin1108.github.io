"""「人の一生」の音をまとめる。使い方: ISSHO_AUDIO=素材フォルダ python sound.py out.wav
素材の音源は再配布できないため、このリポジトリには入れていない。入手先は README.md の一覧を参照。"""
import os, subprocess, sys, wave
import numpy as np
from film import START, NAMES, S_, TOTAL
SR = 48000; A = os.environ['ISSHO_AUDIO']; N = int(TOTAL*SR); C = {}
sfx, bgm = np.zeros((N+SR*40, 2), np.float32), np.zeros((N+SR*40, 2), np.float32)
def load(p):
    if p not in C: C[p] = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(A, p+'.mp3'), '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2)
    return C[p]
def at(scene, t): return START[NAMES.index(scene)]+t
def E(scene, t, name, g=.5, dur=None, off=None, pan=0., fi=.004, fo=.05, loop=False):
    """場面の t 秒に効果音を置く。off を省くと音の出だしにそろえる。g は最大音量"""
    x = load('sfx/'+name); m = np.abs(x).max(1); 
    if off is None: off = max(0, np.argmax(m > .06*m.max())/SR-.01)
    x = x[int(off*SR):]
    if loop:
        k = int(.25*SR); L_ = int(dur*SR); out = x.copy()
        while len(out) < L_: w = np.linspace(0, 1, k)[:, None]; out = np.concatenate([out[:-k], out[-k:]*(1-w)+x[:k]*w, x[k:]])
        x = out
    if dur: x = x[:int(dur*SR)]
    x = x.copy(); x *= g/(np.abs(x).max()+1e-9); a, b = min(len(x)//2, int(fi*SR)), min(len(x)//2, int(fo*SR))
    if a: x[:a] *= np.linspace(0, 1, a)[:, None]
    if b: x[-b:] *= np.linspace(1, 0, b)[:, None]**1.5
    x *= np.array([min(1, 1-pan), min(1, 1+pan)], np.float32); i = int(at(scene, t)*SR); sfx[i:i+len(x)] += x[:len(sfx)-i]
def M(name, t0, t1, off=0., g=1., fi=1., fo=2.):
    x = load('bgm/'+name); x = x[int(off*SR):int((off+t1-t0)*SR)].copy(); a, b = int(fi*SR), min(len(x), int(fo*SR)); x *= g*.105/np.sqrt((x**2).mean())
    if a: x[:a] *= np.sin(np.linspace(0, np.pi/2, a))[:, None]
    if b: x[-b:] *= np.cos(np.linspace(0, np.pi/2, b))[:, None]
    i = int(t0*SR); bgm[i:i+len(x)] += x[:len(bgm)-i]
def beat(scene, t, g): E(scene, t, 'heartbeats', g, .8, 0, fo=.2)

# ---------------------------------------------------------------- 音楽: 甘茶の音楽工房
s = lambda n, t=0: at(n, t)
M('harunokagayaki', s('meet', .2), s('school', .8), 0, .95, 1.2, 2.2)                # 春の輝き
M('hidamari', s('school', .1), s('doorslam', .9), 0, .85, .3, 1.6)                   # 陽だまり
M('hatsukoinotameiki', s('umbrella', .3), s('work', .2), 0, .9, 1.5, 2.4)            # 初恋のため息
M('seishunnohibi', s('work', .1), s('work', 10.2), 18, .8, .2, 1.0)                  # 青春の日々
M('ashitaetudukusora', s('reunion', 2.3), s('corridor2', .6), 0, .95, 1.6, 2.2)      # 明日へ続く空
M('houkagonoyuzora', s('grip2', .1), s('hospital', .3), 0, .85, .8, .5)              # 放課後の夕空
M('utsuriyukujidai', s('hospital', 4.0), s('retire', .8), 0, .95, 2.0, 2.4)          # 移りゆく時代
r = s('credits', .4); M('natsukashiiegao', s('retire', .2), r+1.6, 10.5, 1.05, 1.6, 2.6); M('natsukashiiegao', r-.6, TOTAL, 147-(TOTAL-r+.6)-.3, .62, 1.8, .3)   # 懐かしい笑顔

# ---------------------------------------------------------------- 効果音
for i in range(9): beat('title', i-.03 if i else 0, .46 if i else .3)
E('corridor', 0, 'clock_ticking', .30, 7.3, 0, loop=True, fo=.2)
for i in range(9): E('corridor', .15+i*.5, 'walk_floor_shoes1', .24, .32, .58+.6*(i % 2), .2)
for i in range(3): E('corridor', 6.55+i*.28, 'walk_floor_shoes1', .24, .3, .58, .2)
E('corridor', 7.4, 'pk_baby', .8, 4.6, 2.5, .25, fo=1.4); E('corridor', 7.45, 'poyo', .3); E('corridor', 8.85, 'open_bedroom_door', .5, pan=.3)
E('meet', 0, 'sparrows', .16, 5.4, fi=.6, fo=.8); E('meet', 3.5, 'pk_babble', .3, pan=.2)
E('grip1', 1.45, 'sp_celesta', .22); beat('grip1', 1.7, .3); beat('grip1', 2.7, .3); beat('grip1', 3.7, .26)
E('sapling', 0, 'sparrows', .15, 7, fi=.4, fo=.8)
for i in range(3): E('sapling', .42+i*.8, 'run_on_gravel', .42, .4)
E('sapling', 3.0, 'put_large_bag', .3); E('sapling', 3.7, 'polish1', .16, .9); E('sapling', 4.9, 'sp_celesta', .3); E('sapling', 5.3, 'warbler1', .28, pan=.4)
E('crawl', .1, 'pk_rattle', .2, 3); E('crawl', 3.45, 'cat1a', .5, pan=.4); E('crawl', 4.05, 'pk_babble', .4)
E('firststep', .4, 'pk_babble', .28); E('firststep', 1.76, 'poyo', .55); E('firststep', 6.25, 'sp_glock', .36); E('firststep', 6.4, 'short_clap4', .34, 2.6, .8, .2, fo=.7)
for i in range(3): E('pillar', i*1.7+.75, 'polish1', .32, .3); 
E('pillar', 5.0-.05, 'sp_celesta', .3); E('pillar', 3.5, 'poyo', .3)
E('river', 0, 'sp_higurashi', .24, 6.2, fi=.5, fo=.9); E('river', .9, 'crow1', .22, pan=-.5)
for a in (2.0, 3.5, 5.0): E('river', a, 'poyo', .14)
E('school', 1.0, 'Jpn_sch_chime', .28, 6.8, pan=.35, fo=1.4); E('school', .2, 'school_ground_kids', .2, 7.6, 3, .3, 1., 1.); E('school', 3.2, 'run1', .3, 1.5, .5, .2); E('school', 4.8, 'sp_uguisu', .2, pan=-.4)
E('summer', 0, 'sp_minmin', .30, 5.2, fi=.3, fo=1.2); E('summer', 2.25, 'by_chance', .4); E('summer', 2.4, 'surprise', .22, .6); E('summer', 5.0, 'sp_higurashi', .32, 3.2, fi=.8, fo=.8); E('summer', 6.2, 'crow1', .2, pan=.5)
E('relay', 0, 'cheers1', .34, 2.5, 1, fi=.3, fo=.35); E('relay', .05, 'run1', .34, 2.1, .5); E('relay', 2.38, 'put_heavy_box', .8); E('relay', 3.9, 'cheers1', .5, 4.4, 3, fi=1.6, fo=1.0); E('relay', 6.62, 'party_popper1', .5); E('relay', 6.7, 'applause', .45, 1.7, 4, fi=.2, fo=.7)
E('fireworks', 0, 'insects_sing_in_fall1', .12, 6.5, fi=.5, fo=.6)
for a, g, p in ((.2, .75, 0), (1.4, .5, -.4), (2.0, .55, .4), (3.1, .75, -.1), (4.0, .5, -.5), (4.25, .5, .5), (4.6, .85, 0)): E('fireworks', a, 'firework2', g, 1.6, 1.28, p, fo=.7)
E('fireworks', 4.9, 'cheers1', .22, 1.6, 2, fi=.3, fo=.7)
def door_(n, knows):
    for i in range(3): E(n, .15+i*.45, 'walk_floor_shoes1', .24, .3, .58)
    E(n, 1.72, 'close_door', 1.); d = S_[NAMES.index(n)][2]
    if not knows: E(n, 2.36, 'knock_on_door1', .55, 1.0, .28); E(n, 3.53, 'hit_house_wall1', .9); E(n, 5.1, 'put_tray', .4, .7, .85)
    else: E(n, 3.75, 'put_tray', .4, .7, .85)
    E(n, d-1.5, 'open_bedroom_door', .4); E(n, d-.62, 'close_bedroom_door', .4)
door_('doorslam', False); door_('door2', True)
E('umbrella', -.3, 'rain_loop', .30, 9.6, .3, fi=.5, fo=.9, loop=True); E('umbrella', 2.76, 'pop_into_head1', .3, .7); E('umbrella', 5.0, 'run_thru_puddle', .5, 2.0, .6, .4, fo=.9); E('umbrella', 6.9, 'poyo', .26); E('umbrella', 6.95, 'sp_celesta', .24)
E('grad', .98, 'sp_pon', .75); E('grad', 1.1, 'womens_cheer', .4, 2.6, fi=.05, fo=.9)
def st(n):
    d = S_[NAMES.index(n)][2]; dep = d-4.1; E(n, 0, 'station_ann', .22, dep-.4, 2, .3, .5, .8); E(n, 1.55, 'sp_paper', .3, .5); E(n, dep-1.6, 'dinner_chime', .16, 1.4, pan=-.3); E(n, dep-.72, 'close_bedroom_door', .5); E(n, dep-.1, 'train_pass_by1', .42, 4.2, 2, -.1, 1.2, 1.2)
st('station1'); st('station2'); E('station1', 3.4, 'sniffle', .3, pan=.3); E('station1', 7.6, 'sniffle', .3, pan=.3)
E('room1', 0, 'night_wind1', .10, 6.8, 2, fi=.4, fo=.5); E('room1', 1.15, 'sp_paper', .34, .9); E('room1', 2.5, 'swallowing', .3); E('room1', 4.1, 'sniffle', .42); E('room1', 5.4, 'sniffle', .42)
tt = 0
for r_, du in enumerate(((.75, 1.15, .95, 1.15, .75), (.5, .8, .65, .75, .5), (.3, .45, .4, .45, .3))):
    for k, q in enumerate(du):
        n, g, o = (('alarm_clock_ring', .42, 1), ('on_train1', .34, 20), ('hit_house_wall1', .4, None), ('type_in1', .42, None), ('snoring', .34, None))[k]
        E('work', tt, n, g, q+.02, o, fo=.04); 
        if k == 1: E('work', tt, 'Shinjuku_St_morn', .26, q, 40, fo=.05)
        tt += q
E('work', tt+.05, 'type_in1', .22, .75); E('work', tt+.45, 'mobile_vibration1', .55, .55, .2); E('work', tt+1.65, 'mobile_vibration1', .5, .5, .2)
E('reunion', -.3, 'rain_loop', .34, 7.2, .3, fi=.5, fo=1.8, loop=True); E('reunion', 0, 'walking_umbr1', .22, 5, 30, fi=.5, fo=1.5); E('reunion', 2.6, 'poyo', .16); E('reunion', 3.5, 'sp_glock', .36); E('reunion', 4.6, 'pop_into_head1', .28, .7); E('reunion', 6.3, 'sp_celesta', .26)
E('propose', 0, 'insects_sing_in_fall1', .14, 7.8, 10, fi=.5, fo=.6); E('propose', 1.0, 'sp_celesta', .26); E('propose', 1.95, 'sp_coin', .5); E('propose', 3.32, 'poka', .5); E('propose', 4.62, 'sp_glock', .38)
E('wedding', 0, 'pk_chapel', .5, 6.8, 1.65, fo=1.6); E('wedding', .3, 'applause', .3, 6.4, 5, fi=.5, fo=1.); E('wedding', 4.2, 'party_poppers4', .36)
E('corridor2', 0, 'clock_ticking', .30, 5.8, 0, loop=True, fo=.2)
for i in range(11): E('corridor2', .2+i*.5, 'walk_floor_shoes1', .24, .32, .58+.6*(i % 2), .2)
for i in range(6): E('corridor2', 3.1+i*.5, 'walk_floor_shoes1', .18, .32, .58, -.1)
E('corridor2', 5.9, 'pk_baby', .8, 3.6, 14.0, .25, fo=1.2); E('corridor2', 5.95, 'poyo', .3); E('corridor2', 7.35, 'open_bedroom_door', .5, pan=.3)
E('grip2', 1.0, 'sp_celesta', .22); beat('grip2', 1.3, .28); beat('grip2', 2.3, .28)
E('steps2', 3.5, 'sp_glock', .34); E('steps2', 3.7, 'short_clap4', .3, 2.4, .8, .2, fo=.7); E('steps2', .4, 'pk_babble', .24)
E('school2', .3, 'Jpn_sch_chime', .24, 6.4, pan=.35, fo=1.4); E('school2', .1, 'school_ground_kids', .18, 6.7, 12, .3, .8, .9); E('school2', 2.3, 'run1', .28, 1.5, .5, .2); E('school2', 3.0, 'sp_celesta', .16)
E('hospital', .1, 'mobile_vibration1', .3, .5, .2); E('hospital', 1.98, 'run_thru_puddle', .5, 1.6, .6); E('hospital', 1.95, 'rain_loop', .36, 1.75, .3, fo=.3); beat('hospital', .8, .55); beat('hospital', 1.4, .6)
E('hospital', 3.7, 'pk_ecg', .15, 5.2, 0, .3, .3, 1.4); beat('hospital', 6.6, .3); beat('hospital', 7.7, .22)
E('funeral', .9, 'pk_rin', .42, 6, fo=2.5); E('funeral', -.3, 'gloomy_rainy_day', .22, 10.4, 4, fi=.8, fo=1.2); E('funeral', 5.0, 'sniffle', .34)
E('retire', .1, 'clap_in_hall', .42, 5.2, 1, fi=.3, fo=1.0)
E('grandkid', 0, 'sparrows', .14, 7.5, fi=.4, fo=.7); E('grandkid', .2, 'run1', .24, 1.4, .5, .3); E('grandkid', 1.66, 'poyo', .4); E('grandkid', 6.68, 'limp', .36, 1.4)
E('bench', 0, 'warbler2', .2, pan=-.4); E('bench', 2.7, 'sp_minmin', .16, 3.0, fi=.5, fo=.8); E('bench', 5.7, 'insects_sing_in_fall1', .16, 4.0, 20, fi=.7, fo=1.2); E('bench', 9.0, 'strong_wind1', .16, 6.0, 3, fi=1.2, fo=1.2); E('bench', 12.9, 'cat_sweet_voice1', .36, pan=.1); E('bench', 13.7, 'cat_purring', .16, 1.5, fi=.3, fo=.6)
E('lastbed', 0, 'sparrows', .12, 8.6, fi=.6, fo=1.0); E('lastbed', 2.0, 'warbler1', .18, pan=-.4); E('lastbed', 5.0, 'pk_babble', .34)
for a, g in ((.5, .5), (1.6, .5), (2.9, .44), (4.4, .34), (6.1, .22)): beat('grip3', a, g)
E('road', .3, 'sp_soyokaze', .2, 7, fi=1.5, fo=2); E('road', 13.2, 'sp_glock', .32); E('road', 9.5, 'warbler2', .16, pan=.4)
E('epilogue', .2, 'sparrows', .13, 9, fi=.6, fo=1.5); E('epilogue', .6, 'pk_babble', .32); E('epilogue', 4.66, 'sp_celesta', .28); E('epilogue', 4.8, 'short_clap4', .28, 2.4, .8, .2, fo=.8); E('epilogue', 6.4, 'cat1a', .24, pan=-.4); E('epilogue', 7.4, 'warbler1', .22, pan=.4)

# ---------------------------------------------------------------- まとめ: 効果音が鳴っている間は音楽を少し下げる
b = 1200; e = np.sqrt(np.add.reduceat((sfx[:N//b*b]**2).mean(1), np.arange(0, N//b*b, b))/b); k = np.minimum(1, e/.09); g_ = np.zeros_like(k); v = 0.
for i, q in enumerate(k): v += (q-v)*(.35 if q > v else .04); g_[i] = v
duck = 1-.42*np.interp(np.arange(N), np.arange(len(g_))*b, g_)
auto = [(s('lastbed', -1), 1), (s('lastbed', 1), .72), (s('grip3', 0), .62), (s('grip3', 4.0), .30), (s('grip3', 6.6), .12), (s('road', 2.2), .22), (s('road', 5.5), .85), (s('road', 11), 1.05), (s('road', 17), 1.05), (s('epilogue', 1.5), .85)]    # 最期は静かに、白い道でひらく
duck *= np.interp(np.arange(N)/SR, [q[0] for q in auto], [q[1] for q in auto])
y = (bgm[:N]*duck[:, None]+sfx[:N]*.9)
def lufs(p): 
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', p, '-af', 'ebur128=framelog=quiet', '-f', 'null', '-'], capture_output=True, text=True).stderr; return float(r.split('I:')[-1].split('LUFS')[0])
def save(z, p):
    with wave.open(p, 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(z, -1, 1)*32767).astype('<i2').tobytes())
save(y*.5, sys.argv[1]); y = y*.5*10**((-14.5-lufs(sys.argv[1]))/20); th = .8; a = np.abs(y); y = np.where(a > th, np.sign(y)*(th+(.94-th)*np.tanh((a-th)/(.94-th))), y); save(y, sys.argv[1]); print('音量', lufs(sys.argv[1]), 'LUFS')

