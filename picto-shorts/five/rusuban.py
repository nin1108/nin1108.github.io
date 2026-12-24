"""4. おるすばん: 会社の飼い主と、家で待つ犬"""
from common import *
DUR = 20.4; man = P_(HERO, scale=1.42); FUR, FUR2, EAR = 0xFFD9964F, 0xFFFFF1DC, 0xFF9A5F2E; DX = 830
def dog(c, x, y, face, t, mode='sit', k=1.25, wag=1., g=None, look=0, hop=0):
    """mode: sit lie stand run sleep"""
    if g is not False: shadow(c, x-120*k, x+100*k, y if g is None else g, clamp(1-hop/300, .3, 1))
    with at(c, x, y-hop, k, 0, k*face):
        pt = P(FUR); wg = math.sin(t*(26 if wag > 1 else 9))*(46 if wag > 1 else 20)*wag if wag else 0; B = dict(sit=((-48, -52), (18, -128), (50, -206)), lie=((-70, -40), (44, -44), (110, -78)), sleep=((-70, -40), (44, -40), (112, -34)), stand=((-66, -92), (52, -100), (104, -172)), run=((-70, -96), (56, -96), (114, -152)))[mode]; hip, sh, hd = B
        ta = math.radians((-58 if mode in ('sit', 'stand', 'run') else -160)+wg); tl = 92; capsule(c, (hip[0]-26, hip[1]-8), (hip[0]-26-abs(math.cos(ta))*tl, hip[1]-8+math.sin(ta)*tl if mode != 'sleep' else hip[1]+20), 17, 11, pt)
        s = math.sin(t*20)
        L_ = dict(sit=[((18, -110), (32, -12)), ((18, -110), (6, -12)), ((-48, -40), (-6, -12))], lie=[((44, -34), (112, -13)), ((-70, -30), (-14, -13))], sleep=[((44, -34), (128, -13)), ((-70, -30), (-14, -13))], stand=[((52, -92), (58, -12)), ((52, -92), (34, -12)), ((-66, -84), (-60, -12)), ((-66, -84), (-86, -12))], run=[((56, -90), (100+40*s, -26)), ((56, -90), (100-40*s, -26)), ((-70, -90), (-96-40*s, -26)), ((-70, -90), (-96+40*s, -26))])[mode]
        for i, (a, b_) in enumerate(L_): capsule(c, a, b_, 23, 14, pt if i % 2 == 0 else P(mixc(FUR, INK, .1)))
        capsule(c, hip, sh, 54, 45, pt); 
        if mode == 'sit': capsule(c, (24, -120), (22, -66), 26, 18, P(FUR2))
        capsule(c, sh, (lerp(sh[0], hd[0], .6), lerp(sh[1], hd[1], .6)), 40, 36, pt); n = (lerp(sh[0], hd[0], .5), lerp(sh[1], hd[1], .5)); an = math.degrees(math.atan2(hd[1]-sh[1], hd[0]-sh[0]))+90
        with at(c, *n, 1, an if mode in ('sit', 'stand', 'run') else 60): rect(c, -40, -9, 80, 18, 0xFFD94B34, r=8); circ(c, 14, 14, 9, 0xFFF3C648)
        with at(c, *hd, 1, look):
            capsule(c, (-30, -22), (-56, 22), 20, 24, P(EAR)) if mode != 'run' else capsule(c, (-24, -26), (-78, -40), 20, 22, P(EAR)); circ(c, 0, 0, 50, FUR); capsule(c, (26, 14), (64, 18), 27, 20, P(FUR2)); circ(c, 80, 8, 12, INK)
            if mode == 'sleep' or wag > 1.5: c.drawArc(skia.Rect.MakeLTRB(8, -18, 34, 6), 190, 160, False, P(INK, stroke=6))
            else: circ(c, 20, -8, 8, INK); circ(c, 23, -11, 3, WHITE)
            if wag > 1: q = skia.Path(); q.moveTo(44, 30); q.quadTo(58, 66, 74, 30); q.close(); c.drawPath(q, P(0xFFEF7F86))
            capsule(c, (4, -34), (-16, 14), 17, 21, P(mixc(EAR, FUR, .25)))
def hall(c, t, day, op=0):
    """玄関。day 0 朝 〜 1 夜"""
    nite = clamp((day-.72)/.25); warm = clamp(1-abs(day-.68)/.2); wall = mixc(mixc(0xFFFBEFD9, 0xFFF7C78E, warm), 0xFF4A4F74, nite*.85); c.drawColor(wall); sky = mixc(mixc(0xFFBFE3F2, 0xFFF59A5C, warm), 0xFF1B2450, nite)
    window(c, 90, 420, 300, 380, sky); c.save(); c.clipRect(skia.Rect.MakeXYWH(90, 420, 300, 380)); sx = 90+300*clamp(day/.72); circ(c, sx, 800-330*math.sin(math.pi*clamp(day/.8)), 44, 0xFFFFE08A, 1-nite); [circ(c, 120+i*61 % 260, 450+i*97 % 300, 3.5, WHITE, nite) for i in range(12)]; circ(c, 300, 510, 34, 0xFFFFF3C4, nite); c.restore(); frame_(c, 90, 420, 300, 380)
    ground(c, mixc(0xFFD9B98C, 0xFF3A3450, nite*.8))
    x0 = lerp(150, 760, clamp(day/.72)); poly(c, [(x0-60, GT+30), (x0+190, GT+30), (x0+250, GT+330), (x0-90, GT+330)], 0xFFFFF0C0, a=.5*(1-nite)*(1-op*.5))
    door(c, DX, GT, 270, 620, op, 0xFF6E9C8E, mixc(0xFFFFF6DC, 0xFF2A3560, nite)); rect(c, 640, GT-4, 390, 62, 0xFF9AAE8A, r=14); text(c, 'HOME', 835, GT+42, 40, WHITE, .85)
    rect(c, 470, 560, 14, 200, 0xFF8A6A4A); [circ(c, 477, 580+i*70, 11, 0xFF8A6A4A) for i in range(3)]; poly(c, [(478, 646), (478, 760)], 0xFFD94B34, stroke=11, close=False); 
    clock(c, 560, 330, 86, 8+day*12.4/1.0 if day < .999 else 20.4)
def office(c, t, day):
    nite = clamp((day-.72)/.25); c.drawColor(mixc(0xFFE4EBEE, 0xFF5A6480, nite)); [rect(c, 60+i*340, 520, 280, 300, mixc(0xFFBFE3F2, 0xFF27325E, nite), r=8) for i in range(3)]; [rect(c, 80+i*113 % 960, 540+i*71 % 250, 16, 22, 0xFFF6D98A, a=nite) for i in range(18)]; ground(c, mixc(0xFFB9C3C9, 0xFF3C4460, nite)); clock(c, 560, 330, 86, 8+day*12.4)
T = dict(out=1.0, shut=1.4, split=2.9, sigh=4.2, look=5.5, nap=6.7, six=8.0, run=8.5, merge=11.0, open=11.45, jump=11.75, heli=12.6, land=15.0, night=16.4, dawn=17.6, end=18.6)
def day(t): return float(np.interp(t, [0, 1.4, 2.9, 8.0, 11.4, 17.0, 17.7, 20.4], [.0, .02, .10, .80, .97, 1., 1., 1.])) if t < 17.6 else 0.
def home_scene(c, t, zoom=True):
    d = day(t); op = 1-prog(t, T['shut']-.18, .18) if t < T['open']-.1 else back(prog(t, T['open'], .16))*(1-prog(t, 12.3, .25)) if t < T['dawn'] else back(prog(t, T['end']+.3, .2)); hall(c, t, d, max(0, op))
    X = 470; u = t
    if t < T['split']: 
        dg = 'sit'; dog(c, X, FL+30, 1, t, 'sit', wag=2 if t < .9 else .5 if t < 2 else 0, look=-8 if t < 1 else 0 if t < 2.2 else 14)
        x = lin(t, (.35, 690), (.6, 690), (1.1, 830)); 
        if t < 1.25: bag(c, fig(c, man(acc=('tie',)), x, FL if t < .7 else lerp(FL, GT+4, prog(t, .7, .3)), Play((0, ps(-1, torso=40, head=10, a1=(60+4*math.sin(t*14), 60), a2=(-78, -56), l1=(20, 0), l2=(-14, -10))), (.35, lambda q: wk(q*1.6, 1, .8, a2=(-30, -14)), .15, inout)).at(t)))
    elif t < T['six']:
        if t < T['sigh']+.9: m, l = 'sit', 6*math.sin(t*1.5)
        elif t < T['look']+.9: m, l = 'sit', -26
        else: m, l = ('lie', 6) if t < T['nap']+.5 else ('sleep', 0)
        dog(c, X, FL+30, 1, t, m, wag=.25 if m == 'sit' else 0, look=l)
        if T['sigh']+.2 < t < T['sigh']+.9: v = prog(t, T['sigh']+.2, .7); [circ(c, X+150+80*v+i*30, FL-190-20*v, 14+16*v, WHITE, 1-v) for i in range(2)]
        if m == 'sleep': [text(c, 'z', X+200+i*44, FL-150-i*60, 60+i*16, INK) for i in range(3)]
    elif t < T['open']:
        k = back(prog(t, T['six'], .14)); near = prog(t, 9.6, 1.6); dog(c, X, FL+30, 1, t, 'sit' if t < 9.6 else 'stand', wag=.6 if t < 9.6 else 2, look=-10, hop=max(0, math.sin((t-9.6)*13))*40*(t > 9.6)); mark(c, '!', X+90, 1020, t, T['six']+.02, INK, .55, 150)
        if t > 10.0: [c.drawArc(skia.Rect.MakeLTRB(DX-150-40*i, 1000-40*i, DX+150+40*i, 1300+40*i), 150, 60, False, P(INK, .5*(1-((t*2.4+i*.3) % 1)), 9)) for i in range(3)]
    elif t < T['dawn']: reunion(c, t, X)
    else:                                                    # 次の朝
        k = prog(t, T['end']-.4, .5); dog(c, X, FL+30, 1, t, 'sit', wag=2, look=-8); q = prog(t, T['end'], .5); bag(c, fig(c, man(acc=('tie',)), 690, FL, ps(-1, torso=40, head=10, a1=(60+4*math.sin((t-DUR)*14), 60), a2=(-78, -56), l1=(20, 0), l2=(-14, -10)))); [heart(c, X+60+(i % 2)*50, 1090-150*v, .9, HERO, math.sin(math.pi*v)) for i, v in enumerate([((t-T['dawn'])-i*.4)/1.1 for i in range(5)]) if 0 < v < 1]
def bag(c, w): h = w['a2h']; rect(c, h[0]-62, h[1]+4, 124, 88, 0xFF6B4A33, r=14); rect(c, h[0]-26, h[1]-12, 52, 24, 0xFF6B4A33, r=10, stroke=9)
def reunion(c, t, X):
    if t < T['heli']:
        mx = lin(t, (T['open'], 830), (T['jump'], 760)); k = prog(t, T['jump'], .3); w = fig(c, man(acc=('tie',)), mx, lerp(GT+4, FL, prog(t, T['open'], .3)), Play((0, ps(-1, torso=4, a1=(40, 70), a2=(-10, 0))), (T['jump'], ps(-1, torso=-16, head=-10, a1=(84, 110), a2=(70, 96), l1=(24, 4), l2=(-22, -20)), .14, out), (12.2, lambda q: ps(-1, torso=-8+5*math.sin(q*13), head=-10, a1=(70, 118), a2=(58, 104)), .2, inout)).at(t))
        if t < T['jump']+.3: dog(c, lerp(X, 610, k), FL+30, 1, t, 'run', wag=2, hop=430*math.sin(math.pi*.5*k)); 
        else: dog(c, 590, FL-250+18*math.sin(t*13), 1, t, 'stand', wag=2, g=False, k=1.15)
    elif t < T['land']:                                      # しっぽがプロペラになって浮く
        u = t-T['heli']; up_ = math.sin(math.pi*clamp(u/2.4))**.7*560; sw = 60*math.sin(u*4); w = fig(c, man(acc=('tie',)), 700+sw, FL-up_, ps(-1, torso=-4+9*math.sin(u*5), head=-12, a1=(74, 118), a2=(60, 104), l1=(14+16*math.sin(u*9), -8), l2=(-10+16*math.sin(u*9+2), -26)), g=FL); x, y = 540+sw, FL-250-up_+14*math.sin(u*13); dog(c, x, y, 1, t, 'stand', wag=0, g=False, k=1.15); px, py = x-104*1.15, y-150; 
        for i in range(3): a = t*60+i*2.1; c.drawOval(skia.Rect.MakeLTRB(px-110*abs(math.cos(a))-10, py-64, px+110*abs(math.cos(a))+10, py-46), P(FUR, .75))
        [poly(c, [(px-90+i*60, py+30), (px-96+i*60, py+150)], WHITE, a=.7, stroke=8, close=False) for i in range(4)]; mark(c, 'ブーン', 800, 250, t, T['heli']+.25, HERO, 1.4, 130)
    else:
        k = 0; m = Play((0, ps(-1, torso=-6, a1=(74, 118), a2=(60, 104))), (T['land']+.05, ps(-1, torso=8, head=22, a1=(50, 84), a2=(40, 70), l1=(125, 47), l2=(96, 86)), .25, inout), (T['night'], lambda q: ps(-1, torso=8+1.5*math.sin(q*2.4), head=24, a1=(50+5*math.sin(q*3), 80), a2=(40, 70), l1=(96, 88), l2=(90, 92)), .3, inout)).at(t); fig(c, man(acc=('tie',)), 720, FL, m); q = prog(t, T['land'], .25)
        if t < T['night']: dog(c, 500, FL+34, 1, t, 'sit', wag=2, look=-16); 
        else: dog(c, 520, FL+34, 1, t, 'sleep', wag=0); [text(c, 'z', 470-i*44, FL-160-i*60, 60+i*16, WHITE) for i in range(3)]
    if t > T['jump']+.25:
        for i in range(16):
            v = (t-T['jump']-.25-i*.33)/1.2
            if 0 < v < 1: heart(c, 600+(i % 4-1.5)*130, 900-240*v-(200 if T['heli'] < t < T['land'] else 0), 1.1+.4*(i % 2), HERO if i % 2 else PINK2, math.sin(math.pi*v), 10*math.sin(i*3+v*4))
def boss_scene(c, t):
    d = day(t)
    if t < T['run']:
        office(c, t, d)
        with at(c, 330, FL, 1.5): s2.chair(c, 100, 0); s2.desk(c, 330, 0)
        ty = math.sin(t*40); p = Play((0, lambda q: ps(1, torso=16, head=8, a1=(50+5*ty, 96), a2=(46-5*ty, 90), l1=(88, 2), l2=(80, -6))), (T['sigh'], ps(1, torso=8, head=16, a1=(40, 80), a2=(36, 70), l1=(88, 2), l2=(80, -6)), .3, inout), (T['look'], ps(1, torso=0, head=-24, a1=(44, 90), a2=(40, 84), l1=(88, 2), l2=(80, -6)), .2, inout), (T['nap']-.1, ps(1, torso=26, head=26, a1=(60, 130), a2=(50, 120), l1=(88, 2), l2=(80, -6)), .3, inout), (T['six'], ps(1, torso=-8, head=-10, a1=(140, 168), a2=(-130, -160), l1=(20, 2), l2=(-16, -10)), .12, back)).at(t); w = fig(c, man(acc=('tie',), scale=1.5), 470, FL, p)
        if T['sigh']+.2 < t < T['sigh']+.9: v = prog(t, T['sigh']+.2, .7); [circ(c, w['head'][0]+70+80*v+i*30, w['head'][1]+30-20*v, 14+16*v, WHITE, 1-v) for i in range(2)]
        k = back(prog(t, 3.2, .18))*(1-prog(t, 4.0, .12)) if t < 5 else back(prog(t, T['look']+.35, .18))*(1-prog(t, T['nap']-.2, .12))
        if k > .02:                                          # 犬のことを考えている
            [circ(c, w['head'][0]-30-i*34, w['head'][1]-90-i*44, 12+i*7, WHITE) for i in range(2)]
            with at(c, 290, 820, k): c.drawOval(skia.Rect.MakeLTRB(-190, -140, 190, 140), P(WHITE)); dog(c, -20, 96, 1, t, 'sit', .8, 2, g=False)
        mark(c, '!', w['head'][0]+90, w['head'][1]-60, t, T['six']+.02, INK, .45, 150)
    else:
        u = t-T['run']; grad(c, 0, GT, 0xFF2A3566, 0xFFE58A6B); [rect(c, (i*260-u*1500) % 1820-300, 1130-i*67 % 260, 210, 700, 0xFF3F4877) for i in range(7)]; [rect(c, (i*130-u*1500) % 1820-300, 1180+i*53 % 190, 26, 34, 0xFFF6D98A) for i in range(14)]; ground(c, 0xFF4A4F6E); [rect(c, (i*300-u*2900) % 2100-300, FL+110, 150, 22, WHITE, r=5, a=.5) for i in range(7)]; w = fig(c, man(acc=('tie',), scale=1.55), 540+30*math.sin(u*2), FL, rn(u*2.9, 1)); sweat(c, *w['head'], t, 2); [rect(c, (i*331-u*3600) % 1500-200, 720+i*97 % 660, 260, 9, WHITE, r=4, a=.45) for i in range(9)]; [heart(c, (i*400-u*1300) % 1400-100, 640+i*70, .8, HERO, .8) for i in range(3)]
def paint(c, t):
    k = inout(prog(t, T['split']-.1, .35))*(1-inout(prog(t, T['merge'], .35)))
    if k <= 0: 
        with cam(c, 540, 1000, 1.06): home_scene(c, t)
    else:
        cut = 960*k; c.save(); c.clipRect(skia.Rect.MakeLTRB(0, 0, W, cut)); c.translate(0, -(960-cut)); 
        with cam(c, 540, 1500-960*.0+90, .95): boss_scene(c, t)
        c.restore(); c.save(); c.clipRect(skia.Rect.MakeLTRB(0, cut, W, H)); 
        with cam(c, 540, lerp(1000, 1000, k)-lerp(0, 330, k)*0+lerp(0, -10, k), 1.06): 
            c.translate(0, lerp(0, 160, k)); home_scene(c, t)
        c.restore(); rect(c, 0, cut-9, W, 18, WHITE)
    if T['dawn']-.35 < t < T['dawn']+.35: c.drawColor((int(255*(1-abs(t-T['dawn'])/.35)) << 24) | 0xFFF6E2)
    lab(c, '次の日', 540, 330, t, T['dawn']+.15, .9, 90)
import scenes2 as s2
if __name__ == '__main__': run(paint, DUR, sys.argv[1:])
