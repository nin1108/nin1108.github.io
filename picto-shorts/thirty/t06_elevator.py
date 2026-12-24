"""6. エレベーター: 重さの犯人"""
from kit import *
DUR = 18.2; man = P_(HERO, scale=1.42); granc = 0xFFB0568F
CX, CW, CH = 540, 700, 900; FY = GT-4
T = dict(ding=.35, op=.6, in1=1.3, b1=1.9, out1=2.9, in2=3.7, b2=4.0, bag=4.6, b3=5.2, up=5.9, out2=7.3, still=7.6, look=8.3, gout=9.3, quiet=9.9, drop=10.6, in3=11.6, lift=12.4, gup=14.2, walk=14.8, close=16.4)
PEO = [(DAD, 262, 'm', 1.05), (WIFE, 372, 'w', 1.0), (0xFF6B5AA8, 700, 'm', 1.12), (KID, 815, 'm', .72)]
def buzzing(t): return on(t, T['b1'], T['out1']+.15) or on(t, T['b2'], T['quiet'])
def handbag(c, x, y, s=1.): 
    with at(c, x, y, s): c.drawArc(skia.Rect.MakeLTRB(-30, -96, 30, -30), 180, 180, False, P(0xFF4A2F22, stroke=9)); poly(c, [(-44, -64), (44, -64), (56, 0), (-56, 0)], 0xFF6B4432); rect(c, -11, -58, 22, 20, GOLD, r=5)
def cabin(c, t, op):
    x0, x1 = CX-CW/2, CX+CW/2; y0 = GT-CH; rect(c, x0-40, y0-40, CW+80, CH+40, 0xFF8E9AA6, r=8); rect(c, x0, y0, CW, CH, 0xFFF3EAD6); rect(c, x0+60, y0+50, CW-120, CH-110, 0xFFFBF5E6, r=8); rect(c, x0, GT-60, CW, 60, 0xFFB9A98A); [rect(c, x, GT-330, CW/2-90, 16, 0xFFB4C0CC, r=8) for x in (x0+70, CX+20)]; glow(c, CX, y0+30, 420, WHITE, .8)
def doors(c, t, op):
    x0 = CX-CW/2; y0 = GT-CH; w = CW/2; c.save(); c.clipRect(skia.Rect.MakeLTRB(x0, y0, x0+CW, GT)); 
    for d in (-1, 1): x = CX-w-op*w if d < 0 else CX+op*w; rect(c, x, y0, w, CH, 0xFFC3CCD4); rect(c, x+(w-16 if d < 0 else 0), y0, 16, CH, 0xFFA3ADB7); rect(c, x+60, y0+60, w-130, CH-120, 0xFFCDD6DD, r=6)
    c.restore()
def panel(c, t):
    n = 1; rect(c, CX-150, GT-CH-200, 300, 116, INK, r=22); bz = buzzing(t); col = 0xFFFF5A4A if bz and int(t*8) % 2 == 0 else 0xFF7FE8C0; text(c, '1' if t < T['close']+.5 else '2', CX-60, GT-CH-108, 96, col)
    if bz: q = (t*8) % 1; poly(c, [(CX+20, GT-CH-108), (CX+118, GT-CH-108), (CX+100, GT-CH-160), (CX+38, GT-CH-160)], col); circ(c, CX+69, GT-CH-170, 15, col, 1, 8); text(c, 'kg', CX+69, GT-CH-118, 42, INK)
    else: poly(c, [(CX+34, GT-CH-120), (CX+104, GT-CH-120), (CX+69, GT-CH-172)], col)
    rect(c, 965, GT-520, 70, 150, 0xFFB4C0CC, r=14); circ(c, 1000, GT-475, 20, GOLD if t < T['ding'] else WHITE); circ(c, 1000, GT-415, 20, WHITE)
def paint(c, t):
    op = inout(prog(t, T['op'], .5))*(1-inout(prog(t, T['close'], .6))); bz = buzzing(t)
    v = camk(t, (0, (540, 990, 1.05)), (T['look'], (640, 1120, 1.4), .4), (T['gout']+.2, (540, 1000, 1.05), .4), (T['drop']-.2, (420, 1120, 1.25), .3), (T['gup']+.5, (540, 990, 1.05), .4))
    with view(c, v, shake(t, (T['drop']+.02, 40), (T['drop']+.16, 14))):
        room(c, 0xFFE6E0EE, 0xFFF4F0F8, 0xFFBDB4C8); [rect(c, -200+i*300, GT+40, 150, 9, 0xFFAAA0B8, r=4) for i in range(6)]; cabin(c, t, op); lk = 0
        jx = 5*math.sin(t*70) if bz else 0; hx = MXX(t); inside = on(t, T['in1']+.3, T['out1']) or on(t, T['in2']+.15, T['out2']) or t > T['walk']+1.0
        # 中の人たち。ブザーが鳴ると、いっせいに男を見る
        c.save(); c.clipRect(skia.Rect.MakeLTRB(CX-CW/2, 0, CX+CW/2, GT+10)); order = (0, 2, 1, 3)
        for i in order:
            col, x, kd, s = PEO[i]; x += jx*.6; tgt = hx
            if T['still'] < t < T['look']+.2: lk = 1 if i in (0, 1) else -1; lk *= math.sin((t-T['still'])*6+i)
            elif T['look']+.2 <= t < T['gout']+.6: lk = clamp((620-x)/90, -1, 1)
            else: lk = clamp((tgt-x)/120, -1, 1) if (bz or t > T['gout']) else 0
            ly = .9 if on(t, T['look']+.2, T['gout']+.8) and i != 3 else 0; j = hop(t, T['drop']+.05, .28, 50); sweatq = t > T['drop']
            front(c, x, FY-j, col, s, kd, look=(lk, ly), eye='wide' if on(t, T['drop'], T['drop']+1.4) or on(t, T['lift']+.3, T['gup']+1) else 'half' if bz and t < T['still'] else 'open', a1=(14, -30) if bz else (8, 4), a2=(14, -30) if bz else (8, 4), head=lk*5)
        # おばあさん (はじめは人のかげ)
        if t < T['gout']: front(c, 600+jx*.6, FY+6, granc, .74, 'f', old=1, eye='sleep' if t < T['look']+.5 else 'open', look=(0, -1)); handbag(c, 676, FY+6, .8)
        if t < T['look']+.1: front(c, 640+jx*.6, FY+12, 0xFF3F8F8A, 1.08, 'm', look=(clamp((hx-640)/120, -1, 1), 0), eye='half' if bz else 'open')
        else: q = inout(prog(t, T['look']+.1, .35)); front(c, 640+130*q, FY-6, 0xFF3F8F8A, 1.08, 'm', look=(-1, .9) if t < T['gout'] else (clamp((hx-740)/120, -1, 1), 0), eye='wide' if on(t, T['drop'], T['gup']+1) else 'open')
        c.restore()
        if t > T['walk']+1.: hero(c, t, hx)
        doors(c, t, op); panel(c, t)
        if on(t, T['ding'], T['ding']+.5): lines(c, CX, GT-CH-142, 14, 190, 230, GOLD, 1, 0, 360, 9, 1-prog(t, T['ding'], .5))
        if bz: [c.drawArc(skia.Rect.MakeLTRB(CX-190-36*i, GT-CH-330-36*i, CX+190+36*i, GT-CH+50+36*i), a0, 40, False, P(0xFFE8493A, .9*((t*3) % 1 > .4), 13)) for i in range(2) for a0 in (160, -20)]
        if t > T['gout']: granny(c, t)
        if t <= T['walk']+1.: hero(c, t, hx)
        # ほうり出したかばん
        if t > T['bag']+.05 and t < T['in3']+.2: q = min(1, (t-T['bag']-.05)/.45); rect(c, lerp(540, 60, q)-62, lerp(FL-260, FL+40, q)-300*math.sin(math.pi*q), 124, 90, 0xFF3F5F8A, r=14)
        mark(c, '!?', 870, 560, t, T['still']+.1, INK, .7, 130)
def MXX(t): return seg(t, (0, 200), (T['in1'], 200), (T['in1']+.45, 490), (T['out1'], 490), (T['out1']+.35, 250), (T['in2'], 250), (T['in2']+.3, 490), (T['out2'], 490), (T['out2']+.4, 190), (T['in3']-.4, 190), (T['lift']-.4, 330), (T['walk'], 330), (T['walk']+.7, 490))
def hero(c, t, hx):
    if t > T['close']+.6: return
    y = FL+26 if hx < 420 else lerp(FL+20, GT-2, prog(hx, 420, 60)); w = None
    turned = on(t, T['in1']+.4, T['out1']) or on(t, T['in2']+.28, T['out2']) or t > T['walk']+.7
    if turned:                                               # 中では正面を向く
        up_ = pulse(t, T['up'], T['out2']-.1, .15, .1); s = 1.05; bz = buzzing(t); jx = 5*math.sin(t*70) if bz else 0
        w = front(c, hx+jx*.6, y-60*up_, HERO, s, 'm', a1=(168, 176) if up_ > .1 else (10, 6), a2=(168, 176) if up_ > .1 else (10, 6), look=(math.sin(t*5), 0) if bz else (0, 0), eye='wide' if bz else 'open' if t < T['walk'] else 'happy', sq=1+.05*up_, sh=False, legs=(6, 6) if up_ < .1 else (-3, -3))
        if bz: sweat(c, *w['head'], t, 3)
        if t < T['bag']+.05: rect(c, w['a1h'][0]-56, w['a1h'][1], 112, 84, 0xFF3F5F8A, r=14)
    else:
        w = fig(c, man, hx, y, A_(t, *ACT)); 
        if t < T['bag']+.05: h = w['a2h']; rect(c, h[0]-58, h[1], 116, 86, 0xFF3F5F8A, r=14)
        if on(t, T['lift'], T['gup']): sweat(c, *w['head'], t, 3); 
        if on(t, T['drop']+.02, T['drop']+.6): mark(c, '!!', hx+30, 700, t, T['drop']+.08, INK, .6, 130)
        if on(t, T['out2']+.4, T['in3']-.4): mark(c, '…', hx+20, 720, t, T['out2']+.45, INK, .6, 130)
def GX(t): return seg(t, (T['gout'], 600), (T['gout']+.6, 470), (T['walk'], 470), (T['close'], -260))
def granny(c, t):
    x = GX(t); y = FL+40; g = P_(granc, 'f', 80, scale=1.3, old=.8); up_ = inout(prog(t, T['gup'], .25)); BGX = 440
    if t < T['gout']+.62: w = fig(c, g, x, y, wk(-x/170, -1, .7, a1=(10, 20))); handbag(c, w['a1h'][0], w['a1h'][1]+70, .9); return
    if t < T['walk']: p = A_(t, (0, ps(-1, torso=4, a1=(50, 60), a2=(10, 20))), (T['drop']-.12, ps(-1, torso=-2, a1=(80, 84)), .1, inout), (T['drop'], ps(-1, torso=2, a1=(60, 66), a2=(20, 40)), .05, out), (T['in3'], ps(-1, torso=4, a1=(16, 20), a2=(10, 90)), .3, inout), (T['gup']-.15, ps(-1, torso=14, a1=(50, 40)), .15, inout), (T['gup'], ps(-1, torso=-4, a1=(96, 150)), .2, back))
    else: p = wk(-x/170, -1, .8, a1=(40, 120))
    w = fig(c, g, x, y, p); h = w['a1h']
    if t < T['drop']: handbag(c, h[0], h[1]+70, .9)
    elif t < T['gup']: hy = y+4-(8*abs(math.sin(t*30)) if on(t, T['lift'], T['gup']-.2) else 0)*.3; handbag(c, x-120, hy, .9); [poly(c, [(x-120+d*50, y+6), (x-120+d*110, y+26), (x-120+d*170, y+18)], 0xFF8E86A0, stroke=8, close=False) for d in (-1, 1)]; puff(c, x-120, y, t, T['drop']+.01, 2.2); impact(c, x-120, y-30, t, T['drop'], 110, INK, .4, 14)
    else: handbag(c, h[0], h[1]+70, .9); spark4(c, h[0]+40, h[1]-30, 34*pulse(t, T['gup'], T['gup']+.6), GOLD); 
ACT = [(0, ps(1, torso=0)), (T['in1'], lambda q: wk(MXX(q)/250, 1), .1, inout), (T['out1'], lambda q: wk(-MXX(q)/250, 1), .1, inout), (T['out1']+.35, ps(1, torso=0, a1=(30, 60)), .15, inout), (T['in2'], lambda q: wk(MXX(q)/250, 1, 1.1), .08, inout), (T['out2'], lambda q: wk(MXX(q)/250, -1, .8, torso=16, head=22), .1, inout), (T['out2']+.45, ps(-1, torso=16, head=24, a1=(8, 6)), .2, inout), (T['quiet'], ps(1, torso=-4, head=-4, a1=(30, 60)), .2, inout), (T['drop']+.02, ps(1, torso=-18, head=-14, a1=(130, 160), a2=(-130, -160), l1=(30, -10), l2=(-20, -40)), .08, back), (T['in3']-.4, lambda q: wk(MXX(q)/250, 1), .12, inout),
    (T['lift']-.35, ps(1, torso=62, head=-20, a1=(20, 12), a2=(14, 8), l1=(40, -20), l2=(20, -36)), .2, inout), (T['lift'], lambda q: ps(1, torso=50+4*math.sin(q*30), head=-10, a1=(24, 14), a2=(18, 10), l1=(46, -24), l2=(24, -44)), .15, inout), (T['gup'], ps(1, torso=-14, head=-8, a1=(60, 120), a2=(-60, -20), l1=(20, 0), l2=(-20, -20)), .12, back), (T['walk'], lambda q: wk(MXX(q)/250, 1), .12, inout)]
def sound(m):
    m.M('recorderwofukuneko', 0, T['b1'], 1, .8, .05, .08); m.M('shinobiashi', T['out2']+.2, T['drop']-.02, 0, .9, .1, .05); m.M('noranekonosakamori', T['gup']+.1, DUR, 0, 1.1, .05, .4)
    m.E(T['ding'], 'sp_glock', .5); m.E(T['op'], 'elevator_button', .3, .4); m.E(T['op']+.05, 'auto_door', .3, .8, fo=.2); m.steps(T['in1'], T['in1']+.45, .22, .26); m.E(T['close'], 'auto_door', .3, .8, fo=.2); m.E(T['close']+.7, 'elevator_up1', .2, 1., fi=.1, fo=.3)
    for a, b in ((T['b1'], T['out1']+.15), (T['b2'], T['quiet'])):
        k = 0
        while a+k*.42 < b-.1: m.E(a+k*.42, 'bass_buzzer', .3 if b < 5 or a+k*.42 < T['out2'] else .22, .26, .1); k += 1
    m.steps(T['out1'], T['out1']+.3, .2, .24); m.steps(T['in2'], T['in2']+.25, .16, .24); m.E(T['bag'], 'swish1_1', .4, .3); m.E(T['bag']+.5, 'put_large_bag', .5, pan=-.4); m.E(T['up'], 'poyo', .3); m.steps(T['out2'], T['out2']+.4, .2, .2); m.E(T['still']+.1, 'surprise', .26, .5); m.E(T['look']+.15, 'by_chance', .24); m.steps(T['gout'], T['gout']+.6, .22, .16)
    m.E(T['drop'], 'put_heavy_box', 1.); m.E(T['drop']+.01, 'hit_house_wall1', .8); m.E(T['drop']+.02, 'large_drum1', .5, 1.2); m.E(T['in3'], 'pop_into_head1', .3, .5); m.E(T['lift'], 'limp', .4, 1.4); m.E(T['gup'], 'poyo', .5); m.E(T['gup']+.05, 'sp_glock', .4); m.steps(T['walk'], T['close']-.1, .28, .18, -.3)
if __name__ == '__main__': main(paint, sound, DUR)
