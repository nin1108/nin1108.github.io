"""18. アイスクリーム: 落としたひと玉から始まるリレー"""
from kit import *
DUR = 19.6; kid = P_(KID, 'm', 6, scale=1.55); man = P_(HERO, scale=1.42); lady = P_(WIFE, 'w', scale=1.38); gran = P_(0xFFB0568F, 'f', 80, scale=1.34, old=.7); shopk = P_(0xFF3F8F8A, 'm', 45, scale=1.45)
T = dict(buy=.6, trip=1.8, fall=2.15, cry=2.9, give1=4.4, sad1=5.4, give2=6.5, sad2=7.4, give3=8.4, sad3=9.2, look=9.9, dog=10.6, share=11.4, truck=12.5, tray=13.4, got=14.4, cheer=15.2, bite=16.2, end=18.2)
PK, MT, VN, CH = 0xFFF39BB0, 0xFF9ADBC0, 0xFFFFF3D0, 0xFF8A5A3A
X = dict(kid=300, man=560, lady=820, gran=1090)
def cone(c, x, y, s=1., scoops=(PK, MT, VN), rot=0, bite=0):
    """(x, y) はコーンを握る所"""
    with at(c, x, y, s, rot):
        poly(c, [(-24, -40), (24, -40), (0, 46)], 0xFFE0A252); [poly(c, [(-16+i*14, -36), (-4+i*7, 20)], 0xFFB97A32, stroke=4, close=False) for i in range(3)]; rect(c, -28, -48, 56, 14, 0xFFC98A3C, r=6)
        for i, col in enumerate(scoops): circ(c, 0, -64-i*42, 31, mixc(col, INK, .08)); circ(c, -2, -67-i*42, 28, col); circ(c, -11, -77-i*42, 7, WHITE, .7)
def van(c, x, t, op=1):
    with at(c, x, FL+6, 1.): shadow(c, -300, 300, 6, 1.6); rect(c, -300, -560, 520, 500, 0xFFFDF6EA, r=30); rect(c, -300, -250, 520, 90, PK); poly(c, [(220, -430), (300, -300), (320, -60), (220, -60)], 0xFFFDF6EA); poly(c, [(232, -400), (282, -296), (232, -296)], 0xFFBFE3F2); rect(c, 220, -250, 96, 90, PK); rect(c, -240, -480, 330, 190, 0xFF5A3A30, r=10); [circ(c, d, -56, 56, INK) or circ(c, d, -56, 24, 0xFFC3CCD4) for d in (-180, 200)]; rect(c, -256, -296, 362, 22, 0xFFC3CCD4, r=6)
    for i in range(7): col = (0xFFE8493A, WHITE)[i % 2]; rect(c, x-256+i*52, FL-540, 52, 62, col); circ(c, x-230+i*52, FL-478, 26, col)
    cone(c, x-40, FL-600, 1.7, (PK, MT, VN), 6*math.sin(t*2))
def splat(c, x, y, k):
    if k > 0: c.drawOval(skia.Rect.MakeLTRB(x-74*k, y-13*k, x+74*k, y+15*k), P(PK)); circ(c, x-26*k, y-14*k, 28*k, MT); circ(c, x+24*k, y-10*k, 25*k, VN)
def give(c, a, b, t, t0, sc):
    """アイスが手から手へ"""
    k = inout(prog(t, t0, .35)); return lerp(a[0], b[0], k), lerp(a[1], b[1], k)-60*math.sin(math.pi*k)
def paint(c, t):
    v = camk(t, (0, (420, 1040, 1.12)), (T['trip'], (330, 1080, 1.3), .4), (T['give1']-.4, (430, 1060, 1.24), .5), (T['give2']-.5, (690, 1060, 1.24), .6), (T['give3']-.4, (950, 1060, 1.24), .6), (T['look']-.1, (1000, 1090, 1.24), .4), (T['truck'], (760, 1000, .92), .6), (T['tray']+.3, (700, 1040, 1.0), .5), (T['cheer'], (720, 1020, .98), .4), (T['end'], (420, 1040, 1.12), .8))
    with view(c, v, shake(t, (T['fall']+.18, 8))):
        outdoor(c, t, clouds=((100, 420, 1.3), (760, 330, 1.1), (1240, 520, 1.2), (440, 640, .8))); rect(c, -1500, GT, 4100, 1700, 0xFFD9CBB2); rect(c, -1500, GT, 4100, 12, 0xFFBBAE96); sun(c, 960, 360, 62, t)
        for x in (-160, 1420): tree(c, x, GT+10, .75, 'summer', t)
        vx = seg(t, (0, 150), (T['buy']+.5, 150), (T['trip']+.2, -560, lambda k: k*k)) if t < T['truck']-.3 else seg(t, (T['truck']-.3, 2100), (T['truck']+.5, 1270, out)) if t < T['end']-.2 else seg(t, (T['end']-.2, 1270), (T['end']+.1, 1700))
        if t > T['end']+.1: vx = lerp(-560, 150, out(prog(t, T['end']+.1, DUR-T['end']-.15)))
        # 店のおじさん (車の中)
        if -600 < vx < 2000: van(c, vx, t); c.save(); c.clipRect(skia.Rect.MakeXYWH(vx-240, FL-474, 330, 176)); front(c, vx-80, FL+160, shopk.col, .96, 'm', look=(1 if t < 5 else -1, .5), eye='happy' if t < T['trip'] or t > T['got'] else 'open', a1=(20, 40), a2=(20, 40), sh=False); c.restore()
        # 子ども
        kx = X['kid']+seg(t, (0, 60), (T['buy'], 60), (T['trip'], 0)); kp = A_(t, *KACT); wk_ = fig(c, kid, kx, FL+50, kp); kh = wk_['a1h']
        if t < T['trip']: 
            if t > T['buy']: cone(c, kh[0], kh[1]-6, 1., rot=0)
            else: q = prog(t, .15, .45); cone(c, lerp(vx-20, kh[0], q), lerp(FL-340, kh[1]-6, q), 1.)
        elif t < T['fall']+.2:
            q = prog(t, T['trip']+.1, .35); cone(c, kh[0], kh[1]-6, 1., (), 0); [circ(c, lerp(kh[0], 420+i*14, q), lerp(kh[1]-70-i*42, FL+76, q*q), 29, col) for i, col in enumerate((PK, MT, VN))]
        else: (cone(c, kh[0], kh[1]-6, 1., (), 20) if t < T['give1']+.2 else None)
        spl = back(prog(t, T['fall']+.16, .2))*(1-prog(t, T['end'], .3)); splat(c, 424, FL+80, spl)
        if on(t, T['cry'], T['give1']): [tear(c, wk_['head'][0]+d*(40+50*v_), wk_['head'][1]+10-80*v_*(1-v_)*2+50*v_, 1.3, 1-v_) for d, v_ in ((1, (t*1.9) % 1), (-1, (t*1.9+.5) % 1), (1, (t*1.9+.5) % 1))]
        mark(c, '!!', kx+30, 940, t, T['fall']+.05, INK, .6, 120)
        # 大人たち
        def grown(who, x, name, in_, ex=0):
            if t < in_-.8 or t > T['end']+.05: return None
            a = [k for k in GA[name]]; xx = x if t > in_ else lerp(x+420, x, prog(t, in_-.8, .8)); return fig(c, who, xx, FL+(26 if name != 'gran' else 40), A_(t, *a))
        wm = grown(man, X['man'], 'man', T['cry']+.7); wl = grown(lady, X['lady'], 'lady', T['sad1']+.4); wg = grown(gran, X['gran'], 'gran', T['sad2']+.3)
        def carry(w, k, col): h = w['a1h']; cone(c, h[0], h[1]-6, .95, col)
        CM, CL, CG = (CH, VN), (PK, VN), (MT, MT)
        new = t > T['got']; full = (PK, MT, VN)
        if wm:
            if t < T['give1']: carry(wm, 0, CM)
            elif not new: x_, y_ = give(c, wm['a1h'], kh, t, T['give1'], 1); cone(c, x_, y_-6, .95, CM)
        if wl and not new:
            if t < T['give2']: carry(wl, 0, CL)
            else: x_, y_ = give(c, wl['a1h'], wm['a1h'], t, T['give2'], 1); cone(c, x_, y_-6, .95, CL)
        if wg and not new:
            if t < T['give3']: carry(wg, 0, CG)
            else: x_, y_ = give(c, wg['a1h'], wl['a1h'], t, T['give3'], 1); cone(c, x_, y_-6, .95, CG)
        for a, w in ((T['give1'], wk_), (T['give2'], wm), (T['give3'], wl)):
            if w and on(t, a+.3, a+1.5): hearts(c, w['head'][0], w['head'][1]-70, t, a+.3, a+1., .2, 80)
        for a, w in ((T['sad1'], wm), (T['sad2'], wl), (T['sad3'], wg)):
            if w: mark(c, '…', w['head'][0]+10, w['head'][1]-90, t, a+.05, INK, .75, 120)
        # 犬は落ちたアイスをぺろり
        if t > T['look']+.2 and t < T['end']+.05:
            dx = seg(t, (T['look']+.2, 640), (T['dog'], 1290)) if t < T['share']+2 else 1290; dx = dx if t < T['truck']-.4 else seg(t, (T['truck']-.4, 1290), (T['truck'], 640)); dg = 'run' if t < T['dog'] else 'sit'; f = 1 if t < T['dog'] else -1; dog(c, dx if t < T['truck']-.4 else dx, FL+110, f if t < T['truck'] else 1, t, dg if t < T['truck']-.4 or t > T['truck'] else 'run', 1.1, 2)
            if t < T['truck']-.4: 
                mxx, myy = (dx+130, FL-68) if dg == 'run' else (dx-160, FL-100); cone(c, mxx, myy, .8, (PK,), 0)
            if on(t, T['share'], T['truck']-.4): hearts(c, 1180, FL-340, t, T['share'], T['truck']-.4, .2, 90)
        # 車からみんなの分
        if t > T['tray'] and t < T['end']:
            for i, (n, w) in enumerate((('kid', wk_), ('man', wm), ('lady', wl), ('gran', wg))):
                a = T['tray']+i*.2; q = inout(prog(t, a, .5)); h = w['a1h']; hx, hy = lerp(1190, h[0], q), lerp(FL-330, h[1]-6, q)-420*math.sin(math.pi*q)*(.6+.1*i); b = int(clamp((t-T['bite'])/.45, 0, 2)); cone(c, hx, hy, 1.05, full[:3-b] if t > a else full, 360*q*(q < 1))
        if on(t, T['cheer'], T['bite']+.2): confetti(c, t, T['cheer'], 60, 5, 200, 700, -200, 1500, 2.5); lines(c, 700, 700, 18, 260, 330, GOLD, back(prog(t, T['cheer'], .15)), 180, 360, 12)
        if on(t, T['truck']-.1, T['tray']): [note(c, vx-260-i*70, 640-60*((t*1.2+i*.4) % 1), 1.5, 1-((t*1.2+i*.4) % 1), 0xFFE8493A) for i in range(3)]
    shut(c, t, T['end']+.05, .8, 540, 960)
LICK = lambda f: (lambda q: ps(f, torso=4, head=8+5*math.sin(q*9), a1=(76, 140), a2=(-8, 6)))
HOLDI = lambda f=1: ps(f, torso=0, a1=(50, 104), a2=(-8, 4))
SAD = lambda f: ps(f, torso=14, head=26, a1=(14, 10), a2=(-4, 0))
JOY = lambda f: ps(f, torso=-8, head=-6, a1=(140, 164), a2=(-130, -160), l1=(14, 0), l2=(-14, -16))
KACT = [(0, ps(1, torso=-4, head=-10, a1=(130, 150))), (T['buy'], ps(1, torso=0, a1=(60, 110)), .2, inout), (T['buy']+.3, lambda q: wk(q*2.4, 1, .8, a1=(60, 110)), .15, inout), (T['trip'], ps(1, torso=30, head=-10, a1=(96, 100), a2=(-80, -60), l1=(50, 10), l2=(-40, -70)), .1, out), (T['fall']+.15, ps(1, torso=8, head=20, a1=(60, 70), a2=(-10, 0)), .15, inout), (T['cry'], lambda q: ps(1, torso=-6, head=-14+3*math.sin(q*22), a1=(20, 40), a2=(-20, -10)), .2, inout), (T['give1']-.2, ps(1, torso=0, head=-14, a1=(70, 96)), .2, inout), (T['give1']+.45, JOY(1), .15, back), (T['give1']+1., LICK(1), .25, inout), (T['tray'], ps(1, torso=-4, head=-20, a1=(120, 160)), .2, inout), (T['cheer'], JOY(1), .12, back), (T['bite'], LICK(1), .25, inout), (T['end'], ps(1, torso=-4, head=-10, a1=(130, 150)), .5, inout)]
GA = dict(man=[(0, lambda q: wk(-q*2, -1, .8, a1=(50, 104))), (T['cry']+.7, LICK(-1), .15, inout), (T['give1']-.7, ps(-1, torso=-8, head=4, a1=(40, 104), a2=(-20, 0)), .15, back), (T['give1']-.1, ps(-1, torso=26, head=6, a1=(70, 70), a2=(-10, 0)), .2, inout), (T['give1']+.5, ps(-1, torso=-2, a1=(130, 160)), .2, back), (T['sad1'], SAD(-1), .3, inout), (T['give2']-.1, ps(1, torso=-4, head=-4, a1=(60, 100), a2=(-10, 0)), .15, back), (T['give2']+.4, JOY(1), .15, back), (T['give2']+1., LICK(1), .2, inout), (T['tray'], ps(1, torso=-4, head=-20, a1=(120, 160)), .2, inout), (T['cheer'], JOY(1), .12, back), (T['bite'], LICK(1), .25, inout)],
    lady=[(0, lambda q: wk(-q*2, -1, .8, a1=(50, 104))), (T['sad1']+.4, ps(-1, torso=-4, a1=(50, 104)), .15, inout), (T['give2']-.1, ps(-1, torso=8, a1=(72, 80)), .2, inout), (T['give2']+.5, ps(-1, torso=-2, a1=(130, 160)), .2, back), (T['sad2'], SAD(-1), .3, inout), (T['give3']-.1, ps(1, torso=-4, head=-4, a1=(60, 100), a2=(-10, 0)), .15, back), (T['give3']+.4, JOY(1), .15, back), (T['give3']+1., LICK(1), .2, inout), (T['tray'], ps(1, torso=-4, head=-20, a1=(120, 160)), .2, inout), (T['cheer'], JOY(1), .12, back), (T['bite'], LICK(1), .25, inout)],
    gran=[(0, lambda q: wk(-q*2, -1, .7, a1=(50, 104))), (T['sad2']+.3, ps(-1, torso=0, a1=(50, 104)), .15, inout), (T['give3']-.1, ps(-1, torso=6, a1=(80, 90)), .2, inout), (T['give3']+.5, ps(-1, torso=-2, a1=(120, 150)), .2, back), (T['sad3'], SAD(-1), .3, inout), (T['dog']-.1, ps(1, torso=6, head=10, a1=(40, 60)), .2, inout), (T['share'], lambda q: ps(1, torso=16, head=10, a1=(56+8*math.sin(q*12), 40)), .15, back), (T['truck']-.2, ps(1, torso=-6, head=-16, a1=(60, 110)), .15, back), (T['tray'], ps(1, torso=-4, head=-20, a1=(110, 150)), .2, inout), (T['cheer'], JOY(1), .12, back), (T['bite'], LICK(1), .25, inout)])
def sound(m):
    m.M('sanjinooyatsu', 0, T['trip'], 2, 1., .1, .03); m.M('hidamari', T['give1']-.3, T['truck']-.2, 0, .95, .3, .2); m.M('sanjinooyatsu', T['truck'], DUR, 20, 1.1, .1, .3)
    m.E(0, 'school_ground_kids', .08, 6, 3, fi=.3, fo=.6); m.E(T['buy']-.05, 'sp_glock', .4); m.steps(T['buy']+.3, T['trip'], .2, .16); m.E(T['trip'], 'poka', .3); m.put(T['trip']+.1, sweep(1200, 400, .35), .14); m.E(T['fall']+.16, 'poyo', .4, pitch=.6); m.E(T['fall']+.18, 'splash_water', .16, .2); m.E(T['fall']+.05, 'surprise', .3, .5); m.E(T['cry'], 'sniffle', .4); m.E(T['cry']+.7, 'sniffle', .4, pitch=1.15)
    for a, p in ((T['give1'], 1.), (T['give2'], 1.12), (T['give3'], 1.25)): m.E(a+.3, 'sp_glock', .4, pitch=p); m.E(a+.32, 'poyo', .24, pitch=p)
    for a in (T['sad1'], T['sad2'], T['sad3']): m.E(a, 'loser', .2, .6, fo=.2)
    m.E(T['look']+.3, 'maltese_dog6', .3, .5); m.E(T['dog'], 'maltese_dog1', .34, pan=.2); m.E(T['share'], 'sp_celesta', .36); m.E(T['truck']-.3, 'honking1', .24, .5); m.E(T['truck']-.1, 'car_pass_by', .3, .8, fi=.1, fo=.2); [m.E(T['tray']+i*.2, 'swish1_1', .24, .25) for i in range(4)]; [m.E(T['tray']+.48+i*.2, 'poyo', .3, pitch=1+.12*i) for i in range(4)]; m.E(T['cheer'], 'cheers2', .4, 1., fo=.3); m.E(T['cheer'], 'party_popper1', .4); [m.E(T['bite']+i*.45, 'soft_serve_cone1', .34, .25, .1+.2*i) for i in range(3)]
if __name__ == '__main__': main(paint, sound, DUR)
