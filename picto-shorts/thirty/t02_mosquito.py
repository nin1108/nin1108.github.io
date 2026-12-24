"""2. 蚊: 眠りたい男と、1 匹の蚊"""
from kit import *
DUR = 18.4; man = P_(HERO, scale=1.5); BX, BW, BY = 150, 800, FL+30
T = dict(b1=.2, slap=1.75, on1=2.45, off1=4.15, b2=4.45, on2=5.3, w1=5.95, w2=6.6, w3=7.25, nose=7.95, self_=8.7, down=9.0, give=10.4, drink=11.2, full=12.6, tuck=13.4, off2=14.4, more=15.3, eyes=16.6, end=17.6)
HX, HY = BX+112, BY-242                      # 寝ているときの頭
def mos(c, x, y, t, s=1., f=1, fat=0, fly=1, rot=0):
    with at(c, x, y, s, rot, s*f):
        if fly: [c.drawOval(skia.Rect.MakeLTRB(-20, -34-14*abs(math.sin(t*90+i)), 6, -4), P(WHITE, .7)) for i in (0, 1.4)]
        [poly(c, [(dx, 4), (dx-10, 20), (dx-4, 34)], INK, stroke=3, close=False) for dx in (-12, 0, 12)]; b = 9+34*fat; c.drawOval(skia.Rect.MakeLTRB(-26-30*fat, -b+3+fat*8, 8+8*fat, b*.9+fat*8), P(mixc(INK, 0xFFE8493A, fat*.9))); circ(c, 14, -4, 10, INK); poly(c, [(20, -1), (40, 9)], INK, stroke=3.5, close=False); circ(c, 17, -6, 4, WHITE); circ(c, 18.5, -6, 1.8, INK)
        if fat > .5: c.drawArc(skia.Rect.MakeLTRB(11, -10, 23, -1), 190, 160, False, P(WHITE, stroke=3))
def path(t):
    """蚊の位置"""
    wob = (16*math.sin(t*9), 13*math.sin(t*12.7))
    k = [(0, 1000, 500), (.9, 520, 760), (1.4, HX+70, HY-60), (1.7, HX+30, HY-30), (1.95, 560, 700), (2.4, 800, 620), (4.4, 800, 620), (4.9, HX+90, HY-90), (5.25, HX+40, HY-60), (5.6, 330, 640), (5.95, 250, 700), (6.15, 600, 560), (6.6, 820, 700), (6.8, 640, 520), (7.25, 470, 640), (7.5, 700, 700)]
    return lin(t, *[(a, x) for a, x, y in k])+wob[0], lin(t, *[(a, y) for a, x, y in k])+wob[1]
def trail(c, t, col, n=22):
    for i in range(1, n): x, y = path(t-i*.045); circ(c, x, y, 3.5*(1-i/n)+1, col, .7*(1-i/n)) if t-i*.045 > 0 else None
def lit(t):
    if t < T['on1']: return 0
    if t < T['off1']: return 1
    if t < T['on2']: return 0
    return 1 if t < T['off2'] else 0
def lamp(c, on_): rect(c, 985, FL-330, 12, 150, 0xFF6B5A4A); poly(c, [(955, FL-440), (1027, FL-440), (1056, FL-320), (926, FL-320)], mixc(0xFFB9A98A, 0xFFFFE08A, on_)); rect(c, 900, FL-190, 190, 220, 0xFF8A6244, r=8); rect(c, 900, FL-190, 190, 20, 0xFFA87B55, r=8); circ(c, 992, FL-90, 9, GOLD); glow(c, 991, FL-380, 520, 0xFFFFE08A, .55) if on_ else None
def eyes(c, w, kind, f=1):
    with onhead(c, w, f):
        for dx in (6, 34):
            if kind == 'open': c.drawOval(skia.Rect.MakeLTRB(dx-9, -14, dx+9, 14), P(WHITE)); circ(c, dx+2, 2, 5, INK)
            elif kind == 'half': rect(c, dx-10, -2, 20, 9, WHITE, r=4); circ(c, dx+2, 3, 4, INK)
def paint(c, t):
    L = lit(t); q = shake(t, (T['w1'], 16), (T['w2'], 16), (T['w3'], 14), (T['self_'], 12), (T['down'], 26)); v = camk(t, (0, (540, 1080, 1.14)), (T['on2'], (540, 960, 1.0), .25), (T['nose']-.1, (500, 830, 1.7), .3), (T['down']-.1, (540, 1040, 1.1), .2), (T['drink']-.2, (520, 1000, 1.4), .5), (T['tuck']-.3, (420, 1170, 1.6), .5), (T['more']-.1, (540, 1080, 1.14), .5))
    with view(c, v, q):
        room(c, mixc(0xFF39426E, 0xFFF9E8C8, L), None, mixc(0xFF3A3450, 0xFFCDA97C, L)); wind(c, 420, 480, 280, 330, 1, t); rect(c, 90, 520, 180, 220, mixc(0xFF5A6390, WOOD, L), r=6); rect(c, 104, 534, 152, 192, mixc(0xFF4A5380, WHITE, L)); heart(c, 180, 640, 1.5, mixc(0xFF6A5380, HERO, L)); lamp(c, L)
        dmg = [(T['w1'], 215, 700), (T['w2'], 830, 680)]
        for a, x, y in dmg:                                  # 壁のひび
            if a < t < T['more']-.1: [poly(c, [(x, y), (x+60*math.cos(r_), y+60*math.sin(r_)), (x+96*math.cos(r_+.3), y+96*math.sin(r_+.3))], mixc(0xFF2A3159, 0xFFB79B72, L), stroke=6, close=False) for r_ in (.3, 1.5, 2.6, 3.8, 5.1)]
        bedr(c, BX, BY, BW, mixc(0xFF5F5468, 0xFFB98A5E, L)); bl = mixc(0xFF4C5C9C, 0xFF6F9FD0, L); hc = mixc(HERO, 0xFF3A3A70, .28*(1-L))
        me = man(col=hc); awake = 'open' if on(t, T['on1'], T['on1']+1.3) or on(t, T['on2'], T['nose']) else None
        if t < T['on1'] or on(t, T['off1'], T['on2']) or t >= T['tuck']:                # 寝ている
            tw = 7*math.sin(t*30)*(1 if on(t, 1.0, 1.7) or on(t, 4.7, 5.2) else 0); circ(c, HX, HY+tw*.3, 50, hc)
            if t > T['eyes'] or on(t, 4.8, T['on2']): [c.drawOval(skia.Rect.MakeLTRB(HX+dx-9, HY-26, HX+dx+9, HY+2), P(WHITE)) for dx in (-6, 22)]; [circ(c, HX+dx, HY-14, 5, INK) for dx in (-6, 22)]
            else: [c.drawArc(skia.Rect.MakeLTRB(HX+dx-10, HY-20, HX+dx+10, HY-4), 10, 160, False, P(WHITE, stroke=5)) for dx in (-6, 24)]
            blanket(c, BX, BY, BW, 1., bl, 176, t)
            if on(t, T['slap']-.35, T['slap']+.5): k = seg(t, (T['slap']-.35, 0), (T['slap']-.1, 1), (T['slap'], 0, lambda k: k*k)); ex, ey = HX+90+30*k, HY-60-150*k; capsule(c, (HX+140, HY+40), (HX+150, HY-40-60*k), 29, 25, P(hc)); capsule(c, (HX+150, HY-40-60*k), (lerp(HX+34, ex, k), lerp(HY-34, ey, k)), 25, 21, P(hc))
            impact(c, HX+20, HY-34, t, T['slap'], 60, WHITE, .35, 12)
            if t < 1. or on(t, T['off2']+.3, T['more']+.5): zz(c, HX+80, HY-80, t, WHITE, .9)
        if on(t, T['on1'], T['off1']):                       # 起き上がって探す
            u = t-T['on1']; hd = lin(u, (0, 0), (.3, -20), (.65, -20), (.75, 18), (1.1, 18), (1.25, -4)); f = 1 if u < .7 else -1
            blanket(c, BX, BY, BW, .5, bl, 250, t); w = fig(c, me, 420, BY-206, ps(f, torso=4, head=hd, a1=(60, 150) if u < 1.2 else (20, 60), a2=(-50, -10), l1=(88, 88), l2=(84, 88)), g=False); eyes(c, w, 'open', f); x, y = w['head'][0]-6, w['head'][1]-66; mos(c, x, y-10, t, 1.3, 1, 0, 0); mark(c, '?', w['head'][0]+130, w['head'][1]-50, t, T['on1']+.35, INK, .8, 130)
        elif on(t, T['on2'], T['tuck']):                      # ベッドの上で大立ち回り
            fy = BY-200; x = seg(t, (T['on2'], 480), (T['w1']-.25, 480), (T['w1'], 380), (T['w2']-.25, 380), (T['w2'], 690), (T['w3']-.2, 690), (T['w3'], 510)); jy = hop(t, T['w1']-.25, .4, 90)+hop(t, T['w2']-.25, .4, 110)+hop(t, T['w3']-.2, .35, 70)
            p = A_(t, *ACT)
            if t < T['give']-.45: w = fig(c, me, x if t < T['down'] else 470, fy-jy if t < T['down'] else fy, p, g=False)
            else: blanket(c, BX, BY, BW, .35, bl, 520, t); w = fig(c, me, 430, FL+40, p, g=False)
            if awake or t > T['self_']+.1: eyes(c, w, 'half' if t > T['give']-.45 else 'open', p['face']) if not on(t, T['down'], T['give']-.45) else None
            if on(t, T['on2'], T['nose']): sweat(c, *w['head'], t, 2)
            if on(t, T['w1']-.3, T['w2']+.4): h = w['a1h']; an = math.degrees(math.atan2(h[0]-w['a1e'][0], w['a1e'][1]-h[1])); at_ = at(c, *h, 1, an); at_.__enter__(); rect(c, -26, -118, 52, 130, 0xFF3F8FBF, r=26); poly(c, [(-22, -50), (0, -78), (22, -50)], 0xFFF3E3C0, stroke=9, close=False); at_.__exit__()
            if on(t, T['w2']+.4, T['give']): with_ = at(c, 860, FL+40, 1, 70); with_.__enter__(); rect(c, -26, -118, 52, 130, 0xFF3F8FBF, r=26); poly(c, [(-22, -50), (0, -78), (22, -50)], 0xFFF3E3C0, stroke=9, close=False); with_.__exit__()
            for a, x_, y_ in ((T['w1'], 215, 700), (T['w2'], 830, 680), (T['w3'], 420, 700)): impact(c, x_, y_, t, a, 70, INK, .35, 12)
            if on(t, T['nose']-.25, T['self_']-.04): k = out(prog(t, T['nose']-.25, .25)); nx, ny = w['head'][0]+50, w['head'][1]-4; mos(c, lerp(700, nx+30, k), lerp(700, ny, k), t, 1.7, -1, 0, t < T['nose']+.05)
            if on(t, T['self_']-.04, T['give']-.1): impact(c, w['head'][0]+40, w['head'][1], t, T['self_'], 80, HERO, .4, 14); dizzy(c, w['head'][0], w['head'][1]-(80 if t < T['down'] else 90), t, 1.1); u = t-T['self_']; mos(c, 760+30*math.sin(u*5), 760-40*u+18*math.sin(u*9), t, 1.5, -1)
            if t > T['give']-.1:
                h = lerp(w['a1e'][0], w['a1h'][0], .55), lerp(w['a1e'][1], w['a1h'][1], .55)-24; k = inout(prog(t, T['give']+.3, .5)); fat = inout(prog(t, T['drink'], T['full']-T['drink'])); fl = 1-k if t < T['full']+.2 else prog(t, T['full']+.2, .1); up_ = 90*inout(prog(t, T['full']+.2, .5)); mos(c, lerp(760, h[0]+26+30*fat, k), lerp(690, h[1]-22-26*fat, k)-up_, t, 1.5, -1, fat, fl > .1 or t < T['give']+.8)
                if t < T['drink']+.0 and t > T['give']: tear(c, w['head'][0]+34, w['head'][1]+24+50*((t*1.3) % 1), 1.2, 1-((t*1.3) % 1))
                hearts(c, h[0]+30, h[1]-120, t, T['full']-.2, T['tuck']+.4, .22, 60)
        if t >= T['tuck']:                                    # まくらの横で蚊も就寝
            lx, ly = 990, FL-214; k = inout(prog(t, T['tuck'], .5)); mx, my = lerp(700, HX-10, k), lerp(720, HY-124, k); sl_ = k >= 1
            if sl_: rect(c, mx-60, my+16, 104, 26, WHITE, r=13)
            mos(c, mx, my+(6 if sl_ else 0), t, 1.3, 1, 1, not sl_)
            if sl_: rect(c, mx-66, my+6, 70, 32, 0xFFD96A5A, r=12); zz(c, mx+30, my-20, t+.4, WHITE, .5) if t < T['more']+.7 else None
            for i in range(6):                                # 仲間がぞろぞろ、かばんを持って
                a = T['more']+i*.16; u = t-a
                if u > 0: q_ = min(1, u/1.6); x_ = lerp(690+i*20, 470+i*92, inout(q_))+12*math.sin(t*8+i); y_ = lerp(620, 860+(i % 2)*90, inout(q_))+12*math.sin(t*11+i*2); mos(c, x_, y_, t, 1.6, -1); rect(c, x_-14, y_+34, 40, 28, CONF[i % 5], r=6); poly(c, [(x_-6, y_+34), (x_+6, y_+22), (x_+18, y_+34)], INK, stroke=3, close=False)
            mark(c, '!!', HX+130, HY-90, t, T['eyes'], WHITE, .8, 130)
        else:
            if not on(t, T['on1'], T['off1']) and t < T['nose']-.25: trail(c, t, WHITE if not L else INK); x, y = path(t); x2, _ = path(t-.05); mos(c, x, y, t, 1.5, 1 if x >= x2 else -1)
        if not L: glow(c, 560, 650, 500, 0xFFBFD0FF, .12)
    if t > T['end']: dim(c, inout(prog(t, T['end'], .5)), 0xFF0E1230)
    if t < .35: dim(c, 1-prog(t, 0, .35), 0xFF0E1230)
ACT = [(0, ps(1, torso=2, head=-16, a1=(150, 196), a2=(-30, 10), l1=(16, 4), l2=(-14, -6))), (T['w1']-.22, ps(-1, torso=-14, a1=(170, 200), a2=(40, 60), l1=(30, 0), l2=(-30, -40)), .1, out), (T['w1']-.04, ps(-1, torso=18, head=-10, a1=(120, 124), a2=(-60, -20), l1=(34, 6), l2=(-30, -40)), .06, out), (T['w2']-.24, ps(1, torso=-14, a1=(170, 200), a2=(40, 60), l1=(30, 0), l2=(-30, -40)), .12, out), (T['w2']-.04, ps(1, torso=18, head=-10, a1=(120, 124), a2=(-60, -20), l1=(34, 6), l2=(-30, -40)), .06, out), (T['w3']-.2, ps(-1, torso=0, head=-10, a1=(110, 110), a2=(-110, -110), l1=(20, 0), l2=(-20, -20)), .1, out), (T['w3']-.03, ps(-1, torso=8, head=0, a1=(118, 140), a2=(114, 138), l1=(20, 0), l2=(-16, -20)), .05, out),
    (T['nose']-.1, ps(1, torso=0, head=4, a1=(20, 50), a2=(-16, 10), l1=(10, 2), l2=(-10, -6)), .16, inout), (T['self_']-.35, ps(1, torso=-4, head=0, a1=(140, 175), a2=(-30, 10), l1=(10, 2), l2=(-10, -6)), .25, inout), (T['self_']-.05, ps(1, torso=-12, head=-20, a1=(110, 200), a2=(-60, -40), l1=(20, 2), l2=(-10, -6)), .05, out), (T['down']-.06, ps(1, rot=-88, torso=0, a1=(150, 168), a2=(-150, -168), l1=(30, 20), l2=(-10, -20)), .18, out),
    (T['give']-.45, ps(1, torso=10, head=14, a1=(40, 60), a2=(20, 40), **SIT_), 0, inout), (T['give'], ps(1, torso=0, head=4, a1=(86, 92), a2=(-20, 10), **SIT_), .3, inout), (T['full'], ps(1, torso=4, head=8, a1=(78, 100), a2=(-10, 10), **SIT_), .3, inout)]
def sound(m):
    B = lambda a, b, g, f=610, pan=0: m.put(a, mosq(b-a, f), g, pan, .15, .06)
    B(.1, T['slap'], .2); m.E(0, 'insects_sing_in_fall1', .05, T['on1'], 5, fo=.05); m.E(0, 'snoring', .2, .9); m.E(T['slap'], 'short_clap1', .7, .2); B(T['slap']+.05, T['on1'], .1, 680)
    for a in ('on1', 'off1', 'on2', 'off2'): m.E(T[a]-.02, 'wall_switch1', .6, .3)
    m.E(T['on1']+.35, 'by_chance', .24); B(T['off1']+.12, T['on2'], .24, 640); m.M('chocolatedaisakusen', T['on2'], T['nose']-.1, 0, 1.1, .02, .08); B(T['on2'], T['nose'], .09, 660)
    for k in ('w1', 'w2'): m.E(T[k]-.12, 'swish1_1', .4, .2); m.E(T[k], 'hit_house_wall1', .8)
    m.E(T['w3'], 'short_clap1', .8, .2); m.E(T['nose']+.05, 'poyo', .24, pitch=1.6); m.E(T['self_'], 'short_clap1', .9, .25); m.E(T['self_']+.02, 'poka', .5); m.E(T['down']+.1, 'put_large_bag', .7); m.E(T['down']+.2, 'idiot', .2, .8, 0, fo=.3); B(T['down']+.5, T['give']+.8, .1, 640)
    m.E(T['give']-.4, 'sniffle', .3); m.M('hinatabokko', T['give']+.2, T['more'], 0, 1., .2, .15); m.put(T['drink']+.1, sweep(300, 900, 1.2, 1.), .12); [m.put(T['drink']+.1+i*.22, sweep(220+30*i, 420+40*i, .1), .3) for i in range(6)]; m.E(T['full'], 'poyo', .4); m.E(T['full']+.05, 'sp_celesta', .3); m.E(T['tuck']+.5, 'pop_into_head1', .24, .4)
    m.E(T['off2']+.2, 'insects_sing_in_fall1', .05, 4, 5, fi=.2, fo=.3); m.E(T['off2']+.3, 'snoring', .16, .9); [B(T['more']+i*.16, DUR-.1, .07, 560+37*i, (i-2.5)*.2) for i in range(6)]; m.E(T['eyes'], 'surprise', .4, .6); m.E(T['eyes']+.05, 'large_drum1', .24, .9)
if __name__ == '__main__': main(paint, sound, DUR)
