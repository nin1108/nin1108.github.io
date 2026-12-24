"""5. サプライズ: 明かりをつける前に、ひとり踊り出してしまった"""
from kit import *
DUR = 19.2; man = P_(HERO, scale=1.5)
FR = [(P_(DAD, scale=1.4), 262, 1), (P_(GIRL, 'f', scale=1.4), 400, 1), (P_(KID, 'm', 8, scale=1.6), 540, 1), (P_(WIFE, 'w', scale=1.4), 680, -1), (P_(0xFF6B5AA8, scale=1.45), 822, -1)]
T = dict(peek=.4, door=1.3, inn=1.7, shut=2.1, bag=2.5, strip=2.9, dance=3.9, slide=6.0, mic=7.1, spin=8.6, light=9.9, pop=11.3, dead=11.9, clap=13.0, all=13.9, cake=16.4, off=18.5)
def lit(t): return 1 if on(t, T['light'], T['off']) else 0
def sofa_(c, L): sofa(c, 540, FL-10, 700, mixc(0xFF2C3A58, 0xFF5F8FA8, L))
def eyeset(c, x, y, t, i, wide=1.):
    """暗やみに光る目"""
    b = 0 if (t*1.3+i*.37) % 1.7 < .1 else 1; [c.drawOval(skia.Rect.MakeLTRB(x+dx-11, y-15*wide*b-1, x+dx+11, y+15*wide*b+1), P(WHITE)) for dx in (-15, 15)]; [circ(c, x+dx+LOOK[0], y+2, 5.5, INK) for dx in (-15, 15)] if b else None
LOOK = [0]
def party_hat(c, w, f, col):
    r = w['r']
    with onhead(c, w, f): poly(c, [(-r*.62, -r*.75), (r*.62, -r*.75), (0, -r*2.3)], col); [circ(c, d*r*.24, -r*q, r*.13, WHITE) for d, q in ((-1, 1.05), (.9, 1.2), (0, 1.6))]; circ(c, 0, -r*2.3, r*.24, GOLD)
def groove(q, f=1):
    """おどり。4 つの動きをくり返す"""
    b = q*2.4; i = int(b) % 4; u = b % 1; s = math.sin(b*math.pi*2); y = 14*abs(s)
    A = [ps(f, torso=-8, head=-6, a1=(150, 172), a2=(-30, -80), l1=(24, -4), l2=(-20, -16)), ps(f, torso=10, head=8, a1=(30, 100), a2=(-150, -172), l1=(20, 0), l2=(-26, -30)), ps(f, torso=-6, head=8, a1=(100, 178), a2=(-100, -178), l1=(34, -20), l2=(-34, -8)), ps(f, torso=8, head=-8, a1=(92, 60), a2=(-92, -60), l1=(14, -10), l2=(-14, 4))]
    p = mix(A[i-1], A[i], back(min(1, u/.32))); p['y'] = y; return p
def boxers(c, w):
    h, a, b = w['hip'], w['l1e'], w['l2e']
    for e in (a, b): capsule(c, h, (lerp(h[0], e[0], .55), lerp(h[1], e[1], .55)), 40, 36, P(WHITE))
    [heart(c, h[0]+dx, h[1]+dy, .34, 0xFFE8493A) for dx, dy in ((-16, 0), (14, 8), (0, 30))]
def paint(c, t):
    L = lit(t); v = camk(t, (0, (540, 1040, 1.1)), (T['dance'], (540, 1060, 1.22), .5), (T['mic']-.1, (520, 1000, 1.45), .4), (T['spin'], (540, 1060, 1.2), .3), (T['light'], (540, 1010, 1.04), .12), (T['dead']+.1, (540, 960, 1.35), .8), (T['clap'], (540, 1020, 1.08), .4)); party = t > T['all']-.1 and L
    with view(c, v, shake(t, (T['light'], 14))):
        room(c, mixc(0xFF232A4C, 0xFFFCEBCB, L), None, mixc(0xFF241F38, 0xFFD3AE82, L)); wind(c, 90, 470, 240, 300, 1, t)
        if True:                                             # 飾りつけ
            for i in range(9): x = -40+i*145; col = mixc(0xFF2E3660, CONF[i % 5], L); poly(c, [(x, 330+50*math.sin(i*.9)), (x+110, 330+50*math.sin((i+1)*.9)), (x+55, 450+50*math.sin((i+.5)*.9))], col)
            [(poly(c, [(x, y+70), (x+8*math.sin(t+i), y+330)], mixc(0xFF39426E, INK, .5*L), stroke=3, close=False), c.drawOval(skia.Rect.MakeLTRB(x-50, y-60, x+50, y+64), P(mixc(0xFF39426E, CONF[i % 5], L)))) for i, (x, y) in enumerate(((430, 620), (520, 560), (610, 630)))]
        door(c, 940, GT, 280, 660, back(prog(t, T['door'], .18))*(1-prog(t, T['shut'], .18)), mixc(0xFF3A4568, 0xFFB98A5E, L), 0xFFFFE9B0); lampst(c, 40, FL-6, L)
        if on(t, T['door'], T['shut']+.15) and not L: poly(c, [(800, GT), (1080, GT), (1180, FL+300), (520, FL+300)], 0xFFFFE9B0, a=.35*(1-prog(t, T['shut'], .15)))
        # 隠れている人たち
        LOOK[0] = 5 if t < T['inn']+.3 else clamp((MX(t)-540)/60, -5, 5)
        c.save(); c.clipRect(skia.Rect.MakeLTRB(-900, -2000, 2000, FL-60))
        for i, (who, x, f) in enumerate(FR):
            col = mixc(mixc(who.col, 0xFF232A4C, .72), who.col, L); w_ = who(col=col); bx = x
            if not party:
                hy = FL-20-(120 if i == 2 else 0)*0; dn = lerp(46, 0, prog(t, T['peek']+i*.1, .3)) if t < T['door']-.2 else 0; dn += 80*pulse(t, T['door']-.15, T['inn']+.5, .1, .2)
                if L: pz = ps(f, torso=-2 if t < T['clap'] else 0, head=-4, a1=(110, 140), a2=(-10, 10)) if t < T['clap'] else ps(f, torso=0, a1=(70+20*abs(math.sin(t*15+i)), 112), a2=(60-20*abs(math.sin(t*15+i)), 108))
                else: pz = ps(f, torso=10, head=-6, a1=(100, 150), a2=(90, 140))
                y_ = FL-60+(0 if L else 190+dn); w = fig(c, w_, bx, y_, pz, g=False); party_hat(c, w, f, mixc(0xFF39426E, CONF[(i+1) % 5], L))
                if not L and (t > T['peek']+i*.12): wide = 1.35 if t > T['strip']+.4 else 1; eyeset(c, w['head'][0]+f*8, w['head'][1]-4, t, i, wide*.8 if on(t, T['door']-.15, T['inn']) else wide); (sweat(c, *w['head'], t+i*.3, 1) if t > T['dance']+1 else None)
                elif L:
                    h = w['a1h']; poly(c, [(h[0]-f*10, h[1]+12), (h[0]+f*44, h[1]-56), (h[0]+f*70, h[1]-26)], CONF[i % 5]); 
                    if t < T['clap']: eyeset(c, w['head'][0]+f*8, w['head'][1]-4, t+i*.2, i, 1.2)
        c.restore()
        sofa_(c, L) if not party else sofa_(c, 1)
        # 主人公
        if on(t, T['door']+.1, T['off']+.12):
            x = MX(t); p = A_(t, *ACT) if not party else None; j = 0
            if party: p = groove(t); 
            col = mixc(mixc(HERO, 0xFF232A4C, .35), HERO, L); y = FL+110 if t > T['inn']+.4 else lerp(GT+16, FL+110, prog(t, T['inn'], .4)); blush = pulse(t, T['light']+.5, T['all'], .3, .3); w = fig(c, man(col=mixc(col, 0xFFFF2A1A, .5*blush)), x, y, p); 
            if t > T['strip']+.35: boxers(c, w)
            if on(t, T['bag']-1.4, T['bag']): h = w['a2h']; rect(c, h[0]-56, h[1], 112, 80, mixc(0xFF1C2138, 0xFF6B4A33, L), r=12)
            if on(t, T['mic']-.2, T['light']+.0): h = w['a1h']; capsule(c, (h[0], h[1]+26), (h[0]+6, h[1]-34), 13, 13, P(INK)); circ(c, h[0]+8, h[1]-44, 20, 0xFF8E9AA6); [note(c, x+(-190, 190)[i % 2], 900-140*((t*.9+i*.35) % 1), 1.5, math.sin(math.pi*((t*.9+i*.35) % 1)), GOLD) for i in range(3)]
            if on(t, T['dance'], T['mic']): [note(c, x+(-230, 220, -160)[i], 880-160*((t*.8+i*.33) % 1), 1.4, math.sin(math.pi*((t*.8+i*.33) % 1)), GOLD) for i in range(3)]
            if on(t, T['slide'], T['slide']+.7): [rect(c, x-300-i*70, FL+20+i*30, 150, 9, WHITE, r=4, a=.5) for i in range(3)]
            if on(t, T['light']+.2, T['all']-.2): sweat(c, *w['head'], t, 3)
            if party: party_hat(c, w, p['face'], 0xFFE8493A)
            if on(t, T['light']+.02, T['light']+.5): impact(c, w['head'][0], w['head'][1], t, T['light'], 90, INK, .4, 14)
        # 脱ぎすてたもの
        for i, (a, x1, y1, col) in enumerate(((T['bag'], 110, FL+290, 0xFF6B4A33), (T['strip']+.1, 330, FL+320, 0xFF3F6FA8), (T['strip']+.35, 880, FL+240, 0xFF4A5560))):
            if t > a:
                q = min(1, (t-a)/.45); x0 = MX(a); cx, cy = lerp(x0, x1, q), lerp(FL-280, y1, q)-300*math.sin(math.pi*q); col = mixc(mixc(col, 0xFF232A4C, .5), col, L)
                with at(c, cx, cy, 1, 300*q*(1 if i else 0)): 
                    if i == 0: rect(c, -56, -70, 112, 80, col, r=12); rect(c, -24, -86, 48, 22, col, r=9, stroke=8)
                    elif i == 1: poly(c, [(-60, -40), (60, -40), (92, 0), (58, 14), (46, -4), (46, 44), (-46, 44), (-46, -4), (-58, 14), (-92, 0)], col)
                    else: poly(c, [(-44, -50), (44, -50), (56, 50), (12, 50), (0, -10), (-12, 50), (-56, 50)], col)
        if party:                                              # みんなで同じおどり
            for i, (who, x, f) in enumerate(FR):
                if i == 2: continue
                xx = [130, 330, 0, 750, 950][i]; y = FL+20 if i in (1, 3) else FL+150; w = fig(c, who, xx, y, groove(t+.0, f)); party_hat(c, w, f, CONF[(i+1) % 5])
            w = fig(c, FR[2][0], 540, FL+290, groove(t)); party_hat(c, w, 1, CONF[3])
            q = prog(t, T['cake']-.2, .3); 
        mark(c, '…', 790, 700, t, T['light']+.55, INK, .7, 190)
        if t > T['pop']: f = FR[4][2]; popper(c, 720, 860, t, T['pop'], -1, 2, 14); impact(c, 720, 860, t, T['pop'], 40, 0xFFE8493A, .3, 9)
        if t > T['all']: popper(c, 60, 1000, t, T['all'], 1, 4, 40); popper(c, 1020, 1000, t, T['all'], -1, 5, 40); confetti(c, t, T['all']+.2, 90, 6, 100, 560)
        if on(t, T['cake'], T['off']): k = back(prog(t, T['cake'], .25)); cake(c, 540, 640-20*abs(math.sin(t*7.5)), 1.35*k, 3, t); lines(c, 540, 560, 18, 250, 310, GOLD, k, 0, 360, 11)
        dim(c, .25*(1-L), 0xFF12172F)
    if t > T['off']+.3: dim(c, inout(prog(t, T['off']+.3, .35)), 0xFF12172F)
    if t < .35: dim(c, 1-prog(t, 0, .35), 0xFF12172F)
def MX(t): return seg(t, (T['door'], 960), (T['inn'], 940), (T['bag'], 620), (T['dance'], 540), (T['slide'], 420), (T['slide']+.6, 760, out), (T['mic']-.2, 540), (T['light']-.35, 540), (T['light']-.05, 210), (T['all']-.1, 210)) if t < T['clap']+.4 else seg(t, (T['clap']+.4, 210), (T['all'], 540))
ACT = [(0, ps(-1, torso=2)), (T['inn'], lambda q: wk(-MX(q)/260, -1), .1, inout), (T['bag'], ps(-1, torso=-10, a1=(110, 130), a2=(-60, -40)), .1, back), (T['strip'], ps(-1, torso=-4, a1=(160, 184), a2=(-160, -184)), .12, back), (T['strip']+.3, ps(-1, torso=30, a1=(30, 10), a2=(20, 0), l1=(60, -30), l2=(0, 0)), .12, out), (T['strip']+.6, ps(1, torso=-8, head=-4, a1=(60, 130), a2=(-60, -130), l1=(16, 0), l2=(-16, -8)), .14, back), (T['dance'], lambda q: groove(q-T['dance'], 1), .1, inout), (T['slide'], ps(1, torso=-30, head=20, a1=(120, 150), a2=(100, 140), l1=(70, -50), l2=(-20, -110)), .1, out), (T['slide']+.75, lambda q: groove(q, -1), .12, inout),
    (T['mic']-.15, lambda q: ps(1, torso=-14+8*math.sin(q*7), head=-12, a1=(60, 156), a2=(-120+20*math.sin(q*7), -150), l1=(24, 0), l2=(-20, -14)), .14, back), (T['spin'], lambda q: ps(1 if int(q*9) % 2 else -1, torso=0, head=-6, a1=(100, 120), a2=(-100, -120), l1=(10, 0), l2=(-10, -30))), (T['spin']+.65, ps(-1, torso=-6, a1=(150, 170), a2=(-70, -40), l1=(24, 0), l2=(-24, -20)), .1, back), (T['light']-.35, lambda q: wk(-MX(q)/200, -1), .08, inout), (T['light']-.06, ps(-1, torso=8, a1=(110, 110), a2=(-20, 0)), .06, out), (T['light']+.22, ps(1, torso=-10, head=-10, a1=(40, -60), a2=(20, -50), l1=(20, -20), l2=(-6, 10)), .1, back), (T['dead'], ps(1, torso=16, head=22, a1=(30, -46), a2=(16, -40), l1=(14, -14), l2=(-4, 8)), .4, inout), (T['clap']+.4, lambda q: wk(MX(q)/220, 1), .12, inout)]
def sound(m):
    m.E(.1, 'insects_sing_in_fall1', .05, 1.6, 8, fo=.4); m.steps(.5, 1.25, .3, .14, .4); m.E(T['door'], 'open_bedroom_door', .5, pan=.4); m.steps(T['inn'], T['bag'], .26, .24, .2); m.E(T['shut']+.05, 'close_door', .5, pan=.4); m.E(T['bag']+.42, 'put_large_bag', .5, pan=-.2); m.E(T['strip']+.05, 'swish1_1', .4, .3); m.E(T['strip']+.35, 'swish1_2', .4, .3)
    m.M('happytime', T['dance']-.1, T['light']-.01, 20, 1.2, .02, .02); m.E(T['slide'], 'swish2_1', .4, .5); m.E(T['mic']-.15, 'poyo', .3); [m.E(T['spin']+i*.2, 'swish1_1', .26, .2) for i in range(3)]; m.E(T['spin']+.66, 'stamp', .4, .3)
    m.E(T['light']-.03, 'wall_switch1', .8, .3); m.E(T['light']+.02, 'large_drum1', .2, 1.); m.E(T['light']+.6, 'clock_ticking', .3, 1.0, 0); m.E(T['pop'], 'party_popper1', .5); m.E(T['dead'], 'crow1', .3, .9, fo=.2); m.E(T['clap'], 'short_clap4', .4, 1.2, fo=.3); m.E(T['clap']+.1, 'pop_into_head1', .2, .4)
    m.M('happytime', T['all']-.1, DUR, 20, 1.25, .03, .5); m.E(T['all'], 'party_poppers4', .5); m.E(T['all']+.05, 'cheers1', .45, 3.2, 3, fo=1.4); m.E(T['cake'], 'sp_glock', .5); m.E(T['cake']+.05, 'party_popper1', .4); m.E(T['off'], 'wall_switch1', .7, .3)
if __name__ == '__main__': main(paint, sound, DUR)
