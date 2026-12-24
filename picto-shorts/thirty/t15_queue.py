"""15. レジの列: 並んだ列だけ、いつも進まない"""
from kit import *
DUR = 19.6; LX = (190, 540, 890); GR = 0xFFB0568F
T = dict(pick=1.2, stuck=2.0, sw1=4.3, jam=5.2, sw2=6.2, shut_=7.2, sw3=8.0, lapse=8.8, turn=11.4, pay=12.4, none=13.2, stare=13.9, gran=14.9, coins=15.8, joy=17.6, end=18.8)
def P0(l, r): return LX[l] if l < 9 else 540, 1035+r*112, .70+.085*r
# (色, 形, 大きさ, [(時刻, 列, 順番)...])  順番 -1 は会計を終えて奥へ
def tr(*k): return k
PEO = [(DAD, 'm', 1., tr((0, 0, 0), (1.5, 0, 0), (1.9, 0, -1))), (KID, 'm', .74, tr((0, 0, 1), (1.6, 0, 1), (1.9, 0, 0), (2.2, 0, 0), (2.6, 0, -1))), (0xFF6B5AA8, 'm', 1.05, tr((0, 0, 2), (1.6, 0, 2), (1.9, 0, 1), (2.3, 0, 1), (2.6, 0, 0), (2.9, 0, 0), (3.3, 0, -1))), (WIFE, 'w', 1., tr((0, 0, 3), (1.6, 0, 3), (1.9, 0, 2), (2.3, 0, 2), (2.6, 0, 1), (3.0, 0, 1), (3.3, 0, 0), (7.4, 0, 0), (7.9, 1, 1), (9.3, 1, 1), (9.7, 1, 0), (10.1, 1, 0), (10.5, 1, -1))),
    (0xFF3F8F8A, 'm', 1., tr((0, 1, 0), (1.3, 1, 0), (1.7, 1, -1))), (GIRL, 'f', .95, tr((0, 1, 1), (1.4, 1, 1), (1.7, 1, 0), (2.0, 1, 0), (2.4, 1, -1))), (0xFF8A6A4A, 'm', 1.08, tr((0, 1, 2), (1.4, 1, 2), (1.7, 1, 1), (2.1, 1, 1), (2.4, 1, 0), (2.8, 1, 0), (3.2, 1, -1))), (0xFF4F7FA8, 'm', .98, tr((0, 1, 3), (1.4, 1, 3), (1.7, 1, 2), (2.1, 1, 2), (2.4, 1, 1), (2.9, 1, 1), (3.2, 1, 0), (9.0, 1, 0), (9.4, 1, -1))),
    (GR, 'f', .86, tr((0, 2, 0), (5.3, 2, 0), (5.7, 2, -1))), (0xFFD9835A, 'm', 1., tr((0, 2, 1), (5.4, 2, 1), (5.7, 2, 0), (6.0, 2, 0), (6.4, 2, -1)))]
HERO_ = tr((0, 9, 3.3), (T['pick'], 9, 3.3), (T['pick']+.5, 2, 2), (T['sw1'], 2, 2), (T['sw1']+.6, 0, 1), (T['sw2'], 0, 1), (T['sw2']+.75, 2, .3), (T['shut_']+.5, 2, .3), (T['sw3'], 2, 1.2), (T['sw3']+.6, 1, 2), (9.4, 1, 2), (9.8, 1, 1), (10.4, 1, 1), (10.8, 1, 0), (99, 1, 0))
def at_(k, t):
    k = [(-1, *k[0][1:]), *k]
    for (a, l0, r0), (b, l1, r1) in zip(k, k[1:]):
        if t < b: q = inout(prog(t, a, b-a)); p, s = P0(l0, r0), P0(l1, r1); mv = (l0, r0) != (l1, r1) and t > a; return lerp(p[0], s[0], q), lerp(p[1], s[1], q), lerp(p[2], s[2], q), mv, r1 if q > .5 else r0, l1 != l0
    p = P0(*k[-1][1:]); return *p, False, k[-1][2], False
def reg(c, i, t):
    """レジと店員"""
    x = LX[i]; closed = i == 2 and t > T['shut_']; jam = i == 0 and t > T['jam']; j = 4*math.sin(t*30) if jam else 0
    if not closed: front(c, x+70, 985, 0xFF3F9A7A, .62, 'm', look=(-.6, .6), sh=False, a1=(40, -60+20*math.sin(t*9+i)), a2=(40, -60-20*math.sin(t*9+i)))
    rect(c, x-140, 905, 280, 120, 0xFFB9835A, r=10); rect(c, x-150, 890, 300, 26, 0xFFE9DFCB, r=8); rect(c, x-110+j, 826, 110, 68, INK, r=9); rect(c, x-98+j, 836, 86, 34, 0xFFFF6A5A if jam or closed else 0xFF7FE8C0, r=4)
    rect(c, x-5, 560, 10, 60, 0xFF8E9AA6); col = 0xFFE8493A if closed or jam else 0xFF3F9A7A; circ(c, x, 520, 62, col); text(c, str(i+1), 0+x, 552, 92, WHITE) if not (closed or jam) else [poly(c, [(x-26, 520-d*26), (x+26, 520+d*26)], WHITE, stroke=15, close=False) for d in (-1, 1)]
    if jam:
        q = skia.Path(); q.moveTo(x-54+j, 830)
        for m in range(1, 9): q.lineTo(x-54+j+34*math.sin(m*1.9+t*3)-m*4, 830-m*22*min(1, (t-T['jam'])*3))
        c.drawPath(q, P(WHITE, stroke=17)); [circ(c, x-60+30*math.sin(t*3+m*2), 800-((t*70+m*50) % 150), 22, 0xFF9AA4AE, .5*(1-((t*70+m*50) % 150)/150)) for m in range(3)]
    if closed: k = back(prog(t, T['shut_'], .15)); rect(c, x-150, 1010, 300, 30*k, 0xFFE8493A, r=6); [rect(c, x-130+m*62, 1010, 30, 30*k, WHITE) for m in range(5)]
def cartw(c, x, y, s, t):
    with at(c, x, y, s): poly(c, [(-64, -120), (64, -120), (50, -30), (-50, -30)], 0xFFB4C0CC, a=.95); [poly(c, [(-60+i*24, -118), (-48+i*20, -32)], 0xFF8E9AA6, stroke=5, close=False) for i in range(6)]; poly(c, [(-70, -122), (70, -122)], 0xFF6B7280, stroke=11, close=False); [circ(c, d*42, -8, 14, INK) for d in (-1, 1)]; [circ(c, -30+i*28, -128, 20, col) for i, col in enumerate((0xFFE8493A, 0xFF7DB86A, 0xFFF0A92E))]
def paint(c, t):
    v = camk(t, (0, (540, 1060, 1.02)), (T['stuck'], (640, 1060, 1.12), .5), (T['sw1'], (440, 1060, 1.1), .5), (T['sw2'], (640, 1040, 1.1), .5), (T['sw3'], (540, 1060, 1.02), .5), (T['turn'], (500, 1010, 1.4), .5), (T['stare'], (470, 1110, 1.12), .15), (T['gran']+.4, (500, 1000, 1.32), .5), (T['end'], (540, 1060, 1.02), .5))
    with view(c, v, shake(t, (T['shut_'], 14), (T['jam'], 8), (T['none']+.45, 10))):
        lap = pulse(t, T['lapse'], T['turn']-.3, .3, .3); grad(c, -200, 960, 0xFFEAF1F3, 0xFFF8FBFA, -600, 1700); rect(c, -600, 960, 2300, 1500, 0xFFD8CFC0)
        for i in range(-3, 9): poly(c, [(540+(i*180-540)*.6, 960), (540+(i*180-540)*2.2, 1960)], 0xFFC9BEAC, stroke=4, close=False)
        [rect(c, 540-2300*k/2, y, 2300*k, 4, 0xFFC9BEAC) for y, k in ((1090, 1), (1260, 1), (1480, 1), (1760, 1))]
        for i in range(5): x = -60+i*250; rect(c, x, 660, 220, 190, 0xFFC9B08A, r=6); [rect(c, x+12+m*42, 678+n*84, 34, 62, CONF[(m+n+i) % 5], r=6) for m in range(5) for n in range(2)]
        for i in range(3): reg(c, i, t)
        clk_ = 3+t*.02+max(0, min(t, T['turn'])-T['lapse'])*2.2; clock(c, 1010, 420, 66, clk_)
        items = []
        for n, (col, kd, s, k) in enumerate(PEO):
            x, y, sc, mv, r, sw = at_(k, t)
            if r <= -1 and not mv: continue
            if n == 8 and t > 5.7: continue
            fadeq = clamp(1-(1035-60-y)/60) if r < 0 and y < 975 else 1; items.append((y, 'p', n, col, kd, s*sc*max(.02, fadeq), x, y, mv))
        # 後から並ぶ人たち
        for m, (a, col, kd, s) in enumerate(((8.4, 0xFF5FA8D3, 'm', 1.), (9.0, GIRL, 'w', .95), (9.6, 0xFFE58D3C, 'm', 1.06), (10.1, 0xFF6B5AA8, 'f', .9))):
            if t > a: q = prog(t, a, .5); r = 3+m-(1 if t > 9.6 else 0)*prog(t, 9.4, .4)-prog(t, 10.4, .4); x, y, sc = P0(1, r); off = -(104*r+10); items.append((y, 'q', m, col, kd, s*sc, lerp(-260, x+off, out(q)), y, q < 1))
        hx, hy, hs, hmv, hr, hsw = at_(HERO_, t); items.append((hy+1, 'h', 0, HERO, 'm', 1.04*hs, hx, hy, hmv))
        if t > T['gran']: gx = seg(t, (T['gran'], 1250), (T['coins']-.2, 672)); items.append((P0(1, 0)[1]-6, 'g', 0, GR, 'f', .86*P0(1, .2)[2], gx, P0(1, .1)[1], t < T['coins']-.2))
        for y, kd_, n, col, kd, s, x, yy, mv in sorted(items):
            wob = 5*math.sin(t*22) if mv else 1.2*math.sin(t*2.5+n); lg = (10+12*math.sin(t*22), 10-12*math.sin(t*22)) if mv else (6, 6); by = 6*abs(math.sin(t*22)) if mv else 0
            if kd_ == 'h':
                face = None; look = (0, 0); a1 = a2 = (24, 30); rl = {}
                if t < T['pick']: face, look = 'open', (math.sin(t*6.5), -.7)
                elif on(t, T['stuck']+.5, T['sw1']): face, look = ('open' if t < T['stuck']+1.2 else 'half'), (-1, -.3)
                elif on(t, T['jam'], T['sw2']): face, look = 'wide', (1, 0) if t > T['jam']+.4 else (0, -1)
                elif on(t, T['shut_'], T['sw3']): face, look = 'wide', (0, 1)
                elif on(t, T['none'], T['gran']+.2): face, look = 'wide', ((math.sin(t*9), .6) if t < T['stare'] else (0, 1))
                elif on(t, T['gran']+.2, T['joy']): face, look = ('wide' if t < T['coins'] else 'half' if t > T['coins']+.7 else 'open'), (1, .4)
                elif t > T['joy']: face = 'happy'
                if on(t, T['pay'], T['none']): a1, a2 = (30+10*math.sin(t*24), -40), (30-10*math.sin(t*24), -40)
                if on(t, T['shut_'], T['shut_']+.4) or on(t, T['none'], T['stare']): a1 = a2 = (130, 168)
                if t > T['joy']: a1 = a2 = (150, 172)
                if on(t, T['none']+.4, T['joy']) and t > T['stare']: a1 = a2 = (14, 6)
                w = front(c, x, yy-by, col, s, kd, eye=face, look=look, lean=wob*.6, a1=a1, a2=a2, legs=lg); 
                if t < T['turn']+.1: cartw(c, x+(96*s if not mv else 60*s), yy+16, s*.82, t)
                if on(t, T['sw1']-.3, T['sw3']+.6) or on(t, T['none'], T['joy']): sweat(c, *w['head'], t, 2)
                hw = w
            else:
                face = None; look = (0, 0); a1 = a2 = (12, 6)
                if kd_ == 'q' and on(t, T['stare'], T['joy']+.0) or kd_ == 'q' and t > T['joy']: face, look = ('half' if t < T['joy'] else 'happy'), (0, -1)
                if kd_ == 'g': face, look = ('open' if t < T['coins'] else 'happy'), (-1, 0); a2 = (70, 60+24*math.sin(t*10)) if t > T['coins'] else (12, 6)
                if n == 8 and kd_ == 'p' and t > 1.5: a2 = (60, 100+24*math.sin(t*7)); 
                w = front(c, x, yy-by, col, s, kd, eye=face, look=look, lean=wob*.5, a1=a1, a2=a2, old=1 if col == GR else 0, legs=lg)
        # 1 枚ずつ数えるおばあさん
        if on(t, 1.4, 5.3): k_ = int((t-1.4)/.5); [coin(c, 760+(m % 4)*44, 800-(m//4)*44, .62*(back(prog(t, 1.4+m*.5, .16)))) for m in range(k_+1)]
        if t > T['coins']: k_ = int((t-T['coins'])/.22); [coin(c, 456+(m % 5)*44, 800-(m//5)*44, .62*(back(prog(t, T['coins']+m*.22, .12)))) for m in range(min(10, k_+1)) if t < T['end']+.3]
        for a, l in ((1.5, 0), (2.2, 0), (2.9, 0), (1.3, 1), (2.0, 1), (2.8, 1), (5.3, 2), (6.0, 2), (9.0, 1), (10.1, 1)): star(c, LX[l]+110, 800-60*prog(t, a, .4), 34*pulse(t, a, a+.45), GOLD)
        if t < T['pick']:                                        # どの列が短い?
            for i in range(3): k = pulse(t, .1+i*.28, .55+i*.28 if i < 2 else T['pick']+.1); poly(c, [(LX[i]-40*k, 1560-(330 if i < 2 else 530)+240), (LX[i]+40*k, 1560-(330 if i < 2 else 530)+240), (LX[i], 1500-(330 if i < 2 else 530)+240)], 0xFFE8493A if i < 2 else 0xFF3F9A7A) if k > .02 else None
        mark(c, '!?', hx+110*hs, hy-560*hs, t, T['jam']+.05, INK, .6, 120); mark(c, '!!', hx+110*hs, hy-560*hs, t, T['shut_']+.05, INK, .5, 120); mark(c, '…', hx-10, hy-600*hs, t, T['stuck']+1.2, INK, .9, 130); mark(c, '!!!', hx+20, hy-590*hs, t, T['none']+.02, HERO, .7, 120)
        if on(t, T['pay'], T['none']): lines(c, hx+50, hy-250*hs, 5, 40, 70, INK, 1, -50, 50, 6)
        if t > T['joy']: hearts(c, 610, 640, t, T['joy']-.2, T['end']+.4, .16, 160); lines(c, 540, 800, 16, 260, 320, GOLD, pulse(t, T['joy'], T['end']+.2), 180, 360, 11)
        if on(t, T['turn'], T['turn']+.5): star(c, 660, 760, 60*pulse(t, T['turn'], T['turn']+.7), GOLD)
        dim(c, .3*(.5-.5*math.cos((t-T['lapse'])*8))*lap)
    shut(c, t, DUR, .7, 540, 1000); shut(c, t, 0, .7, 540, 1100)
def sound(m):
    m.M('comicalpizzicato', 0, T['sw1'], 0, .85, .1, .1); m.M('dozikkomarch', T['sw1'], T['shut_'], 3, 1., .05, .03); m.M('comicalpizzicato', T['sw3'], T['none']-.02, 20, .85, .1, .03); m.M('hidamari', T['gran']+.2, DUR, 0, 1.05, .2, .4)
    m.E(0, 'gro_store_cashier', .12, T['none'], 2, fi=.2, fo=.3, loop=True); [m.E(.1+i*.28, 'by_chance', .16, pitch=1+.1*i) for i in range(3)]; m.steps(T['pick'], T['pick']+.5, .16, .2)
    for a in (1.5, 2.2, 2.9, 1.3, 2.0, 2.8, 5.3, 6.0, 9.0, 10.1, T['turn']): m.put(a, ding([2093], .14, 14), .16)
    for i in range(8): m.E(1.4+i*.5, 'fall_coin1', .2, .4, pitch=1+.04*i)
    m.E(T['stuck']+1.2, 'crow1', .2, .6, fo=.2); m.steps(T['sw1'], T['sw1']+.6, .13, .26); m.E(T['jam'], 'bass_buzzer', .3, .5, .1); m.E(T['jam']+.05, 'sp_paper', .5, .5); m.steps(T['sw2'], T['sw2']+.7, .13, .26); m.E(T['shut_'], 'put_heavy_box', .6); m.E(T['shut_']+.05, 'loser', .3, .6, fo=.2); m.steps(T['sw3'], T['sw3']+.6, .2, .2)
    m.E(T['lapse'], 'clock_ticking', .3, 2.4, 0, pitch=2.2, loop=True); m.E(T['turn'], 'sp_glock', .4); m.E(T['pay'], 'rustle_of_clothes', .5, .75) ; m.E(T['none'], 'surprise', .5, .6); m.E(T['stare'], 'foreboding1', .3, .9, fo=.3); m.steps(T['gran'], T['coins']-.2, .24, .14, .3); [m.E(T['coins']+i*.22, 'fall_coin1', .24, .3, pitch=1+.05*i) for i in range(8)]; m.E(T['joy'], 'sp_coin', .5); m.E(T['joy']+.05, 'short_clap4', .3, 1.2, fo=.4); m.E(T['joy']+.05, 'sp_glock', .4)
if __name__ == '__main__': main(paint, sound, DUR)
