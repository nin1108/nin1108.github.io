"""17. シャンプー: 流しても流しても泡が減らない"""
from kit import *
DUR = 19.4; man = P_(HERO, scale=1.5); SX = 520
T = dict(rub=0, chill=1.4, l1=2.0, l2=3.0, rinse=3.6, add1=4.3, touch=5.1, rin2=5.7, add2=6.3, big=7.0, huge=8.0, turn=9.2, see=9.6, scream=10.0, cry=11.3, idea=12.3, wash=12.9, shiny=14.7, tub=15.7, duck_=16.8, end=18.6)
def foam(c, x, y, r, t, n=14, seed=1):
    rr = random.Random(seed)
    for i in range(n): a = i/n*6.28; q = rr.uniform(.45, 1.); circ(c, x+math.cos(a)*r*q*.8, y+math.sin(a)*r*q*.62, r*rr.uniform(.34, .5), 0xFFE4F1F8)
    for i in range(n): a = i/n*6.28+.3; q = rr.uniform(.3, .85); circ(c, x+math.cos(a)*r*q*.8-3, y+math.sin(a)*r*q*.62-5, r*rr.uniform(.3, .46), WHITE)
def ghost(c, x, y, t, s=1., f=1, mode='grin', arm=0, a=1., foamy=0, towel=0, tears=0):
    with fade(c, a), at(c, x, y+8*math.sin(t*2.6), s, 0, s*f):
        q = skia.Path(); q.moveTo(-92, 120); q.cubicTo(-110, -40, -96, -190, 0, -190); q.cubicTo(96, -190, 110, -40, 92, 120)
        for i in range(4): x1 = 92-(i+1)*46; q.quadTo(x1+23, 120+34*(1 if i % 2 == 0 else -1)+8*math.sin(t*6+i), x1, 120)
        q.close(); c.drawPath(q, P(0xFFF3F5FF)); c.drawPath(q, P(0xFFB9C2EA, stroke=6)); [c.drawOval(skia.Rect.MakeLTRB(30+d*34-14, -112, 30+d*34+14, -70), P(INK)) for d in (-1, 1)] if mode in ('grin', 'boo', 'sad') else [c.drawArc(skia.Rect.MakeLTRB(30+d*34-18, -104, 30+d*34+18, -72), 190, 160, False, P(INK, stroke=8)) for d in (-1, 1)]
        [circ(c, 30+d*34+4, -98, 5, WHITE) for d in (-1, 1)] if mode in ('grin', 'boo', 'sad') else None; [circ(c, 30+d*58, -58, 13, PINK2, .7) for d in (-1, 1)]
        if mode == 'grin': c.drawArc(skia.Rect.MakeLTRB(6, -78, 54, -44), 20, 140, False, P(INK, stroke=7))
        elif mode == 'boo': c.drawOval(skia.Rect.MakeLTRB(12, -62, 48, -10), P(0xFF7A3B4C))
        elif mode == 'sad': c.drawArc(skia.Rect.MakeLTRB(12, -54, 48, -30), 200, 140, False, P(INK, stroke=7))
        else: c.drawArc(skia.Rect.MakeLTRB(6, -80, 54, -42), 10, 160, False, P(INK, stroke=7))
        aa = math.radians(arm); capsule(c, (70, -20), (70+86*math.cos(aa), -20-86*math.sin(aa)), 26, 20, P(0xFFF3F5FF)); capsule(c, (-76, -20), (-120, 20-60*(mode == 'boo')), 24, 18, P(0xFFF3F5FF))
        if towel: rect(c, -64, -226, 128, 44, 0xFFF3C648, r=16)
        if foamy: foam(c, -10, -10, 96*foamy, t, 16, 4); foam(c, 10, -190, 54*foamy, t, 10, 5)
        if tears: [tear(c, 30+d*50, -60+70*((t*1.6+d*.2) % 1), 1.6, 1-((t*1.6+d*.2) % 1)) for d in (-1, 1)]
def bath(c, t):
    room(c, 0xFFCFE6EA, 0xFFE9F5F6, 0xFFA9C2C9, 0xFF9CBAC2); [rect(c, x, y, 128, 128, WHITE, r=8, a=.3) for x in range(-300, 1400, 140) for y in range(200, 1380, 140)]; ground(c, 0xFFA9C2C9); [rect(c, -400+i*150, GT+30+j*90, 138, 78, WHITE, r=6, a=.16) for i in range(13) for j in range(6)]
    rect(c, 830, 560, 16, 640, 0xFFB4C0CC, r=8); poly(c, [(838, 570), (740, 540)], 0xFFB4C0CC, stroke=16, close=False); poly(c, [(690, 560), (770, 520), (780, 545), (706, 586)], 0xFF8E9AA6); rect(c, 690, 1180, 330, 20, 0xFFB4C0CC, r=6); [rect(c, 720+i*88, 1090, 56, 90, (0xFFF0A92E, 0xFF7DB86A, 0xFFEF9DB4)[i], r=12) for i in range(3)]; [rect(c, 736+i*88, 1070, 24, 24, INK, r=5) for i in range(3)]
def water(c, x, y0, y1, t, k=1.):
    for i in range(16): xx = x+(i-7.5)*9; [poly(c, [(xx, yy), (xx+(i-7.5)*.8, yy+46)], 0xFF8FD0EE, a=.85*k, stroke=6, close=False) for yy in range(int(y0+((t*1400+i*53) % 90)), int(y1), 90)]
def fr(t): return seg(t, (0, 70), (T['rinse'], 84), (T['rinse']+.6, 10), (T['add1'], 8), (T['touch'], 74), (T['rin2'], 80), (T['rin2']+.45, 12), (T['add2'], 16), (T['big'], 120), (T['huge'], 220), (T['turn'], 330), (T['see'], 330), (T['scream'], 330), (T['scream']+.4, 40), (T['cry'], 40)) if t < T['end'] else 70
def paint(c, t):
    v = camk(t, (0, (540, 1060, 1.18)), (T['chill'], (500, 1020, 1.32), .5), (T['rinse'], (540, 1040, 1.14), .4), (T['huge']-.2, (520, 980, 1.04), .5), (T['turn'], (500, 960, 1.2), .2), (T['scream'], (540, 980, 1.04), .1), (T['cry'], (480, 1080, 1.26), .4), (T['shiny']-.1, (500, 1040, 1.12), .4), (T['tub'], (540, 1120, 1.24), .1), (T['end'], (540, 1060, 1.18), .5))
    with view(c, v, shake(t, (T['scream'], 26), (T['scream']+.15, 14))):
        bath(c, t)
        if t >= T['tub'] and t < T['end']: return tubs(c, t)
        cold = pulse(t, T['chill'], T['rinse'], .5, .3)
        # おばけ
        F = fr(t); gx, gy, gm, ga, gal = 250, 1010, 'grin', 0, 1.
        if t < T['scream']:
            pk = pulse(t, T['chill']-.5, T['l1']-.05, .4, .08)+pulse(t, T['l1']+.55, T['l2']-.05, .2, .08); wk2 = max(pulse(t, T['rinse']+.35, T['touch'], .3, .2), pulse(t, T['rin2']+.2, T['turn']-.0, .3, .05)); gal = .95*min(1, max(pk, wk2)); gx = lerp(170, 290, min(1, max(pk*.7, wk2))); gy = 920 if wk2 > pk else 980; ga = 12+12*math.sin(t*14) if wk2 > .1 else 40+20*math.sin(t*6)
            if t > T['see']-.05: gal = 1; gx = 250; gy = 930; ga = 10
            if gal > .02: ghost(c, gx, gy, t, 1.15, 1, 'grin' if t < T['see'] else 'boo', ga, gal)
        man_f = -1 if on(t, T['l1'], T['l1']+.55) or on(t, T['l2'], T['l2']+.45) or t > T['turn'] else 1
        w = fig(c, man, SX, FL+20, A_(t, *ACT)); 
        rinsing = on(t, T['rinse'], T['rinse']+.6) or on(t, T['rin2'], T['rin2']+.45)
        hx, hy = w['head']; 
        if rinsing: water(c, hx+0, 560, hy+30, t); [circ(c, hx+(i-3)*30, hy+40+((t*500+i*70) % 400), 9, 0xFF8FD0EE, .7) for i in range(7)]
        if (t < T['cry'] or t > T['end']) and F > 4: 
            foam(c, hx, hy-28-F*.16, F, t, 14 if F < 150 else 22, int(3)); [circ(c, hx+(i*43 % 160-80)*(F/90), hy+60+((t*60+i*47) % 200), 8+i % 4*3, WHITE, .8*(1-((t*60+i*47) % 200)/200)) for i in range(8)] if F > 60 else None
        if on(t, T['l1'], T['l1']+.55) or on(t, T['l2'], T['l2']+.45) or on(t, T['turn'], T['cry']): 
            if t > T['turn']: circ(c, hx, hy, w['r']*1.02, HERO)
            with onhead(c, w, -1): [c.drawOval(skia.Rect.MakeLTRB(d-9, -14, d+9, 14), P(WHITE)) for d in (6, 34)]; [circ(c, d+3, 1, 5, INK) for d in (6, 34)]
        if t < 3.6 or on(t, T['add1'], T['rin2']) or t > T['end']: [note(c, hx+110+i*46, hy-60-90*((t*.8+i*.4) % 1), 1.2, 1-((t*.8+i*.4) % 1), WHITE) for i in (0, 1)] if t < T['chill'] or on(t, T['add1'], T['touch']) else None
        if cold > .1: [poly(c, [(hx-70+i*22, hy+90), (hx-78+i*22, hy+118), (hx-66+i*22, hy+140)], 0xFF5F7FB8, a=min(1, cold), stroke=6, close=False) for i in range(3)]
        if on(t, T['rinse']+.6, T['turn']) and gal > .3:         # シャンプーのボトルを傾ける手
            h = (gx+1.15*(70+86*math.cos(math.radians(ga)))+16, gy-1.15*(20+86*math.sin(math.radians(ga)))-6); at_ = at(c, h[0], h[1], 1, 128); at_.__enter__(); rect(c, -26, -70, 52, 96, 0xFFF0A92E, r=12); rect(c, -11, -94, 22, 26, INK, r=5); at_.__exit__(); (capsule(c, (h[0]+60, h[1]+50), (h[0]+68, min(hy-20, h[1]+50+110*((t*2) % 1))), 9, 13, P(0xFFFFE9A8)))
        mark(c, '?', hx+120, hy-80, t, T['l1']+.1, INK, .5, 130); mark(c, '?', hx+120, hy-80, t, T['l2']+.05, INK, .5, 130); mark(c, '!?', hx+150, hy-170, t, T['touch'], INK, .6, 130)
        if on(t, T['scream'], T['end']):
            j = 9*math.sin(t*50) if t < T['scream']+.9 else 0
            if t < T['cry']-.2: ghost(c, 190+j-40*prog(t, T['scream'], .15), 900-60*prog(t, T['scream'], .15), t, 1.25, 1, 'boo', 70); [mark(c, '!!!', x, 560, t, T['scream']+.03, INK, .9, 150) for x in (230, 640)]; lines(c, 400, 900, 16, 380, 460, INK, 1, 0, 360, 12, 1-prog(t, T['scream'], .5)) if t < T['scream']+.5 else None
            else:
                fo = seg(t, (T['wash'], 0), (T['wash']+.8, 1), (T['shiny']-.35, 1), (T['shiny']-.05, 0)); ghost(c, 235, 1130, t, 1.15, 1 if t < T['idea'] or t > T['shiny'] else -1, 'sad' if t < T['wash']+.5 else 'happy', 30, 1, fo, 0, t < T['idea']+.3)
                if on(t, T['shiny']-.4, T['shiny']): water(c, 235, 760, 960, t)
                if t > T['shiny']: [spark4(c, 235+dx, 1080+dy, 40*abs(math.sin(t*5+dx)), GOLD) for dx, dy in ((-150, -150), (140, -190), (-130, 60), (150, 40))]
                if on(t, T['wash'], T['shiny']): [circ(c, 200+i*40+20*math.sin(t*3+i), 1000-((t*130+i*60) % 420), 14+i % 3*8, WHITE, .8*(1-((t*130+i*60) % 420)/420), 5) for i in range(7)]
                if on(t, T['idea'], T['idea']+.5): star(c, hx-10, hy-150, 50*pulse(t, T['idea'], T['idea']+.55), GOLD)
        stool(c, SX-10, FL+22, 0xFFE9DFCB)
    flash(c, t, T['tub'], .4); 
    if t >= T['end']: flash(c, t, T['end'], .4)
def tubs(c, t):
    """仲よく湯ぶね"""
    u = t-T['tub']; b = 7*math.sin(t*2)
    front(c, 360, 1370+b, HERO, 1.12, 'm', eye='sleep', head=4*math.sin(t*1.4), a1=(30, 60), a2=(60, 100), sh=False); rect(c, 300, 652+b+20+24, 120, 38, WHITE, r=14); ghost(c, 700, 1080-b, t, 1.25, -1, 'happy', 20, 1, 0, 1)
    rect(c, 110, 1090, 860, 330, WHITE, r=70); rect(c, 80, 1070, 920, 66, 0xFFF3F6F8, r=33); c.drawOval(skia.Rect.MakeLTRB(130, 1052, 950, 1112), P(0xFFA8DDEE)); [c.drawOval(skia.Rect.MakeLTRB(150+i*120, 1064+4*math.sin(t*3+i), 240+i*120, 1084+4*math.sin(t*3+i)), P(WHITE, .5)) for i in range(7)]; [circ(c, x, 1424, 26, GOLD) for x in (240, 840)]; rect(c, 110, 1110, 860, 14, 0xFFDDE3EC, r=7)
    from t11_ducks import duck; dx = 540+70*math.sin(t*1.1); duck(c, dx, 1088+6*math.sin(t*3), 1.15, 1 if math.cos(t*1.1) > 0 else -1, t, 1, 0); [circ(c, 200+i*110+20*math.sin(t+i), 980-((t*70+i*90) % 560), 34+i % 3*14, WHITE, .4*(1-((t*70+i*90) % 560)/560)) for i in range(7)]; hearts(c, 530, 760, t, T['tub']+.3, T['end']-.3, .35, 160); [note(c, 520+i*70, 640-90*((t*.7+i*.4) % 1), 1.4, 1-((t*.7+i*.4) % 1)) for i in (0, 1)]
RUB = lambda f=1: (lambda q: ps(f, torso=14, head=14, m1=(26+14*math.sin(q*15), -34), m2=(-4-14*math.sin(q*15), -44), **SIT_))
LOOKB = ps(-1, torso=-4, head=0, a1=(-30, -60), a2=(-40, -70), l1=(-86, -4), l2=(-78, 4))
RIN = ps(1, torso=26, head=24, m1=(30, 20), m2=(20, 10), **SIT_)
ACT = [(0, RUB()), (T['chill']+.2, ps(1, torso=4, head=0, m1=(26, -30), m2=(0, -40), **SIT_), .1, back), (T['l1'], LOOKB, .1, back), (T['l1']+.55, RUB(), .15, inout), (T['l2'], LOOKB, .08, back), (T['l2']+.45, ps(1, torso=10, head=10, a1=(96, 100), **SIT_), .15, inout), (T['rinse'], RIN, .15, inout), (T['rinse']+.62, ps(1, torso=0, head=-6, a1=(40, 80), a2=(30, 70), **SIT_), .15, inout), (T['add1']+.3, RUB(), .2, inout), (T['rin2']-.15, RIN, .15, inout), (T['rin2']+.5, RUB(), .15, inout), (T['big'], lambda q: ps(1, torso=6, head=6, m1=(46+16*math.sin(q*22), -60), m2=(-20-16*math.sin(q*22), -70), **SIT_), .15, inout), (T['huge']+.2, ps(1, torso=0, head=0, a1=(60, 100), a2=(40, 90), **SIT_), .2, inout), (T['turn'], ps(-1, torso=-2, head=0, a1=(-30, -60), a2=(-40, -70), l1=(-86, -4), l2=(-78, 4)), .3, inout),
    (T['scream'], ps(-1, torso=-20, head=-10, a1=(130, 170), a2=(-120, -160), l1=(-86, -4), l2=(-78, 4)), .06, out), (T['cry']-.1, ps(-1, torso=4, head=8, a1=(30, 60), a2=(-20, 0), l1=(-86, -4), l2=(-78, 4)), .3, inout), (T['idea'], ps(-1, torso=-2, head=-6, a1=(120, 176), a2=(-20, 0), l1=(-86, -4), l2=(-78, 4)), .12, back), (T['wash']-.1, lambda q: ps(-1, torso=20, head=6, a1=(76+14*math.sin(q*16), 90), a2=(66-14*math.sin(q*16), 84), l1=(-86, -4), l2=(-78, 4)), .2, inout), (T['shiny'], ps(-1, torso=-8, head=-4, a1=(130, 160), a2=(-130, -160), l1=(-86, -4), l2=(-78, 4)), .12, back), (T['end'], lambda q: RUB()(q-DUR), 0, out)]
def sound(m):
    m.M('noranekonokuchibue', 0, T['chill'], 0, 1., .1, .1); m.M('tsukiyonodorobou', T['chill']+.2, T['turn'], 1, 1.1, .2, .1); m.M('hinatabokko', T['idea'], DUR, 0, 1.1, .2, .4)
    rub = lambda a, b, g=.16: m.E(a, 'brush_teeth1', g, b-a, 1, fi=.05, fo=.1, loop=True)
    rub(0, T['chill']); rub(T['l1']+.6, T['l2'], .1); rub(T['add1']+.3, T['rin2']-.2, .16); rub(T['rin2']+.55, T['huge'], .22); m.E(T['chill'], 'horror_wind', .3, 1.0, 1, fi=.2, fo=.4); m.E(T['l1'], 'by_chance', .24); m.E(T['l2'], 'by_chance', .24, pitch=1.1)
    m.E(T['rinse'], 'shower', .5, .65, 1, fi=.02, fo=.1); m.E(T['rin2'], 'shower', .5, .5, 1, fi=.02, fo=.1); [m.E(a, 'poyo', .3, pitch=p) for a, p in ((T['add1'], 1.2), (T['add2'], 1.1), (T['big'], .9), (T['big']+.5, .8), (T['huge'], .7), (T['huge']+.5, .6))]; m.E(T['touch'], 'surprise', .24, .5)
    m.E(T['turn'], 'heartbeats', .5, .8, 0); m.E(T['scream'], 'surprise', .7, .7); m.E(T['scream']+.02, 'large_drum1', .5, 1.2); m.E(T['scream']+.03, 'lightning_nearby1', .4, .9, fo=.4); m.E(T['cry'], 'sniffle', .4); m.E(T['cry']+.6, 'sniffle', .3, pitch=1.2); m.E(T['idea'], 'sp_glock', .4); rub(T['wash'], T['shiny']-.4, .24); m.E(T['shiny']-.4, 'shower', .5, .4, 1, fi=.02, fo=.1); m.E(T['shiny'], 'sp_celesta', .4); m.E(T['tub'], 'bathing1', .3, 2.8, 1, fi=.1, fo=.3) ; m.put(T['tub']+1.1, quack(.14, 620), .16)
if __name__ == '__main__': main(paint, sound, DUR)
