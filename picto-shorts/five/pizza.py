"""3. 最後のひと切れ: ピザの残り 1 枚をめぐる決闘"""
from common import *
DUR = 19.6; A, B_ = P_(HERO, scale=1.42), P_(WIFE, 'w', 30, scale=1.36); TY = FL-330; LX, RX = 215, 865; SY = 620       # 机の高さ、ネコの棚
CRUST, CHEESE, TOM = 0xFFC9803F, 0xFFF9CB55, 0xFFD94B34
def slice_(c, x, y, s=1., rot=0, bite=0):
    """先端が下を向いたひと切れ"""
    with at(c, x, y, s, rot):
        q = skia.Path(); q.moveTo(-62, -58); q.quadTo(0, -86, 62, -58); q.lineTo(4, 92); q.close(); c.drawPath(q, P(CHEESE)); [circ(c, *p, 15, TOM) for p in ((-22, -34), (24, -24), (2, 20))]; c.drawPath(q, P(0xFF8A4F22, stroke=6)); q = skia.Path(); q.moveTo(-68, -54); q.quadTo(0, -88, 68, -54); c.drawPath(q, P(CRUST, stroke=26)); 
        if bite: [circ(c, 4+(i-1)*20, 92-bite*40+abs(i-1)*8, 24, BITE[0]) for i in range(3)]
BITE = [0xFFF6E7CF]
def pizza_top(c, x, y, n, s=1.):
    """斜め上から見た箱とピザ。n は残りの枚数"""
    with at(c, x, y, s):
        poly(c, [(-190, 30), (190, 30), (160, -58), (-160, -58)], 0xFFD9B27C); poly(c, [(-160, -58), (160, -58), (176, -210), (-176, -210)], 0xFFE8C795); poly(c, [(-160, -58), (160, -58), (176, -210), (-176, -210)], 0xFFB88A52, stroke=6); text(c, 'PIZZA', 0, -132, 62, 0xFFC9503A)
        rect(c, -190, 24, 380, 26, 0xFFB88A52, r=4); c.save(); c.translate(0, -14); c.scale(1, .28)
        for i in range(8):
            if i >= n or n == 1: continue
            a0 = math.radians(i*45-112); a1 = a0+math.radians(43); q = skia.Path(); q.moveTo(0, 0); [q.lineTo(math.cos(a)*138, math.sin(a)*138) for a in np.linspace(a0, a1, 8)]; q.close(); c.drawPath(q, P(CHEESE)); am = (a0+a1)/2; circ(c, math.cos(am)*84, math.sin(am)*84, 19, TOM); q = skia.Path(); q.moveTo(math.cos(a0)*134, math.sin(a0)*134); [q.lineTo(math.cos(a)*134, math.sin(a)*134) for a in np.linspace(a0, a1, 8)]; c.drawPath(q, P(CRUST, stroke=24))
        c.restore()
        if n == 1: slice_(c, 0, -44, .62, 0)
def room(c, t, duel=0):
    grad(c, -100, GT, mixc(0xFFFBEBD2, 0xFFE8743B, duel), mixc(0xFFFFF6E6, 0xFFFFC46B, duel)); 
    if duel > 0: circ(c, 540, 1010, 250, 0xFFFFE9A6, duel*.9); glow(c, 540, 1010, 620, 0xFFFFE9A6, .55*duel)
    if duel < 1: 
        with fade(c, 1-duel): window(c, 60, 420, 250, 330, 0xFFBFE3F2); frame_(c, 60, 420, 250, 330)
    q = mixc(0xFFB98A5E, 0xFF7A3B22, duel); rect(c, 640, SY, 420, 30, q, r=6); [rect(c, x, SY+30, 16, 54, q) for x in (690, 1000)]; rect(c, 690, SY-120, 60, 120, mixc(0xFFE3CDAA, 0xFFA8512C, duel), r=6); rect(c, 760, SY-90, 46, 90, mixc(0xFFCFB58C, 0xFF94431F, duel), r=6)
    ground(c, mixc(0xFFD9B98C, 0xFFB5602F, duel))
def table(c, n, duel=0): shadow(c, 330, 750, FL-2, 1.3); rect(c, 520, TY+30, 40, FL-TY-34, 0xFF7A5638); rect(c, 420, FL-24, 240, 22, 0xFF7A5638, r=8); rect(c, 290, TY, 500, 36, 0xFF9A6E48, r=12); (pizza_top(c, 540, TY-40, n, .95) if n is not None else None)
def stool(c, x): shadow(c, x-80, x+80, FL-2); rect(c, x-72, FL-178, 144, 26, 0xFF8A6A4A, r=10); [rect(c, x+d, FL-156, 18, 156, 0xFF6E543A) for d in (-58, 40)]
SITH = dict(l1=(86, 4), l2=(78, -4))
def hand(c, x, y, s, col, face, wig=0, reach=0):
    """卓上でぴくぴくする手のアップ"""
    with at(c, x, y, s, 0, s*face):
        pt = P(col); dk = P(mixc(col, INK, .16)); capsule(c, (-760, -170), (-120, -40), 110, 78, pt); circ(c, -70, -30, 92, col)
        for i in range(4): u = math.sin(wig+i*1.3)*24*(1-reach); capsule(c, (-40+i*10, -70+i*26), (76+i*6-abs(i-1.4)*14, -20+i*22+u), 31, 23, dk if i % 2 else pt)
        capsule(c, (-90, 30), (10, 74), 34, 25, pt)
def janken(c, x, y, k, kind, col):
    """グー・チョキ・パー"""
    if k <= 0: return
    with at(c, x, y, k): 
        circ(c, 0, 0, 122, WHITE); circ(c, 0, 0, 122, INK, stroke=8); pt = P(col); dk = mixc(col, INK, .25); capsule(c, (0, 96), (0, 40), 34, 38, pt)
        if kind == 'g': rect(c, -56, -52, 112, 96, col, r=38); [poly(c, [(-28+i*28, -40), (-28+i*28, 0)], dk, stroke=7, close=False) for i in range(3)]
        elif kind == 'c': rect(c, -48, -16, 96, 72, col, r=32); capsule(c, (-20, 0), (-46, -82), 19, 17, pt); capsule(c, (18, 0), (40, -82), 19, 17, pt)
        else: rect(c, -46, -26, 92, 84, col, r=30); [capsule(c, (-34+i*23, -6), (-54+i*36, -84+abs(i-1.5)*9), 15, 14, pt) for i in range(4)]; capsule(c, (-34, 26), (-84, -14), 16, 14, pt)
T = dict(handL=1.55, handR=2.2, sl=2.85, go=3.5, hit=3.72, jan=4.45, win=6.95, grab=8.25, gone=8.6, up=9.25, down=11.1, laugh=12.0, bell=12.7, box=13.5, eat=14.1, last=17.2)
def paint(c, t):
    if T['handL'] <= t < T['handR']: grad(c, 0, H, 0xFFE8743B, 0xFFFFC46B); rect(c, -20, 1090, 1200, 900, 0xFF8A5A36); rect(c, -20, 1090, 1200, 30, 0xFFA8734A); hand(c, 560, 990, 1.75, HERO, 1, t*17); tear(c, 860, 520+90*prog(t, T['handL'], .6), 4.4); return
    if T['handR'] <= t < T['sl']: grad(c, 0, H, 0xFFE8743B, 0xFFFFC46B); rect(c, -20, 1090, 1200, 900, 0xFF8A5A36); rect(c, -20, 1090, 1200, 30, 0xFFA8734A); hand(c, 520, 990, 1.75, WIFE, -1, t*19+2); tear(c, 220, 520+90*prog(t, T['handR'], .6), 4.4); return
    if T['sl'] <= t < T['go']: 
        grad(c, 0, H, 0xFFE8743B, 0xFFFFC46B); k = prog(t, T['sl'], .65); [poly(c, [(540, 940), (540+1500*math.cos(a-.07), 940+1500*math.sin(a-.07)), (540+1500*math.cos(a+.07), 940+1500*math.sin(a+.07))], 0xFFFFE9A6, a=.6) for a in [math.radians(i*24+t*30) for i in range(15)]]; slice_(c, 540, 940, 3.6+.5*k, -8+6*k); [spark4(c, 540+dx, 940+dy, (46+16*math.sin(t*14+dx)), WHITE) for dx, dy in ((-300, -260), (290, -180), (-240, 250))]; return
    duel = 1 if t < 1.5 else 1-prog(t, T['win'], .3) if t < 8 else inout(prog(t, T['last']+.35, .8)); shk = 0
    for a, m in ((T['hit'], 20), (T['win'], 10), (T['bell'], 0)): 
        if t > a: shk += m*math.exp(-(t-a)*9)*math.cos((t-a)*60)
    tilt = inout(prog(t, T['up'], .45))*(1-inout(prog(t, T['down'], .4))); z = lerp(1.06, 1.62, tilt)
    with cam(c, lerp(540, 830, tilt), lerp(1010, SY-60, tilt)+shk, z):
        BITE[0] = 0xFFFFF3DF; room(c, t, duel); [stool(c, x) for x in (LX, RX)]
        if duel > .3 and (t < 1.5 or t > T['last']+.6): u = t if t < 5 else t-DUR; v = (u*.42+.62) % 1; x = -120+1320*v; y = FL+70-70*abs(math.sin(u*5)); 
        n = 1 if t < T['grab']-.0 and t < 9 else 0 if t < T['box'] else 8 if t < T['eat'] else max(1, 8-int((t-T['eat'])/.42)); 
        stolen = 7.9; 
        if t > stolen and t < T['box']: n = 0
        # 人物
        k0 = lambda a: prog(t, a, .12); eatc = math.sin(t*22)
        rest = lambda q: dict(torso=12+1.2*math.sin(q*2), head=4, a1=(44+3*math.sin(q*16)*(duel > .5), 88), a2=(20, 70), **SITH)
        keysA = [(0, lambda q: ps(1, **rest(q))), (T['go'], ps(1, torso=34, head=-6, h1=lh(A, LX, FL, 520, TY-60), a2=(20, 70), **SITH), .16, out), (T['hit']+.12, ps(1, torso=-14, head=-6, a1=(110, 160), a2=(20, 70), **SITH), .14, out)]
        keysB = [(0, lambda q: ps(-1, **rest(q+.7))), (T['go'], ps(-1, torso=34, head=-6, h1=lh(B_, RX, FL, 560, TY-60), a2=(20, 70), **SITH), .16, out), (T['hit']+.12, ps(-1, torso=-14, head=-6, a1=(110, 160), a2=(20, 70), **SITH), .14, out)]
        for i in range(3):
            a = T['jan']+i*.82; 
            for ks, f in ((keysA, 1), (keysB, -1)): ks += [(a, ps(f, torso=-2, a1=(150, 176), a2=(10, 60), **SITH), .14, inout), (a+.4, ps(f, torso=16, a1=(84, 92), a2=(10, 60), **SITH), .09, out)]
        keysA += [(T['win'], lambda q: ps(1, torso=-10, head=-12, a1=(152, 174), a2=(-150, -172), l1=(22, 4), l2=(-22, -12), y=70*abs(math.sin((q-T['win'])*8))), .12, out), (T['grab']-.3, ps(1, **rest(0)), .15, inout), (T['grab'], ps(1, torso=30, head=0, h1=lh(A, LX, FL, 500, TY-50), a2=(20, 70), **SITH), .15, out), (T['gone'], lambda q: ps(1, torso=30, head=0, a1=(76+14*math.sin(q*26), 88), a2=(20, 70), **SITH), .05, out), (T['up']-.1, ps(1, torso=-14, head=-34, a1=(40, 60), a2=(20, 50), **SITH), .14, back)]
        keysB += [(T['win'], ps(-1, torso=52, head=30, a1=(70, 100), a2=(60, 96), **SITH), .14, out), (T['gone']+.1, ps(-1, torso=10, head=0, a1=(40, 80), a2=(20, 60), **SITH), .14, back), (T['up']-.05, ps(-1, torso=-14, head=-34, a1=(40, 60), a2=(20, 50), **SITH), .14, back)]
        for ks, f, o in ((keysA, 1, 0), (keysB, -1, .1)):
            ks += [(T['down']+.35+o, ps(f, torso=6, head=4, a1=(30, 60), a2=(20, 50), **SITH), .2, inout), (T['laugh'], lambda q, f=f: ps(f, torso=-8+7*math.sin(q*17), head=-8, a1=(50, 120), a2=(40, 110), **SITH), .14, inout), (T['bell'], ps(f, torso=-4, head=-8, a1=(150, 172), a2=(-150, -172), l1=(20, 4), l2=(-20, -12)), .12, back), (T['box']-.1, lambda q, f=f: ps(f, **rest(q)), .16, inout), (T['eat'], lambda q, f=f: ps(f, torso=14+6*math.sin(q*13+f), head=6, a1=(58+34*max(0, math.sin(q*7.5+f*1.6)), 146-30*max(0, math.sin(q*7.5+f*1.6))), a2=(50, 140), **SITH), .1, out), (T['last'], ps(f, torso=22, head=0, a1=(70, 90), a2=(20, 70), **SITH), .1, out), (T['last']+.7, lambda q, f=f: ps(f, **rest(q-DUR+(0 if f > 0 else .7))), .35, inout)]
        w1, w2 = fig(c, A, LX, FL, Play(*keysA).at(t)), fig(c, B_, RX, FL, Play(*keysB).at(t)); table(c, n, duel)
        for ww, wh in ((w1, A), (w2, B_)): pass
        if T['hit'] < t < T['hit']+.5: lines(c, 540, TY-80, 14, 70, 150, INK, back(prog(t, T['hit'], .1)), 0, 360, 13, 1-prog(t, T['hit']+.25, .25))
        for i, (g1, g2) in enumerate((('g', 'g'), ('c', 'c'), ('p', 'g'))):
            a = T['jan']+i*.82; k = back(prog(t, a+.4, .12))*(1-prog(t, a+(.76 if i < 2 else 1.4), .06)) if t > a+.4 else 0; janken(c, 300, 700, 1.15*k, g1, HERO); janken(c, 780, 700, 1.15*k*(1 if i < 2 or t < T['win'] else .8), g2, WIFE)
            if i < 2: mark(c, '=', 540, 738, t, a+.46, INK, .34, 150)
        if T['win'] < t < 7.95: k = back(prog(t, T['win'], .14)); lines(c, LX+20, FL-640, 14, 210, 290, 0xFFF3B63A, k*(1-prog(t, 7.8, .15)), 0, 360, 14); [rect(c, 770+i*34, 800+(i*37 % 40), 9, 190*prog(t, T['win']+.12+i*.03, .2), 0xFF5A6A80, r=4, a=.7) for i in range(6)]
        mark(c, '!?', LX+90, 760, t, T['gone'], HERO, .55, 150); mark(c, '!?', RX-60, 780, t, T['gone']+.12, 0xFFB57A0A, .5, 130)
        # ネコ
        if stolen-.15 < t < T['laugh']+.7 or 0:
            k = prog(t, stolen-.1, .3); q = nk.c_sit if t < T['down'] else nk.c_smug; eat = T['up']+.3 < t < T['down']-.35
            if k >= 1:
                cat(c, 880, SY, -1, dict(nk.c_paw if eat else nk.c_smug, dy=nk.c_sit['dy']+(5*math.sin(t*26) if eat else 0)), t, 1.15, g=False)
                b_ = int(max(0, (t-T['up']-.4)/.42)); 
                if b_ < 3: slice_(c, 762, SY-58, .85-.08*b_, 64, b_*.75)
                if eat: [circ(c, 790-30*((t*3+i*.3) % 1)-i*14, SY-70+70*((t*3+i*.3) % 1), 7, CHEESE) for i in range(4)]
                if t > T['down']-.35 and t < T['laugh']: heart(c, 760, SY-250-30*prog(t, T['down']-.3, .6), .9*back(prog(t, T['down']-.3, .15)))
            else: x, y = lerp(560, 880, k), lerp(TY-90, SY, k)-160*math.sin(math.pi*k); cat(c, x, y, 1, nk.c_leap, t, 1.15, g=False); slice_(c, x+130, y-140, .7, 60)
        if T['laugh'] < t < T['bell']-.05: ha(c, w1['head'][0], w1['head'][1], t, T['laugh'], .68, HERO, -1); ha(c, w2['head'][0], w2['head'][1], t, T['laugh'], .68, 0xFFB57A0A, 1)
        bell(c, 540, 660, t, T['bell'], .78, 1.15)
        if T['box']-.35 < t < T['box']: k = prog(t, T['box']-.35, .35); rect(c, 350, lerp(300, TY-46, k*k), 380, 46, 0xFFD9B27C, r=6); rect(c, 350, lerp(300, TY-46, k*k)+20, 380, 6, 0xFFB88A52)
        if T['box'] < t < T['box']+.55: lines(c, 540, TY-130, 14, 250, 330, 0xFFF3B63A, back(prog(t, T['box'], .14))*(1-prog(t, T['box']+.42, .12)), -190, 10, 13)
        if T['eat'] < t < T['last']:                             # 食べるたびに立つ音の線
            for i in range(7): v = prog(t, T['eat']+i*.42, .3); ww = (w1, w2)[i % 2]; lines(c, ww['head'][0], ww['head'][1], 5, 84+30*v, 112+44*v, (HERO, 0xFFB57A0A)[i % 2], 1, -150, -30, 10, 1-v) if 0 < v < 1 else None
        mark(c, '…', 540, 700, t, T['last']+.1, INK, .7, 150)
        if duel > .3 and (t < 1.5 or t > T['last']+.6):          # 荒野の枯れ草
            with at(c, x, y-46, 1, u*330): [c.drawArc(skia.Rect.MakeLTRB(-52+i*5, -52+i*9, 52-i*7, 52-i*4), i*70, 230, False, P(0xFF8A5A2C, stroke=7)) for i in range(6)]
            shadow(c, x-44, x+44, FL+72)
    for a in (T['handL'], T['handR'], T['sl'], T['go']):
        if a <= t < a+.08: c.drawColor((int(150*(1-prog(t, a, .08))) << 24) | 0xFFFFFF)
if __name__ == '__main__': run(paint, DUR, sys.argv[1:])
