"""10. 自動ドア: なぜか自分だけ開かない"""
from kit import *
DUR = 19.0; man = P_(HERO, scale=1.5); CX = 640; DW, DH = 520, 760; O = .4
T = dict(bump=1.0, wave=1.9, jump=2.7, g1=3.6, g2=4.7, try1=5.0, d1=6.0, try2=6.7, p1=7.5, pout=8.6, idea=9.2, crawl=9.8, open_=10.7, inn=11.4, joy=11.9, buy=12.4, out_=13.2, stuck=13.7, night=14.6, off=15.6, pig=16.6, free=17.5, end=18.4)
def dop(t):
    """開き具合"""
    k = 0
    for a, b in ((T['g1'], T['g1']+1.25), (T['d1'], T['d1']+.75), (T['p1'], T['p1']+1.0), (T['open_'], T['inn']+.3), (T['pig'], T['free']+.6)): k = max(k, inout(prog(t, a, .25))*(1-inout(prog(t, b-.2, .2))))
    return k
def nite(t): return inout(prog(t, T['night'], .8))*(1-inout(prog(t, T['end']-.5, .7)))
def shop(c, t):
    n = nite(t); lights = 1 if t < T['off'] or t > T['end']-.1 else .15; c.drawRect(skia.Rect.MakeLTRB(-600, -900, 1700, GT), P(mixc(0xFFBFE3F2, 0xFF1C2450, n))); rect(c, -200, 330, 1500, GT-330, mixc(0xFFF1E3CC, 0xFF6A6488, n)); 
    for i in range(11): q = skia.Path(); x = -200+i*140; q.addRoundRect(skia.Rect.MakeXYWH(x, 470, 140, 110), 0, 0); c.drawPath(q, P(mixc((0xFF3F9A7A, WHITE)[i % 2], 0xFF2A3560, n*.55))); circ(c, x+70, 580, 70, mixc((0xFF3F9A7A, WHITE)[i % 2], 0xFF2A3560, n*.55))
    rect(c, -200, 330, 1500, 144, mixc(0xFF3F9A7A, 0xFF20404F, n*.7)); cart(c, CX, 408, .9, WHITE if lights == 1 else 0xFF7A8AA0)
    y0 = GT-DH; ins = mixc(0xFF2A3050, 0xFFFFF6DC, lights if n > 0 else 1); rect(c, CX-DW/2, y0, DW, DH, ins); [(rect(c, CX-DW/2+20, y0+170+i*180, DW-40, 14, mixc(0xFF4A5070, 0xFFC9B08A, lights if n else 1)), [rect(c, CX-DW/2+34+j*66, y0+108+i*180, 46, 62, mixc(CONF[(i+j) % 5], 0xFF2A3050, .75*(1-lights) if n else 0), r=8) for j in range(7)]) for i in range(3)]
    rect(c, 60, y0+150, 260, 470, mixc(0xFFD5EEF6, 0xFF2A3560, n*.7), r=8); rect(c, 60, y0+150, 260, 470, 0xFF8E9AA6, r=8, stroke=12); [poly(c, [(100+i*50, y0+400), (200+i*50, y0+200)], WHITE, stroke=10, close=False, a=.6) for i in range(2)]; ground(c, mixc(0xFFC9C3B8, 0xFF3F4468, n)); rect(c, CX-DW/2-30, GT+6, DW+60, 40, mixc(0xFF8E8A80, 0xFF2F3458, n), r=8)
    [rect(c, -500+i*320, GT+190, 160, 14, WHITE, r=5, a=.5) for i in range(8)]
def cart(c, x, y, s, col):
    with at(c, x, y, s): poly(c, [(-70, -46), (-44, -46), (-24, 20), (50, 20)], col, stroke=12, close=False); poly(c, [(-40, -30), (66, -30), (50, 6), (-28, 6)], col); [circ(c, dx, 42, 12, col) for dx in (-14, 40)]
def glass(c, t):
    k = dop(t); y0 = GT-DH; w = DW/2; n = nite(t); c.save(); c.clipRect(skia.Rect.MakeLTRB(CX-DW/2, y0, CX+DW/2, GT))
    for d in (-1, 1): x = CX-w-k*w*.92 if d < 0 else CX+k*w*.92; rect(c, x, y0, w, DH, mixc(0xFFBFE6F2, 0xFF5A6AA0, n*.6), a=.42); rect(c, x+6, y0+6, w-12, DH-12, 0xFF8E9AA6, stroke=14); poly(c, [(x+50, y0+420), (x+150, y0+200)], WHITE, stroke=12, close=False, a=.7); poly(c, [(x+90, y0+470), (x+190, y0+250)], WHITE, stroke=7, close=False, a=.7)
    c.restore(); rect(c, CX-DW/2-16, y0-16, DW+32, 20, 0xFF8E9AA6, r=6); rect(c, CX-50, y0-50, 100, 40, INK, r=12); on_ = k > .05; circ(c, CX, y0-30, 11, 0xFF7FE8A0 if on_ else 0xFFE8493A); glow(c, CX, y0-30, 60, 0xFF7FE8A0 if on_ else 0xFFE8493A, .5)
def depth(q): return lerp(FL+70, GT-30, q)
def paint(c, t0):
    t = t0-O; v = camk(t, (-1, (540, 1000, 1.06)), (T['bump']-.05, (560, 1040, 1.24), .2), (T['g1']-.1, (540, 1000, 1.06), .3), (T['crawl'], (560, 1080, 1.16), .4), (T['out_'], (600, 1040, 1.24), .4), (T['night'], (560, 1010, 1.1), .6), (T['free'], (540, 1000, 1.06), .4))
    with view(c, v, shake(t, (T['bump'], 14), (T['try1']+.35, 14), (T['try2']+.35, 14), (T['stuck'], 12))):
        shop(c, t)
        # 店の中にいるとき
        gr = P_(0xFFB0568F, 'f', 80, scale=1.36, old=.7); inside = on(t, T['inn'], T['free'])
        if on(t, T['g1']+.55, T['g1']+1.4): fig(c, gr(scale=1.24), CX+20, GT-20, wk(t*1.6, 1, .7), g=None)
        if on(t, T['d1']+.45, T['d1']+1.0): dog(c, CX+60, GT-14, 1, t, 'stand', .95, 2)
        if on(t, T['p1']+.6, T['pout']+.0): bird(c, CX+30, GT-16, 1, t, 1.2, bob=math.sin(t*14))
        if inside: man_in(c, t)
        glass(c, t); k = nite(t)
        # おばあさん、犬、ハトは通れる
        if on(t, T['g1']-1.0, T['g1']+.55): q = prog(t, T['g1']-.05, .6); x = seg(t, (T['g1']-1.0, 1260), (T['g1']-.05, CX+90), (T['g1']+.55, CX+30)); fig(c, gr, x, lerp(FL+60, GT, q), wk(-t*1.8, -1, .8, a1=(30, 40)))
        if on(t, T['d1']-.9, T['d1']+.45): x = seg(t, (T['d1']-.9, 1300), (T['d1'], CX+110), (T['d1']+.45, CX+60)); q = prog(t, T['d1'], .45); dog(c, x, lerp(FL+90, GT, q), -1, t, 'run' if t < T['d1'] else 'stand', 1.05, 2)
        if on(t, T['p1']-1.0, T['p1']+.6): x = seg(t, (T['p1']-1.0, 1180), (T['p1'], CX+70), (T['p1']+.6, CX+30)); bird(c, x, lerp(FL+100, GT, prog(t, T['p1'], .6)), -1, t, 1.4, bob=math.sin(t*16))
        if on(t, T['pig']-.9, T['pig']+1.6): x = seg(t, (T['pig']-.9, 60), (T['pig'], CX-90), (T['pig']+.9, CX-90), (T['pig']+1.6, -100)); fly = t > T['pig']+.9; bird(c, x, FL+110-(700*(t-T['pig']-.9) if fly else 0), 1 if not fly else -1, t, 1.4, fly=1 if fly else 0, bob=math.sin(t*16))
        if not inside:
            x, y, p = mpos(t); w = fig(c, man, x, y-hop(t, T['jump'], .28, 150)-hop(t, T['jump']+.34, .28, 170), p, g=y if on(t, T['jump'], T['jump']+.7) else None)
            for a in (T['bump'], T['try1']+.35, T['try2']+.35): impact(c, CX+(-30 if a == T['bump'] else 0), FL-440, t, a, 70, INK, .35, 12); (dizzy(c, w['head'][0], w['head'][1]-70, t, 1.) if on(t, a+.05, a+.55) else None)
            if on(t, T['wave'], T['jump']): hx, hy = w['a1h']; [c.drawArc(skia.Rect.MakeLTRB(hx-50-24*i, hy-50-24*i, hx+50+24*i, hy+50+24*i), a0, 50, False, P(INK, .5, 7)) for i in range(2) for a0 in (155, -25)]
            mark(c, '!?', x+100, 820, t, T['g1']+.2, INK, .6, 140); mark(c, '!?', x+110, 820, t, T['d1']+.25, INK, .5, 140); mark(c, '…', x+60, 760, t, T['pout']+.0, INK, .55, 150)
            if on(t, T['idea'], T['crawl']-.05): k_ = pulse(t, T['idea'], T['crawl']-.05); bx, by = w['head'][0]+190, w['head'][1]-170; idea(c, bx, by, k_, w, t)
            if on(t, T['crawl']-.0, T['inn']): [note(c, w['head'][0]+60*i, w['head'][1]-100-70*((t+i*.4) % 1), 1.1, 1-((t+i*.4) % 1)) for i in (0, 1)]
        if on(t, T['joy'], T['buy']): lines(c, CX, FL-420, 14, 230, 290, GOLD, back(prog(t, T['joy'], .15)), 180, 360, 12)
        if on(t, T['stuck'], T['stuck']+.4): impact(c, CX+20, FL-420, t, T['stuck'], 60, INK, .35, 12)
        dim(c, .3*nite(t)*(1-dop(t)*.6), 0xFF10163A)
        if nite(t) > .5: circ(c, 180, 200, 60, 0xFFFFF3C4, nite(t))
def idea(c, bx, by, k, w, t):
    with bub(c, bx, by, k, w['head'][0]+30, w['head'][1]-50, 180, 130): dog(c, -10, 88, 1, t, 'stand', .8, 2, g=False)
def man_in(c, t):
    """ガラスの向こう (店の中)"""
    x = seg(t, (T['inn'], CX-10), (T['joy'], CX), (T['buy'], CX), (T['buy']+.3, CX+300), (T['buy']+.5, CX+300), (T['out_'], CX+300), (T['stuck']-.05, CX+30), (T['free']-.0, CX+20)); sm = man(scale=1.36); c.save(); c.clipRect(skia.Rect.MakeLTRB(CX-DW/2, 0, CX+DW/2, GT))
    if t < T['stuck']: w = fig(c, sm, x, GT-14-hop(t, T['joy'], .3, 60), A_(t, (0, ps(1, **CRAWL)), (T['inn']+.1, ps(1, torso=0), .2, inout), (T['joy'], ps(1, torso=-8, a1=(150, 172), a2=(-150, -172)), .1, back), (T['buy']-.1, lambda q: wk(q*2, 1), .1, inout), (T['out_'], lambda q: wk(q*2, -1, 1, a1=(30, 60)), 0, out))); (bagb(c, w['a1h']) if t > T['out_'] else None)
    else:                                                      # ガラスに張りつく
        sl = 16*prog(t, T['stuck'], 2.6); up_ = on(t, T['pig']-.3, T['free']); w = front(c, CX+20, GT-14+sl*.3, HERO, .98, 'm', a1=(112, 158) if t < T['off'] else (104, 150), a2=(112, 158) if t < T['off'] else (104, 150), eye='wide' if t < T['night'] or up_ else 'half', look=(-1, 1) if up_ else (0, 0), head=0 if t < T['night'] else 8); [circ(c, *w[h], 24, mixc(HERO, WHITE, .35)) for h in ('a1h', 'a2h')]; circ(c, w['head'][0], w['head'][1]+22, 13, mixc(HERO, WHITE, .4)); bagb(c, (CX-110, GT-110)); 
        if on(t, T['night'], T['pig']): q = (t*1.2) % 1; tear(c, w['head'][0]+22, w['head'][1]+30+50*q, 1.1, 1-q)
        if on(t, T['stuck']+.1, T['pig']): q = (t*.8) % 1; c.drawOval(skia.Rect.MakeLTRB(w['head'][0]-60*q-10, w['head'][1]+10-30*q, w['head'][0]+60*q+10, w['head'][1]+30+30*q), P(WHITE, .5*(1-q)))
    c.restore()
def bagb(c, h): poly(c, [(h[0]-46, h[1]+30), (h[0]+46, h[1]+30), (h[0]+40, h[1]+120), (h[0]-40, h[1]+120)], WHITE); c.drawArc(skia.Rect.MakeLTRB(h[0]-24, h[1], h[0]+24, h[1]+60), 180, 180, False, P(WHITE, stroke=8)); heart(c, h[0], h[1]+78, .7, 0xFF3F9A7A)
def mpos(t):
    bx = CX-10
    x = seg(t, (-O, -90), (T['bump'], bx-60), (T['bump']+.12, bx-170, out), (T['wave'], bx-120), (T['g1']-.6, bx-120), (T['g1']-.2, 240), (T['try1'], 240), (T['try1']+.35, bx), (T['try1']+.5, bx-150, out), (T['d1']-.3, 230), (T['try2'], 230), (T['try2']+.35, bx), (T['try2']+.5, bx-150, out), (T['p1']-.3, 210), (T['crawl']-.2, 210), (T['open_'], bx-160), (T['inn'], bx)) if t < T['free'] else seg(t, (T['free'], CX), (T['end']+.15, -170))
    near = max(pulse(t, T['bump']-.4, T['bump']+.3, .4, .2), pulse(t, T['try1']+.1, T['try1']+.6, .25, .2), pulse(t, T['try2']+.1, T['try2']+.6, .25, .2)); y = lerp(FL+70, GT+30, min(1, near)); 
    if t > T['open_']: y = lerp(FL+70, GT-4, prog(t, T['open_'], T['inn']-T['open_']))
    if t > T['free']: y = lerp(GT, FL+80, prog(t, T['free'], .4))
    return x, y, A_(t, *ACT)
ACT = [(-9, lambda q: wk(mx_(q), 1)), (T['bump'], ps(1, torso=-22, head=-24, a1=(120, 160), a2=(-100, -140), l1=(40, 10), l2=(-10, -10)), .06, out), (T['bump']+.35, lambda q: ps(1, torso=2, m1=(20, -10), a2=(-10, 0)), .15, inout), (T['wave'], lambda q: ps(1, torso=0, head=-14, a1=(150, 168+26*math.sin(q*16)), a2=(-10, 0)), .12, inout), (T['jump'], ps(1, torso=-4, head=-10, a1=(160, 176), a2=(-160, -176), l1=(14, -10), l2=(-14, -40)), .1, out), (T['jump']+.7, lambda q: wk(-q*1.8, -1), .1, inout), (T['g1']-.2, ps(1, torso=4, head=0, a1=(14, 30)), .15, inout), (T['g1']+.2, ps(1, torso=-8, a1=(60, 110), a2=(-40, 0)), .1, back),
    (T['try1'], lambda q: rn(q*3, 1), .06, inout), (T['try1']+.35, ps(1, torso=-22, head=-24, a1=(120, 160), a2=(-100, -140), l1=(40, 10), l2=(-10, -10)), .05, out), (T['try1']+.7, lambda q: wk(-q*1.8, -1), .1, inout), (T['d1']-.3, ps(1, torso=6, a1=(10, 20)), .15, inout), (T['d1']+.25, ps(1, torso=-8, a1=(60, 110), a2=(-40, 0)), .1, back), (T['try2'], lambda q: rn(q*3, 1), .06, inout), (T['try2']+.35, ps(1, torso=-22, head=-24, a1=(120, 160), a2=(-100, -140), l1=(40, 10), l2=(-10, -10)), .05, out), (T['try2']+.7, lambda q: wk(-q*1.8, -1), .1, inout),
    (T['p1']-.3, ps(1, torso=10, head=12, a1=(8, 10)), .2, inout), (T['pout'], ps(1, torso=14, head=22, a1=(6, 4)), .2, inout), (T['idea'], ps(1, torso=-4, head=-10, a1=(110, 176)), .12, back), (T['crawl']-.2, lambda q: ps(1, torso=80+4*math.sin(q*14), head=-50, a1=(80+20*math.sin(q*12)-80+8, 4), a2=(8-20*math.sin(q*12), 0), l1=(8+20*math.sin(q*12), -84), l2=(8-20*math.sin(q*12), -84)), .2, inout), (T['free']-.01, lambda q: rn(-q*2.6, -1, a1=(150, 170), a2=(-150, -170)), .05, out)]
def mx_(q): return seg(q, (-O, -90), (T['bump'], CX-70))/290
def sound(m):
    m.o = O; m.M('pugtoosanpo', -O, T['bump'], 8, 1.1, .05, .02); m.M('noranekonosakamori', T['g1']-.3, T['idea'], 0, .9, .1, .1); m.M('pugtoosanpo', T['crawl']-.1, T['stuck']-.02, 8, 1.1, .05, .02); m.M('nukiashisashiashi', T['night'], T['pig'], 9, .6, .4, .2); m.M('pugtoosanpo', T['free'], DUR-O, 8, 1.1, .05, .1)
    m.steps(-.3, T['bump']-.1, .28, .24, -.2)
    for a in (T['bump'], T['try1']+.35, T['try2']+.35, T['stuck']): m.E(a, 'hit_house_wall1', .5); m.E(a, 'poka', .5)
    m.E(T['wave'], 'swish1_1', .2, .3); m.E(T['wave']+.4, 'swish1_1', .2, .3); m.E(T['jump'], 'poyo', .3); m.E(T['jump']+.34, 'poyo', .3, pitch=1.15); m.E(T['jump']+.28, 'stamp', .24, .2); m.E(T['jump']+.62, 'stamp', .24, .2)
    for k, a in enumerate(('g1', 'd1', 'p1', 'open_', 'pig')): m.E(T[a]-.02, 'sp_glock', .4); m.E(T[a], 'auto_door', .4, .7, fo=.15)
    for a in (T['g1']+1.05, T['d1']+.55, T['p1']+.8, T['inn']+.1): m.E(a, 'auto_door', .25, .5, fo=.15)
    m.E(T['try1'], 'start_running', .4, .35); m.E(T['try2'], 'start_running', .4, .35); m.E(T['d1']-.4, 'maltese_dog1', .3, pan=.3); m.E(T['g1']+.2, 'by_chance', .2); m.E(T['d1']+.25, 'by_chance', .2); m.E(T['pout'], 'crow1', .3, .7, fo=.2); m.E(T['idea'], 'pop_into_head1', .4, .5)
    m.E(T['joy'], 'fanfare1', .35, .7, fo=.2); m.E(T['buy']+.35, 'sp_coin', .4); m.E(T['stuck']+.5, 'idiot', .16, .6, 0, fo=.2); m.E(T['night']+.3, 'insects_sing_in_fall1', .1, 2.4, 6, fi=.4, fo=.6); m.E(T['off'], 'wall_switch1', .7, .3); m.E(T['off']+.15, 'loser', .2, .7, fo=.2); m.E(T['free'], 'start_running', .5, .9, fo=.2); m.E(T['pig']+.9, 'flapping_wings', .4, .7)
if __name__ == '__main__': main(paint, sound, DUR)
