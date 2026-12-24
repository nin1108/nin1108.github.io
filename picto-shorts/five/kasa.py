"""1. 傘: 傘を持たない日に限って雨を降らせる雲との勝負"""
from common import *
DUR = 19.4; D1, D2, D3, D4 = 0, 3.3, 6.0, 7.8
man = P_(HERO)
def cloudy(c, x, y, k, mood, t, col=0xFFE9EEF3, look=0):
    """顔のある雲。mood: smirk shock angry happy sweat peek"""
    sh = math.sin(t*2.2)*6
    with at(c, x, y+sh, k):
        dk = mixc(col, 0xFF5F7388, .22)
        for o, cc in ((10, dk), (0, col)):
            for dx, dy, r in ((-170, 10, 88), (-84, -52, 112), (30, -74, 122), (138, -20, 98), (196, 26, 66)): circ(c, dx, dy+o, r, cc)
            rect(c, -240, 0+o, 492, 92, cc, r=46)
        ex, ey = 0+look*16, -10
        if mood == 'smirk': [(rect(c, s*62-26+ex, ey-8, 52, 14, INK, r=7), circ(c, s*62+ex+look*8, ey+9, 13, INK)) for s in (-1, 1)]; poly(c, [(ex-46, ey+48), (ex+8, ey+62), (ex+58, ey+36)], INK, stroke=11, close=False)
        elif mood == 'shock': [(circ(c, s*62+ex, ey, 30, WHITE), circ(c, s*62+ex, ey, 30, INK, stroke=7), circ(c, s*62+ex, ey, 9, INK)) for s in (-1, 1)]; c.drawOval(skia.Rect.MakeLTRB(ex-18, ey+38, ex+18, ey+80), P(INK))
        elif mood == 'angry': [(poly(c, [(s*96+ex, ey-32), (s*34+ex, ey-10)], INK, stroke=13, close=False), circ(c, s*62+ex, ey+10, 14, INK)) for s in (-1, 1)]; circ(c, ex, ey+56, 17+5*math.sin(t*30), INK); [circ(c, s*118+ex, ey+34, 24, 0xFFF08A7A, .7) for s in (-1, 1)]
        elif mood == 'happy': [c.drawArc(skia.Rect.MakeLTRB(s*62-24+ex, ey-14, s*62+24+ex, ey+26), 190, 160, False, P(INK, stroke=10)) for s in (-1, 1)]; q = skia.Path(); q.moveTo(ex-34, ey+34); q.quadTo(ex, ey+92, ex+34, ey+34); q.close(); c.drawPath(q, P(INK)); [circ(c, s*112+ex, ey+34, 24, 0xFFF6A9B4, .85) for s in (-1, 1)]
        elif mood == 'sweat': [poly(c, [(s*62-20+ex, ey-10), (s*62+20+ex, ey+4), (s*62-20+ex, ey+16)] if s < 0 else [(s*62+20+ex, ey-10), (s*62-20+ex, ey+4), (s*62+20+ex, ey+16)], INK, stroke=10, close=False) for s in (-1, 1)]; poly(c, [(ex-26, ey+58), (ex-9, ey+48), (ex+9, ey+58), (ex+26, ey+48)], INK, stroke=9, close=False); [tear(c, s*150, -60+60*((t*1.2+s*.25) % 1), 1.8) for s in (-1, 1)]
        else: [circ(c, s*62+ex, ey, 14, INK) for s in (-1, 1)]; poly(c, [(ex-16, ey+46), (ex+16, ey+46)], INK, stroke=9, close=False)
def world(c, t, dark=0, heat=0):
    top = mixc(mixc(0xFF7CC6EE, 0xFF7E92A3, dark), 0xFFFFC46A, heat*.6); bot = mixc(mixc(0xFFE6F5F8, 0xFFB9C6CF, dark), 0xFFFFE9B8, heat*.6)
    grad(c, -600, GT, top, bot); c.drawRect(skia.Rect.MakeLTRB(-600, -4000, 1700, -595), P(top))
    if dark < .95: 
        with fade(c, 1-dark): sun(c, 850, 330, 92+70*heat, t)
    for i in range(9): rect(c, -60+i*150, 1080-i*67 % 170, 126, 500, mixc(mixc(0xFFCFE3EC, 0xFFA5B4BF, dark), 0xFFF7DDB0, heat*.6))
    ground(c, mixc(0xFFCFC7BA, 0xFF8E979E, dark)); [rect(c, -200+i*210-40, FL+110, 130, 22, WHITE, r=5, a=.6) for i in range(9)]
def home(c, op):
    rect(c, -80, 720, 430, GT-720, 0xFFF1DFC2); poly(c, [(-120, 730), (-20, 590), (300, 590), (400, 730)], 0xFF55657A); door(c, 190, GT, 190, 420, op, 0xFFB5764A); rect(c, 60, 900, 0, 0, INK); rect(c, 72, GT-6, 236, 40, 0xFFB9AE9E, r=6)
    window(c, -30, 850, 90, 150, 0xFFCDE8F2)
def paint(c, t):
    d = 4 if t >= D4 else 3 if t >= D3 else 2 if t >= D2 else 1; u = t-(0, D1, D2, D3, D4)[d]
    if d == 1:
        dark = prog(u, 1.2, .4)*(1-prog(u, 3.0, .28)); world(c, t, dark); op = prog(u, .12, .16)*(1-prog(u, .75, .2))+prog(u, 2.5, .14)*(1-prog(u, 2.95, .16)); home(c, op)
        cx = seg(u, (0, 1500), (.95, 1500), (1.45, 690, back), (3.0, 640), (3.28, 1500)); wet = u > 1.62
        if u > .25 and u < 2.92:
            x = lin(u, (.25, 190), (1.55, 660), (2.0, 660), (2.85, 190)); p = Play((0, lambda q: wk(wx(x, man), 1, 1)), (1.6, ps(1, torso=-6, head=-24, a1=(30, 60), a2=(-30, 20)), *sn), (2.0, lambda q: rn(-rx(x, man), -1, a1=(150, 100), a2=(140, 90)), .08, out)).at(u); w = fig(c, man, x, FL, p); 
            if u < 1.5: notes(c, *w['head'], u, .4, 1.4)
            mark(c, '!?', x+30, FL-690, u, 1.66, INK, .5, 120)
        cloudy(c, cx, 540, 1., 'smirk', t, mixc(0xFFE9EEF3, 0xFF8D9CAA, dark), -.4)
        if u > 1.55: vrain(c, t, prog(u, 1.55, .1)*(1-prog(u, 3.0, .2)), 640)
    elif d == 2:
        heat = inout(prog(u, 1.55, .6)); world(c, t, 0, heat); home(c, prog(u, .1, .14)*(1-prog(u, .7, .2)))
        x = lin(u, (.15, 190), (1.5, 640)); p = wk(wx(x, man), 1, 1, a1=(58, 144)) if u < 1.5 else ps(1, torso=6+4*heat, head=10*heat, a1=(58, 144), a2=(-6, 0))
        for i, (xx, k) in enumerate(((lerp(1300, 900, prog(u, 1.3, .6)), 'w'), (lerp(1420, 1010, prog(u, 1.4, .6)), 'm'))): f = P_(SHADE[i], k, scale=1.25); w = fig(c, f, xx, FL+10, wk(-wx(xx, f), -1) if u < 1.95 else ps(-1, torso=4, a1=(40, 150), a2=(-6, 0))); rect(c, w['head'][0]-w['r']*1.02, w['head'][1]-10, w['r']*1.5, 17, INK, r=6)
        if u > .16: w = fig(c, man, x, FL, p); umbrella(c, w['a1h'][0]+4, w['a1h'][1]-6, 5, 1.32); 
        if heat > .3: sweat(c, *w['head'], t, 3)
        cx = seg(u, (0, 1560), (.75, 1560), (1.05, 1010, out), (1.45, 1010), (1.7, 1600)); cloudy(c, cx, 620, .8, 'peek' if u < 1.42 else 'smirk', t, 0xFFE9EEF3, -1)
        mark(c, '…', cx-60, 440, u, 1.1, INK, .4, 110)
    elif d == 3:
        dark = prog(u, .42, .12)*(1-prog(u, 1.55, .2)); world(c, t, dark); home(c, prog(u, .05, .1)*(1-prog(u, .5, .1))+prog(u, .95, .08)*(1-prog(u, 1.3, .12))); x = lin(u, (.1, 190), (.62, 450), (.8, 450), (1.25, 190))
        if .1 < u < 1.28: fig(c, man, x, FL, rn(rx(x, man), 1) if u < .62 else ps(1, torso=-14, head=-26, a1=(110, 150), a2=(-60, -20)) if u < .8 else rn(-rx(x, man), -1))
        cy = seg(u, (0, -400), (.35, -400), (.52, 560, back), (1.5, 560), (1.7, -400)); cloudy(c, 520, cy, 1., 'smirk', t, mixc(0xFFE9EEF3, 0xFF8D9CAA, dark))
        if u > .5: vrain(c, t, prog(u, .5, .06)*(1-prog(u, 1.5, .15)), 660)
    else: final(c, t, u)
    for a, s in ((D1, '月'), (D2, '火'), (D3, '水'), (D4, '木')): lab(c, s+'曜日', 540, 210, t, a+.02, 1.05 if a != D3 else .8, 92)
    f = max(0, 1-min(abs(t-a) for a in (D2, D3, D4))/.05); 
    if f: c.drawColor((int(200*f) << 24) | 0xFFFFFF)
TOP = -2350                                  # 雲の上の高さ
def final(c, t, u):
    rise, sit_, down = 4.35, 6.3, 9.0; up_ = seg(u, (rise, 0), (6.0, 1), (down, 1), (10.15, 0, lambda k: k*k*(3-2*k))); cy = 960+up_*(TOP+80-960)
    shy = shake_ = 7*math.sin(u*70)*(3.25 < u < 4.3); dark = prog(u, 1.9, .3)*(1-prog(u, 5.0, .5))*(up_ < .9)
    with cam(c, 540+shake_, cy, 1):
        world(c, t, dark, 0)
        if up_ > .3: sun(c, 760, TOP-330, 190, t)
        if up_ > .05:                              # 途中の空
            for i in range(12): cloud_(c, (i*317) % 1200-40, 100-i*190, 1.2+.3*(i % 3), WHITE, .75)
        op = prog(u, .1, .14)*(1-prog(u, .7, .2))+prog(u, 10.25, .15)*(1-prog(u, 11.2, .2)); 
        # 虹
        rb = prog(u, 8.5, .5); cols = (0xFFE86A5A, 0xFFF2A24A, 0xFFF6D65A, 0xFF7CC576, 0xFF5FA8D3, 0xFF8C7CC8)
        pt = lambda k: (lerp(620, 250, k)+math.sin(k*math.pi)*330, lerp(TOP+120, FL-40, k))
        if rb > 0:
            for i, q in enumerate(cols): pts = [pt(k/40*rb) for k in range(41)]; poly(c, [(x+(i-2.5)*26, y) for x, y in pts], q, a=.9*(1-prog(u, 10.9, .5)), stroke=27, close=False)
        home(c, op)
        # 雲
        gr = mixc(0xFFE9EEF3, 0xFF8D9CAA, dark) if u < 3.2 else mixc(0xFF8D9CAA, 0xFF6D7785, prog(u, 3.2, .3)) if u < 5 else mixc(0xFF8D9CAA, 0xFFF4F7FA, prog(u, 5, .9))
        big = 1+.32*prog(u, 3.25, .45)*(1-prog(u, 3.85, .5)); cx = seg(u, (0, 1560), (.95, 1560), (1.5, 640, back), (3.8, 640), (6.0, 560)); cly = seg(u, (0, 430), (4.4, 430), (6.1, TOP+190))
        mood = 'smirk' if u < 2.4 else 'shock' if u < 3.1 else 'angry' if u < 5.2 else 'sweat' if u < 7.55 else 'shock' if u < 7.95 else 'happy'
        front_ = u < 6.0
        if front_: cloudy(c, cx, cly, big, mood, t, gr, -.3 if u < 2.4 else 0)
        # 男
        x = lin(u, (.15, 190), (1.55, 600)); y = FL; hold = None
        if u < rise:
            p = Play((0, lambda q: wk(wx(x, man), 1, .9, a2=(-46, 30))), (1.55, ps(1, torso=-2, head=-8, a1=(8, 12), a2=(-46, 30)), .15, out), (2.15, ps(1, torso=-10, head=-10, a1=(120, 158), a2=(-60, 10), l1=(24, 4), l2=(-22, -14)), .1, back), (3.8, lambda q: ps(1, torso=-14+4*math.sin(q*40), head=0, a1=(120, 158), a2=(110, 150), l1=(24, 4), l2=(-22, -14)), .15, out)).at(u)
        elif u < sit_: k = prog(u, rise, sit_-rise); x, y = lerp(600, 560, k)+90*math.sin(u*3.4)*(1-k), seg(u, (rise, FL), (6.0, TOP-60), (sit_, TOP+86, lambda q: q*q)); p = ps(1, torso=-4+8*math.sin(u*7), head=-6, a1=(158, 172), a2=(148, 168), l1=(18+22*math.sin(u*9), -10), l2=(-14+22*math.sin(u*9+1), -30))
        elif u < down: x, y = 560, TOP+86; p = Play((sit_, ps(1, torso=0, head=0, a1=(58, 144), a2=(-20, -6), l1=(84, 14), l2=(76, 8))), (6.9, ps(1, torso=6, head=34, a1=(58, 144), a2=(-20, -6), l1=(84, 14), l2=(76, 8)), .2, inout), (7.3, ps(1, torso=8, head=30, a1=(92, 120), a2=(-20, -6), l1=(84, 14), l2=(76, 8)), .25, back), (8.75, ps(1, torso=-6, head=-6, a1=(140, 160), a2=(-20, -6), l1=(84, 14), l2=(76, 8)), .15, out)).at(u)
        else:
            k = prog(u, down, 1.15)**1.25; qx, qy = pt(min(1, .02+k)); x, y = qx, qy-10
            p = ps(-1, torso=-20, head=-8, a1=(150, 170), a2=(-150, -170), l1=(80, 74), l2=(70, 66)) if u < 10.15 else Play((10.15, ps(1, torso=0, head=-10, a1=(150, 168+16*math.sin(u*12)), a2=(-8, 0))), (10.75, ps(-1, torso=0, a1=(20, 40)), .12, out)).at(u); 
            if u >= 10.15: x, y = lin(u, (10.15, 250), (10.75, 250), (11.0, 190)), FL
        vis = .15 < u < 11.05
        if vis and u < 2.15: umb_back = True
        if vis:
            def beh(cc, W_, xx, yy, s):
                if u < 2.15: cc.save(); cc.scale(1/s, 1/s); cc.translate(-xx, -yy); umbrella(cc, W_['a2h'][0]-6, W_['a2h'][1]+110, -14, 1.2, 0); cc.restore()
            air = rise < u < 10.15; w = fig(c, man, x, y, p, behind=beh, g=False if air else None)
            if 2.15 <= u < 8.75:
                rot = 6 if u < 3.8 else -10+8*math.sin(u*38) if u < rise else 5*math.sin(u*7) if u < sit_ else seg(u, (7.3, 4), (7.5, 26, back)); umbrella(c, w['a1h'][0]+4, w['a1h'][1]-6, rot, 1.32*(back(prog(u, 2.15, .14), 2.4) if u < 2.4 else 1))
            if 2.2 < u < 3.1: lines(c, x+40, FL-720, 14, 300, 372, 0xFFFFD75A, back(prog(u, 2.2, .14))*(1-prog(u, 2.95, .15)), -190, 10, 13)
            if u < 1.5: notes(c, *w['head'], u, .4, 1.5)
            if u > 6.4 and u < 7.3: sweat(c, *w['head'], t, 2)
        if not front_: cloudy(c, cx, cly, 1.25, mood, t, gr)
        if u >= 8.75: ux = 780; umbrella(c, 800, TOP+190+6*math.sin(t*2.2), 10+4*math.sin(t*5), 1.32)
        mark(c, '!?', cx+250, 330, u, 2.42, INK, .6, 130); mark(c, '!', 800, TOP-80, u, 7.55, HERO, .5, 130)
        if 1.95 < u < 5: vrain(c, t, prog(u, 1.95, .1)*(1-prog(u, 3.7, .3)), 540)
        if 3.75 < u < 6:                           # 風
            for i in range(16): r = random.Random(i); v = ((u*1.6+r.random()) % 1); yy = FL+100-v*1500-up_*(FL-TOP-300); xx = 120+r.random()*840; q = skia.Path(); q.moveTo(xx-60, yy+160); q.quadTo(xx+90*math.sin(v*6+i), yy+60, xx+30, yy-60); c.drawPath(q, P(WHITE, math.sin(math.pi*v)*.85, 9))
        if 7.95 < u < 9.6:
            for i in range(6):
                v = (u-7.95-i*.16)/1.
                if 0 < v < 1: heart(c, 560+(i % 3-1)*190, TOP+20-240*v, 1.4, HERO, math.sin(math.pi*v), 10*math.sin(i*3+v*4))
        if 8.0 < u < 10.4: vrain(c, t, .8*(1-prog(u, 9.9, .5)), TOP+330, FL, 260)
if __name__ == '__main__': run(paint, DUR, sys.argv[1:])
