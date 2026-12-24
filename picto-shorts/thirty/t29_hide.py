"""29. かくれんぼ: かくれるのが上手すぎる人"""
from kit import *
DUR = 20.0; dad = P_(DAD, scale=1.45); k1, k2 = P_(KID, 'm', 6, scale=1.55), P_(GIRL, 'd', 5, scale=1.55); gran = P_(0xFFB0568F, 'f', 80, scale=1.36, old=.55)
T = dict(count=0, hide=.4, k1=1.1, k2=1.3, dogh=1.7, granh=2.2, turn=3.6, near=4.3, fool=5.0, f1=6.0, f2=7.4, f3=8.6, g=9.7, sit=10.3, giveup=11.3, night=12.2, dinner=12.9, click=14.4, freeze=15.0, scare=15.4, proud=16.6, laugh=17.0, again=18.4)
CX_, LX = 880, 330                            # カーテン、床の電気スタンド (おばあさん)
def nite(t): return inout(prog(t, T['night']-.1, .5))*(1-inout(prog(t, T['again']-.1, .5)))
def curtain(c, t, n, bulge, op=0):
    col = mixc(0xFFE58A6B, 0xFF6A4A66, n*.75); rect(c, 700, 420, 370, 16, WOOD2, r=8); [circ(c, x, 428, 14, GOLD) for x in (700, 1070)]
    for side in (-1, 1):
        x0 = 712 if side < 0 else 888+(150*op); w = 176-150*op*(side > 0)
        for i in range(5): xx = x0+i*w/5; b = bulge*22*math.sin(math.pi*(i+.5)/5)*(side > 0); q = skia.Path(); q.moveTo(xx, 432); q.lineTo(xx+w/5+2, 432); q.quadTo(xx+w/5+b, 1100, xx+w/5+2+4*math.sin(t*2+i), FL-22); q.lineTo(xx-2+4*math.sin(t*2+i-1), FL-22); q.quadTo(xx+b, 1100, xx, 432); q.close(); c.drawPath(q, P(mixc(col, INK, .09*(i % 2))))
def shade_lamp(c, x, y, s, on_, rot=0):
    """スタンドのかさ"""
    if on_: glow(c, x, y+40, 520, 0xFFFFE08A, .6*on_)
    with at(c, x, y, s, rot): poly(c, [(-52, -96), (52, -96), (100, 44), (-100, 44)], mixc(0xFFE9D9B8, 0xFFFFE39A, on_)); poly(c, [(-100, 44), (100, 44)], 0xFFC9B08A, stroke=8, close=False); poly(c, [(60, 44), (60, 96)], 0xFFB98A5E, stroke=5, close=False); circ(c, 60, 102, 9, GOLD)
def lampgran(c, t, x, k, lit=0, eyes=None, look=(0, 0)):
    """電気スタンドになりきったおばあさん"""
    w = front(c, x, FL+20, mixc(gran.col, 0xFFB9B4AC, .1), .92, 'f', a1=(5, 2), a2=(5, 2), eye=None, old=1, legs=(1, 1)); hx, hy = w['head']; shade_lamp(c, hx, hy-14-240*(1-k), .92, lit)
    if eyes: eyes2(c, hx, hy+16, 46, look, eyes) if k > .95 and False else None
    return w
def table_(c, n): tbl(c, 650, FL+30, 420, 270, mixc(WOOD, 0xFF4A3A4C, n*.5)); q = mixc(WHITE, 0xFF8A90B0, n*.5); rect(c, 430, FL-246, 440, 60, q, r=8); [poly(c, [(430+i*55, FL-188), (485+i*55, FL-188), (457+i*55, FL-160)], q) for i in range(8)]
def paint(c, t):
    n = nite(t); lit = 1 if on(t, T['click']+.05, T['again']) else 0; nn = n*(1-.75*lit); v = camk(t, (0, (540, 1040, 1.08)), (T['turn']+.1, (560, 1040, 1.02), .4), (T['near'], (700, 1100, 1.24), .4), (T['f1']+.6, (600, 1060, 1.06), .4), (T['g'], (420, 1040, 1.2), .4), (T['night'], (540, 1040, 1.04), .4), (T['click']-.3, (430, 1010, 1.24), .4), (T['scare'], (540, 1010, 1.0), .1), (T['again'], (540, 1040, 1.08), .4))
    with view(c, v, shake(t, (T['scare'], 22), (T['fool']+.0, 0))):
        room(c, mixc(0xFFF6EBDD, 0xFF39426E, nn), mixc(0xFFFFF9F0, 0xFF505A8A, nn), mixc(0xFFD3B088, 0xFF463F5A, nn)); wind(c, 760, 500, 250, 330, n, t); pic(c, 540, 560, 150, 190, mixc(0xFFE4F0E6, 0xFF4A5580, nn)); circ(c, 540, 560, 40, mixc(0xFF8CC56A, 0xFF4A6A68, nn)); rug(c, 560, FL+90, 420, mixc(0xFF9DBFA8, 0xFF48587A, nn))
        kids = lambda a: t > a; found1, found2, found3 = t > T['f1'], t > T['f2'], t > T['f3']; loop_ = t > T['again']+.35
        # カーテンのうしろの子 (足が見えている)
        if on(t, T['k1'], T['f1']+.1):
            c.save(); c.clipRect(skia.Rect.MakeLTRB(-500, FL-60, 2000, 3000)); front(c, 968, FL+8, KID, .74, 'm', eye=None, legs=(4, 4), sh=False); c.restore()
        curtain(c, t, nn, 1 if on(t, T['k1'], T['f1']) else 0, inout(prog(t, T['f1'], .2)) if t < T['night'] else 0)
        # おばあさんは、はじめソファのわきに。電気スタンドのかさをかぶる
        rl = t < T['granh']+.3 or loop_
        if rl: 
            gx = seg(t, (0, 470), (T['hide'], 470), (T['granh']-.2, LX+60), (T['granh']+.3, LX)) if t < 9 else 470; ph = on(t, T['hide']+.2, T['granh']-.2); 
            if t < 9: rect(c, LX-7, FL-430, 14, 420, 0xFF8A6A4A) if t < T['granh']-.05 else None; c.drawOval(skia.Rect.MakeLTRB(LX-56, FL-22, LX+56, FL+6), P(0xFF8A6A4A)) if t < T['granh']-.05 else None; shade_lamp(c, LX, FL-480, .92, 0) if t < T['granh']-.05 else None
            else: rect(c, LX-7, FL-430, 14, 420, 0xFF8A6A4A); c.drawOval(skia.Rect.MakeLTRB(LX-56, FL-22, LX+56, FL+6), P(0xFF8A6A4A)); shade_lamp(c, LX, FL-480, .92, 0)
            wg = fig(c, gran, gx, FL+34, A_(t, (0, ps(1, torso=0, a1=(10, 14))), (T['hide']+.2, lambda q: wk(-q*2, -1, .9), .1, inout), (T['granh']-.2, ps(-1, torso=-4, a1=(150, 172), a2=(140, 165)), .15, back)) if t < 9 else ps(1, torso=0, a1=(10, 14)))
            if t > T['granh']-.05 and t < 9: q = prog(t, T['granh']-.05, .3); shade_lamp(c, wg['head'][0], lerp(FL-560, wg['head'][1]-10, q), .92, 0)
        else:
            jump_ = t > T['proud']; ey = None; w = front(c, LX, FL+20, mixc(gran.col, 0xFFB9B4AC, .1), .92, 'f', a1=(5, 2) if not jump_ else (-1, 1) if False else (60, -60), a2=(5, 2) if not jump_ else (150, 168), eye=None, old=1, legs=(1, 1) if not jump_ else (8, 8)) if jump_ else front(c, LX, FL+20, mixc(gran.col, 0xFFB9B4AC, .1), .92, 'f', a1=(4, 2), a2=(4, 2), eye=None, old=1, legs=(1, 1)); hx, hy = w['head']; lift = 120*back(prog(t, T['proud'], .2)) if jump_ else 0; tilt = 3*math.sin(t*40)*on(t, T['sit']+.1, T['giveup']); shade_lamp(c, hx, hy-34-lift, .92, lit, tilt)
            if on(t, T['near']-.5, T['near']) or on(t, T['g']+.3, T['giveup']) or on(t, T['freeze']-.35, T['proud']) or jump_: eyes2(c, hx, hy+16-(8 if not jump_ else 10), 44, (math.sin(t*3), 0) if t < T['freeze'] else (0, 0), 'happy' if jump_ else 'open' if t < 12 else 'wide')
            if on(t, T['sit']+.1, T['giveup']): sweat(c, hx, hy-60, t, 2)
        # ふとんの山の犬 (しっぽが出ている)
        if t > T['dogh'] and t < T['f3']:
            bx = 130; q = back(prog(t, T['dogh'], .2)); wg_ = 34*math.sin(t*16); capsule(c, (bx+118, FL+90), (bx+180+10*math.cos(t*16), FL+40-wg_), 17, 11, P(0xFFD9964F)); pt = P(mixc(0xFF7FA9D0, 0xFF3F4F78, nn)); q_ = skia.Path(); q_.moveTo(bx-150, FL+126); q_.cubicTo(bx-140, FL-60*q, bx+130, FL-60*q, bx+140, FL+126); q_.close(); shadow(c, bx-150, bx+150, FL+128); c.drawPath(q_, pt); [circ(c, bx-70+i*66, FL+66-14*(i % 2), 11, WHITE, .8) for i in range(3)]
        # テーブルの下の子 (おしりが見えている)
        under = on(t, T['k2'], T['f2']); 
        if under: fig(c, k2, 640, FL+30, ps(1, torso=78, head=-10, a1=(100, 100), a2=(80, 80), l1=(-10, -86), l2=(-2, -88)), g=False)
        if t < T['night']-.05 or t > T['again']+.1: table_(c, nn)
        if under: 
            if on(t, T['near'], T['near']+99): [ha(c, 640, FL-50, t, T['near']+.1, .8, GIRL, 1)] 
        # 子どもたちが走って隠れる
        def kid_run(who, x0, x1, a, b, y): 
            x = seg(t, (T['hide'], x0), (a, x1)); f = 1 if x1 > x0 else -1
            if t < a: fig(c, who, x if t > T['hide'] else x0, y, rn(rx(x, who)*f, f) if t > T['hide'] else ps(f, torso=0, a1=(130, 150)))
        if t < T['k1']: kid_run(k1, 620, 960, T['k1'], 0, FL+50)
        if t < T['k2']: kid_run(k2, 730, 640, T['k2'], 0, FL+70)
        if t < T['dogh']: x = seg(t, (T['hide'], 860), (T['dogh'], 150)); dog(c, x, FL+130, -1 if t > T['hide'] else 1, t, 'run' if t > T['hide'] else 'sit', .95, 2)
        if loop_: fig(c, k1, 620, FL+50, ps(1, torso=0, a1=(130, 150))); fig(c, k2, 730, FL+70, ps(-1, torso=0, a1=(130, 150))); dog(c, 860, FL+130, 1, t, 'sit', .95, 2)
        # お父さん
        if t < T['night'] or loop_ or True:
            if t < T['turn'] or loop_: dx, dp = 235, ps(-1, torso=12, head=10, m1=(34, 6), m2=(26, 14))
            else: dx = seg(t, (T['turn'], 235), (T['near']-.3, 235), (T['near']+.2, 760), (T['f1']-.3, 760), (T['f1'], 800), (T['f2']-.5, 800), (T['f2']-.1, 700), (T['f3']-.5, 700), (T['f3']-.1, 330), (T['g']-.2, 330), (T['g'], 470), (T['giveup']+.2, 470), (T['night'], 620)) if t < T['night'] else 700
            if on(t, T['turn'], T['night']): dp = A_(t, *DACT)
            if t < T['night'] or loop_:
                w = fig(c, dad, dx, FL+60, dp, front=None)
                if t < T['turn'] and int(t/.6) < 6: k = t % .6; m = int(t/.6)+1; (circ(c, w['head'][0], w['head'][1]-150, 62*back(min(1, k/.12)), INK, .85*(1-prog(k, .46, .14))), text(c, str(m), w['head'][0], w['head'][1]-120, 90*max(.05, back(min(1, k/.12))), WHITE, 1-prog(k, .46, .14)))
                if on(t, T['near']+.2, T['f1']-.3): mark(c, '?', w['head'][0]-100, w['head'][1]-60, t, T['fool'], INK, .8, 140)
                for a in (T['f1'], T['f2'], T['f3']): mark(c, '!', w['head'][0]-70, w['head'][1]-80, t, a, INK, .5, 140)
                if on(t, T['g'], T['giveup']): mark(c, '?', w['head'][0]+90, w['head'][1]-60, t, T['g']+.1, INK, .6, 140); mark(c, '…', w['head'][0]+20, w['head'][1]-100, t, T['sit'], INK, .8, 140)
        # 見つかった子たち
        hap = lambda f, i: ps(f, torso=-6, a1=(150, 172), a2=(-150, -172)) if (t*1.5+i) % 1.3 < .8 else ps(f, torso=0, a1=(20, 40))
        if on(t, T['f1'], T['night']): fig(c, k1, lerp(960, 900, prog(t, T['f1']+.1, .3)), FL+80-hop(t, T['f1']+.05, .3, 80), hap(-1, 0), g=FL+80); star(c, 900, FL-330, 40*pulse(t, T['f1']+.05, T['f1']+.6), GOLD)
        if on(t, T['f2'], T['night']): fig(c, k2, lerp(640, 760, prog(t, T['f2'], .3)), FL+130-hop(t, T['f2'], .3, 80), hap(-1, .5), g=FL+130); star(c, 760, FL-260, 40*pulse(t, T['f2']+.05, T['f2']+.6), GOLD)
        if on(t, T['f3'], T['night']): dog(c, lerp(130, 200, prog(t, T['f3'], .2)), FL+130, 1, t, 'sit', .95, 2); (poly(c, [(20, FL+110), (250, FL+130), (200, FL+190), (60, FL+180)], 0xFF7FA9D0) if True else None); puff(c, 130, FL+120, t, T['f3'], 1.2, 0xFFCFE0F0)
        # 夕食。スタンドは立ったまま
        if t >= T['night']-.05 and t < T['again']+.1:
            sc = t > T['scare']; jj = lambda i: hop(t, T['scare']+i*.03, .3, 120); lau = t > T['laugh']; tb = 720
            for i, (who, x, f, seat) in enumerate(((dad, 500, 1, 1), (k1, 930, -1, 1), (k2, 1040, -1, 1))):
                stool(c, x-f*4, FL+30, mixc(0xFF8A6A4A, 0xFF453A50, nn)) if i < 2 else None
                fx_ = -1 if i == 0 and on(t, T['click']-.35, 99) else f
                p = ps(f, torso=4, head=6, a1=(60+10*abs(math.sin(t*5+i)), 110), a2=(50, 100), **SIT_)
                if i == 0 and on(t, T['click']-.4, T['freeze']): p = ps(-1, torso=-6, head=0, a1=(100, 104), a2=(-30, -20), l1=(-86, -4), l2=(-78, 4))
                if on(t, T['freeze'], T['scare']): p = ps(fx_ if i == 0 else f, torso=-4, head=0, a1=(60, 90), a2=(40, 80), l1=(86*(fx_*f), 4), l2=(78*(fx_*f), -4))
                if sc: p = ps(-1, torso=-16+(5*math.sin(t*24+i) if lau else 0), head=-10, a1=(130, 165) if not lau else (40, 110), a2=(-120, -160) if not lau else (30, 100), l1=((-86 if f > 0 else 86), 0), l2=((-78 if f > 0 else 78), 0))
                if i == 2: continue
                y = FL+36; w = fig(c, who, x+(60 if sc and i == 0 else 0), y-(0 if i == 0 else 60)-jj(i), p, g=False)
                if on(t, T['scare'], T['scare']+.9): sweat(c, *w['head'], t, 2)
                if lau: ha(c, *w['head'], t, T['laugh'], 1.2, who.col, 1)
            w2 = fig(c, k2, 730, FL-14-jj(2)-34, ps(-1, torso=0, head=0, a1=(60, 110), a2=(50, 100)) if not sc else ps(-1, torso=-14, a1=(130, 165), a2=(-120, -160)) if not lau else ps(-1, torso=-14+5*math.sin(t*24), a1=(40, 110), a2=(30, 100)), g=False); tbl(c, tb, FL+40, 330, 250, mixc(WOOD, 0xFF4A3A4C, nn*.6)); [c.drawOval(skia.Rect.MakeLTRB(tb-120+i*88, FL-224, tb-60+i*88, FL-204), P(WHITE)) for i in range(3)]; [circ(c, tb-90+i*88, FL-222, 17, (0xFFE8493A, 0xFFF0A92E, 0xFF7DB86A)[i]) for i in range(3)]
            [poly(c, [(tb-94+i*88, FL-250), (tb-100+i*88+6*math.sin(t*5+i), FL-276), (tb-90+i*88, FL-300)], WHITE, a=.5, stroke=6, close=False) for i in range(3)]; dog(c, 990, FL+170, -1, t, 'sit', .95, .6)
            mark(c, '!!!', 760, 640, t, T['scare'], INK, .9, 170); (impact(c, LX, FL-500, t, T['click']+.05, 110, GOLD, .35, 12))
            if t > T['proud']: lines(c, LX, FL-520, 14, 170, 230, GOLD, back(prog(t, T['proud'], .15)), 180, 360, 11) if t < T['again'] else None; star(c, LX-120, FL-560, 40*pulse(t, T['proud']+.1, T['again']), GOLD); star(c, LX+130, FL-520, 34*pulse(t, T['proud']+.2, T['again']), GOLD)
        if n > .3 and not lit: dim(c, .22*n, 0xFF10163A)
    flash(c, t, T['night'], .3, 0x1B2142); shut(c, t, T['again']+.1, .7, 540, 1000)
DACT = [(0, ps(1, torso=0, head=0, a1=(20, 40))), (T['turn'], ps(1, torso=-4, head=0, a1=(96, 188), a2=(-30, 0)), .15, back), (T['near']-.3, lambda q: ps(1, **{**dict(torso=16, head=0), 'a1': (30+20*math.sin(q*18), 60), 'a2': (-30-20*math.sin(q*18), 10), 'l1': (24*math.sin(q*18), 24*math.sin(q*18)-20), 'l2': (-24*math.sin(q*18), -24*math.sin(q*18)-20)}), .1, inout), (T['near']+.2, ps(1, torso=26, head=-4, a1=(20, 60), a2=(-20, 10)), .15, inout), (T['fool'], ps(-1, torso=-4, head=-4, a1=(50, 150), a2=(-30, -90)), .2, inout), (T['f1']-.2, ps(1, torso=6, a1=(100, 104), a2=(-20, 0)), .1, back), (T['f1']+.5, ps(1, torso=0, a1=(20, 40)), .2, inout), (T['f2']-.1, ps(-1, torso=66, head=-30, a1=(70, 90), a2=(30, 50), l1=(40, -20), l2=(0, -40)), .16, inout), (T['f2']+.5, lambda q: wk(-q*2, -1), .2, inout), (T['f3']-.1, ps(-1, torso=44, head=-10, a1=(80, 70), a2=(50, 50), l1=(30, -10), l2=(-4, -30)), .15, inout), (T['f3']+.02, ps(-1, torso=-8, a1=(150, 165), a2=(-20, 0)), .1, back), (T['g']-.2, ps(-1, torso=0, a1=(96, 200), a2=(-20, 0)), .15, inout), (T['sit'], ps(-1, torso=-10, head=6, a1=(84, 92), a2=(-20, -60), l1=(6, 0), l2=(-6, 20)), .2, inout), (T['giveup'], ps(1, torso=0, head=-4, a1=(70, 150), a2=(-70, -150)), .2, back), (T['giveup']+.4, lambda q: wk(q*2, 1), .15, inout)]
def sound(m):
    m.M('nukiashisashiashi', T['hide'], T['near'], 9, .9, .1, .1); m.M('dozikkomarch', T['fool'], T['g']-.1, 3, .95, .1, .1); m.M('shinobiashi', T['g'], T['giveup'], 0, .8, .1, .1); m.M('hidamari', T['night'], T['click']-.1, 0, .85, .2, .05); m.M('noranekonosakamori', T['proud'], DUR, 0, 1.15, .05, .4)
    [m.put(i*.6, ding([784+60*i], .22, 10), .2) for i in range(6)]; m.E(T['hide'], 'dwarf_footsteps', .3, 1.2, fo=.2); m.E(T['k1'], 'sheer_curtains1', .3, .4); m.E(T['k2'], 'poyo', .2, pitch=1.4); m.E(T['dogh'], 'large_curtains1', .24, .4); m.E(T['granh']+.2, 'poyo', .34, pitch=.8); m.E(T['turn'], 'sp_glock', .3); m.steps(T['near']-.3, T['near']+.2, .12, .2)
    m.E(T['fool'], 'whistle2', .16, .7, fo=.1); m.E(T['near']+.1, 'poyo', .1, pitch=1.8)
    for a, p in ((T['f1'], 1.), (T['f2'], 1.15), (T['f3'], 1.3)): m.E(a, 'sp_glock', .4, pitch=p); m.E(a+.03, 'poyo', .3, pitch=p)
    m.E(T['f1'], 'sheer_curtains1', .4, .4); m.E(T['f3']+.1, 'maltese_dog1', .3, pan=-.3); m.E(T['g']+.1, 'by_chance', .2); m.E(T['sit']+.05, 'heartbeats', .4, .9, 0); m.E(T['giveup'], 'loser', .24, .7, fo=.2); m.E(T['night'], 'insects_sing_in_fall1', .08, 3.0, 6, fi=.2, fo=.05); m.E(T['dinner'], 'put_empty_plate', .2); m.E(T['dinner']+.6, 'put_cup_on_table', .2)
    m.E(T['click'], 'wall_switch1', .8, .3); m.E(T['freeze'], 'foreboding1', .3, .4, fo=.05); m.E(T['scare'], 'surprise', .7, .7); m.E(T['scare']+.02, 'large_drum1', .5, 1.1); m.E(T['scare']+.3, 'put_empty_plate', .4); m.E(T['scare']+.05, 'maltese_dog6', .3, .6); m.E(T['proud'], 'fanfare1', .4, 1., fo=.3); m.E(T['laugh'], 'short_clap4', .3, 1.2, fo=.3); [m.put(T['again']+.35+i*.6, ding([784+60*i], .22, 10), .2) for i in range(2)]
if __name__ == '__main__': main(paint, sound, DUR)
