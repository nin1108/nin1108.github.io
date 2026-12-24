"""13. クモ: 小さなお客さん"""
from kit import *
DUR = 19.4; mom, dad, gp, kid = P_(WIFE, 'w', scale=1.42), P_(DAD, scale=1.46), P_(0xFF7A6BB0, 'm', 75, scale=1.42, old=.5), P_(KID, 'm', 4, scale=1.55)
T = dict(drop=.4, see=1.6, up=2.0, dadin=2.7, brave=3.4, dsee=4.2, dup=4.5, gin=5.3, gup=6.0, dogup=6.7, wave=7.5, kid=8.7, hand=9.8, ride=10.3, walk=11.0, sill=12.2, bye=12.9, clap=13.2, night=14.2, web=14.6, morn=16.2, love=16.6, fam=17.5, end=18.6)
STX = 330                                    # 小さな台
def spider(c, x, y, t, s=1., rot=0, wave=0, hold=0, bag=None):
    with at(c, x, y, s, rot):
        for d in (-1, 1):
            for i in range(4): a = math.radians(-50+i*32+(6*math.sin(t*12+i*1.7+d) if not hold else 0)); r = 1 if not (wave and d > 0 and i == 0) else 1; ex, ey = d*34*math.cos(a), 34*math.sin(a)-8; fx, fy = d*52*math.cos(a), 34*math.sin(a)+16; (poly(c, [(d*12, 0), (d*30, -26), (d*44, -50+12*math.sin(t*16))], INK, stroke=5, close=False) if wave and d > 0 and i == 0 else poly(c, [(d*12, 0), (ex, ey), (fx, fy)], INK, stroke=5, close=False))
        circ(c, 0, 0, 25, INK); [circ(c, d*9, -3, 8.5, WHITE) for d in (-1, 1)]; [circ(c, d*9+1.5*math.sin(t*3), -2, 4, INK) for d in (-1, 1)]; c.drawArc(skia.Rect.MakeLTRB(-6, 6, 6, 15), 10, 160, False, P(WHITE, stroke=3))
        if bag: rect(c, 24, 2, 24, 18, bag, r=4)
NP = 22
def heartweb(c, x, y, k, s=1., dew=0, t=0):
    """ハートの形の巣"""
    if k <= 0: return
    H_ = [(16*math.sin(a)**3*13, -(13*math.cos(a)-5*math.cos(2*a)-2*math.cos(3*a)-math.cos(4*a))*13) for a in np.linspace(0, 2*math.pi, NP+1)[:-1]]
    with at(c, x, y, s):
        n = NP+5*NP; done = k*n
        for i, p in enumerate(H_): 
            if i < done: poly(c, [(0, -10), (p[0]*1.18*min(1, done-i), p[1]*1.18*min(1, done-i))], WHITE, stroke=4, close=False, a=.95)
        for r in range(5):
            for i in range(NP):
                m = done-NP-r*NP-i
                if m > 0: q = .24+.19*r; a, b = H_[i], H_[(i+1) % NP]; mm = min(1, m); poly(c, [(a[0]*q, a[1]*q-10*(1-q)), (lerp(a[0], b[0], mm)*q, lerp(a[1], b[1], mm)*q-10*(1-q))], WHITE, stroke=10 if r == 4 else 3.5, close=False, a=.95)
        if dew: [circ(c, H_[i][0]*(.24+.19*r), H_[i][1]*(.24+.19*r)-8, 5+3*abs(math.sin(t*4+i+r)), mixc(0xFFBFE8F8, WHITE, abs(math.sin(t*3+i*2+r))), dew) for r in range(2, 5) for i in range(NP)]
    if k < 1: i = int((done-NP) % NP) if done > NP else 0; r = int((done-NP)//NP) if done > NP else 0; q = .24+.19*r; spider(c, x+H_[i][0]*q*s, y+H_[i][1]*q*s, t*2, .8)
WX, WY, WW, WH = 590, 440, 420, 470
def rm(c, t):
    n = inout(prog(t, T['night'], .4))*(1-inout(prog(t, T['morn'], .5))); mo = inout(prog(t, T['morn'], .5))
    room(c, mixc(0xFFFBEBD6, 0xFF434C78, n), mixc(0xFFFFF8EE, 0xFF565F8E, n), mixc(0xFFD3AE82, 0xFF4A435C, n)); window(c, WX, WY, WW, WH, mixc(mixc(0xFFBFE3F2, 0xFFEE9A6E, mo), 0xFF1B2450, n)); c.save(); c.clipRect(skia.Rect.MakeXYWH(WX, WY, WW, WH)); rect(c, WX, WY+WH-120, WW, 140, mixc(0xFF9CCB7C, 0xFF2A4048, n)); [circ(c, WX+(i*71+20) % WW, WY+(i*97+30) % (WH-150), 4, WHITE, n) for i in range(14)]; circ(c, WX+330, WY+90, 40, 0xFFFFF3C4, n); (circ(c, WX+70, WY+WH-150, 70, 0xFFFFE08A, mo) if mo else None); c.restore()
    k = prog(t, T['web'], T['morn']-T['web']-.1)
    if t > T['web']: heartweb(c, WX+WW/2, WY+WH/2-10, k, .92, mo, t)
    op = inout(prog(t, T['sill']-.7, .3))*(1-inout(prog(t, T['night']-.1, .2)))
    if op < .5: rect(c, WX+WW/2-5, WY, 10, WH, 0xFFD9CDBB) if t < T['night'] else None; (rect(c, WX, WY+WH/2-5, WW, 10, 0xFFD9CDBB) if t < T['night'] else None); rect(c, WX-24, WY+WH+8, WW+48, 18, 0xFFC9BAA4, r=6)
    else: rect(c, WX-24, WY+WH+8, WW+48, 18, 0xFFC9BAA4, r=6); [poly(c, [(WX+(WW if q > 0 else 0), WY), (WX+(WW if q > 0 else 0)+q*90, WY-30), (WX+(WW if q > 0 else 0)+q*90, WY+WH+30), (WX+(WW if q > 0 else 0), WY+WH)], 0xFFD9CDBB) for q in (-1, 1)]
    flower = (WX+90, WY+WH+4); poly(c, [(flower[0], flower[1]), (flower[0]+4, flower[1]-70)], 0xFF4E9A57, stroke=8, close=False); [circ(c, flower[0]+4+20*math.cos(a), flower[1]-84+20*math.sin(a), 15, PINK2) for a in np.linspace(0, 6.28, 6)[:-1]]; circ(c, flower[0]+4, flower[1]-84, 13, GOLD); poly(c, [(flower[0]-34, flower[1]-34), (flower[0]+34, flower[1]-34), (flower[0]+26, flower[1]+6), (flower[0]-26, flower[1]+6)], 0xFFD9835A); return n
def paint(c, t):
    v = camk(t, (0, (540, 1000, 1.06)), (T['drop']+.5, (500, 860, 1.4), .5), (T['see']+.1, (540, 990, 1.05), .15), (T['dogup'], (480, 850, .87), .4), (T['wave'], (560, 880, 1.25), .4), (T['kid']-.1, (540, 930, .92), .4), (T['hand']-.1, (660, 1160, 1.5), .4), (T['walk']-.1, (560, 940, .94), .5), (T['sill']-.1, (720, 820, 1.45), .5), (T['clap'], (540, 1000, 1.05), .3), (T['web']-.2, (780, 720, 1.7), .6), (T['morn'], (780, 720, 1.7), .1), (T['love']-.1, (560, 960, 1.05), .5), (T['fam']+.1, (540, 880, .88), .3))
    with view(c, v, shake(t, (T['up']+.2, 8), (T['dup']+.25, 14), (T['gup']+.3, 14), (T['dogup']+.3, 10), (T['fam']+.2, 16))):
        n = rm(c, t); rug(c, 560, FL+50, 420, 0xFF9DBFA8); again = t > T['fam']; scared = on(t, T['up'], T['bye']+.2)
        # 台の上に積み上がる大人たち
        s_h = 178; tr = 3*math.sin(t*50) if scared and t < T['clap'] or again else 0; stool(c, STX, FL+10, 0xFF9A6E48); base = FL+10-s_h; down = inout(prog(t, T['clap']-.1, .4))*(1 if t < T['fam'] else 0); a2 = back(prog(t, T['fam']+.05, .3)) if again else 0; lift = (1-down) if not again else a2
        hug = lambda f: ps(f, torso=6, head=12, a1=(60, 130), a2=(50, 120), l1=(60, -30), l2=(46, -50))
        q1 = back(prog(t, T['up'], .28))
        # 母
        if t < T['up']: mx, my, mp = 560, FL+30, A_(t, (0, lambda q: ps(-1, torso=10, head=14, a1=(50+16*math.sin(q*7), 80), a2=(20, 40))), (T['see'], ps(-1, torso=-14, head=-16, a1=(130, 170), a2=(110, 150), l1=(24, 0), l2=(-10, -20)), .1, back))
        elif not again: mx = lerp(lerp(560, STX, min(1, q1)), 170, down); my = lerp(lerp(FL+30, base, min(1, q1))-160*math.sin(math.pi*clamp(q1)), FL+60, down); mp = ps(1, torso=-4, head=4, a1=(60, 130), a2=(50, 120), l1=(10, 2), l2=(-10, -6)) if down < .5 else CLP(t, 1) if t < T['night'] else ps(1, torso=0, head=-10, a1=(40, 130), a2=(30, 124))
        else: mx, my, mp = lerp(170, STX, a2), lerp(FL+60, base, min(1, a2))-120*math.sin(math.pi*clamp(a2)), ps(1, torso=-4, head=4, a1=(60, 130), a2=(50, 120))
        # 父
        if T['dadin']-.2 < t:
            sh_ = FL+10-s_h-mom.s*S*6.2
            if t < T['dup']: dx = seg(t, (T['dadin']-.2, 1250), (T['brave'], 760)); dy = FL+40; dp = A_(t, (0, lambda q: wk(-q*2, -1, 1.1, torso=-6)), (T['brave'], ps(-1, torso=-10, head=-6, a1=(-40, -140), a2=(-50, -140), l1=(20, 0), l2=(-20, 0)), .15, back), (T['brave']+.45, ps(-1, torso=8, head=-14, a1=(60, 110), a2=(-40, -100)), .2, inout), (T['dsee'], ps(-1, torso=-16, head=-14, a1=(140, 170), a2=(-140, -170), l1=(24, 0), l2=(-20, -20)), .1, back))
            elif not again: q = clamp(back(prog(t, T['dup'], .28), 1.)); dx = lerp(lerp(760, STX+66, q), 330, down); dy = lerp(lerp(FL+40, base-150, q)-200*math.sin(math.pi*q), FL+80, down); dp = hug(-1) if down < .5 else CLP(t, 1) if t < T['night'] else ps(1, torso=0, head=-10, a1=(40, 130), a2=(-10, 0))
            else: q = clamp(a2); dx, dy, dp = lerp(330, STX+66, q), lerp(FL+80, base-150, q)-150*math.sin(math.pi*q), hug(-1)
        # 祖父
        gx = None
        if t > T['gin']-.2:
            if t < T['gup']: gx = seg(t, (T['gin']-.2, 1250), (T['gup']-.25, 720)); gy = FL+50; gpz = A_(t, (0, lambda q: wk(-q*1.8, -1, .8)), (T['gup']-.25, ps(-1, torso=-14, head=-10, a1=(140, 170), a2=(-140, -170)), .1, back))
            elif not again: q = clamp(back(prog(t, T['gup'], .3), 1.)); gx = lerp(lerp(720, STX-70, q), 490, down); gy = lerp(lerp(FL+50, base-330, q)-160*math.sin(math.pi*q), FL+70, down); gpz = hug(1) if down < .5 else CLP(t, 1) if t < T['night'] else ps(1, torso=0, head=-10, a1=(40, 130), a2=(30, 124))
            else: q = clamp(a2); gx, gy, gpz = lerp(490, STX-70, q), lerp(FL+70, base-330, q)-150*math.sin(math.pi*q), hug(1)
        hide = t > T['web']+.2 and t < T['morn']-.05
        if not hide:
            wm = fig(c, mom, mx+tr, my, mp, g=None if my > FL else False)
            if T['dadin']-.2 < t: wd = fig(c, dad, dx-tr, dy, dp, g=None if dy > FL else False)
            if gx is not None: wg = fig(c, gp, gx+tr, gy, gpz, g=None if gy > FL else False)
            # 犬とネコも
            if t > T['dogup']-.5 and (t < T['clap']+.3 or again):
                q = clamp(prog(t, T['dogup'], .32)) if not again else clamp(a2); topy = base-330-gp.s*S*6.6; dog(c, lerp(1100, STX+30, q), lerp(FL+60, topy, q)-120*math.sin(math.pi*q) if q < 1 else topy, -1 if q < 1 else 1, t, 'run' if q < 1 else 'sit', .8, .0, g=False); q2 = clamp(prog(t, T['dogup']+.22, .32)) if not again else clamp(a2); (kitty(c, lerp(1150, STX-10, q2), lerp(FL+60, topy-190, q2)-120*math.sin(math.pi*q2), -1 if q2 < 1 else 1, C_.c_leap if q2 < 1 else C_.c_up, t, .72, g=False) if q2 > 0 else None)
            elif on(t, T['clap']+.3, T['night']+.3) or on(t, T['morn'], T['fam']): dog(c, 100, FL+190, 1, t, 'sit', .95, 2)
            if scared and t < T['clap'] or again: sweat(c, STX, base-560, t, 3)
        mark(c, '!!!', mx+30, 720, t, T['see']+.02, INK, .5, 140); mark(c, '!!', 800, 740, t, T['dsee'], INK, .4, 140); mark(c, '!?', 730, 760, t, T['gup']-.25, INK, .4, 130)
        # クモ
        SX, SY = 700, 1010
        if t < T['ride']+.05:
            y = seg(t, (T['drop'], 260), (T['see']-.2, 900), (T['wave'], 900), (T['wave']+.3, 860), (T['kid'], 860), (T['hand'], 1160), (T['ride'], 1196)); sw = 26*math.sin(t*2.6); poly(c, [(SX, -400), (SX+sw, y)], WHITE if n > .5 else 0xFF8E9AA6, stroke=3.5, close=False); spider(c, SX+sw, y, t, 1.05, sw*.3, wave=on(t, T['wave'], T['kid']) or t < T['see']); mark(c, '?', SX+sw+90, y-60, t, T['wave']-.55, INK, .55, 100)
        # 子ども
        if t > T['kid']-.6:
            kx = seg(t, (T['kid']-.6, 1200), (T['hand']-.1, 800), (T['walk'], 800), (T['sill']-.3, 710), (T['clap'], 710), (T['clap']+.4, 660)); st = clamp(prog(t, T['sill']-.45, .25))*(1-clamp(prog(t, T['clap'], .3))); 
            if st > 0: rect(c, 640, FL-86*1+30, 150, 100, 0xFF9A6E48, r=10)
            ky = FL+50-100*st; kf = -1 if t < T['walk'] else -1
            kp = A_(t, (0, lambda q: wk(-q*2.2, -1)), (T['hand']-.1, ps(-1, torso=0, head=-10, a1=(100, 96), a2=(-10, 0)), .2, inout), (T['walk']-.2, ps(-1, torso=0, head=4, a1=(80, 100)), .2, inout), (T['walk'], lambda q: wk(-q*2, -1, .7, a1=(80, 100)), .1, inout), (T['sill']-.3, ps(1, torso=6, head=-10, a1=(110, 130)), .2, inout), (T['bye'], lambda q: ps(1, torso=0, head=-14, a1=(140, 168+14*math.sin(q*16))), .15, inout), (T['clap']+.1, lambda q: ps(-1, torso=-4, a1=(140, 165), a2=(-140, -165)), .15, back), (T['night'], ps(1, torso=0, head=-14, a1=(40, 60))))
            if not hide: 
                wk_ = fig(c, kid, kx, ky, kp, g=None); h = wk_['a1h']
                if on(t, T['ride'], T['sill']+.3): spider(c, h[0], h[1]-30, t, 1.05)
                if on(t, T['clap'], T['night']): lines(c, kx, wk_['head'][1], 14, 110, 160, GOLD, back(prog(t, T['clap'], .15)), 180, 360, 11)
                if on(t, T['love'], T['fam']): hearts(c, kx-100, 1000, t, T['love'], T['fam']+.4, .16, 330)
        if on(t, T['sill']+.3, T['web']): spider(c, WX+94, WY+WH-116, t, 1.0, wave=1)
        if again:                                                # 家族を連れてごあいさつ
            for i in range(11): a = T['fam']-.35+i*.06; x = 480+i*58+10*math.sin(i*2.); y = seg(t, (a, -300), (a+.4, 640+110*(i % 3)+30*math.sin(i), out)); s_ = 1.5 if i == 5 else .8+.12*(i % 3); poly(c, [(x, -500), (x, y)], 0xFF8E9AA6, stroke=3, close=False); spider(c, x, y, t+i*.3, s_, 6*math.sin(t*4+i), wave=1, bag=CONF[i % 5] if i % 2 else None)
        elif t > T['fam']-.35:
            for i in range(11): a = T['fam']-.35+i*.06; x = 480+i*58+10*math.sin(i*2.); y = seg(t, (a, -300), (a+.4, 640+110*(i % 3)+30*math.sin(i), out)); s_ = 1.5 if i == 5 else .8+.12*(i % 3); poly(c, [(x, -500), (x, y)], 0xFF8E9AA6, stroke=3, close=False); spider(c, x, y, t+i*.3, s_, 6*math.sin(t*4+i), wave=1, bag=CONF[i % 5] if i % 2 else None)
        if again: mark(c, '!!!', 830, 1100, t, T['fam']+.1, INK, .8, 150)
    shut(c, t, DUR, .8, 700, 800); shut(c, t, 0, .8, 640, 900)
def CLP(t, f): k = abs(math.sin(t*14)); return ps(f, torso=0, a1=(70+22*k, 112), a2=(60-20*k, 108))
def sound(m):
    m.M('pugtoosanpo', 0, T['see'], 8, 1.05, .1, .02); m.M('chocolatedaisakusen', T['see']+.1, T['wave']-.1, 0, 1., .02, .2); m.M('hidamari', T['kid']-.2, T['clap']+.1, 0, 1., .3, .2); m.M('hoshinomatataki', T['night'], T['fam']-.1, 1, 1.05, .2, .05); m.M('chocolatedaisakusen', T['fam']+.05, DUR, 0, 1.1, .02, .4)
    m.put(T['drop'], sweep(1500, 700, 1.0), .08); m.E(T['drop']+.1, 'poyo', .16, pitch=1.6); m.E(T['see'], 'surprise', .5, .6); m.E(T['up'], 'swish1_1', .3, .3); m.E(T['up']+.25, 'stamp', .4, .2); m.steps(T['dadin']-.1, T['brave'], .2, .24, .3); m.E(T['brave'], 'fanfare1', .3, .45, fo=.1); m.E(T['dsee'], 'surprise', .5, .5); m.E(T['dup'], 'swish1_1', .3, .3); m.E(T['dup']+.27, 'put_large_bag', .5); m.steps(T['gin']-.1, T['gup']-.3, .2, .2, .3); m.E(T['gup']-.25, 'surprise', .4, .4); m.E(T['gup']+.28, 'put_large_bag', .5)
    m.E(T['dogup']-.3, 'maltese_dog6', .4, .6); m.E(T['dogup']+.3, 'poyo', .4); m.E(T['dogup']+.45, 'cat5a', .3, .5); m.E(T['wave']-.55, 'by_chance', .24); m.E(T['wave']+.1, 'poyo', .2, pitch=1.8); m.E(T['wave']+.6, 'poyo', .2, pitch=1.9); m.E(T['kid']-.4, 'dwarf_footsteps', .3, .8, fo=.1); m.E(T['ride'], 'sp_glock', .4); m.E(T['sill']-.65, 'open_bedroom_door', .2, .4); m.E(T['sill']+.3, 'poyo', .3, pitch=1.4); m.E(T['clap'], 'short_clap4', .4, 1., fo=.3); m.E(T['clap']+.05, 'cheers2', .24, .8, fo=.3)
    m.E(T['night'], 'insects_sing_in_fall1', .1, 2.0, 8, fi=.2, fo=.3); [m.put(T['web']+i*.13, ding([1568*(1+.06*(i % 5)), 3136], .2, 16), .08) for i in range(12)]; m.E(T['morn'], 'sparrows', .16, 1.3, fi=.1, fo=.2); m.E(T['love'], 'sp_celesta', .4); [m.E(T['fam']-.3+i*.08, 'poyo', .2, pitch=1.3+.08*i) for i in range(6)]; m.E(T['fam']+.08, 'surprise', .6, .6); m.E(T['fam']+.3, 'put_large_bag', .5); m.E(T['fam']+.12, 'large_drum1', .3, .9)
if __name__ == '__main__': main(paint, sound, DUR)
