"""4. 大きな箱: 中身より箱"""
from kit import *
DUR = 18.6; man, post = P_(HERO, scale=1.5), P_(0xFF3F7F5A, scale=1.42, acc=('cap',)); BX = 700
T = dict(bell=.3, open=.75, push=1.15, bye=2.3, cut=3.1, o1=3.6, o2=5.0, o3=6.0, o4=6.7, o5=7.2, o6=7.6, tiny=8.0, toy=8.8, show=9.7, no=10.4, walk=10.9, jump=11.6, sit=12.0, sad=12.7, idea=13.5, inb=14.2, bell2=15.3, post2=15.8, join=16.6, zz=17.2)
SZ = [(560, 600), (430, 440), (330, 330), (240, 236), (165, 160), (104, 100), (56, 52)]; COL = [0xFFD0A06A, 0xFFDDB27E, 0xFFC8935A, 0xFFE3BE8E, 0xFFD0A06A, 0xFFC8935A, 0xFFE8493A]
PILE = [None, (160, FL+70, -4), (420, FL+150, 6), (300, FL+40, -3), (905, FL+130, 9), (560, FL+215, -8), (760, FL+230, 12)]
def obox(c, x, y, w, h, col, k=1., front=None):
    """ふたの開いた箱。k: ふたの開き具合。front に箱の中へ入れるものを描く関数"""
    dk = mixc(col, INK, .3); rect(c, x-w/2, y-h, w, h*.5, dk); front() if front else None; rect(c, x-w/2, y-h, w, h, col, r=4) if not front else rect(c, x-w/2, y-h*.62, w, h*.62, col, r=4)
    if front: poly(c, [(x-w/2, y-h), (x-w/2+14, y-h*.62), (x-w/2, y-h*.62)], col); poly(c, [(x+w/2, y-h), (x+w/2-14, y-h*.62), (x+w/2, y-h*.62)], col); return
    if k > .1:                                       # 開いた口と、外へ倒れたふた
        e = min(34, h*.12)*min(1, k); poly(c, [(x-w/2, y-h), (x+w/2, y-h), (x+w/2-w*.1, y-h-e), (x-w/2+w*.1, y-h-e)], dk); poly(c, [(x-w/2+w*.1, y-h-e), (x+w/2-w*.1, y-h-e), (x+w/2-w*.02, y-h-e*2.4), (x-w/2+w*.02, y-h-e*2.4)], mixc(col, INK, .12))
        for d in (-1, 1): fx, fy = x+d*(w/2+w*.26*min(1.1, k)), y-h-w*.08*min(1.1, k); poly(c, [(x+d*w/2, y-h), (fx, fy+e*.9), (fx-d*w*.09, fy-e*.6), (x+d*(w/2-w*.1), y-h-e)], mixc(col, WHITE, .14))
    rect(c, x-w*.07, y-h, w*.14, h*.3, 0xFFE9CF9E) if k < .1 else None
def arrows(c, x, y, s, col): [poly(c, [(x+d*s*.5, y+s*.5), (x+d*s*.5, y-s*.4), (x+d*s*.5-s*.24, y-s*.12), (x+d*s*.5, y-s*.4), (x+d*s*.5+s*.24, y-s*.12)], col, stroke=max(3, s*.12), close=False) for d in (-1, 1)]
def paint(c, t):
    v = camk(t, (0, (540, 1010, 1.06)), (T['cut'], (600, 1050, 1.16), .4), (T['o4']-.1, (610, 1130, 1.4), .3), (T['tiny']-.1, (590, 1060, 1.9), .35), (T['show']-.1, (520, 1060, 1.14), .35), (T['zz']-.1, (540, 1010, 1.06), .5))
    with view(c, v, shake(t, (T['push']+.75, 18), (T['o1'], 6), (T['o2'], 6), (T['o3'], 6))):
        room(c, 0xFFF6E9D8, 0xFFFFF7EC, 0xFFCFB08A); wind(c, 420, 440, 250, 300, 0, t); pic(c, 200, 600, 170, 210, 0xFFE4F0E6); circ(c, 200, 600, 46, 0xFF8CC56A); rug(c, 430, FL+60, 330, 0xFFE0A08C)
        op = back(prog(t, T['open'], .16))*(1-prog(t, T['bye']+.55, .16)) if t < 5 else back(prog(t, T['post2'], .16))*(1-prog(t, T['join']+.25, .16)); DXX = 930; big = t < T['push'] 
        door(c, DXX, GT, 300, 690, op, 0xFF6E9C8E, 0xFFCBE8F2)
        if on(t, T['bell'], T['open']) or on(t, T['bell2'], T['post2']): bell(c, 760, 600, t, T['bell'] if t < 5 else T['bell2'], .5, .8)
        # 配達の人
        def poster():
            if on(t, T['open'], T['bye']+.6):
                x = seg(t, (T['open'], 1010), (T['push'], 1010), (T['push']+.75, 900), (T['bye'], 900), (T['bye']+.5, 1080)); y = GT+14; p = A_(t, (0, ps(-1, torso=16, a1=(80, 92), a2=(70, 84), l1=(24, 0), l2=(-20, -30))), (T['push'], lambda q: ps(-1, torso=34, head=-20, a1=(86, 92), a2=(76, 86), l1=(40+16*math.sin(q*16), 4), l2=(-34, -50))), (T['push']+.85, ps(-1, torso=-6, head=-6, a1=(96, 200), a2=(-10, 0)), .15, back), (T['bye'], lambda q: wk(q*2, 1), .12, inout)); c.save(); c.clipRect(skia.Rect.MakeLTRB(-500, -500, DXX+150, 3000)); fig(c, post, x, y, p, g=False); c.restore()
        # 1 つ目の大きな箱
        def bigbox():
            w, h = SZ[0]
            if t < T['push']: x = 1250; return
            x = seg(t, (T['push'], 1210), (T['push']+.75, BX, out)); k = back(prog(t, T['o1'], .2)); yy = FL+40
            if t < T['jump']-.0: obox(c, x, yy, w, h, COL[0], k); arrows(c, x-150, yy-150, 90, mixc(COL[0], INK, .45)); puff(c, x, yy, t, T['push']+.75, 2.4)
        if t < T['push']+.7: poster()
        if t < 3: c.save(); c.clipRect(skia.Rect.MakeLTRB(-500, -500, DXX+150 if t < T['push']+.3 else 2500, 3000)); bigbox(); c.restore()
        else: bigbox() if t < T['jump'] else None
        if on(t, T['push']+.7, 4): poster()
        # 中から出てくる箱
        opens = [T['o1'], T['o2'], T['o3'], T['o4'], T['o5'], T['o6'], T['tiny']]
        for i in range(1, 7):
            a = opens[i-1]+.12; b = opens[i]; w, h = SZ[i]
            if t < a: break
            px, py, pr = PILE[i]
            if i < 6 and t > b+.2: q = prog(t, b+.2, .28); x, y, r = lerp(BX-190, px, q), lerp(FL-90, py, q)-260*math.sin(math.pi*q), lerp(0, pr, q)+360*q*(i % 2)*0; with_ = at(c, x, y, 1, r); with_.__enter__(); obox(c, 0, 0, w, h, COL[i], 1); with_.__exit__()
        # 主人公
        mx = seg(t, (0, 210), (T['open']-.1, 210), (T['push']+.1, 170), (T['cut']-.4, 170), (T['cut'], 330), (T['show']-.05, 330), (T['show']+.2, 380), (T['walk'], 380), (T['walk']+.4, 290), (T['inb']-.1, 290)) if t < T['inb']-.1 else 300
        inb = t > T['inb']+.1; p = A_(t, *ACT); 
        if t < T['inb']-.1:
            w = fig(c, man, mx, FL+30-hop(t, T['push']+.76, .3, 50)-hop(t, T['o1']+.02, .28, 40), p); f = p['face']
            for i in range(1, 7):                             # 手に持っている箱
                a, b = opens[i-1]+.12, opens[i]
                if on(t, a, b+.2) or (i == 6 and on(t, a, T['toy'])):
                    k = back(prog(t, a, .2)); ws, h = SZ[i]; hx, hy = (w['a1h'][0]+w['a2h'][0])/2+ws*.3, max(w['a1h'][1], w['a2h'][1])+h*.42; hx, hy = (min(hx, 520) if i < 3 else hx), min(hy, FL+30)
                    with at(c, lerp(BX, hx, min(1, k)), lerp(FL-260, hy, min(1, k)), 1): obox(c, 0, 0, ws, h, COL[i], back(prog(t, b, .16)) if i < 6 else back(prog(t, T['toy']-.15, .15)))
                    if t < a+.35: lines(c, hx, hy-h/2, 12, max(ws, h)*.7, max(ws, h)*.7+60, GOLD, 1, 0, 360, 9, 1-prog(t, a, .35))
            if on(t, T['toy']-.02, T['no']+.2): k = back(prog(t, T['toy'], .2)); h = w['a1h']; toy(c, h[0]+20, h[1]-40*k, k, t)
            elif t >= T['no']+.2: q = prog(t, T['no']+.2, .3); toy(c, lerp(470, 560, q), lerp(1080, FL+140, q), 1, 0)
            mark(c, '!!', mx+60, 760, t, T['push']+.78, INK, .7, 140); mark(c, '?', mx+130, 830, t, T['o3']+.25, INK, .5, 130); mark(c, '…', mx+140, 830, t, T['sad'], INK, .8, 150)
            if on(t, T['cut'], T['o1']): h = w['a1h']; poly(c, [(h[0]-14, h[1]+16), (h[0]+60, h[1]-20), (h[0]+30, h[1]+20)], 0xFFB4C0CC); circ(c, *h, 18, 0xFF3F8FBF)
            if on(t, T['idea'], T['inb']): k = pulse(t, T['idea'], T['inb']-.15); x, y = w['head'][0]+20, w['head'][1]-130; glow(c, x, y, 150, GOLD, .6*k); circ(c, x, y, 40*k, GOLD); rect(c, x-15*k, y+34*k, 30*k, 24*k, 0xFF8E9AA6, r=5); lines(c, x, y, 7, 62, 86, GOLD, k, 180, 360, 8)
        elif t >= 5: q = prog(t, T['no']+.2, .3); toy(c, 560, FL+140, 1, 0)
        # ネコ: 見向きもせず箱へ
        if on(t, T['show']-.9, T['jump']): 
            cx = seg(t, (T['show']-.9, -140), (T['show']-.1, 200), (T['walk'], 200), (T['jump'], 470)) if t < T['walk'] else seg(t, (T['walk'], 200), (T['jump']-.1, 300), (T['jump'], 330)); cp = C_.c_walk(t) if t < T['show']-.1 or on(t, T['walk'], T['jump']-.12) else C_.c_up if t < T['no'] else C_.c_smug if t < T['walk'] else C_.c_crouch
            kitty(c, cx, FL+90, 1, cp, t, 1.05)
        if t >= T['jump']:
            w_, h_ = SZ[0]; q = prog(t, T['jump'], .4); inside = q > .75
            def catin(): kitty(c, BX, FL-190+8*math.sin(t*2), -1, dict(C_.c_sit, eye=0 if t > T['sit']+.4 and not on(t, T['bell2'], T['join']) else 1), t, 1.1, g=False)
            obox(c, BX, FL+40, w_, h_, COL[0], 1, catin if inside else (lambda: None)); arrows(c, BX-150, FL-80, 90, mixc(COL[0], INK, .45))
            if not inside: kitty(c, lerp(330, BX, q), lerp(FL+90, FL-190, q)-420*math.sin(math.pi*q), 1, C_.c_leap, t, 1.05, g=False)
            hearts(c, BX, FL-440, t, T['sit'], T['sit']+1.2, .3, 80)
        if t >= T['inb']-.1:                                   # 男も箱に入る
            q = prog(t, T['inb']-.1, .3); bx, by = 235, FL+100
            def me(): fig(c, man, bx, by-20, ps(1, torso=-4+2*math.sin(t*2), head=10 if t < T['bell2'] or t > T['join'] else -6, a1=(20, 150), a2=(16, 140), l1=(152, 20), l2=(148, 24)), g=False)
            if q < 1: fig(c, man, lerp(300, bx, q), FL+30-260*math.sin(math.pi*q), ps(1, torso=10, a1=(120, 140), a2=(-120, -140), l1=(100, 20), l2=(80, 0)), g=FL+30)
            obox(c, bx, by, 330, 300, COL[1], 1, me if q == 1 else (lambda: None)); hearts(c, bx, by-520, t, T['inb']+.3, T['inb']+1.2, .3, 60)
        if t >= T['post2']:                                    # 配達の人も自分の箱で
            q = prog(t, T['join'], .35); x = 940; k = back(prog(t, T['post2']+.1, .2))
            if t < T['join']: fig(c, post, x, GT+20, A_(t, (0, ps(-1, torso=-2, a1=(20, 40))), (T['post2']+.2, ps(-1, torso=-8, head=-8, a1=(60, 150), a2=(-30, 10)), .12, back), (T['join']-.3, ps(-1, torso=20, head=20, a1=(40, 60), a2=(30, 50), l1=(20, 0), l2=(-10, -20)), .2, inout)))
            by = FL+150
            def pm(): fig(c, post, x, by-16, ps(-1, torso=2+2*math.sin(t*2+1), head=8, a1=(20, 150), a2=(16, 140), l1=(152, 20), l2=(148, 24)), g=False)
            if q > 0: 
                if q < 1: fig(c, post, x, lerp(GT+20, by, q)-240*math.sin(math.pi*q), ps(-1, torso=10, a1=(120, 140), a2=(-120, -140), l1=(100, 20), l2=(80, 0)), g=False)
                obox(c, x, by, 300, 280, COL[3], 1, pm if q == 1 else (lambda: None))
            mark(c, '!', 800, 720, t, T['post2']+.25, INK, .5, 150)
        if t > T['zz']: [zz(c, x_, y_, t+x_*.01, INK, .8) for x_, y_ in ((300, FL-470), (720, FL-460), (985, FL-430))]
        if on(t, T['sit']+.5, T['bell2']): zz(c, 720, FL-460, t, INK, .8)
    shut(c, t, DUR, .8, 540, 1100); shut(c, t, 0, .8, 540, 1000)
def toy(c, x, y, k, t):
    """すずの付いたネコじゃらし"""
    with at(c, x, y, max(.01, k), 10*math.sin(t*14)): poly(c, [(0, 70), (0, -40)], WOOD2, stroke=9, close=False); circ(c, 0, -62, 30, GOLD); circ(c, 0, -62, 30, 0xFFE0A526, stroke=6); circ(c, 0, -52, 7, INK); [c.drawOval(skia.Rect.MakeLTRB(*b), P(0xFFE8493A)) for b in ((-36, -110, 0, -88), (0, -110, 36, -88))]
ACT = [(0, ps(1, torso=0)), (T['bell'], ps(1, torso=-4, head=-10, a1=(60, 110), a2=(-20, 20)), .1, back), (T['push']+.1, ps(1, torso=-10, head=-14, a1=(40, 90), a2=(-60, -20)), .15, out), (T['push']+.76, ps(1, torso=-4, head=-20, a1=(140, 165), a2=(-140, -165)), .12, back), (T['cut']-.4, lambda q: wk(wx(lerp(170, 330, prog(q, T['cut']-.4, .4)), man), 1), .1, inout), (T['cut'], lambda q: ps(1, torso=26, head=-4, a1=(84+30*math.sin(q*14), 96), a2=(40, 70)), .12, inout), (T['o1'], ps(1, torso=-8, head=-12, a1=(140, 160), a2=(120, 150)), .1, back), (T['o1']+.4, ps(1, torso=6, head=8, a1=(70, 84), a2=(60, 78)), .2, inout),
    (T['o2']-.12, ps(1, torso=12, head=8, a1=(60, 80), a2=(50, 70)), .1, inout), (T['o2'], ps(1, torso=-6, head=-8, a1=(120, 140), a2=(110, 130)), .1, back), (T['o2']+.4, ps(1, torso=4, head=8, a1=(66, 88), a2=(56, 82)), .16, inout), (T['o3'], ps(1, torso=-4, head=0, a1=(100, 120), a2=(90, 110)), .1, back), (T['o3']+.3, ps(1, torso=6, head=12, a1=(60, 92), a2=(50, 86)), .12, inout), (T['o4'], ps(1, torso=2, head=8, a1=(76, 110), a2=(66, 104)), .08, back), (T['o4']+.2, ps(1, torso=8, head=14, a1=(56, 96), a2=(46, 90)), .1, inout), (T['o5'], ps(1, torso=2, head=8, a1=(76, 110), a2=(66, 104)), .08, back), (T['o5']+.18, ps(1, torso=8, head=14, a1=(54, 100), a2=(44, 94)), .08, inout), (T['o6'], ps(1, torso=2, head=8, a1=(70, 112), a2=(60, 106)), .08, back), (T['o6']+.16, ps(1, torso=10, head=20, a1=(48, 112), a2=(40, 104)), .1, inout), (T['tiny'], ps(1, torso=14, head=18, a1=(46, 118), a2=(38, 110)), .25, inout), (T['toy'], ps(1, torso=-2, head=0, a1=(60, 130), a2=(20, 60)), .12, back),
    (T['show']-.05, lambda q: ps(-1, torso=26, head=10, a1=(66+10*math.sin(q*13), 60), a2=(-20, 10), l1=(30, -6), l2=(-10, -30)), .16, inout), (T['no']+.2, ps(-1, torso=10, head=10, a1=(30, 40)), .2, inout), (T['walk']+.2, ps(1, torso=0, head=4, a1=(20, 30)), .2, inout), (T['sad'], ps(1, torso=14, head=24, a1=(8, 6), a2=(-2, 0)), .25, inout), (T['idea'], ps(1, torso=-6, head=-10, a1=(120, 178), a2=(-20, 10)), .12, back)]
def sound(m):
    m.M('hajimetenootsukai', .1, T['toy'], 0, .95, .1, .3); m.M('noranekonosakamori', T['walk'], T['jump']+.02, 0, .9, .1, .1); m.M('hinatabokko', T['sit'], DUR, 0, 1.05, .1, .6)
    m.E(T['bell'], 'door_chime1', .5, .9); m.E(T['open'], 'open_bedroom_door', .5, pan=.4); m.E(T['push']+.1, 'put_heavy_box', .5, .6, pitch=.8); m.E(T['push']+.75, 'put_heavy_box', .9); m.E(T['push']+.78, 'surprise', .3, .5); m.E(T['bye']+.55, 'close_door', .5, pan=.4)
    m.E(T['cut'], 'break_cardboard1', .5, .45); 
    for i, k in enumerate(('o1', 'o2', 'o3', 'o4', 'o5', 'o6')): m.E(T[k]-.03, 'break_cardboard2' if i % 2 else 'break_cardboard3', .5-.04*i, .3); m.E(T[k]+.1, 'poyo', .4, pitch=.8+.16*i); m.E(T[k]+.45, 'put_cardboard_box', .3, pitch=.9+.12*i) if i > 0 else None
    m.E(T['o3']+.25, 'by_chance', .2); m.E(T['tiny']+.05, 'Jpn_S_drum', .3, .7, fo=.1); m.E(T['toy'], 'sp_glock', .5); [m.put(T['toy']+.1+i*.22, ding([2637, 5274, 7040], .25, 16), .16) for i in range(8)]; m.E(T['show']-.7, 'cat3a', .3, pan=-.4)
    m.E(T['jump'], 'swish1_1', .3, .3); m.E(T['jump']+.36, 'put_cardboard_box', .6); m.E(T['sit']+.1, 'cat_purring', .4, 1.6, fo=.4); m.E(T['sad'], 'loser', .3, .7, fo=.2); m.E(T['idea'], 'sp_glock', .5); m.E(T['inb']-.1, 'swish1_1', .3, .3); m.E(T['inb']+.18, 'put_cardboard_box', .7); m.E(T['bell2'], 'door_chime1', .5, .9); m.E(T['post2'], 'open_bedroom_door', .5, pan=.4); m.E(T['post2']+.25, 'by_chance', .24, pan=.3); m.E(T['join'], 'swish1_1', .3, .3); m.E(T['join']+.33, 'put_cardboard_box', .7, pan=.3); m.E(T['zz']+.1, 'snoring', .22, 1.0)
if __name__ == '__main__': main(paint, sound, DUR)
