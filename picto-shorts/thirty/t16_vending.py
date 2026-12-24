"""16. 自動販売機: 下に転がった 10 円玉"""
from kit import *
DUR = 19.2; man = P_(HERO, scale=1.5); VX, VW, VH = 760, 440, 900
T = dict(drop=.7, roll=.95, lie=1.7, reach=2.2, p1=3.0, p2=4.1, p3=5.1, p4=6.0, p5=6.9, stare=7.9, hand=8.8, freeze=9.4, give=10.0, bow=11.0, coin=11.9, press=12.6, can=13.1, slide=14.1, thumb=15.0, nice=15.6, walk=16.7, wave=17.2)
FUR_ = 0xFF7B6BC4
def vend(c, x, t, glow_=0):
    y0 = GT+16-VH; shadow(c, x-VW/2-10, x+VW/2+10, GT+20, 1.4); sh = 5*math.sin(t*60) if on(t, T['press']+.1, T['can']+.1) else 0
    with at(c, x+sh, 0): 
        rect(c, -VW/2, y0, VW, VH-36, 0xFFD8443C, r=16); [rect(c, d*(VW/2-50)-24, GT-26, 48, 44, INK) for d in (-1, 1)]; rect(c, -VW/2+24, y0+30, VW-48, 400, 0xFFFFF9EC, r=10)
        for r in range(3):
            rect(c, -VW/2+30, y0+148+r*128, VW-60, 12, 0xFFC3CCD4)
            for i in range(5): cx = -VW/2+70+i*74; rect(c, cx-22, y0+62+r*128, 44, 86, CONF[(i+r*2) % 5], r=9); rect(c, cx-22, y0+88+r*128, 44, 22, WHITE, a=.65); on_ = on(t, T['coin']+.4, T['can']); rect(c, cx-16, y0+168+r*128-6, 32, 10, 0xFF5FE09A if on_ else 0xFF8E9AA6, r=4)
        rect(c, VW/2-110, y0+470, 76, 120, 0xFFB5352E, r=8); rect(c, VW/2-80, y0+490, 16, 44, INK, r=4); circ(c, VW/2-72, y0+560, 12, GOLD); rect(c, -VW/2+40, y0+640, VW-80, 120, INK, r=12); rect(c, -VW/2+54, y0+654, VW-108, 92, 0xFF3A3F48, r=8); rect(c, -VW/2+40, y0+470, 230, 130, 0xFFFFD75A, r=10); heart(c, -VW/2+155, y0+540, 1.7, 0xFFD8443C)
    rect(c, x-VW/2+52, GT-22, VW-104, 40, 0xFF15161C)
def fhand(c, x, y, t, mode='open', s=1., rot=0):
    """下から出てくる毛むくじゃらの手。左へ伸びる"""
    with at(c, x, y, s, rot):
        pt = P(FUR_); capsule(c, (330, 6), (40, 0), 48, 42, pt); [poly(c, [(60+i*42, -36), (78+i*42, -58), (92+i*42, -36)], FUR_) for i in range(6)]; circ(c, 0, 0, 58, FUR_)
        if mode == 'open': [capsule(c, (-20, -32+i*24), (-82-6*(i in (1, 2)), -42+i*30), 20, 16, pt) for i in range(4)]; capsule(c, (10, -40), (-14, -84), 20, 16, pt)
        elif mode == 'thumb': [capsule(c, (-30, -30+i*22), (-62, -30+i*22), 19, 17, pt) for i in range(4)]; capsule(c, (0, -40), (-8, -122), 23, 19, pt)
        elif mode == 'wave': [capsule(c, (-20+i*16, -40), (-52+i*32, -110), 19, 16, pt) for i in range(4)]; capsule(c, (-40, -4), (-86, -28), 20, 16, pt)
        else: [capsule(c, (-20, -26+i*18), (-70, -22+i*14), 20, 16, pt) for i in range(4)]
        circ(c, 0, 4, 30, mixc(FUR_, WHITE, .35))
def thing(c, k, x, y, rot=0, s=1.):
    with at(c, x, y, s, rot):
        if k == 0: capsule(c, (-20, -20), (24, -18), 24, 20, P(0xFF8E7AA8)); [circ(c, -24+i*16, -24+8*math.sin(i*2.), 22, 0xFFB4AEB9) for i in range(4)]; [circ(c, d*8, -28, 4, INK) for d in (-1, 1)]
        elif k == 1: rect(c, -46, -52, 60, 48, 0xFF6B4A33, r=10); capsule(c, (-20, -24), (54, -18), 24, 20, P(0xFF6B4A33)); rect(c, -48, -8, 126, 12, INK, r=5); [poly(c, [(8+i*14, -46), (18+i*14, -36)], WHITE, stroke=5, close=False) for i in range(3)]
        elif k == 2: umbrella(c, 0, -30, 78, .95, 1)
        elif k == 3: circ(c, 0, -62, 62, 0xFF2F4FA0); [circ(c, dx, dy, 9, INK) for dx, dy in ((14, -90), (34, -78), (18, -66))]; c.drawArc(skia.Rect.MakeLTRB(-46, -108, 10, -52), 180, 80, False, P(WHITE, .6, 9))
        elif k == 4:
            [(circ(c, d*94, -66, 62, INK, 1, 12), circ(c, d*94, -66, 8, INK), [poly(c, [(d*94, -66), (d*94+56*math.cos(a), -66+56*math.sin(a))], 0xFF8E9AA6, stroke=3, close=False) for a in np.linspace(0, 6.28, 9)]) for d in (-1, 1)]; poly(c, [(-94, -66), (-40, -150), (56, -150), (0, -66), (-94, -66)], 0xFF3F9A7A, stroke=13, close=False); poly(c, [(0, -66), (-48, -176)], 0xFF3F9A7A, stroke=12, close=False); poly(c, [(94, -66), (50, -190), (84, -204)], 0xFF3F9A7A, stroke=12, close=False); rect(c, -78, -190, 58, 18, INK, r=9)
PILE = [(250, FL+210, 0), (150, FL+150, -8), (330, FL+300, 0), (90, FL+290, 0), (190, FL+60, 0)]
def can_(c, x, y, rot=0, s=1.):
    with at(c, x, y, s, rot): rect(c, -26, -96, 52, 96, 0xFF5FA8D3, r=9); rect(c, -26, -68, 52, 34, WHITE, a=.8); rect(c, -20, -102, 40, 10, 0xFFC3CCD4, r=4)
def paint(c, t):
    v = camk(t, (0, (540, 1010, 1.06)), (T['reach']-.2, (520, 1220, 1.4), .5), (T['p4'], (460, 1160, 1.2), .4), (T['p5']-.1, (440, 1080, 1.04), .3), (T['stare'], (560, 1260, 1.6), .5), (T['bow'], (540, 1060, 1.12), .5), (T['slide']-.1, (560, 1180, 1.35), .4), (T['walk'], (540, 1010, 1.06), .5))
    with view(c, v, shake(t, (T['p4']+.35, 16), (T['p5']+.4, 16), (T['can'], 8))):
        grad(c, -400, GT, 0xFFF7B98A, 0xFFFDE7C8, -600, 1700); city(c, t, 0, 0xFFE3B79E, .5, n=9, seed=8); rect(c, -600, GT-300, 2300, 300, 0xFFC9A98E); [rect(c, -600+i*170+(j % 2)*85, GT-296+j*60, 160, 52, 0xFFD6B89E, r=4) for i in range(14) for j in range(5)]; ground(c, 0xFFB9B0AA); [rect(c, -500+i*330, FL+330, 190, 16, WHITE, r=5, a=.5) for i in range(8)]
        glow(c, VX, 800, 520, 0xFFFFF3C4, .45); vend(c, VX, t)
        # 主人公
        x = seg(t, (0, 400), (T['lie']-.3, 400), (T['lie'], 470), (T['bow']-.5, 470), (T['bow'], 420), (T['coin']-.2, 420), (T['coin'], 560), (T['can']+.2, 560), (T['can']+.6, 470), (T['walk'], 440), (DUR, 400)); lie = T['lie'] < t < T['bow']-.35; p = A_(t, *ACT); y = FL+30
        # 転がるコイン
        if t < T['roll']+.75:
            hx, hy = 520, FL-330
            if t < T['drop']: xx = 999
            elif t < T['roll']: q = prog(t, T['drop'], T['roll']-T['drop']); coin(c, 520+30*q, lerp(hy, FL+10, q*q), 1, 200*q)
            else: q = prog(t, T['roll'], .7); xx = lerp(550, 700, q); 
            if t >= T['roll'] and xx < 640: coin(c, xx, FL-2-30*abs(math.sin(q*9))*(1-q), 1, 700*q)
        # 引っぱり出したもの
        PT = [T['p1'], T['p2'], T['p3'], T['p4'], T['p5']]
        for i in range(5):
            if t > PT[i]:
                q = prog(t, PT[i]+.05, .36); a, b, r = PILE[i]; thing(c, i, lerp(600, a, q), lerp(FL+20, b, q)-(330 if i > 1 else 200)*math.sin(math.pi*q), r+(-360*(1-q) if i != 4 else -60*(1-q)), 1.); puff(c, a, b, t, PT[i]+.42, .9+.2*i) if t < PT[i]+1 else None
        w = fig(c, man, x, y, p)
        if t < T['drop']: h = w['a1h']; coin(c, h[0]+10, h[1]-6, 1, 0)
        mark(c, '!', w['head'][0]+80, w['head'][1]-60, t, T['drop']+.05, INK, .6, 140)
        if lie and t < T['stare']: [sweat(c, *w['head'], t, 1)]
        for i in range(5):
            if on(t, PT[i]-.02, PT[i]+.5): mark(c, ('?', '?', '!?', '!!', '!!!')[i], w['head'][0]-20, w['head'][1]-110, t, PT[i], INK, .5, 110)
        # 下からの手
        if T['hand'] <= t < T['bow']-.1:
            k = out(prog(t, T['hand'], .5))-prog(t, T['bow']-.4, .3); hx = lerp(860, 676, k); c.save(); c.clipRect(skia.Rect.MakeLTRB(-600, -600, 1700, 3000)); fhand(c, hx, GT+30, t, 'open' if t < T['give']+.35 else 'fist', .92, 3*math.sin(t*5)); c.restore(); (coin(c, hx-46, GT-8+20, 1.05, 0) if t < T['give']+.35 else None)
            if t < T['freeze']+.1: [spark4(c, hx-46+dx, GT-10+dy, 22*abs(math.sin(t*9+dx)), GOLD) for dx, dy in ((-50, -40), (40, -50), (-10, -70))]
        if T['slide']-.2 <= t < T['wave']+3:                     # お礼の缶
            if t < T['thumb']+.0:
                k = out(prog(t, T['slide']+.2, .3)); hx = lerp(900, 690, k)
                if t > T['slide']+.2: hx += 230*prog(t, T['slide']+.62, .25); fhand(c, hx, GT+30, t, 'fist', .92)
                q = prog(t, T['slide']-.0, .3); cx = lerp(560, 640, q)+230*prog(t, T['slide']+.62, .25); can_(c, cx, FL+4, -6, .95) if cx < 800 else None
            elif t < T['walk']+.1: k = back(prog(t, T['thumb'], .2))*(1-prog(t, T['walk']-.1, .2)); fhand(c, lerp(880, 670, k), GT+34, t, 'thumb', .92, 4*math.sin(t*8)); star(c, 610, GT-150, 40*pulse(t, T['thumb']+.1, T['thumb']+.8), GOLD)
            else: k = back(prog(t, T['wave'], .25))*(1-prog(t, DUR-.45, .25)); fhand(c, lerp(880, 680, k), GT+40, t, 'wave', .92, 14*math.sin(t*10))
        rect(c, VX-VW/2+2, GT-60, VW-4, 34, 0xFFD8443C)           # 手の上にかぶる本体のふち
        if on(t, T['give']+.35, T['coin']+.05): h = w['a1h']; coin(c, h[0]+6, h[1]-6, .95)
        if on(t, T['can'], T['can']+.6): can_(c, VX-60, GT-VH+16+740, 90, .9); impact(c, VX, GT-VH+16+700, t, T['can'], 90, INK, .3, 10)
        if on(t, T['can']+.6, T['slide']): h = w['a1h']; can_(c, h[0]+10, h[1]+40, 0, .95); [spark4(c, h[0]+dx, h[1]+dy, 24*abs(math.sin(t*8+dx)), GOLD) for dx, dy in ((-60, -60), (70, -50))]
        if t > T['nice']-.1: hearts(c, 560, 1080, t, T['nice']-.1, T['walk'], .25, 90)
    shut(c, t, DUR, .6, 640, 1300); shut(c, t, 0, .6, 540, 900)
LIE = dict(torso=84, head=-60, l1=(-70, -86), l2=(-76, -92))
def LR(a, b=20): return ps(1, a1=(a, a+4), a2=(b, b+66), **LIE)
_pull = lambda a: [(a-.32, lambda q: ps(1, a1=(92+5*math.sin(q*26), 94), a2=(20, 86), **LIE), .1, inout), (a, ps(1, torso=62, head=-44, a1=(40, -20), a2=(20, 80), l1=(-60, -88), l2=(-66, -94)), .1, back), (a+.42, lambda q: ps(1, a1=(92+7*math.sin(q*12), 92), a2=(20, 86), **LIE), .16, inout)]
ACT = [(0, lambda q: ps(1, torso=0, head=8, a1=(56, 110+3*math.sin(q*6)))), (T['drop'], ps(1, torso=10, head=14, a1=(70, 60), a2=(-40, -10)), .1, back), (T['roll']+.2, ps(1, torso=26, head=10, a1=(90, 80), a2=(-50, -20), l1=(30, 0), l2=(-20, -40)), .15, inout), (T['lie'], LR(92), .25, inout), (T['reach'], lambda q: ps(1, a1=(92+7*math.sin(q*12), 92), a2=(20, 86), **LIE), .16, inout), *_pull(T['p1']), *_pull(T['p2']), *_pull(T['p3']), *_pull(T['p4']), *_pull(T['p5']), (T['stare'], ps(1, torso=80, head=-30, a1=(80, 96), a2=(20, 86), l1=(-70, -86), l2=(-76, -92)), .2, inout), (T['freeze'], ps(1, torso=60, head=-46, a1=(30, 100), a2=(20, 80), l1=(-60, -88), l2=(-66, -94)), .1, back), (T['give'], ps(1, torso=78, head=-40, a1=(90, 88), a2=(20, 86), l1=(-70, -86), l2=(-76, -92)), .25, inout), (T['give']+.5, ps(1, torso=62, head=-40, a1=(70, 110), a2=(20, 80), l1=(-60, -88), l2=(-66, -94)), .2, inout),
    (T['bow']-.35, ps(1, torso=0, a1=(40, 100)), .3, inout), (T['bow']+.1, ps(1, torso=52, head=14, a1=(20, 60), a2=(-4, 0)), .18, inout), (T['bow']+.55, ps(1, torso=0, a1=(40, 100)), .18, inout), (T['coin']-.15, lambda q: wk(q*2, 1, .7, a1=(60, 100)), .1, inout), (T['coin']+.02, ps(1, torso=2, a1=(76, 80)), .15, inout), (T['press']-.1, ps(1, torso=-2, a1=(110, 116)), .15, inout), (T['press']+.08, ps(1, torso=6, a1=(100, 104)), .06, out), (T['can']+.1, ps(1, torso=46, head=-10, a1=(60, 40), l1=(40, -20), l2=(-6, -40)), .18, inout), (T['can']+.55, ps(1, torso=-4, a1=(70, 120)), .16, back), (T['slide']-.3, ps(1, torso=30, head=10, a1=(60, 50), l1=(88, 2), l2=(4, -86)), .22, inout), (T['slide'], ps(1, torso=36, head=6, a1=(84, 80), l1=(88, 2), l2=(4, -86)), .1, out), (T['thumb']+.3, ps(1, torso=10, head=0, a1=(90, 150), l1=(88, 2), l2=(4, -86)), .16, back), (T['walk']-.1, ps(1, torso=0, head=0, a1=(130, 160)), .25, inout), (T['walk']+.4, lambda q: ps(1, torso=0, head=8, a1=(130, 160+16*math.sin(q*14))), .15, inout), (DUR-.45, lambda q: ps(1, torso=0, head=8, a1=(56, 110)), .3, inout)]
def sound(m):
    m.M('noranekonokuchibue', 0, T['drop'], 0, .9, .1, .05); m.M('nukiashisashiashi', T['reach'], T['stare'], 9, .95, .1, .15); m.M('sanjinooyatsu', T['bow'], DUR, 2, .95, .1, .4)
    m.E(T['drop'], 'fall_coin1', .6); m.E(T['roll'], 'coin_roll', .5, .8, fo=.2); m.E(T['drop']+.05, 'by_chance', .24); m.E(T['lie'], 'put_large_bag', .3)
    for i, k in enumerate(('p1', 'p2', 'p3', 'p4', 'p5')): m.E(T[k]-.3, 'limp', .24, .26); m.E(T[k], 'poyo', .4, pitch=1.3-.13*i); m.E(T[k]+.42, ('sp_paper', 'put_large_bag', 'cl_umbrella', 'put_heavy_box', 'put_heavy_box')[i], (.3, .4, .5, .8, .7)[i], .6)
    m.E(T['p5']+.45, 'bicycle_bell1', .4); m.E(T['stare'], 'heartbeats', .4, 1.0, 0); m.E(T['hand'], 'foreboding1', .3, 1., fo=.4); m.E(T['freeze'], 'surprise', .5, .6); m.E(T['give']+.35, 'sp_glock', .4); m.E(T['coin']+.1, 'coin_into_VM', .6, .5); m.E(T['press']+.08, 'click', .5); m.E(T['can']-.25, 'can_from_VM', .7, .8); m.E(T['can']+.55, 'sp_glock', .36)
    m.E(T['slide'], 'swish1_1', .3, .3); m.E(T['slide']+.3, 'poyo', .3, pitch=.8); m.E(T['slide']+.75, 'open_soda_can_pour', .3, .5) ; m.E(T['thumb'], 'poyo', .4, pitch=1.2); m.E(T['thumb']+.1, 'sp_celesta', .4); m.E(T['wave'], 'poyo', .24)
if __name__ == '__main__': main(paint, sound, DUR)
