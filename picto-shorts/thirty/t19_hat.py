"""19. 風と帽子: 追いかけた先で"""
from kit import *
DUR = 19.6; man = P_(HERO, scale=1.42); gal = P_(GIRL, 'w', 28, scale=1.36); HAT = 0xFF8A6A3E
T = dict(g1=.9, run=1.35, dog=2.6, dgo=3.9, stat=4.6, climb=5.0, sgo=6.0, cat=6.7, cgo=7.8, lake=8.6, duck_=9.2, dive=9.9, wet=11.0, meet=12.0, face=12.6, swap=13.7, on_=14.3, g2=15.3, laugh=16.1, chase=16.7, end=18.6)
def hat(c, x, y, rot=0, s=1., f=1):
    with at(c, x, y, s, rot, s*f): c.drawOval(skia.Rect.MakeLTRB(-84, -13, 84, 13), P(HAT)); q = skia.Path(); q.moveTo(-50, -3); q.cubicTo(-52, -66, -34, -74, -8, -62); q.cubicTo(12, -76, 52, -70, 50, -3); q.close(); c.drawPath(q, P(HAT)); poly(c, [(-50, -14), (50, -14)], 0xFFE8493A, stroke=16, close=False)
def scarf(c, pts, w=26):
    q = skia.Path(); q.moveTo(*pts[0]); 
    for i in range(1, len(pts)-1): m = ((pts[i][0]+pts[i+1][0])/2, (pts[i][1]+pts[i+1][1])/2); q.quadTo(*pts[i], *m)
    q.lineTo(*pts[-1]); c.drawPath(q, P(0xFF3F9FC9, stroke=w)); c.drawPath(q, P(WHITE, .5, 5))
def flying_scarf(c, x, y, t, a=0): scarf(c, [(x-100+i*40, y+18*math.sin(t*12+i*1.1+a)) for i in range(6)])
def neck(c, w, t, f, wind=0):
    x, y = lerp(w['sh'][0], w['head'][0], .38), lerp(w['sh'][1], w['head'][1], .38); scarf(c, [(x-22, y+6), (x, y+10), (x+22, y+6)], 30); scarf(c, [(x-f*14, y+10), (x-f*(30+34*wind), y+40-22*wind), (x-f*(40+90*wind), y+96-70*wind+10*math.sin(t*12))], 24)
def onh(c, w, f, rot=0): 
    with onhead(c, w, f): hat(c, 0, -w['r']*.62, rot, .74)
def gusts(c, t, a, d, y0=560):
    for i in range(7):
        u = (t-a-i*.07)/d
        if 0 < u < 1: x = -300+1900*u; y = y0+i*110+30*math.sin(i*2.); q = skia.Path(); q.moveTo(x-320, y); q.cubicTo(x-160, y-40, x-60, y+40, x+60, y); (q.cubicTo(x+150, y-34, x+130, y-94, x+80, y-74) if i % 2 else None); c.drawPath(q, P(WHITE, .85*math.sin(math.pi*u), 11))
def bg(c, off, t, water=0):
    """横に流れる公園。off はカメラの進み"""
    c.drawRect(skia.Rect.MakeLTRB(-900, -900, 2000, -199), P(0xFF9BD3EE)); grad(c, -200, GT, 0xFF9BD3EE, 0xFFF2F9F4, -900, 2000); [cloud_(c, (x-off*.15) % 1900-300, y, s) for x, y, s in ((200, 480, 1.3), (900, 360, 1.1), (1500, 620, .9))]; [c.drawOval(skia.Rect.MakeLTRB((i*620-off*.35) % 2480-800, 1180+(i % 2)*40, (i*620-off*.35) % 2480+0, 2000), P(mixc(0xFF8CC56A, WHITE, .3-.08*(i % 2)))) for i in range(4)]; rect(c, -900, GT, 2900, 1700, 0xFF8CC56A); rect(c, -900, GT, 2900, 12, 0xFF77AC58); rect(c, -900, FL+70, 2900, 130, 0xFFE3D3B4)
    for i in range(5): x = (i*480-off) % 2400-500; tree(c, x, GT+8, .62, 'summer', t)
    [circ(c, (i*173-off) % 2100-300, FL+250+(i*61) % 200, 12, (PINK2, WHITE, GOLD)[i % 3]) for i in range(14)]
def paint(c, t):
    # 場面: 0 はじまり 1 犬 2 像 3 ネコ 4 池 5 出会い
    sc = 0 if t < T['run']+.55 else 1 if t < T['dgo']+.35 else 2 if t < T['sgo']+.35 else 3 if t < T['cgo']+.35 else 4 if t < T['meet']-.4 else 5
    CUT = [T['run']+.55, T['dgo']+.35, T['sgo']+.35, T['cgo']+.35, T['meet']-.4]
    v = camk(t, (0, (540, 1030, 1.1)), (T['stat']-.1, (540, 960, 1.0), .1), (T['sgo']+.35, (540, 1030, 1.1), .01), (T['lake']-.3, (540, 1060, 1.06), .1), (T['meet']-.4, (540, 1030, 1.12), .01), (T['face']+.2, (540, 1010, 1.3), .5), (T['g2'], (540, 1030, 1.1), .3), (T['end'], (540, 1030, 1.1), .3)); run_ = lambda q: rn(q*2.8, 1, a1=(110+16*math.sin(q*18), 130), head=-14)
    with view(c, v):
        st = [0, 500, 1100, 1700, 2300, 0][sc]; bg(c, st+(t-T['chase'])*700*(T['chase'] < t < T['end']), t)
        if sc == 0:
            x = seg(t, (0, 330), (T['g1'], 470), (T['run'], 480), (T['run']+.55, 1300)); w = fig(c, man, x, FL+60, A_(t, (0, lambda q: wk(wx(seg(q, (0, 330), (T['g1'], 470)), man), 1)), (T['g1'], ps(1, torso=-10, head=-10, a1=(150, 170), a2=(-60, -30), l1=(20, 0), l2=(-20, -20)), .1, out), (T['run'], run_, .1, inout)))
            if t < T['g1']: onh(c, w, 1); [note(c, w['head'][0]+90+i*40, w['head'][1]-60-60*((t+i*.4) % 1), 1.1, 1-((t+i*.4) % 1)) for i in (0, 1)]
            else: q = prog(t, T['g1'], .95); hat(c, lerp(500, 1500, q), 800-260*math.sin(q*2.6), 420*q)
            mark(c, '!', w['head'][0]+40, w['head'][1]-90, t, T['g1']+.12, INK, .5, 130); gusts(c, t, T['g1']-.12, .8)
        elif sc == 1:                                          # 犬の頭に
            q = prog(t, CUT[0], T['dog']-CUT[0]); go = max(0, t-T['dgo']); dx, dy = 700, FL+80; dog(c, dx, dy, -1, t, 'sit' if t < T['dgo'] else 'stand', 1.25, 2 if t > T['dog'] else .4, look=-6); hx, hy = dx-62, dy-318
            if t < T['dgo']: hat(c, lerp(-200, hx, q), lerp(560, hy, q)-120*math.sin(math.pi*q), 360*q, .95) if q < 1 else hat(c, hx, hy+4*math.sin(t*9), 0, .95, -1)
            else: hat(c, hx+go*2000, hy-go*900, go*900, .95)
            x = seg(t, (CUT[0]+.2, -200), (T['dog']+.5, 340), (T['dgo']+.05, 340), (T['dgo']+.35, 760)); w = fig(c, man, x, FL+60, A_(t, (0, run_), (T['dog']+.5, ps(1, torso=8, head=6, a1=(80, 96)), .15, inout), (T['dgo']-.45, ps(1, torso=26, a1=(94, 90)), .3, inout), (T['dgo']+.05, run_, .1, inout))); hearts(c, dx-60, hy-40, t, T['dog']+.1, T['dgo']-.2, .3, 70); gusts(c, t, T['dgo']-.15, .6)
        elif sc == 2:                                          # 銅像の頭に
            q = prog(t, CUT[1], T['stat']-CUT[1]); go = max(0, t-T['sgo']); br = 0xFF6F8F86; sx = 700; rect(c, sx-120, GT-250, 240, 280, 0xFFB4AEA4, r=6); rect(c, sx-140, GT-270, 280, 34, 0xFFC9C3B8, r=6); ws = fig(c, P_(br, scale=1.42), sx, GT-268, ps(-1, torso=-4, head=-8, a1=(120, 124), a2=(-30, 60)), g=False); hx, hy = ws['head'][0]-4, ws['head'][1]-30
            if t < T['sgo']: hat(c, lerp(-200, hx, q), lerp(700, hy, q)-160*math.sin(math.pi*q), 360*q, .9)
            else: hat(c, hx+go*2000, hy-go*900, go*900, .9)
            cl = inout(prog(t, T['climb'], .7)); x = seg(t, (CUT[1]+.1, -200), (T['climb']-.05, 470), (T['climb']+.7, 575)); fl = prog(t, T['sgo']+.02, .3)**2; w = fig(c, man, x-40*fl, lerp(FL+50, GT-190, cl)+300*fl, A_(t, (0, run_), (T['climb']-.05, lambda q: ps(1, torso=10, head=-24, a1=(150+14*math.sin(q*14), 165), a2=(120-14*math.sin(q*14), 150), l1=(70+20*math.sin(q*14), -30), l2=(20-20*math.sin(q*14), -60)), .12, inout), (T['sgo']-.35, ps(1, torso=6, head=-26, a1=(156, 158), a2=(60, 100), l1=(20, 0), l2=(-10, -30)), .2, inout), (T['sgo'], ps(1, torso=-30, a1=(140, 170), a2=(-140, -170), l1=(50, 20), l2=(-10, -30)), .1, out)), g=FL+50); bird(c, sx-110, GT-268, 1, t, 1.1, bob=math.sin(t*9)); gusts(c, t, T['sgo']-.15, .6)
        elif sc == 3:                                          # ネコのベッドに
            q = prog(t, CUT[2], T['cat']-CUT[2]); go = max(0, t-T['cgo']); bx = 690; shadow(c, bx-230, bx+230, FL+24, 1.3); rect(c, bx-230, FL-130, 460, 26, WOOD, r=8); rect(c, bx-230, FL-250, 460, 24, WOOD, r=8); rect(c, bx-230, FL-200, 460, 24, WOOD, r=8); [rect(c, bx+d*180-10, FL-240, 20, 264, INK, r=5) for d in (-1, 1)]; hx, hy = bx, FL-132
            if t < T['cat']: hat(c, lerp(-200, hx, q), lerp(560, hy-20, q)-120*math.sin(math.pi*q), 360*q+180*q, 1.1)
            elif t < T['cgo']: hat(c, hx, hy-52, 180, 1.35); k = prog(t, T['cat']+.05, .3); kitty(c, lerp(bx+330, hx, k), lerp(FL+30, hy-26, k)-160*math.sin(math.pi*k), -1, C_.c_leap if k < 1 else nap(t), t, .82, g=False); hat_front(c, hx, hy)
            else: x_ = hx+go*1900; y_ = hy-20-go*1000; hat(c, x_, y_, 180+16*math.sin(t*20), 1.35); kitty(c, x_, y_-10, -1, dict(C_.c_sit, eye=1.2), t, .82, g=False); mark(c, '!?', hx-250, 760, t, T['cgo'], INK, .4, 130)
            x = seg(t, (CUT[2]+.1, -200), (T['cat']+.35, 330), (T['cgo']+.1, 330), (T['cgo']+.35, 620)); w = fig(c, man, x, FL+70, A_(t, (0, run_), (T['cat']+.35, ps(1, torso=10, head=12, a1=(40, 60)), .15, inout), (T['cat']+.7, lambda q: ps(1, torso=26, head=6, a1=(84+4*math.sin(q*9), 80)), .2, inout), (T['cgo']+.05, run_, .1, inout))); gusts(c, t, T['cgo']-.15, .6)
        elif sc == 4: lake(c, t)
        else: meet(c, t)
    for a in CUT: flash(c, t, a, .16)
    if t > T['end']: flash(c, t, T['end']+.02, .5)
def hat_front(c, x, y):
    c.save(); c.clipRect(skia.Rect.MakeLTRB(x-120, y-34, x+120, y+60)); hat(c, x, y-52, 180, 1.35); c.restore()
def lake(c, t):
    from t11_ducks import duck
    rect(c, 380, GT+30, 1700, 900, 0xFF7CC4E4); rect(c, 380, GT+30, 1700, 14, 0xFFBFE8F8); [c.drawOval(skia.Rect.MakeLTRB(420+(i*170+t*24) % 1200, GT+90+(i*67) % 380, 540+(i*170+t*24) % 1200, GT+100+(i*67) % 380), P(WHITE, .5)) for i in range(12)]; go = max(0, t-T['dive']); q = prog(t, T['lake']-.3, .7); dx = 760+30*math.sin(t); dy = GT+190+6*math.sin(t*3); sunk = t > T['dive']+.3
    kitty(c, lerp(500, 150, prog(t, T['lake']-.4, .5)), lerp(700, FL+110, prog(t, T['lake']-.4, .5)), -1, C_.c_down if t < T['lake']+.1 else C_.c_smug, t, .8, g=FL+110)
    if t < T['wet']: hat(c, lerp(-100, dx+34, q), lerp(700, dy-104, q)-160*math.sin(math.pi*q), 360*q, .82) if t < T['dive']+.12 else None
    duck(c, dx+max(0, go-.1)*500, dy-max(0, go-.1)*500*(go > .1), 1.25, 1, t, 0, 0, wing=1 if go > .1 else 0)
    if t < T['dive']+.3:
        x = seg(t, (T['lake']-.4, -260), (T['duck_']-.1, 250), (T['dive']-.05, 250), (T['dive']+.3, 740)); y = FL+60-hop(t, T['dive']-.05, .5, 300)+90*prog(t, T['dive']+.05, .25); fig(c, man, x, y, A_(t, (0, lambda q: rn(q*2.8, 1, a1=(110, 130))), (T['duck_']-.1, ps(1, torso=16, a1=(90, 90)), .15, inout), (T['dive']-.3, ps(1, torso=30, a1=(-40, -60), a2=(-50, -70), l1=(60, -20), l2=(30, -40)), .18, inout), (T['dive']-.05, ps(1, torso=76, head=-20, a1=(104, 104), a2=(96, 100), l1=(-70, -80), l2=(-76, -90)), .1, out)), g=False)
    u = t-T['dive']-.3
    if 0 < u < .9: [circ(c, 740+math.cos(a)*r*u*3, GT+190-abs(math.sin(a))*r*u*5+900*u*u, 24*(1-u), WHITE) for a in np.linspace(.2, 2.9, 11) for r in (110,)]; [c.drawOval(skia.Rect.MakeLTRB(740-200*u*(i+1), GT+190-40*u*(i+1), 740+200*u*(i+1), GT+190+40*u*(i+1)), P(WHITE, .8*(1-u), 8)) for i in range(2)]
    if t > T['dive']+.8:                                       # ずぶぬれで帽子を高く
        k = back(prog(t, T['dive']+.8, .2)); c.save(); c.clipRect(skia.Rect.MakeLTRB(-600, -600, 1800, GT+200)); w = fig(c, man, 740, GT+470-150*k, ps(-1, torso=-4, head=-6, a1=(150, 172), a2=(-20, 10)), g=False); h = w['a1h']; hat(c, h[0], h[1]-10, 8*math.sin(t*8), .85, -1); c.restore(); [tear(c, w['head'][0]-60+i*30, w['head'][1]+30+((t*260+i*50) % 200), 1.1, .9) for i in range(5)]; c.drawOval(skia.Rect.MakeLTRB(640, GT+180, 840, GT+214), P(WHITE, .7, 7)); lines(c, h[0], h[1]-40, 12, 110, 150, GOLD, back(prog(t, T['dive']+.95, .15)), 180, 360, 10) if t > T['dive']+.95 else None
def meet(c, t):
    ch = t > T['chase'] and t < T['end']; loop_ = t > T['end']
    if loop_: 
        w = fig(c, man, lerp(300, 330, prog(t, T['end'], 1.)), FL+60, wk(wx(330, man)+(t-DUR)*1., 1)); onh(c, w, 1); return
    mx = seg(t, (T['meet']-.4, 130), (T['face'], 330), (T['swap']-.2, 330), (T['swap'], 390), (T['g2'], 390), (T['chase'], 360)); gx = seg(t, (T['meet']-.4, 1180), (T['face'], 750), (T['swap'], 700), (T['g2'], 700), (T['chase'], 610))
    wet = t < T['swap']; blow = pulse(t, T['g2']-.1, T['g2']+.8, .15, .3)
    mp = A_(t, (0, lambda q: wk(q*1.4, 1, .8, head=10)), (T['face']-.1, ps(1, torso=-4, head=0, a1=(30, 60)), .15, inout), (T['swap']-.2, ps(1, torso=6, a1=(84, 90), a2=(70, 80)), .2, inout), (T['on_'], ps(1, torso=-4, a1=(136, 200), a2=(-10, 0)), .2, inout), (T['on_']+.5, lambda q: ps(1, torso=0, head=6+4*math.sin(q*6), a1=(-30, -60), a2=(-10, 0)), .2, inout), (T['g2'], ps(1, torso=-10, head=-14, a1=(150, 170), a2=(-50, -20)), .1, out), (T['laugh'], lambda q: ps(1, torso=-10+4*math.sin(q*24), head=-10, a1=(40, 110), a2=(30, 100)), .15, inout), (T['chase'], lambda q: rn(q*2.8, 1, a1=(110, 130)), .1, inout))
    gp_ = A_(t, (0, lambda q: rn(-q*2.4, -1, a1=(110, 130))), (T['face']-.1, ps(-1, torso=-4, head=0, a1=(30, 60)), .15, inout), (T['swap']-.2, ps(-1, torso=4, a1=(84, 90), a2=(70, 80)), .2, inout), (T['on_'], ps(-1, torso=-4, a1=(100, 180), a2=(90, 170)), .2, inout), (T['on_']+.5, lambda q: ps(-1, torso=0, head=8+4*math.sin(q*6+1), a1=(-20, -50), a2=(-30, -60)), .2, inout), (T['g2'], ps(-1, torso=-10, head=-14, a1=(130, 160), a2=(-50, -20)), .1, out), (T['laugh'], lambda q: ps(-1, torso=-10+4*math.sin(q*24+1), head=-10, a1=(40, 110), a2=(30, 100)), .15, inout), (T['chase'], lambda q: rn(q*2.8+.4, 1, a1=(110, 130)), .1, inout))
    # それぞれ相手の持ち物が飛んできている
    wm = fig(c, man, mx, FL+60, mp); wg = fig(c, gal, gx, FL+60, gp_)
    if wet: [tear(c, wm['head'][0]-50+i*34, wm['head'][1]+60+((t*220+i*60) % 260), 1., .8) for i in range(4)]
    if t < T['face']-.25:
        h = wm['a1h']; hat(c, *wm['a2h'], 90, .8); q = prog(t, T['meet']-.4, .7); flying_scarf(c, lerp(1500, wm['head'][0]+20, q), lerp(500, wm['head'][1]+60, q), t)
    elif t < T['swap']: 
        neck(c, wm, t, 1); qh = prog(t, T['face']-.25, .35); a, b = wm['a2h'], (wg['head'][0], wg['head'][1]-28); hat(c, lerp(a[0], b[0], qh), lerp(a[1], b[1], qh)-240*math.sin(math.pi*qh), 360*qh, .74 if qh == 1 else .8, -1)
    elif t < T['g2']: onh(c, wm, 1); neck(c, wg, t, -1)
    q2 = prog(t, T['g2'], 1.5)
    if t >= T['g2']:
        hx = 470+q2*600 if t < T['chase'] else 960+30*math.sin(t*3); hat(c, hx, 690-120*math.sin(q2*3)+20*math.sin(t*4), 30*math.sin(t*5), .85); flying_scarf(c, 760+q2*180 if t < T['chase'] else 900+30*math.sin(t*2.4), 480+40*math.sin(t*3), t); gusts(c, t, T['g2']-.12, .8); 
        if ch: gusts(c, t, T['chase']+.3, 1.2)
    for m_ in (T['face'],): mark(c, '!', mx+20, wm['head'][1]-120, t, m_, INK, .5, 120); mark(c, '!', gx-20, wm['head'][1]-120, t, m_, INK, .5, 120)
    hearts(c, 545, wm['head'][1]-30, t, T['on_']+.3, T['g2'], .2, 60); (ha(c, *wm['head'], t, T['laugh'], T['chase']-T['laugh'], HERO, -1), ha(c, *wg['head'], t, T['laugh'], T['chase']-T['laugh'], GIRL, 1)); (hearts(c, 480, 820, t, T['chase'], T['end'], .3, 140) if ch else None)
def sound(m):
    m.M('odekakebiyori', 0, T['g1'], 0, 1., .1, .05); m.M('yukiusaginokakekko', T['run'], T['dive']+.2, 13, 1., .1, .05); m.M('hatsukoinotameiki', T['meet'], T['g2'], 20, 1.05, .3, .1); m.M('odekakebiyori', T['laugh'], DUR, 30, 1.1, .1, .3)
    m.steps(0, T['g1'], .3, .2); m.E(.1, 'whistle2', .12, .75); 
    for a, d in ((T['g1']-.12, 1.), (T['dgo']-.15, .8), (T['sgo']-.15, .8), (T['cgo']-.15, .8), (T['g2']-.12, 1.2)): m.gust(a, d, .55); m.E(a+.1, 'swish2_1', .24, .4)
    m.E(T['g1']+.12, 'surprise', .3, .5); [m.E(a, 'start_running', .3, d, fo=.1) for a, d in ((T['run'], .5), (T['run']+.8, .6), (T['dgo']+.4, .6), (T['sgo']+.4, .6), (T['cgo']+.45, .5))]; [m.E(a, 'poyo', .36, pitch=p) for a, p in ((T['dog'], 1.), (T['stat'], 1.1), (T['cat'], 1.2), (T['duck_']-.1, 1.3))]
    m.E(T['dog']+.1, 'maltese_dog1', .34); m.E(T['climb'], 'limp', .24, .6); m.E(T['sgo']+.3, 'put_large_bag', .4); m.E(T['cat']+.35, 'cat_purring', .3, .7); m.E(T['cgo'], 'cat5a', .4, .5); m.put(T['duck_']+.1, quack(.16, 280), .2); m.E(T['dive']-.05, 'swish1_1', .3, .3); m.E(T['dive']+.28, 'splash_water', .8, 1.0, fo=.3); m.put(T['dive']+.15, quack(.16, 300), .24); m.E(T['dive']+.95, 'sp_glock', .5)
    m.E(T['face'], 'by_chance', .3); m.E(T['swap'], 'poyo', .2); m.E(T['on_']+.2, 'sp_celesta', .4); m.E(T['g2']+.1, 'surprise', .3, .5); m.E(T['laugh'], 'short_clap1', .1, .15); m.E(T['chase'], 'start_running', .4, 1.8, fo=.3)
if __name__ == '__main__': main(paint, sound, DUR)
