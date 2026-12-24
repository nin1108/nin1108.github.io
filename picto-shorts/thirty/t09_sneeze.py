"""9. くしゃみ: トランプの塔のとなりで"""
from kit import *
DUR = 18.6; man, girl = P_(HERO, scale=1.42), P_(GIRL, 'f', 24, scale=1.4); TX, TT = 560, FL-280
T = dict(a1=.9, a2=1.6, hold=2.3, ok=3.2, b1=4.0, run=4.7, slam=5.4, hill=5.8, in_=6.4, boom=7.5, wave=8.2, back=9.8, safe=10.4, cheer=11.0, last=11.9, top=12.5, tiny=13.6, chi=14.5, fall=14.8, gray=15.6, again=17.0)
CARD = (0xFFFFFFFF, 0xFFFDF6EC)
def cards(c, t):
    """5 段のトランプの塔"""
    r = random.Random(2); sway = 3*math.sin(t*2.4)+(7*math.sin(t*34) if on(t, T['a2'], T['hold']) or on(t, T['b1']+.2, T['run']) or on(t, T['wave']+.1, T['wave']+1.4) else 0); u = t-T['fall']; built = 4 if t < T['top'] else 5
    n = 0
    for row in range(built):
        k = 5-row; y = TT-row*118
        for i in range(k):
            x0 = TX+(i-(k-1)/2)*92+sway*(row+.3)*.55
            for d in (-1, 1):
                n += 1
                with at(c, x0+d*22+card_fly(r, u, 0), y-56+card_fly(r, u, 1), 1, d*-20+card_fly(r, u, 2)): card(c, n)
            if i < k-1 and row < built: 
                n += 1
                with at(c, x0+46+card_fly(r, u, 0), y-114+card_fly(r, u, 1), 1, 90+card_fly(r, u, 2)): card(c, n)
def card(c, n):
    rect(c, -5, -60, 10, 120, 0xFFD94B34 if n % 3 == 0 else 0xFF3F6FA8 if n % 3 == 1 else 0xFFF3EDE2, r=3); rect(c, -5, -60, 10, 120, 0xFF23262B, r=3, a=.25, stroke=2)
def card_fly(r, u, k):
    v = r.uniform(-1, 1)
    if u <= 0: return 0
    if k == 0: return v*260*min(1, u*1.8)
    if k == 1: return min(1700*u*u*(.6+.4*abs(v)), 330+60*v)
    return v*400*min(1, u*2)
def nose(c, w, f, k):
    if k > 0: x, y = w['head'][0]+f*w['r']*.95, w['head'][1]+4; circ(c, x, y, 13+7*k, 0xFFFF9A7A)
def gallery(c, t):
    room(c, 0xFFEFE6D6, 0xFFF9F4EA, 0xFFC9A67C); wind(c, 90, 460, 250, 320, 0, t); door(c, 940, GT, 260, 640, back(prog(t, T['run']+.35, .12))*(1-prog(t, T['slam']-.05, .1)) if t < 8 else back(prog(t, T['back'], .15))*(1-prog(t, T['back']+.5, .15)), 0xFFA8785A, 0xFFBFE3F2); tbl(c, TX, FL, 560, 280)
def paint(c, t):
    if on(t, T['hill'], T['wave']-.0): return hill(c, t)
    v = camk(t, (0, (540, 1000, 1.06)), (T['a1'], (440, 1000, 1.32), .5), (T['ok'], (540, 1000, 1.08), .4), (T['b1'], (430, 990, 1.36), .3), (T['run'], (540, 1000, 1.06), .2), (T['wave'], (540, 900, 1.25), 0), (T['back']-.2, (540, 1000, 1.06), .4), (T['last'], (600, 860, 1.35), .5), (T['tiny']-.1, (560, 1180, 1.35), .4), (T['fall']-.05, (540, 1000, 1.06), .15))
    with view(c, v, shake(t, (T['wave']+.1, 16), (T['slam'], 8), (T['fall']+.35, 10)) if not on(t, T['wave']+.1, T['wave']+1.3) else 9*math.sin(t*62)*(1-prog(t, T['wave']+.4, .9))):
        gallery(c, t); g = inout(prog(t, T['fall']+.4, .3))*(1-prog(t, T['again'], .3))
        gx = 850 if t < T['last'] else 830; gw = fig(c, girl(col=mixc(GIRL, 0xFFC9C4CC, .75*g)), gx, FL+26-hop(t, T['cheer'], .3, 80)-hop(t, T['cheer']+.35, .3, 80), A_(t, *GACT))
        if on(t, T['last'], T['top']): h = gw['a1h']; at_ = at(c, *h, 1, 20); at_.__enter__(); card(c, 0); at_.__exit__()
        if t < T['again']: cards(c, t)
        else:                                                   # もう一度、1 枚目から
            k = back(prog(t, T['again']+.2, .2)); q = back(prog(t, T['again']+.7, .2))
            for n, (dx, kk) in enumerate(((-92, k), (0, q))):
                for d in (-1, 1):
                    with at(c, TX+dx+d*22, TT-56-160*(1-kk), max(.01, min(1, kk)), d*-20): card(c, n+d)
        if t < T['run']+.45 or t > T['back']+.1:
            x = seg(t, (0, 230), (T['run'], 230), (T['run']+.45, 940)) if t < 8 else seg(t, (T['back']+.1, 940), (T['safe'], 700), (T['cheer'], 260)) if t < T['cheer'] else 260
            behind_ = t < 8 and t > T['run'] or on(t, T['back'], T['cheer']); y = FL+20 if not behind_ else lerp(FL+20, GT+10, clamp((x-500)/200)); w = fig(c, man(col=mixc(HERO, 0xFFC9C4CC, .75*g)), x, y-hop(t, T['cheer'], .3, 80)-hop(t, T['cheer']+.35, .3, 80), A_(t, *ACT)); f = 1 if t < 8 else -1
            nk_ = pulse(t, T['a1'], T['ok']-.1, .3, .2)+pulse(t, T['b1'], T['run']+.4, .3, .1); nose(c, w, 1, min(1, nk_))
            if on(t, T['a1'], T['ok']) or on(t, T['b1'], T['run']): u = (t*2.5) % 1; [c.drawArc(skia.Rect.MakeLTRB(w['head'][0]+70+i*36-20, w['head'][1]-36-i*10, w['head'][0]+110+i*36-20, w['head'][1]+36+i*10), -60, 120, False, P(INK, .7*(1-u), 8)) for i in range(2)]
            if on(t, T['ok'], T['ok']+.7): q = prog(t, T['ok'], .7); [circ(c, w['head'][0]+70+90*q+i*30, w['head'][1]+10-10*q, 14+16*q, WHITE, 1-q) for i in range(2)]
            mark(c, '…', w['head'][0]+90, w['head'][1]-90, t, T['fall']+.8, INK, .9, 140)
        if on(t, T['a1']+.4, T['ok']) or on(t, T['b1']+.2, T['slam']): sweat(c, *gw['head'], t, 3)
        mark(c, '!?', gw['head'][0]+20, gw['head'][1]-90, t, T['a1']+.45, INK, .7, 130); mark(c, '!!', gw['head'][0]+20, gw['head'][1]-90, t, T['b1']+.2, INK, .6, 130)
        if on(t, T['wave'], T['wave']+1.3): [c.drawArc(skia.Rect.MakeLTRB(1100-i*200-900*(t-T['wave']), 300, 1500-i*200-900*(t-T['wave']), 1500), 110, 140, False, P(WHITE, .8, 20)) for i in range(3)]; [circ(c, (i*97) % 1080, 300+((i*131+t*700) % 900), 6, 0xFFB9A98A, .8) for i in range(20)]
        if on(t, T['cheer'], T['last']): lines(c, TX, 960, 16, 330, 400, GOLD, back(prog(t, T['cheer'], .15)), 180, 360, 12)
        if on(t, T['top'], T['tiny']-.1): star(c, TX, TT-660, 60*back(prog(t, T['top'], .2)), GOLD, t*40); popper(c, 260, 900, t, T['top'], 1, 3); popper(c, 860, 900, t, T['top'], -1, 4)
        # 小さなネコの、小さなくしゃみ
        if t > T['tiny']-.5:
            x = seg(t, (T['tiny']-.5, 160), (T['tiny'], 330), (T['fall'], 330), (T['fall']+.3, 250), (T['again'], 250), (DUR-.3, -160)); cp = C_.c_walk(t) if t < T['tiny'] else C_.c_up if t < T['chi']-.3 else dict(C_.c_up, eye=0, dy=-190, dx=14) if t < T['chi'] else dict(C_.c_smug, eye=0, dx=64, dy=-150) if t < T['chi']+.25 else C_.c_stare if t < T['gray'] else C_.c_smug if t < T['again'] else C_.c_walk(t)
            kitty(c, x, FL+70, 1 if t < T['again'] else -1, cp, t, .72); k = pulse(t, T['chi'], T['chi']+.35, .06, .2); [circ(c, x+110+60*k+i*26, FL-40-(i % 2)*18, 11*k, WHITE) for i in range(3)] if k > .02 else None
            if on(t, T['chi'], T['chi']+.5): lines(c, x+90, FL-46, 5, 40, 80, INK, 1, -40, 40, 8, 1-prog(t, T['chi'], .5))
        impact(c, TX, TT-280, t, T['fall'], 200, INK, .4, 16) 
    if on(t, T['slam']-.0, T['hill']): shut(c, t, T['hill'], .5, 540, 1000)
    flash(c, t, T['wave'], .2)
def hill(c, t):
    """人けのない丘の上で、思いきり"""
    u = t-T['hill']; b = T['boom']; blow = pulse(t, b, 9.9, .06, .3); z = camk(t, (0, (540, 1100, 1.1)), (T['in_'], (560, 960, 1.6), .7), (b, (540, 1080, .82), .1))
    with view(c, z, shake(t, (b, 50), (b+.12, 26))):
        outdoor(c, t, clouds=()); k = max(0, t-b); [cloud_(c, x+(x-200)*k*3+k*1400, y-k*200, s) for x, y, s in ((180, 460, 1.3), (880, 380, 1.1), (560, 680, .8))]
        for i, x in enumerate((-160, 760, 980, 1240)):
            with at(c, x, FL-10, 1, min(58, 260*k)*(x > 200)): tree(c, 0, 0, .5+.08*(i % 2), 'summer', t)
        if u < .65: x = lerp(-200, 330, out(prog(t, T['hill'], .6))); w = fig(c, man, x, FL+20, rn(rx(x, man), 1)); nose(c, w, 1, 1)
        else:
            tr = 4*math.sin(t*50)*prog(t, T['in_'], 1.); w = fig(c, man, 330-90*prog(t, b, .2)+tr, FL+20, A_(t, (0, ps(1, torso=-6, head=-10, a1=(40, 90), a2=(-30, 10))), (T['in_']+.1, ps(1, torso=-24, head=-22, a1=(70, 130), a2=(-80, -40), l1=(24, 0), l2=(-14, -20)), .9, inout), (b-.05, ps(1, torso=52, head=14, a1=(-70, -80), a2=(-110, -120), l1=(40, -10), l2=(-30, -40)), .05, out))); nose(c, w, 1, 1)
            if t < b: [poly(c, [(w['head'][0]+240-(((t*1.8+i*.25) % 1)*170), w['head'][1]-50+i*34), (w['head'][0]+290-(((t*1.8+i*.25) % 1)*170), w['head'][1]-56+i*36)], WHITE, stroke=9, close=False) for i in range(4)]
            else:
                hx, hy = w['head'][0]+50, w['head'][1]+10; [circ(c, hx+(120+i*150)*min(1, k*5)+k*1500, hy-40*(i % 3-1)*(1+k), 60+i*22, WHITE, .95*(1-k/.75)) for i in range(7) if k < .75]; lines(c, hx, hy, 11, 130, 130+900*min(1, k*4), WHITE, 1, -34, 34, 16, max(0, 1-k/.6)); [c.drawArc(skia.Rect.MakeLTRB(hx-r-1500*k, hy-r-1500*k, hx+r+1500*k, hy+r+1500*k), -50, 100, False, P(WHITE, max(0, 1-k/.7), 26)) for r in (100, 220, 340)]
                [bird(c, 700+i*90+k*1500, 700-i*60-k*300, 1, t, .8, 1) for i in range(3)]
GACT = [(0, lambda q: ps(-1, torso=12, head=6, a1=(100+6*math.sin(q*3), 110), a2=(80, 96))), (T['a1']+.4, ps(-1, torso=-10, head=-6, a1=(120, 160), a2=(110, 150)), .12, back), (T['hold']-.1, lambda q: ps(-1, torso=-4, head=0, a1=(70, 130+5*math.sin(q*30)), a2=(60, 124)), .15, inout), (T['ok']+.2, ps(-1, torso=8, head=16, a1=(20, 30)), .25, inout), (T['b1']+.15, ps(-1, torso=-14, head=-8, a1=(130, 170), a2=(120, 166)), .1, back), (T['run']+.1, lambda q: ps(1, torso=10, a1=(100, 110+12*math.sin(q*20)), a2=(-20, 0)), .1, inout), (T['slam']+.1, ps(-1, torso=4, head=6, a1=(100, 110), a2=(90, 104)), .15, inout),
    (T['wave'], lambda q: ps(-1, torso=24, a1=(86+4*math.sin(q*40), 92), a2=(70, 84), l1=(30, 0), l2=(-24, -30)), 0, out), (T['back']-.2, ps(-1, torso=8, head=16, a1=(30, 40)), .2, inout), (T['cheer'], ps(-1, torso=-8, a1=(150, 172), a2=(-150, -172), l1=(14, 0), l2=(-14, -20)), .1, back), (T['last'], ps(-1, torso=-2, head=-10, a1=(130, 150), a2=(40, 80)), .3, inout), (T['top']-.05, ps(-1, torso=6, head=-10, a1=(150, 146), a2=(40, 80), l1=(4, 0), l2=(-20, -30)), .2, inout), (T['top']+.15, ps(-1, torso=-8, a1=(150, 172), a2=(-150, -172)), .14, back), (T['chi']+.1, ps(-1, torso=4, head=14, a1=(30, 60)), .12, inout), (T['fall'], ps(-1, torso=-14, head=-8, a1=(130, 170), a2=(120, 166)), .1, back), (T['fall']+.6, ps(-1, torso=10, head=26, a1=(10, 8), a2=(-4, 0)), .3, inout), (T['again'], lambda q: ps(-1, torso=12, head=6, a1=(100+6*math.sin((q-DUR)*3), 110), a2=(80, 96)), .3, inout)]
ACT = [(0, ps(1, torso=2, head=0, a1=(14, 40))), (T['a1'], ps(1, torso=-6, head=-14, a1=(60, 120)), .4, inout), (T['a2'], ps(1, torso=-20, head=-20, a1=(80, 140), a2=(-60, -30)), .5, inout), (T['hold'], lambda q: ps(1, torso=-4+3*math.sin(q*40), head=0, m1=(38, 10), m2=(30, 20)), .1, out), (T['ok'], ps(1, torso=8, head=14, a1=(16, 24), a2=(-8, 0)), .3, inout), (T['b1'], lambda q: ps(1, torso=-18, head=-18+3*math.sin(q*30), a1=(80, 150), a2=(-60, -30)), .3, inout), (T['run'], lambda q: rn(q*2.8, 1, m1=(38, 10)), .08, inout), (T['back'], lambda q: wk(-q*1.8, -1)), (T['cheer'], ps(1, torso=-8, a1=(150, 172), a2=(-150, -172), l1=(14, 0), l2=(-14, -20)), .12, back), (T['last'], ps(1, torso=0, head=-16, a1=(40, 110), a2=(30, 104)), .3, inout), (T['top'], ps(1, torso=-8, a1=(150, 172), a2=(-150, -172)), .12, back), (T['chi']+.1, ps(1, torso=4, head=14, a1=(30, 60)), .12, inout), (T['fall'], ps(1, torso=-14, head=-8, a1=(130, 170), a2=(120, 166)), .1, back), (T['fall']+.6, ps(1, torso=10, head=26, a1=(10, 8), a2=(-4, 0)), .3, inout), (T['again'], ps(1, torso=2, head=0, a1=(14, 40)), .4, inout)]
def sound(m):
    m.M('shinobiashi', 0, T['run'], 0, .85, .1, .08); m.M('chocolatedaisakusen', T['run'], T['in_'], 0, 1., .03, .15); m.M('pugtoosanpo', T['safe'], T['tiny']-.2, 8, 1.1, .1, .2); m.M('shinobiashi', T['again'], DUR, 0, .85, .2, .2)
    inh = lambda a, d, g: m.put(a, np.convolve(np.random.default_rng(2).standard_normal(int(d*48000)), np.ones(14)/14, 'same')*np.linspace(0, 1, int(d*48000))**1.5, g, fo=.03)
    inh(T['a1'], .5, .1); inh(T['a2'], .65, .2); m.E(T['a1']+.45, 'surprise', .24, .5); m.E(T['hold'], 'poyo', .4, pitch=1.3); m.E(T['hold']+.05, 'heartbeats', .4, .8, 0); m.E(T['ok']+.1, 'sp_soyokaze', .2, .7, fi=.1, fo=.3); inh(T['b1'], .7, .24); m.E(T['b1']+.2, 'by_chance', .3); m.E(T['run'], 'start_running', .5, .7, fo=.1); m.E(T['slam']-.02, 'close_door', .8, pan=.4)
    m.E(T['hill'], 'start_running', .4, .6, fo=.1); inh(T['in_'], 1.05, .4); m.E(T['boom']-.05, 'man_sneezing1', 1., .8); m.E(T['boom'], 'large_drum1', .8, 1.2); m.gust(T['boom'], 1.0, .8); m.E(T['wave']+.05, 'storm_hit_window6', .7, 1.4, fo=.5); m.E(T['wave']+.1, 'large_drum1', .4, 1.)
    m.E(T['back'], 'open_bedroom_door', .4, pan=.4); m.steps(T['back']+.1, T['cheer'], .3, .2); m.E(T['cheer'], 'cheers2', .3, .8, fo=.3); m.E(T['last']+.1, 'Jpn_S_drum', .24, .45, fo=.05); m.E(T['top'], 'sp_glock', .5); m.E(T['top'], 'party_popper1', .5); m.E(T['top']+.05, 'fanfare1', .35, .9, fo=.2)
    m.E(T['tiny'], 'cat3a', .24, pan=-.2); inh(T['chi']-.35, .32, .06); m.put(T['chi'], sweep(1700, 2600, .1), .24); m.put(T['chi']+.02, np.random.default_rng(3).standard_normal(4000)*np.hanning(4000), .2); [m.E(T['fall']+.03*i+.1*i, 'sp_paper', .6, .3, None, pitch=.9+.12*i) for i in range(5)]; m.E(T['fall']+.35, 'put_large_bag', .5); m.E(T['fall']+.8, 'crow1', .3, .9, fo=.2); [m.E(T['again']+.35+i*.5, 'put_cup_on_table', .24) for i in range(2)]
if __name__ == '__main__': main(paint, sound, DUR)
