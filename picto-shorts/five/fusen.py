"""5. 風船: 木に引っかかった風船を、みんなの肩車で取りに行く"""
from common import *
DUR = 20.2; k_ = 1.0
child, dad = P_(0xFFF0A92E, 'm', 5, scale=1.22), P_(DAD, scale=k_); run_ = P_(0xFF5FA052, 'm', 30, scale=k_); biz = P_(0xFF6B5AA8, 'm', 40, scale=k_, acc=('tie',)); gran = P_(0xFFD6588C, 'f', 80, scale=1.05, old=.55)
HT = lambda w: w.s*S*(1.72*2+2.35+.24+.42)               # 肩の高さ
TOP = FL-HT(gran)*.97-HT(biz)-HT(run_)-HT(dad)-HT(child)    # 塔のてっぺんで子どもの肩が来る高さ
RED = 0xFFE8432F; TX = 700; BR = (455, TOP-300)              # 木の幹、枝先 (風船が止まる場所)
T = dict(go=.75, stuck=1.75, cry=2.0, jump=2.5, sh=3.7, r=4.7, b=5.6, g=6.6, up=7.4, near=8.4, cat=8.9, get=9.7, wob=10.4, fall=11.0, land=11.55, gather=12.7, cheer=13.1, bye=15.0, walk=16.2, end=18.9)
def balloon(c, x, y, t, hand=None, s=1.):
    sw = math.sin(t*2.4)*6
    if hand: q = skia.Path(); q.moveTo(x, y+78*s); q.quadTo(x+14+sw, (y+78*s+hand[1])/2, *hand); c.drawPath(q, P(INK, stroke=4))
    else: q = skia.Path(); q.moveTo(x, y+78*s); q.cubicTo(x+20+sw*2, y+130*s, x-22+sw*2, y+180*s, x+sw*2, y+230*s); c.drawPath(q, P(INK, stroke=4))
    with at(c, x, y, s, sw*.5): c.drawOval(skia.Rect.MakeLTRB(-60, -74, 60, 70), P(RED)); poly(c, [(-11, 82), (11, 82), (0, 66)], RED); c.drawOval(skia.Rect.MakeLTRB(-36, -50, -12, -14), P(WHITE, .6))
def park(c, t, ev=0):
    top = mixc(0xFF8FD0EE, 0xFFF59A5C, ev); grad(c, -900, GT, top, mixc(0xFFF1FAF4, 0xFFFFE2A6, ev)); c.drawRect(skia.Rect.MakeLTRB(-900, -3000, 2000, -895), P(top)); [cloud_(c, x+(34 if x < 600 else -26)*math.sin(t*2*math.pi/DUR), y, s, mixc(WHITE, 0xFFFFD2A8, ev)) for x, y, s in ((120, 760, 1.2), (900, 560, 1.1), (60, 180, 1.5), (980, -120, 1.2), (140, -520, 1.4), (700, -1000, 1.6), (-300, -200, 1.6), (1400, 300, 1.7))]
    gr = mixc(0xFF8CC56A, 0xFF9A9A56, ev); [c.drawOval(skia.Rect.MakeLTRB(x0, y0, x1, 2000), P(mixc(gr, WHITE, w))) for x0, y0, x1, w in ((-900, 1210, 700, .3), (300, 1240, 2000, .2))]; ground(c, gr)
    bark = 0xFF7A5640; X = TX+170; Y = BR[1]; q = skia.Path(); q.moveTo(X-120, FL+6); q.quadTo(X-56, 900, X-46, Y+190); q.lineTo(X+46, Y+190); q.quadTo(X+60, 900, X+136, FL+6); q.close(); c.drawPath(q, P(bark)); shadow(c, X-150, X+170, FL+4, 1.5)
    for yy, l, d in ((900, 210, 1), (520, -190, -1), (330, 200, 1)): capsule(c, (X, yy), (X+l, yy-110), 24, 9, P(bark)); [circ(c, X+l+d*i*30, yy-130-i*22, 66-i*12, 0xFF66B06A if i % 2 else 0xFF4E9A57) for i in range(3)]
    capsule(c, (X, Y+330), (BR[0]+30, Y+180), 36, 11, P(bark)); capsule(c, (X, Y+270), (X+230, Y+60), 34, 14, P(bark))
    for lay, col in enumerate((0xFF4E9A57, 0xFF66B06A, 0xFF85C585)):
        for dx, dy, r in ((60, 420, 190), (230, 500, 180), (-90, 330, 150), (120, 220, 170), (290, 330, 160)): circ(c, X+dx-lay*20, Y-440+dy-lay*22, r*(1-.2*lay), mixc(col, 0xFFB08A3C, ev*.35))
def paint(c, t):
    ev = inout(prog(t, 13.6, 1.8))*(1-prog(t, 17.4, .9)); shk = sum(m*math.exp(-(t-a)*8)*math.cos((t-a)*60) for a, m in ((T['land'], 34),) if t > a)
    # カメラ: 低い所 → 風船を追って上へ → 戻る → 塔が伸びるにつれて引く → てっぺんに寄る → 落下を追う
    low, wide = (470, 1130, 1.3), (520, 560, .66); g_ = lambda k: (480, FL-560/k, k)
    keys = [(0, low, 0), (T['go']+.15, (500, BR[1]+330, 1.15), .95), (2.15, low, .4), (T['sh']+.45, g_(.98), .5), (T['r']+.35, g_(.86), .4), (T['b']+.35, g_(.74), .4), (T['g']+.35, g_(.64), .5), (T['near']-.35, (480, BR[1]+330, 1.3), .6), (T['fall']+.05, (480, FL-400, 1.0), .55), (T['gather']-.1, (540, 1140, 1.12), .4), (T['walk']-.4, low, .8)]
    cur = keys[0][1]
    for a, v, d in keys[1:]:
        if t < a: break
        cur = tuple(lerp(p, q, inout(prog(t, a, d))) for p, q in zip(cur, v))
    with cam(c, cur[0], cur[1]+shk, cur[2]):
        park(c, t, ev); lx = 330
        # ネコは枝の上
        reach = T['cat'] <= t < T['get']+.1; cx, cy = BR[0]+190, BR[1]+166
        if t < T['fall']+.3 or t > T['walk']: cat(c, cx, cy, -1, dict(nk.c_paw, ax=128, ay=-40) if reach else nk.c_smug if 5 < t < 8 else nk.c_sit, t, .95, g=False)
        loop_ = t >= T['walk']
        # 風船の位置
        tw = t-DUR if loop_ else t; home_x = 330; kid0 = FL-300
        kidw = None; held = t < T['go'] or t >= T['get']
        # 塔の段
        lv = [(gran, T['g']), (biz, T['b']), (run_, T['r']), (dad, 0)]; base_ = FL; tower = T['sh'] <= t < T['fall']
        sway = math.sin(t*2.6)*(5+3*(t > T['r'])+4*(t > T['g'])+18*prog(t, T['wob'], .5)); 
        if tower:
            act = [(w, a) for w, a in lv if t >= a+.32]; order = act; y = FL; pos = []; n_ = len(order)
            tot = sum(HT(w) for w, a in order); 
            for i, (w, a) in enumerate(order):
                just = max((a2 for _, a2 in order if a2 > 0), default=T['sh']); pop = 0; f_ = (FL-y)/900; x = lx+sway*f_*f_*3; pos.append((w, x, y)); y -= HT(w)*(1 if w is not gran else .97)
            kx, ky = lx+sway*((FL-y)/900)**2*3, y
            st = dict(l1=(6, 1), l2=(-6, -2))
            for i, (w, x, yy) in enumerate(pos):
                bottom = i == 0; tr = math.sin(t*31+i)*(1.4+(i == 0)*1.2)
                fig(c, w, x, yy, ps(1, torso=(-3 if w is not gran else -11)+sway*.05+tr*.4, head=-8, a1=(104, 172+tr), a2=(84, 168-tr), **(st if not bottom else dict(l1=(18, 4+tr), l2=(-18, -10-tr)))), g=None if bottom else False)
                if bottom and i == 0 and t > T['sh']+.4: sweat(c, x, yy-HT(w)-60, t, 3)
            tgt = (BR[0]+4, BR[1]+205); stretch = t > T['near']-.2; hx, hy = tgt if stretch else (kx+80, ky-230)
            got = t >= T['get']; kp = ps(1, torso=2, head=-16, a1=(150, 168), a2=(-20, 10), l1=(8, 2), l2=(-8, -4)) if not stretch else ps(1, torso=6, head=-18, h1=lh(child, kx, ky, hx-20, hy+10+8*math.sin(t*17)*(t < T['get'])), a2=(-40, -20), l1=(6, 2), l2=(-10, -4)) if not got else ps(1, torso=-4, head=-12, a1=(150, 170), a2=(-150, -170), l1=(8, 2), l2=(-8, -4)); kidw = fig(c, child, kx, ky, kp, g=False)
        # 風船
        if t < T['go']: pass
        elif t < T['stuck']: k = prog(t, T['go'], 1.0); bx, by = lerp(home_x+50, BR[0], inout(k))+26*math.sin(k*9)*(1-k), lerp(kid0-220, BR[1]-10, k); balloon(c, bx, by, t)
        elif t < T['get']: k = back(prog(t, T['cat']+.15, .4)) if reach else 0; balloon(c, BR[0]-26*k, BR[1]-10+math.sin(t*1.8)*4+20*k, t)
        # 登場する人たち
        def arrive(w, a, x0, x1=lx+250):
            if a-.75 <= t < a+.32:
                x = lin(t, (a-.75, x0), (a-.1, x1)); d = 1 if x1 > x0 else -1; fig(c, w, x, FL, rn(rx(x, w)*d, d) if t < a-.1 and w is not gran else wk(wx(x, w)*d*1.4, d) if t < a-.1 else ps(-1, torso=-4, head=-26, a1=(60, 150), a2=(-54, 30)))
                mark(c, '!', x, FL-HT(w)-190, t, a-.12, w.col, .4, 120)
        arrive(run_, T['r'], 1150); arrive(biz, T['b'], 1250); arrive(gran, T['g'], 1350)
        for a in (T['sh'], T['r'], T['b'], T['g']):
            v = prog(t, a+.3, .3); 
            if 0 < v < 1: [circ(c, lx+s*(80+90*v), FL-14-30*v, 30*(1-v)+4, WHITE, .8) for s in (-1, 1)]
        # 手前のふたり (はじめと終わり)
        if t < T['sh'] or loop_:
            u = tw; wv = math.sin(u*11)
            if loop_ and t < T['end']-.8: kx_, dx_ = lin(t, (T['walk'], 640), (T['end']-.9, home_x)), lin(t, (T['walk'], 760), (T['end']-.9, 215)); kpp, dp = wk(-wx(kx_, child), -1, 1, a1=(130, 160)), wk(-wx(dx_, dad), -1, .8)
            else:
                kx_, dx_ = home_x, 215; kpp = Play((-9, lambda q: ps(1, torso=-2, a1=(120+10*math.sin(q*11), 160+16*math.sin(q*11)), a2=(-10, 0))), (T['go'], ps(1, torso=-10, head=-30, a1=(140, 168), a2=(-20, 10)), .12, back), (T['cry'], lambda q: ps(1, torso=6, head=12, a1=(60, 160+6*math.sin(q*22)), a2=(56, 158-6*math.sin(q*22))), .2, inout)).at(u)
                dp = Play((-9, ps(1, torso=0, a1=(10, 16))), (T['go']+.15, ps(1, torso=-10, head=-28, a1=(60, 100), a2=(-20, 10)), .15, out), (T['jump']-.1, lambda q: ps(1, torso=-4, head=-26, a1=(150, 172), a2=(20, 60), l1=(10, -2), l2=(-10, -8))), (3.45, ps(1, torso=2, head=10, a1=(20, 40)), .2, inout)).at(u); 
            dj = 0; 
            if T['jump'] <= t < 3.4: q = ((t-T['jump']) % .45)/.45; dj = 150*math.sin(math.pi*q); dx_ = 470
            elif 2.2 < t < T['jump']: dx_ = lerp(215, 470, prog(t, 2.2, .3)); dp = rn(rx(dx_, dad), 1)
            elif 3.4 <= t < T['sh']: dx_ = 470
            w1 = fig(c, dad, dx_, FL-dj, dp, g=FL)
            if t < T['sh']: kidw = fig(c, child, kx_, FL, kpp)
            else: kidw = fig(c, child, kx_, FL, kpp)
            if T['cry'] < t < T['sh']: [tear(c, kidw['head'][0]+s*(40+60*v), kidw['head'][1]-10-70*v*(1-v)*2+50*v, 1.2, 1-v) for s, v in ((1, (t*1.8) % 1), (-1, (t*1.8+.5) % 1))]
            if t < T['go'] or loop_: h = kidw['a1h']; balloon(c, h[0]+(24 if not loop_ or t > T['end']-.8 else 20), h[1]-215, t, h)
            mark(c, '!', home_x-20, FL-440, t, T['go']+.05, INK, .6, 130)
        # 風船ゲット → くずれる → 山
        if T['get'] <= t < T['fall'] and kidw: 
            h = kidw['a1h']; balloon(c, h[0]+16, h[1]-215, t, h); k = back(prog(t, T['get'], .14))*(1-prog(t, T['wob']-.1, .15)); lines(c, h[0], h[1]-150, 14, 170, 230, 0xFFFFD75A, k, 0, 360, 13) if k > .02 else None
        ppl = [(gran, 230, -1), (biz, 430, 1), (run_, 610, -1), (dad, 330, 1)]
        if T['fall'] <= t < T['land']:
            k = prog(t, T['fall'], T['land']-T['fall'])
            for i, (w, x, f) in enumerate(ppl): y0 = FL-[0, 1, 2, 3][i]*HT(dad)*.97; fig(c, w, lerp(lx, x, out(k)), lerp(y0, FL, k*k), ps(f, rot=(-1)**i*k*88, torso=0, head=-10, a1=(150, 170), a2=(-150, -170), l1=(30, 10), l2=(-30, -20)), g=FL)
        if T['fall'] <= t < T['gather']+.2:
            k = prog(t, T['fall'], 1.5); kx_, ky_ = lerp(lx, 420, k)+50*math.sin(k*7), lerp(TOP+HT(child), FL-110, k**1.15); w = fig(c, child, kx_, ky_, ps(1, torso=2, head=-6, a1=(158, 172), a2=(-20, 0), l1=(20+14*math.sin(t*8), -10), l2=(-10+14*math.sin(t*8), -24)), g=False); h = w['a1h']; balloon(c, h[0]+10, h[1]-215, t, h)
        if T['land'] <= t < T['gather']:
            for w, x, y, f in ((biz, 500, FL, 1), (run_, 300, FL, -1), (gran, 560, FL-54, -1), (dad, 340, FL-58, 1)): fig(c, w, x, y, ps(f, rot=f*88, torso=0, head=4, a1=(150+10*math.sin(t*9+x), 168), a2=(-20, -10), l1=(10, 4), l2=(-12, -8)), g=FL)
            u = t-T['land']; [circ(c, 420+s*(150+(60+i*50)*out(min(1, u/.6))), FL-20-(20+i*16)*u, (76-i*9)*max(0, 1-u/.7), WHITE) for i in range(5) for s in (-1, 1)]; 0; [star(c, 420+140*math.cos(t*5+i*2.1), FL-330+30*math.sin(t*5+i*2.1), 22, 0xFFFFD75A) for i in range(3)]
        if T['gather'] <= t < T['walk']:
            j = lambda i: abs(math.sin((t-T['cheer'])*7.5+i*.5))*64*(T['cheer'] < t < T['bye']-.3); by_ = t > T['bye']
            for i, (w, x, f) in enumerate(((run_, 200, 1), (gran, 355, 1), (dad, 720, -1), (biz, 880, -1))):
                go = max(0, t-T['bye']-.35)*430; sx = x-go if w in (run_, gran) else x+go if w is biz else x
                if by_ and go > 0 and w is not dad: d = -1 if w is not biz else 1; fig(c, w, sx, FL, wk(wx(sx, w)*d, d, 1, a2=(-150, -170+14*math.sin(t*11))))
                else: fig(c, w, x, FL-j(i), ps(f, torso=-6, head=-8, a1=(150, 172), a2=(-150, -172), l1=(8, 2), l2=(-8, -4)) if not by_ else ps(f, torso=0, a1=(150, 168+16*math.sin(t*11)), a2=(-8, 0)), g=FL)
            w = fig(c, child, 540 if t < T['bye'] else lerp(540, 640, prog(t, T['bye'], .5)), FL-j(2)*.9, ps(1, torso=-6, head=-8, a1=(150, 172), a2=(-150, -172)) if not by_ else ps(-1, torso=24*math.sin(math.pi*prog(t, T['bye'], .7)), a1=(140, 164), a2=(-8, 0)), g=FL); h = w['a1h']; balloon(c, h[0]+10, h[1]-215, t, h)
            k = back(prog(t, T['cheer'], .15))*(1-prog(t, T['bye']-.4, .2)); lines(c, 540, 1160, 18, 430, 500, 0xFFFFD75A, k, -190, 10, 15) if k > .02 else None; [(star(c, 540+math.cos(a)*(330+20*math.sin(t*8+a*3)), 1000+math.sin(a)*330, (34+8*math.sin(t*9+a*5))*k, (0xFFFFD75A, RED, 0xFF5FA8D3)[i % 3], t*60)) for i, a in enumerate([math.radians(-160+i*20) for i in range(8)])] if k > .02 else None
            cat(c, 880, FL+60, -1, nk.c_up, t, .85)
        if T['r'] < t < T['near']: pass
        mark(c, '…', lx+210, FL-HT(dad)-330, t, T['sh']+.6, INK, .45, 120); mark(c, '!?', 640, BR[1]+520, t, T['wob']+.05, INK, .6, 140)
        if T['g']+.35 < t < T['near']-.1: mark(c, '!!', 520, FL-300, t, T['g']+.36, 0xFFB13D70, .9, 150)
if __name__ == '__main__': run(paint, DUR, sys.argv[1:])
