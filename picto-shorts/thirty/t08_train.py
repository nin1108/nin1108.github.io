"""8. 電車の席: 両どなりが寝てしまった"""
from kit import *
DUR = 19.4; Y = FL+6; SEAT = [150, 345, 540, 735, 930]
T = dict(l1=1.0, w1=1.5, r1=2.5, stop=3.9, bub=4.3, try_=4.9, shutd=6.0, kid=6.9, big=8.0, cat=9.1, sleep=10.2, night=10.8, last=12.6, wake=13.3, leave=13.9, fall=15.0, man=15.9, pat=16.6, sit=17.4, end=18.6)
def speed(t): return seg(t, (0, 1), (T['stop']-.9, 1), (T['stop'], 0, out), (T['shutd']+.3, 0), (T['shutd']+1.2, 1), (T['last']-.9, 1), (T['last'], 0, out), (T['sit']+.4, 0), (DUR-.3, 1))
_g = np.cumsum([speed(i/60) for i in range(int(DUR*60)+3)])/60
def pos(t): return float(np.interp(t, np.arange(len(_g))/60, _g))
def nite(t): return inout(prog(t, T['night'], 1.0))*(1-inout(prog(t, T['end']-.2, .8)))
def outside(c, t):
    n = nite(t); p = pos(t)*1500; sky = mixc(0xFFA9DCF2, 0xFF1B2450, n); grad(c, 200, 1000, sky, mixc(0xFFF3FAFA, 0xFF4A5590, n), -200, 1300)
    r = random.Random(5)
    for i in range(12): w, h = r.uniform(130, 230), r.uniform(120, 330); x = (i*230-p*.5) % 2760-400; rect(c, x, 860-h, w, 300, mixc(0xFFB7CBD8, 0xFF2C3768, n)); [rect(c, x+20+a*40, 880-h+b*50, 16, 22, 0xFFF6D98A, a=n) for a in range(int(w//46)) for b in range(int(h//60)) if (a*3+b*5+i) % 3]
    [circ(c, (i*170-p*1.0) % 2040-300, 890, 76, mixc(0xFF7DB86A, 0xFF27405A, n)) for i in range(12)]; rect(c, -200, 890, 1500, 120, mixc(0xFF9CCB7C, 0xFF2A3A55, n))
    if speed(t) > .3: [rect(c, (i*420-p*2.4) % 2520-300, 400, 18, 600, mixc(0xFF8E9AA6, 0xFF1C2248, n), a=.8) for i in range(6)]
    for a, b in ((T['stop']-.9, T['shutd']+1.4), (T['last']-.9, DUR)):              # 駅のホーム
        if a < t < b: q = pos(t)-pos(a if a == T['last']-.9 else T['stop']); ref = pos(T['stop'] if a < 6 else T['last']); dx = -(pos(t)-ref)*1500; rect(c, -900+dx, 800, 2900, 200, mixc(0xFFD8DCE0, 0xFF6A7090, n)); rect(c, -900+dx, 800, 2900, 16, GOLD); rect(c, 420+dx, 480, 240, 130, WHITE, r=16); (home(c, 540+dx, 548, .62) if a < 6 else moon_(c, 540+dx, 545)); [rect(c, x+dx, 420, 20, 400, 0xFF8E9AA6) for x in (-60, 1120)]
def home(c, x, y, s=1.):
    with at(c, x, y, s): poly(c, [(-86, -6), (0, -84), (86, -6)], 0xFFE8493A); rect(c, -60, -8, 120, 84, 0xFFF3D27A); rect(c, -18, 22, 36, 54, WOOD2)
def moon_(c, x, y): circ(c, x, y, 40, 0xFFF3C648); circ(c, x+20, y-10, 36, WHITE)
def car(c, t):
    n = nite(t); wall = mixc(0xFFE9EDE6, 0xFFD6DAE0, n); q = skia.Path(); q.addRect(skia.Rect.MakeLTRB(-600, -600, 1700, GT)); [q.addRoundRect(skia.Rect.MakeXYWH(x, 440, 440, 400), 40, 40) for x in (-600, -140, 320, 780)]; q.setFillType(skia.PathFillType.kEvenOdd); c.drawPath(q, P(wall))
    [rect(c, x, 440, 440, 400, 0xFFB4C0CC, r=40, stroke=14) for x in (-600, -140, 320, 780)]; rect(c, -600, GT, 2300, 1200, mixc(0xFFB9B3A6, 0xFF8E8C94, n)); rect(c, -600, GT, 2300, 12, 0xFF8E8A80); sw = 8*math.sin(t*2.6)*speed(t); poly(c, [(-600, 300), (1700, 300)], 0xFF8E9AA6, stroke=16, close=False)
    for i in range(8):
        with at(c, -90+i*180, 300, 1, sw*(1+.1*(i % 3))): poly(c, [(0, 0), (0, 84)], 0xFFF1EEE8, stroke=12, close=False); circ(c, 0, 118, 34, WHITE, 1, 13)
    rect(c, 10, FL-430, 1060, 190, 0xFF3F7F8A, r=30); rect(c, 0, FL-262, 1080, 74, 0xFF4F97A2, r=24); rect(c, 20, FL-190, 1040, 170, 0xFF8E9AA6, r=10); [rect(c, x, FL-560, 18, 540, 0xFFC3CCD4, r=9) for x in (-10, 1072)]
def paint(c, t):
    v = camk(t, (0, (540, 1040, 1.12)), (T['w1'], (520, 1060, 1.34), .5), (T['r1'], (540, 1050, 1.3), .4), (T['stop']-.2, (540, 1000, 1.08), .5), (T['kid'], (540, 1030, 1.16), .4), (T['sleep']-.1, (540, 1070, 1.36), .5), (T['night'], (540, 1000, 1.06), .8), (T['wake'], (540, 1010, 1.06), .1), (T['fall'], (540, 1060, 1.16), .4), (T['end'], (540, 1040, 1.12), .5)); bob = 3*math.sin(t*19)*speed(t)
    with view(c, v, shake(t, (T['wake'], 14), (T['fall']+.2, 10))):
        outside(c, t); car(c, t); up_ = t > T['wake']; nod = lambda a, i: 5*math.sin((t-a)*3+i)
        Z = lambda p, dx=10: zz(c, p['head'][0]+dx, p['head'][1]-60, t+p['head'][0]*.003, INK, .8)
        # 乗客。寝ると、となりへ倒れてくる
        Lk = lambda a, d=.35: back(prog(t, a, d), 1.4)
        woke = lambda i: t >= T['wake']+i*.03
        gone = lambda i: max(0, t-T['leave']-i*.12)
        def rider(i, col, kind, s, a, tilt, sleepx, old=0):
            """a: 眠る時刻, tilt: 寄りかかる角度"""
            g = gone(i); x = SEAT[i]
            if not woke(i):
                k = Lk(a); q = clamp((t-a+1.0)/1.0) if t < a else 1; droop = 8*abs(math.sin((t-a)*5))*q if t < a else 0; return front(c, x+sleepx*k, Y+bob, col, s, kind, sit=True, lean=tilt*k, head=tilt*.7*k+droop, a1=(14, -40), a2=(14, -40), eye='sleep' if t > a-.7 else 'open', old=old, sh=True)
            if g <= 0: return front(c, x, Y-hop(t, T['wake']+i*.03, .3, 60), col, s, kind, sit=True, a1=(120, 170) if t < T['wake']+.4 else (12, 8), a2=(120, 170) if t < T['wake']+.4 else (12, 8), eye='wide', old=old)
            d = -1 if i < 2 else 1; xx = x+d*g*700
            if -200 < xx < 1300: fig(c, P_(col, 'f' if kind == 'f' else kind, 30 if s > .8 else 7, scale=1.4*s if s > .8 else 1.6, old=old), xx, Y+20, rn(rx(xx, P_(col))*d, d))
        a0 = rider(0, KID, 'm', .74, T['kid']+.0, 26, 60)
        if t < T['kid']+.4 or up_: pass
        big = rider(4, 0xFF6B5AA8, 'm', 1.12, T['big'], -20, -40)
        lady = rider(1, WIFE, 'w', 1., T['w1'], 24, 34); mn = rider(3, DAD, 'm', 1.04, T['r1']+.4, -24, -34)
        # 主人公
        if t < T['fall']:
            slp = t > T['sleep']; tr = 2.5*math.sin(t*40) if on(t, T['try_'], T['shutd']) else 0; pulse_ = pulse(t, T['try_'], T['try_']+.45, .15, .2)+pulse(t, T['try_']+.5, T['try_']+.95, .15, .2); sq = 1-.05*Lk(T['big'])*(not slp) if t < T['wake'] else 1; w = front(c, SEAT[2]+tr, Y+bob-26*pulse_, HERO, 1.06, 'm', sit=True, sq=sq, head=6*math.sin(t*2) if slp else 0, look=(-1, 0) if on(t, T['w1'], T['r1']+.3) or on(t, T['kid'], T['big']) else (1, 0) if on(t, T['r1']+.3, T['stop']) or on(t, T['big'], T['cat']) else (0, -1) if on(t, T['stop'], T['shutd']+.6) else (0, 1) if on(t, T['cat'], T['sleep']) else (math.sin(t*1.5), 0), eye='sleep' if slp else 'wide' if t > T['w1'] and t < T['w1']+1 or on(t, T['stop'], T['shutd']+.5) else 'half' if t > T['shutd']+.5 else 'open', a1=(16, -44), a2=(16, -44))
            if on(t, T['w1']+.1, T['sleep']) : sweat(c, *w['head'], t, 1 if t < T['stop'] else 3)
            if slp: Z(w, 0)
            k = pulse(t, T['bub'], T['shutd']+.3)
            if k > .02:
                with bub(c, 330, 690, k, w['head'][0], w['head'][1]-60, 170, 120): home(c, 0, 0, .92)
            if on(t, T['shutd']+.35, T['kid']): tear(c, w['head'][0]+20, w['head'][1]+30+40*((t*1.4) % 1), 1.2, 1-((t*1.4) % 1))
        else:                                                  # 支えがなくなって横に倒れる
            k = out(prog(t, T['fall'], .25)); k = k if k < 1 else 1; lean = 86*k; fx = SEAT[2]-150*k; w = front(c, fx, Y, HERO, 1.06, 'm', sit=True, lean=lean, head=-4*k, eye='sleep', a1=(16, -44), a2=(16, -44)); zz(c, w['head'][0]+10, w['head'][1]-70, t, INK, .9)
        if t < T['wake']:
            for p, a in ((lady, T['w1']), (mn, T['r1']+.4), (a0, T['kid']+.2), (big, T['big']+.2)): Z(p) if t > a+.2 else None
        # ひざの上のネコ
        if T['cat']-.9 < t < T['wake']: x = seg(t, (T['cat']-.9, -160), (T['cat'], 430)); q = prog(t, T['cat'], .35); kitty(c, lerp(x, 545, q), lerp(FL+70, FL-200+bob, q)-160*math.sin(math.pi*q), 1, C_.c_walk(t) if t < T['cat'] else C_.c_leap if q < 1 else nap(t), t, .9, g=False if q else None)
        elif on(t, T['wake'], T['wake']+1.2): u = t-T['wake']; kitty(c, 545+u*900, FL+70-(300*(1-prog(u, 0, .3))), 1, C_.c_down if u < .3 else C_.c_walk(t), t, .9, g=FL+70)
        # 駅員さん
        if t > T['man']:
            st = P_(0xFF2F6E8E, 'm', 40, scale=1.45, acc=('cap',)); sx = seg(t, (T['man'], 1250), (T['pat']-.1, 900), (T['sit'], 900), (T['sit']+.25, 790))
            if t < T['sit']+.25: h = None; fig(c, st, sx, Y+30, A_(t, (0, lambda q: wk(-q*1.6, -1)), (T['pat']-.1, lambda q: ps(-1, torso=26, head=6, a1=(76+14*abs(math.sin(q*9)), 66), a2=(10, 30)), .15, inout), (T['sit']-.25, ps(-1, torso=0, head=8, a1=(20, 40)), .15, inout), (T['sit'], ps(-1, torso=-4, a1=(20, 60), **SIT_), .2, inout)))
            else: k = Lk(T['sit']+.55); p = front(c, 800-40*k, Y+bob, 0xFF2F6E8E, 1.06, 'm', sit=True, lean=-14*k, head=-12*k, eye='sleep' if t > T['sit']+.4 else 'open', a1=(14, -40), a2=(14, -40)); c.drawArc(skia.Rect.MakeLTRB(p['head'][0]-56, p['head'][1]-60, p['head'][0]+56, p['head'][1]+40), 180-12*k, 180, True, P(INK)); (Z(p) if t > T['sit']+.7 else None)
        if on(t, T['wake']-.0, T['wake']+.7): bell(c, 540, 560, t, T['wake'], .65, 1.1)
        if t < T['stop']+99: dim(c, .16*nite(t))
    shut(c, t, DUR, .7, 540, 1100); shut(c, t, 0, .7, 540, 1100)
def sound(m):
    for a, b in ((0, T['stop']-.1), (T['shutd']+.5, T['last']-.1)): m.E(a, 'on_train1', .26, b-a, 4 if a == 0 else 12, fi=.4, fo=.5, loop=True)
    m.M('nichinichikorekoujitsu', 0, T['stop']-.1, 1, .9, .1, .2); m.M('hinatabokko', T['kid']-.2, T['wake']-.05, 0, .9, .2, .06); m.M('dozikkomarch', T['wake']+.2, T['fall'], 0, .9, .05, .1); m.M('hinatabokko', T['fall']+.4, DUR, 0, .95, .2, .5)
    m.E(T['w1'], 'poyo', .3); m.E(T['w1']+.3, 'snoring', .2, .8); m.E(T['w1']+.05, 'heartbeats', .3, 1., 0); m.E(T['r1']+.4, 'poyo', .34, pitch=.8); m.E(T['r1']+.6, 'snoring', .24, .8, pan=.3)
    m.E(T['stop'], 'dinner_chime', .3, 1.1, fo=.2); m.E(T['bub'], 'pop_into_head1', .3, .5); m.E(T['try_'], 'limp', .3, .45); m.E(T['try_']+.5, 'limp', .3, .45); m.E(T['shutd']-.1, 'auto_door', .4, .8, fo=.2); m.E(T['shutd']+.35, 'loser', .24, .8, fo=.2)
    m.E(T['kid'], 'poyo', .3, pitch=1.5); m.E(T['big'], 'poyo', .4, pitch=.6); m.E(T['big']+.3, 'snoring', .3, .8); m.E(T['cat']+.3, 'poyo', .3, pitch=1.3); m.E(T['cat'], 'cat3a', .24); m.E(T['sleep']+.2, 'snoring', .26, .9); m.E(T['night']+1., 'snoring', .22, .8)
    m.E(T['wake'], 'alarm_clock_ring', .6, .6, 1, fo=.05); m.E(T['wake']+.03, 'surprise', .4, .6); m.E(T['leave'], 'start_running', .4, 1.0, fo=.3); m.E(T['fall']+.2, 'put_large_bag', .6); m.E(T['fall']+.6, 'snoring', .24, .9); m.steps(T['man'], T['pat']-.1, .3, .22, .3); [m.E(T['pat']+.05+i*.35, 'poka', .14) for i in range(2)]; m.E(T['sit']+.05, 'put_large_bag', .3); m.E(T['sit']+.6, 'poyo', .3); m.E(T['sit']+.9, 'snoring', .24, .9, pan=.2)
if __name__ == '__main__': main(paint, sound, DUR)
