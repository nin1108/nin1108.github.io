"""後半: 思春期から最期、その後まで"""
from scenes1 import *
from scenes1 import _corridor, _steps, _school
wife, girl = Who(WIFE, 'w', scale=.95), Who(GIRL, 'd')

def _door(c, t, d, teen, pa, ma, knows=False):
    """部屋に閉じこもる子と、おにぎりを置く親"""
    c.drawColor(0xFFF3E7D3); rect(c, 0, GT, 1920, 300, 0xFFB98F63); rect(c, 0, GT-20, 1920, 20, 0xFFD9BE96); rect(c, 0, 640, 1920, 8, 0xFFE2D0B3)
    rect(c, 1420, 250, 200, 150, 0xFFC9B08A, r=6); rect(c, 1436, 266, 168, 118, 0xFFBFE3F2); tree(c, 1520, 384, .13, 'summer', t); slam = 1.75
    sh = 9*math.exp(-(t-slam)*9)*math.cos((t-slam)*60) if t > slam else 0; bang2 = 3.55; sh += 6*math.exp(-(t-bang2)*9)*math.cos((t-bang2)*60) if t > bang2 else 0
    op = 1-clamp(prog(t, slam-.09, .09)) if t > 1.0 else prog(t, .7, .3); late = prog(t, d-1.5, .3)*(1-prog(t, d-.65, .3)); door(c, 960+sh, GT, 250, 520, max(op, late*.5), 0xFF9C7148, 0xFF6B5138 if t < d-1.6 else 0xFFFFE9B8)
    tx = lerp(330, 930, prog(t, 0, 1.45)); 
    if t < slam:
        with fade(c, 1-prog(t, 1.4, .25)): fig(c, teen, tx, FL, wk(wphase(tx, teen), 1, 1.1, torso=16, head=16, a1=(12, 20), a2=(6, 14)))
    px = lin(t, (0, 60), (2.0, 640), (4.3, 640), (5.0, 500)) if not knows else lin(t, (0, 60), (2.1, 620), (3.9, 620))
    tray = 5.05
    if not knows:
        kn = lambda q: ps(1, torso=6, a1=(100+18*max(0, math.sin((q-2.35)*18)), 118), a2=(-8, 10)); p = Play((0, lambda q: wk(wphase(px, pa), 1, 1, a1=(70, 90))), (2.05, ps(1, a1=(100, 118)), .15, out), (2.35, kn, .05, out), (3.05, ps(1, torso=6, head=10, a1=(96, 110)), .15, out), (bang2, ps(1, torso=-16, head=-8, a1=(110, 160), a2=(90, 150), l1=(16, 4), l2=(-20, -14)), .1, out), (4.1, ps(1, torso=10, head=26, a1=(6, 6), a2=(-2, 0)), .3, inout)).at(t)
        fig(c, pa, px, FL, p); mx = lin(t, (0, -200), (3.9, -120), (tray, 700), (5.6, 700), (7.2, 420)); going = t > 5.7
        q = Play((0, lambda u: wk(wphase(mx, ma), 1, .9, a1=(64, 100), a2=(56, 94))), (tray, ps(1, torso=50, head=-6, a1=(50, 40), a2=(40, 34), l1=(70, -20), l2=(20, -60)), .22, inout), (5.55, ps(1, torso=0), .2, inout), (5.75, lambda u: wk(-wphase(mx, ma), -1, .8), .1, out)).at(t); w = fig(c, ma, mx, FL, q); hold_ = t < tray+.25
    else:
        p = Play((0, lambda q: wk(wphase(px, pa), 1, 1, a1=(70, 90))), (2.15, ps(1, a1=(100, 118)), .15, out), (2.6, ps(1, torso=2, head=10, a1=(100, 118)), .2, inout), (3.0, ps(1, torso=4, head=24, a1=(8, 10)), .3, inout), (3.7, ps(1, torso=56, head=-6, a1=(44, 36), a2=(36, 30), l1=(70, -20), l2=(20, -60)), .25, inout), (4.3, ps(1, torso=-2, head=-4, a1=(12, 18)), .25, inout)).at(t); w = fig(c, pa, px, FL, p); hold_ = 0; tray = 3.7
        if t > 4.5: a = inout(prog(t, 4.5, .5))*(1-prog(t, 5.8, .5)); 
        if t > 4.5 and a > 0:
            with fade(c, a*.4): fig(c, father(age=45), px-150, FL, ps(1, torso=2, head=6, a1=(52, -38), a2=(-54, 30)))
        if t < 3.9: tx_, ty_ = w['a1h']; 
    def tr(x, y): rect(c, x-62, y-8, 124, 14, 0xFF7A4A33, r=6); onigiri(c, x-24, y-36, .72); onigiri(c, x+28, y-36, .72)
    if hold_ and t > 3.9: tr(w['a1h'][0]+20, w['a1h'][1]-6)
    elif not knows and t >= tray or knows and t > 3.85:
        g = prog(t, d-1.0, .35); x_, y_ = 800, FL-8
        if g < 1:
            if late > .3: hx = lerp(900, 820, prog(t, d-1.25, .2))+90*g; capsule(c, (960, FL-60), (hx, FL-40), 16, 13, P(teen.col))
            tr(x_+120*g, y_-20*g)
    if slam < t < slam+.5: lines(c, 960, FL-260, 14, 330, 390, INK, 1, 0, 360, 11, 1-prog(t, slam+.2, .3)); 
    mark(c, 'バタン!', 1250, 470, t, slam, INK, .8, 88); mark(c, 'ドン!', 1240, 500, t, bang2, INK, .6, 80) if not knows else None
    if not knows: mark(c, 'コンコン', 760, 430, t, 2.4, INK, .8, 46)
def doorslam(c, t, d):
    with cam(c, 860, 630, 1.24): _door(c, t, d, hero(14), father(age=44), mother)
def door2(c, t, d):
    with cam(c, 860, 630, 1.24): _door(c, t, d, Who(GIRL, 'd', 14), hero(45), None, True)

def umbrella_(c, t, d):
    grad(c, 0, FL, 0xFF8497A8, 0xFFB4C2CB); [rect(c, i*260-40, 420-i*37 % 130, 200, 500, 0xFF95A6B4) for i in range(9)]; rect(c, 0, GT, 1920, 300, 0xFF76848F)
    run = 5.0; g_ = Who(WIFE, 'w', 15); h = hero(15); gx = 1270
    rect(c, 1080, 300, 560, 34, 0xFF5E6B77, r=6); [rect(c, x, 330, 18, FL-330, 0xFF5E6B77) for x in (1100, 1600)]; rect(c, 1330, FL-110, 230, 20, 0xFF8A6A4A, r=6); [rect(c, x, FL-92, 14, 92, 0xFF6E543A) for x in (1350, 1526)]
    x = lin(t, (0, 260), (2.5, 1010), (2.75, 1060), (3.2, 1100), (run, 1100), (7.0, 2050)) if t > 2.75 else lin(t, (0, 260), (2.5, 1010), (2.75, 1060))
    hold_ = t < 4.45
    gp = Play((0, lambda q: ps(-1, torso=-2, head=-14, a1=(20, 90), a2=(14, 84))), (3.3, ps(-1, torso=2, head=6, a1=(24, 96), a2=(18, 90)), .2, inout), (4.3, ps(-1, torso=6, a1=(84, 98), a2=(16, 60)), .2, inout), (4.6, ps(-1, torso=0, head=0, a1=(58, 142), a2=(16, 60)), .2, inout), (6.4, lambda q: ps(-1, torso=-2, head=-6, a1=(58, 142), a2=(40, 150)), .3, inout)).at(t)
    if t > 6.0: gp = dict(gp); gp = Play((0, gp), (0, gp)).at(t)
    face = -1 if t < 5.2 else 1; gp = dict(gp, face=face) if t > 5.2 else gp
    w = fig(c, g_, gx, FL, gp); 
    if not hold_: umbrella(c, w['a1h'][0]+6*face, w['a1h'][1]-6, 4*math.sin(t*2)+6*face, .92)
    hp = Play((0, lambda q: wk(wphase(x, h), 1, 1, a1=(56, 142), a2=(-10, 0))), (2.75, ps(1, a1=(56, 142)), .12, out), (3.25, ps(1, torso=-2, head=-2, a1=(56, 142)), .1, out), (3.6, ps(1, torso=-10, head=-6, a1=(92, 108), a2=(-12, -2)), .12, back), (4.45, ps(1, torso=-10, head=-6, a1=(80, 80)), .1, out), (4.75, ps(1, torso=4, a1=(20, 40), a2=(-30, 20)), .15, out), (run, lambda q: rn(x/(520*h.s), 1), .1, out)).at(t); w = fig(c, h, x, FL, hp)
    if hold_: k = prog(t, 3.6, .12); umbrella(c, w['a1h'][0]+4, w['a1h'][1]-4, lerp(3, 10, k)+2*math.sin(t*5), .92)
    if run < t < 7: [circ(c, x-40-i*50, FL-6-26*abs(math.sin(t*20+i)), 9, WHITE, .7) for i in range(5)]
    mark(c, '!', x+20, FL-430, t, 2.76, HERO, .6, 100); mark(c, '!?', gx+20, FL-440, t, 3.65, INK, .8, 90); rain(c, t, .75)
    if t > 6.9: k = back(prog(t, 6.9, .2), 3)*(1+.08*math.sin(t*9)); heart(c, gx+190, FL-560, 1.7*k, HERO, 1, 10)

def grad_(c, t, d):
    street(c, t, (0xFFF6D6DC, 0xFFFFF4EE)); tw = 1.05
    for i in range(6): f = Who(SHADE[i % 4], 'md'[i % 2], 18, acc=('cap',) if i % 2 == 0 else ()); xx = 520+i*170+(60 if i > 2 else 0); u = max(0, t-tw-.04*i); y = max(0, abs(math.sin(u*5.2))*46) if u > 0 else 0; fig(c, f, xx, FL-y, ps(1 if i < 3 else -1, torso=-4 if u else 0, a1=(150, 172) if u else (10, 20), a2=(-14, 0)), g=FL)
    h = hero(18); u = max(0, t-tw); y = abs(math.sin(u*5.2))*58 if u else 0; w = fig(c, h, 1010, FL-y, ps(1, torso=-8 if u else 2, head=-10 if u else 0, a1=(156, 172) if u else (40, 90), a2=(-150, -170) if u else (30, 84)), g=FL)
    hx, hy = w['a1h']; tb = lambda x, y, r: at(c, x, y, 1, r)
    for i in range(7): 
        x0 = 520+i*170 if i < 6 else hx; 
        if u > 0: yy = 470-900*u+720*u*u if i < 6 else hy-40-900*u+720*u*u; r_ = u*(400+i*50)
        else: continue
        with at(c, x0+30*math.sin(i)*u, yy, 1, r_): rect(c, -46, -11, 92, 22, 0xFF7A2B3A, r=6); rect(c, -8, -13, 16, 26, 0xFFF3D27A)
    if 0 < u < .4: lines(c, hx, hy-20, 9, 40, 80, 0xFFF3B63A, 1+u, -180, 0, 8, 1-u/.4)
    petals(c, t, 90, 8, 1, PINK, sp=150, wind=110, size=1.2)

def _station(c, t, d, pa, ma, kid, extra=None, sky=(0xFFCFE6F0, 0xFFFFF6EE)):
    grad(c, 0, FL, *sky); [cloud_(c, x+t*8, y, s) for x, y, s in ((300, 160, 1.), (1500, 130, 1.2))]; tree(c, 180, FL-30, .5, 'spring', t); tree(c, 1790, FL-30, .55, 'spring', t+1)
    dep = d-4.1; u = max(0, t-dep); off = 130*u*u+20*u; col = 0xFF5FA8A0
    # 電車
    c.save(); c.translate(off, 0)
    for n in (-1, 0):
        x0 = n*1500-60; rect(c, x0, 300, 1490, 510, 0xFFF4F1EA, r=26); rect(c, x0, 610, 1490, 60, col); rect(c, x0, 300, 1490, 34, 0xFFC9CFD2, r=16)
        for i in range(4):
            if n == 0 and i == 1: continue
            rect(c, x0+60+i*360, 400, 250, 160, 0xFF9CC3D2, r=14)
    op = (1-prog(t, dep-.75, .35)); x0 = 470
    if t > dep-.35:
        c.save(); c.clipRect(skia.Rect.MakeXYWH(720, 400, 250, 160)); fig(c, kid, lerp(740, 830, out(prog(t, dep-.35, .6))), 868, ps(1, torso=4, head=2, a1=(130, 158+20*math.sin(t*11)), a2=(20, 60)), g=False); c.restore()
    rect(c, x0, 372, 230, 438, 0xFFFFF0C8); 
    kidin = t > dep-1.5
    if kidin and t < dep-.38: fig(c, kid, x0+118, 806, Play((0, ps(1, torso=0)), (dep-1.2, ps(1, torso=0, head=4, a1=(20, 40)), .1, out), (dep+.3, lambda q: ps(1, torso=6, a1=(120, 160+16*math.sin(q*10)), a2=(20, 60)), .2, out)).at(t), g=False)
    for s in (0, 1): w_ = 115*(1-op); rect(c, x0+(0 if s == 0 else 230-w_), 372, w_, 438, 0xFFE4E0D6); rect(c, x0+(14 if s == 0 else 230-w_+14), 420, max(0, w_-28), 200, 0xFF9CC3D2, r=10, a=.55)
    c.restore(); rect(c, 0, 806, 1920, 30, 0xFF7E8489); rect(c, 0, 830, 1920, 300, 0xFFC9C2B6); rect(c, 0, 846, 1920, 16, 0xFFF3C93B)
    G = 930; px = 1090; kx = lin(t, (0, 760), (2.9, 760), (dep-2.2, 760), (dep-1.5, 640)); kid_ = kid
    giv = 1.5
    if not kidin:
        kp = Play((0, ps(1, torso=0, head=8, a1=(10, 20))), (giv+.25, ps(1, torso=6, a1=(78, 88), a2=(66, 80)), .2, inout), (giv+.8, ps(1, torso=4, head=20, a1=(48, 98), a2=(40, 94)), .2, inout), (giv+1.35, ps(1, torso=52, head=22, a1=(26, 40), a2=(18, 30)), .25, inout), (giv+2.1, ps(1, torso=2, a1=(48, 98), a2=(40, 94)), .2, inout), (dep-2.2, lambda q: wk(-kx/(250*kid.s), -1, .8, a1=(48, 98)), .1, out)).at(t); w = fig(c, kid_, kx, lerp(G, 830, prog(t, dep-2.0, .5)), kp); rect(c, kx-86, G-66, 90, 66, 0xFF8A5B3C, r=10) if t < dep-2.2 else rect(c, w['a2h'][0]-45, w['a2h'][1], 90, 62, 0xFF8A5B3C, r=10)
    else: w = None
    hand = dep+.9; pp = Play((0, ps(-1, torso=-2, a1=(26, 90), a2=(20, 84))), (giv, ps(-1, torso=10, head=-2, a1=(82, 88), a2=(70, 80)), .18, back), (giv+.75, ps(-1, torso=-2, head=-4, a1=(10, 14)), .25, inout), (hand, ps(-1, torso=0, head=-6, a1=(150, 168)), .8, inout), (d-1.0, ps(-1, torso=4, head=10, a1=(138, 160)), .8, inout)).at(t)
    if t > dep+1.2: pp = dict(pp, face=1) if 0 else pp
    turn = t > dep+1.0; pp = dict(pp, face=1) if turn else pp; w2 = fig(c, pa, px, G, pp)
    if ma: 
        mw = fig(c, ma, px+170, G, Play((0, ps(-1, torso=2, a1=(24, 70))), (giv+1.4, lambda q: ps(-1, torso=8, head=18, a1=(66, 150+5*math.sin(q*9)), a2=(14, 40)), .25, inout)).at(t)); 
        if t > giv+1.6: tear(c, mw['head'][0]-26, mw['head'][1]+24+36*((t*1.2) % 1), .8, 1-((t*1.2) % 1))
    if extra: extra(c, t, px, G, dep)
    if t > .3 and t < giv+.45: parcel(c, w2['a1h'][0]-14, w2['a1h'][1]-22, .9)
    elif w and t < dep-1.5: parcel(c, w['a1h'][0]+10, w['a1h'][1]-24, .9)
    petals(c, t+u*1.2, 50, 9, wind=70+min(260, 90*u))
def _push(c, t, d, fn):
    k = inout(prog(t, 0, d))
    with cam(c, lerp(960, 940, k), lerp(540, 610, k), lerp(1.04, 1.24, k)): fn()
def station1(c, t, d): _push(c, t, d, lambda: _station(c, t, d, father(age=48), mother, hero(18)))
def station2(c, t, d):
    def memory(c, t, px, G, dep):
        a = inout(prog(t, dep+1.6, .9))
        with fade(c, a*.42): fig(c, father(age=48), px-150, G, ps(1, torso=0, head=-6, a1=(150, 168)))
    _push(c, t, d, lambda: _station(c, t, d, hero(55), wife(age=53), Who(GIRL, 'd', 19, scale=.95), memory, (0xFFF7D9C0, 0xFFFFF4E8)))

def room1(c, t, d):
    k = inout(prog(t, 0, d))
    with cam(c, lerp(960, 960, k), lerp(540, 690, k), lerp(1.05, 1.5, k)): _room1(c, t, d)
def _room1(c, t, d):
    c.drawColor(0xFF39415E); rect(c, 0, GT, 1920, 300, 0xFF2C3149); window(c, 1180, 230, 420, 320, 0xFF141B38); r = random.Random(5)
    for i in range(14): w = 24+r.random()*20; h = r.uniform(60, 220); rect(c, 1180+i*30, 550-h, w, h, 0xFF222B50); [rect(c, 1186+i*30, 550-h+14+j*26, 7, 10, 0xFFF6D98A, a=.9) for j in range(int(h/30)) if r.random() < .5]
    frame_(c, 1180, 230, 420, 320); glow(c, 900, 260, 760, 0xFFFFE3A8, .35); poly(c, [(900, 0), (900, 150)], INK, stroke=5, close=False); poly(c, [(850, 200), (950, 200), (925, 150), (875, 150)], 0xFFF3E3BC); circ(c, 900, 204, 20, 0xFFFFF6D8)
    for x, y, s in ((420, FL, 1.), (420, FL-120, .8), (590, FL, .8)): rect(c, x-90*s, y-120*s, 180*s, 120*s, 0xFFC99A63, r=5); rect(c, x-14*s, y-120*s, 28*s, 120*s, 0xFFE2C08E)
    h = hero(18); eat = lambda q: ps(1, torso=8, head=14+3*math.sin(q*13), a1=(38, 150), a2=(28, 60), l1=(125, 47), l2=(118, 55)); p = Play((0, ps(1, torso=16, head=22, a1=(50, 60), a2=(40, 56), l1=(125, 47), l2=(118, 55))), (1.2, ps(1, torso=10, head=16, a1=(40, 110), a2=(34, 90), l1=(125, 47), l2=(118, 55)), .2, inout), (2.1, eat, .2, inout), (3.6, ps(1, torso=12, head=24, a1=(36, 116), a2=(28, 60), l1=(125, 47), l2=(118, 55)), .25, inout), (4.8, lambda q: ps(1, torso=20+1.5*math.sin(q*24), head=30, a1=(36, 126), a2=(50, 150), l1=(125, 47), l2=(118, 55)), .3, inout)).at(t); w = fig(c, h, 900, FL, p)
    if t < 1.2: parcel(c, 1010, FL-32)
    else: rect(c, 962, FL-10, 110, 8, 0xFF4C8C5C, r=4); onigiri(c, 1035, FL-38, .7) 
    if t > 1.25: onigiri(c, w['a1h'][0]+16, w['a1h'][1]-18, .8, 8, 0 if t < 2.4 else 1 if t < 3.1 else 2)
    if t > 3.8: [tear(c, w['head'][0]+34, w['head'][1]+16+70*(((t+q)*1.0) % 1), .9, 1-(((t+q)*1.0) % 1)**2) for q in (0, .5)]

def work(c, t, d):
    with cam(c, 960, 590, 1.12): _work(c, t, d)
def _work(c, t, d):
    """目覚まし → 電車 → おじぎ → 書類 → 寝る、がだんだん速くなる"""
    seq = []; tt = 0
    for r_, durs in enumerate(((.75, 1.15, .95, 1.15, .75), (.5, .8, .65, .75, .5), (.3, .45, .4, .45, .3))):
        for k, q in enumerate(durs): seq.append((tt, q, k, r_)); tt += q
    h = hero(24, acc=('tie',))
    if t < tt:
        a, q, k, r_ = [s for s in seq if s[0] <= t][-1]; u = (t-a); v = u/q
        if k == 0:
            c.drawColor(0xFFF6CF6B); s = math.sin(t*70)*7
            with at(c, 960+s, 640, 3.1, s*.6): clk(c)
            lines(c, 960, 440, 12, 330, 400, INK, 1+.05*s*.1, 0, 360, 14)
        elif k == 1:
            c.drawColor(0xFFBFD0D6); sway = math.sin(t*5)*22; rect(c, 0, 120, 1920, 14, 0xFF7F8F98); [rect(c, 80+i*300, 180, 230, 260, 0xFF9CC3D2, r=16) for i in range(7)]; [rect(c, (i*400-t*2400) % 2400-300, 200, 60, 220, WHITE, a=.35) for i in range(6)]; rect(c, 0, FL+60, 1920, 200, 0xFF8B979C)
            for i in range(26): f = Who(SHADE[i % 4], 'mfw'[i % 3], 30, scale=1.35+.1*(i % 3)); fig(c, f, i*84-80+sway*(1+.3*(i % 3)), FL+90+i % 2*16, ps(1 if i % 2 else -1, torso=sway*.15, a1=(165, 178) if i % 3 == 0 else (10, 20), a2=(-4, 0)))
            with at(c, 960+sway, FL+60, 1, 0, None): fig(c, h(scale=1.35), 0, 0, ps(1, torso=-6+sway*.2, head=-26, a1=(172, 178), a2=(-8, 0)))
            for i in range(5): f = Who(SHADE[(i+1) % 4], 'mf'[i % 2], 30, scale=1.4); fig(c, f, 640+i*160+sway*1.3, FL+200, ps(-1 if i % 2 else 1, torso=sway*.15))
        elif k == 2:
            c.drawColor(0xFFE9E3D6); rect(c, 0, GT, 1920, 300, 0xFFB8AFA0); [rect(c, 100+i*330, 200, 240, 200, 0xFFCFDDE0, r=6) for i in range(6)]; fig(c, Who(0xFF555E68, 'm', 50, scale=1.35, acc=('tie',)), 1260, FL, ps(-1, torso=10, head=6, a1=(84+8*math.sin(t*20), 96), a2=(-54, 30))); b_ = abs(math.sin(u*math.pi*(2.2-.2*r_)/q*1.)); fig(c, h(scale=1.25), 720, FL, ps(1, torso=16+62*b_, head=12, a1=(8, 6), a2=(2, 0), l1=(3, 0), l2=(-3, 0))); [text(c, '!', 1090+i*30, 420-i*26, 80, 0xFF555E68) for i in range(3)]
        elif k == 3:
            c.drawColor(0xFFD7DDE2 if r_ < 2 else 0xFF6B7488); rect(c, 0, GT, 1920, 300, 0xFFAEB7BF); desk(c, 1010, FL); n = int(3+v*(7+5*r_)); [rect(c, 1130+(i*37 % 13), FL-262-i*24, 190, 20, WHITE if i % 2 else 0xFFEDE8DC, r=3) for i in range(n)]; ty = math.sin(t*46); w = fig(c, h, 800, FL, ps(1, torso=16, head=8, a1=(50+6*ty, 96), a2=(46-6*ty, 90), **SITC)); chair(c, 800, FL); [tear(c, w['head'][0]-46-20*((t*2+i*.5) % 1), w['head'][1]-20-30*((t*2+i*.5) % 1), .7) for i in range(2)]
        else:
            c.drawColor(0xFF39415E); rect(c, 0, GT, 1920, 300, 0xFF2C3149); bed(c, 960, FL, 640); k_ = min(1, v*3); rect(c, 662, FL-128, 120, 44, WHITE, r=18); fig(c, h, 1010, FL-78-(1-k_)*260, ps(-1, rot=-90*k_, torso=0, head=0, a1=(20, 10), a2=(-30, -20), l1=(4, 4), l2=(-8, -6)) if 0 else ps(-1, rot=-88*k_, a1=(140, 160), a2=(-20, -10)), g=False); [text(c, 'z', 620-i*40, 560-i*60, 60+i*14, WHITE, min(1, v*2)) for i in range(3)] if v > .4 else None
        return
    # 夜の会社にひとり。母からの電話に出られない
    u = t-tt; c.drawColor(0xFF2B3350); rect(c, 0, GT, 1920, 300, 0xFF20263E); [rect(c, 120+i*300, 170, 220, 330, 0xFF18203E, r=4) for i in range(6)]; r = random.Random(9); [rect(c, 130+i*300+r.uniform(0, 180), r.uniform(200, 460), 14, 18, 0xFFF6D98A, a=.8) for i in range(6) for _ in range(5)]
    glow(c, 1010, 560, 460, 0xFFBFE0F0, .4); desk(c, 1010, FL, True); [rect(c, 1130+(i*37 % 13), FL-262-i*24, 190, 20, 0xFFB9BECB, r=3) for i in range(9)]; chair(c, 800, FL)
    w = fig(c, h, 800, FL, Play((0, lambda q: ps(1, torso=18, head=10, a1=(50+5*math.sin(q*30), 96), a2=(46-5*math.sin(q*30), 90), **SITC)), (.8, ps(1, torso=14, head=30, a1=(50, 96), a2=(46, 90), **SITC), .2, inout), (1.7, ps(1, torso=30, head=40, a1=(60, 140), a2=(54, 136), **SITC), .35, inout)).at(u)); b_ = math.sin(t*80)*5*(int(u*1.7) % 2 == 0)
    with at(c, 940+b_, FL-250, 1, -8): rect(c, -30, -8, 74, 14, INK, r=5)
    if u > .4: k = back(prog(u, .4, .2)); 
    if u > .4:
        with at(c, 930, FL-430, k): rect(c, -120, -76, 240, 120, WHITE, r=26); poly(c, [(-10, 40), (30, 40), (14, 74)], WHITE); text(c, '母', -52, 12, 66, MOM); circ(c, 48, -16, 28, 0xFF4FB06A); text(c, '♪', 48, 0, 40, WHITE)
def clk(c):
    sv = nk.D, nk.band; nk.D, nk.band = INK, lambda *a: None; nk.clock(c, 0); nk.D, nk.band = sv
def desk(c, x, y, night=False):
    shadow(c, x-90, x+330, y-2)
    rect(c, x-90, y-240, 420, 22, 0xFF8A6A4A, r=5); rect(c, x+240, y-220, 70, 220, 0xFF77593C, r=4); rect(c, x-70, y-220, 18, 220, 0xFF77593C); rect(c, x-60, y-384, 170, 118, INK, r=8); rect(c, x-50, y-374, 150, 98, 0xFFDDF1FA if night else 0xFF9CC3D2, r=4); rect(c, x+14, y-268, 24, 30, INK)
def chair(c, x, y): shadow(c, x-80, x+60, y-2); rect(c, x-70, y-106, 110, 18, 0xFF4A5560, r=8); rect(c, x-84, y-264, 18, 170, 0xFF4A5560, r=8); rect(c, x-20, y-90, 14, 66, 0xFF4A5560); rect(c, x-70, y-26, 116, 12, 0xFF4A5560, r=6)

def reunion(c, t, d):
    k_ = inout(prog(t, 4.4, 2.)); grad(c, 0, FL, mixc(0xFF56657A, 0xFFF0B78E, k_), mixc(0xFF8797A6, 0xFFFFE6C4, k_)); [rect(c, i*210-60, 180+i*53 % 220, 170, 760, mixc(0xFF62717F, 0xFFD9A587, k_)) for i in range(10)]
    r = random.Random(4); [rect(c, i*210-40+j % 3*50, 230+i*53 % 220+j//3*70, 26, 34, 0xFFF6D98A, a=.6) for i in range(10) for j in range(12) if r.random() < .35]; rect(c, 0, GT, 1920, 300, mixc(0xFF55616D, 0xFFB08F7D, k_)); [rect(c, i*190, FL+60, 110, 90, WHITE, a=.35) for i in range(11)]
    for i in range(9):                                 # 行きかう人
        s = 1 if i % 2 else -1; xx = (i*260+s*t*170) % 2400-240; f = Who(mixc(SHADE[i % 4], 0xFF56657A, .4), 'mf'[i % 2], 30, scale=.92); w = fig(c, f, xx, FL-8, wk(xx/(250*f.s)*s, s, .9, a1=(56, 142))); 
        with at(c, w['a1h'][0], w['a1h'][1], .8): q = skia.Path(); poly(c, [(0, 20), (0, -190)], INK, stroke=6, close=False); q.moveTo(-150, -110); q.cubicTo(-120, -240, 120, -240, 150, -110); q.close(); c.drawPath(q, P(mixc(SHADE[(i+1) % 4], INK, .2)))
    z = lerp(1, 1.3, inout(prog(t, 2.2, 2))); h = hero(26, acc=('tie',)); hx = 900; meet_ = 2.6; wx = lin(t, (0, 2100), (.6, 1900), (meet_, 1090)); 
    c.save(); c.translate(960, 640); c.scale(z, z); c.translate(-960, -640)
    hp = Play((0, lambda q: ps(1, torso=16, head=28, a1=(4, 6), a2=(-2, 0))), (meet_+.15, ps(1, torso=8, head=0, a1=(4, 6)), .3, inout), (meet_+.7, ps(1, torso=-2, head=-4, a1=(10, 20)), .2, inout), (4.6, ps(1, torso=-8, head=-6, a1=(94, 104)), .18, back), (6.2, ps(1, torso=0, a1=(16, 60), a2=(-6, 0)), .3, inout)).at(t); fig(c, h, hx, FL+40, hp); 
    wf = wife(age=26); wp = Play((0, lambda q: wk(-wx/(250*wf.s), -1, 1, a1=(56, 142))), (meet_-.02, ps(-1, torso=6, a1=(78, 122)), .25, inout), (5.0, ps(-1, torso=-2, head=-8, a1=(70, 128), a2=(40, 150)), .2, inout), (6.2, ps(-1, torso=2, head=6, a1=(70, 128)), .3, inout)).at(t); w = fig(c, wf, wx, FL+40, wp); umbrella(c, w['a1h'][0]-4, w['a1h'][1]-4, lerp(-3, -13, prog(t, meet_-.1, .3)), 1.08)
    if 3.5 < t < 5.2: q = back(prog(t, 3.5, .2))*(1-prog(t, 4.9, .3)); ux, uy = w['a1h'][0]-52, w['a1h'][1]-214; lines(c, ux, uy, 10, 44, 74+6*math.sin(t*12), 0xFFFFE27A, q, 0, 360, 8)
    mark(c, '!', hx-10, FL-430, t, 4.6, HERO, .7, 110); mark(c, '!', wx+30, FL-430, t, 5.0, 0xFFB57A0A, .7, 110); 
    if t > 6.3: q = back(prog(t, 6.3, .2), 3)*(1+.07*math.sin(t*8)); heart(c, 1000, FL-520, 1.5*q, HERO, 1, -6)
    c.restore(); rain(c, t, .8*(1-prog(t, 5.2, 1.6)))
    if t > 6: petals(c, t, 26, 12, prog(t, 6, 1))

def park(c, t, g=.62):
    grad(c, 0, FL, 0xFF3B4C86, 0xFFF3A987); [circ(c, 100+i*137 % 1800, 60+i*91 % 330, 2.4, WHITE, .8) for i in range(26)]; circ(c, 420, 250, 60, 0xFFFFF4D2); glow(c, 420, 250, 260, 0xFFFFF4D2, .4); [rect(c, i*120, 700-i*61 % 120, 90, 220, 0xFF5B5688) for i in range(17)]
    rect(c, 0, GT, 1920, 300, 0xFF4E6A55); rect(c, 0, GT, 1920, 10, 0xFF3F5947); tree(c, 1500, FL+8, g, 'spring', t); rect(c, 520, FL-480, 14, 480, INK); circ(c, 527, FL-490, 34, 0xFFFFF0BE); glow(c, 527, FL-490, 340, 0xFFFFE9A8, .55)
def ring(c, x, y, s=1., rot=0):
    with at(c, x, y, s, rot): circ(c, 0, 0, 20, 0xFFF3C648, 1, 8); poly(c, [(-13, -26), (13, -26), (18, -36), (0, -52), (-18, -36)], WHITE); poly(c, [(-13, -26), (13, -26), (18, -36), (0, -52), (-18, -36)], 0xFF9FC4D6, stroke=4)
def propose(c, t, d):
    h, w_ = hero(28), wife(age=28); hx = lin(t, (0, 860), (2.0, 860), (2.35, 900), (3.2, 1010), (3.6, 1010)); wx = lin(t, (0, 1080), (2.2, 1080), (3.2, 1150)); drop = 1.75; z = 1.32
    with cam(c, 1040, 640, z):
        park(c, t)
        rx = lin(t, (drop, 985), (2.3, 1040), (3.3, 1096)); ry = FL-26-90*max(0, 1-((t-drop-.12)/.3)**2)*(t < drop+.42) if t > drop else 0
        hp = Play((0, ps(1, torso=0, a1=(-20, 40), a2=(-30, 30))), (.55, ps(1, torso=6, head=-6, a1=(50, 60), a2=(40, 50), **KNEEL), .22, inout), (1.0, ps(1, torso=4, head=-10, a1=(92, 92), a2=(76, 88), **KNEEL), .16, back), (drop+.1, ps(1, torso=18, head=12, a1=(110, 150), a2=(100, 150), **KNEEL), .12, out), (2.3, lambda q: ps(1, torso=74, head=-30, a1=(40+20*math.sin(q*16), 40), a2=(40-20*math.sin(q*16), 40), l1=(20+20*math.sin(q*16), -70), l2=(-20*math.sin(q*16), -90)), .15, out), (3.3, ps(1, torso=40, head=-24, a1=(66, 74), a2=(50, 60), l1=(70, -60), l2=(10, -88)), .12, out), (4.6, ps(1, torso=4, head=-10, a1=(80, 90), a2=(70, 86), **KNEEL), .25, inout), (5.7, ps(1, torso=8, a1=(100, 118), a2=(92, 110)), .25, out)).at(t); w = fig(c, h, hx if t < 5.7 else 1010, FL, hp)
        wp = Play((0, ps(-1, torso=0, a1=(20, 60))), (1.05, ps(-1, torso=-4, a1=(50, 150), a2=(40, 146)), .16, back), (2.3, ps(-1, torso=30, head=14, a1=(60, 50), a2=(50, 40), l1=(50, -20), l2=(20, -40)), .25, inout), (3.3, ps(-1, torso=54, head=10, a1=(48, 30), a2=(30, 20), l1=(74, -40), l2=(20, -70)), .14, out), (3.75, ps(-1, torso=4, head=8, a1=(60, 120), a2=(30, 60)), .25, inout), (4.6, ps(-1, torso=-4, head=-4, a1=(120, 160), a2=(30, 60)), .18, back), (5.7, ps(-1, torso=6, a1=(90, 116), a2=(84, 110)), .25, out)).at(t); ww = fig(c, w_, wx if t < 5.7 else 1096, FL, wp)
        if 1.0 < t < drop+.4 or .55 < t <= 1.0: bx, by = w['a1h']; rect(c, bx-8, by-22, 46, 26, 0xFF7A2B3A, r=6); poly(c, [(bx-8, by-20), (bx-16, by-50), (bx+28, by-54), (bx+38, by-20)], 0xFF93394A) if t > 1.0 else None
        if 1.02 < t < drop: ring(c, w['a1h'][0]+16, w['a1h'][1]-34, .62)
        elif drop <= t < 3.7: ring(c, rx, ry, .7, (rx-985)*4)
        if t > 3.75: ring(c, ww['a1h'][0], ww['a1h'][1]-18, .55); 
        mark(c, '!?', 930, 430, t, drop+.05, WHITE, .7, 80); lines(c, 1090, FL-30, 8, 50, 80, WHITE, 1, -170, -10, 7, 1-prog(t, 3.35, .3)) if 3.32 < t < 3.65 else None
        if 4.6 < t < 5.7: lines(c, ww['a1h'][0], ww['a1h'][1]-30, 10, 50, 78+6*math.sin(t*14), 0xFFFFE27A, back(prog(t, 4.6, .15)), 0, 360, 7)
        for i in range(8):
            v = (t-5.7-i*.2)/1.3
            if 0 < v < 1: heart(c, 1050+(i % 4-1.5)*70, 470-150*v, .9, HERO if i % 2 else 0xFFFFD0D8, math.sin(math.pi*v))
    petals(c, t, 44, 13)
def wedding(c, t, d):
    grad(c, 0, FL, 0xFFBFE3F2, 0xFFFFF9EE); [cloud_(c, x+t*8, y, s) for x, y, s in ((260, 200, 1.2), (1650, 160, 1.1))]
    rect(c, 700, 380, 520, 520, 0xFFFFFDF7); poly(c, [(660, 390), (960, 180), (1260, 390)], 0xFF7C93A8); rect(c, 900, 60, 120, 160, 0xFFFFFDF7); poly(c, [(885, 66), (960, -40), (1035, 66)], 0xFF7C93A8); an = 26*math.sin(t*5.2)
    with at(c, 960, 96, 1, an): q = skia.Path(); q.moveTo(-14, 0); q.quadTo(-20, 50, -40, 72); q.lineTo(40, 72); q.quadTo(20, 50, 14, 0); q.close(); c.drawPath(q, P(0xFFF0B93A)); circ(c, 0, 76, 10, 0xFFC98F1E)
    q = skia.Path(); q.moveTo(870, FL); q.lineTo(870, 620); q.quadTo(960, 500, 1050, 620); q.lineTo(1050, FL); q.close(); c.drawPath(q, P(0xFF8A5B3C)); c.drawPath(q, P(0xFFFFE9B8)); rect(c, 0, GT, 1920, 300, 0xFFB9D68F); poly(c, [(876, GT), (1044, GT), (1250, 1090), (670, 1090)], 0xFFE0574A)
    cl = lambda i: math.sin(t*17+i)
    for i in range(6):
        for s in (-1, 1): f = Who(SHADE[i % 4], 'mfd'[i % 3], 30, scale=.9); fig(c, f, 960+s*(260+i*105), FL+20+i*14, ps(-s, torso=0, a1=(70+16*cl(i), 116), a2=(70-16*cl(i), 116)) if i % 2 else ps(-s, a1=(130+20*cl(i), 160), a2=(-8, 0)))
    y = lerp(FL, FL+90, inout(prog(t, .2, 3.4))); s = lerp(.86, 1.16, inout(prog(t, .2, 3.4))); mv = t < 3.6
    h, w_ = hero(29, scale=s), wife(age=29, scale=.95*s); p0 = wk(t*1.1, 1, .5) if mv else ps(1); fig(c, h, 960-62*s, y, dict(p0, **{k: v for k, v in ps(1, torso=4, a1=(24, 80)).items() if k in ('a1u', 'a1l')}) if t < 4.2 else ps(1, torso=-2, a1=(24, 80), a2=(-150, -168+12*math.sin(t*10))))
    pw_ = wk(t*1.1+.5, -1, .5) if mv else ps(-1); W2 = fig(c, w_, 960+62*s, y, dict(pw_, **{k: v for k, v in ps(-1, a1=(24, 80), a2=(-20, -10)).items() if k in ('a1u', 'a1l')}) if t < 4.2 else ps(-1, torso=-2, a1=(24, 80), a2=(-150, -168+12*math.sin(t*10)))); hh = W2['head']; q = skia.Path(); q.moveTo(hh[0]-6, hh[1]-W2['r']*1.1); q.quadTo(hh[0]+100*s, hh[1]+10, hh[0]+96*s, hh[1]+230*s); q.lineTo(hh[0]+30*s, hh[1]+200*s); q.close(); c.drawPath(q, P(WHITE, .82)); circ(c, W2['a1h'][0]-10, W2['a1h'][1]-10, 24*s, PINK2); circ(c, W2['a1h'][0]+10, W2['a1h'][1]-18, 20*s, WHITE)
    gx, gy = 330, FL+110; gw = fig(c, father(age=59, scale=1.12, old=.3), gx, gy, ps(1, torso=6, head=12+3*math.sin(t*13), a1=(70+18*cl(9), 112), a2=(66-18*cl(9), 112))); fig(c, mother(age=57, scale=1.06, old=.2), gx-150, gy, ps(1, torso=4, head=10, a1=(60, 150), a2=(20, 60)))
    if t > .8:
        for i in range(8): v = ((t*1.5+i*.125) % 1); s_ = 1 if i % 2 else -1; tear(c, gw['head'][0]+s_*(20+90*v), gw['head'][1]-4-150*v*(1-v)*1.6+60*v, .9, 1-v*.5)
    petals(c, t, 90, 14, sp=170, wind=30, size=1.2); r = random.Random(3); [rect(c, r.uniform(0, 1920), (r.uniform(0, 1100)+t*230*r.uniform(.7, 1.3)) % 1140-30, 10, 18, (0xFFF3B63A, 0xFF5FA8D3, 0xFFE86A5A)[i % 3], r=3, a=.9) for i in range(36)]

def corridor2(c, t, d):
    with cam(c, 960, 620, 1.16): _corridor(c, t, d, True)
def grip2(c, t, d): grip(c, t, HERO, GIRL, 0xFFFFE9DC, prog(t, .8, .45), .62)
def steps2(c, t, d):
    tt = t+2.7; _steps(c, tt, d+2.7, Who(GIRL, 'd', 1.3), hero(33), wife, lambda: living(c, 0xFFBFE3F2, 0xFFEFF3EC, .3, 'spring', t, True))
def school2(c, t, d):
    with cam(c, 900, 640, 1.2): _school(c, t+.9, d, hero(37), Who(GIRL, 'd', 6, acc=('bag', 'yellow')), (), True)

def hospital(c, t, d):
    """電話 → 走る → 父の病室"""
    if t < 2.0:
        c.drawColor(0xFFD7DDE2); rect(c, 0, GT, 1920, 300, 0xFFAEB7BF); [rect(c, 100+i*330, 200, 240, 200, 0xFFCFDDE0, r=6) for i in range(6)]; desk(c, 1010, FL); chair(c, 800, FL); h = hero(48, acc=('tie',))
        w = fig(c, h, 800, FL, Play((0, ps(1, torso=8, a1=(30, 150), a2=(40, 90), **SITC)), (.75, ps(1, torso=4, head=2, a1=(30, 150), a2=(10, 20)), .16, out), (1.3, ps(1, torso=12, head=16, a1=(16, 30), a2=(-4, 4)), .3, inout)).at(t)); 
        if t < 1.3: rect(c, w['head'][0]-12, w['head'][1]-28, 14, 54, INK, r=5)
        if t > .75: c.drawColor((int(110*prog(t, .75, .8)) << 24) | 0x1B2238)
        return
    if t < 3.6:
        u = t-2.0; c.drawColor(0xFF1F2742); [rect(c, (i*320-u*1900) % 2560-320, 240-i*47 % 120, 230, 700, 0xFF2B3557) for i in range(8)]; [rect(c, (i*320-u*1900) % 2560-240+j*60, 330+(i*j*31) % 200, 24, 34, 0xFFF6D98A, a=.7) for i in range(8) for j in range(3)]; rect(c, 0, GT, 1920, 300, 0xFF161C31); [rect(c, (i*260-u*2600) % 2340-200, FL+90, 130, 14, 0xFF46507A, r=5) for i in range(9)]
        h = hero(48, acc=('tie',), scale=1.25); fig(c, h, 960+40*math.sin(u*2), FL, rn(u*2.6, 1)); [rect(c, (i*331-u*3300) % 2200-200, 260+i*67 % 560, 260, 6, WHITE, r=3, a=.3) for i in range(9)]; rain(c, t, .5, 90, 3, -420); return
    u = t-3.6; dm = prog(u, 5.6, 1.2); z = lerp(1.05, 1.35, inout(prog(u, 0, 6))); c.save(); c.translate(W/2, H/2); c.scale(z, z); c.translate(-lerp(1000, 1080, prog(u, 0, 4)), -lerp(560, 640, inout(prog(u, 0, 6)))); grad(c, -200, FL, mixc(0xFFDCE5E8, 0xFF9FAFC0, dm), mixc(0xFFF2F4F0, 0xFFC2CAD2, dm)); rect(c, 0, GT, 1920, 300, 0xFFAAB6BC); window(c, 420, 220, 380, 330, mixc(0xFFF6C99A, 0xFF8E93B4, dm)); frame_(c, 420, 220, 380, 330)
    if True:
        bed(c, 1190, FL, 520); F = father(age=78, old=.0); col = mixc(DAD, 0xFFB9B4AC, .3); rect(c, 940, FL-140, 130, 56, WHITE, r=22); fig(c, F(col=col), 1230, FL-84, ps(1, rot=84, a1=(-50, -60), a2=(20, 10), l1=(4, 4), l2=(-4, -4)) if 0 else ps(1, rot=80, torso=0, head=8, a1=(20, 14), a2=(-10, -6), l1=(6, 4), l2=(-2, 0)), g=False)
        rect(c, 1100, FL-156, 340, 74, 0xFFDCE6EF, r=26); m = mother(age=76, old=.8); fig(c, m, 1560, FL, ps(-1, torso=12, head=20, a1=(40, 100), a2=(34, 96), **SITC)); rect(c, 1510, FL-100, 110, 14, 0xFF6F8F8A, r=5); [rect(c, x, FL-88, 10, 88, 0xFF58736F) for x in (1522, 1596)]
        x = lin(u, (0, 300), (1.2, 850)); h = hero(48, acc=('tie',)); hp = Play((0, lambda q: rn(x/(520*h.s), 1, torso=10)), (1.2, ps(1, torso=10, a1=(20, 30), a2=(10, 20)), .15, out), (1.8, ps(1, torso=26, head=10, a1=(66, 60), a2=(50, 50), **KNEEL), .35, inout), (5.4, lambda q: ps(1, torso=34+1.6*math.sin(q*26), head=34, a1=(62, 58), a2=(50, 50), **KNEEL), .5, inout)).at(u); w = fig(c, h, x+60, FL, hp)
    c.restore()
    if 2.7 < u < 5.4:                                 # にぎり返す手
        a = min(inout(prog(u, 2.7, .4)), 1-prog(u, 5.0, .4))
        with fade(c, a): grip(c, t, HERO, col, 0xFFEFE6DA, 1-prog(u, 4.25, .7)*.98+0*u if u > 4.25 else 1, 1.0, 0, 0)

def funeral(c, t, d):
    grad(c, 0, FL, 0xFF6F7C8C, 0xFFA9B3BB); house(c, 330, GT+14); rect(c, 0, GT, 1920, 300, 0xFF66755F); rect(c, 0, GT, 1920, 10, 0xFF56644F); tree(c, 1180, FL+6, .8, 'autumn', t, (0xFF8C5A3C, 0xFFA66E45, 0xFFBD8655)); K = 0xFF2A2D35
    out_ = prog(t, 1.6, 2.6)
    for i in range(6):
        f = Who(mixc(K, SHADE[i % 4], .16), 'mf'[i % 2], 40+i*3); xx = lerp(560+i*92-(0 if i < 3 else -520), -200-i*60 if i < 3 else 2100+i*60, inout(clamp((t-1.8-i*.15)/3.0))); mv = 1.8+i*.15 < t < 4.8+i*.15
        if t < 5.2: fig(c, f, xx, FL+(14 if i % 2 else 0), wk(xx/(250*f.s)*(-1 if i < 3 else 1), -1 if i < 3 else 1, .8, head=16) if mv else ps(1 if i < 3 else -1, torso=10, head=26, a1=(24, 90), a2=(20, 86)))
    h = hero(48); z = lerp(1, 1.28, inout(prog(t, 3, 3)))
    with at(c, 960*(1-z)+(-60)*(z-1)*2, 700*(1-z), z):
        w = fig(c, h, 1000, FL+30, Play((0, ps(1, torso=8, head=20, a1=(40, 96), a2=(34, 92))), (4.6, lambda q: ps(1, torso=20+1.4*math.sin(q*22), head=30, a1=(44, 98), a2=(38, 94)), .5, inout), (7.6, ps(1, torso=8, head=8, a1=(40, 96), a2=(34, 92)), .5, inout)).at(t))
        x, y = w['a1h'][0]+20, w['a1h'][1]-44; rect(c, x-46, y-56, 92, 112, INK, r=5); rect(c, x-38, y-48, 76, 96, 0xFFEDE6DA); circ(c, x, y-12, 20, DAD); c.drawArc(skia.Rect.MakeLTRB(x-34, y+12, x+34, y+84), 180, 180, True, P(DAD))
        if t > 4.8: [tear(c, w['head'][0]+30, w['head'][1]+16+80*(((t+q)*1.1) % 1), .9, 1-(((t+q)*1.1) % 1)**2) for q in (0, .5)]
        g = Who(GIRL, 'd', 15); gx = lin(t, (0, 200), (5.2, 200), (6.9, 905)); 
        if t > 5.2: gw = fig(c, g, gx, FL+30, Play((0, lambda q: wk(gx/(250*g.s), 1, .9, a1=(56, 142))), (6.9, ps(1, torso=6, head=-4, a1=(96, 134), a2=(20, 40)), .3, inout), (8.0, ps(1, torso=16, head=8, a1=(92, 134), a2=(60, 60)), .5, inout)).at(t)); umbrella(c, gw['a1h'][0]+4, gw['a1h'][1]-4, lerp(0, 9, prog(t, 6.9, .4)), 1.05)
    rain(c, t, .75, 130, 6)

def retire(c, t, d):
    with cam(c, 980, 620, 1.2): _retire(c, t, d)
def _retire(c, t, d):
    c.drawColor(0xFFF1E9DA); rect(c, 0, GT, 1920, 300, 0xFFB8AFA0); window(c, 260, 190, 1400, 340, 0xFFF9C68E); circ(c, 1200, 470, 80, 0xFFFFF0B8); [rect(c, 260+i*93, 530-(i*71 % 150)-40, 80, (i*71 % 150)+40, 0xFFD99470) for i in range(15)]; [rect(c, 260+i*350-4, 190, 8, 340, 0xFFD9CDBB) for i in range(5)]
    cl = lambda i: math.sin(t*17+i*1.7); [fig(c, Who(SHADE[i % 4], 'mfw'[i % 3], 35, acc=('tie',) if i % 3 == 0 else ()), 250+i*150 if i < 4 else 760+i*150, FL, ps(1 if i < 4 else -1, torso=2, a1=(66+16*cl(i), 114), a2=(66-16*cl(i), 114))) for i in range(9)]
    h = hero(65, old=.3, acc=('tie',)); x = 1010; w = fig(c, h, x, FL+50, Play((0, ps(1, torso=2, a1=(50, 110), a2=(40, 100))), (1.3, ps(1, torso=56, head=20, a1=(56, 100), a2=(46, 90)), .5, inout), (3.0, ps(1, torso=0, a1=(50, 110), a2=(40, 100)), .45, inout), (3.8, lambda q: ps(1, torso=-2, head=-4, a1=(50, 110), a2=(-150, -166+12*math.sin(q*9))), .25, inout)).at(t)); bx, by = w['a1h'][0]+10, w['a1h'][1]-20
    poly(c, [(bx-40, by-30), (bx+44, by-36), (bx+6, by+66)], 0xFFF3E8D8); [circ(c, bx+dx, by-44+dy, 19, q) for dx, dy, q in ((-34, 6, PINK2), (0, -12, 0xFFF3B63A), (34, 2, 0xFFE86A5A), (-16, 14, WHITE), (18, 16, PINK))]
    r = random.Random(3); [rect(c, r.uniform(200, 1800), (r.uniform(-400, 700)+t*190*r.uniform(.7, 1.3)), 12, 20, (0xFFF3B63A, 0xFF5FA8D3, 0xFFE86A5A)[i % 3], r=3, a=.9) for i in range(34)]

def grandkid(c, t, d):
    with cam(c, 980, 640, 1.22): _grandkid(c, t, d)
def _grandkid(c, t, d):
    garden(c, 0xFFBFE3F2, 0xFFFDF6EA, hx=340); tree(c, 1420, FL+6, .95, 'spring', t); h = hero(70, old=.6); g = Who(KID, 'm', 4); w_ = wife(age=69, old=.55)
    run = 1.7; gx = lin(t, (0, 1980), (run, 1010)); horse = 3.0
    fig(c, Who(GIRL, 'd', 38), lin(t, (0, 2150), (2.2, 1500)), FL, wk(-lin(t, (0, 2150), (2.2, 1500))/170, -1, .8) if t < 2.2 else ps(-1, torso=2, a1=(50, 150), a2=(20, 60)))
    wx = 640; fig(c, w_, wx, FL-0, ps(1, torso=0, head=4+3*math.sin(t*6), a1=(60, 150), a2=(20, 70)))
    if t < horse:
        w = fig(c, h, 900, FL, Play((0, ps(1, torso=0, a1=(10, 20))), (.5, ps(1, torso=6, a1=(82, 86), a2=(70, 80), **KNEEL), .3, inout), (run, ps(1, torso=-14, head=-12, a1=(70, 110), a2=(60, 100), **KNEEL), .12, out), (2.5, ps(1, torso=0, a1=(70, 110), a2=(60, 100), **KNEEL), .2, inout)).at(t)); u = prog(t, run-.25, .25); fig(c, g, gx if t < run else 985, FL-(150*math.sin(math.pi*u*.5) if t > run-.25 else 0)-(-40 if t > run else 0), rn(-gx/(520*g.s), -1) if t < run-.2 else ps(-1, torso=10, a1=(110, 120), a2=(100, 110), l1=(60, 0), l2=(40, -10)), g=FL if t < run-.2 else False)
        if run < t < run+.4: lines(c, 960, FL-260, 10, 110, 160, HERO, 1, 0, 360, 9, 1-prog(t, run+.1, .3))
    else:
        u = t-horse; b_ = math.sin(u*9); x = 760+u*88 if u < 3.6 else 760+3.6*88; w = fig(c, h(old=.3), x, FL, ps(1, torso=76, head=-40, a1=(6+16*b_, 4), a2=(6-16*b_, 2), l1=(4-14*b_, -84), l2=(4+14*b_, -86))); hx_, hy_ = lerp(w['hip'][0], w['sh'][0], .45), lerp(w['hip'][1], w['sh'][1], .45)-26; fig(c, g, hx_, hy_+78*g.s*.9-abs(b_)*12, ps(1, torso=2, head=-6, a1=(140+20*b_, 160), a2=(40, 60), l1=(60, 10), l2=(40, -10)), g=False)
        if u > 3.7: tear(c, w['head'][0]+30, w['head'][1]-40, 1.1); mark(c, 'こしが…', w['head'][0]+20, w['head'][1]-110, t, horse+3.7, INK, 1.3, 46)
        for i in range(6):
            v = (u-.2-i*.5)/1.
            if 0 < v < 1: spark4(c, x+40+(i % 3-1)*90, FL-380-90*v, 24, 0xFFF3B63A, math.sin(math.pi*v))
    petals(c, t, 40, 17)

def bench(c, t, d):
    """ベンチの上で季節がめぐる。冬、となりが空く"""
    k = inout(prog(t, 0, d-2))
    with cam(c, lerp(1000, 930, k), lerp(540, 660, k), lerp(1.02, 1.42, k)): _bench(c, t, d)
def _bench(c, t, d):
    ss = ('spring', 'summer', 'autumn', 'winter'); L_ = (2.9, 2.7, 3.6, 5.8); i = 0; a = 0
    while i < 3 and t >= a+L_[i]: a += L_[i]; i += 1
    u = t-a; pal = ((0xFFCBE7F2, 0xFFFFF3F0, 0xFFA8CC7E), (0xFF8FD0EE, 0xFFEAF7F2, 0xFF86BF62), (0xFFF1C08E, 0xFFFFF0D8, 0xFFC4A45C), (0xFFA9B7C6, 0xFFE4EAEF, 0xFFEFF3F6))
    k = 0 if i == 0 else inout(prog(u, 0, .7)); p0, p1 = pal[max(0, i-1)], pal[i]; q = [mixc(x, y, k if i else 1) for x, y in zip(p0, p1)]
    grad(c, 0, FL, q[0], q[1]); c.drawOval(skia.Rect.MakeLTRB(-300, 700, 1200, 1300), P(mixc(q[2], q[1], .5))); c.drawOval(skia.Rect.MakeLTRB(900, 720, 2300, 1300), P(mixc(q[2], q[1], .4))); rect(c, 0, GT, 1920, 300, q[2]); tx = 1180
    if i and k < 1:
        tree(c, tx, FL+6, 1.12, ss[i-1], t)
        with fade(c, k): tree(c, tx, FL+6, 1.12, ss[i], t)
    else: tree(c, tx, FL+6, 1.12, ss[i], t)
    B = FL+40; shadow(c, 690, 1100, B-2); [rect(c, x, B-84, 16, 84, 0xFF6E543A) for x in (720, 1050)]; rect(c, 690, B-98, 410, 22, 0xFF9A7650, r=6); rect(c, 690, B-220, 410, 18, 0xFF9A7650, r=6); rect(c, 690, B-186, 410, 18, 0xFF9A7650, r=6); [rect(c, x, B-220, 12, 110, 0xFF6E543A) for x in (722, 1052)]
    lean = 0 if i < 2 else inout(prog(u, 1.0, 1.2)) if i == 2 else 1; gone = 0 if i < 2 else inout(prog(u, 2.35, 1.2)) if i == 2 else 1
    h = hero(78, old=.75); hx = 780; hd = Play((0, ps(1, torso=2, head=0, a1=(40, 70), a2=(30, 60), **SITC)), (.8, ps(1, torso=0, head=-10+3*math.sin(t*2), a1=(40, 70), a2=(30, 60), **SITC), .3, inout)).at(t)
    if i == 3: hd = Play((0, ps(1, torso=6, head=8, a1=(40, 70), a2=(30, 60), **SITC)), (1.8, ps(1, torso=6, head=20, a1=(62, 78), a2=(30, 60), **SITC), .6, inout), (4.3, ps(1, torso=6, head=16, a1=(64, 72), a2=(30, 60), **SITC), .3, inout)).at(u)
    if gone < 1:
        w_ = wife(age=76, old=.7, kind='W'); 
        with fade(c, 1-gone, 0): fig(c, w_, 1020-26*lean, B, ps(-1, torso=2+14*lean, head=4+16*lean, a1=(44, 66), a2=(30, 56), **SITC)); 
    fig(c, h, hx, B, hd)
    if i == 1: [c.drawArc(skia.Rect.MakeLTRB(0, 0, 1, 1), 0, 1, False, P(WHITE))]; circ(c, 420, 170, 74, 0xFFFFF3B8, k)
    if i == 0: petals(c, t, 60, 20)
    if i == 2: petals(c, t*1.2, 60, 21, k, 0xFFE58D3C, wind=120, sp=120, size=1.3)
    if i == 2 and gone > 0: [circ(c, 1000+math.sin(j*2.4+t*2)*60, B-150-260*((gone*1.1+j*.07) % 1), 5+j % 3*2, 0xFFFFF0C0, (1-gone)*1.) for j in range(14)]
    if i == 3:
        snow(c, t, k)
        with fade(c, k): umbrella(c, 1084, B-140, 0, .82, 0)
        rect(c, 690, B-226, 410, 10, WHITE, r=5, a=prog(u, .5, 2)); ck = prog(u, 3.6, .3)
        if u > 3.3: y_ = B-98-120*math.sin(math.pi*ck)*(ck < 1); x_ = lerp(1240, 985, ck); cat(c, x_, lerp(B, B-98, ck)-(90*math.sin(math.pi*ck)), -1, nk.c_leap if ck < 1 else (nk.c_up if u < 4.6 else nk.c_nap(t)), t, .74, g=False)

def lastbed(c, t, d):
    k = inout(prog(t, .5, d-1))
    with cam(c, lerp(960, 1030, k), lerp(540, 640, k), lerp(1, 1.28, k)): _lastbed(c, t, d)
def _lastbed(c, t, d):
    grad(c, -200, FL, 0xFFFFF1DC, 0xFFFFFAF0); rect(c, 0, GT, 1920, 300, 0xFFDCC19A); window(c, 330, 130, 760, 560, 0xFFCFE9F4); c.save(); c.clipRect(skia.Rect.MakeXYWH(330, 130, 760, 560)); rect(c, 330, 600, 760, 100, 0xFFA8CC7E); tree(c, 720, 640, .82, 'spring', t); petals(c, t, 40, 23, sp=60, wind=50); c.restore(); frame_(c, 330, 130, 760, 560); glow(c, 720, 400, 700, WHITE, .35)
    if True:
        B = FL; fam = [(Who(KID, 'm', 24), 1640, -1), (Who(0xFF6D7FA8, 'm', 58, old=.1), 1500, -1)]; [fig(c, f, x, B-10, ps(s, torso=4, head=14, a1=(20, 60), a2=(10, 40))) for f, x, s in fam]
        bed(c, 1180, B, 600, 0xFFCBD8E4); h = hero(88, old=0); col = mixc(HERO, 0xFFCFC4B8, .32); rect(c, 900, B-150, 120, 60, WHITE, r=24); p = ps(1, rot=-80 if 0 else 80, torso=0, head=10, a1=(34 if t < 5.4 else 40, 24), a2=(-10, -6), l1=(6, 4), l2=(-2, 0)); w = fig(c, h(col=col), 1190, B-90, p, g=False); c.drawArc(skia.Rect.MakeLTRB(w['head'][0]-w['r']*.95, w['head'][1]-w['r']*.95, w['head'][0]+w['r']*.95, w['head'][1]+w['r']*.95), 90, 150, False, P(0xFFF1EEE8, stroke=11)); br = 4*math.sin(t*1.7); q = skia.Path(); q.moveTo(1040, B-84); q.lineTo(1040, B-150-br); q.quadTo(1240, B-182-br, 1480, B-120); q.lineTo(1480, B-84); q.close(); c.drawPath(q, P(0xFFF7D9C9))
        g = Who(GIRL, 'd', 60, old=.35, scale=.95); gw = fig(c, g, 1400, B+30, ps(-1, torso=18, head=14, a1=(50, 60), a2=(40, 50))); 
        m = Who(0xFF8A6FB0, 'w', 25, scale=.95); mx = lin(t, (0, 150), (2.8, 800)); mp_ = Play((0, lambda q: wk(mx/(250*m.s), 1, .7, a1=(48, 100), a2=(40, 96))), (2.8, ps(1, torso=14, head=14, a1=(52, 96), a2=(44, 92)), .4, inout), (4.4, ps(1, torso=26, head=18, a1=(56, 84), a2=(48, 80)), .6, inout)).at(t); mw = fig(c, m, mx, B+36, mp_); bundle_(c, mw['a1h'][0]+20, mw['a1h'][1]-26, .9, 3*math.sin(t*2.2)); 
        cat(c, 610, B+62, 1, nk.c_up, t, .7)
def bundle_(c, x, y, s, rot):
    with at(c, x, y, s, rot): c.drawOval(skia.Rect.MakeLTRB(-62, -34, 46, 40), P(WHITE)); c.drawOval(skia.Rect.MakeLTRB(-62, -34, 46, 40), P(0xFFD9D2C6, stroke=5)); circ(c, 40, -14, 29, 0xFFF0B040); c.drawArc(skia.Rect.MakeLTRB(4, -52, 76, 26), 100, 190, False, P(WHITE, stroke=14))
def grip3(c, t, d):
    col = mixc(HERO, 0xFFCFC4B8, .32); grip(c, t, col, 0xFFF0B040, 0xFFFFEBCB, prog(t, .9, .45), .62, old=1); f = inout(prog(t, d-2.4, 2.4)); 
    if f > 0: c.drawColor((int(255*f) << 24) | 0xFFFFFF)

def road(c, t, d):
    """まっ白な道を、若返りながら歩いていく"""
    dawn = inout(prog(t, 1.5, 9)); grad(c, 0, FL, mixc(WHITE, 0xFF9FD3EE, dawn), mixc(WHITE, 0xFFFFEBD6, dawn)); glow(c, 1500, 640, 900, 0xFFFFF6DA, .9*dawn); w0 = 2.6
    X_ = lin(t, (0, 0), (w0, 0), (11.2, 2350), (13.0, 2950)); age = lin(t, (0, 88), (3.6, 88), (5.4, 60), (7.4, 40), (9.6, 28), (30, 28)); old = lin(t, (0, .85), (3.6, .85), (6.0, 0)); col = mixc(HERO, 0xFFCFC4B8, .32*(1-prog(t, 3.6, 2.4)))
    sx = 760; px = lambda x, f=1.: x-X_*f+sx
    for i in range(6): cloud_(c, (i*430-X_*.25+t*10) % 2500-200, 130+i*71 % 190, 1.2-.1*i, WHITE, .9*dawn)
    c.drawOval(skia.Rect.MakeLTRB(-300, 760, 1100, 1200), P(mixc(WHITE, 0xFFCFE3B2, dawn))); c.drawOval(skia.Rect.MakeLTRB(900, 740, 2400, 1200), P(mixc(WHITE, 0xFFC4DCA6, dawn))); rect(c, 0, GT, 1920, 300, mixc(0xFFF6F3EE, 0xFFB4D18C, dawn)); rect(c, 0, FL+26, 1920, 70, mixc(0xFFECE7DE, 0xFFEAD9B8, dawn)); rect(c, 0, GT, 1920, 8, mixc(0xFFE3DED4, 0xFF9DBB78, dawn))
    # 思い出の影
    def mem(x, fn):
        q = px(x, .82)
        if -500 < q < 2400:
            a = clamp(1-abs(q-1080)/900)*.62*dawn**.3*(1-prog(t, 10.6, 1.2))
            with fade(c, a): c.save(); c.translate(q, 0); fn(); c.restore()
    F2 = FL-12; ww = lambda s=1: math.sin(t*s)
    def m1(): fig(c, hero(48), 0, F2, ps(1, torso=0, head=-6, a1=(150, 168)))
    def m2(): fig(c, hero(33), 0, F2, ps(1, torso=-8, head=-22, a1=(150, 168), a2=(140, 160))); fig(c, Who(GIRL, 'd', 1.5), 70, F2-420, ps(-1, a1=(130+20*ww(9), 150), a2=(-130, -150), l1=(24, 0), l2=(-24, -14)), g=False)
    def m3(): fig(c, hero(29), -60, F2, ps(1, a1=(24, 80))); q = fig(c, wife(age=29), 60, F2, ps(-1, a1=(24, 80))); hh = q['head']; v = skia.Path(); v.moveTo(hh[0]-6, hh[1]-40); v.quadTo(hh[0]+90, hh[1], hh[0]+90, hh[1]+210); v.lineTo(hh[0]+30, hh[1]+190); v.close(); c.drawPath(v, P(WHITE, .8))
    def m4(): fig(c, hero(18), 0, F2-50*abs(ww(5)), ps(1, torso=-8, a1=(156, 172), a2=(-150, -170)), g=F2); petals(c, t, 14, 5, 1, PINK, -200, 200, 200, 800)
    def m5(): q = fig(c, hero(10), 0, F2, rn(t*2.2, 1)); poly(c, [(60, F2-190), (110, F2-160)], WHITE, stroke=9, close=False); fig(c, father(age=40), -190, F2, ps(1, a1=(140+14*ww(12), 60), a2=(130, 60)))
    def m6(): fig(c, father, -60, F2, dict(wk(t, 1, .8), **{k: v for k, v in ps(1, torso=4, h1=lh(father, -60, F2, 10, F2-190)).items() if k in ('a1u', 'a1l')})); fig(c, hero(5), 62, F2, wk(t*1.6, 1, 1))
    for x, fn in ((620, m1), (1080, m2), (1540, m3), (1960, m4), (2330, m5), (2700, m6)): mem(x, fn)
    # 大きな木の下で待っている人たち
    tx = px(3900); tree(c, tx, FL+8, 1.25, 'spring', t); arr = 13.0; wx = px(3500); wv = math.sin(t*8)
    fy = FL+30; fw = Who(DAD, 'm', 40); mm = mother; up_ = t > 15.1
    fig(c, fw, px(3800), FL+16, ps(-1, torso=0, head=-4, a1=(150, 168)) if t > 11.6 else ps(-1, a1=(12, 20))); fig(c, mm, px(3960), FL+16, ps(-1, torso=0, a1=(110+10*wv, 150), a2=(10, 30)))
    wf = wife(age=28); meet_ = 13.2; h = hero(age, old=old, col=col, scale=1.); hx = sx+(lin(t, (0, 0), (11.2, 0), (meet_, 340)) if t > 11.2 else 0); hug = 13.2 < t < 15.0; hx2 = hx
    s_ = X_+hx; runp = rn(s_/(520*h.s), 1); q0 = 14.9; joint = t > q0; fwd = max(0, t-q0-.9)*70
    if t < 1.0: p = ps(1, torso=0, head=8, a1=(6, 8), a2=(-6, -2))
    else: p = Play((0, ps(1, torso=0, head=8, a1=(6, 8), a2=(-6, -2))), (1.2, ps(1, torso=0, head=20, a1=(56, 96), a2=(-6, 0)), .5, inout), (2.2, ps(1, torso=0, head=0), .4, inout), (w0, lambda q: wk(s_/(250*h.s), 1, .55+.45*(1-old)), .3, inout), (10.4, lambda q: runp, .4, inout), (meet_, ps(1, torso=8, a1=(98, 116), a2=(90, 110)), .2, out), (q0-.3, ps(1, torso=0, a1=(20, 40), a2=(-6, 0)), .4, inout), (15.4, ps(1, torso=0, head=-4, a1=(150, 168)), .7, inout), (16.6, ps(1, torso=0, a1=(16, 30)), .4, inout)).at(t)
    if t > meet_-0: hx2 = 1100
    wxp = wx if t < 11.2 else px(3500); wxs = 1186 if t >= meet_ else px(3500-0) if px(3500) > 1186 else 1186
    wp = Play((0, ps(-1, torso=-2, a1=(56, 142), a2=(20, 50))), (11.4, lambda q: ps(-1, torso=-2, a1=(56, 142), a2=(130+16*math.sin(q*10), 160)), .3, inout), (meet_, ps(-1, torso=8, a1=(98, 116), a2=(60, 80)), .2, out), (q0-.3, ps(1, torso=0, a1=(56, 142), a2=(-10, 0)), .3, inout)).at(t)
    ex = max(0, t-17.0); mvx = ex*62
    fig(c, h, (hx if t < meet_ else hx2)+mvx, fy, wk((hx2+mvx)/(250*h.s), 1, .8) if ex else p); w_ = fig(c, wf, wxs+(30 if t > q0 else 0)*prog(t, q0-.3, .4)+mvx, fy, wk((hx2+mvx)/(250*h.s)+.5, 1, .8, a1=(56, 142)) if ex else wp); umbrella(c, w_['a1h'][0]+(4 if t > q0 else -4), w_['a1h'][1]-4, 6 if t > q0 else -6, 1.06)
    for i in range(12):
        v = (t-meet_-.1-i*.12)/1.5
        if 0 < v < 1: heart(c, 1140+(i % 5-2)*70, FL-420-190*v, .9+.4*(i % 2), HERO if i % 2 else PINK2, math.sin(math.pi*v))
    petals(c, t, int(70*dawn), 30, clamp(dawn*1.4)); f = inout(prog(t, d-2.0, 2.0)); 
    if f > 0: c.drawColor((int(255*f) << 24) | 0xFFFFFF)

def epilogue(c, t, d):
    up_ = inout(prog(t, 7.4, 3.2)); z = lerp(1.42, 1., inout(prog(t, 5.6, 2.4)))
    with cam(c, lerp(1030, 960, up_), lerp(690, 540, inout(prog(t, 5.6, 2.4)))-760*up_, z):
        grad(c, -1200, FL, 0xFF8CCBEA, 0xFFFFF3E6); [cloud_(c, x+t*9, y, s) for x, y, s in ((300, 200, 1.1), (1600, 150, 1.3), (500, -260, 1.5), (1500, -420, 1.8), (900, -620, 1.3))]; garden_ground(c); tree(c, 1560, FL+8, 1.2, 'spring', t); tree(c, 420, FL+4, .05, t=t); circ(c, 420, FL+6, 24, 0xFF7B5B3E); rect(c, 370, FL+4, 100, 20, 0xFF7B5B3E, r=10)
        b = Who(0xFFF0B040, 'm', 1.2); m, p = Who(0xFF8A6FB0, 'w', 26, scale=.95), Who(KID, 'm', 25); wob = math.sin(t*7)*9; bx = lin(t, (0, 700), (1.5, 700), (2.2, 790), (2.6, 800), (3.3, 910), (3.7, 925), (4.6, 1075)); got = 4.65
        clap = lambda q: ps(-1, torso=10, a1=(70+12*math.sin(q*17), 104), a2=(70-12*math.sin(q*17), 104), **KNEEL)
        fig(c, m, 1240, FL, Play((0, ps(-1, torso=14, head=-2, a1=(82, 84), a2=(68, 74), **KNEEL)), (got, ps(-1, torso=16, head=8, a1=(66, 96), a2=(56, 90), **KNEEL), .15, out)).at(t)); fig(c, p, 1370, FL, Play((0, ps(-1, torso=10, a1=(60, 100), a2=(50, 92), **KNEEL)), (2.2, clap, .2, inout)).at(t)); fig(c, Who(GIRL, 'd', 62, old=.4, scale=.95), 1500, FL-4, ps(-1, torso=2, head=8, a1=(56, 150), a2=(20, 60)))
        st = lambda q: ps(1, torso=6+wob*.5, head=-6, a1=(110+wob, 130+wob), a2=(-110+wob, -130+wob), l1=(12+wob*.4, -4), l2=(-14+wob*.4, -14)); f_ = bx/62*math.pi; s = math.sin(f_)
        fig(c, b, bx if t < got else 1140, FL-(0 if t < got else 40), Play((0, ps(1, torso=74, head=-50, a1=(8, 2), a2=(4, 0), l1=(4, -84), l2=(4, -86))), (.5, ps(1, torso=46, head=-30, a1=(20, 10), a2=(10, 0), l1=(40, -40), l2=(20, -50)), .3, inout), (1.0, st, .25, back), (1.5, lambda q: ps(1, torso=8+wob*.6, head=-8, a1=(112+wob, 134), a2=(-108+wob, -132), l1=(22*s+6, 22*s-8), l2=(-22*s+2, -22*s-10)), .1, out), (got, ps(1, torso=8, a1=(110, 120), a2=(100, 110), l1=(20, 0), l2=(-10, -10)), .1, out)).at(t), g=None if t < got else False)
        cat(c, 560, FL, 1, nk.c_sit, t, .72)
        for i in range(8):
            v = (t-got-.1-i*.18)/1.3
            if 0 < v < 1: heart(c, 1160+(i % 4-1.5)*70, FL-330-150*v, .8, HERO if i % 2 else 0xFFF0B040, math.sin(math.pi*v))
    petals(c, t, 60, 31)
def garden_ground(c):
    for x, r, col in ((250, 520, .55), (900, 640, .7), (1650, 560, .6)): c.drawOval(skia.Rect.MakeLTRB(x-r, FL-250*col, x+r, FL+300), P(0xFFD6E8C4))
    rect(c, -400, GT, 2720, 700, 0xFFA8CC7E); rect(c, -400, GT, 2720, 12, 0xFF97B871)
CREDIT = (('音楽', '甘茶の音楽工房'), ('効果音', '無料効果音で遊ぼう！（小森平）'), ('', 'ポケットサウンド'), ('', 'Springin’ Sound Stock'), ('フォント', 'Zen Maru Gothic'))
def credits(c, t, d):
    grad(c, 0, 1080, 0xFF8CCBEA, 0xFFDFF1F6); [cloud_(c, x+t*9, y, s, WHITE, .8) for x, y, s in ((240, 300, 1.4), (1650, 760, 1.7), (1500, 180, 1.))]; petals(c, t+10, 60, 31); a = prog(t, .4, 1.)
    text(c, '人の一生', 960, 330, 84, INK, a, gap=26); rect(c, 900, 372, 120, 5, HERO, r=2, a=a)
    for i, (k, v) in enumerate(CREDIT): q = prog(t, 1.2+i*.18, .8); text(c, k, 700, 500+i*62, 30, INK, .65*q, align=1); text(c, v, 750, 500+i*62, 34, INK, q, align=0)
    f = prog(t, d-1.2, 1.2); 
    if f > 0: c.drawColor((int(255*f) << 24) | 0xFFFFFF)
