"""3. 体重計: 増えたのは自分か、それとも"""
from kit import *
DUR = 18.3; O = .5; man = P_(HERO, scale=1.5); SX = 640
T = dict(on=.45, paw1=1.7, look1=2.5, look2=3.1, off=3.9, paw2=4.4, strip=4.9, paw3=6.2, one=7.0, paw4=7.3, see=8.6, freeze=9.1, lift=10.0, joy=10.7, cake=12.0, eat=12.6, done=14.6, again=15.4, shock=16.0, bye=17.0)
def num(t):
    if t < T['on']+.12: return 0
    if t < T['lift']:
        k = max(prog(t, a, .3) if t < b else 1-prog(t, b, .12) for a, b in PAWS if t >= a) if any(t >= a for a, b in PAWS) else 0
        n = 65*prog(t, T['on']+.12, .35)+8.4*k+(4*math.sin(t*40)*(1-prog(t, T['on']+.4, .3)) if t < T['on']+.7 else 0)-.4*prog(t, T['strip'], 1.); return max(0, n)
    if t < T['cake']-.2: return 64.6
    return 0 if t < T['again']+.15 else 65*prog(t, T['again']+.15, .25)+6.8*prog(t, T['again']+.4, .2)
PAWS = [(T['paw1'], T['look1']), (T['paw2'], T['strip']+.05), (T['paw3'], 99.)]
def disp(c, t, y=620):
    """数字の表示。増えると赤くなる"""
    n = num(t); up_ = n > 70; j = 5*math.sin(t*60)*(up_ and any(on(t, a, a+.5) for a, b in PAWS+[(T['again']+.4, 0)])); k = 1+.12*(up_)
    with at(c, SX+j, y, k): poly(c, [(-34, 100), (34, 100), (0, 156)], INK); rect(c, -190, -104, 380, 212, INK, r=44); rect(c, -164, -78, 328, 160, 0xFF2B1A1C if up_ else 0xFF14252B, r=26); text(c, f'{n:.1f}', 0, 46, 136, 0xFFFF6A5A if up_ else 0xFF7FE8C0)
    if up_: [poly(c, [(SX+230+i*44, y+20-46*((t*2+i*.3) % 1)), (SX+252+i*44, y-14-46*((t*2+i*.3) % 1)), (SX+274+i*44, y+20-46*((t*2+i*.3) % 1))], 0xFFFF6A5A, a=1-((t*2+i*.3) % 1), stroke=11, close=False) for i in range(2)]
def scale_(c, back_=1):
    shadow(c, SX-210, SX+190, FL+6); rect(c, SX-200, FL-22, 380, 30, 0xFFE9EEF2, r=12); rect(c, SX-200, FL-4, 380, 14, 0xFFB4C0CC, r=7)
def paint(c, t): _paint(c, t-O)
def _paint(c, t):
    v = camk(t, (0, (560, 1010, 1.1)), (T['paw2']-.2, (560, 1010, 1.1), .1), (T['freeze'], (470, 1190, 1.6), .3), (T['lift']-.1, (560, 1010, 1.1), .3))
    with view(c, v, shake(t, (T['shock'], 14))):
        room(c, 0xFFD6EAEA, 0xFFEFF7F5, 0xFFC4D2D6, 0xFFB9D0D0); [rect(c, x, y, 128, 128, WHITE, r=6, a=.28) for x in range(-160, 1300, 140) for y in range(980, 1380, 140)]; rect(c, 60, 470, 250, 330, 0xFFB98A5E, r=20); rect(c, 78, 488, 214, 294, 0xFFE4F3F8, r=12); poly(c, [(110, 700), (210, 520)], WHITE, stroke=16, close=False); poly(c, [(160, 720), (240, 580)], WHITE, stroke=9, close=False); rect(c, 905, 700, 230, 16, 0xFF9FB4BA, r=6); rect(c, 930, 716, 150, 230, 0xFFF0A9A0, r=8); rect(c, 930, 890, 150, 18, WHITE)
        scale_(c)
        ck = T['cake']; prt = on(t, ck-.25, T['done']+.35)
        # 人物
        x = seg(t, (-O, 1210), (T['on'], SX+50)); st = FL-22; p = A_(t, *ACT); y = st if x < 860 else FL
        if t < T['on']: y = lerp(FL, st, prog(t, T['on']-.12, .1))
        if prt: x = seg(t, (ck-.25, SX+50), (ck+.1, 790), (T['done'], 790), (T['done']+.35, 760)); y = FL
        if T['done']+.35 <= t < T['again']+.1: x = seg(t, (T['done']+.35, 760), (T['again'], SX+50)); y = FL if t < T['again'] else st
        elif t >= T['again']+.1: x = SX+50; y = st
        if t > T['bye']: x = seg(t, (T['bye'], SX+50), (T['bye']+.75, 1260)); y = FL
        jy = hop(t, T['joy'], .35, 110)+hop(t, T['joy']+.4, .35, 110)
        col = mixc(HERO, 0xFF9FB4D0, .55*pulse(t, T['shock'], T['bye'], .1, .1)); w = fig(c, man(col=col), x, y-jy, p, g=False if y == st and not jy else FL if jy else None)
        f = p['face']; ro = T['strip']                       # 帽子、時計、くつ下を脱ぐ
        if t < ro+.15 or t > T['bye']+99:
            with onhead(c, w, f): r = w['r']; c.drawArc(skia.Rect.MakeLTRB(-r*1.05, -r*1.15, r*1.05, r*.7), 180, 180, True, P(0xFF3F8FBF)); rect(c, r*.1, -r*.32, r*1.4, r*.22, 0xFF3F8FBF, r=8)
        else:
            u = t-ro-.15; q = min(1, u/.5)
            if not (t > T['bye'] and x > 960):
             with at(c, lerp(740, 960, q), lerp(760, FL+60, q)-260*math.sin(math.pi*q), 1, 360*q): c.drawArc(skia.Rect.MakeLTRB(-52, -56, 52, 36), 180, 180, True, P(0xFF3F8FBF)); rect(c, 4, -18, 72, 11, 0xFF3F8FBF, r=5)
        for i, (n, a) in enumerate((('l1', ro+.4), ('l2', ro+.65))):
            h, e_ = w[n+'h'], w[n+'e']
            if t < a: capsule(c, (lerp(e_[0], h[0], .55), lerp(e_[1], h[1], .55)), h, 26, 24, P(0xFFF3C648)); rect(c, lerp(e_[0], h[0], .5)-27, lerp(e_[1], h[1], .5)-12, 54, 18, WHITE, r=7)
            elif not (t > T['bye'] and x > 880+i*110): q = min(1, (t-a)/.5); xx, yy = lerp(700, 880+i*110, q), lerp(FL-60, FL+110+i*30, q)-300*math.sin(math.pi*q); capsule(c, (xx, yy-40), (xx, yy), 22, 21, P(0xFFF3C648)); capsule(c, (xx, yy), (xx+34, yy+4), 21, 19, P(0xFFF3C648)); rect(c, xx-24, yy-60, 48, 18, WHITE, r=7)
        sc = pulse(t, T['on']+.5, T['see']+.3, .2, .12) if t < T['lift'] else pulse(t, T['lift']+.1, ck-.2, .2, .12)+pulse(t, T['again']+.05, T['bye']+.1, .2, .12)
        # ネコ
        if t < T['see']: 
            pr = any(on(t, a-.05, b) for a, b in PAWS); cx = lin(t, (.7, -120), (1.5, 370), (99, 370)); k = C_.c_walk(t) if t < 1.5 else dict(C_.c_push, ax=128, ay=-34) if pr else C_.c_sit
            if t >= T['paw3']-.05: q = prog(t, T['paw3']-.05, .3); cx = lerp(370, 478, q); kitty(c, cx, FL-22*q-hop(t, T['paw3']-.05, .3, 70), 1, C_.c_leap if q < 1 else C_.c_smug, t, 1.05, g=FL-20 if q == 1 else FL)
            else: kitty(c, cx, FL+4, 1, k, t, 1.05)
        elif t < T['lift']: kitty(c, 478, FL-22, 1, C_.c_up, t, 1.05, g=False); (sweat(c, 520, FL-230, t, 2) if t > T['freeze'] else None)
        elif t < ck-.25:
            h = w['a1h'], w['a2h']; mx, my = (h[0][0]+h[1][0])/2, (h[0][1]+h[1][1])/2; kitty(c, mx-10, my+90, -1, dict(C_.c_leap, eye=.55), t, .95, g=False)
        else: kitty(c, 440, FL+16, 1, nap(t) if on(t, T['done']-.2, T['again']) else dict(C_.c_push, ax=128, ay=-34) if on(t, T['again']+.4, T['bye']) else C_.c_sit, t, 1.05) if t < T['bye'] else kitty(c, lin(t, (T['bye'], 440), (T['bye']+.8, -160)), FL+16, -1, C_.c_walk(t), t, 1.05)
        if prt:                                              # ごほうびのケーキ
            k = back(prog(t, ck-.1, .2))*(1-prog(t, T['done']+.15, .15)); eaten = clamp((t-T['eat'])/(T['done']-T['eat'])); cxx, cy = 600, FL-170
            with at(c, cxx, FL, max(.01, k)): shadow(c, -150, 150, 0); rect(c, -140, -164, 280, 26, WOOD, r=9); [rect(c, d-11, -140, 22, 140, WOOD2) for d in (-108, 108)]
            c.save(); c.clipRect(skia.Rect.MakeLTRB(cxx-160, 0, cxx+150-290*eaten, 3000)); cake(c, cxx, cy, max(.01, k), 0, t); c.restore(); c.drawOval(skia.Rect.MakeLTRB(cxx-140*k, cy-8, cxx+140*k, cy+14), P(0xFFE9E3D8)) if eaten >= 1 else None
            if t > T['eat']: [circ(c, w['head'][0]-50+i*7+30*math.sin(t*20+i*2), w['head'][1]+40+((t*3+i*.3) % 1)*90, 7, 0xFFFFF6EA if i % 2 else 0xFFE8493A, 1-((t*3+i*.3) % 1)) for i in range(5)]
        dy_ = 400 if on(t, T['lift'], ck) else 620
        if sc > .02: disp(c, t, dy_) if sc > .98 else None
        if 0.02 < sc <= .98:
            with at(c, SX*(1-sc), (dy_+140)*(1-sc), sc): disp(c, t, dy_)
        mark(c, '!?', 900, 800, t, T['paw1']+.3, INK, .6, 150); mark(c, '?', 900, 800, t, T['look2'], INK, .7, 150); mark(c, '!', 880, 830, t, T['see']+.05, INK, .5, 150)
        if on(t, T['joy'], ck-.2): confetti(c, t, T['joy'], 60, 4, 200, 900)
        if t > T['shock']: mark(c, '!!!', 890, 800, t, T['shock'], HERO, .9, 150); 
ACT = [(0, lambda q: wk(-q*1.4, -1)), (T['on'], ps(-1, torso=4, head=6), .16, inout), (T['on']+.5, ps(-1, torso=-2, head=-14), .2, inout), (T['paw1']+.28, ps(-1, torso=-14, head=-14, a1=(60, 150), a2=(-60, -20)), .1, back), (T['look1']-.16, ps(-1, torso=26, head=34, a1=(10, 20), a2=(-10, 0)), .16, inout), (T['look2'], ps(-1, torso=0, head=-14, a1=(60, 176), a2=(-8, 0)), .2, inout), (T['off'], ps(-1, torso=0, head=-10, a1=(14, 20)), .2, inout),
    (T['paw2']+.25, ps(-1, torso=-10, head=-14, a1=(70, 160), a2=(-70, -30)), .1, back), (T['strip']-.02, ps(-1, torso=0, head=0, a1=(120, 178), a2=(-10, 0)), .1, out), (T['strip']+.15, ps(-1, torso=-4, a1=(-60, -90)), .1, out), (T['strip']+.32, ps(-1, torso=44, head=10, a1=(40, 20), a2=(30, 10), l1=(70, 10), l2=(-4, -4)), .12, out), (T['strip']+.58, ps(-1, torso=44, head=10, a1=(40, 20), a2=(30, 10), l1=(4, 4), l2=(70, 10)), .12, out), (T['strip']+.95, ps(-1, torso=0, head=-14, a1=(20, 60)), .16, inout),
    (T['paw3']+.28, ps(-1, torso=-14, head=-14, a1=(130, 210), a2=(-130, -210)), .1, back), (T['one'], lambda q: ps(-1, torso=-4+5*math.sin(q*9), head=-8, a1=(92+8*math.sin(q*11), 100), a2=(-92-8*math.sin(q*13), -100), l1=(74, -40), l2=(0, 0)), .16, inout), (T['one']+1.1, ps(-1, torso=6, head=20, a1=(10, 14)), .16, inout), (T['see'], ps(-1, torso=20, head=30, a1=(-20, 0), a2=(-40, -20)), .14, inout), (T['freeze']+.45, ps(-1, torso=2, head=10, a1=(-50, -140), a2=(-54, -140)), .2, inout),
    (T['lift']-.15, ps(-1, torso=52, head=-10, a1=(70, 60), a2=(60, 50), l1=(30, -10), l2=(-6, -20)), .14, inout), (T['lift']+.05, ps(-1, torso=-4, head=-20, a1=(150, 160), a2=(140, 150)), .16, back), (T['joy'], ps(-1, torso=-10, head=-10, a1=(150, 170), a2=(140, 160), l1=(20, -10), l2=(-14, -40)), .1, out), (T['cake']-.25, lambda q: wk(q*2, 1, .6), .1, inout), (T['cake']+.1, ps(-1, torso=-4, a1=(120, 160), a2=(110, 150)), .14, back), (T['eat']-.1, lambda q: ps(-1, torso=26+4*math.sin(q*20), head=10, a1=(50+26*math.sin(q*20), 130), a2=(50-26*math.sin(q*20), 130), l1=(16, 0), l2=(-10, -14)), .1, inout),
    (T['done'], ps(-1, torso=-16, head=-8, a1=(20, 70), a2=(10, 60)), .16, back), (T['done']+.35, lambda q: wk(-q*1.6, -1, .7), .1, inout), (T['again'], ps(-1, torso=2, head=-12), .14, inout), (T['shock'], ps(-1, torso=-18, head=-20, a1=(150, 205), a2=(-150, -205)), .1, back), (T['bye']-.05, lambda q: wk(q*2.2, 1, .8, torso=22, head=26), .16, inout)]
def sound(m):
    m.o = O
    m.M('comicalpizzicato', -O, T['see'], 0, 1., .05, .06); m.M('ukiukilalala', T['joy'], T['shock']-.02, 0, 1.05, .04, .06); m.steps(-.45, .4, .2, .2, .3); m.E(T['on']-.02, 'get_on_scale', .5); m.E(T['on']+.5, 'by_chance', .24)
    up_ = lambda a: (m.put(a, sweep(420, 980, .3), .16), m.E(a+.28, 'surprise', .32, .5)); dn = lambda a: m.put(a, sweep(900, 420, .14), .14)
    [up_(a) for a, b in PAWS]; [dn(b) for a, b in PAWS[:2]]; m.E(T['look2'], 'by_chance', .2); m.E(T['strip']+.12, 'swish1_1', .4, .3); m.E(T['strip']+.4, 'poyo', .3); m.E(T['strip']+.65, 'poyo', .3, pitch=1.2); m.E(T['one'], 'limp', .3, 1.0); m.E(T['see'], 'pop_into_head1', .4, .4); m.E(T['freeze'], 'cat_sweet_voice2', .4); m.E(T['freeze']+.05, 'clock_ticking', .3, .8, 0)
    m.E(T['lift'], 'poyo', .4); m.E(T['lift']+.12, 'cat5a', .3, .5); dn(T['lift']); m.E(T['joy'], 'fanfare1', .4, 1.2, fo=.3); m.E(T['joy'], 'party_popper1', .4); [m.E(T['joy']+.35+i*.4, 'stamp', .3, .2) for i in range(2)]; m.E(T['cake']-.05, 'sp_glock', .4); [m.E(T['eat']+i*.31, 'soft_serve_cone1', .4, .25, .1+.2*(i % 3)) for i in range(6)]; m.E(T['done'], 'swallowing', .5); m.steps(T['done']+.4, T['again'], .2, .2)
    m.E(T['again'], 'get_on_scale', .5); up_(T['again']+.4); m.E(T['shock'], 'gain_weight', .6, 1.3); m.E(T['shock']+.02, 'large_drum1', .24, .8); m.steps(T['bye'], T['bye']+.7, .2, .2, .3)
if __name__ == '__main__': main(paint, sound, DUR)
