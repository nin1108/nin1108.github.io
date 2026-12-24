"""27. 植木ばち: 天井を突き抜けて、上の階へ"""
from kit import *
DUR = 20.0; man, gal = P_(HERO, scale=1.42), P_(GIRL, 'w', 28, scale=1.36); FH = 860            # 1 階ぶんの高さ
F1, F2, F3 = FL, FL-FH, FL-2*FH; PX = 540
T = dict(water=.5, wait=1.7, sing=2.6, sleep=4.0, sprout=5.0, grow=5.9, ceil=6.7, burst_=7.0, up2=7.4, tea=7.7, bloom=8.6, peek=9.7, hi=10.6, roof=11.6, sky=12.6, bird_=13.2, meet=14.4, share=15.2, seed=17.0, drop=17.6, end=18.8)
def ht(t): return seg(t, (T['sprout'], 0), (T['sprout']+.4, 90, back), (T['grow'], 100), (T['ceil'], 690, lambda k: k*k), (T['burst_'], 700), (T['burst_']+.5, 1290, out), (T['roof']-.3, 1330), (T['roof'], 1560), (T['roof']+1.1, 2900, inout))
def brk(c, x, y, w, k): 
    """突き破った床のふち"""
    [poly(c, [(x+d*w, y-10), (x+d*(w-34), y-26-20*(i % 2)), (x+d*(w-6), y+44)], 0xFFC9B08A) for d in (-1, 1) for i in range(2)] if k > 0 else None
def houses(c, t, n):
    c.drawRect(skia.Rect.MakeLTRB(-1500, -6000, 2600, F3-1400), P(mixc(0xFF6FBFE8, 0xFF141B45, n))); grad(c, F3-1401, FL+96, mixc(0xFF6FBFE8, 0xFF141B45, n), mixc(0xFFE4F5FA, 0xFF3C4A88, n), -1500, 2600); [cloud_(c, x+24*math.sin(t*.5+i), y, s, mixc(WHITE, 0xFF5A659C, n)) for i, (x, y, s) in enumerate(((60, F3-200, 1.7), (1000, F3-420, 2.), (300, F3-900, 2.2), (900, F3-1150, 1.8), (-160, F2, 1.6), (1260, F2-300, 1.7)))]
    lv = [(F1, 0xFFFBEBD6, 0xFFD3AE82), (F2, 0xFFE4EDF6, 0xFFC4B0D0)]
    for i, (y, wl, fl) in enumerate(lv):
        rect(c, 20, y-FH+40, 1040, FH-20, mixc(wl, 0xFF3F4872, n*.9 if i == 0 or t < T['burst_'] else n*.55)); rect(c, 20, y-36, 1040, 60 if i else 140, mixc(fl, 0xFF4A435C, n*.8)); rect(c, 20, y+20 if i else y+60, 1040, 30, 0xFF9A7E6A)
    [rect(c, x, F2-FH+20, 34, 2*FH+70, 0xFFB98F78) for x in (-10, 1054)]; poly(c, [(-70, F2-FH+44), (540, F2-FH-230), (1150, F2-FH+44)], 0xFFC9603F); poly(c, [(-70, F2-FH+44), (1150, F2-FH+44)], 0xFFA84E33, stroke=20, close=False); rect(c, -1500, FL+90, 4100, 1700, mixc(0xFF8CC56A, 0xFF2F5548, n)); rect(c, -1500, FL+90, 4100, 14, mixc(0xFF76AD57, 0xFF26463C, n))
    wind(c, 120, F1-620, 230, 270, n, t); wind(c, 760, F2-630, 230, 270, n, t); lampst(c, 960, F1, 0); pic(c, 230, F2-520, 150, 180, 0xFFF6E3EC); heart(c, 230, F2-520, 1.3)
def stem(c, t, h):
    if h <= 0: return
    y0 = F1-118; N = max(3, int(h/26)); X = lambda y: PX+34*math.sin(y*.0072)*min(1, y/300)+4*math.sin(t*2+y*.01)*min(1, h/400); q = skia.Path(); q.moveTo(PX, y0); pts = [(X(h*i/N), y0-h*i/N) for i in range(N+1)]; [q.lineTo(*p) for p in pts]; W0 = 12+20*min(1, h/900); c.drawPath(q, P(0xFF3F8A4C, stroke=W0)); c.drawPath(q, P(0xFF5FB068, stroke=W0*.45))
    for i in range(int(h//120)+(1 if h < 120 else 0)):
        y = 60+i*120; g = clamp((h-y)/110) if h > 120 else clamp(h/90); d = 1 if i % 2 else -1
        if g > 0: 
            for dd in ((d,) if h > 120 else (-1, 1)):
                with at(c, X(y), y0-min(y, h-6), g*(1. if h > 120 else .55), dd*(58+6*math.sin(t*2+i))): c.drawOval(skia.Rect.MakeLTRB(-34, -150, 34, 0), P((0xFF5FB068, 0xFF4E9A57)[i % 2])); poly(c, [(0, -8), (0, -128)], 0xFF3F8A4C, stroke=5, close=False)
    return pts[-1]
def flower(c, x, y, k, t, s=1.):
    if k <= 0: return
    with at(c, x, y, max(.01, k)*s, 6*math.sin(t*2)): [(c.save(), c.rotate(i*45), c.drawOval(skia.Rect.MakeLTRB(-32, -118, 32, -20), P((0xFFF49AB4, 0xFFFBB9CB)[i % 2])), c.restore()) for i in range(8)]; circ(c, 0, 0, 42, GOLD); [c.drawArc(skia.Rect.MakeLTRB(d*15-8, -10, d*15+8, 6), 190, 160, False, P(INK, stroke=5)) for d in (-1, 1)]; c.drawArc(skia.Rect.MakeLTRB(-9, 2, 9, 18), 20, 140, False, P(INK, stroke=4))
def pot(c, x, y): shadow(c, x-70, x+70, y); poly(c, [(x-66, y-112), (x+66, y-112), (x+48, y), (x-48, y)], 0xFFD9835A); rect(c, x-74, y-126, 148, 34, 0xFFC97048, r=8); c.drawOval(skia.Rect.MakeLTRB(x-60, y-132, x+60, y-114), P(0xFF6B4A35))
def can(c, h, tl):
    with at(c, h[0]+36, h[1]+26, .9, tl): rect(c, -44, -44, 80, 84, 0xFF3F8FBF, r=12); poly(c, [(36, 10), (104, -40), (112, -28), (40, 30)], 0xFF3F8FBF); c.drawArc(skia.Rect.MakeLTRB(-62, -40, 0, 36), 90, 180, False, P(0xFF2F739C, stroke=10)); c.drawOval(skia.Rect.MakeLTRB(96, -52, 122, -18), P(0xFF2F739C))
def paint(c, t):
    n = inout(prog(t, T['sleep']-.2, .6))*(1-inout(prog(t, T['bloom']+.2, .8))); v = camk(t, (0, (540, 1030, 1.04)), (T['sprout']-.3, (540, 1200, 1.5), .5), (T['grow']+.2, (540, 1000, 1.04), .4), (T['burst_']-.1, (540, 660, .8), .5), (T['tea']+.2, (540, F2-360, 1.04), .4), (T['peek']+.3, (540, F2+120, .88), .5), (T['roof']-.1, (540, F2-300, .6), .4), (T['sky'], (540, F3-560, .9), .8), (T['meet']-.3, (540, F2+20, .62), .6), (T['share'], (540, 1030, 1.02), .7), (T['drop']-.2, (540, 1200, 1.5), .4), (T['end']-.1, (540, 1030, 1.04), .5))
    with view(c, v, shake(t, (T['burst_'], 26), (T['roof'], 22))+(4*math.sin(t*50) if on(t, T['grow']+.2, T['burst_']) or on(t, T['roof'], T['roof']+1) else 0)):
        houses(c, t, n); reset = t > T['end']-.05; h = ht(t) if not reset else 0
        # 上の階の部屋
        gx = seg(t, (0, 810), (T['peek'], 810), (T['peek']+.3, 720), (T['roof']+.4, 720), (T['roof']+.8, 1160)) if t < T['meet']-.2 else 1300; gsit = t < T['peek']-.1; 
        if t < T['meet']-.2: 
            stool(c, 800, F2+6, 0xFFB08CC0); tbl(c, 975, F2+6, 150, 210, 0xFFB08CC0); 
            if t < T['roof']+.8: wg = fig(c, gal, gx, F2+8, A_(t, *GACT)); h_ = wg['a1h']; (cup(c, h_[0]-4, h_[1]-4, t) if t < T['tea']-.3 else None); mark(c, '!!', wg['head'][0]+50, wg['head'][1]-80, t, T['burst_']+.05, WHITE if n > .4 else INK, .7, 140)
        else: stool(c, 800, F2+6, 0xFFB08CC0); tbl(c, 975, F2+6, 150, 210, 0xFFB08CC0)
        if reset: wg = fig(c, gal, 810, F2+8, A_(t-DUR, *GACT)); cup(c, wg['a1h'][0]-4, wg['a1h'][1]-4, t)
        for y, a in ((F2, T['burst_']), (F2-FH+20, T['roof'])):
            if t > a and not reset: brk(c, PX, y, 74, 1); puff(c, PX, y-20, t, a, 2.2, 0xFFE9DCC8); [rect(c, PX+(i-3)*60*(1+(t-a)*2), y-40-400*(t-a)+900*(t-a)**2, 26, 20, 0xFFC9B08A, r=4) for i in range(7)] if t < a+.9 else None
        pot(c, PX, F1+34); tip = stem(c, t, h)
        if tip and t > T['bloom']-.1 and t < T['roof']-.2: flower(c, tip[0], tip[1], back(prog(t, T['bloom'], .3)), t, 1.15); lines(c, tip[0], tip[1], 14, 160, 210, GOLD, back(prog(t, T['bloom']+.1, .15)), 0, 360, 10, 1-prog(t, T['bloom']+.7, .4)) if on(t, T['bloom']+.1, T['bloom']+1.1) else None
        if tip and t > T['roof']+.8 and not reset:
            flower(c, tip[0], tip[1], back(prog(t, T['sky']-.1, .35)), t, 2.3); [flower(c, PX+dx, F1-118-dy, back(prog(t, T['sky']+.1+i*.1, .3)), t+i, .75) for i, (dx, dy) in enumerate(((-150, 2560), (170, 2360), (-160, 2120), (150, 1960), (-130, 700), (140, 1300)))]
            if on(t, T['sky'], T['share']+.5): [bird(c, lerp(-300 if i % 2 else 1400, x, inout(prog(t, T['bird_']-.4+i*.12, .5))), lerp(F3-1000, y, inout(prog(t, T['bird_']-.4+i*.12, .5))), 1 if i % 2 else -1, t+i, 1.3, 1 if t < T['bird_']+.1+i*.12 else 0, CONF[(i+1) % 5]) for i, (x, y) in enumerate(((420, F3-250), (690, F3-470), (380, F3-20)))]; hearts(c, 540, F3-900, t, T['bird_'], T['meet'], .2, 300)
        # 主人公
        mx = seg(t, (0, 330), (T['sleep']-.1, 330), (T['sleep'], 300), (T['peek']+.4, 330), (T['share'], 330)); lie = on(t, T['sleep'], T['burst_']+.05); w = fig(c, man, mx, F1+34, A_(t, *ACT) if not reset else A_(0, *ACT))
        if t < T['wait'] or t > T['end']-.4: tl = 26*inout(prog(t, .3, .3)) if t < T['wait'] else 26*inout(prog(t, T['end']-.2, .3)); can(c, w['a1h'], tl); ([poly(c, [(w['a1h'][0]+146+i*7, w['a1h'][1]+60+((t*420+i*37) % 90)), (w['a1h'][0]+148+i*7, w['a1h'][1]+78+((t*420+i*37) % 90))], 0xFF6FC0E4, stroke=6, close=False) for i in range(4)] if t < T['wait']-.1 or t > T['end']+.1 else None)
        mark(c, '…', w['head'][0]+80, w['head'][1]-60, t, T['wait']+.1, INK, .75, 130)
        if on(t, T['sing'], T['sleep']-.1): [note(c, w['head'][0]+90+i*50, w['head'][1]-20-80*((t*.9+i*.35) % 1), 1.3, 1-((t*.9+i*.35) % 1), (HERO, 0xFF3F9A7A, 0xFF3F8FBF)[i]) for i in range(3)]
        if lie and t > T['sleep']+.3: zz(c, w['head'][0]+20, w['head'][1]-70, t, WHITE, .9)
        mark(c, '!!', w['head'][0]+60, w['head'][1]-80, t, T['burst_']+.1, WHITE, .6, 140)
        # 穴ごしのあいさつ → 下りてきて一緒に
        if t > T['meet']+.0 and not reset:
            q = inout(prog(t, T['meet'], .75)); gy = lerp(F2, F1+34, q); dn = q < 1; gx2 = lerp(660, 740, prog(t, T['meet']+.75, .2)); wg = fig(c, gal, gx2 if not dn else 640, gy, ps(-1, torso=4, a1=(150, 170), a2=(130, 160), l1=(40, -40), l2=(20, -60)) if dn else A_(t, (0, ps(-1, torso=0, a1=(60, 110))), (T['share'], lambda z: ps(-1, torso=0, head=4*math.sin(z*5), a1=(60, 130+5*math.sin(z*5)), a2=(-10, 0)), .2, inout), (T['seed'], ps(-1, torso=-4, head=-16, a1=(40, 70)), .2, inout), (T['drop']+.4, ps(-1, torso=-8, a1=(140, 165), a2=(-130, -160)), .15, back)), g=F1+34 if not dn else False)
            hearts(c, 540, F1-460, t, T['share'], T['seed'], .22, 120); 
            if on(t, T['share']+.1, T['seed']+.1): [cup(c, ww['a1h'][0]+f*8, ww['a1h'][1]-6, t) for ww, f in ((wg, -1), (w, 1))]
        if on(t, T['seed'], T['end']):                          # 花から落ちた種
            q = prog(t, T['seed'], T['drop']-T['seed']); y = lerp(F1-900, F1-120, q); (c.drawOval(skia.Rect.MakeLTRB(PX+60*math.sin(q*9)*(1-q)-15, y-22, PX+60*math.sin(q*9)*(1-q)+15, y+8), P(0xFF8A5A3A)) if q < 1 else None)
            if t > T['drop']: spark4(c, PX, F1-150, 60*pulse(t, T['drop'], T['drop']+.6), GOLD)
    flash(c, t, T['end'], .5)
def cup(c, x, y, t): rect(c, x-24, y-22, 44, 44, WHITE, r=10); c.drawArc(skia.Rect.MakeLTRB(x-40, y-14, x-14, y+14), 90, 180, False, P(WHITE, stroke=7)); [poly(c, [(x-10+i*16, y-34), (x-14+i*16+5*math.sin(t*6+i), y-52), (x-8+i*16, y-68)], WHITE, a=.6, stroke=5, close=False) for i in (0, 1)]
LIE_ = ps(1, torso=30, head=30, a1=(60, 110), a2=(50, 100), l1=(125, 47), l2=(120, 52))
ACT = [(0, ps(1, torso=10, head=10, a1=(66, 92))), (T['wait'], ps(1, torso=30, head=14, a1=(-20, 0), a2=(-30, -10), l1=(16, -6), l2=(-4, -14)), .25, inout), (T['sing'], lambda q: ps(1, torso=-6+8*math.sin(q*6), head=-8, a1=(100+30*math.sin(q*6), 150), a2=(-60, -100+20*math.sin(q*6)), l1=(12, 0), l2=(-12, -6)), .2, inout), (T['sleep'], LIE_, .3, inout), (T['burst_']+.05, ps(1, torso=-14, head=-14, a1=(130, 165), a2=(-120, -160), l1=(30, 0), l2=(-20, -30)), .1, back), (T['bloom'], ps(1, torso=-6, head=-30, a1=(30, 60)), .25, inout), (T['peek']+.4, lambda q: ps(1, torso=-6, head=-30, a1=(150, 168+14*math.sin(q*15)), a2=(-10, 0)), .2, inout), (T['roof'], ps(1, torso=-10, head=-34, a1=(110, 150), a2=(-100, -140)), .12, back), (T['meet'], ps(1, torso=-4, head=-26, a1=(120, 130)), .2, inout), (T['share'], lambda q: ps(1, torso=0, head=4*math.sin(q*5+1), a1=(60, 130+5*math.sin(q*5)), a2=(-10, 0)), .2, inout), (T['seed'], ps(1, torso=-4, head=-16, a1=(40, 70)), .2, inout), (T['drop']+.4, ps(1, torso=-8, a1=(140, 165), a2=(-130, -160)), .15, back), (T['end']-.35, ps(1, torso=10, head=10, a1=(66, 92)), .25, inout)]
GACT = [(0, lambda q: ps(1, torso=0, head=4, a1=(56, 130+4*math.sin(q*3)), **SIT_)), (T['burst_']+.05, ps(-1, torso=-16, head=-6, a1=(130, 165), a2=(-120, -160), l1=(86, 4), l2=(78, -4)), .1, back), (T['bloom'], ps(-1, torso=4, head=-6, a1=(70, 110), a2=(50, 100), l1=(86, 4), l2=(78, -4)), .25, inout), (T['peek']-.1, lambda q: wk(-q*2, -1, .7), .15, inout), (T['peek']+.3, ps(-1, torso=60, head=0, a1=(60, 50), a2=(-30, 0), l1=(50, -30), l2=(10, -50)), .2, inout), (T['hi'], lambda q: ps(-1, torso=56, head=0, a1=(70, 90+20*math.sin(q*15)), a2=(-30, 0), l1=(50, -30), l2=(10, -50)), .15, inout), (T['roof'], ps(-1, torso=-10, head=-30, a1=(120, 160), a2=(-110, -150)), .12, back), (T['roof']+.4, lambda q: wk(q*2.4, 1), .1, inout)]
def sound(m):
    m.M('moguranooyako', 0, T['sleep'], 2, .95, .1, .3); m.M('moguranooyako', T['bloom']-.1, T['roof'], 20, .95, .2, .1); m.M('tanoshiibouken', T['roof']+.2, T['meet'], 5, 1.1, .1, .3); m.M('hidamari', T['meet']+.2, DUR, 0, 1.05, .3, .4)
    m.E(.4, 'pour_water_cup', .3, 1.1, fo=.2); m.E(T['wait']+.1, 'by_chance', .16); [m.put(T['sing']+i*.17, ding([[523, 659, 784, 880, 784, 659, 587, 523][i]], .2, 6), .2) for i in range(8)]; m.E(T['sleep']+.1, 'insects_sing_in_fall1', .1, 4.2, 6, fi=.3, fo=.4); m.E(T['sleep']+.3, 'snoring', .16, .7); m.E(T['sprout'], 'poyo', .4, pitch=1.3); m.E(T['sprout']+.05, 'sp_glock', .3)
    m.put(T['grow'], sweep(200, 900, .9), .2); m.E(T['burst_'], 'hit_house_wall1', .9); m.E(T['burst_'], 'put_heavy_box', .7); m.E(T['burst_']+.05, 'surprise', .4, .6); m.E(T['bloom'], 'sp_celesta', .4); m.E(T['peek'], 'by_chance', .2); m.E(T['hi'], 'poyo', .24); m.E(T['hi']+.3, 'poyo', .2, pitch=1.2); m.put(T['roof']-.3, sweep(200, 700, .3), .2); m.E(T['roof'], 'hit_house_wall1', .9); m.E(T['roof'], 'large_drum1', .4, 1.); m.put(T['roof']+.1, sweep(300, 1500, 1.1), .14); m.E(T['sky'], 'TTL_Star', .24, 1., fo=.4)
    m.E(T['bird_'], 'sparrows', .2, 1.2, fo=.3); m.put(T['meet'], sweep(1300, 500, .7), .12); m.E(T['meet']+.75, 'stamp', .24, .2); m.E(T['share']+.1, 'put_cup_on_table', .3); m.put(T['seed'], sweep(1600, 600, .6), .08); m.E(T['drop'], 'poyo', .3, pitch=1.5); m.E(T['drop']+.02, 'sp_glock', .4); m.E(T['end']-.0, 'pour_water_cup', .2, 1.0, fo=.2)
if __name__ == '__main__': main(paint, sound, DUR)
