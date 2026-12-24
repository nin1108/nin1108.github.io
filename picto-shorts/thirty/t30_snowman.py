"""30. 雪だるま: ひと晩だけの看病"""
from kit import *
DUR = 21.6; kid = P_(KID, 'm', 6, scale=1.55); SN = 0xFFF7FAFF; SNS = 0xFFCFDCEF; SCF = 0xFFE8493A
T = dict(roll=0, head=.7, face=1.5, scarf=2.2, hug=2.9, night=4.0, cough=4.7, look=5.4, come=6.5, in_=7.6, touch=8.5, cool=9.0, melt=9.6, dawn=13.0, wake=13.9, find=14.7, cry=15.6, snow=16.4, build=17.2, eye=18.8, hug2=19.4, end=20.9)
def snowman(c, x, y, t, s=1., f=1, k=1., scarf=1, hat=1, arm=(30, 30), eye='open', melt=0, sh=True, look=0, parts=3, rot=0):
    """溶けると低く、広がる"""
    if sh: shadow(c, x-120*s*(1+.5*melt), x+120*s*(1+.5*melt), y, 1.3)
    if melt > .02: c.drawOval(skia.Rect.MakeLTRB(x-(120+130*melt)*s, y-16*s, x+(120+130*melt)*s, y+22*s), P(0xFF9CC9EC, .8))
    sx, sy = s*(1+.22*melt), s*(1-.72*melt)
    with at(c, x, y, 1, rot):
        c.scale(sx*f, sy)
        if parts >= 1: 
            for d, a in ((-1, arm[1]), (1, arm[0])): aa = math.radians(a+4*math.sin(t*4+d)); bx, by = d*84, -170; ex, ey = bx+d*96*math.cos(aa), by-96*math.sin(aa); (poly(c, [(bx, by), (ex, ey)], 0xFF7A5640, stroke=11, close=False), [poly(c, [(ex, ey), (ex+d*28*math.cos(aa+q), ey-28*math.sin(aa+q))], 0xFF7A5640, stroke=8, close=False) for q in (-.5, .5)]) if parts >= 3 else None
            circ(c, 0, -104, 122, SNS); circ(c, -8, -110, 114, SN); [circ(c, 22, -60-i*50, 10, INK) for i in range(3)] if parts >= 3 else None
        if parts >= 2:
            circ(c, 0, -272, 88, SNS); circ(c, -6, -277, 82, SN)
        if parts >= 3:
            for d in (-1, 1):
                ex = 18+d*27+look
                if eye == 'open': circ(c, ex, -292, 11, INK); circ(c, ex+3, -296, 4, WHITE)
                elif eye == 'happy': c.drawArc(skia.Rect.MakeLTRB(ex-14, -304, ex+14, -278), 190, 160, False, P(INK, stroke=7))
                elif eye == 'sleep': c.drawArc(skia.Rect.MakeLTRB(ex-14, -308, ex+14, -284), 10, 160, False, P(INK, stroke=7))
                else: circ(c, ex, -288, 11, INK); poly(c, [(ex-d*4-10, -312+d*4), (ex-d*4+12, -312-d*4)], INK, stroke=6, close=False)
            poly(c, [(24+look, -274), (100+look, -262), (24+look, -256)], 0xFFF08A2E); c.drawArc(skia.Rect.MakeLTRB(2+look, -262, 44+look, -234), 20 if eye != 'worry' else 200, 140, False, P(INK, stroke=6))
        if hat: poly(c, [(-62, -336), (52, -344), (44, -430), (-52, -424)], 0xFF3F6FA8); capsule(c, (-84, -334), (74, -344), 13, 13, P(0xFF34598A)); poly(c, [(-60, -354), (51, -362)], GOLD, stroke=12, close=False)
        if scarf: capsule(c, (-62, -198), (60, -200), 23, 23, P(SCF)); q = skia.Path(); q.moveTo(-40, -200); q.quadTo(-66, -140, -52+8*math.sin(t*3), -84); c.drawPath(q, P(SCF, stroke=36)); [poly(c, [(-68+i*16+8*math.sin(t*3), -70), (-68+i*16+8*math.sin(t*3), -54)], 0xFFB5352E, stroke=5, close=False) for i in range(3)]
def outside(c, t, n, sn=1., x0=-900, x1=2000):
    sky = mixc(0xFFB9D6EA, 0xFF1A2350, n); c.drawRect(skia.Rect.MakeLTRB(x0, -900, x1, 1), P(sky)); grad(c, 0, GT, sky, mixc(0xFFF2F7FB, 0xFF4C5C98, n), x0, x1); [circ(c, (i*197) % 1300-100, (i*131) % 800, 3, WHITE, n*.7) for i in range(24)]; [tree(c, x, GT+10, g, 'winter', t) for x, g in ((60, .66), (1010, .78))]; rect(c, x0, GT, x1-x0, 1700, mixc(0xFFF4F8FC, 0xFF6A7CB4, n)); c.drawOval(skia.Rect.MakeLTRB(-500, GT-50, 800, GT+240), P(mixc(0xFFFFFFFF, 0xFF7484BC, n))); c.drawOval(skia.Rect.MakeLTRB(500, GT-36, 1700, GT+240), P(mixc(0xFFF9FBFE, 0xFF6E80B8, n)))
def flakes(c, t, a=1., m=60, x0=-80, x1=1160): [circ(c, x0+((i*197+t*30*(1+i % 3)) % (x1-x0)), (i*283+t*(110+i % 4*40)) % 2000-40, 6+i % 4*2.4, WHITE, a) for i in range(m)]
def house(c, x, t, n):
    """右はしの家。窓から子ども部屋が見える"""
    w = mixc(0xFFE9B98F, 0xFF6A5670, n); rect(c, x, 560, 700, GT-560+10, w); poly(c, [(x-60, 570), (x+320, 300), (x+760, 570)], mixc(0xFFB5583F, 0xFF4F3A5C, n)); poly(c, [(x-60, 566), (x+320, 296), (x+760, 566)], WHITE, stroke=34, close=False)
def paint(c, t):
    if on(t, T['cough'], T['find']+.0) or on(t, T['find'], T['snow']): return indoor(c, t)
    n = inout(prog(t, T['night']-.1, .5)) if t < T['snow'] else 0; v = camk(t, (0, (480, 1060, 1.1)), (T['scarf'], (470, 1040, 1.3), .4), (T['night'], (500, 1040, 1.14), .4), (T['snow'], (480, 1060, 1.1), .01), (T['eye']-.3, (470, 1050, 1.36), .5), (T['end'], (480, 1060, 1.1), .5))
    with view(c, v):
        outside(c, t, n); again = t >= T['snow']; u = t if not again else t-T['snow']+.0; X = 560
        if not again:
            pt = 1 if t < T['head']+.35 else 2 if t < T['face']+.3 else 3; r_ = prog(t, 0, T['head']-.1); 
            if t < T['head']: x = lerp(300, X, r_); rr = lerp(.5, 1, r_); with_ = at(c, x, FL+40, rr); with_.__enter__(); shadow(c, -110, 110, 0); circ(c, 0, -104, 122, SNS); circ(c, -8, -110, 114, SN); a = r_*5; [circ(c, 70*math.cos(a+q), -108+70*math.sin(a+q), 9, SNS) for q in (0, 2, 4)]; with_.__exit__(); kx = x-190*rr-60
            else:
                snowman(c, X, FL+40, t, 1., -1, hat=t > T['face']+.55, scarf=t > T['scarf']+.3, parts=pt, eye='open' if t < T['hug'] else 'happy', arm=(30, 30) if t < T['hug'] else (10, 40), look=0); kx = seg(t, (T['head'], 310), (T['night']-.3, 320), (T['night']+.3, -200)); 
                if t < T['head']+.35: q = prog(t, T['head'], .35); circ(c, lerp(360, X+6, q), lerp(FL-60, FL-237, q)-60*math.sin(math.pi*q), 86, SN)
        else:
            pt = 1 if t < T['build']+.4 else 2 if t < T['build']+.8 else 3; g = back(prog(t, T['build'], .3)); (snowman(c, X, FL+40, t if t > T['eye'] else 0, max(.05, g), -1, hat=t > T['build']+1.1, scarf=t > T['build']+1.25, parts=pt, eye='sleep' if t < T['eye'] else 'happy', arm=(30, 30) if t < T['hug2']-.2 else (4, 34)) if t > T['build'] else None); kx = seg(t, (T['snow'], 60), (T['build'], 320), (T['hug2']-.2, 320), (T['hug2'], 390), (T['end'], 390)) if t < T['end'] else lerp(390, 40, prog(t, T['end'], .5))
            if t > T['build']: [star(c, X+d*150, FL-300+i*60, 22*abs(math.sin(t*6+i+d)), GOLD, a=1-prog(t, T['build']+1.4, .3)) for d in (-1, 1) for i in range(3)] if t < T['build']+1.7 else None
        w = fig(c, kid, kx, FL+44, A_(t, *OUT)); capw(c, w, 1 if t < T['night']-.3 or again else -1)
        if t < T['scarf']+.32 and t > T['head'] or (again and t < T['build']+1.25): capsule(c, (lerp(w['sh'][0], w['head'][0], .3)-20, lerp(w['sh'][1], w['head'][1], .3)+4), (lerp(w['sh'][0], w['head'][0], .3)+20, lerp(w['sh'][1], w['head'][1], .3)+4), 15, 15, P(SCF)) if not again else None
        if again and t < T['build']+1.25: h = w['a1h']; q = skia.Path(); q.moveTo(h[0]-30, h[1]+50); q.quadTo(h[0], h[1]-20, h[0]+36, h[1]+56); c.drawPath(q, P(SCF, stroke=26)); (with_hat(c, h[0]+10, h[1]-30) if t < T['build']+1.1 else None)
        if on(t, T['hug'], T['night']) : hearts(c, 450, FL-330, t, T['hug'], T['night']-.2, .2, 90)
        if on(t, T['eye'], T['eye']+.5): spark4(c, X-24, FL-250, 70*pulse(t, T['eye'], T['eye']+.5), GOLD)
        if t > T['hug2']: hearts(c, 470, FL-360, t, T['hug2'], T['end']+.2, .14, 150)
        if n > .3: snowman_glow = glow(c, X, FL-150, 420, 0xFFBFD0FF, .25*n)
        flakes(c, t, 1)
    flash(c, t, T['cough'], .3, 0x1A2350); flash(c, t, T['snow'], .4); (flash(c, t, DUR, .5))
def with_hat(c, x, y): 
    with at(c, x, y, .8): poly(c, [(-62, 0), (52, -8), (44, -94), (-52, -88)], 0xFF3F6FA8); capsule(c, (-84, 2), (74, -8), 13, 13, P(0xFF34598A)); poly(c, [(-60, -18), (51, -26)], GOLD, stroke=12, close=False)
def capw(c, w, f):
    """子どもの毛糸の帽子"""
    with onhead(c, w, f): r = w['r']; c.drawArc(skia.Rect.MakeLTRB(-r*1.04, -r*1.2, r*1.04, r*.7), 180, 180, True, P(0xFFF0A92E)); rect(c, -r*1.12, -r*.42, r*2.24, r*.34, WHITE, r=r*.16); circ(c, 0, -r*1.25, r*.26, WHITE)
BX, BW = 330, 700
def indoor(c, t):
    day = inout(prog(t, T['dawn'], .9)); n = 1-day; v = camk(t, (0, (560, 1040, 1.1)), (T['look']-.1, (420, 1000, 1.24), .5), (T['come'], (560, 1040, 1.1), .5), (T['touch']-.2, (520, 1090, 1.34), .5), (T['dawn']-.2, (540, 1040, 1.12), .6), (T['find']-.1, (430, 1180, 1.4), .5))
    with view(c, v):
        room(c, mixc(0xFFFBEEDC, 0xFF3F4872, n), mixc(0xFFFFF8EE, 0xFF56608E, n), mixc(0xFFD3AE82, 0xFF4A435C, n)); x, y, w, h = 90, 520, 330, 380; window(c, x, y, w, h, mixc(0xFFBFDDF0, 0xFF1A2350, n)); c.save(); c.clipRect(skia.Rect.MakeXYWH(x, y, w, h)); rect(c, x, y+h-70, w, 80, mixc(0xFFF4F8FC, 0xFF6A7CB4, n)); 
        if T['look']-.4 < t < T['come']+.2: k = pulse(t, T['look']-.3, T['come']+.15, .3, .2); snowman(c, 230+10*math.sin(t*3), y+h+200-60*k-200*(1-k), t, 1.05, 1, sh=False, eye='worry', arm=(60, 60), look=6)
        [circ(c, x+(i*61+t*16) % w, y+(i*47+t*60*(1+i % 3*.4)) % h, 6, WHITE, .95) for i in range(18)]; c.restore(); frame_(c, x, y, w, h); pic(c, 760, 640, 170, 150, mixc(0xFFDDEFF6, 0xFF4A5580, n)); star(c, 760, 640, 40, mixc(GOLD, 0xFF7A7AA0, n*.5))
        rect(c, 950, FL-170, 190, 200, mixc(0xFFB98A5E, 0xFF5A4660, n), r=8); lampx = 1010; rect(c, lampx-5, FL-290, 10, 120, 0xFF6B5A4A); poly(c, [(lampx-30, FL-390), (lampx+30, FL-390), (lampx+56, FL-280), (lampx-56, FL-280)], 0xFFFFE08A if n > .3 else 0xFFE9D9B8); glow(c, lampx, FL-330, 420, 0xFFFFE08A, .42*n)
        # ベッドの子ども
        by = FL+40; bedr(c, BX, by, BW, mixc(0xFFB98A5E, 0xFF5F5468, n*.8)); hot = 1-inout(prog(t, T['cool'], 3.0)); up_ = on(t, T['wake'], T['find']+.0); HX, HY = BX+112, by-242
        if t < T['wake']:
            shk = 4*math.sin(t*40)*(on(t, T['cough'], T['cough']+.25) or on(t, T['cough']+.45, T['cough']+.7)); circ(c, HX, HY+shk, 52, mixc(KID, 0xFFE8493A, .5*hot)); [c.drawArc(skia.Rect.MakeLTRB(HX+d-11, HY-16+shk, HX+d+11, HY+4+shk), 10, 160, False, P(WHITE, stroke=5)) for d in (-6, 26)]; [circ(c, HX+d, HY+18+shk, 10, 0xFFFF9A7A, .9*hot) for d in (-14, 38)]; blanket(c, BX, by, BW, .7, mixc(0xFF7FA9D0, 0xFF4C5C9C, n*.7), 180, t)
            if hot > .3: k = pulse(t, T['cough']+.2, T['cool']+.4, .2, .3); (thermo(c, HX+150, HY-150, k, hot)); [poly(c, [(HX-20+i*30, HY-70-46*q), (HX-28+i*30+8*math.sin(t*5+i), HY-90-46*q), (HX-18+i*30, HY-112-46*q)], WHITE, a=.6*(1-q)*hot, stroke=7, close=False) for i, q in enumerate([(t*.8+i*.3) % 1 for i in range(3)])]
            elif t < T['wake']: zz(c, HX+70, HY-70, t, WHITE if n > .5 else INK, .8)
        else:
            if t < T['find']: w_ = fig(c, kid, BX+230, by-150, ps(1, torso=-6, head=-8, a1=(150, 172), a2=(-140, -165), l1=(88, 88), l2=(84, 88)), g=False)
            blanket(c, BX, by, BW, .4, 0xFF7FA9D0, 250 if t < T['find'] else 330, t)
        # 雪だるまがそっと入ってきて、手をひたいに
        m = 0
        if t > T['in_']-.5:
            sx = seg(t, (T['in_']-.5, -260), (T['touch']-.1, 240)); m = inout(prog(t, T['melt'], T['dawn']-T['melt']+.3)); jy = 26*abs(math.sin(t*9)) if t < T['touch']-.1 else 0
            if t < T['dawn']+.4: 
                snowman(c, sx, FL+70-jy, t, 1.02, 1, melt=m*.93, arm=(lerp(20, 12, prog(t, T['touch'], .3))+48*m, 30), eye='worry' if t < T['cool'] else 'happy' if m < .7 else 'sleep')
                if on(t, T['touch'], T['dawn']-.6): ax, ay = HX-30, HY-30; k = back(prog(t, T['touch'], .2)); capsule(c, (sx+112, FL-110+150*m), (ax, ay), 7, 6, P(0xFF7A5640)); [poly(c, [(ax, ay), (ax+26*math.cos(q), ay+26*math.sin(q))], 0xFF7A5640, stroke=7, close=False) for q in (-.6, .2, 1.)]; [spark4(c, HX+dx, HY+dy, 24*abs(math.sin(t*5+dx))*k, 0xFFBFE8FF) for dx, dy in ((-70, -60), (10, -84), (64, -50))]
                if on(t, T['melt'], T['dawn']): [tear(c, sx-70+i*46, FL-220+170*m+((t*170+i*50) % 200)*(1-m*.7), 1.2, .9*(1-m*.4)) for i in range(4)]
            else:                                                # 残ったのは帽子とマフラーと水たまり
                c.drawOval(skia.Rect.MakeLTRB(240-250, FL+48, 240+250, FL+100), P(0xFF9CC9EC, .85)); c.drawOval(skia.Rect.MakeLTRB(150, FL+58, 260, FL+72), P(WHITE, .7)); 
                if t < T['cry']+.0: with_hat(c, 200, FL+70); q = skia.Path(); q.moveTo(250, FL+84); q.cubicTo(300, FL+40, 330, FL+110, 390, FL+74); c.drawPath(q, P(SCF, stroke=30)); poly(c, [(300, FL+40), (366, FL+50), (300, FL+58)], 0xFFF08A2E)
        if t >= T['find']:
            kx = lerp(540, 430, prog(t, T['find'], .3)); w_ = fig(c, kid, kx, FL+80, A_(t, (0, ps(-1, torso=-6, a1=(60, 110), a2=(-40, -10))), (T['find']+.4, ps(-1, torso=30, head=10, a1=(50, 40), a2=(40, 30), l1=(60, -30), l2=(10, -60)), .3, inout), (T['cry'], ps(-1, torso=14, head=24, a1=(40, 130), a2=(34, 124), l1=(96, -80), l2=(90, -84)), .3, inout)))
            mark(c, '!', w_['head'][0]-20, w_['head'][1]-80, t, T['find'], INK, .5, 130)
            if t > T['cry']: h = w_['a1h']; with_hat(c, h[0]-6, h[1]+10); q = skia.Path(); q.moveTo(h[0]-40, h[1]+60); q.quadTo(h[0], h[1]+10, h[0]+40, h[1]+50); c.drawPath(q, P(SCF, stroke=26)); [tear(c, w_['head'][0]-20-10*q, w_['head'][1]+20+130*q, 1.3, 1-q*.5) for q in [((t*1.1+i*.5) % 1) for i in (0, 1)]]
        if on(t, T['wake'], T['find']): lines(c, BX+230, FL-420, 14, 130, 180, GOLD, back(prog(t, T['wake'], .15)), 180, 360, 10)
        if on(t, T['cough'], T['look']): [circ(c, HX+70+50*q+i*18, HY-10-14*q, 12+9*q, WHITE, 1-q) for i in range(2) for q in [((t-T['cough'])*2.2) % 1]]
        dim(c, .16*n, 0xFF10163A)
    flash(c, t, T['cough'], .3, 0x1A2350); flash(c, t, T['snow'], .4)
def thermo(c, x, y, k, hot):
    if k < .03: return
    with at(c, x, y, k): c.drawOval(skia.Rect.MakeLTRB(-90, -120, 90, 120), P(WHITE)); poly(c, [(-60, 90), (-90, 130), (-26, 112)], WHITE); capsule(c, (0, 56), (0, -76), 24, 18, P(0xFFDCE4EC)); circ(c, 0, 58, 26, 0xFFE8493A); poly(c, [(0, 54), (0, lerp(30, -74, hot))], 0xFFE8493A, stroke=16, close=False); [poly(c, [(22, -60+i*28), (38, -60+i*28)], INK, stroke=5, close=False) for i in range(4)]
OUT = [(0, lambda q: ps(1, torso=30, head=-6, a1=(80, 84), a2=(66, 74), l1=(30+20*math.sin(q*16), -10), l2=(-10-20*math.sin(q*16), -40))), (T['head']-.05, ps(1, torso=-4, head=-8, a1=(130, 120), a2=(120, 112)), .12, inout), (T['face'], ps(1, torso=8, head=-10, a1=(120, 104), a2=(-10, 10), l1=(6, 0), l2=(-10, -20)), .2, inout), (T['face']+.45, ps(1, torso=8, head=-16, a1=(160, 140), a2=(150, 130), l1=(6, 0), l2=(-10, -20)), .2, inout), (T['scarf'], ps(1, torso=8, head=-8, a1=(120, 96), a2=(110, 90)), .2, inout), (T['hug']-.1, ps(1, torso=16, head=0, a1=(92, 86), a2=(80, 80), l1=(6, 0), l2=(-14, -20)), .16, back), (T['night']-.35, lambda q: wk(-q*2, -1, .9, a2=(-150, -170+14*math.sin(q*14))), .15, inout), (T['snow'], lambda q: wk(q*2, 1, .8, a1=(60, 100))), (T['build']-.05, ps(1, torso=-4, head=-8, a1=(120, 130), a2=(110, 120)), .15, inout), (T['build']+.5, lambda q: ps(1, torso=16+6*math.sin(q*14), a1=(90+16*math.sin(q*14), 90), a2=(70-16*math.sin(q*14), 80), l1=(10, 0), l2=(-12, -20)), .15, inout), (T['build']+1.1, ps(1, torso=8, head=-12, a1=(140, 124), a2=(130, 116)), .15, inout), (T['build']+1.45, ps(1, torso=0, head=-10, a1=(20, 60)), .2, inout), (T['eye'], ps(1, torso=-12, head=-10, a1=(110, 150), a2=(-60, -20)), .12, back), (T['hug2']-.1, ps(1, torso=18, head=0, a1=(94, 88), a2=(82, 82), l1=(6, 0), l2=(-14, -20)), .14, back), (T['end']+.05, lambda q: wk(-q*2, 1, .9), .15, inout)]
def sound(m):
    m.M('konayukinowaltz', 0, T['night']+.4, 14, 1.0, .1, .5); m.M('haruoomoukokoro', T['look'], T['wake']-.2, 1, 1.05, .4, .5); m.M('natsukashiiegao', T['snow']-.2, DUR, 45, 1.2, .4, .6)
    [m.E(.05+i*.22, 'walk_on_snow', .34, .2, .3+.1*(i % 3)) for i in range(3)]; m.E(T['head']+.35, 'poyo', .3); m.E(T['face']+.3, 'poyo', .3, pitch=1.2); m.E(T['face']+.55, 'poyo', .24, pitch=1.35); m.E(T['scarf']+.3, 'sp_celesta', .3); m.E(T['hug'], 'sp_glock', .3); [m.E(T['night']-.3+i*.24, 'walk_on_snow', .24, .2, .3+.1*(i % 3)) for i in range(3)]
    m.E(T['night'], 'night_wind1', .14, 5.5, 2, fi=.4, fo=.8); m.E(T['cough'], 'woman_cough1', .34, .8); m.E(T['look']-.2, 'poyo', .24, pitch=.8); [m.E(T['in_']-.4+i*.35, 'walk_on_snow', .3, .24, .3+.1*(i % 3)) for i in range(4)]; m.E(T['touch']+.05, 'sp_glock', .24); m.E(T['touch']+.1, 'TTL_Star', .14, 1.2, fo=.5); m.E(T['melt'], 'drip_down1', .24, 3.2, 0, fi=.4, fo=.8, loop=True)
    m.E(T['dawn'], 'sparrows', .16, 2., fi=.3, fo=.4); m.E(T['wake'], 'poyo', .34); m.E(T['wake']+.05, 'sp_celesta', .3); m.E(T['find'], 'by_chance', .24); m.E(T['cry'], 'sniffle', .34); m.E(T['build'], 'walk_on_snow', .4, .3); m.E(T['build']+.4, 'poyo', .3); m.E(T['build']+.8, 'poyo', .3, pitch=1.2); m.E(T['build']+1.1, 'poyo', .24, pitch=1.35); m.E(T['eye'], 'sp_glock', .5); m.E(T['eye']+.02, 'TTL_Star', .24, 1.4, fo=.6); m.E(T['hug2'], 'sp_celesta', .36)
if __name__ == '__main__': main(paint, sound, DUR)
