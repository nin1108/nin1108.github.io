"""28. 綱引き: 助っ人が、どんどん増える"""
from kit import *
DUR = 19.4; RED_, BLU = 0xFFE5583A, 0xFF2F6FB0
T = dict(go=1.0, r1=2.4, b1=3.7, r2=5.0, b2=6.3, r3=7.6, b3=8.9, still=10.0, baby=10.9, grab=12.0, tug=12.6, fly=12.75, land=13.7, wow=14.2, cup=15.0, all=15.8, pull=17.4, end=18.7)
def off(t): return seg(t, (0, 0), (T['go'], 0), (T['go']+.7, -26), (T['r1']-.3, 26), (T['r1']+.3, 30), (T['b1']-.2, -110), (T['b1']+.3, -110), (T['r2']-.2, 100), (T['r2']+.3, 100), (T['b2']-.2, -130), (T['b2']+.4, -130), (T['r3']-.2, 130), (T['r3']+.4, 130), (T['b3']-.2, -140), (T['b3']+.5, -140), (T['still'], 0), (T['tug'], 0), (T['fly']+.1, -700, out)) if t < T['end'] else 0
def ele(c, x, y, f, t, s=1., tr=0):
    with at(c, x, y, s, 0, s*f):
        shadow(c, -220, 200, 4, 1.6); col = 0xFF8FA0B4; dk = mixc(col, INK, .14); [rect(c, dx-34, -150, 68, 150, dk if i % 2 else col, r=22) for i, dx in enumerate((-130, -70, 60, 120))]; c.drawOval(skia.Rect.MakeLTRB(-200, -360, 190, -90), P(col)); circ(c, 190, -310, 104, col); c.drawOval(skia.Rect.MakeLTRB(90, -400, 190, -220), P(dk)); circ(c, 232, -330, 11, INK); circ(c, 235, -334, 4, WHITE); q = skia.Path(); q.moveTo(270, -290); q.cubicTo(340, -260, 330, -200, 330+tr, -190); c.drawPath(q, P(col, stroke=50)); poly(c, [(250, -240), (290, -216)], WHITE, stroke=16, close=False); poly(c, [(-196, -260), (-232, -200)], dk, stroke=13, close=False); poly(c, [(130, -404), (246, -404)], 0xFFE5583A, stroke=20, close=False)
def band(c, w, f, col):
    with onhead(c, w, f): r = w['r']; poly(c, [(-r*.95, -r*.3), (r*.95, -r*.3)], col, stroke=r*.3, close=False); poly(c, [(-r*.9, -r*.3), (-r*1.6, r*.1)], col, stroke=r*.2, close=False)
def PULL(f, q, k=1): b = 2.5*math.sin(q*26)*k; return ps(f, torso=-30+b, head=14, a1=(66, 76), a2=(74, 84), l1=(44, 26), l2=(10, 8))
R = [(HERO, 'm', 1.42, 30, 0, 330, 0), (WIFE, 'w', 1.36, 30, 0, 215, 0), (0xFFB0568F, 'f', 1.3, 80, .7, 100, 'r1')]
B = [(DAD, 'm', 1.45, 30, 0, 750, 0), (0xFF3F8F8A, 'm', 1.38, 30, 0, 865, 0), (0xFF6B5AA8, 'm', 1.75, 40, 0, 985, 'b1')]
def paint(c, t): _paint(c, t); flash(c, t, T['end'], .4)
def _paint(c, t):
    zo = camk(t, (0, (540, 1060, 1.12)), (T['r1'], (500, 1050, 1.02), .4), (T['b1'], (580, 1050, 1.0), .4), (T['r2'], (500, 1030, .86), .4), (T['b2'], (590, 1030, .8), .4), (T['r3'], (400, 980, .55), .5), (T['b3'], (560, 980, .47), .5), (T['still'], (540, 980, .47), .3), (T['baby'], (420, 1220, 1.7), .7), (T['tug']-.15, (480, 1180, 1.4), .1), (T['fly'], (640, 960, .6), .25), (T['land']+.1, (560, 1060, .96), .5), (T['cup'], (520, 1080, 1.14), .4), (T['pull']-.3, (540, 1040, 1.0), .4), (T['end'], (540, 1060, 1.12), .3))
    with view(c, zo, shake(t, (T['fly'], 26), (T['land'], 24))+(3*math.sin(t*46) if on(t, T['still'], T['baby']) else 0)):
        c.drawRect(skia.Rect.MakeLTRB(-3000, -5000, 4000, -899), P(0xFF7CC8EE)); grad(c, -900, GT, 0xFF7CC8EE, 0xFFEFF8F6, -3000, 4000); [cloud_(c, x+20*math.sin(t*.4+i), y, s) for i, (x, y, s) in enumerate(((100, 430, 1.5), (900, 330, 1.3), (-500, 300, 1.8), (1600, 480, 1.7), (500, 60, 1.6), (-900, 640, 1.4), (2000, 100, 1.8)))]; [c.drawOval(skia.Rect.MakeLTRB(x0, 1190+i % 2*40, x0+1300, 2300), P(mixc(0xFF8CC56A, WHITE, .3-.1*(i % 2)))) for i, x0 in enumerate(range(-2400, 3000, 700))]; rect(c, -3000, GT, 7000, 2500, 0xFFE4C79A); rect(c, -3000, GT, 7000, 12, 0xFFC9A877)
        for i in range(-14, 26): x = i*170; q = 330+40*math.sin(i*1.3); poly(c, [(x, 640+46*math.sin(i*.8)), (x+130, 640+46*math.sin((i+1)*.8)), (x+65, 760+46*math.sin((i+.5)*.8))], CONF[i % 5])
        o = off(t); ry = FL-196; lost = t > T['fly'] and t < T['end']; rect(c, 534, FL+10, 12, 220, WHITE); pull_ = on(t, T['go'], T['fly']); yy = FL+60
        # 綱
        _ = 0; Lx = -30 if t < T['r1'] else -150 if t < T['r2'] else -420 if t < T['r3'] else -880; Rx = 1090 if t < T['b1'] else 1180 if t < T['b2'] else 1360 if t < T['b3'] else 1980
        if not lost or t < T['land']: 
            j = 3*math.sin(t*40)*pull_; a, b = Lx+o, (Rx+o if not lost else Rx+o-300); q = skia.Path(); q.moveTo(a, ry); [q.lineTo(lerp(a, b, k/40), ry+j*math.sin(k)+(60*math.sin(k*.6+t*20)*prog(t, T['fly'], .2) if lost else 0)) for k in range(41)]; c.drawPath(q, P(0xFFC9A06A, stroke=24)); c.drawPath(q, P(0xFFA87F4C, stroke=6)); rect(c, 540+o-14, ry-22, 28, 90, 0xFFFFD75A, r=5)
        else: q = skia.Path(); q.moveTo(-60, FL+230); q.cubicTo(200, FL+180, 420, FL+300, 760, FL+236); c.drawPath(q, P(0xFFC9A06A, stroke=24))
        fu = clamp((t-T['fly'])/(T['land']-T['fly'])); 
        def person(d, tm, i):
            col, kd, s, ag, old, x, a = d; f = 1 if tm == 'r' else -1; a_ = T[a] if a else -9
            if t < a_-.7: return
            who = P_(col, kd, ag, scale=s, old=old); xx = x+o; y = yy; p = PULL(f, t+i*.3) if pull_ else ps(f, torso=-6, head=4, a1=(60, 80), a2=(66, 88), l1=(18, 6), l2=(-10, -4)); g = None
            if t < a_: q = prog(t, a_-.7, .7); xx = lerp(-700 if tm == 'r' else 1800, x+o, q); p = rn(rx(xx, who)*f, f)
            if t > T['end']: xx = x
            elif t > T['fly']:
                if tm == 'b': xx = lerp(x, [430, 640, 850][i], out(fu)); y = yy+40-460*math.sin(math.pi*fu)*(1+.2*i); p = ps(-1, rot=-360*fu*(1 if i % 2 else -1), torso=0, a1=(150, 170), a2=(-150, -170), l1=(30, 10), l2=(-30, -20)); g = yy+40
                else: xx = x-60*out(fu); p = ps(1, torso=-20, head=-8, a1=(120, 160), a2=(-110, -150), l1=(40, 0), l2=(-20, -30)) if fu < 1 else None
                if fu >= 1:
                    y = yy+(60 if tm == 'b' else 0); up_ = t > T['wow']+.5; xx = xx if t < T['cup'] else lerp(xx, [330, 210, 100][i] if tm == 'r' else [640, 760, 890][i], inout(prog(t, T['cup'], .5))); ch = abs(math.sin((t-T['cup'])*7+i))*70*on(t, T['cup']+.3, T['pull']-.3)
                    if tm == 'b' and not up_: p = ps(-1, rot=88, torso=0, head=4, a1=(150+10*math.sin(t*9+i), 168), a2=(-20, -10), l1=(10, 4), l2=(-12, -8))
                    else: p = ps(f, torso=6, head=14, a1=(40, 110), a2=(30, 104)) if t < T['cup'] else ps(f, torso=-8, a1=(150, 172), a2=(-150, -172), l1=(14, 0), l2=(-14, -16)) if t < T['pull']-.2 else ps(f, torso=0, a1=(10, 14))
                    y -= ch; g = yy if tm == 'r' else yy+60
                    if t > T['pull']-.3: q = inout(prog(t, T['pull']-.3, .5)); xx, y = lerp(xx, x, q), lerp(y, yy, q); g = None
            if t > T['end']: p = ps(f, torso=-6, head=4, a1=(60, 80), a2=(66, 88), l1=(18, 6), l2=(-10, -4))
            if t > T['end'] and a: return
            w = fig(c, who, xx, y, p, g=g); band(c, w, p['face'], RED_ if tm == 'r' else BLU)
            if pull_ and (t*1.1+i*.37) % 1 < .8 and t > T['go']+.5: sweat(c, *w['head'], t+i*.4, 1)
            if on(t, T['land'], T['wow']+.5) and tm == 'b': dizzy(c, w['head'][0], w['head'][1]-70, t+i)
        for i in (2, 1, 0): person(R[i], 'r', i); person(B[i], 'b', i)
        # 犬 (赤)、牛のように大きな助っ人 (青)、ゾウ
        def anim(kind, tm, a, x, back_x):
            if t < T[a]-.7 or t > T['pull']+.2: return
            f = 1 if tm == 'r' else -1; q = prog(t, T[a]-.7, .7); xx = lerp(back_x, x+o, q); y = yy+10
            if t > T['fly']:
                if tm == 'b': xx = lerp(x, 1250 if kind == 'bear' else 1560, out(fu)); y -= (300 if kind == 'bear' else 170)*math.sin(math.pi*fu)
                else: xx = x-60*out(fu)
                if t > T['pull']-.6: xx += f*-1*1600*prog(t, T['pull']-.6, .8)
            if kind == 'dogs': [dog(c, xx-i*170, y+i*14, f, t+i*.2, 'run' if q < 1 else 'stand', 1.15, 2 if t > T['fly'] else .3, g=None) for i in range(2)]
            elif kind == 'bear': bear(c, xx, y, f, t, q < 1, t > T['fly'] and fu < 1)
            else: ele(c, xx, y+(10 if t < T['fly'] or tm == 'r' or fu >= 1 else 0), f, t, 1.25, 8*math.sin(t*20))
        anim('dogs', 'r', 'r2', -190, -1300); anim('bear', 'b', 'b2', 1235, 2300); anim('ele', 'r', 'r3', -600, -2300)
        if t > T['b3']-.7: anim('ele', 'b', 'b3', 1630, 3300)
        for a, x in (('r1', 100), ('b1', 985), ('r2', -200), ('b2', 1240), ('r3', -520), ('b3', 1540)): mark(c, '!', x, FL-700 if a in ('r3', 'b3') else FL-620, t, T[a]-.1, RED_ if a[0] == 'r' else BLU, .55, 170)
        # 赤ちゃん
        if t > T['baby']-.3 and t < T['end']:
            bx = seg(t, (T['baby']-.3, 60), (T['grab']-.1, 418), (T['cup'], 418), (T['cup']+.4, 470), (T['pull']-.4, 470), (T['pull']+.4, 900)); by = FL+176; bab = P_(0xFFF0A92E, 'm', 1.2, scale=1.9)
            if t < T['grab']-.1: p = wk(bx/70, 1, .7, a1=(100, 120), a2=(-90, -110))
            elif t < T['fly']+.9: p = ps(1, torso=-2, head=-10, a1=(120, 130), a2=(110, 124)) if t < T['tug'] else ps(1, torso=-14, head=-6, a1=(-30, -10), a2=(-40, -20), l1=(20, 0), l2=(-10, -20))
            elif t < T['cup']: p = ps(1, torso=0, head=-4, a1=(20, 40), a2=(-20, 0))
            else: p = ps(1, torso=-4, head=-4, a1=(150, 170), a2=(-150, -170)) if t < T['pull']-.4 else wk(bx/70, 1, .7, a1=(100, 120), a2=(-90, -110))
            lift = 330*back(prog(t, T['cup'], .3))*(1-inout(prog(t, T['pull']-.6, .3))); w = fig(c, bab, bx, by-lift-60*abs(math.sin((t-T['cup'])*7))*(on(t, T['cup']+.3, T['pull']-.6)), p, g=by); 
            with onhead(c, w, 1): poly(c, [(0, -w['r']), (6, -w['r']*1.4), (16, -w['r']*1.3)], 0xFFF0A92E, stroke=8, close=False); rect(c, w['r']*.6, w['r']*.16, w['r']*.5, w['r']*.36, 0xFF5FA8D3, r=8)
            if on(t, T['cup'], T['pull']-.5): h = w['a1h']; trophy(c, h[0]-30, h[1]-6, 1.); lines(c, h[0]-30, h[1]-90, 16, 130, 180, GOLD, 1, 0, 360, 11)
            if on(t, T['grab']+.15, T['tug']): mark(c, '?', w['head'][0]+70, w['head'][1]-50, t, T['grab']+.1, INK, .5, 90)
        impact(c, 460, ry+60, t, T['fly'], 170, INK, .4, 16)
        for i, x in enumerate((430, 640, 850)): puff(c, x, yy+60, t, T['land']-.05+i*.05, 1.6, 0xFFF6E6C8)
        if on(t, T['wow'], T['cup']): [mark(c, '!?', x, 780, t, T['wow'], INK, .8, 140) for x in (240, 700)]
        if on(t, T['cup'], T['pull']): confetti(c, t, T['cup'], 80, 5, 0, 700, d=2.6)
        if t < T['go'] and t > .2: k = pulse(t, .2, T['go']-.05); front(c, 540, FL-10, 0xFF4A5560, .8*max(.01, k), 'm', a1=(168, 176), a2=(20, 10)); rect(c, 540+64, FL-480, 9, 90, INK); poly(c, [(600, FL-480), (690, FL-456), (600, FL-430)], 0xFF3F9A7A)
def bear(c, x, y, f, t, run_, tum):
    with at(c, x, y, 1.12, 0, 1.12*f): col = 0xFF8A5F42; dk = mixc(col, INK, .16); shadow(c, -110, 110, 2, 1.3); s = 14*math.sin(t*20)*run_; [rect(c, d*46-34+s*d, -120, 68, 120, dk if d < 0 else col, r=26) for d in (-1, 1)]; c.drawOval(skia.Rect.MakeLTRB(-120, -390, 110, -60), P(col)); c.drawOval(skia.Rect.MakeLTRB(-30, -330, 100, -110), P(0xFFC99C74)); circ(c, 20, -430, 84, col); [circ(c, 20+d*62, -494, 28, dk) for d in (-1, 1)]; c.drawOval(skia.Rect.MakeLTRB(40, -442, 124, -386), P(0xFFC99C74)); circ(c, 118, -424, 12, INK); circ(c, 58, -450, 8, INK); capsule(c, (30, -320), (150, -250), 34, 28, P(dk)); poly(c, [(-60, -480), (96, -480)], BLU, stroke=20, close=False)
def trophy(c, x, y, s):
    with at(c, x, y, s): rect(c, -34, -16, 68, 18, 0xFF8A5F42, r=4); rect(c, -9, -50, 18, 40, 0xFFE0A526); q = skia.Path(); q.moveTo(-50, -150); q.lineTo(50, -150); q.cubicTo(46, -70, 24, -50, 0, -48); q.cubicTo(-24, -50, -46, -70, -50, -150); q.close(); c.drawPath(q, P(GOLD)); [c.drawArc(skia.Rect.MakeLTRB(d*56-24, -140, d*56+24, -86), 0, 360, False, P(0xFFE0A526, stroke=10)) for d in (-1, 1)]; star(c, 0, -106, 24, WHITE)
def sound(m):
    m.M('natsuyasuminotanken', T['go'], T['still'], 14, .95, .05, .1); m.M('shinobiashi', T['baby'], T['tug']-.05, 0, .8, .2, .03); m.M('rokuninnorappafuki', T['cup'], DUR, 2, 1.1, .1, .4)
    m.E(0, 'soccer_spectator', .1, T['still'], 2, fi=.2, fo=.3, loop=True); m.E(T['go']-.05, 'shrill_whistle1', .4, .6); [m.E(T['go']+.3+i*.6, 'limp', .14, .3) for i in range(14)]
    for a in ('r1', 'b1', 'r2', 'b2', 'r3', 'b3'): m.E(T[a]-.6, 'start_running' if a in ('r1', 'b1', 'r2') else 'g_robot_walk1', .3 if a in ('r1', 'b1', 'r2') else .4, .6, fo=.1); m.E(T[a], 'poyo', .4, pitch=dict(r1=1., b1=.85, r2=1.2, b2=.7, r3=.6, b3=.5)[a])
    m.E(T['r2']-.3, 'maltese_dog6', .3, .5, pan=-.3); [m.put(T[a]-.1, np.convolve(2*((np.cumsum(330*(1+.5*np.sin(np.pi*snd.tt(.6)/.6)))/48000) % 1)-1, np.ones(12)/12, 'same')*np.hanning(int(.6*48000))**.5, .2, p) for a, p in (('r3', -.4), ('b3', .4))]; m.E(T['still'], 'heartbeats', .4, .9, 0)
    [m.E(T['baby']-.2+i*.17, 'dwarf_footsteps', .3, .14, .1+.14*(i % 3)) for i in range(7)]; m.E(T['grab'], 'poyo', .24, pitch=1.7); m.E(T['tug'], 'swish1_1', .4, .3); m.E(T['fly'], 'large_drum1', .6, 1.2); m.E(T['fly'], 'swish2_1', .5, .6); m.put(T['fly']+.1, sweep(1600, 400, .8), .16); m.E(T['land']-.05, 'put_heavy_box', .9); m.E(T['land']+.05, 'put_large_bag', .7); m.E(T['wow'], 'surprise', .3, .5); m.E(T['cup'], 'fanfare1', .4, 1.2, fo=.3); m.E(T['cup']+.1, 'cheers1', .4, 2.2, 3, fo=.8); m.E(T['cup'], 'party_popper1', .4)
if __name__ == '__main__': main(paint, sound, DUR)
