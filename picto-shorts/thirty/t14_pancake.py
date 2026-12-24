"""14. ホットケーキ: 高く返しすぎた"""
from kit import *
DUR = 18.8; man, wife = P_(HERO, scale=1.5), P_(WIFE, 'w', scale=1.42); SX = 640; CEIL = 330; CAKE, EDGE = 0xFFF0C070, 0xFFB9743A
T = dict(land=.35, f1=1.3, c1=2.0, f2=2.9, stick1=3.2, wait=3.6, f3=5.4, stick2=5.65, f4=6.5, stick3=6.72, f5=7.3, stick4=7.5, wife=8.3, ask=9.2, inno=9.5, look=10.3, d1=11.0, d2=11.7, d3=12.2, cat=12.7, rain=13.2, stack=14.2, butter=14.9, eat=15.6, last=17.4)
def pc(c, x, y, s=1., rot=0, flat=.3, face=0):
    """ホットケーキ (少し斜めから)"""
    with at(c, x, y, s, rot): c.drawOval(skia.Rect.MakeLTRB(-92, -92*flat+16, 92, 92*flat+16), P(EDGE)); c.drawOval(skia.Rect.MakeLTRB(-92, -92*flat, 92, 92*flat), P(CAKE)); c.drawOval(skia.Rect.MakeLTRB(-72, -72*flat, 72, 72*flat), P(0xFFD9954A))
def pan(c, h, rot=0, f=1):
    """h は手の位置"""
    with at(c, h[0], h[1], 1, rot, f): rect(c, -14, -11, 128, 22, INK, r=10); poly(c, [(104, -16), (322, -16), (300, 26), (126, 26)], 0xFF3A3F48); c.drawOval(skia.Rect.MakeLTRB(104, -30, 322, 0), P(0xFF565D68))
    return h[0]+f*213, h[1]-16
def kitchen(c, t):
    room(c, 0xFFE9F0E2, 0xFFF9FBF3, 0xFFCDB899); c.drawRect(skia.Rect.MakeLTRB(-600, -900, 1700, CEIL-30), P(WHITE)); rect(c, -600, CEIL-34, 2300, 34, 0xFFD9D5C8); [rect(c, x, y, 118, 78, WHITE, r=5, a=.55) for x in range(-190, 1300, 130) for y in range(990, 1160, 90)]
    wind(c, 80, 480, 250, 300, 0, t); rect(c, 860, 460, 300, 260, 0xFFB98A5E, r=8); rect(c, 872, 472, 132, 236, 0xFFC99C70, r=6); rect(c, 1012, 472, 140, 236, 0xFFC99C70, r=6)
    shadow(c, 480, 1160, FL-2, 1.4); rect(c, 480, FL-250, 700, 250, 0xFF8FAE9A, r=6); rect(c, 460, FL-270, 740, 30, 0xFFEDE6D6, r=8); [rect(c, x, FL-222, 150, 200, mixc(0xFF8FAE9A, INK, .1), r=6) for x in (800, 970)]; rect(c, 510, FL-222, 250, 200, INK, r=12); rect(c, 535, FL-190, 200, 120, 0xFF5A3A30, r=8)
    rect(c, 540, FL-288, 200, 18, INK, r=6); [c.drawOval(skia.Rect.MakeLTRB(560+i*28, FL-306-6*math.sin(t*20+i*2), 580+i*28, FL-284), P(0xFF4FA3E0, .9)) for i in range(6)]
CX = [600, 480, 760, 350]                    # 天井に貼りついた場所
def ceil_(c, x, k=1., t=0, wob=0): pc(c, x, CEIL+6+wob, 1, 0, .26*k)
def paint(c, t):
    v = camk(t, (0, (540, 1000, 1.06)), (T['wait'], (540, 900, .98), .4), (T['ask'], (400, 960, 1.16), .4), (T['look']-.1, (440, 850, 1.0), .4), (T['stack']-.1, (540, 1080, 1.2), .4), (T['last']-.5, (540, 1000, 1.06), .5))
    with view(c, v, shake(t, (T['stick1'], 14), (T['stick2'], 14), (T['stick3'], 14), (T['stick4'], 14), (T['d1']+.3, 8))):
        kitchen(c, t); mx = seg(t, (0, 330), (T['stack']-.4, 330), (T['stack'], 330)); eat = t > T['stack']-.1
        fl = [T['f1'], T['f2'], T['f3'], T['f4'], T['f5']]; dip = sum(-26*math.sin(math.pi*prog(t, a-.32, .3))+34*pulse(t, a-.02, a+.3, .05, .25) for a in fl)
        inno = on(t, T['inno'], T['look']-.05); p = A_(t, *ACT); w = pw_ = None
        if not eat:
            w = fig(c, man, mx, FL+24, p); h = w['a1h']; pw_ = pan(c, h, -4-dip*.5 if not inno else 60, 1) if t < T['rain'] else None
        # フライパンの上、宙、天井
        if pw_:
            inpan = t < T['f1'] and t > T['land'] or on(t, T['c1'], T['f2']) or on(t, T['f3']-1.0, T['f3']) or on(t, T['stick2']+.3, T['f4']) or on(t, T['stick3']+.25, T['f5'])
            if t < T['land']: q = prog(t, 0, T['land']); pc(c, pw_[0], lerp(CEIL+10, pw_[1]-8, q*q), 1, 200*q)
            elif inpan and not inno: pc(c, pw_[0], pw_[1]-10, min(1, back(prog(t, T['f3']-1.0, .2)) if on(t, T['f3']-1., T['f3']) else 1), 0, .2)
            if on(t, T['f1'], T['c1']): q = prog(t, T['f1'], T['c1']-T['f1']); pc(c, pw_[0], pw_[1]-10-420*4*q*(1-q)*.8, 1, 360*q, .3+.3*abs(math.sin(q*9)))
        ST = [T['stick1'], T['stick2'], T['stick3'], T['stick4']]; FF = [T['f2'], T['f3'], T['f4'], T['f5']]; DR = [T['d1'], T['d2'], T['d3'], T['cat']]; TG = [(150, 840), (330, 850), (250, 0), (0, 0)]
        for i in range(4):
            x = CX[i]
            if on(t, FF[i], ST[i]): q = prog(t, FF[i], ST[i]-FF[i]); pc(c, lerp(543, x, q), lerp(1090, CEIL+8, q), 1, 220*q, .3)
            elif on(t, ST[i], DR[i]): wob = 5*math.sin(t*26)*prog(t, DR[i]-.7, .5); ceil_(c, x, 1+.6*(1-prog(t, ST[i], .15)), t, wob); (impact(c, x, CEIL+20, t, ST[i], 90, INK, .3, 12)); (poly(c, [(x-30, CEIL+22), (x-28, CEIL+22+40*prog(t, DR[i]-1.2, 1.2))], 0xFFF0B030, stroke=12, close=False) if t > DR[i]-1.2 else None)
        # 妻
        wx_ = seg(t, (T['wife']-.4, -160), (T['ask']-.1, 140)); 
        if t > T['wife']-.4 and not eat:
            w2 = fig(c, wife, wx_, FL+50, A_(t, (0, lambda q: wk(q*1.7, 1, .8)), (T['ask']-.1, ps(1, torso=6, head=6, a1=(40, 96), a2=(-10, 0)), .15, inout), (T['look']+.2, ps(1, torso=-8, head=-34, a1=(20, 60)), .3, inout), (T['d1']+.28, ps(1, torso=4, head=6, a1=(60, 20), a2=(-60, -20)), .06, out), (T['d2']+.3, lambda q: ps(1, torso=-10+5*math.sin(q*24), head=0, a1=(50, 130), a2=(40, 124)), .15, inout)))
            mark(c, '?', wx_+110, 800, t, T['ask'], INK, .8, 140)
        for i, (a, tg) in enumerate(((T['d1'], 'w'), (T['d2'], 'm'))):                                        # 頭の上に落ちる
            ww = w2 if i == 0 and t > T['wife']-.4 and not eat else w
            if eat or t < a: continue
            q = prog(t, a, .3); hx, hy = ww['head'][0], ww['head'][1]-ww['r']*.75; pc(c, lerp(CX[3 if i == 0 else 1], hx, q) if q < 1 else hx, lerp(CEIL, hy, q*q), 1, 0, .3 if q < 1 else .24); 
            if q >= 1: [capsule(c, (hx+d*78, hy+6), (hx+d*84, hy+44), 14, 11, P(CAKE)) for d in (-1, 1)]
            impact(c, hx, hy, t, a+.3, 90, 0xFFE58D3C, .3, 10)
        if not eat and w is not None:
            if inno: [note(c, w['head'][0]+60+i*50, w['head'][1]-70-60*((t+i*.4) % 1), 1.1, 1-((t+i*.4) % 1), INK) for i in (0, 1)]; sweat(c, *w['head'], t, 2)
            mark(c, '!!', w['head'][0]+80, w['head'][1]-70, t, T['stick1']+.1, INK, .6, 130)
            if on(t, T['wait']+.9, T['f3']-1.): mark(c, '…', w['head'][0]+100, w['head'][1]-60, t, T['wait']+.8, INK, .7, 140)
        # ネコも 1 枚
        if t > T['d3']-.6 and not eat:
            cx = seg(t, (T['d3']-.6, 1200), (T['d3'], 860)); q = prog(t, T['d3'], .3); kitty(c, cx, FL+130, -1, C_.c_walk(t) if t < T['d3'] else C_.c_up if t < T['d3']+.3 else dict(C_.c_smug, eye=0), t, 1.05)
            if t > T['d3']: pc(c, lerp(CX[2], cx-34, q), lerp(CEIL, FL-118, q*q), .9, 0, .28); impact(c, cx-34, FL-118, t, T['d3']+.3, 80, 0xFFE58D3C, .3, 10)
        # 重なって塔になる
        N = 6; px, py = 540, FL-250
        if t > T['rain']-.2:
            k = back(prog(t, T['rain']-.2, .2)); tk = prog(t, T['stack']-.25, .3); 
            if eat:
                tbl(c, 540, FL+20, 560, 268); wm = fig(c, wife, 190, FL+30, EATP(t, 1)); wh = fig(c, man, 890, FL+30, EATP(t+.17, -1)); [stool(c, x, FL+30) for x in (180, 900)]; kitty(c, 540, FL+190, 1, C_.c_up, t, 1.)
            py = FL-262 if eat else FL-290; sc = max(.01, k); c.drawOval(skia.Rect.MakeLTRB(px-140*sc, py-14, px+140*sc, py+26), P(WHITE)); c.drawOval(skia.Rect.MakeLTRB(px-110*sc, py-8, px+110*sc, py+14), P(0xFFDDE3EC)); left = N if t < T['eat'] else max(0, N-int((t-T['eat'])/.27))
            for i in range(min(N, left)):
                a = T['rain']+i*.15; q = prog(t, a, .28)
                if q > 0: pc(c, px+[0, 5, -6, 4, -3, 2][i], lerp(CEIL-100, py-14-i*27, q*q), 1.05, 0, .26)
            top = py-14-(N-1)*27
            if t > T['butter'] and left == N:                    # バターとはちみつ
                q = back(prog(t, T['butter'], .2)); c.drawOval(skia.Rect.MakeLTRB(px-62*q, top-17*q, px+62*q, top+17*q), P(0xFFE8962E)); [capsule(c, (px+dx, top+12), (px+dx, top+12+ln*prog(t, T['butter']+.1, .5)), 13, 14, P(0xFFE8962E)) for dx, ln in ((-52, 90), (-14, 130), (34, 104), (60, 60))]; rect(c, px-26*q, top-40*q, 52*q, 30*q, 0xFFFFF0A8, r=6); lines(c, px, top-40, 12, 190, 240, GOLD, q, 180, 360, 11)
            if on(t, T['eat'], T['eat']+.27*N): [circ(c, x+30*math.sin(t*22+i*2), 1000+((t*3+i*.3) % 1)*90, 7, EDGE, 1-((t*3+i*.3) % 1)) for x in (260, 820) for i in range(3)]
        if t > T['last']-.9:                                     # 天井に、もう 1 枚
            wob = 6*math.sin(t*26)*prog(t, T['last'], .8); ceil_(c, 543, 1, t, wob+10*prog(t, T['last'], 1.3)); [mark(c, '!', x, 800, t, T['last']-.2, INK, .7, 130) for x in (250, 830)]
    shut(c, t, DUR, .6, 540, 500); shut(c, t, 0, .6, 560, 800)
def EATP(t, f):
    k = math.sin(t*13)
    if t < T['eat']: return ps(f, torso=0, head=-4, a1=(120, 160), a2=(110, 150), **SIT_)
    if t < T['eat']+.27*6: return ps(f, torso=10+3*k, head=6, a1=(60+24*k, 120), a2=(60-24*k, 120), **SIT_)
    if t < T['last']-.25: return ps(f, torso=-12, head=-6, a1=(20, 80), a2=(14, 70), **SIT_)
    return ps(f, torso=-8, head=-34, a1=(20, 60), a2=(14, 50), **SIT_)
HOLD = dict(a1=(56, 88), a2=(-14, 10)); CATCH = lambda q: ps(1, torso=-6, head=-30, a1=(70+6*math.sin(q*3), 92), a2=(60, 80), l1=(14, 0), l2=(-14, -10))
_f = lambda a: [(a-.32, ps(1, torso=10, head=2, a1=(36, 64), a2=(-20, 0), l1=(20, -10), l2=(-12, -26)), .22, inout), (a-.06, ps(1, torso=-8, head=-20, a1=(84, 106), a2=(-50, -20), l1=(6, 0), l2=(-14, -10)), .08, out)]
ACT = [(0, ps(1, torso=-2, head=-10, **HOLD)), (T['land'], ps(1, torso=6, head=4, a1=(46, 80), a2=(-14, 10)), .08, out), (T['land']+.2, ps(1, torso=0, head=0, **HOLD), .15, inout), *_f(T['f1']), (T['c1'], ps(1, torso=6, head=4, a1=(46, 80), a2=(-14, 10)), .08, out), (T['c1']+.2, ps(1, torso=-6, head=-4, a1=(56, 88), a2=(-60, -130)), .15, back), *_f(T['f2']), (T['stick1']+.1, ps(1, torso=-12, head=-24, a1=(70, 90), a2=(-90, -60)), .1, back), (T['wait'], CATCH, .2, inout), (T['f3']-1., ps(1, torso=6, head=10, **HOLD), .2, inout), *_f(T['f3']), (T['stick2']+.1, ps(1, torso=-10, head=-26, a1=(66, 90), a2=(-40, 0)), .1, back), *_f(T['f4']), (T['stick3']+.08, ps(1, torso=-10, head=-26, a1=(66, 90), a2=(-40, 0)), .1, back), *_f(T['f5']), (T['stick4']+.1, ps(1, torso=4, head=-26, a1=(50, 80), a2=(-10, 0)), .15, inout),
    (T['wife'], ps(-1, torso=-6, head=0, a1=(-40, -80), a2=(20, 30)), .14, back), (T['inno'], lambda q: ps(1, torso=0, head=-6+4*math.sin(q*7), a1=(-20, -60), a2=(-30, -70), l1=(8, 0), l2=(-6, 14)), .15, inout), (T['look'], ps(1, torso=2, head=16, a1=(-20, -60), a2=(-30, -70)), .2, inout), (T['d1']+.3, ps(-1, torso=-14, head=-6, a1=(130, 160), a2=(-120, -150), l1=(20, 0), l2=(-10, -20)), .1, back), (T['d2']+.28, ps(-1, torso=6, head=8, a1=(60, 20), a2=(-60, -20)), .06, out), (T['d2']+.55, lambda q: ps(-1, torso=-10+5*math.sin(q*24), a1=(50, 130), a2=(40, 124)), .15, inout), (T['rain']-.1, ps(1, torso=-8, head=-20, a1=(150, 170), a2=(-150, -170)), .12, back)]
def sound(m):
    m.M('hajimetenookashidukuri', 0, T['f2'], 1, 1., .05, .1); m.M('shinobiashi', T['wife'], T['d1']+.1, 0, .85, .1, .05); m.M('hajimetenookashidukuri', T['rain'], DUR, 31, 1.1, .1, .3)
    m.E(.35, 'pan_fry_bacon', .14, T['wife']-.5, 1, fi=.2, fo=.4, loop=True); m.E(T['land'], 'put_frying_pan', .4)
    for a in ('f1', 'f2', 'f3', 'f4', 'f5'): m.E(T[a]-.06, 'swish1_1', .4, .3); m.put(T[a], sweep(500, 1400, .25), .1)
    m.E(T['c1'], 'put_frying_pan', .4); m.E(T['c1']+.2, 'sp_glock', .36)
    for i, a in enumerate(('stick1', 'stick2', 'stick3', 'stick4')): m.E(T[a], 'short_clap1', .7, .18, pitch=.8); m.E(T[a]+.02, 'poyo', .3, pitch=.7+.1*i)
    m.E(T['stick1']+.1, 'surprise', .3, .5); m.E(T['wait']+.8, 'crow1', .24, .6, fo=.2); m.steps(T['wife']-.3, T['ask']-.1, .26, .2, -.3); m.E(T['ask'], 'by_chance', .24); m.E(T['inno'], 'whistle2', .2, .75, fo=.1)
    for a, p in ((T['d1'], .7), (T['d2'], .8), (T['d3'], 1.1)): m.put(a, sweep(1300, 500, .3), .12); m.E(a+.3, 'poka', .5); m.E(a+.32, 'poyo', .34, pitch=p)
    [m.E(T['rain']+.26+i*.15, 'poyo', .3, pitch=.8+.14*i) for i in range(6)]; m.E(T['butter'], 'sp_glock', .5); m.E(T['butter']+.05, 'sp_celesta', .3); [m.E(T['eat']+i*.27, 'soft_serve_cone1', .34, .22, .1+.2*(i % 3), (-.3, .3)[i % 2]) for i in range(6)]; m.E(T['last']-.2, 'surprise', .34, .5); m.E(T['last']+.1, 'drip_down1', .3, .8)
if __name__ == '__main__': main(paint, sound, DUR)
