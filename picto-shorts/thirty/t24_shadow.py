"""24. 影: ひとりでに動きだした影ぼうし"""
from kit import *
DUR = 19.8; man = P_(HERO, scale=1.42); Y = FL+90; WB = GT-10                      # 男の足元、塀と地面の境目
T = dict(yawn=1.6, stop=2.5, snap=3.4, t1=4.0, t2=4.8, t3=5.6, caught=6.4, wave=7.1, d1=8.0, d2=9.2, both=10.4, five=12.0, sun=12.9, bye=13.7, dark=14.8, lamp=16.0, two=16.2, trio=16.8, end=18.9)
def night(t): return inout(prog(t, T['sun'], 1.9))*(1-inout(prog(t, T['end'], .7)))
def lampon(t): return (1 if t > T['lamp'] and not on(t, T['lamp']+.08, T['lamp']+.16) else 0)*(1-prog(t, T['end']+.1, .4))
def bg(c, t):
    n = night(t); L = lampon(t); ev = clamp(prog(t, T['sun']-.8, 1.2)); sky0 = mixc(mixc(0xFFF7A765, 0xFFE07850, ev), 0xFF1A2150, n); sky1 = mixc(0xFFFFE3AC, 0xFF46528E, n); c.drawRect(skia.Rect.MakeLTRB(-900, -2000, 2000, -99), P(sky0)); grad(c, -100, 900, sky0, sky1, -900, 2000); sy = lerp(520, 1000, inout(prog(t, T['sun']-.5, 2.2))) if t < T['end'] else lerp(1000, 520, prog(t, T['end'], .8)); glow(c, 200, sy, 420, 0xFFFFF0B8, .7*(1-n)); circ(c, 200, sy, 84, 0xFFFFF3CC, 1-n*.6); [circ(c, (i*197) % 1300-100, (i*89) % 600, 3.4, WHITE, n*(.4+.5*abs(math.sin(t*2+i)))) for i in range(26)]; [cloud_(c, x+12*math.sin(t*.4+i), y, s, mixc(0xFFFFEBC8, 0xFF5A659C, n)) for i, (x, y, s) in enumerate(((560, 380, 1.2), (900, 560, .9)))]
    wall = mixc(mixc(0xFFF6D9AE, 0xFFF0B98A, ev*.6), 0xFF4C5280, n); rect(c, -900, 700, 2900, WB-700, wall); rect(c, -900, 676, 2900, 40, mixc(0xFFC97F55, 0xFF39406C, n)); [rect(c, -900+i*200, 716, 5, WB-716, mixc(wall, INK, .1)) for i in range(15)]; [rect(c, -900, 716+i*170, 2900, 4, mixc(wall, INK, .08)) for i in range(5)]; rect(c, -900, WB, 2900, 1700, mixc(0xFFD9B48C, 0xFF3C4168, n)); rect(c, -900, WB, 2900, 14, mixc(0xFFB98F66, 0xFF2D3258, n))
    if L > 0:
        for x in (210, 870): glow(c, x, 880, 520, 0xFFFFF0B0, .62*L); c.drawOval(skia.Rect.MakeLTRB(x-300, Y-50, x+300, Y+90), P(0xFFFFF0B0, .28*L))
    for x in (120, 960): col = mixc(0xFF7A6150, 0xFF1E2448, n); rect(c, x-9, 560, 18, Y-560+10, col); rect(c, x-40, 540, 80, 24, col, r=8); poly(c, [(x-38, 560), (x+38, 560), (x+54, 620), (x-54, 620)], mixc(0xFFE9D9B8, 0xFFFFF3C4, L) if L else mixc(0xFFE9D9B8, 0xFF6A7098, n))
SH = [0xFF5A2A3E]
def shade(c, x, p, t, a=1., s=1.62, lean=0, y=None, col=None, eyes=None, tilt=0):
    """塀に映る大きな影。足元から塀へ折れて伸びる"""
    if a <= .01: return None
    y = WB if y is None else y; w = [None]; pn = skia.Paint(); pn.setAlphaf(clamp(a)); c.saveLayer(None, pn); c.save(); c.translate(x, y); c.skew(lean, 0); c.rotate(tilt); w = fig(c, P_(col or SH[0], scale=s), 0, 6, p, g=False)
    if eyes:
        with onhead(c, w, p['face']):
            r = w['r']
            for d in (.12, .62):
                if eyes == 'open': c.drawOval(skia.Rect.MakeLTRB(d*r-.17*r, -.34*r, d*r+.17*r, .26*r), P(WHITE)); circ(c, d*r+.05*r, 0, .09*r, INK)
                elif eyes == 'happy': c.drawArc(skia.Rect.MakeLTRB(d*r-.2*r, -.2*r, d*r+.2*r, .22*r), 190, 160, False, P(WHITE, stroke=.12*r))
                elif eyes == 'sleep': c.drawArc(skia.Rect.MakeLTRB(d*r-.2*r, -.3*r, d*r+.2*r, .12*r), 10, 160, False, P(WHITE, stroke=.12*r))
                else: c.drawOval(skia.Rect.MakeLTRB(d*r-.17*r, -.1*r, d*r+.17*r, .26*r), P(WHITE)); circ(c, d*r+.05*r, .08*r, .09*r, INK)
    m = {k: ((v[0]+x, v[1]+y) if isinstance(v, tuple) else v) for k, v in w.items()}; c.restore(); c.restore(); return m
def link(c, x0, x1, a=1.): poly(c, [(x0-26, Y+4), (x0+26, Y+4), (x1+46, WB+2), (x1-46, WB+2)], SH[0], a=.38*a)
def mx(t): return seg(t, (0, 180), (T['stop'], 400), (T['caught'], 400), (T['d1'], 330)) if t < T['end'] else seg(t, (T['end'], -160), (DUR, 180))
def groove(q, f=1):
    b = q*2.2; i = int(b) % 4; u = b % 1; A = [ps(f, torso=-10, a1=(150, 172), a2=(-40, -90), l1=(26, -4), l2=(-20, -16)), ps(f, torso=12, a1=(40, 110), a2=(-150, -172), l1=(20, 0), l2=(-28, -30)), ps(f, torso=0, a1=(100, 178), a2=(-100, -178), l1=(34, -20), l2=(-34, -8)), ps(f, torso=0, a1=(92, 20), a2=(-92, -20), l1=(16, -10), l2=(-16, 4))]; p = mix(A[i-1], A[i], back(min(1, u/.32))); p['y'] = 16*abs(math.sin(b*math.pi*2)); return p
WALK = lambda q: wk(wx(mx(q), man), 1)
WAVE_ = lambda q: ps(1, torso=-4, a1=(140, 164+20*math.sin(q*16)), a2=(-10, 0))
SPIN = lambda q: ps(1 if int(q*8) % 2 else -1, torso=0, head=-6, a1=(110, 130), a2=(-110, -130), l1=(10, 0), l2=(-30, -90))
HERO_A = [(0, WALK), (T['stop'], ps(1, torso=0, head=0), .15, inout), (T['stop']+.5, ps(-1, torso=-4, head=0, a1=(30, 60)), .14, back), (T['snap']+.25, ps(1, torso=0, a1=(10, 14)), .2, inout), (T['t1'], ps(1, torso=0, a1=(150, 172)), .1, out), (T['t1']+.45, ps(1, torso=0, a1=(10, 14)), .1, out), (T['t2'], ps(1, torso=0, a1=(92, 90), a2=(-92, -90), l1=(80, -10), l2=(0, 0)), .1, out), (T['t2']+.45, ps(1, torso=0), .1, out), (T['t3'], ps(-1, torso=26, head=-20, a1=(60, 30), a2=(-40, -20)), .1, out), (T['t3']+.4, ps(1, torso=0), .1, out), (T['caught'], ps(-1, torso=-14, head=-10, a1=(110, 150), a2=(-60, -20), l1=(24, 0), l2=(-14, -20)), .1, back), (T['wave']+.3, lambda q: ps(-1, torso=-2, a1=(130, 160+16*math.sin(q*14)), a2=(-10, 0)), .2, inout),
    (T['d1'], lambda q: groove(q-T['d1'], 1), .15, inout), (T['d2'], lambda q: ps(1, torso=-2, head=-6, a1=(60+18*abs(math.sin(q*9)), 110), a2=(50-18*abs(math.sin(q*9)), 104)), .15, inout), (T['both'], lambda q: groove(q, 1), .15, inout), (T['five']-.3, ps(1, torso=-14, a1=(130, 190), a2=(-40, 0)), .2, inout), (T['five'], ps(1, torso=16, head=-10, a1=(118, 122), a2=(-50, -20), l1=(30, 0), l2=(-20, -30)), .07, out), (T['five']+.45, ps(1, torso=-2, a1=(30, 60)), .2, inout), (T['sun']+.3, ps(1, torso=0, head=-10, a1=(40, 90)), .3, inout), (T['bye'], lambda q: ps(1, torso=0, a1=(130, 160+16*math.sin(q*12)), a2=(-10, 0)), .2, inout), (T['dark'], ps(1, torso=14, head=26, a1=(10, 8), a2=(-4, 0)), .4, inout), (T['lamp']+.1, ps(1, torso=-10, head=-14, a1=(70, 120), a2=(-60, -110)), .12, back), (T['two']+.4, ps(1, torso=-6, a1=(150, 172), a2=(-150, -172)), .12, back), (T['trio'], lambda q: groove(q, 1), .12, inout), (T['end'], WALK, 0, out)]
SHAD_A = [(0, WALK), (T['yawn'], lambda q: ps(1, torso=-16, head=-20, a1=(150, 178), a2=(-150, -178), l1=(10, 0), l2=(-8, -4)), .25, inout), (T['yawn']+.8, WALK, .12, inout), (T['stop'], lambda q: wk(q*1.8, 1), .05, inout), (T['stop']+.62, ps(1, torso=-14, head=8, a1=(60, 100), a2=(-60, -20), l1=(24, 4), l2=(-14, -10)), .08, back), (T['snap'], ps(1, torso=0, a1=(10, 14)), .1, out), (T['t1']+.16, ps(1, torso=0, a1=(150, 172)), .1, out), (T['t1']+.6, ps(1, torso=0, a1=(10, 14)), .1, out), (T['t2']+.24, ps(1, torso=0, a1=(92, 90), a2=(-92, -90), l1=(80, -10), l2=(0, 0)), .1, out), (T['t2']+.62, ps(1, torso=0), .1, out), (T['t3']+.1, ps(1, torso=-10, a1=(150, 210), a2=(-150, -210), l1=(24, 0), l2=(-24, 0)), .12, back), (T['caught']+.1, ps(-1, torso=-4, head=10, a1=(20, 150), a2=(-10, 0)), .15, back), (T['wave'], lambda q: ps(-1, torso=-2, a1=(130, 160+18*math.sin(q*14)), a2=(-10, 0)), .15, inout),
    (T['d1'], lambda q: ps(-1, torso=-2, head=-4, a1=(60+18*abs(math.sin(q*9)), 110), a2=(50-18*abs(math.sin(q*9)), 104)), .2, inout), (T['d2'], lambda q: SPIN(q) if (q-T['d2']) % .8 > .4 else groove(q*1.3, -1), .1, inout), (T['both'], lambda q: groove(q, 1), .12, inout), (T['five']-.3, ps(-1, torso=-14, a1=(130, 190), a2=(-40, 0)), .2, inout), (T['five'], ps(-1, torso=16, head=-10, a1=(104, 108), a2=(-50, -20), l1=(30, 0), l2=(-20, -30)), .07, out), (T['five']+.45, ps(-1, torso=-2, a1=(30, 60)), .2, inout), (T['sun']+.3, ps(-1, torso=4, head=16, a1=(20, 30)), .3, inout), (T['bye'], lambda q: ps(-1, torso=0, a1=(130, 160+16*math.sin(q*12)), a2=(-10, 0)), .2, inout), (T['end'], WALK, 0, out)]
def paint(c, t):
    v = camk(t, (0, (540, 1040, 1.06)), (T['yawn']-.1, (420, 1000, 1.16), .4), (T['stop']+.5, (540, 1020, 1.04), .4), (T['t1']-.2, (480, 1030, 1.14), .4), (T['caught'], (540, 1000, 1.08), .3), (T['bye']-.1, (520, 1040, 1.2), .5), (T['lamp'], (540, 1010, 1.02), .15), (T['end']-.1, (540, 1040, 1.06), .6))
    with view(c, v, shake(t, (T['five']+.03, 10))):
        bg(c, t); n = night(t); x = mx(t); SH[0] = mixc(0xFF6B3A4C, 0xFF20264E, n)
        p = A_(t, *HERO_A); a_sun = (1-prog(t, T['bye']+.5, 1.0)) if t < T['end'] else prog(t, T['end']+.1, .4)
        # 夕日の影
        if a_sun > 0:
            sx = x+150 if t < T['stop'] or t > T['end'] else seg(t, (T['stop'], 550), (T['stop']+.6, 800), (T['snap'], 800), (T['snap']+.12, 550), (T['caught'], 550), (T['d1'], 730), (T['sun'], 730), (T['bye']+1.4, 860)); sp = A_(t, *SHAD_A); ey = None; 
            if on(t, T['yawn'], T['yawn']+.8): ey = 'sleep'
            elif on(t, T['stop']+.35, T['snap']): ey = 'open'
            elif on(t, T['t3']+.1, T['caught']+.6): ey = 'open'
            elif on(t, T['wave'], T['sun']+.3): ey = 'happy'
            elif on(t, T['sun']+.3, T['end']): ey = 'half'
            stretch = 1.62+.5*prog(t, T['sun']-.3, 1.8); s_ = shade(c, sx, sp, t, .92*a_sun, stretch, 0, eyes=ey); link(c, x, sx, a_sun)
            if on(t, T['yawn']+.1, T['yawn']+.8): zz(c, s_['head'][0]+50, s_['head'][1]-40, t, WHITE, 1.1)
            if on(t, T['stop']+.6, T['snap']): mark(c, '!', s_['head'][0]+60, s_['head'][1]-90, t, T['stop']+.62, INK, .5, 160)
            if on(t, T['d2'], T['both']): [spark4(c, s_['head'][0]+dx, s_['head'][1]+dy, 40*abs(math.sin(t*7+dx)), WHITE) for dx, dy in ((-190, 40), (180, -20), (-150, 260), (170, 280))]
            if on(t, T['bye'], T['bye']+1.2): [tear(c, s_['head'][0]-30, s_['head'][1]+40+70*((t*1.2) % 1), 1.6, .8*(1-((t*1.2) % 1))*a_sun)]
        # 街灯で影がふたつに
        L = lampon(t)
        if t > T['two'] and t < T['end']+.6:
            k = back(prog(t, T['two'], .25)); gp_ = A_(t, (0, ps(1, torso=-6, a1=(140, 170), a2=(-140, -170))), (T['two']+.35, ps(1, torso=-4, a1=(140, 165), a2=(-20, 0)), .1, back), (T['trio'], lambda q: groove(q, 1), .12, inout))
            for sx, sc in ((190, 1.5), (890, 1.5)): shade(c, sx, dict(gp_, face=1 if sx < 540 else -1), t, .85*min(1, L)*k, sc*max(.05, min(1.1, k)), 0, eyes='happy', col=0xFF20264E); (poly(c, [(x-26, Y+4), (x+26, Y+4), (sx+46, WB+2), (sx-46, WB+2)], 0xFF20264E, a=.4*L))
            if t > T['trio']: [note(c, 200+i*220, 760-90*((t*.9+i*.35) % 1), 1.7, 1-((t*.9+i*.35) % 1), GOLD) for i in range(4)]
        w = fig(c, man, x if t < T['five']-.3 or t > T['end'] else seg(t, (T['five']-.3, 330), (T['five'], 440), (T['dark'], 440), (T['two']+.4, 540)), Y, p)
        if t < T['stop'] or t > T['end']: [note(c, w['head'][0]+80+i*44, w['head'][1]-50-70*((t*.9+i*.5) % 1), 1.1, 1-((t*.9+i*.5) % 1)) for i in (0, 1)]
        mark(c, '?', w['head'][0]-90, w['head'][1]-60, t, T['stop']+.55, INK, .6, 140); mark(c, '!?', w['head'][0]-90, w['head'][1]-60, t, T['caught'], INK, .6, 140); mark(c, '…', w['head'][0], w['head'][1]-100, t, T['dark']+.4, WHITE, .75, 140)
        if on(t, T['five'], T['five']+.5): h = w['a1h']; impact(c, h[0]+24, h[1]-10, t, T['five']+.02, 80, WHITE, .4, 14); star(c, h[0]+24, h[1]-10, 60*pulse(t, T['five'], T['five']+.45), GOLD)
        if on(t, T['both'], T['five']-.3): [note(c, 200+i*260, 800-90*((t*.9+i*.35) % 1), 1.6, 1-((t*.9+i*.35) % 1), WHITE) for i in range(3)]
        dim(c, .32*n*(1-L*.7), 0xFF0F1438)
def sound(m):
    m.M('noranekonokuchibue', 0, T['stop'], 0, .95, .1, .1); m.M('shinobiashi', T['snap']+.2, T['caught'], 0, .8, .1, .05); m.M('ukiukilalala', T['d1'], T['five']+.1, 0, 1.15, .05, .1); m.M('houkagonoyuzora', T['sun']-.2, T['dark']+.5, 24, 1., .3, .4); m.M('ukiukilalala', T['trio']-.1, DUR, 16, 1.2, .05, .5)
    m.E(0, 'crow1', .14, 1., pan=.3); m.steps(.1, T['stop'], .38, .2); m.E(T['yawn'], 'poyo', .2, pitch=.7); m.E(T['stop']+.55, 'by_chance', .24); m.E(T['stop']+.62, 'pop_into_head1', .24, .4); m.E(T['snap'], 'swish1_1', .4, .3)
    for a, d in ((T['t1'], .16), (T['t2'], .24), (T['t3'], .1)): m.E(a, 'swish1_2', .24, .2); m.E(a+d, 'swish1_2', .16, .2, pitch=.8); m.E(a+d+.02, 'poyo', .16, pitch=.8)
    m.E(T['caught'], 'surprise', .5, .6); m.E(T['wave'], 'poyo', .3); m.E(T['wave']+.3, 'sp_celesta', .24); [m.E(T['d1']+.45*i, 'finger_snap', .3, .2) for i in range(1, 8)]; m.E(T['d2'], 'swish2_1', .24, .4); m.E(T['d2']+.8, 'swish2_1', .24, .4); m.E(T['five']+.02, 'short_clap1', .8, .2); m.E(T['five']+.05, 'sp_glock', .4)
    m.E(T['bye'], 'sp_higurashi', .16, 1.8, fi=.3, fo=.6); m.E(T['dark'], 'insects_sing_in_fall1', .12, 4.2, 7, fi=.4, fo=.5); m.E(T['lamp'], 'wall_switch1', .7, .3); m.E(T['two'], 'poyo', .4); m.E(T['two']+.12, 'poyo', .4, pitch=1.25); m.E(T['two']+.35, 'surprise', .24, .5); [m.E(T['trio']+.45*i, 'finger_snap', .26, .2) for i in range(1, 4)]
if __name__ == '__main__': main(paint, sound, DUR)
