"""26. くつ下: 片方だけ、いつも消える"""
from kit import *
DUR = 20.0; man = P_(HERO, scale=1.42); S1, S2 = 0xFF3F8FBF, 0xFFE8707E          # 青いくつ下、赤いくつ下
WX, WY = 700, FL-270
T = dict(put=.5, shut_=1.2, spin=1.4, ding=2.9, one=3.6, look=4.3, head=5.0, suck=5.7, land=6.7, wow=7.3, dance=8.0, find=9.3, love=10.0, beg=10.8, sad=11.6, idea=12.3, vow=13.0, burst_=14.2, back=15.2, wear=16.0, street=17.0, end=19.0)
def sock(c, x, y, col, t, s=1., f=1, eye='open', arm=0, rot=0, stripe=WHITE, shade_=0, veil=0, tie=0, wob=1, look=0, sh=True, a=1.):
    """立って歩くくつ下。足先が前"""
    if sh and rot == 0: shadow(c, x-40*s, x+70*s, y, .8)
    with at(c, x, y, s, rot+4*math.sin(t*6+x)*wob, s*f):
        q = skia.Path(); q.moveTo(-36, -190); q.lineTo(36, -190); q.lineTo(38, -70); q.cubicTo(60, -62, 96, -50, 96, -22); q.cubicTo(96, 2, 76, 2, 60, 2); q.lineTo(-4, 2); q.cubicTo(-40, 2, -42, -20, -40, -50); q.close(); c.save(); c.clipPath(q, doAntiAlias=True); c.drawPath(q, P(col)); [rect(c, -50, -160+i*36, 100, 15, stripe) for i in range(2)]; circ(c, 86, -12, 30, mixc(col, INK, .2)); circ(c, -34, -8, 30, mixc(col, INK, .2)); c.restore(); rect(c, -43, -208, 86, 32, mixc(col, WHITE, .35), r=12)
        if eye:
            for d in (-1, 1):
                ex = 6+d*17
                if eye == 'open': c.drawOval(skia.Rect.MakeLTRB(ex-11, -106, ex+11, -76), P(WHITE)); circ(c, ex+3+look, -90, 5.5, INK)
                elif eye == 'happy': c.drawArc(skia.Rect.MakeLTRB(ex-11, -100, ex+11, -78), 190, 160, False, P(INK, stroke=5))
                else: c.drawOval(skia.Rect.MakeLTRB(ex-11, -106, ex+11, -76), P(WHITE)); circ(c, ex, -83, 5.5, INK)
            [circ(c, 6+d*30, -70, 7, 0xFFFF9A9A, .8) for d in (-1, 1)]; c.drawArc(skia.Rect.MakeLTRB(-3, -76, 15, -60), 20 if eye != 'sad' else 200, 140, False, P(INK, stroke=4))
        if shade_: rect(c, -24, -104, 28, 20, INK, r=7); rect(c, 10, -104, 28, 20, INK, r=7); poly(c, [(0, -98), (12, -98)], INK, stroke=5, close=False)
        if arm is not None:
            for d in (-1, 1): aa = math.radians(arm+(10*math.sin(t*9+d) if wob else 0)); poly(c, [(d*34, -60), (d*(34+44*math.cos(aa)), -60-44*math.sin(aa))], mixc(col, INK, .2), stroke=9, close=False)
        if veil: q = skia.Path(); q.moveTo(-40, -200); q.quadTo(-96, -120, -80, -20); q.lineTo(-44, -40); q.close(); c.drawPath(q, P(WHITE, .85)); [circ(c, -20+i*20, -212, 11, (PINK2, WHITE)[i % 2]) for i in range(3)]
        if tie: poly(c, [(6, -48), (-14, -60), (-14, -36)], INK); poly(c, [(6, -48), (26, -60), (26, -36)], INK)
def flat(c, x, y, col, s=1., rot=0): sock(c, x, y, col, 0, s, 1, None, None, rot, wob=0, sh=False)
def washer(c, t, op=0, spin=0):
    j = 6*math.sin(t*70)*spin; x = WX+j; shadow(c, x-210, x+210, FL+14, 1.4); rect(c, x-205, WY-290, 410, 560, 0xFFF4F7F9, r=26); rect(c, x-205, WY-290, 410, 110, 0xFFDCE4EA, r=26); circ(c, x+140, WY-236, 30, 0xFF9AA9B5); rect(c, x-170, WY-256, 130, 44, INK, r=8); col = 0xFF7FE8C0; [rect(c, x-160+i*20, WY-244, 12, 20, col, r=2, a=1 if spin and int(t*8) % 6 >= i or t > T['ding'] and t < 6 and int(t*5) % 2 else .25) for i in range(6)]
    circ(c, x, WY+30, 168, 0xFFB4C0CC); circ(c, x, WY+30, 138, 0xFF2A3548)
    if spin:
        c.save(); q = skia.Path(); q.addCircle(x, WY+30, 134); c.clipPath(q, doAntiAlias=True); rect(c, x-140, WY+30+14*math.sin(t*20), 280, 140, 0xFF7CC4E4, a=.9); [flat(c, x+80*math.cos(t*13+i*3.1), WY+66+80*math.sin(t*13+i*3.1), col, .55, t*700+i*180) for i, col in enumerate((S1, S1))]; [circ(c, x+(i*47) % 240-120, WY+40+12*math.sin(t*14+i), 17, WHITE, .9) for i in range(9)]; c.restore()
    if op > .1: c.drawOval(skia.Rect.MakeLTRB(x-168-150*op, WY-136, x-168+60*op, WY+196), P(0xFFB4C0CC)); c.drawOval(skia.Rect.MakeLTRB(x-150-138*op, WY-112, x-168+38*op, WY+172), P(0xFFBFE0EC, .9))
    else: circ(c, x, WY+30, 136, 0xFFBFE0EC, .25); poly(c, [(x-80, WY+70), (x+10, WY-50)], WHITE, stroke=13, close=False, a=.6); circ(c, x+130, WY+30, 13, 0xFF8E9AA6)
def laundry(c, t): room(c, 0xFFE6E2F2, 0xFFF6F4FB, 0xFFC5BCD4); wind(c, 100, 470, 230, 290, 0, t); rect(c, 480, 690, 460, 20, 0xFFB9A6D0, r=6); [rect(c, 520+i*120, 690-h, 74, h, CONF[i], r=12) for i, h in enumerate((110, 86, 124))]; rect(c, 90, FL-130, 230, 150, 0xFFE0C39A, r=20); [poly(c, [(110+i*42, FL-128), (110+i*42, FL+16)], 0xFFC9A877, stroke=5, close=False) for i in range(5)]
def paint(c, t):
    if on(t, T['suck']+.5, T['back']-.0): return island(c, t)
    if on(t, T['street'], T['end']): return street(c, t)
    v = camk(t, (0, (540, 1030, 1.08)), (T['one'], (480, 1000, 1.3), .4), (T['head'], (600, 1080, 1.2), .4), (T['back'], (540, 1030, 1.08), .01), (T['wear']-.1, (480, 1150, 1.4), .4), (T['end'], (540, 1030, 1.08), .01))
    with view(c, v):
        laundry(c, t); spin = 1 if on(t, T['spin'], T['ding']) else 0; op = 1-inout(prog(t, T['shut_'], .2)) if t < 3 else inout(prog(t, T['ding']+.15, .2)) if t < T['end'] else 1; washer(c, t, op, spin)
        if t < T['suck']+.5 or t > T['end']:
            sk = prog(t, T['suck'], .5)**2; mx = seg(t, (0, 360), (T['shut_'], 360), (T['ding'], 350), (T['look'], 350), (T['head'], 380)) if t < T['end'] else 360
            c.save(); 
            if sk > 0: q = skia.Path(); q.addRect(skia.Rect.MakeLTRB(-600, -600, WX-60, 3000)); q.addCircle(WX, WY+30, 138); c.clipPath(q)
            p = A_(t, *ACT) if t < T['end'] else A_(0, *ACT); w = fig(c, man, lerp(mx, WX+160, sk), lerp(FL+30, WY+90, sk), p if sk < .02 else ps(1, rot=70*min(1, sk*2), torso=0, head=0, a1=(170, 176), a2=(160, 170), l1=(10+30*math.sin(t*30), 0), l2=(-10-30*math.sin(t*30), 0)), g=False if sk > .02 else None); c.restore()
            h = w['a1h']
            if t < T['put']+.35 or t > T['end']: q = prog(t, T['put'], .35) if t < 3 else 0; [flat(c, lerp(h[0]+i*34, WX-20, q), lerp(h[1]+60, WY+90, q)-90*math.sin(math.pi*q), S1, .62, 10+200*q) for i in (0, 1)]
            if on(t, T['one']-.35, T['suck']): flat(c, h[0]+8, h[1]+70, S1, .72, 8*math.sin(t*5))
            mark(c, '!?', w['head'][0]+100, w['head'][1]-70, t, T['one'], INK, .7, 140); (lines(c, WX, WY+30, 12, 190, 240, 0xFF9A7BD0, 1, 0, 360, 10, .5+.5*math.sin(t*16)) if on(t, T['look'], T['suck']+.5) else None); (glow(c, WX, WY+30, 240, 0xFFB08CF0, .7) if on(t, T['look'], T['suck']+.5) else None)
            if on(t, T['look'], T['head']):
                with bub(c, 330, 560, pulse(t, T['look'], T['head']), w['head'][0]-10, w['head'][1]-60, 180, 120): flat(c, -60, 66, S1, .6); text(c, '?', 66, 46, 130, INK)
        else:                                                # 帰ってきて、左右ちがうくつ下をはく
            u = prog(t, T['back']+.1, .45); mx = lerp(WX, 330, u); w = fig(c, man, mx, lerp(WY+120, FL+30, u)-200*math.sin(math.pi*u), A_(t, (0, ps(-1, torso=30, a1=(140, 160), a2=(-120, -150), l1=(60, 0), l2=(-20, -60))), (T['back']+.5, ps(1, torso=0, head=16, a1=(20, 40)), .2, inout), (T['wear'], ps(1, torso=26, head=16, a1=(40, 20), a2=(30, 10), l1=(60, -10), l2=(-4, -4)), .2, inout), (T['wear']+.5, ps(1, torso=-8, head=6, a1=(140, 165), a2=(-130, -160), l1=(26, 10), l2=(-10, -4)), .15, back)), g=FL+30 if u < 1 else None)
            for n, col, a in (('l1', S1, 0), ('l2', S2, .2)): 
                if t > T['wear']+a: wearsock(c, w, n, col)
            if t < T['wear']+.2: h = w['a1h']; [sock(c, h[0]+20+i*56, h[1]+40, col, t, .5, 1, 'happy', None, sh=False) for i, col in enumerate((S1, S2)) if t < T['wear']+.2*i]
            hearts(c, w['l1h'][0], w['l1h'][1]-60, t, T['wear']+.4, T['street'], .15, 70); lines(c, w['l1h'][0]-10, FL, 12, 130, 170, GOLD, back(prog(t, T['wear']+.45, .15)), 180, 360, 9) if t > T['wear']+.45 else None
    flash(c, t, T['suck']+.5, .3, 0xB08CF0); flash(c, t, T['back'], .3, 0xB08CF0); flash(c, t, T['street'], .25); flash(c, t, T['end'], .3)
def wearsock(c, w, n, col):
    h, e_ = w[n+'h'], w[n+'e']; a = (lerp(e_[0], h[0], .42), lerp(e_[1], h[1], .42)); capsule(c, a, h, 27, 25, P(col)); capsule(c, h, (h[0]+26, h[1]+2), 25, 19, P(mixc(col, INK, .14))); poly(c, [(lerp(e_[0], h[0], .6)-24, lerp(e_[1], h[1], .6)), (lerp(e_[0], h[0], .6)+24, lerp(e_[1], h[1], .6))], WHITE, stroke=9, close=False); poly(c, [(a[0]-24, a[1]), (a[0]+24, a[1])], mixc(col, WHITE, .35), stroke=15, close=False)
def palm(c, x, y, s, t):
    with at(c, x, y, s): q = skia.Path(); q.moveTo(-24, 0); q.quadTo(-4, -240, 50, -430); q.lineTo(76, -424); q.quadTo(34, -220, 30, 0); q.close(); c.drawPath(q, P(0xFFB98A5E)); [c.drawPath(leaf(62, -430, a+4*math.sin(t*1.6+i), 210), P((0xFF4E9A57, 0xFF66B06A)[i % 2])) for i, a in enumerate((-170, -140, -100, -40, -8, 18))]; [circ(c, 50+i*24, -410, 17, 0xFF8A5A3A) for i in range(2)]
def leaf(x, y, a, l): a = math.radians(a); q = skia.Path(); ex, ey = x+math.cos(a)*l, y+math.sin(a)*l*.7+70; q.moveTo(x, y); q.quadTo(x+math.cos(a)*l*.5, y+math.sin(a)*l*.7-50, ex, ey); q.quadTo(x+math.cos(a)*l*.45, y+math.sin(a)*l*.5+34, x, y); return q
LOST = [(130, FL+10, 0xFFF0A92E, 0), (250, FL-20, 0xFF7DB86A, 1), (900, FL+0, 0xFF9A7BD0, 0), (1000, FL+60, 0xFFE58D3C, 1), (110, FL+200, 0xFF5A6570, 1), (960, FL+230, 0xFF3F9A7A, 0), (420, FL+270, 0xFFD6588C, 0), (700, FL+290, 0xFFF3C648, 1)]
def island(c, t):
    """なくなったくつ下たちの楽園"""
    v = camk(t, (0, (540, 960, 1.0)), (T['find']-.2, (640, 1060, 1.26), .5), (T['idea'], (560, 1030, 1.1), .4), (T['vow']-.1, (580, 1050, 1.2), .4))
    with view(c, v, shake(t, (T['land'], 12))):
        c.drawRect(skia.Rect.MakeLTRB(-900, -900, 2000, -99), P(0xFFB8A2F0)); grad(c, -100, 1180, 0xFFB8A2F0, 0xFFFFE0D0, -900, 2000); sun(c, 800, 420, 78, t, 0xFFFFE08A); [cloud_(c, x+18*math.sin(t*.5+i), y, s, 0xFFFFF4F8) for i, (x, y, s) in enumerate(((200, 380, 1.4), (560, 560, 1.), (980, 640, 1.1)))]; rect(c, -900, 1160, 2900, 300, 0xFF7CC9DA); [c.drawOval(skia.Rect.MakeLTRB((i*200+t*30) % 1600-260, 1190+i*31 % 110, (i*200+t*30) % 1600-150, 1198+i*31 % 110), P(WHITE, .6)) for i in range(11)]; c.drawOval(skia.Rect.MakeLTRB(-700, 1290, 1780, 2900), P(0xFFFBE3B4)); palm(c, 60, FL-60, 1.15, t); palm(c, 960, FL-90, .95, t+1)
        poly(c, [(-60, 760), (1140, 700)], 0xFFB98A5E, stroke=5, close=False); [circ(c, x, 760-60*(x+60)/1200+14, 11, CONF[i % 5]) for i, x in enumerate(range(0, 1080, 90))]
        par = t > T['dance']; vow = t > T['vow']
        for i, (x, y, col, sh_) in enumerate(LOST):
            j = 46*abs(math.sin(t*7+i))*(1 if on(t, T['dance'], T['find']) or t > T['burst_'] else 0); hi = on(t, T['wow'], T['dance']); vx = x if not vow else [300, 210, 860, 960, 130, 1000, 420, 760][i]; vy = y if not vow else [FL-10, FL+70, FL-10, FL+70, FL+190, FL+200, FL+290, FL+300][i]; q = inout(prog(t, T['vow']-.1, .4)); sock(c, lerp(x, vx, q), lerp(y, vy, q)-j, col, t+i*.2, .92, 1 if x < 560 else -1, 'happy' if j > 1 or vow else 'open', 60 if hi or j > 1 or t > T['burst_'] else -30, stripe=(WHITE, 0xFFFFE9A8)[i % 2], shade_=sh_ and not vow)
        mx = seg(t, (T['suck']+.5, 420), (T['land'], 420), (T['find']-.1, 420), (T['find']+.2, 400), (T['vow'], 400), (T['vow']+.3, 590)); fall = prog(t, T['suck']+.5, T['land']-T['suck']-.5); y = lerp(-200, FL+60, fall*fall)
        w = fig(c, man, mx, y if not on(t, T['burst_']+.0, 99) else FL+60-(0 if t < T['back']-.4 else 900*prog(t, T['back']-.4, .4)**2), A_(t, *IACT), g=FL+60)
        if t < T['burst_'] and t > T['land']: h = w['a1h']; (sock(c, h[0]+10, h[1]+60, S1, t, .62, 1, 'open' if t < T['beg'] else 'sad', None, sh=False) if t < T['vow'] else None)
        puff(c, 420, FL+60, t, T['land'], 1.8, 0xFFFFF3D8)
        mark(c, '!!', w['head'][0]+80, w['head'][1]-70, t, T['wow'], INK, .6, 140)
        if t > T['find']-.3:                                   # 恋に落ちた青いくつ下と赤いくつ下
            q = inout(prog(t, T['vow'], .3)); bx = seg(t, (T['find']-.3, 900), (T['find']+.2, 720), (T['vow'], 720), (T['vow']+.3, 480)); rx_ = seg(t, (T['find']-.3, 1040), (T['find']+.2, 850), (T['vow'], 850), (T['vow']+.3, 720)); nod = 10*math.sin(t*20) if on(t, T['beg']+.2, T['sad']) else 0; j = 40*abs(math.sin(t*8))*(t > T['burst_']) ; lift = 900*prog(t, T['back']-.4, .4)**2 if t > T['back']-.4 else 0
            sock(c, bx+nod*.5, FL+70-j-lift, S1, t, 1., -1 if on(t, T['beg'], T['idea']) else 1, 'sad' if on(t, T['beg'], T['idea']) else 'happy', 20, rot=nod*.6, tie=vow); sock(c, rx_, FL+74-j-lift, S2, t+.5, 1., -1, 'sad' if on(t, T['beg'], T['idea']) else 'happy', 20, veil=vow); hearts(c, (bx+rx_)/2+10, FL-180, t, T['love']-.2, T['beg'], .18, 60); hearts(c, 600, FL-420, t, T['burst_'], T['back'], .12, 300)
            mark(c, '!', w['head'][0]+80, w['head'][1]-70, t, T['find']+.1, INK, .5, 130)
        if vow: k = back(prog(t, T['vow'], .3)); q = skia.Path(); q.moveTo(330, FL+40); q.lineTo(330, 900); q.cubicTo(330, 650, 870, 650, 870, 900); q.lineTo(870, FL+40); c.drawPath(q, P(0xFF66B06A, min(1, k), 20)); [circ(c, *p, 24*k, (PINK2, WHITE, 0xFFFFD75A)[i % 3]) for i, p in enumerate([(330, 1300), (330, 1160), (330, 1020), (336, 880), (380, 790), (460, 734), (560, 712), (660, 716), (760, 744), (834, 806), (868, 900), (870, 1040), (870, 1180), (870, 1310)])]
        if on(t, T['idea'], T['vow']): star(c, w['head'][0]+20, w['head'][1]-110, 48*pulse(t, T['idea'], T['vow']), GOLD)
        if t > T['burst_']: confetti(c, t, T['burst_'], 60, 6, 100, 800, d=2); [bell(c, x, 560, t, T['burst_'], .9, .9) for x in (300, 900)]
def street(c, t):
    u = t-T['street']
    with view(c, (540, 1130, 1.14)):
        grad(c, -300, GT, 0xFF9BD8F0, 0xFFF5FBF8, -600, 1700); city(c, t, 0, 0xFFC3D9E4, 0, off=0, n=9); ground(c, 0xFFD3CBBE); [rect(c, -500+i*330, FL+260, 190, 16, WHITE, r=5, a=.6) for i in range(8)]
        for i, (col, kd, s, a, f, k1, k2) in enumerate(((WIFE, 'w', 1.38, .1, -1, 0xFF7DB86A, 0xFF9A7BD0), (DAD, 'm', 1.45, .35, -1, 0xFFF0A92E, S2), (GIRL, 'f', 1.3, .6, -1, S1, 0xFFF3C648), (HERO, 'm', 1.42, 0, 1, S1, S2))):
            x = (-160+u*560) if f > 0 else 1250-(u-a)*430; w = fig(c, P_(col, kd, scale=s), x, FL+(70 if f > 0 else 20+i*14), wk(x/265*f, f, 1.05)); wearsock_f(c, w, 'l2', k2, f); wearsock_f(c, w, 'l1', k1, f)
            if i == 3: [note(c, w['head'][0]+60+j*40, w['head'][1]-60-60*((t+j*.4) % 1), 1.1, 1-((t+j*.4) % 1)) for j in (0, 1)]
def wearsock_f(c, w, n, col, f):
    h, e_ = w[n+'h'], w[n+'e']; a = (lerp(e_[0], h[0], .42), lerp(e_[1], h[1], .42)); capsule(c, a, h, 27, 25, P(col)); capsule(c, h, (h[0]+f*26, h[1]+2), 25, 19, P(mixc(col, INK, .14))); poly(c, [(a[0]-20, a[1]), (a[0]+20, a[1])], mixc(col, WHITE, .35), stroke=15, close=False)
ACT = [(0, ps(1, torso=6, head=6, a1=(60, 96), a2=(40, 90))), (T['put'], ps(1, torso=36, head=0, a1=(84, 80), a2=(70, 74), l1=(30, -10), l2=(-6, -26)), .2, inout), (T['shut_'], ps(1, torso=16, a1=(90, 86)), .15, inout), (T['spin'], lambda q: ps(1, torso=0, head=0, a1=(30, 110), a2=(-20, 10), l1=(8, 0), l2=(-6+8*abs(math.sin(q*9)), -4))), (T['ding'], ps(1, torso=-4, a1=(60, 110)), .1, back), (T['ding']+.2, ps(1, torso=40, head=0, a1=(80, 74), a2=(60, 64), l1=(30, -10), l2=(-6, -26)), .2, inout), (T['one']-.35, ps(1, torso=0, head=0, a1=(70, 110), a2=(-10, 0)), .2, inout), (T['one'], ps(1, torso=-12, head=-6, a1=(80, 120), a2=(-60, -20)), .1, back), (T['look'], ps(1, torso=0, head=-10, a1=(60, 100), m2=(30, 10)), .2, inout), (T['head'], lambda q: ps(1, torso=60+4*math.sin(q*9), head=6, a1=(60, 70), a2=(40, 60), l1=(40, -20), l2=(0, -30)), .25, inout)]
IACT = [(0, lambda q: ps(1, torso=0, rot=20*math.sin(q*9), a1=(150, 170), a2=(-150, -170), l1=(30, 0), l2=(-30, -30))), (T['land'], ps(1, torso=40, head=-10, a1=(60, 40), a2=(-60, -40), l1=(80, -30), l2=(50, -50)), .06, out), (T['land']+.35, ps(1, torso=0, head=-6, a1=(40, 80), a2=(-20, 0)), .2, inout), (T['wow'], ps(1, torso=-10, head=-10, a1=(70, 120), a2=(-110, -150)), .12, back), (T['dance'], lambda q: ps(1, torso=8*math.sin(q*7), a1=(60, 110+20*math.sin(q*7)), a2=(-120+30*math.sin(q*7), -150), l1=(20+14*math.sin(q*7), 0), l2=(-20+14*math.sin(q*7), -10)), .2, inout), (T['find'], ps(1, torso=-6, a1=(60, 110), a2=(-60, -20)), .12, back), (T['beg']-.2, ps(1, torso=16, head=4, a1=(56, 90), a2=(80, 84)), .2, inout), (T['sad'], ps(1, torso=10, head=22, a1=(40, 80), a2=(-6, 0)), .3, inout), (T['idea'], ps(1, torso=-6, head=-8, a1=(60, 100), a2=(120, 176)), .12, back), (T['vow'], lambda q: ps(1, torso=0, head=8, a1=(80, 120+5*math.sin(q*6)), a2=(-80, -120-5*math.sin(q*6)), l1=(6, 0), l2=(-6, 0)), .25, inout), (T['burst_'], ps(1, torso=-8, a1=(150, 172), a2=(-150, -172)), .12, back)]
def sound(m):
    m.M('pugtoosanpo', 0, T['one']-.05, 8, 1.0, .1, .05); m.M('yuuenchi', T['dance']-.6, T['beg'], 10, 1., .3, .2); m.M('hidamari', T['idea'], T['back']-.2, 0, 1.05, .2, .2); m.M('pugtoosanpo', T['wear'], DUR, 24, 1.1, .1, .4)
    m.E(T['put']+.3, 'put_large_bag', .2); m.E(T['shut_'], 'cl_washer', .5, .4); m.E(T['spin'], 'washer_dehydration', .34, T['ding']-T['spin'], 4, fi=.1, fo=.1); [m.put(T['ding']-.1+i*.16, ding([1568+300*i], .2, 10), .24) for i in range(3)]; m.E(T['ding']+.2, 'op_washer', .5, .4); m.E(T['one'], 'surprise', .4, .6); m.E(T['look'], 'magical_elevator', .2, 1.4, fi=.2, fo=.2); m.E(T['suck'], 'warp1', .5, .9, fo=.2); m.put(T['suck'], sweep(300, 1500, .8), .14)
    m.put(T['suck']+.6, sweep(1700, 300, .6), .12); m.E(T['land'], 'put_large_bag', .5); m.E(T['wow'], 'surprise', .3, .5); [m.E(T['wow']+.1+i*.13, 'poyo', .24, pitch=1+.1*i) for i in range(5)]; m.E(T['find'], 'by_chance', .3); m.E(T['love'], 'sp_celesta', .36); m.E(T['beg']+.2, 'loser', .24, .6, fo=.2); m.E(T['idea'], 'sp_glock', .4); [m.put(T['burst_']+i*.3, ding([1047, 2093, 3140], .9, 5), .24) for i in range(4)]; m.E(T['burst_'], 'cheers2', .34, 1., fo=.3); m.E(T['burst_'], 'party_popper1', .4)
    m.E(T['back'], 'warp2', .3, .6, fo=.2); m.E(T['back']+.5, 'stamp', .3, .2); m.E(T['wear'], 'poyo', .3); m.E(T['wear']+.2, 'poyo', .3, pitch=1.2); m.E(T['wear']+.5, 'sp_glock', .4); m.steps(T['street']+.1, T['end'], .28, .2)
if __name__ == '__main__': main(paint, sound, DUR)
