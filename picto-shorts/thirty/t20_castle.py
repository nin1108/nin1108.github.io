"""20. 砂のお城: 波とのたたかい"""
from kit import *
DUR = 19.8; kid = P_(KID, 'm', 6, scale=1.6); SEA = 0xFF4FB3D9; SAND = 0xFFF3DDA8; SD2 = 0xFFDDBB7A; CX = 520; BY = FL+60
T = dict(b1=.3, w1=2.0, b2=3.2, w2=4.9, cry=5.8, crab=6.6, idea=7.6, b3=8.4, done=10.8, tide=11.6, stop=12.6, gift=13.3, top=14.2, cheer=14.7, night=15.6, live=16.4, morn=18.2, end=19.0)
def tower(c, x, y, w, h, n=3, k=1., roof=None):
    h *= k
    if h < 4: return
    poly(c, [(x-w/2-6, y), (x+w/2+6, y), (x+w/2, y-h), (x-w/2, y-h)], SD2); rect(c, x-w/2-8, y-h-14, w+16, 24, 0xFFE8C98A, r=5); [rect(c, x-w/2-8+i*(w+16-w/(n+.6))/(n-1), y-h-34, w/(n+.6), 26, 0xFFE8C98A, r=4) for i in range(n)]; rect(c, x-9, y-h*.62, 18, 30*min(1, h/90), 0xFF9A7440, r=9)
def castle(c, k, t, lvl=1, lit=0, melt=0):
    """k: 建ち具合 (0〜1)、lvl 1 小さい城 2 中くらい 3 大きな城"""
    if k <= 0: return
    with at(c, CX, BY, 1, 0): 
        c.save(); c.scale(1+.25*melt, max(.02, 1-melt)); q = lambda a, b: clamp((k-a)/(b-a)); 
        if lvl == 3: tower(c, -190, -6, 96, 300, 3, out(q(.35, .7))); tower(c, 190, -6, 96, 300, 3, out(q(.4, .75))); tower(c, 0, -20, 150, 430, 4, out(q(.55, 1.)))
        if lvl >= 2: tower(c, -105, 0, 90, 190, 3, out(q(.1, .5))); tower(c, 105, 0, 90, 190, 3, out(q(.2, .6)))
        s = [0, 1., 1.05, 1.15][lvl]; poly(c, [(-130*s, 0), (130*s, 0), (112*s, -104*s*out(q(0, .4))), (-112*s, -104*s*out(q(0, .4)))], 0xFFE4C384); [rect(c, -112*s+i*50*s, -104*s*out(q(0, .4))-22, 34*s, 26, 0xFFE4C384, r=4) for i in range(5)] if k > .15 else None; c.drawArc(skia.Rect.MakeLTRB(-34*s, -66*s*out(q(0, .4)), 34*s, 60*s*out(q(0, .4))), 180, 180, True, P(0xFF8A6535))
        if lvl == 1: tower(c, 0, -80, 84, 110, 3, out(q(.4, 1.)))
        if lit: [(glow(c, x, y, 60, 0xFFFFC94A, .8*lit), circ(c, x, y, 10, 0xFFFFE9A8, lit)) for x, y in ((-190, -170), (190, -170), (-105, -106), (105, -106), (0, -270), (0, -40))]
        c.restore()
def crab(c, x, y, t, s=1., walk=0, claw=0, col=0xFFE8583F, eye=1):
    with at(c, x, y-6*abs(math.sin(t*20))*walk, s):
        shadow(c, -56, 56, 4, .8); [poly(c, [(d*30, -26), (d*(58+i*6), -30+i*10+6*math.sin(t*22+i*2)*walk), (d*(64+i*4), 2)], mixc(col, INK, .12), stroke=8, close=False) for d in (-1, 1) for i in range(3)]
        for d in (-1, 1): a = math.radians(28+34*claw+10*math.sin(t*9+d)); hx, hy = d*(44+44*math.cos(a)), -40-48*math.sin(a); poly(c, [(d*36, -36), (hx, hy)], col, stroke=13, close=False); q = skia.Path(); q.addCircle(hx+d*8, hy-10, 22); c.drawPath(q, P(col)); poly(c, [(hx+d*8, hy-8), (hx+d*4, hy-38), (hx+d*20, hy-34)], SAND)
        c.drawOval(skia.Rect.MakeLTRB(-52, -58, 52, 0), P(col)); [poly(c, [(d*17, -50), (d*19, -76)], col, stroke=7, close=False) for d in (-1, 1)]; [circ(c, d*19, -82, 13, WHITE) for d in (-1, 1)] if eye else None; [circ(c, d*19+2, -81, 6, INK) for d in (-1, 1)] if eye else None; c.drawArc(skia.Rect.MakeLTRB(-14, -34, 14, -14), 20, 140, False, P(INK, stroke=5))
def shell(c, x, y, s=1., rot=0):
    with at(c, x, y, s, rot): q = skia.Path(); q.moveTo(0, 30); q.cubicTo(-66, 10, -56, -44, 0, -46); q.cubicTo(56, -44, 66, 10, 0, 30); q.close(); c.drawPath(q, P(0xFFF6A8B8)); [poly(c, [(0, 28), (dx, -38+abs(dx)*.35)], WHITE, stroke=5, close=False) for dx in (-34, -17, 0, 17, 34)]; rect(c, -14, 22, 28, 14, 0xFFF6A8B8, r=5)
def shore(t):
    """波打ちぎわの x (これより右が海)"""
    base = 900+16*math.sin(t*1.7)
    for a, d in ((T['w1'], 340), (T['w2'], 330)): u = t-a+.55; base -= (d+300)*math.sin(math.pi*clamp(u/1.5))**1.4 if 0 < u < 1.5 else 0
    u = t-T['tide']; 
    if u > 0: base -= 175*inout(clamp(u/.9))*(1-inout(prog(t, T['gift']+.2, .8)))
    return base
def beach(c, t, n):
    sky = mixc(0xFF7FD0EE, 0xFF18204C, n); ev = pulse(t, T['cheer'], T['night']+.6, .9, .6)*(1 if t < T['night']+.6 else 0); mo = pulse(t, T['morn']-.4, T['end']+.4, .4, .5); sky = mixc(mixc(sky, 0xFFF59A5C, ev*.8), 0xFFF7B98A, mo*.7); c.drawRect(skia.Rect.MakeLTRB(-900, -900, 2000, -99), P(sky)); grad(c, -100, 1120, sky, mixc(0xFFF0FAFA, 0xFF45508C, n), -900, 2000); [circ(c, (i*173) % 1300-100, (i*97) % 800, 4, WHITE, n) for i in range(24)]; circ(c, 830, 300, 56, 0xFFFFF3C4, n); sun(c, 250, lerp(380, 1000, ev) if n < .5 and mo < .1 else lerp(1100, 700, prog(t, T['morn']-.2, 1.4)), 60, t) if n < .9 else None; [cloud_(c, x+14*math.sin(t*.4+i), y, s, mixc(WHITE, sky, .1+.6*n)) for i, (x, y, s) in enumerate(((560, 430, 1.2), (900, 560, .9), (120, 640, .8)))]
    rect(c, -900, 1110, 2900, 640, mixc(SEA, 0xFF22305F, n)); [c.drawOval(skia.Rect.MakeLTRB((i*210+t*30) % 1700-300, 1140+i*37 % 170, (i*210+t*30) % 1700-180, 1148+i*37 % 170), P(WHITE, .5)) for i in range(12)]; c.drawOval(skia.Rect.MakeLTRB(-1200, 1270, 1500, 2700), P(mixc(SAND, 0xFF5A5478, n*.75))); rect(c, -900, 1700, 3000, 900, mixc(SAND, 0xFF5A5478, n*.75)); [circ(c, (i*137) % 1200-60, 1420+(i*83) % 440, 5, mixc(SD2, 0xFF4A4468, n)) for i in range(26)]
def sea(c, t, n):
    x = shore(t); q = skia.Path(); q.moveTo(2100, 1240)
    q.lineTo(x+190, 1240); [q.lineTo(x+190-190*k+18*math.sin(k*9+t*3)-120*max(0, k-.55), 1240+k*760) for k in np.linspace(0, 1, 26)]; q.lineTo(2100, 2000); q.close(); c.drawPath(q, P(mixc(SEA, 0xFF22305F, n), .9)); q2 = skia.Path(); [(q2.moveTo if i == 0 else q2.lineTo)(x+190-190*k+18*math.sin(k*9+t*3)-120*max(0, k-.55), 1240+k*760) for i, k in enumerate(np.linspace(0, 1, 26))]; c.drawPath(q2, P(WHITE, .95, 30)); [circ(c, x+190-190*k+18*math.sin(k*9+t*3)-120*max(0, k-.55)+22, 1240+k*760, 17+7*math.sin(k*40+t*5), WHITE) for k in np.linspace(.05, .95, 16)]
def paint(c, t):
    n = inout(prog(t, T['night'], .6))*(1-inout(prog(t, T['morn']-.4, .6))); v = camk(t, (0, (540, 1080, 1.12)), (T['cry'], (420, 1130, 1.34), .4), (T['b3']-.1, (540, 1040, 1.06), .4), (T['tide'], (600, 1090, 1.16), .5), (T['gift'], (640, 1180, 1.4), .4), (T['top']-.1, (520, 1020, 1.12), .3), (T['live']-.2, (520, 1120, 1.34), .6), (T['end']-.2, (540, 1080, 1.12), .4))
    with view(c, v, shake(t, (T['w1'], 9), (T['w2'], 11))):
        beach(c, t, n)
        # 城
        if t < T['w1']+.5: castle(c, prog(t, T['b1'], 1.3), t, 1, 0, prog(t, T['w1']-.02, .35))
        elif on(t, T['b2'], T['w2']+.5): castle(c, prog(t, T['b2'], 1.4), t, 2, 0, prog(t, T['w2']-.02, .35))
        elif t >= T['b3'] and t < T['end']: castle(c, prog(t, T['b3'], T['done']-T['b3']-.2), t, 3, n, 0)
        for a in (T['w1'], T['w2']):                             # くずれたあとの砂
            if on(t, a+.25, (T['b2'] if a == T['w1'] else T['b3'])+.2): c.drawOval(skia.Rect.MakeLTRB(CX-150, BY-34, CX+150, BY+16), P(SD2))
        if t > T['b3'] and t < T['end']:                         # お堀
            k = inout(prog(t, T['b3']+1.4, .8)); c.drawArc(skia.Rect.MakeLTRB(CX-330, BY-90, CX+330, BY+84), 0-0, 180*k, False, P(mixc(0xFFC9A562, 0xFF4A4468, n*.7), stroke=34)); w = inout(prog(t, T['stop']-.3, .7)); (c.drawArc(skia.Rect.MakeLTRB(CX-330, BY-90, CX+330, BY+84), 0, 180*w, False, P(mixc(SEA, 0xFF22305F, n), stroke=24)) if w > 0 else None)
        if on(t, T['top'], T['end']): k = back(prog(t, T['top'], .2)); shell(c, CX, BY-20-430-60, .95*k); lines(c, CX, BY-510, 12, 80, 120, GOLD, k, 0, 360, 9, 1-prog(t, T['top']+.7, .4)) if t < T['top']+1.1 else None
        # カニたち
        if t > T['crab']-.7 and t < T['end']:
            cx = seg(t, (T['crab']-.7, 60), (T['crab'], 330), (T['b3']-.2, 330), (T['b3']+.2, 200)); build = on(t, T['b3'], T['done']); 
            if t < T['b3']: crab(c, cx, FL+150, t, .95, 1 if t < T['crab'] or t > T['b3']-.2 else 0, 1 if on(t, T['crab'], T['idea']) or t > T['idea'] else .2)
            else:
                for i in range(6):
                    bx = [180, 330, 730, 860, 440, 630][i]; a = T['b3']+i*.12; q = prog(t, a, .4); live = t > T['live']-.3; LV_ = [(CX-190, BY-340), (CX+190, BY-340), (CX-105, BY-220), (CX+105, BY-220), (CX, BY-6), (CX+290, FL+190)][i]; q2 = inout(prog(t, T['live']-.3+i*.1, .5)); y0 = FL+140+(i % 3)*34; x_ = lerp(-120 if i % 2 else 1200, bx, out(q)); jx = 26*math.sin(t*5+i) if build else 0; jy = 34*abs(math.sin((t-T['cheer'])*8+i)) if on(t, T['cheer'], T['night']) else 0
                    crab(c, lerp(x_+jx, LV_[0], q2), lerp(y0, LV_[1], q2)-jy, t+i*.3, .8 if i else .95, 1 if q < 1 or build or 0 < q2 < 1 else 0, 1 if on(t, T['cheer'], T['night']) else .4, (0xFFE8583F, 0xFFF08A3E, 0xFFD9485A)[i % 3])
                    if build and i % 2 == 0: u = (t*1.6+i*.3) % 1; circ(c, lerp(x_, CX+(i-2)*40, u), lerp(y0-60, BY-200, u)-120*math.sin(math.pi*u), 16, SD2)
        # 波が運んだ貝がら
        if on(t, T['stop'], T['top']): 
            sx = seg(t, (T['stop'], 1000), (T['gift'], 760)); (shell(c, sx, FL+130, .95, 20*math.sin(t*5)) if t < T['gift']+.45 else None); [spark4(c, 760+dx, FL+110+dy, 26*abs(math.sin(t*7+dx)), GOLD) for dx, dy in ((-60, -50), (60, -40), (0, -90))] if on(t, T['gift']-.1, T['gift']+.45) else None
        # 子ども
        if t < T['night']+.7 or t > T['morn']-.3:
            kx = seg(t, (0, 250), (T['cry'], 250), (T['b3'], 250), (T['b3']+.3, 260), (T['gift']-.1, 260), (T['gift']+.2, 640), (T['gift']+.5, 640), (T['top']-.15, 330), (T['night'], 330), (T['night']+.7, -200)) if t < T['morn']-.4 else seg(t, (T['morn']-.3, -200), (T['end'], 240), (DUR, 250)); ky = FL+70-(330*inout(prog(t, T['top']-.35, .25))*(1-inout(prog(t, T['top']+.25, .2))) if on(t, T['top']-.4, T['top']+.5) else 0); w = fig(c, kid, kx, ky, A_(t, *KACT), g=FL+70)
            f = 1
            if True:
                with onhead(c, w, 1): r = w['r']; c.drawArc(skia.Rect.MakeLTRB(-r*1.05, -r*1.15, r*1.05, r*.7), 180, 180, True, P(GOLD)); c.drawOval(skia.Rect.MakeLTRB(-r*1.6, -r*.4, r*1.6, -r*.06), P(GOLD))
            if on(t, .1, T['w1']-.4) or on(t, T['b2'], T['w2']-.4) or on(t, T['b3'], T['done']): h = w['a1h']; capsule(c, h, (h[0]+30, h[1]+20), 8, 7, P(0xFFE8493A)); c.drawOval(skia.Rect.MakeLTRB(h[0]+18, h[1]+4, h[0]+64, h[1]+52), P(0xFFE8493A)); [circ(c, h[0]+70+20*i, h[1]-10-50*((t*3+i*.3) % 1), 9, SD2, 1-((t*3+i*.3) % 1)) for i in range(3)]
            if on(t, T['gift']+.45, T['top']-.05): h = w['a1h']; shell(c, h[0], h[1]-20, .95)
            if on(t, T['cry'], T['crab']+.3): [tear(c, w['head'][0]+d*(36+44*u), w['head'][1]+10-70*u*(1-u)*2+50*u, 1.2, 1-u) for d, u in ((1, (t*1.8) % 1), (-1, (t*1.8+.5) % 1))]
            for a in (T['w1'], T['w2']): mark(c, '!!', w['head'][0]+50, w['head'][1]-90, t, a, INK, .6, 120)
            mark(c, '!', w['head'][0]+60, w['head'][1]-80, t, T['idea'], INK, .6, 130)
        if on(t, T['w1']-.45, T['w1']-.05) or on(t, T['w2']-.45, T['w2']-.05) or on(t, T['tide']+.2, T['stop']): mark(c, '!?', 700, 900, t, T['tide']+.2, INK, .8, 140)
        bk = (780, FL+130); (poly(c, [(bk[0]-46, bk[1]-80), (bk[0]+46, bk[1]-80), (bk[0]+34, bk[1]), (bk[0]-34, bk[1])], 0xFF3F8FBF), c.drawArc(skia.Rect.MakeLTRB(bk[0]-44, bk[1]-124, bk[0]+44, bk[1]-36), 180, 180, False, P(0xFF3F8FBF, stroke=7))) if t < T['w1']-.2 or t > T['end'] else None
        sea(c, t, n)
        if on(t, T['w1']-.2, T['w1']+.5) or on(t, T['w2']-.2, T['w2']+.5): a = T['w1'] if t < 4 else T['w2']; u = prog(t, a-.2, .7); [circ(c, CX+80+i*38, BY-60-160*math.sin(math.pi*u)*(.5+.1*(i % 4)), 22*(1-u*.6), WHITE, 1-u*.6) for i in range(-4, 6)]
        if on(t, T['cheer'], T['night']): lines(c, CX, 900, 16, 330, 400, GOLD, back(prog(t, T['cheer'], .15)), 180, 360, 12); confetti(c, t, T['cheer'], 40, 5, 100, 700, d=1.6)
        if on(t, T['live']+.4, T['morn']): hearts(c, CX, BY-420, t, T['live']+.4, T['morn'], .3, 170); [note(c, 250+i*280, 900-70*((t*.8+i*.4) % 1), 1.3, 1-((t*.8+i*.4) % 1), WHITE) for i in range(3)]
        if on(t, T['stop']-.1, T['stop']+.5): impact(c, 740, FL+70, t, T['stop'], 70, WHITE, .4, 10)
    if t > T['end']-.35: flash(c, t, T['end'], .5, 0xFFF0D8)
DIG = lambda q: ps(1, torso=30+4*math.sin(q*12), head=2, a1=(56+16*math.sin(q*12), 60), a2=(40, 70), l1=(100, -20), l2=(60, -60))
KACT = [(0, DIG), (T['w1']-.4, ps(1, torso=-8, a1=(140, 165), a2=(-130, -160)), .15, back), (T['w1']+.02, ps(1, torso=-14, head=-6, a1=(100, 140), a2=(-90, -130), l1=(26, 0), l2=(-20, -30)), .1, out), (T['w1']+.7, ps(1, torso=8, head=16, a1=(20, 40)), .2, inout), (T['b2']-.05, DIG, .15, inout), (T['w2']-.35, ps(1, torso=-8, a1=(140, 165), a2=(-130, -160)), .15, back), (T['w2']+.02, ps(1, torso=-14, head=-6, a1=(100, 140), a2=(-90, -130), l1=(26, 0), l2=(-20, -30)), .1, out), (T['cry'], lambda q: ps(1, torso=16, head=20+3*math.sin(q*20), a1=(60, 140), a2=(50, 130), l1=(125, 47), l2=(120, 52)), .25, inout), (T['crab']+.3, ps(1, torso=8, head=10, a1=(60, 90), a2=(40, 70), l1=(125, 47), l2=(120, 52)), .2, inout), (T['idea'], ps(1, torso=-8, a1=(150, 172), a2=(-20, 0)), .15, back), (T['b3'], DIG, .15, inout), (T['done']-.1, ps(1, torso=-6, head=-14, a1=(-40, -140), a2=(-50, -140), l1=(14, 0), l2=(-14, 0)), .2, back), (T['tide']+.2, lambda q: ps(1, torso=-6, head=-4, a1=(70, 140+6*math.sin(q*30)), a2=(60, 130)), .2, inout), (T['stop']+.3, ps(1, torso=6, head=6, a1=(40, 70)), .2, inout), (T['gift']-.1, lambda q: rn(q*3, 1), .1, inout), (T['gift']+.2, ps(1, torso=50, head=-10, a1=(40, 30), l1=(50, -30), l2=(0, -50)), .12, inout), (T['gift']+.5, lambda q: rn(-q*3, 1, a1=(120, 150)), .12, inout), (T['top']-.35, ps(1, torso=0, head=-14, a1=(120, 130), a2=(-20, 0), l1=(20, -30), l2=(-10, -60)), .1, out), (T['cheer']-.1, ps(1, torso=-8, a1=(150, 172), a2=(-150, -172), l1=(14, 0), l2=(-14, -16)), .12, back), (T['night']-.1, lambda q: wk(-q*2, -1, .8, a2=(-150, -170+14*math.sin(q*12))), .15, inout), (T['morn']-.3, lambda q: wk(q*2, 1, 1), 0, out), (T['end'], lambda q: DIG(q-DUR), .2, inout)]
def sound(m):
    m.E(0, 'cloud_beach1', .16, 15.6, 2, fi=.3, fo=.8, loop=True); m.E(T['night'], 'waves_on_beach2', .14, DUR-T['night'], 4, fi=.5, fo=.4, loop=True)
    m.M('natsuyasuminotanken', 0, T['w1']-.3, 0, .95, .1, .1); m.M('natsuyasuminotanken', T['b2'], T['w2']-.3, 14, .95, .1, .1); m.M('natsuyasuminotanken', T['b3']-.1, T['tide'], 28, 1.1, .1, .3); m.M('hoshinomatataki', T['night'], T['morn']+.2, 1, 1., .4, .4); m.M('natsuyasuminotanken', T['morn']+.2, DUR, 0, .9, .3, .2)
    for a, b in ((.1, T['w1']-.5), (T['b2'], T['w2']-.5), (T['b3'], T['done'])):
        for i in range(int((b-a)/.26)): m.E(a+i*.26, 'walk_on_snow', .24, .18, .3+.1*(i % 3))
    for a in (T['w1'], T['w2']): m.E(a-.4, 'splash_water', .5, .9, fo=.4); m.E(a-.5, 'cloud_beach2', .5, 1.3, 1, fi=.3, fo=.5); m.E(a+.05, 'surprise', .34, .5)
    m.E(T['cry'], 'sniffle', .36); m.E(T['cry']+.6, 'sniffle', .3); m.E(T['crab']-.6, 'dwarf_footsteps', .24, .6, fo=.1); m.E(T['crab'], 'poyo', .3, pitch=1.2); [m.E(T['crab']+.35+i*.16, 'click', .4) for i in range(4)]; m.E(T['idea'], 'sp_glock', .4); m.E(T['done']-.1, 'sp_celesta', .4); m.E(T['tide'], 'cloud_beach2', .5, 1.4, 1, fi=.4, fo=.5); m.E(T['tide']+.2, 'heartbeats', .4, 1., 0); m.E(T['stop'], 'poyo', .34); m.E(T['gift'], 'sp_glock', .36); m.E(T['top'], 'sp_glock', .5, pitch=1.2); m.E(T['cheer'], 'cheers2', .3, .9, fo=.3); m.E(T['cheer'], 'party_popper1', .4)
    m.E(T['live']-.2, 'dwarf_footsteps', .2, .9, fo=.2); m.E(T['live']+.5, 'sp_celesta', .3); m.E(T['morn'], 'swallows', .14, 1.4, fi=.2, fo=.3)
if __name__ == '__main__': main(paint, sound, DUR)
