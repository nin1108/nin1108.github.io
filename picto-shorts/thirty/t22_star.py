"""22. 流れ星: 落ちてきた星を空へ帰す"""
from kit import *
DUR = 20.0; man = P_(HERO, scale=1.42); GY = FL+30
T = dict(shoot=.8, wish=1.4, fall=2.7, hit=3.3, peek=4.0, cry=4.8, up=5.6, th=6.2, th2=7.1, bal=7.9, pop=9.2, idea=9.9, see=10.6, climb=11.2, jump=12.0, launch=12.45, home=13.4, lone=14.2, write=15.0, rain=16.9, friend=17.7, end=19.3)
def nstar(c, x, y, t, s=1., rot=0, mode='happy', lit=1.):
    """顔のある小さな星"""
    glow(c, x, y, 190*s, 0xFFFFE27A, .55*lit)
    with at(c, x, y, s, rot):
        col = mixc(0xFFB9A874, 0xFFFFD75A, lit); q = skia.Path()
        for i in range(10): a = math.radians(36*i); r = 74 if i % 2 == 0 else 42; (q.moveTo if i == 0 else q.lineTo)(math.sin(a)*r, -math.cos(a)*r)
        q.close(); p = P(col); c.drawPath(q, p); c.drawPath(q, P(col, stroke=26)); 
        for d in (-1, 1):
            if mode == 'happy': c.drawArc(skia.Rect.MakeLTRB(d*20-10, -14, d*20+10, 8), 190, 160, False, P(INK, stroke=6))
            elif mode == 'sad': circ(c, d*20, -4, 7, INK); poly(c, [(d*30, -20), (d*12, -24)], INK, stroke=5, close=False)
            elif mode == 'dizzy': [poly(c, [(d*20-8, -4-h*8), (d*20+8, -4+h*8)], INK, stroke=5, close=False) for h in (-1, 1)]
            else: circ(c, d*20, -4, 8, INK); circ(c, d*20+2, -7, 3, WHITE)
        [circ(c, d*36, 14, 9, 0xFFFF9A7A, .8) for d in (-1, 1)]; c.drawArc(skia.Rect.MakeLTRB(-11, 6, 11, 26), 20 if mode != 'sad' else 200, 140, False, P(INK, stroke=5))
def shoot(c, x0, y0, x1, y1, k, s=1.):
    if 0 < k < 1: x, y = lerp(x0, x1, k), lerp(y0, y1, k); k0 = max(0, k-.35); q = skia.Path(); xa, ya = lerp(x0, x1, k0), lerp(y0, y1, k0); L_ = math.hypot(x-xa, y-ya) or 1; nx, ny = -(y-ya)/L_*9*s, (x-xa)/L_*9*s; poly(c, [(x+nx, y+ny), (xa, ya), (x-nx, y-ny)], 0xFFFFF3C4, a=.9*math.sin(math.pi*k)**.4); spark4(c, x, y, 40*s, WHITE)
def hill(c, t, n=1):
    c.drawRect(skia.Rect.MakeLTRB(-900, -3000, 2000, -99), P(0xFF141B45)); grad(c, -100, 1400, 0xFF141B45, 0xFF4A5CA0, -900, 2000); [circ(c, (i*197+40) % 1300-110, (i*283) % 1250-200, 2.6+i % 3*1.3, WHITE, .45+.5*abs(math.sin(t*1.6+i*1.7))) for i in range(70)]; city(c, t, 0, 0xFF26305F, .8, n=10, seed=5, y=1330)
    c.drawOval(skia.Rect.MakeLTRB(-700, 1290, 1700, 2900), P(0xFF2F5A57)); c.drawOval(skia.Rect.MakeLTRB(-690, 1300, 1690, 2900), P(0xFF356660)); [poly(c, [(x, 1500+i*37 % 300), (x+6, 1478+i*37 % 300), (x+14, 1502+i*37 % 300)], 0xFF417A70) for i, x in enumerate(range(-60, 1140, 74))]
def tree_(c, x, y): 
    q = skia.Path(); q.moveTo(x-46, y); q.quadTo(x-20, y-200, x-24, y-420); q.lineTo(x+24, y-420); q.quadTo(x+20, y-200, x+52, y); q.close(); c.drawPath(q, P(0xFF3A3148)); capsule(c, (x, y-330), (x-190, y-420), 19, 12, P(0xFF3A3148)); [circ(c, x+dx, y+dy, r, col) for dx, dy, r, col in ((-60, -600, 130, 0xFF26514E), (80, -580, 140, 0xFF26514E), (10, -690, 140, 0xFF2B5C57), (120, -470, 90, 0xFF2B5C57), (20, -560, 110, 0xFF336A62))]
HEART = [(16*math.sin(a)**3*17, -(13*math.cos(a)-5*math.cos(2*a)-2*math.cos(3*a)-math.cos(4*a))*17) for a in np.linspace(0, 2*math.pi, 60)]
SX, HX = 470, 300
def paint(c, t):
    v = camk(t, (0, (540, 1030, 1.06)), (T['peek']-.2, (450, 1200, 1.45), .5), (T['th']-.1, (500, 1020, 1.08), .3), (T['idea']-.1, (500, 1080, 1.16), .4), (T['jump']-.2, (540, 980, 1.0), .3), (T['launch'], (540, 760, .96), .35), (T['lone'], (440, 1090, 1.24), .6), (T['write'], (540, 830, 1.0), .6), (T['friend']-.2, (540, 1100, 1.2), .5), (T['end']-.1, (540, 1030, 1.06), .6))
    with view(c, v, shake(t, (T['hit'], 34), (T['launch'], 18))):
        hill(c, t); tree_(c, 960, GY-10); crater = on(t, T['hit'], T['end']+.2)
        shoot(c, 1150, 260, 120, 620, prog(t, T['shoot'], .6)); 
        if on(t, T['fall'], T['hit']): k = prog(t, T['fall'], .6); [spark4(c, lerp(900, SX, k-.05*i), lerp(-100, GY, (k-.05*i)), 60-7*i, GOLD, 1-i*.12) for i in range(7)]
        if crater: c.drawOval(skia.Rect.MakeLTRB(SX-130, GY-16, SX+130, GY+34), P(0xFF264A48)); c.drawOval(skia.Rect.MakeLTRB(SX-96, GY-6, SX+96, GY+26), P(0xFF1D3A3A))
        impact(c, SX, GY-20, t, T['hit'], 170, 0xFFFFE9A8, .5, 16); puff(c, SX, GY, t, T['hit'], 2.2, 0xFF9FB4B0)
        # 男
        x = seg(t, (0, HX), (T['up']-.1, HX), (T['up']+.2, 350), (T['bal'], 350), (T['idea'], 330), (T['see']-.2, 330), (T['climb'], 640), (T['climb']+.5, 830), (T['jump'], 800), (T['launch'], 640), (T['launch']+.5, 640), (T['lone'], 330), (T['end'], 330), (DUR, HX)); y = GY+20-seg(t, (T['climb']+.05, 0), (T['jump']-.05, 440), (T['jump']+.18, 560, out), (T['launch'], 20, lambda k: k*k), (T['launch']+.2, 0))
        p = A_(t, *ACT); w = fig(c, man, x, y, p, g=GY+20 if on(t, T['jump'], T['launch']) else False if on(t, T['climb']+.05, T['jump']) else None)
        if on(t, T['wish'], T['fall']): 
            with bub(c, 330, 660, pulse(t, T['wish'], T['fall']-.05), w['head'][0]+30, w['head'][1]-60, 170, 120): front(c, -46, 92, HERO, .3, 'm', eye='happy', sh=False); front(c, 46, 92, 0xFF8E9AA6, .3, 'm', eye='happy', sh=False); heart(c, 0, -70, .8)
        mark(c, '!!', w['head'][0]+70, w['head'][1]-70, t, T['hit']+.05, WHITE, .6, 140)
        # 星
        mode, lit, rot = 'open', .75, 5*math.sin(t*3); st = None
        if on(t, T['hit'], T['up']): k = back(prog(t, T['peek']-.3, .25)); st = (SX, GY+40-96*k); mode = 'dizzy' if t < T['cry']-.3 else 'sad'; lit = .5
        elif on(t, T['up'], T['th']-.05) or on(t, T['th']+.65, T['th2']-.05): h = w['a1h']; st = (h[0]+10, h[1]-60); mode = 'sad' if t < T['th'] else 'dizzy'
        elif on(t, T['th']-.05, T['th']+.65): u = (t-T['th']+.05)/.7; st = (400+30*u, 860-1500*u*(1-u)*1.25); rot = 500*u
        elif on(t, T['th2']-.05, T['th2']+.75): u = (t-T['th2']+.05)/.8; st = (400+90*u, lerp(860, GY-60, u**2)-1900*u*(1-u)); rot = 700*u; mode = 'dizzy'
        elif on(t, T['bal'], T['pop']): u = t-T['bal']; st = (490+20*math.sin(u*3), GY-150-330*u); [(poly(c, [(st[0], st[1]-60), (st[0]+dx, st[1]-190-dy)], WHITE, stroke=3, close=False), c.drawOval(skia.Rect.MakeLTRB(st[0]+dx-44, st[1]-300-dy, st[0]+dx+44, st[1]-190-dy), P(col))) for dx, dy, col in ((-56, 0, 0xFFE8493A), (56, 0, 0xFF5FA8D3), (0, 50, 0xFF7DB86A))]; mode = 'happy'; lit = .9
        elif on(t, T['pop'], T['idea']): u = prog(t, T['pop'], .4); st = (500, lerp(GY-580, GY-60, u*u)); rot = 300*u; mode = 'dizzy' if u < 1 else 'sad'
        elif on(t, T['idea'], T['launch']): st = (lerp(500, 330, inout(prog(t, T['see'], .3))), GY-66-(44 if t > T['see']+.2 else 0)); mode = 'open' if t < T['jump'] else 'happy'
        elif on(t, T['launch'], T['home']): u = (t-T['launch'])/(T['home']-T['launch']); st = (330+210*u, lerp(GY-110, 420, out(u))); rot = 900*u; lit = 1; mode = 'happy'; [spark4(c, 330+210*(u-.05*i), lerp(GY-110, 420, out(max(0, u-.05*i))), 44-5*i, GOLD, 1-i*.13) for i in range(1, 7)]
        elif on(t, T['home'], T['write']): st = (540, 420+8*math.sin(t*2)); lit = 1; mode = 'happy'; lines(c, 540, 420, 14, 130, 190, GOLD, back(prog(t, T['home'], .2)), 0, 360, 10, 1-prog(t, T['home']+.7, .4)) if t < T['home']+1.1 else None
        if on(t, T['pop']-.45, T['pop']+.5): bird(c, lerp(1100, 560, prog(t, T['pop']-.45, .45))-300*max(0, t-T['pop'])*2, GY-760, -1, t, 1.2, 1); impact(c, 520, GY-800, t, T['pop'], 90, WHITE, .35, 12)
        if on(t, T['see'], T['lone']+.2):                       # シーソー
            k = back(prog(t, T['see'], .2))*(1-prog(t, T['lone'], .2)); a = seg(t, (T['see'], -13), (T['launch']-.03, -13), (T['launch']+.04, 13)); poly(c, [(480-44*k, GY+22), (480+44*k, GY+22), (480, GY-52*k)], 0xFF9A6E48)
            with at(c, 480, GY-48, max(.01, k), a): rect(c, -210, -12, 420, 24, 0xFFC9935F, r=8)
        if st and t < T['write']: nstar(c, st[0], st[1], t, .82, rot, mode, lit)
        if on(t, T['cry'], T['up']): [tear(c, SX+d*50, GY-70+40*((t*1.5+d*.2) % 1), 1.2, 1-((t*1.5+d*.2) % 1)) for d in (-1, 1)]; k = pulse(t, T['cry']+.2, T['up']-.02); (poly(c, [(SX+130, 1120), (SX+130, 960)], WHITE, a=k, stroke=12, close=False), poly(c, [(SX+100, 1000), (SX+130, 956), (SX+160, 1000)], WHITE, a=k, stroke=12, close=False))
        if on(t, T['idea'], T['see']): star(c, w['head'][0]+20, w['head'][1]-110, 46*pulse(t, T['idea'], T['see']), GOLD)
        impact(c, 480, GY-30, t, T['launch'], 130, WHITE, .35, 14)
        if on(t, T['lone']+.3, T['write']): mark(c, '…', w['head'][0]+20, w['head'][1]-90, t, T['lone']+.3, WHITE, .6, 130)
        # 空にハートを描く
        if t >= T['write'] and t < T['end']+.2:
            k = prog(t, T['write'], 1.5); m = int(k*59); al = 1-prog(t, T['friend']+.6, .8); q = skia.Path(); [(q.moveTo if i == 0 else q.lineTo)(540+HEART[i][0], 560+HEART[i][1]) for i in range(m+1)]; c.drawPath(q, P(0xFFFFE9A8, .35*al, 40)); c.drawPath(q, P(0xFFFFF3C4, al, 11)); [spark4(c, 540+HEART[i][0], 560+HEART[i][1], 20+10*math.sin(t*6+i), WHITE, al) for i in range(0, m+1, 5)]
            if t < T['rain']+.4: nstar(c, 540+HEART[m][0], 560+HEART[m][1], t, .62, t*300 if k < 1 else 0, 'happy', 1)
        # 星たちが遊びに来る
        if t > T['rain'] and t < T['end']+.2:
            for i in range(7):
                a = T['rain']+i*.13; tx, ty = [470, 600, 730, 180, 860, 540, 660][i], GY-50+[0, 40, 0, 60, 60, 130, 130][i]; q = prog(t, a, .6); fl = prog(t, T['end']-.4, .5)
                if q > 0: j = 40*abs(math.sin(t*6+i))*(q == 1); x_, y_ = lerp(tx+500, tx, q), lerp(-100, ty, q*q)-j-1700*fl**2; nstar(c, x_, y_, t, .5+.12*(i % 3), 10*math.sin(t*5+i), 'happy', 1); (puff(c, tx, ty+30, t, a+.6, .7, 0xFF9FB4B0))
            hearts(c, 420, GY-420, t, T['friend'], T['end'], .2, 200)
ACT = [(0, lambda q: ps(1, torso=-6, head=-20, a1=(20, 40), a2=(-10, 0))), (T['shoot']+.2, ps(1, torso=-10, head=-24, a1=(130, 150), a2=(-20, 0)), .12, back), (T['wish'], ps(1, torso=6, head=16, a1=(50, 140), a2=(46, 136)), .2, inout), (T['hit'], ps(1, torso=-20, head=-10, a1=(120, 160), a2=(-110, -150), l1=(36, 0), l2=(-20, -30)), .08, out), (T['peek'], ps(1, torso=34, head=0, a1=(40, 60), a2=(-20, 0), l1=(30, -10), l2=(-6, -20)), .3, inout), (T['cry']+.2, ps(1, torso=24, head=-24, a1=(40, 60), a2=(-20, 0), l1=(30, -10), l2=(-6, -20)), .3, inout), (T['up']-.1, ps(1, torso=54, head=-10, a1=(40, 30), a2=(30, 20), l1=(60, -30), l2=(10, -50)), .15, inout), (T['up']+.15, ps(1, torso=0, head=-10, a1=(70, 110), a2=(60, 100)), .2, inout), (T['th']-.25, ps(1, torso=10, head=-10, a1=(30, 60), a2=(20, 50), l1=(30, -20), l2=(-6, -30)), .15, inout), (T['th']-.05, ps(1, torso=-8, head=-24, a1=(150, 168), a2=(140, 160)), .07, out), (T['th']+.6, ps(1, torso=4, head=0, a1=(70, 110), a2=(60, 100)), .1, inout),
    (T['th2']-.25, ps(1, torso=26, head=-10, a1=(20, 40), a2=(10, 30), l1=(50, -30), l2=(0, -50)), .15, inout), (T['th2']-.05, ps(1, torso=-14, head=-28, a1=(156, 172), a2=(146, 166), l1=(10, 0), l2=(-20, -30)), .07, out), (T['bal'], ps(1, torso=-6, head=-26, a1=(120, 150), a2=(-20, 0)), .2, inout), (T['pop'], ps(1, torso=-10, head=-20, a1=(150, 172), a2=(-140, -165)), .1, back), (T['pop']+.45, ps(1, torso=12, head=18, a1=(10, 10)), .2, inout), (T['idea'], ps(1, torso=-4, head=-8, a1=(120, 176)), .12, back), (T['see']-.2, lambda q: rn(q*2.6, 1), .12, inout), (T['climb']+.05, lambda q: ps(1, torso=6, head=-16, a1=(160+14*math.sin(q*18), 170), a2=(140-14*math.sin(q*18), 160), l1=(60+24*math.sin(q*18), -30), l2=(30-24*math.sin(q*18), -50)), .12, inout), (T['jump']-.12, ps(-1, torso=20, a1=(-40, -60), a2=(-50, -70), l1=(60, -30), l2=(50, -40)), .1, inout), (T['jump'], ps(-1, torso=4, a1=(150, 170), a2=(-150, -170), l1=(60, -20), l2=(40, -50)), .08, out),
    (T['launch'], ps(-1, torso=26, a1=(60, 40), a2=(-60, -30), l1=(50, -30), l2=(20, -50)), .05, out), (T['launch']+.25, ps(-1, torso=-8, head=-28, a1=(150, 170), a2=(-140, -165)), .15, back), (T['home']+.2, lambda q: wk(-q*1.8, -1, .7), .15, inout), (T['lone'], ps(1, torso=-4, head=-24, a1=(130, 160+0), a2=(-10, 0)), .2, inout), (T['lone']+.45, ps(1, torso=12, head=16, a1=(10, 10)), .3, inout), (T['write']+.4, ps(1, torso=-8, head=-26, a1=(40, 70)), .25, back), (T['rain'], ps(1, torso=-8, a1=(150, 172), a2=(-150, -172)), .14, back), (T['friend'], lambda q: ps(1, torso=-4+4*math.sin(q*9), head=0, a1=(110+30*math.sin(q*9), 150), a2=(-110+30*math.sin(q*9), -150), l1=(14+8*math.sin(q*9), 0), l2=(-14+8*math.sin(q*9), -10)), .15, inout), (T['end']-.3, ps(1, torso=-6, head=-20, a1=(130, 160), a2=(-10, 0)), .2, inout), (DUR-.3, ps(1, torso=-6, head=-20, a1=(20, 40), a2=(-10, 0)), .25, inout)]
def sound(m):
    m.M('hoshinomatataki', 0, T['fall'], 1, .8, .2, .1); m.M('comicalpizzicato', T['up'], T['idea'], 0, 1., .1, .1); m.M('hoshinomatataki', T['launch']+.1, DUR, 20, 1.1, .3, .5); m.E(0, 'insects_sing_in_fall1', .07, 5.5, 5, fi=.2, fo=.5)
    m.put(T['shoot'], sweep(2600, 900, .55), .1); m.E(T['wish'], 'sp_celesta', .3); m.put(T['fall'], sweep(2400, 300, .6), .24); m.E(T['hit'], 'put_heavy_box', .9); m.E(T['hit'], 'large_drum1', .5, 1.2); m.E(T['peek']-.3, 'poyo', .4); m.E(T['cry'], 'sniffle', .3, pitch=1.4)
    for a in (T['th']-.05, T['th2']-.05): m.E(a, 'swish1_1', .4, .3); m.put(a, sweep(500, 1300, .3), .12)
    m.E(T['th']+.65, 'poyo', .3); m.E(T['th2']+.75, 'poka', .4); m.E(T['bal'], 'balloon_bounce', .4); m.E(T['pop'], 'balloons_burst2', .5, .5); m.E(T['pop']+.4, 'poka', .4); m.E(T['idea'], 'sp_glock', .4); m.E(T['see'], 'poyo', .3); m.E(T['climb'], 'limp', .24, .7); m.E(T['jump'], 'jump05', .3); m.E(T['launch'], 'put_heavy_box', .7); m.put(T['launch'], sweep(400, 2400, .9), .24); m.E(T['home'], 'TTL_Star', .3, 1.2, fo=.4); m.E(T['home'], 'sp_glock', .4)
    m.E(T['write'], 'magic_waves1', .2, 1.5, fi=.1, fo=.4); [m.put(T['write']+i*.16, ding([1047*2**([0, 2, 4, 7, 9, 12, 14, 16, 19][i]/12), 2093], .4, 8), .12) for i in range(9)]; [m.put(T['rain']+i*.13, sweep(2200, 700, .5), .06) for i in range(7)]; [m.E(T['rain']+.6+i*.13, 'poyo', .24, pitch=1+.1*i) for i in range(7)]; m.put(T['end']-.35, sweep(600, 2600, .6), .12)
if __name__ == '__main__': main(paint, sound, DUR)
