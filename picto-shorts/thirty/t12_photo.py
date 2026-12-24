"""12. 家族写真: セルフタイマーがうまくいかない"""
from kit import *
DUR = 19.8
T = dict(set=.5, run1=1.0, s1=2.4, p1=2.55, run2=4.0, s2=5.4, p2=5.55, run3=7.0, s3=8.2, p3=8.35, run4=9.7, s4=11.1, p4=11.25, laugh=12.7, s5=13.8, p5=13.95, wall=15.6, end=18.9)
FAM = [(0xFF4F7FA8, 'm', 1.0, 215, 1), (0xFFB0568F, 'f', .92, 350, 1), (WIFE, 'w', 1.0, 640, 0), (KID, 'm', .72, 500, 0)]     # 祖父、祖母、妻、子ども
def camera(c, x, y, t, fall=0, blink=0):
    """手前の三脚カメラ (うしろ姿)"""
    with at(c, x, y, 1.15, -78*fall):
        [capsule(c, (0, -300), (d*74, 6), 10, 7, P(0xFF3A3F48)) for d in (-1, 0, 1)]; rect(c, -76, -412, 152, 108, INK, r=16); rect(c, -28, -436, 56, 30, INK, r=7); rect(c, -58, -396, 88, 74, 0xFF6FB7D6 if not blink else WHITE, r=6); circ(c, 54, -384, 9, 0xFFFF5A4A if blink else 0xFF5A6068); (glow(c, 54, -384, 70, 0xFFFF5A4A, .7) if blink else None)
def count(c, t, a):
    """3、2、1"""
    u = t-(a-1.05)
    if 0 <= u < 1.05: n = 3-int(u/.35); k = back(prog(u % .35, 0, .12)); a_ = 1-prog(u % .35, .25, .1); circ(c, 540, 560, 120*k, INK, .85*a_); text(c, str(max(1, n)), 540, 624, 180*max(.05, k), WHITE, a_)
def fam(c, t, mode='ready', face_='open', j=(0, 0, 0, 0), skip=(), arms=None, lean=(0, 0, 0, 0)):
    for i in (0, 1, 2, 3):
        if i in skip: continue
        col, kd, s, x, old = FAM[i]; a = arms or ((10, 6), (10, 6)); y = FL-(14 if i != 3 else -40); front(c, x, y-j[i], col, s, kd, old=old, eye=face_ if isinstance(face_, str) else face_[i], a1=a[0], a2=a[1], lean=lean[i], head=lean[i])
def back_(c): 
    outdoor(c, 0, clouds=((180, 520, 1.3), (900, 420, 1.1))); tree(c, 930, GT+10, .95, 'spring', 0); [circ(c, x, FL+y, 13, col) for x, y, col in ((90, 120, PINK2), (180, 210, WHITE), (960, 170, GOLD), (880, 260, PINK2), (60, 300, GOLD))]
def hero(c, x, y, p, **k): return fig(c, P_(HERO, scale=1.42), x, y, p, **k)
def shot(c, n):
    """撮れた写真 (中央 540, 960 を中心に 860x1080 くらい)"""
    if n == 1: back_(c); fam(c, 0); w = hero(c, 770, FL+70, ps(-1, torso=10, rot=-60, a1=(150, 170), a2=(-150, -170), l1=(60, 20), l2=(-40, -80)), g=FL+30)
    elif n == 2:
        back_(c); fam(c, 0, face_=('sleep', 'open', 'sleep', 'wide'), lean=(-12, 0, 0, 14)); front(c, 780, FL-10, HERO, 1.02, 'm', eye='sleep', a1=(150, 170)); dog(c, 420, FL-60, 1, .1, 'run', 1.9, 2, g=False)
    elif n == 3: back_(c); fam(c, 0, face_='wide'); catbutt(c)
    elif n == 4: c.drawColor(0xFF9AD6F0); cloud_(c, 420, 800, 2.6); cloud_(c, 700, 1180, 2.); bird(c, 600, 640, 1, .1, 2.2, 1); [c.drawOval(skia.Rect.MakeLTRB(x, 1380-h, x+34, 1600), P(0xFF7DB86A)) for x, h in ((140, 160), (190, 90), (250, 200), (830, 170), (890, 80))]
    else: 
        back_(c); laugh(c, .35); petals(c, 1., 26, 3, 1, PINK, 80, 1000, 420, 1500)
def catbutt(c):
    """レンズをのぞき込むネコのどアップ"""
    kitty(c, 330, 2330, 1, dict(C_.c_sit, eye=1.15, lx=0, ly=2), 1., 6.8, g=False)
def laugh(c, t):
    """笑いころげるみんな"""
    k = math.sin(t*24); front(c, 230, FL-6, FAM[0][0], 1., 'm', old=1, eye='happy', lean=-14+3*k, head=-10, a1=(60, -80), a2=(60, -80)); front(c, 372, FL, FAM[1][0], .92, 'f', old=1, eye='happy', lean=16+3*k, head=10, a1=(150, 100), a2=(40, -90)); front(c, 700, FL-6, FAM[2][0], 1., 'w', eye='happy', lean=14-3*k, head=10, a1=(60, -80), a2=(60, -80)); front(c, 850, FL, HERO, 1.05, 'm', eye='happy', lean=-18+3*k, head=-12, a1=(40, -80), a2=(150, 160)); front(c, 530, FL+70, FAM[3][0], .74, 'm', eye='happy', a1=(150, 170), a2=(150, 170), lean=4*k); dog(c, 250, FL+140, 1, t, 'sit', 1.05, 2); kitty(c, 830, FL+130, -1, C_.c_smug, t, .95)
def photo(c, t, a, b, n, good=0):
    """画面に出てくる写真"""
    k = pulse(t, a, b, .18, .16)
    if k <= .02: return
    with at(c, 540, 900, k, -4+2*math.sin(t*2) if not good else 0): rect(c, -432, -560, 864, 1060, 0xFF1B1D2B, r=18, a=.25); rect(c, -440, -580, 880, 1060, WHITE, r=14); c.save(); c.clipRect(skia.Rect.MakeLTRB(-400, -540, 400, 360)); c.translate(-540*.86, -960*.86-130+40); c.scale(.86, .86); shot(c, n); c.restore()
    if k > .9 and t > a+.4:
        kk = back(prog(t, a+.4, .15)); x, y = 880, 1330
        if not good: [poly(c, [(x-70*kk, y-d*70*kk), (x+70*kk, y+d*70*kk)], 0xFFE8493A, stroke=36, close=False) for d in (-1, 1)]
        else: star(c, x, y, 120*kk, GOLD, 10*math.sin(t*6)); lines(c, x, y, 12, 150, 190, GOLD, kk, 0, 360, 12)
def paint(c, t):
    if t >= T['wall']: return wall(c, t)
    v = camk(t, (0, (540, 1040, 1.02)), (T['p1'], (540, 1000, 1.), .3)); jit = lambda a: 0
    with view(c, v, shake(t, (T['s4']+.1, 10))):
        back_(c)
        for k, (r_, s) in enumerate((('run1', 's1'), ('run2', 's2'), ('run3', 's3'), ('run4', 's4'))):
            if t >= T[s]+.15 and k < 3: continue
            run, shotT = T[r_], T[s]
            break
        L = t >= T['laugh']
        if L: laugh(c, t-T['laugh'])
        else:
            face = 'open'; ln = (0, 0, 0, 0); jj = [0]*4
            if k == 1: face = ('sleep' if t > shotT-.5 else 'half', 'open', 'open', 'wide' if t > shotT-.4 else 'open'); ln = (-12*prog(t, shotT-.6, .4), 0, 0, 14*prog(t, shotT-.35, .15))
            if k == 2: face = 'wide' if t > shotT-.45 else 'open'
            if k == 3: face = 'wide' if t > shotT-.1 else 'happy' if t > run+.6 else 'open'
            fam(c, t, face_=face, j=jj, lean=ln)
            # 走ってくる主人公
            if t < run: hero(c, 540, FL+150, A_(t, (0, ps(-1, torso=10, head=8, a1=(60, 80), a2=(50, 70))),), g=None) if k == 0 else hero(c, 560, FL+150, ps(-1, torso=12, head=8, a1=(60+8*math.sin(t*20), 80), a2=(50, 70)))
            else:
                x = seg(t, (run, 560), (run+.75, 800)); y = seg(t, (run, FL+150), (run+.75, FL+10))
                if t < run+.75 or k == 0 and t < shotT:
                    if k == 0: x = seg(t, (run, 560), (shotT-.25, 760), (shotT, 790)); y = seg(t, (run, FL+150), (shotT-.25, FL+60)); trip = prog(t, shotT-.32, .3); hero(c, x, y, mix(rn(t*2.6, 1), ps(1, torso=10, rot=-70, a1=(150, 170), a2=(-150, -170), l1=(60, 20), l2=(-40, -80)), trip), g=FL+60)
                    else: hero(c, x, y, rn(t*3, 1))
                elif k == 0: hero(c, 830, FL+60, ps(1, rot=-86, torso=0, a1=(150, 170), a2=(-150, -170), l1=(20, 10), l2=(-10, -30))); dizzy(c, 1000, FL-30, t) if t > shotT+.1 else None
                else: front(c, 780, FL-10, HERO, 1.02, 'm', eye=('sleep' if k == 1 and abs(t-shotT) < .12 else 'happy' if k == 3 and t < shotT-.1 else 'wide' if k > 1 and t > shotT-.45 else 'open'), a1=(150, 170) if t > shotT-.5 else (10, 6))
            if k == 1 and t > shotT-.55: q = prog(t, shotT-.55, .8); dog(c, lerp(-200, 900, q), FL-20-330*math.sin(math.pi*q), 1, t, 'run', 1.6, 2, g=FL)
            if k == 1 and t < shotT-.6: zz(c, 200, 780, t, INK, .8) if t > run+.5 else None
        cf = prog(t, T['s4']-.12, .3)**2 if t < T['s5'] else 1; cx_ = 540 if cf == 0 else 540-60*cf
        if not on(t, T['s3']-.55, T['s3']+.2): camera(c, 540, 1900, t, cf, int(t*10) % 2 if any(on(t, T[s]-1.05, T[s]) for s in ('s1', 's2', 's3', 's4')) or on(t, T['s5']-.3, T['s5']) else 0)
        if on(t, T['s3']-.6, T['s3']+.2): k3 = out(prog(t, T['s3']-.6, .3)); c.save(); c.translate(0, 900*(1-k3)); catbutt(c); c.restore()
        if k == 3 and cf > 0 and t < T['s4']+.5: impact(c, 300, 1860, t, T['s4']+.12, 100, INK, .35, 12)
        if L: [ha(c, x, y, t, T['laugh'], T['s5']-T['laugh'], col, f) for x, y, col, f in ((120, 850, FAM[0][0], -1), (960, 850, HERO, 1))]
        for s in ('s1', 's2', 's3', 's4'): count(c, t, T[s])
    dim_ = max(pulse(t, T['p%d' % i], [0, T['run2']-.05, T['run3']-.05, T['run4']-.05, T['laugh']-.05, 99][i], .2, .2) for i in range(1, 6)); dim(c, .45*min(1, dim_))
    for i, b in ((1, T['run2']-.05), (2, T['run3']-.05), (3, T['run4']-.05), (4, T['laugh']-.05)): photo(c, t, T['p%d' % i], b, i)
    if t > T['p5']: photo(c, t, T['p5'], 99, 5, 1); confetti(c, t, T['p5']+.3, 60, 5)
    for s in ('s1', 's2', 's3', 's4', 's5'): flash(c, t, T[s]+.05, .3)
def wall(c, t):
    u = t-T['wall']; z = lerp(1.55, 1., inout(prog(u, .3, 1.2)))
    with view(c, (540, lerp(700, 1040, inout(prog(u, .3, 1.2))), z)):
        room(c, 0xFFF7E9D2, 0xFFFFF8EC, 0xFFCFA97C); lampst(c, 960, FL, 1); pic(c, 540, 700, 620, 700, WHITE, 0xFFB98A5E); c.save(); c.clipRect(skia.Rect.MakeLTRB(240, 360, 840, 1040)); c.translate(540-540*.64, 700-1080*.64); c.scale(.64, .64); shot(c, 5); c.restore(); rect(c, 230, 350, 620, 700, 0xFF8A5F38, r=2, stroke=10)
        g = lambda i: back(prog(u, 1.0+i*.12, .25))
        [front(c, x, FL+160+400*(1-min(1, g(i))), col, s, kd, eye=None, old=0, head=(-8 if x < 540 else 8), a1=(10, 6)) for i, (x, col, s, kd) in enumerate(((300, HERO, 1.05, 'm'), (440, WIFE, 1., 'w'), (640, KID, .98, 'm')))]; kitty(c, 850, FL+190, -1, C_.c_up, t, 1.); hearts(c, 470, FL-400, t, T['wall']+1.7, T['wall']+3.3, .3, 160)
    if t > T['end']: dim(c, prog(t, T['end']+.5, .35), 0xFFFFFF)
    flash(c, t, T['wall'], .4)
def sound(m):
    m.M('sanjinooyatsu', 0, T['s1']-.02, 2, .95, .05, .02); m.M('sanjinooyatsu', T['run2'], T['s2']-.02, 20, .95, .05, .02); m.M('sanjinooyatsu', T['run3'], T['s3']-.5, 38, .95, .05, .1); m.M('sanjinooyatsu', T['run4'], T['s4']-.1, 56, .95, .05, .02); m.M('natsukashiiegao', T['p5'], DUR, 45, 1.15, .15, .6)
    for s in ('s1', 's2', 's3', 's4'): [m.put(T[s]-1.05+i*.35, ding([1319 if i < 2 else 1760], .18, 14), .26) for i in range(3)]
    for s in ('s1', 's2', 's3', 's4', 's5'): m.E(T[s], 'camera_shoot1b', .8)
    for r in ('run1', 'run2', 'run3', 'run4'): m.E(T[r]-.35, 'click', .4); m.E(T[r], 'start_running', .4, .8, fo=.1)
    for i, k in enumerate(('p1', 'p2', 'p3', 'p4')): m.E(T[k]+.05, 'swish1_1', .3, .3); m.E(T[k]+.4, 'loser', .3, .7, fo=.2)
    m.E(T['s1']-.05, 'put_large_bag', .5); m.E(T['s2']-.55, 'maltese_dog6', .4, .8); m.E(T['s2']-1.2, 'snoring', .14, .6); m.E(T['s3']-.6, 'poyo', .4, pitch=.7); m.E(T['s3']-.55, 'cat5a', .34, .6); m.E(T['s4']-.1, 'swish1_1', .3, .3); m.E(T['s4']+.12, 'put_heavy_box', .6)
    m.E(T['laugh'], 'poyo', .2); [m.E(T['laugh']+.05+i*.2, 'short_clap1', .16, .15) for i in range(5)]; m.E(T['laugh']+.02, 'womens_cheer', .24, 1.0, fo=.2); m.E(T['p5']+.4, 'sp_glock', .5); m.E(T['p5']+.42, 'party_popper1', .3); m.E(T['wall']+1.0, 'walk_floor_slowly1', .14, .8, fo=.2)
if __name__ == '__main__': main(paint, sound, DUR)
