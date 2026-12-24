"""21. ロボット掃除機: 働きものの新しい家族"""
from kit import *
DUR = 19.6; man = P_(HERO, scale=1.5); Y = FL+70
T = dict(on=.6, eat1=1.7, sock=2.6, stuck=3.0, help_=4.1, free=4.8, cat=5.6, ride=6.2, wild=6.9, fly=8.3, night=9.2, sleep=9.6, low=10.4, crawl=11.0, die=12.0, see=12.9, carry=13.6, dock=14.7, tuck=15.4, love=16.2, morn=17.2, wake=17.8, end=18.8)
DOCK = 930
def robo(c, x, y, t, f=1, eye='open', s=1., rot=0, led=0xFF7FE8C0, dirt=0):
    with at(c, x, y, s, rot, s*f):
        if rot == 0: shadow(c, -112, 112, 2, 1.1)
        q = skia.Path(); q.addRoundRect(skia.Rect.MakeLTRB(-112, -58, 112, -8), 26, 26); c.drawPath(q, P(0xFFF1F4F6)); rect(c, -112, -34, 224, 26, 0xFF5A6570, r=13); c.drawArc(skia.Rect.MakeLTRB(-60, -80, 60, -34), 180, 180, True, P(0xFFD8DFE5)); circ(c, 0, -70, 8, led); glow(c, 0, -70, 40, led, .5); [rect(c, d*66-14, -14, 28, 14, INK, r=6) for d in (-1, 1)]
        for d in (0, 1):
            ex = 44+d*34
            if eye == 'open': c.drawOval(skia.Rect.MakeLTRB(ex-9, -52, ex+9, -30), P(INK)); circ(c, ex+3, -45, 3.4, WHITE)
            elif eye == 'happy': c.drawArc(skia.Rect.MakeLTRB(ex-11, -50, ex+11, -28), 190, 160, False, P(INK, stroke=6))
            elif eye == 'sleep': c.drawArc(skia.Rect.MakeLTRB(ex-11, -54, ex+11, -34), 10, 160, False, P(INK, stroke=6))
            elif eye == 'x': [poly(c, [(ex-8, -41-h*8), (ex+8, -41+h*8)], INK, stroke=5, close=False) for h in (-1, 1)]
            else: poly(c, [(ex-10, -46+(4 if d else -2)), (ex+10, -46+(-2 if d else 4))], INK, stroke=6, close=False); circ(c, ex, -36, 6, INK)
        [poly(c, [(108, -8), (108+30*math.cos(t*16+i*2.1), -4+8*math.sin(t*16+i*2.1))], 0xFF8E9AA6, stroke=5, close=False) for i in range(3)]
def crumb(c, x, y, i): circ(c, x, y, 7+i % 3*2, (0xFFC98A3C, 0xFF9A7A5A, 0xFFE0B070)[i % 3])
def battery(c, x, y, k, t, lv=.12):
    with at(c, x, y, max(.01, k)): rect(c, -62, -34, 116, 68, INK, r=14); rect(c, 54, -14, 12, 28, INK, r=4); rect(c, -52, -24, 96, 48, WHITE, r=8); rect(c, -48, -20, 88*lv, 40, 0xFFE8493A if lv < .3 else 0xFF5FBF7A, r=6, a=1 if lv > .3 or int(t*6) % 2 else .25)
def rx_(t): return seg(t, (0, DOCK-60), (T['on'], DOCK-60), (T['eat1'], 560), (T['sock'], 330), (T['stuck'], 270), (T['help_'], 270), (T['free'], 300), (T['cat']+.3, 520), (T['ride']+.3, 520), (T['wild'], 640), (T['wild']+.45, 220), (T['wild']+.9, 860), (T['fly'], 240), (T['fly']+.5, 300), (T['night']+.4, 300), (T['low'], 330), (T['crawl'], 420), (T['die'], 560)) if t < T['carry'] else DOCK-60
def paint(c, t):
    n = inout(prog(t, T['night']-.1, .5))*(1-inout(prog(t, T['morn'], .6))); v = camk(t, (0, (560, 1040, 1.08)), (T['stuck'], (380, 1200, 1.4), .4), (T['free']+.2, (540, 1060, 1.1), .4), (T['low']-.2, (480, 1240, 1.5), .5), (T['see']-.1, (560, 1080, 1.14), .4), (T['dock']-.3, (760, 1180, 1.3), .5), (T['morn']-.1, (560, 1040, 1.08), .6))
    with view(c, v, shake(t, (T['wild']+.45, 9), (T['wild']+.9, 9), (T['fly'], 12))):
        room(c, mixc(0xFFF9EBD8, 0xFF3F4872, n), mixc(0xFFFFF7EC, 0xFF56608E, n), mixc(0xFFD6B185, 0xFF4A445E, n)); wind(c, 90, 460, 270, 330, n, t); pic(c, 560, 600, 200, 160, mixc(0xFFDDEFF6, 0xFF4A5580, n), mixc(WOOD, INK, .4*n)); sun(c, 560, 600, 26, t) if n < .5 else None
        lampst(c, 1010, FL-10, n if t < T['tuck']+.6 else 0); sofa(c, 330, FL, 560, mixc(0xFFD98A5A, 0xFF6A4A5A, n*.8)); rect(c, DOCK-80, Y-128, 170, 134, mixc(0xFFE1E7EB, 0xFF6A7090, n*.6), r=16); rect(c, DOCK-60, Y-96, 130, 12, 0xFF7FE8C0 if t > T['dock']+.3 else 0xFF8E9AA6, r=6)
        # ごみとくつ下
        for i in range(16):
            x = 760-i*36; 
            if (t < T['on'] or x < rx_(t)-90) and t < T['stuck'] or t > T['wake']+.3: crumb(c, x+8*math.sin(i*3), Y+6+12*math.sin(i*2.1), i) if t < T['sock'] or x < 300 else None
        if on(t, T['on']+.4, T['sock']): [crumb(c, rx_(t)-100-30*((t*4+i*.3) % 1), Y-10-20*((t*4+i*.3) % 1), i) for i in range(3)]
        sockc = 0xFFE8493A; jam = on(t, T['stuck'], T['free']-.1)
        if t < T['stuck']: capsule(c, (230, Y-6), (190, Y-2), 20, 18, P(sockc)); capsule(c, (230, Y-6), (232, Y-40), 20, 18, P(sockc)); rect(c, 211, Y-62, 42, 16, WHITE, r=6)
        mx = seg(t, (0, 330), (T['help_']-.5, 330), (T['help_'], 470), (T['free']+.2, 470), (T['cat'], 330), (T['see']-.2, 330), (T['see']+.3, 400), (T['carry'], 420), (T['dock']-.05, 690), (T['tuck']+.6, 690), (T['love']+.3, 690), (T['morn']-.2, 330), (T['wake']+.3, 330)); sit = t < T['help_']-.5 or on(t, T['cat'], T['see']-.2) or t > T['morn']-.2
        x = rx_(t); f = -1 if t < T['help_'] or on(t, T['wild'], T['wild']+.45) or on(t, T['wild']+.9, T['fly']) else 1; ey = 'open'
        # 男 (ソファ)
        def me():
            p = A_(t, *ACT); y = FL+16 if sit else FL+40; w = fig(c, man, mx if not sit else 300, y, p)
            if on(t, T['sleep'], T['see']-.3) or on(t, T['morn'], T['wake']): zz(c, w['head'][0]+40, w['head'][1]-50, t, WHITE if n > .5 else INK, .9)
            if t < T['help_']-.6: h = w['a1h']; tv_ = 0; poly(c, [(h[0]-8, h[1]-50), (h[0]+34, h[1]-56), (h[0]+40, h[1]+12), (h[0]-2, h[1]+18)], 0xFF3F6FA8)
            return w
        near = on(t, T['help_']-.5, T['free']+.3) or on(t, T['see']-.2, T['love']+.4)
        w = me() if sit or on(t, T['free']+.3, T['cat']) else None
        # ロボット
        if t < T['carry']+.0:
            wob = 6*math.sin(t*50) if jam else 0; ey = 'x' if jam else 'happy' if on(t, T['free'], T['cat']) else 'sad' if on(t, T['low'], T['die']) else 'sleep' if t >= T['die'] else 'worry' if on(t, T['ride'], T['fly']+.6) else 'sleep' if t < T['on'] else 'open'; led = 0xFFFF5A4A if jam or on(t, T['low'], T['die']) else 0xFF5A6570 if t >= T['die'] or t < T['on'] else 0xFF7FE8C0; robo(c, x+wob, Y, t if t < T['die'] else 0, f, ey, 1., 4*math.sin(t*40) if jam else 0, led)
            if jam: capsule(c, (x+f*96, Y-14), (x+f*150+10*math.sin(t*40), Y-6), 19, 17, P(sockc)); rect(c, x+f*150-12, Y-26, 20, 40, WHITE, r=6); [circ(c, x+(i-1)*50, Y-90-60*((t*1.5+i*.3) % 1), 17, 0xFF9AA4AE, .6*(1-((t*1.5+i*.3) % 1))) for i in range(3)]; mark(c, '!!', x, Y-160, t, T['stuck']+.1, 0xFFE8493A, 1.0, 120)
            if on(t, T['low'], T['die']+.6): battery(c, x, Y-170, pulse(t, T['low'], T['die']+.6), t)
            if on(t, T['low'], T['die']): sweat(c, x, Y-90, t, 1)
            # ふとんを運ぶロボット (寝ている男に掛けようとして力つきる)
            if on(t, T['low']-.4, T['see']+99): bl = 0xFF6F9FD0; q = prog(t, T['low']-.4, .3); poly(c, [(x-130, Y-8), (x-330*q-20, Y+6), (x-330*q-10, Y-26), (x-120, Y-52)], bl); [poly(c, [(x-180-i*56, Y-36+i*3), (x-184-i*56, Y+2)], WHITE, stroke=6, close=False, a=.6) for i in range(3) if q > .8]
        # ネコが乗る
        if on(t, T['cat']-.7, T['night']+.3):
            if t < T['cat']+.3: q = prog(t, T['cat'], .3); cx = seg(t, (T['cat']-.7, 1200), (T['cat'], 700)); kitty(c, lerp(cx, x, q), lerp(Y, Y-62, q)-150*math.sin(math.pi*q), -1, C_.c_walk(t) if t < T['cat'] else C_.c_leap, t, .95, g=False if q else None)
            elif t < T['fly']: st = dict(C_.c_sit, eye=1.25) if t > T['wild'] else C_.c_smug; kitty(c, x-10*f, Y-62, 1 if t < T['wild'] else f, st, t, .95, g=False); [rect(c, x-f*(170+i*60), Y-60-i*50, 110, 9, WHITE, r=4, a=.7) for i in range(4)] if t > T['wild'] else None
            else: u = t-T['fly']; q = min(1, u/.45); kitty(c, lerp(240, 470, q), lerp(Y-62, FL-205, q)-260*math.sin(math.pi*q), 1, C_.c_leap if q < 1 else C_.c_stare if u < .9 else nap(t), t, .95, g=False)
        elif t >= T['night']+.3 and t < T['end']+2: kitty(c, 470, FL-205, 1, nap(t) if t < T['wake']+.4 else C_.c_up, t, .95, g=False)
        if near or (on(t, T['love']+.4, T['morn']-.2)): w = me()
        if t >= T['carry']:                                     # 抱えて充電台へ
            if t < T['dock']: h = w['a1h'], w['a2h']; robo(c, (h[0][0]+h[1][0])/2+30, max(h[0][1], h[1][1])+34, 0, 1, 'sleep', .95, 0.01, 0xFF5A6570)
            else:
                fl = t > T['morn']+.2; xx = DOCK-60 if t < T['end']-.5 else DOCK-60; robo(c, xx, Y, 0 if not fl else t, -1, 'sleep' if t < T['love'] else 'happy' if t < T['morn']-.1 or t > T['wake'] else 'sleep', 1., 0, 0xFF7FE8C0 if t > T['dock']+.2 else 0xFF5A6570); lv = clamp(.12+(t-T['dock'])*.3); battery(c, xx, Y-180, pulse(t, T['dock']+.2, T['tuck']+.6), t, lv)
                if on(t, T['tuck'], T['end']-.1): k = back(prog(t, T['tuck'], .2)); rect(c, xx-124, Y-58*k, 176, 56*k, 0xFF6F9FD0, r=16); [rect(c, xx-104+i*56, Y-58*k, 14, 56*k, WHITE, a=.6) for i in range(3)]
                if on(t, T['tuck']+.3, T['love']) or on(t, T['love']+.8, T['wake']): zz(c, xx+40, Y-90, t, WHITE if n > .5 else INK, .7)
                hearts(c, xx, Y-120, t, T['love'], T['love']+1., .2, 90)
        if w: 
            mark(c, '!', w['head'][0]+70, w['head'][1]-70, t, T['stuck']+.5, INK, .5, 130); mark(c, '!', w['head'][0]+70, w['head'][1]-70, t, T['see']+.05, WHITE, .5, 130); hearts(c, w['head'][0], w['head'][1]-60, t, T['carry']-.35, T['carry']+.4, .2, 80)
        if on(t, T['free'], T['free']+.6): [note(c, x-40+i*60, Y-130-60*((t*1.3+i*.3) % 1), 1.1, 1-((t*1.3+i*.3) % 1), 0xFF3F9A7A) for i in range(3)]
        for a, xx in ((T['wild']+.45, 130), (T['wild']+.9, 960), (T['fly'], 140)): impact(c, xx, Y-40, t, a, 70, INK, .3, 10)
        dim(c, .3*n, 0xFF10163A)
        if n > .3 and t < T['tuck']+.6: glow(c, 1000, FL-580, 520, 0xFFFFE08A, .28*n)
    if t > T['end']+.3: flash(c, t, DUR, .9)
SOFA_ = dict(torso=-12, head=6, l1=(86, 4), l2=(78, -4))
ACT = [(0, ps(1, a1=(46, 100), a2=(36, 90), **SOFA_)), (T['stuck']+.5, ps(1, torso=0, head=14, a1=(40, 90), a2=(30, 80), l1=(86, 4), l2=(78, -4)), .15, back), (T['help_']-.5, lambda q: wk(q*2, 1, .7), .15, inout), (T['help_'], lambda q: ps(-1, torso=54, head=-10, a1=(56+7*math.sin(q*24), 40), a2=(46-7*math.sin(q*24), 36), l1=(70, -30), l2=(10, -60)), .2, inout), (T['free']-.1, ps(-1, torso=-8, a1=(110, 150), a2=(-20, 0)), .1, back), (T['free']+.35, lambda q: wk(-q*2, -1, .7), .12, inout), (T['cat'], ps(1, a1=(40, 60), a2=(30, 50), **SOFA_), .2, inout), (T['wild'], ps(1, torso=-4, head=0, a1=(120, 150), a2=(-60, -100), l1=(86, 4), l2=(78, -4)), .12, back), (T['fly']+.3, ps(1, torso=-8, head=4, a1=(30, 50), a2=(20, 40), l1=(86, 4), l2=(78, -4)), .3, inout), (T['sleep'], lambda q: ps(1, torso=-20+1.5*math.sin(q*2.4), head=-24, a1=(20, 40), a2=(-30, 0), l1=(86, 4), l2=(78, -4)), .4, inout),
    (T['see']-.3, ps(1, torso=0, head=14, a1=(30, 60), a2=(20, 50), l1=(86, 4), l2=(78, -4)), .15, back), (T['see']+.05, ps(1, torso=30, head=16, a1=(50, 60), a2=(40, 50), l1=(30, -10), l2=(0, -30)), .25, inout), (T['carry']-.4, ps(1, torso=60, head=0, a1=(50, 40), a2=(40, 30), l1=(80, -30), l2=(20, -70)), .2, inout), (T['carry'], lambda q: wk(q*1.6, 1, .7, torso=-4, head=10, a1=(50, 96), a2=(40, 90)), .15, inout), (T['dock']-.05, ps(1, torso=60, head=0, a1=(60, 50), a2=(50, 40), l1=(80, -30), l2=(20, -70)), .2, inout), (T['tuck'], lambda q: ps(1, torso=50, head=0, a1=(64+8*math.sin(q*8), 60), a2=(40, 40), l1=(88, 2), l2=(4, -86)), .2, inout), (T['love']+.3, lambda q: wk(-q*1.8, -1, .7), .2, inout), (T['morn']-.2, lambda q: ps(1, torso=-20, head=-24, a1=(20, 40), a2=(-30, 0), l1=(86, 4), l2=(78, -4)), .25, inout), (T['wake'], ps(1, torso=-10, head=-6, a1=(150, 172), a2=(-140, -165), l1=(86, 4), l2=(78, -4)), .2, back), (T['end']-.1, ps(1, a1=(46, 100), a2=(36, 90), **SOFA_), .3, inout)]
def sound(m):
    vac = lambda a, b, g=.2, p=1.: m.E(a, 'fan', g, b-a, 1, fi=.1, fo=.1, loop=True, pitch=p)
    m.M('retropark', 0, T['stuck'], 0, .9, .1, .05); m.M('chocolatedaisakusen', T['wild']-.1, T['fly']+.1, 0, 1., .03, .15); m.M('hidamari', T['low'], T['morn'], 0, 1.05, .4, .4); m.M('retropark', T['morn']+.2, DUR, 0, .9, .3, .3)
    [m.put(T['on']+i*.1, ding([1319, 1760, 2093][i:i+1], .2, 12), .2) for i in range(3)]; vac(T['on']+.3, T['stuck']); [m.E(T['on']+.5+i*.2, 'click', .1) for i in range(8)]; m.E(T['stuck'], 'limp', .4, .9); [m.put(T['stuck']+.1+i*.26, ding([660, 520], .16, 12), .2) for i in range(4)]; m.E(T['stuck']+.5, 'by_chance', .2); m.steps(T['help_']-.5, T['help_'], .2, .2); m.E(T['free']-.1, 'poyo', .4); m.put(T['free']+.1, ding([1760, 2217], .3, 8), .2)
    m.E(T['cat'], 'cat3a', .3); m.E(T['cat']+.3, 'poyo', .3); vac(T['free']+.3, T['wild']); vac(T['wild'], T['fly'], .34, 1.5); [m.E(a, 'hit_house_wall1', .4) for a in (T['wild']+.45, T['wild']+.9, T['fly'])]; m.E(T['wild']+.1, 'cat5a', .3, .5); m.E(T['fly'], 'swish1_1', .3, .3); m.E(T['fly']+.45, 'put_large_bag', .4)
    m.E(T['night'], 'insects_sing_in_fall1', .08, 7.5, 6, fi=.5, fo=.6); m.E(T['sleep']+.1, 'snoring', .18, .9); vac(T['low']-.3, T['die'], .08, .8); [m.put(T['low']+i*.5, ding([880], .12, 14), .16) for i in range(3)]; m.put(T['die'], sweep(700, 200, .5), .14); m.E(T['see']+.05, 'by_chance', .24); m.E(T['carry'], 'sp_celesta', .3); m.steps(T['carry'], T['dock']-.1, .32, .16); m.put(T['dock']+.2, ding([1319, 1760], .4, 6), .2); m.E(T['love'], 'poyo', .3, pitch=1.4); m.E(T['love']+.05, 'sp_glock', .3)
    m.E(T['morn'], 'sparrows', .16, 1.8, fi=.3, fo=.4); [m.put(T['wake']+.2+i*.1, ding([1319, 1760, 2093][i:i+1], .2, 12), .2) for i in range(3)]
if __name__ == '__main__': main(paint, sound, DUR)
