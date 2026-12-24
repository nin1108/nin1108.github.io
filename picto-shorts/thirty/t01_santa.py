"""1. サンタが2人: 変装したお父さんと本物のサンタが、子ども部屋で鉢合わせ"""
from kit import *
DUR = 19.6; RED = 0xFFD8342F; SKIN = 0xFFF2BE95; kidc = KID
T = dict(dad=.5, san=1.5, bump=4.0, turn=4.6, jump=5.3, wake=6.0, sleep=8.0, sigh=8.5, five=9.7, put=10.6, give=12.2, open=13.4, go=14.9, sky=15.8, back=17.3)
dadw, sanw = P_(RED, scale=1.42), P_(RED, 'm', 60, scale=1.42)
def hat(c, w, face, sw=0):
    r = w['r']
    with onhead(c, w, face): q = skia.Path(); q.moveTo(-r*1.02, -r*.42); q.quadTo(-r*.6, -r*1.9, r*.2, -r*1.95); q.quadTo(-r*1.2+sw, -r*2.1, -r*1.55+sw, -r*.9); q.quadTo(-r*1.0, -r*1.5, -r*.3, -r*1.5); q.lineTo(r*1.0, -r*.42); q.close(); c.drawPath(q, P(RED)); poly(c, [(-r*1.0, -r*.45), (r*.95, -r*.45), (r*.3, -r*1.85), (-r*.4, -r*1.7)], RED); circ(c, -r*1.55+sw, -r*.8, r*.3, WHITE); rect(c, -r*1.15, -r*.62, r*2.3, r*.36, WHITE, r=r*.18)
def suit(c, who, x, y, p, skin, belly=0, sack=None, sw=0, **k):
    """赤い服のサンタ。belly: 本物のおなか"""
    s = who.s
    def front(c_, W_, x_, y_, s_):
        if belly:
            j = joints(p); a, b = j['sh'], j['hip']; m = lerp(a[0], b[0], .62)+p['face']*22, lerp(a[1], b[1], .62); an = math.degrees(math.atan2(b[1]-a[1], b[0]-a[0]))-90
            with at(c_, *m, 1, an): c_.drawOval(skia.Rect.MakeLTRB(-74, -92, 74, 78), P(RED))
        j = joints(p); a, b = j['sh'], j['hip']; m = lerp(a[0], b[0], .9), lerp(a[1], b[1], .9); an = math.degrees(math.atan2(b[1]-a[1], b[0]-a[0]))-90
        with at(c_, *m, 1, an): rect(c_, -52-belly*16, -13, 104+belly*36, 24, INK, r=6); rect(c_, p['face']*(26+belly*18)-14, -17, 28, 32, GOLD, r=5)
    w = fig(c, who, x, y, p, front=front, behind=sack, **k); f = p['face']; r = w['r']
    for n in ('l1', 'l2'): capsule(c, (lerp(w[n+'e'][0], w[n+'h'][0], .62), lerp(w[n+'e'][1], w[n+'h'][1], .62)), w[n+'h'], .25*S*s, .25*S*s, P(INK))
    for n in ('a2', 'a1'): h, e_ = w[n+'h'], w[n+'e']; circ(c, *h, .23*S*s, skin); circ(c, lerp(e_[0], h[0], .74), lerp(e_[1], h[1], .74), .27*S*s, WHITE)
    circ(c, *w['head'], r, skin)
    with onhead(c, w, f):
        if belly:
            q = skia.Path(); q.moveTo(-r*.75, r*.05); q.quadTo(r*.3, r*.35, r*.98, -r*.02); q.cubicTo(r*1.35, r*1.0, r*.75, r*1.95, r*.1, r*1.95); q.cubicTo(-r*.7, r*1.8, -r*1.05, r*.9, -r*.75, r*.05); q.close(); c.drawPath(q, P(WHITE)); circ(c, r*.98, -r*.02, r*.2, 0xFFE58A78)
        else: q = skia.Path(); q.moveTo(-r*.3, r*.25); q.quadTo(r*.4, r*.45, r*.98, r*.15); q.quadTo(r*1.1, r*1.25, r*.45, r*1.3); q.quadTo(-r*.2, r*1.1, -r*.3, r*.25); q.close(); c.drawPath(q, P(WHITE)); poly(c, [(-r*.3, r*.3), (-r*.9, -r*.1)], WHITE, stroke=5, close=False)
    hat(c, w, f, sw); return w
def sack(c, x, y, s=1.): 
    with at(c, x, y, s): q = skia.Path(); q.moveTo(-24, -170); q.cubicTo(-150, -120, -130, 0, -70, 0); q.lineTo(70, 0); q.cubicTo(130, 0, 150, -120, 24, -170); q.close(); c.drawPath(q, P(0xFFB98A5E)); poly(c, [(-30, -168), (30, -168)], 0xFFF3E3C0, stroke=14, close=False); poly(c, [(-34, -196), (34, -196), (18, -168), (-18, -168)], 0xFFB98A5E)
def xtree(c, x, y, t):
    shadow(c, x-120, x+120, y, 1.2); rect(c, x-20, y-90, 40, 90, WOOD2)
    for i, (w, h0, h1) in enumerate(((190, 80, 330), (155, 250, 480), (115, 400, 610))): poly(c, [(x-w, y-h0), (x+w, y-h0), (x, y-h1)], (0xFF2F7D55, 0xFF388C60, 0xFF43996B)[i]); [c.drawArc(skia.Rect.MakeLTRB(x-w*.8, y-h0-60, x+w*.8, y-h0+6), 10, 160, False, P(0xFFF3E3C0, stroke=6))]
    for i, (dx, dy) in enumerate(((-110, 120), (-30, 100), (60, 118), (130, 100), (-70, 290), (20, 275), (90, 292), (-40, 440), (40, 430), (0, 530))): b = .5+.5*math.sin(t*4+i*1.9); col = CONF[i % 5]; glow(c, x+dx, y-dy, 40, col, .6*b); circ(c, x+dx, y-dy, 14, mixc(col, WHITE, .3*b))
    glow(c, x, y-620, 130, GOLD, .5); star(c, x, y-622, 46, GOLD)
def bedroom(c, t, op=0):
    room(c, 0xFF3C4672, 0xFF56608F, 0xFF6B5B66); x, y, w, h = 372, 560, 260, 330
    window(c, x, y, w, h, 0xFF16204A); c.save(); c.clipRect(skia.Rect.MakeXYWH(x, y, w, h)); circ(c, x+180, y+90, 40, 0xFFFFF3C4); [circ(c, x+(i*61+20) % w, y+(i*47+t*46*(1+i % 3*.3)) % h, 5, WHITE, .95) for i in range(16)]; c.restore()
    if op < .5: frame_(c, x, y, w, h)
    else: rect(c, x-24, y+h+8, w+48, 18, 0xFFC9BAA4, r=6); [poly(c, [(x+(w if q > 0 else 0), y), (x+(w if q > 0 else 0)+q*88, y-34), (x+(w if q > 0 else 0)+q*88, y+h+34), (x+(w if q > 0 else 0), y+h)], 0xFFD9CDBB, a=.95) for q in (-1, 1)]
    for i in range(14): q = i/13; px, py = lerp(-60, 1140, q), 470+46*math.sin(q*math.pi*3)**2; b = .5+.5*math.sin(t*5+i*2.2); glow(c, px, py+16, 34, CONF[i % 5], .7*b); circ(c, px, py+16, 10, mixc(CONF[i % 5], WHITE, .4*b))
    q = skia.Path(); q.moveTo(-60, 470); [q.lineTo(lerp(-60, 1140, k), 470+46*math.sin(k*math.pi*3)**2) for k in np.linspace(0, 1, 60)]; c.drawPath(q, P(0xFF2A3159, stroke=5))
BX, BW = 34, 400
def kid_bed(c, t):
    bedr(c, BX, FL+44, BW, 0xFFA87B55); up_ = pulse(t, T['wake'], T['sleep'], .2, .25); peek = t > T['back']+.7
    if up_ > .3:
        def eyes(w): 
            with onhead(c, w, 1): [c.drawOval(skia.Rect.MakeLTRB(dx-9, -10, dx+9, 14), P(WHITE)) for dx in (8, 36)] if .35 < t-T['wake'] < 1.7 else [c.drawArc(skia.Rect.MakeLTRB(dx-10, -6, dx+10, 10), 10, 160, False, P(WHITE, stroke=5)) for dx in (8, 36)]
        k = 7*math.sin(t*17) if t < T['wake']+.5 else 0; w = fig(c, P_(kidc, 'm', 6, scale=1.5), BX+215, FL-126, ps(1, torso=-6+30*(1-min(1, up_)), head=-4+6*math.sin((t-T['wake'])*2.4), a1=(70+k, 140) if t < T['wake']+.5 else (30, 60), a2=(-20, 10), l1=(88, 88), l2=(88, 88)), g=False); eyes(w); blanket(c, BX, FL+44, BW, .55, 0xFFD96A5A, 200, t)
    else:
        circ(c, BX+112, FL-214, 50, kidc)
        if peek: k = back(prog(t, T['back']+.7, .2)); [c.drawOval(skia.Rect.MakeLTRB(BX+112+dx-9, -226+FL, BX+112+dx+9, -226+FL+24*k), P(WHITE)) for dx in (0, 28)]; capsule(c, (BX+215, FL-190), (BX+232, FL-250-60*k), 17, 16, P(kidc)); circ(c, BX+232, FL-262-60*k, 26, kidc); capsule(c, (BX+232, FL-268-60*k), (BX+226, FL-310-60*k), 11, 10, P(kidc))
        else: c.drawArc(skia.Rect.MakeLTRB(BX+112, FL-220, BX+138, FL-202), 10, 160, False, P(WHITE, stroke=5)); zz(c, BX+190, FL-290, t, WHITE) if t < T['bump'] or t > T['sleep']+.4 else None
        blanket(c, BX, FL+44, BW, 1., 0xFFD96A5A, 180, t)
def toy(c, x, y, s=1.):
    """木の汽車"""
    with at(c, x, y, s): rect(c, -62, -46, 84, 34, 0xFF3F8FBF, r=8); rect(c, -62, -88, 44, 60, 0xFF3F8FBF, r=6); rect(c, -52, -78, 24, 24, 0xFFFFF3C4, r=3); rect(c, -2, -76, 18, 34, 0xFFE8493A, r=4); poly(c, [(22, -14), (22, -46), (50, -14)], 0xFFE8493A); [circ(c, dx, -8, 15, GOLD) for dx in (-44, -8, 26)]; [circ(c, dx, -8, 6, WOOD2) for dx in (-44, -8, 26)]
def paint(c, t):
    if on(t, T['sky'], T['back']): return sky(c, t-T['sky'])
    v = camk(t, (0, (540, 1020, 1.12)), (T['bump']-.1, (610, 1080, 1.36), .3), (T['wake']-.2, (520, 1030, 1.14), .3), (T['sigh'], (600, 1060, 1.26), .4), (T['give'], (640, 1090, 1.42), .4), (T['go'], (540, 1020, 1.12), .4))
    with view(c, v, shake(t, (T['jump'], 8))):
        op = 1 if on(t, T['san']-.1, T['back']) else 0; bedroom(c, t, op); xtree(c, 985, GT+30, t); rug(c, 620, FL+16, 330, 0xFF8C6A8E)
        # 影の中の芝居。t=0 と終わりは子どもだけの部屋
        froze = on(t, T['wake']-.1, T['sleep']+.1)
        # 本物のサンタ: 窓から入り、後ろ向きに中央へ
        if T['san'] <= t < T['go']+.75:
            x = seg(t, (T['san'], 500), (T['san']+.5, 470), (T['bump'], 560), (T['jump'], 560), (T['jump']+.3, 470), (T['sigh'], 470), (T['put'], 520), (T['put']+.5, 480), (T['go'], 480), (T['go']+.3, 500)); y = FL-10
            if t < T['san']+.6: k = prog(t, T['san'], .5); y = lerp(900, FL-10, k*k)
            if t > T['go']+.25: k = prog(t, T['go']+.25, .4); y = lerp(FL-10, 700, out(k))
            f = -1 if t < T['turn']+.2 else 1; j = hop(t, T['jump'], .3, 110)
            p = A_(t, *SAN)
            if t < T['san']+.6 or t > T['go']+.25: poly(c, [(x+4, 200), (x+4, y-300)], 0xFFF3E3C0, stroke=9, close=False)
            if t < T['put']+.3: sack(c, x-(110 if f > 0 else -100)+0, y+6, 1.05) if t > T['san']+.6 else None
            w = suit(c, sanw, x, y-j, p, SKIN, 1, g=FL-10 if j or t < T['san']+.6 or t > T['go']+.25 else None, sw=6*math.sin(t*9))
            if t < T['san']+.6: sack(c, w['a2h'][0]+40, w['a2h'][1]+210, .95)
            if on(t, T['give'], T['give']+.42): h = w['a1h']; gift(c, h[0]+30, h[1]+20, .8, 0xFF3F8FBF, GOLD)
        # お父さん
        if T['dad'] <= t < 99:
            x = seg(t, (T['dad'], 1180), (T['bump'], 690), (T['jump'], 690), (T['jump']+.3, 800), (T['give'], 790), (T['open'], 760)) if t < T['back'] else 760; j = hop(t, T['jump'], .3, 120)
            p = A_(t, *DAD_); w = suit(c, dadw, x, FL-j, p, DAD, 0, g=FL if j else None, sw=5*math.sin(t*8+1))
            if t < T['bump']+.9: h = w['a1h']; gift(c, h[0]-26, h[1]+16, .62, 0xFFE58D3C, WHITE)
            if t > T['give']+.42:
                h = w['a1h']
                if t < T['open']: gift(c, h[0]-30, h[1]+20, .8, 0xFF3F8FBF, GOLD)
                else: k = back(prog(t, T['open'], .2)); toy(c, h[0]-20, h[1]+6, 1.05*k); lines(c, h[0]-20, h[1]-40, 14, 100, 150, GOLD, k, 0, 360, 8) if t < T['open']+.9 else None; hearts(c, w['head'][0], w['head'][1]-60, t, T['open']+.3, T['go']+.6, .3, 70) if t < T['sky'] else hearts(c, w['head'][0], w['head'][1]-60, t, T['back'], T['back']+2, .4, 60); [tear(c, w['head'][0]-30-14*q, w['head'][1]+10+60*q, 1.1, 1-q) for q in [((t*1.2) % 1)]]
        if t > T['put']+.35: k = back(prog(t, T['put']+.35, .2)); gift(c, 880, FL+24, 1.15*k, 0xFFE8493A, GOLD, 150, 130); gift(c, 1000, FL+40, .72*k, 0xFFE58D3C, WHITE)
        elif t > T['bump']+.9: gift(c, 770, FL+30, .62, 0xFFE58D3C, WHITE)
        kid_bed(c, t)
        impact(c, 625, 1060, t, T['bump'], 60, WHITE, .3, 9); mark(c, '!', 480, 700, t, T['turn']+.25, WHITE, .5, 150); mark(c, '!', 790, 700, t, T['turn']+.25, WHITE, .5, 150); mark(c, '?', BX+330, 1010, t, T['wake']+.7, WHITE, .9, 130)
        if froze: sweat(c, 470, 830, t, 2); sweat(c, 800, 830, t+.3, 2)
        impact(c, 640, 960, t, T['five']+.12, 50, GOLD, .35, 10)
    if t < .5: dim(c, .75*(1-prog(t, 0, .45)))
    if t > DUR-.55: dim(c, .75*prog(t, DUR-.55, .5))
    flash(c, t, T['sky'], .3, 0x16204A); flash(c, t, T['back'], .3, 0x16204A)
tipS = lambda q: wk(q*1.5, -1, .5, torso=10, head=6, a1=(66, 118), a2=(46, 104)); tipD = lambda q: wk(-q*1.5, 1, .5, torso=10, head=4, a1=(70, 100), a2=(50, 104))
FREEZE1 = ps(1, torso=0, head=0, a1=(92, 178), a2=(-92, -178), l1=(14, 2), l2=(-10, -4)); FREEZE2 = ps(-1, torso=0, head=4, a1=(168, 178), a2=(-168, -178), l1=(4, 0), l2=(-4, 0))
SAN = [(0, ps(-1, torso=-6, a1=(150, 165), a2=(-40, -20), l1=(20, -20), l2=(-10, -40))), (T['san']+.5, ps(-1, torso=26, a1=(40, 70), a2=(-40, -10), l1=(60, -20), l2=(-20, -60)), .06, out), (T['san']+.75, tipS, .15, inout), (T['bump'], ps(-1, torso=-6, head=-8, a1=(30, 80), a2=(20, 60)), .06, out), (T['turn'], ps(1, torso=-2, head=-6, a1=(20, 60)), .2, inout), (T['jump'], ps(1, torso=-16, head=-10, a1=(150, 172), a2=(-140, -168), l1=(30, 0), l2=(-26, -20)), .07, out),
    (T['wake']-.12, FREEZE1, .08, out), (T['sigh'], ps(1, torso=14, head=16, a1=(12, 14), a2=(-8, 0)), .25, inout), (T['sigh']+.55, ps(1, torso=-2, head=-4, a1=(84, 92)), .16, back), (T['five'], ps(1, torso=6, a1=(116, 122), a2=(-20, 10)), .12, back), (T['five']+.45, ps(1, torso=0, a1=(20, 40)), .2, inout), (T['put'], ps(1, torso=40, head=-20, a1=(70, 50), a2=(60, 40), l1=(36, -16), l2=(2, -28)), .25, inout), (T['put']+.8, ps(1, torso=-4, a1=(20, 60)), .2, inout), (T['give'], ps(1, torso=6, a1=(74, 86), a2=(60, 80)), .2, back), (T['open']+.2, lambda q: ps(1, torso=-6, head=-6+3*math.sin(q*18), a1=(30, 96), a2=(-20, 30)), .2, inout), (T['go']-.2, lambda q: ps(1, torso=-2, a1=(140, 160+20*math.sin(q*18))), .14, inout), (T['go']+.25, ps(1, torso=0, a1=(160, 175), a2=(-20, 0), l1=(20, -30), l2=(-10, -50)), .1, out)]
DAD_ = [(0, tipD), (T['bump'], ps(1, torso=-6, head=-8, a1=(60, 96), a2=(20, 60)), .06, out), (T['turn'], ps(-1, torso=-2, head=-6, a1=(20, 60)), .2, inout), (T['jump'], ps(-1, torso=-16, head=-10, a1=(150, 172), a2=(-140, -168), l1=(30, 0), l2=(-26, -20)), .07, out), (T['wake']-.12, FREEZE2, .08, out), (T['sigh'], ps(-1, torso=14, head=16, a1=(12, 14), a2=(-8, 0)), .25, inout), (T['sigh']+.6, ps(-1, torso=-2, head=-4, a1=(84, 92)), .16, back), (T['five'], ps(-1, torso=6, a1=(116, 122), a2=(-20, 10)), .12, back), (T['five']+.45, ps(-1, torso=0, a1=(20, 40)), .2, inout), (T['put'], ps(1, torso=40, head=-20, a1=(70, 50), a2=(60, 40), l1=(36, -16), l2=(2, -28)), .25, inout), (T['put']+.8, ps(-1, torso=0, a1=(20, 50)), .2, inout), (T['give']+.1, ps(-1, torso=-12, head=-8, a1=(60, 140), a2=(50, 130)), .16, back), (T['give']+.42, ps(-1, torso=2, a1=(50, 92), a2=(40, 86)), .16, inout), (T['open'], ps(-1, torso=-10, head=-6, a1=(56, 104), a2=(44, 98)), .1, back), (T['open']+.7, lambda q: ps(-1, torso=8, head=22, a1=(36+3*math.sin(q*4), 112), a2=(30, 104)), .3, inout), (T['go'], lambda q: ps(-1, torso=0, head=-10, a1=(36, 112), a2=(150, 160+18*math.sin(q*16))), .2, inout), (T['back']-.1, lambda q: ps(-1, torso=8, head=22, a1=(36+3*math.sin(q*4), 112), a2=(30, 104)), .1, inout)]
def deer(c, x, y, t, i):
    with at(c, x, y): 
        g = math.sin(t*13+i*1.2); pt = P(0xFF8A5A3A); [capsule(c, (dx, -50), (dx+s*42*g+10, 4), 11, 7, pt) for dx, s in ((-46, 1), (-40, -1), (40, 1), (46, -1))]; capsule(c, (-46, -62), (46, -66), 31, 29, pt); capsule(c, (48, -78), (88, -138), 20, 17, pt); capsule(c, (86, -142), (122, -130), 21, 14, pt); circ(c, 134, -130, 10, 0xFFE8493A if i == 1 else INK); [poly(c, [(82, -160), (70+d*22, -206), (56+d*34, -226)], 0xFF5F3C26, stroke=8, close=False) for d in (0, 1)]; circ(c, -76, -74, 12, WHITE)
def sky(c, u):
    """月の前をそりが横切る"""
    grad(c, 0, H, 0xFF101A44, 0xFF3C4C8C); circ(c, 540, 860, 330, 0xFFFFF3C4); glow(c, 540, 860, 620, 0xFFFFF3C4, .35); [circ(c, (i*197+40) % 1080, (i*283+u*(60+i % 4*40)) % 1920, 4+i % 4*2, WHITE, .9) for i in range(60)]; city(c, u, 0, 0xFF1C2650, 1, n=8, y=1920); 
    x, y = lerp(-420, 1300, u/1.5), 940-260*u/1.5
    with at(c, x, y, 1.05, -10+2*math.sin(u*7)):
        [spark4(c, -200-i*62, 20+30*math.sin(u*9+i*2), 26*(1-i/9), GOLD, 1-i/9) for i in range(9)]
        poly(c, [(-20, -60), (420, -60)], 0xFFF3E3C0, stroke=5, close=False); deer(c, 230, 0, u, 0); deer(c, 420, 0, u, 1); q = skia.Path(); q.moveTo(-170, -110); q.quadTo(-150, -20, -60, -20); q.lineTo(60, -20); q.quadTo(100, -30, 96, -80); q.quadTo(20, -60, -60, -70); q.quadTo(-120, -80, -170, -110); q.close(); sack(c, -96, -56, .9); suit(c, P_(RED, 'm', 60, scale=.72), 0, 6, ps(1, torso=-6, a1=(140, 150+22*math.sin(u*16)), a2=(60, 80), l1=(86, 86), l2=(80, 80)), SKIN, 1, g=False); c.drawPath(q, P(0xFFB5282A)); q = skia.Path(); q.moveTo(-150, 6); q.lineTo(80, 6); q.quadTo(130, 4, 126, -34); c.drawPath(q, P(GOLD, stroke=11)); [poly(c, [(dx, -22), (dx, 6)], GOLD, stroke=8, close=False) for dx in (-100, 40)]
def sound(m):
    m.M('tsukiyonodorobou', 0, T['jump']-.7, 1, 1., .1, .08); m.M('tsukiyonodorobou', T['sigh']+.3, T['give']+.1, 20, .85, .2, .3); m.M('christmasnomachi', T['give']+.2, DUR, 1.0, 1.1, .3, .5)
    m.E(0, 'snoring', .14, 1.0); m.E(2.2, 'snoring', .12, 1.0); m.steps(.7, 3.8, .42, .16, .3); m.steps(2.4, 3.9, .4, .16, -.2); m.E(T['san']-.1, 'open_bedroom_door', .2, .5); m.gust(T['san']-.1, 1., .18); m.E(T['san']+.5, 'put_large_bag', .4); m.E(T['bump'], 'poka', .6); m.E(T['turn']+.25, 'surprise', .3, .6); m.E(T['jump'], 'pop_into_head1', .5, .6); m.E(T['jump']+.3, 'stamp', .5, .3)
    m.E(T['wake'], 'by_chance', .26); m.E(T['wake']+.2, 'heartbeats', .4, 1.7, 0); m.E(T['sleep']+.1, 'put_large_bag', .24); m.put(T['sigh'], np.convolve(np.random.default_rng(1).standard_normal(int(.5*48000)), np.ones(30)/30, 'same')*np.hanning(int(.5*48000)), .16)
    m.E(T['sigh']+.6, 'sp_celesta', .24); m.E(T['five']+.1, 'short_clap1', .5, .15); m.E(T['five']+.12, 'sp_glock', .3); m.E(T['put']+.4, 'put_cardboard_box', .45); m.E(T['give'], 'poyo', .3); m.E(T['open'], 'sp_glock', .5); m.E(T['open']-.12, 'break_cardboard1', .25, .3); m.E(T['open']+.75, 'sniffle', .22); m.E(T['go']+.25, 'swish1_1', .35)
    for i in range(12): m.put(T['sky']-.1+i*.16, ding([2093*(1+.12*(i % 2)), 4400, 6300], .3, 14), .2, -.6+i*.1)
    m.gust(T['sky'], 1.5, .22); m.E(T['back']+.7, 'pop_into_head1', .3, .5); m.E(T['back']+.75, 'sp_celesta', .4)
if __name__ == '__main__': main(paint, sound, DUR)
