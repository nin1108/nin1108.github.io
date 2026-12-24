"""11. カモの横断: 急いでいるのに、最後の 1 羽が"""
from kit import *
DUR = 19.6; man = P_(HERO, scale=1.42, acc=('tie',)); SW, SE = 210, 940     # 手前の歩道、向こうの歩道
T = dict(stop=.9, green=1.7, duck=1.95, cross=2.5, last=4.6, red=5.6, hand=5.9, climb=7.3, step=9.9, up=10.9, joy=11.3, clock=12.6, run=13.2, off=14.2, sit=15.2, see=16.0, quack=16.7, out=17.8)
YEL, BRN = 0xFFFFD04A, 0xFF8A6A4A
def duck(c, x, y, s, f, t, baby=1, walk=0, rot=0, up_=0, wing=0):
    col = YEL if baby else BRN; w = math.sin(t*22)*walk
    with at(c, x, y, s, rot+5*w, s*f):
        if rot == 0: shadow(c, -34, 34, 0, .7)
        [poly(c, [(d*9, -18), (d*9+d*9*w, -3), (d*9+d*9*w+13, -2)], 0xFFF08A2E, stroke=6, close=False) for d in (-1, 1)]; q = skia.Path(); q.moveTo(-58, -46); q.quadTo(-44, -12, 0, -12); q.quadTo(44, -12, 40, -46); q.quadTo(34, -66, 0, -62); q.quadTo(-34, -56, -58, -46); q.close(); c.drawPath(q, P(col)); hy = -84-(0 if baby else 22)-10*up_; capsule(c, (26, -48), (32, hy), 20, 19, P(col if baby else 0xFF6B4F36)); circ(c, 32, hy, 26 if baby else 24, col if baby else 0xFF6B4F36)
        rect(c, 50, hy-5, 26, 13, 0xFFF08A2E, r=6); circ(c, 40, hy-7, 5, INK); (circ(c, 41.5, hy-8.5, 1.8, WHITE)); q = skia.Path(); a = -30*wing*abs(math.sin(t*26)); q.moveTo(-34, -46); q.quadTo(-6, -58+a, 14, -44); q.quadTo(-4, -24, -34, -46); c.drawPath(q, P(mixc(col, INK, .16)))
def car_(c, x, y, col, s=1., driver=None, t=0):
    with at(c, x, y, s): shadow(c, -170, 170, 6, 1.4); q = skia.Path(); q.moveTo(-180, -30); q.lineTo(-172, -92); q.lineTo(-104, -100); q.lineTo(-62, -168); q.lineTo(66, -168); q.lineTo(112, -100); q.lineTo(172, -88); q.lineTo(182, -30); q.close(); c.drawPath(q, P(col)); poly(c, [(-84, -104), (-52, -152), (-4, -152), (-4, -104)], 0xFFD9EEF6); poly(c, [(10, -104), (10, -152), (58, -152), (90, -104)], 0xFFD9EEF6); (circ(c, 40, -112, 21, driver) if driver else None); [circ(c, d*104, -26, 34, INK) or circ(c, d*104, -26, 15, 0xFFC3CCD4) for d in (-1, 1)]; circ(c, -170, -70, 11, GOLD)
def street(c, t):
    grad(c, -300, GT-60, 0xFFA9DCF2, 0xFFF6FAF6, -600, 1700); city(c, t, 0, 0xFFC3D6E2, 0, n=9, y=GT-60); rect(c, -600, GT-60, 2300, 1200, 0xFF7E848E); rect(c, -600, GT-60, 2300, 46, 0xFFC9C3B8)
    [rect(c, SW+60+i*110, GT+10, 62, 250, WHITE, r=5, a=.92) for i in range(6)]
    for x0, x1 in ((-600, SW+30), (SE-30, 1700)): rect(c, x0, GT-14, x1-x0, 700, 0xFFD5CFC3); rect(c, x0 if x0 > 0 else x1-22, GT-14, 22, 700, 0xFFB5AFA3)
def signal(c, t):
    g = on(t, T['green'], T['red']) or t > T['joy']; bl = on(t, T['red']-1.1, T['red']) and int(t*7) % 2; x, y = SE+30, 620; rect(c, x-9, y, 18, GT-y+20, 0xFF6B7280); rect(c, x-66, y-190, 132, 220, INK, r=20)
    for i, (col, on_) in enumerate(((0xFFFF5A4A, not g), (0xFF5FE09A, g and not bl))): yy = y-140+i*106; cc = col if on_ else 0xFF3A3F48; (glow(c, x, yy, 110, col, .5) if on_ else None); circ(c, x, yy, 42, mixc(INK, cc, .35)); circ(c, x, yy-24, 9, cc); capsule(c, (x, yy-10), (x, yy+8), 8, 7, P(cc)); [capsule(c, (x, yy+8), (x+d*(5 if i == 0 else 14), yy+32), 6, 5, P(cc)) for d in (-1, 1)]
def paint(c, t):
    if T['off'] <= t < T['out']: return office(c, t)
    v = camk(t, (0, (540, 1040, 1.04)), (T['last'], (600, 1120, 1.26), .5), (T['hand']-.2, (540, 1040, 1.06), .3), (T['climb'], (750, 1230, 1.6), .5), (T['joy']-.05, (540, 1020, 1.04), .3), (T['clock'], (640, 960, 1.25), .3), (T['run'], (540, 1020, 1.06), .3)) if t < T['out'] else (540, 1040, 1.04)
    with view(c, v): 
        street(c, t); signal(c, t); stp = T['hand']
        for i, (x, col, dr) in enumerate(((330, 0xFF5FA8D3, WIFE), (760, 0xFFE58D3C, 0xFF6B5AA8))):                 # 止まってくれた車
            if t < T['out']: d = -1 if i == 0 else 1; q = seg(t, (T['red']-.2, 1), (stp+.35, 0, out)); xx = [-40, 1130][i]+d*900*q; car_(c, xx-(30 if i else -60), GT-20, col, .95, dr, t) if q < 1 else None; (mark(c, '!', xx, GT-260, t, stp+.3, INK, .5, 110))
        morning = t >= T['out']; mk = pulse(t, T['joy'], T['clock']-.1, .1, .1)
        for i, (col, x, kd, sc) in enumerate(((WIFE, 250, 'w', 1.), (0xFF6B5AA8, 420, 'm', 1.05), (GIRL, 590, 'f', .95))):   # 車から降りて見守る人たち
            a = T['climb']-.9+i*.12
            if a < t < T['run']+.5: k = min(1, back(prog(t, a, .25))); j = 60*abs(math.sin((t-T['joy'])*7+i))*mk; x_ = x; front(c, x_, GT-24-j, col, .92*sc*max(.01, k), kd, look=(1, .8), a1=(150, 172) if mk > .1 else (40, 150), a2=(150, 172) if mk > .1 else (40, 150), eye='happy' if t > T['joy'] else 'wide', head=3*math.sin(t*6+i))
        # カモの親子
        if t < T['out']:
            mx = seg(t, (T['duck'], -60), (T['cross'], 160), (T['last']+.2, 860), (T['last']+.6, 1000)); my = FL+90-(56 if mx > SE-40 else 0)*1; tw = t < T['last']+.7
            if t > T['duck']-.2: duck(c, mx, my, 1.5, 1 if tw else -1, t, 0, 1 if tw else 0, up_=math.sin(t*5)*.5)
            for i in range(4):
                x = mx-(110+i*78); x = min(x+max(0, t-T['last']-.6)*420, 1085+i*66) if t > T['last']+.2 else x; h = hop(t, T['last']+.7+i*.16, .25, 60); yy = FL+90-(56 if x > SE-30 else 0)-h; duck(c, x, yy, .95, 1 if t < T['last']+1.4 else -1, t+i*.1, 1, 1 if t < T['last']+1.4 else .3)
            # 最後の 1 羽
            tr = T['last']; lx = seg(t, (T['duck'], -500), (T['cross'], -290), (tr, 380), (tr+.35, 420), (tr+1.1, 420), (T['climb'], 880), (T['up']-.35, 876), (T['up'], 990)); ry = 0; rot = 0
            if on(t, tr, tr+.9): rot = 82*back(prog(t, tr, .16))*(1-prog(t, tr+.65, .25))
            ly = FL+90; 
            for a in (T['climb']+.3, T['climb']+.85, T['climb']+1.4): ry += hop(t, a, .3, 46)
            if t > T['step']: q = prog(t, T['step']+.25, .22); q2 = prog(t, T['up']-.35, .25); ry = 44*q*(1-q2)+hop(t, T['step']+.25, .22, 40)+hop(t, T['up']-.35, .25, 50)+56*q2
            if t > T['up']+.3: lx = seg(t, (T['up']+.3, 990), (T['up']+.7, 1050))
            wk_ = 1 if t < tr or tr+1. < t < T['climb'] else 0; duck(c, lx, ly-ry, .95, 1, t, 1, wk_, rot, wing=1 if on(t, T['climb']+.2, T['climb']+1.8) or t > T['up'] else 0, up_=1 if t > T['climb'] else 0)
            if on(t, tr+.05, tr+.6): puff(c, lx, ly, t, tr+.05, .7)
            if on(t, T['climb']+.2, T['step']+.2): sweat(c, lx+20, ly-90, t, 1)
            if on(t, T['climb']+1.75, T['step']): tear(c, lx+60, ly-60+30*((t*1.5) % 1), .9, 1-((t*1.5) % 1))
            if t > T['up']: hearts(c, 1010, FL-90, t, T['up'], T['up']+1.2, .25, 90, 1.)
        # 主人公
        x = seg(t, (0, -40), (T['stop'], SW-50), (T['cross']+.2, SW-50), (T['hand']-.3, SW-50), (T['hand'], 470), (T['climb']+1.9, 470), (T['step']-.1, 725), (T['clock'], 725), (T['run'], 725), (T['run']+.8, 1500)) if t < T['out'] else seg(t, (T['out'], -300), (DUR, -40))
        y = FL+30 if t < T['hand']-.3 or t > T['run'] else FL+30; w = fig(c, man, x, y-hop(t, T['joy'], .3, 80), A_(t, *ACT), g=y); brief = T['step']-.05
        if t < brief or t > T['run']+.0: h = w['a2h']; rect(c, h[0]-58, h[1], 116, 82, 0xFF6B4A33, r=13); rect(c, h[0]-24, h[1]-16, 48, 22, 0xFF6B4A33, r=9, stroke=8)
        else: q = prog(t, brief, .2); rect(c, lerp(w['a1h'][0], 880, q)-54, lerp(w['a1h'][1], FL+46, q), 108, 46, 0xFF6B4A33, r=10)
        if t < T['stop']+.3 or on(t, T['clock'], T['run']+.4): sweat(c, *w['head'], t, 2)
        if on(t, .1, T['green']-.1) or on(t, T['clock'], T['run']): late(c, w['head'][0]+200, w['head'][1]-190, t, .15 if t < 5 else T['clock'], 1.3 if t < 5 else .6, 8.9 if t < 5 else 10.6)
        mark(c, '!', w['head'][0]+90, w['head'][1]-50, t, T['cross']-.15, INK, .6, 130); mark(c, '!!!', w['head'][0]+20, w['head'][1]-90, t, T['clock']+.05, HERO, .7, 130)
        if morning: [duck(c, x-150-i*84, FL+60, .95, 1, t+i*.1, 1, 1) for i in range(5)]
        if on(t, T['cross'], T['last']): [note(c, 300+i*120+(t-T['cross'])*280, FL-160-60*((t+i*.3) % 1), 1.1, 1-((t+i*.3) % 1), 0xFF3F9A7A) for i in range(3)]
        if t > T['joy'] and t < T['run']: confetti(c, t, T['joy'], 50, 5, -50, 800, d=3)
def late(c, x, y, t, a, hold, hh):
    k = pulse(t, a, a+hold)
    if k > .02:
        with at(c, x, y, k, 5*math.sin(t*40)): clock(c, 0, 0, 92, hh+t*.05); rect(c, -14, -122, 28, 24, INK, r=5)
def office(c, t):
    v = camk(t, (0, (540, 1000, 1.06)), (T['see'], (560, 1100, 1.2), .4), (T['quack'], (540, 1000, 1.04), .3))
    with view(c, v):
        room(c, 0xFFDDE7EC, 0xFFF2F6F7, 0xFFB3BEC6); [wind(c, x, 470, 260, 300, 0, t) for x in (70, 400)]; clock(c, 860, 570, 84, 10.9); tbl(c, 720, FL, 520, 270, 0xFFB98A5E)
        rect(c, 780, FL-470, 210, 150, INK, r=12); rect(c, 792, FL-458, 186, 126, 0xFF9CD3E6, r=6); rect(c, 866, FL-324, 38, 56, INK); shadow(c, 380, 520, FL-2); rect(c, 380, FL-190, 130, 24, 0xFF4A5560, r=9); rect(c, 366, FL-360, 24, 190, 0xFF4A5560, r=10); rect(c, 438, FL-170, 14, 160, 0xFF4A5560)
        x = seg(t, (T['off'], -80), (T['sit']-.2, 430)); w = fig(c, man, x, FL, A_(t, (0, lambda q: rn(rx(seg(q, (T['off'], -80), (T['sit']-.2, 430)), man), 1)), (T['sit']-.2, lambda q: ps(1, torso=8, head=6, a1=(64+6*math.sin(q*30), 96), a2=(56-6*math.sin(q*30), 92), **SIT_), .2, inout), (T['see'], ps(1, torso=0, head=0, a1=(50, 90), a2=(40, 86), **SIT_), .2, inout), (T['see']+.3, ps(-1, torso=-4, head=26, a1=(-30, -60), a2=(-40, -70), l1=(-86, -4), l2=(-78, 4)), .2, inout), (T['quack'], ps(-1, torso=-10, head=4, a1=(120, 160), a2=(-120, -160), l1=(-86, -4), l2=(-78, 4)), .14, back)))
        if t < T['sit']: sweat(c, *w['head'], t, 2)
        boss = P_(0xFF6B5AA8, 'm', 50, scale=1.5); b = seg(t, (T['see']+.2, 1300), (T['see']+.7, 980)); fig(c, boss, b, FL+60, A_(t, (0, lambda q: wk(-q*1.8, -1)), (T['see']+.7, ps(-1, torso=-6, a1=(40, 140), a2=(30, 130)), .15, inout), (T['quack']+.25, lambda q: ps(-1, torso=26, head=10, a1=(76+10*math.sin(q*12), 70), a2=(60, 60)), .2, inout))) if t > T['see']+.2 else None
        for i in range(5): a = T['sit']-.1+i*.13; xx = min(-100+(t-a)*620, 340-i*88) if t > a else -200; j = 34*abs(math.sin(t*9+i))*(t > T['quack']); duck(c, xx, FL+120-j, 1.05, 1, t+i*.1, 1, 1 if xx < 340-i*88 else 0, up_=1, wing=1 if t > T['quack'] else 0)
        if t > T['quack']: hearts(c, 200, FL-30, t, T['quack'], T['out'], .2, 190); mark(c, '!?', 480, 720, t, T['quack']-.35, INK, .5, 130)
ACT = [(0, lambda q: rn(rx(seg(q, (0, -40), (T['stop'], SW-50)), man), 1)), (T['stop'], ps(1, torso=-10, head=-4, a1=(40, 80), l1=(30, 6), l2=(-10, -20)), .1, out), (T['stop']+.2, lambda q: ps(1, torso=0, a1=(50, 110), l1=(12+6*abs(math.sin(q*16)), -10*abs(math.sin(q*16)))), .1, inout), (T['green']+.1, ps(1, torso=14, a1=(50, 110), a2=(-40, 0), l1=(40, 0), l2=(-20, -40)), .12, inout), (T['cross']-.15, ps(1, torso=-14, head=16, a1=(70, 110), a2=(-50, -10), l1=(30, 10), l2=(-10, -10)), .1, back), (T['cross']+.4, lambda q: ps(1, torso=6, head=14+4*math.sin(q*5), a1=(20, 40)), .3, inout), (T['last'], ps(1, torso=10, head=10, a1=(60, 110), a2=(50, 100)), .12, back), (T['hand']-.3, lambda q: rn(q*3, 1), .1, inout),
    (T['hand'], ps(1, torso=0, head=0, a1=(94, 92), a2=(-94, -92), l1=(22, 0), l2=(-22, 0)), .12, back), (T['climb']+.2, ps(1, torso=4, head=12, a1=(94, 92), a2=(-94, -92), l1=(22, 0), l2=(-22, 0)), .3, inout), (T['climb']+1.9, lambda q: wk(q*2.2, 1), .1, inout), (T['step']-.1, ps(1, torso=56, head=-20, a1=(50, 40), a2=(20, 10), l1=(70, -30), l2=(10, -60)), .2, inout), (T['joy'], ps(1, torso=-8, a1=(150, 172), a2=(-150, -172), l1=(16, 0), l2=(-16, -20)), .12, back), (T['clock'], ps(1, torso=-10, head=10, a1=(60, 160), a2=(-60, -20)), .12, back), (T['run'], lambda q: rn(q*3.4, 1), .08, inout), (T['out'], lambda q: rn(rx(seg(q, (T['out'], -300), (DUR, -40)), man), 1), 0, out)]
def sound(m):
    m.M('hiyokonokakekko', 0, T['stop'], 0, 1., .03, .05); m.M('odekakebiyori', T['duck'], T['last'], 0, 1., .1, .05); m.M('haruoomoukokoro', T['climb']-.2, T['step']+.2, 1, .9, .3, .2); m.M('odekakebiyori', T['joy'], T['clock']-.02, 30, 1.1, .05, .05); m.M('hiyokonokakekko', T['run']-.02, T['see'], 0, 1.05, .03, .1); m.M('odekakebiyori', T['quack'], DUR, 30, 1.05, .05, .3)
    m.E(0, 'start_running', .4, .85, fo=.1); m.E(0, 'city_traffic', .1, 5.5, 3, fi=.2, fo=.5); m.E(T['stop']-.05, 'slide_tackle1', .2, .3); m.E(T['green'], 'sp_celesta', .24); m.E(T['cross']-.15, 'surprise', .24, .4)
    Q = lambda a, g=.2, f=330, p=0: m.put(a, quack(.15, f), g, p)
    [Q(T['cross']+i*.5, .16, 260, -.3+i*.2) for i in range(4)]; [Q(T['cross']+.12+i*.21, .09, 620+30*(i % 4), -.4+i*.09) for i in range(9)]; m.E(T['last'], 'poka', .24); Q(T['last']+.05, .2, 700); [m.put(T['red']-1.1+i*.28, ding([1760], .1, 20), .14) for i in range(4)]
    m.E(T['hand']-.02, 'swish1_1', .3, .3); m.E(T['hand']+.1, 'slide_tackle1', .5, .6); m.E(T['climb'], 'heartbeats', .4, 2.4, 0); [(m.E(a, 'poyo', .24, pitch=1.6), m.E(a+.3, 'poka', .12)) for a in (T['climb']+.3, T['climb']+.85, T['climb']+1.4)]; Q(T['climb']+1.8, .16, 560); Q(T['climb']+2.1, .16, 540)
    m.E(T['step'], 'put_large_bag', .4); m.E(T['step']+.25, 'poyo', .3, pitch=1.5); m.E(T['up']-.35, 'poyo', .4, pitch=1.7); m.E(T['up']-.1, 'sp_glock', .5); m.E(T['joy'], 'cheers1', .4, 1.4, 3, fo=.4); m.E(T['joy']+.05, 'applause', .3, 1.3, 5, fo=.3); m.E(T['clock'], 'surprise', .5, .6); m.E(T['clock']+.05, 'clock_ticking', .4, .55, 0, pitch=1.6); m.E(T['run'], 'start_running', .6, 1., fo=.2)
    m.E(T['off'], 'open_bedroom_door', .3); m.E(T['sit'], 'type_in1', .24, .7); m.E(T['see'], 'by_chance', .3); [Q(T['quack']+i*.17, .15, 600+40*(i % 4), -.4+.08*i) for i in range(7)]; m.E(T['quack'], 'pop_into_head1', .3, .5); m.E(T['out'], 'start_running', .4, 1.7, fo=.2); [Q(T['out']+.2+i*.23, .1, 620+30*(i % 4), -.4) for i in range(6)]
if __name__ == '__main__': main(paint, sound, DUR)
