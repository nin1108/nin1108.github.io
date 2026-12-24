"""2. あと5分: 寝る前のスマホがやめられない夜"""
from common import *
DUR = 18.6; man = P_(HERO, scale=1.42); BY = FL-190        # マットの上面
def digi(c, x, y, s, k=1., alarm=False):
    with at(c, x, y, k): rect(c, -250, -110, 500, 220, INK, r=36); rect(c, -230, -90, 460, 180, 0xFFE8493A if alarm else 0xFF16202E, r=24); text(c, s, 0, 48, 138, WHITE if alarm else 0xFF8FE3C1)
def bedroom(c, t, dawn, clk_, alarm=False, pop=0):
    wall = mixc(0xFF2A3355, 0xFFFBE9CF, dawn); c.drawColor(wall); sky = mixc(0xFF111A3C, 0xFFFFC98A, dawn) if dawn < .8 else mixc(0xFFFFC98A, 0xFF9FD6F0, (dawn-.8)/.2)
    window(c, 640, 560, 330, 380, sky); c.save(); c.clipRect(skia.Rect.MakeXYWH(640, 560, 330, 380)); r = random.Random(2)
    if dawn < .7: [circ(c, 640+r.random()*330, 560+r.random()*380, 3, WHITE, 1-dawn) for _ in range(26)]
    mx = 640+330*moon_[0]; my = 660+90*(moon_[0]*2-1)**2; circ(c, mx, my, 44, mixc(0xFFFFF3C4, sky, dawn)); circ(c, mx+16, my-10, 38, sky)
    if dawn > .3: circ(c, 860, lerp(1050, 760, dawn), 70, 0xFFFFE08A)
    c.restore(); frame_(c, 640, 560, 330, 380)
    digi(c, 320, 420, clk_, 1+.12*pop, alarm)
    ground(c, mixc(0xFF1E2543, 0xFFD9B98C, dawn))
    rect(c, 930, FL-240, 190, 240, mixc(0xFF3E3350, 0xFFB98A5E, dawn), r=8); poly(c, [(960, FL-360), (1080, FL-360), (1050, FL-450), (990, FL-450)], mixc(0xFF6B6480, 0xFFF3D8A8, dawn)); rect(c, 1013, FL-362, 14, 122, INK)
moon_ = [0.]
def bigbed(c, dawn, front=False, cover=0, x0=60, x1=900):
    q = mixc(0xFF6C7FB8, 0xFF8FB4DC, dawn)
    if not front:
        shadow(c, x0-10, x1+20, FL-2, 1.4); rect(c, x0-26, FL-380, 38, 380, mixc(0xFF4A3B4C, 0xFF9A7650, dawn), r=12); rect(c, x1-10, FL-250, 32, 250, mixc(0xFF4A3B4C, 0xFF9A7650, dawn), r=10); rect(c, x0, BY, x1-x0, 90, mixc(0xFFBFC6DE, WHITE, dawn), r=26); rect(c, x0, BY+66, x1-x0, 46, mixc(0xFF5A4A5C, 0xFFB58F63, dawn), r=8); rect(c, x0+20, BY-52, 190, 74, mixc(0xFFD5DAEC, WHITE, dawn), r=34)
    elif cover: 
        a = skia.Path(); a.moveTo(330, BY+64); a.lineTo(330, BY-60); a.quadTo(560, BY-150*cover, x1-10, BY-66); a.lineTo(x1-10, BY+64); a.close(); c.drawPath(a, P(q)); c.drawPath(a, P(mixc(q, WHITE, .3), stroke=8))
def phone(c, x, y, rot, lit=True, s=1.):
    if lit: glow(c, x, y+20, 300*s, 0xFFBFE8FF, .42)
    with at(c, x, y, s, rot): rect(c, -30, -56, 60, 112, INK, r=13); rect(c, -23, -46, 46, 88, 0xFFDDF3FF if lit else 0xFF3A4252, r=5)
LIE = dict(l1=(-3, -3), l2=(-6, -5))
def lie(hx, a1=(66, 104), a2=(52, 96), head=10, **k): return ps(1, rot=88, torso=0, head=head, a1=a1, a2=a2, **dict(LIE, **k))
def paint(c, t):
    with cam(c, 540, 1010, 1.1): _paint(c, t)
def _paint(c, t):
    # (始まり, 時刻, 夜明け, 月の位置)
    ck = [(0, '23:00', 0, .15), (2.9, '0:30', 0, .4), (3.75, '2:00', 0, .6), (4.6, '3:30', .0, .85), (5.9, '5:00', .3, 1.1), (6.7, '6:58', .75, 1.2)]
    if t < 9.9 or t >= 14.7:
        end = t >= 14.7; dawn = 0; s = '22:50'; pop = 0; alarm = False
        if not end:
            i = max(k for k in range(len(ck)) if ck[k][0] <= t); a, s, dawn, m = ck[i]; moon_[0] = m; pop = 1-prog(t, a, .16) if i else 0
            if t > 7.35: s = '6:59'; pop = 1-prog(t, 7.35, .16)
            if t > 7.95: s = '7:00'; alarm = t < 8.75 and int(t*9) % 2 == 0; pop = abs(math.sin(t*38))*.8 if t < 8.75 else 0; dawn = .9
            if t > 9.1: k = prog(t, 9.1, .6); mm = int(lerp(420, 525, k)); s = f'{mm//60}:{mm%60:02d}'; dawn = 1
        else: moon_[0] = .1; s = '22:50' if t < 16.6 else '22:55' if t < 17.7 else '23:00'; pop = 1-prog(t, 17.7, .16) if t >= 17.7 else 0
        # 画面全体をスマホの光で照らす
        bedroom(c, t, dawn, s, alarm, pop); bigbed(c, dawn); hx = 520; y = BY+8; hit = lambda a: a <= t < a+.75; ph = None; cover = 1
        if end:
            if t < 15.05: k = prog(t, 14.7, .35); p = ps(1, rot=88*k**2, torso=0, head=8, a1=(20, 14), a2=(4, 2), **LIE); y = lerp(BY-160, BY+8, k*k); cover = 0
            else: p = Play((0, lie(hx, (16, 10), (4, 2), 6)), (16.1, lie(hx, (16, 10), (4, 2), 22), .3, inout), (16.65, lambda q: lie(hx, (40+3*math.sin(q*40), 30), (4, 2), 22), .6, inout), (17.35, lie(hx), .25, back)).at(t)
        elif t < 2.9: p = Play((0, lambda q: lie(hx, (66+1.5*math.sin(q*3), 104))), (1.35, lie(hx, (60, 80), (46, 74)), .06, out), (1.5, lie(hx, (110, 160), (100, 156), 2), .12, out), (2.2, lie(hx), .2, inout)).at(t)
        elif t < 3.75: p = lie(hx, (60, 110), (46, 100), 24, l1=(60, -20), l2=(20, 10))
        elif t < 4.6: p = ps(1, rot=88, torso=0, head=4, a1=(70, 104), a2=(60, 98), l1=(86, 84), l2=(78, 88))
        elif t < 5.9: p = ps(-1, rot=-88, torso=0, head=-34, a1=(150, 168), a2=(140, 160), l1=(2, -58), l2=(0, -30+30*math.sin(t*5))) if t < 5.35 else ps(-1, rot=-90, torso=0, head=6, a1=(150, 176), a2=(4, 2), l1=(5, 4), l2=(3, 2))
        elif t < 6.7: p = lie(hx, (62, 110), (30, 60), 18)
        elif t < 9.1: p = Play((6.7, lie(hx)), (7.05, lie(hx, (16, 10), (4, 2), 4), .2, inout), (7.98, lambda q: ps(1, rot=88+3*math.sin(q*60), torso=0, head=4, a1=(20, 20), a2=(4, 2), **LIE), .04, out), (8.6, lie(hx, (150, 168), (4, 2), 4), .1, out), (8.95, lie(hx, (16, 10), (4, 2), 4), .15, inout)).at(t)
        else: p = Play((9.1, lie(hx, (16, 10), (4, 2), 4)), (9.72, ps(1, rot=0, torso=-10, head=-10, a1=(150, 170), a2=(-150, -170), l1=(88, 86), l2=(82, 90)), .1, out)).at(t); cover = 0 if t > 9.72 else 1
        if not end and 3.75 <= t < 5.9: cover = 0
        flip = not end and 4.6 <= t < 5.9
        w = fig(c, man, 560 if not flip else 470, y, p, g=False); h, hd = w['a1h'], w['head']
        # スマホ
        using = (t < 7.05 and not flip) or t >= 17.35 if not end else t >= 17.35
        if end and 15.05 < t < 17.45: phone(c, 1000, FL-262, 90, 15.6 < t, .9); mark(c, 'ブブッ', 960, FL-560, t, 15.6, INK if 0 else WHITE, .7, 60)
        if flip: 
            if t < 5.35: phone(c, h[0]-30, h[1]-36, -14)
            else: phone(c, h[0]-10, BY-40, -86, t < 5.6)
        elif t < 7.05 and not end or end and t >= 17.35:
            if 1.32 <= t < 2.2: k = prog(t, 1.32, .1); fx = lerp(h[0], hd[0]+14, k); fy = lerp(h[1]-34, hd[1]-44, k*k); phone(c, fx, fy, lerp(80, 96, k))
            else: phone(c, h[0]-16, h[1]-30, 78)
        elif not end and t < 9.1: phone(c, 1000, FL-262, 90, 7.95 < t < 8.75, .9)
        if 1.42 <= t < 1.9: k = prog(t, 1.42, .1); lines(c, hd[0], hd[1]-20, 9, 100, 160, 0xFFFFD75A, back(k)*(1-prog(t, 1.7, .2)), -190, 10, 13); mark(c, 'ゴッ', hd[0]+170, hd[1]-190, t, 1.42, 0xFFFFD75A, .55, 110)
        if 5.38 <= t < 5.9 or 7.3 < t < 7.95 or 8.95 < t < 9.7 or end and 15.2 < t < 15.6: [text(c, 'z', hd[0]-20-i*46, hd[1]-90-i*66-10*math.sin(t*5), 70+i*18, WHITE if dawn < .5 else INK) for i in range(3)]
        bigbed(c, dawn, True, cover)
        cx = 800; catp = nk.c_nap(t) if not (1.42 < t < 2.2 or 7.95 < t < 8.8 or t > 9.7 and not end) else nk.c_up; cat(c, cx, BY-(70 if cover else 0)+8, -1, catp, t, 1.0, g=False)
        if 8.62 < t < 9.1: mark(c, 'あと5分…', 520, 800, t, 8.62, INK, .5, 96)
        if t > 9.72 and not end: mark(c, '!!!', 560, 760, t, 9.72, HERO, .3, 190)
        if .1 < t < 1.3 or end and t > 17.7: a = 17.7 if end else .1; lab(c, 'あと5分だけ', 540, 200, t, a-(0 if end else .8), 2.1, 74, WHITE, 0xFF46548A)
        if 7.95 < t < 8.6: lines(c, 320, 420, 14, 300, 372, 0xFFE8493A, 1+.06*math.sin(t*60), 0, 360, 14)
    elif t < 11.5:                                          # 全力で走る
        u = t-9.9; c.drawColor(0xFFBFE3F2); sun(c, 830, 330, 90, t); [rect(c, (i*260-u*1500) % 1820-300, 1130-i*67 % 260, 210, 700, 0xFFA9CBD8) for i in range(7)]; [rect(c, (i*300-u*2300) % 2100-300, 1220, 190, 300, (0xFFF1DFC2, 0xFFE8B9A0, 0xFFC9D8B0)[i % 3]) for i in range(7)]; ground(c, 0xFFCFC7BA); [rect(c, (i*300-u*2900) % 2100-300, FL+110, 150, 22, WHITE, r=5, a=.7) for i in range(7)]
        x = lin(u, (0, 200), (.5, 560), (1.25, 620), (1.6, 1300)); p = rn(u*2.9, 1); w = fig(c, man(acc=('tie',)), x, FL, p); hd = w['head']; with_ = None
        with at(c, hd[0]+w['r']*1.1, hd[1]+16, 1.25, 12): rect(c, -10, -34, 74, 74, 0xFFE9B872, r=14); rect(c, -2, -26, 58, 58, 0xFFFBE7BE, r=9)
        sweat(c, *hd, t, 3); [rect(c, (i*331-u*3600) % 1500-200, 620+i*97 % 760, 260, 9, WHITE, r=4, a=.6) for i in range(9)]; [circ(c, x-90-i*70, FL-10-30*abs(math.sin(u*20+i)), 24-4*i, WHITE, .7) for i in range(4)]; text(c, '8:45', 540, 330, 130, INK)
    elif t < 13.2:                                          # 会社で舟をこぐ
        u = t-11.5; c.drawColor(0xFFE9EEF0); [rect(c, 60+i*340, 460, 280, 330, 0xFFBFE3F2, r=8) for i in range(3)]; ground(c, 0xFFB9C3C9)
        with at(c, 190, FL, 1.5): shadow(c, -90, 60, 0); s2.chair(c, 100, 0); s2.desk(c, 330, 0)
        nod = abs(math.sin(u*2.6))**3; b_ = prog(u, 1.15, .1); p = ps(1, torso=16+20*nod*(1-b_)+46*b_, head=12+34*nod*(1-b_)+20*b_, a1=(50, 96), a2=(46, 90), l1=(88, 2), l2=(80, -6)); w = fig(c, man(acc=('tie',), scale=1.5), 320, FL, p); hd = w['head']; [text(c, 'z', hd[0]+90+i*50, hd[1]-90-i*66, 70+i*18, INK) for i in range(3)] if u < 1.15 else None; mark(c, 'ゴン', hd[0]+150, hd[1]-130, u, 1.18, INK, .5, 120)
        if u > 1.18: lines(c, hd[0]+20, hd[1], 7, 90, 140, INK, back(prog(u, 1.18, .1)), -180, 0, 11, 1-prog(u, 1.45, .2))
        text(c, '14:00', 540, 330, 130, INK)
    else:                                                    # 夜、ふらふら帰る
        u = t-13.2; grad(c, 0, GT, 0xFF1B2450, 0xFFE58A6B); circ(c, 220, 380, 60, 0xFFFFF3C4); [rect(c, -60+i*150, 1080-i*67 % 230, 126, 500, 0xFF3A3F66) for i in range(9)]; [rect(c, -30+i*75, 1130+i*53 % 200, 22, 30, 0xFFF6D98A, a=.8) for i in range(15)]; ground(c, 0xFF4A4A63); rect(c, 300, FL-760, 18, 760, INK); glow(c, 309, FL-760, 330, 0xFFFFE9A8, .5); circ(c, 309, FL-770, 40, 0xFFFFF0BE)
        x = 330+u*270; p = wk(wx(x, man), 1, .6, torso=30+5*math.sin(u*5), head=34, a1=(6, 4), a2=(-2, -4)); w = fig(c, man(acc=('tie',)), x, FL, p); lab(c, '今日こそ早く寝る', 540, 640, u, .12, 1.4, 76)
    for a in (2.9, 3.75, 4.6, 5.9, 6.7, 9.9, 11.5, 13.2, 14.7):
        f = 1-prog(t, a, .09) if t >= a else 0
        if f: c.drawColor((int(170*f) << 24) | 0xFFFFFF)
import scenes2 as s2
if __name__ == '__main__': run(paint, DUR, sys.argv[1:])
