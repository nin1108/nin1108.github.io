"""23. UFO: さらわれた先は、極楽だった"""
from kit import *
DUR = 20.0; man = P_(HERO, scale=1.42, acc=('tie',)); AL = 0xFF7DD9A0; UX = 560
T = dict(beam=1.7, up=2.3, in_=3.6, scan=4.2, low=5.0, bed=5.9, meal=7.0, mass=8.1, full=9.3, back=10.4, shine=11.4, walk=12.2, next_=13.0, line=13.6, come=15.0, see=15.9, tick=16.8, beam2=17.9, end=19.2)
def alien(c, x, y, t, s=1., f=1, arm=0, look=(0, 0), hold=None, eye='open', sh=True):
    if sh: shadow(c, x-50*s, x+50*s, y, .8)
    with at(c, x, y-5*abs(math.sin(t*7+x)), s, 0, s*f):
        [capsule(c, (d*16, -50), (d*20, -8), 13, 11, P(AL)) for d in (-1, 1)]; capsule(c, (0, -130), (0, -62), 32, 38, P(AL)); aa = math.radians(arm); capsule(c, (26, -128), (26+70*math.cos(aa), -128-70*math.sin(aa)), 13, 11, P(AL)); capsule(c, (-26, -128), (-62, -76), 13, 11, P(AL)); q = skia.Path(); q.moveTo(0, -140); q.cubicTo(-90, -160, -104, -290, 0, -290); q.cubicTo(104, -290, 90, -160, 0, -140); c.drawPath(q, P(AL)); [(poly(c, [(d*26, -284), (d*44, -330)], AL, stroke=8, close=False), circ(c, d*44, -334, 12, GOLD)) for d in (-1, 1)]
        for d in (-1, 1):
            if eye == 'happy': c.drawArc(skia.Rect.MakeLTRB(d*34-20, -236, d*34+20, -196), 190, 160, False, P(INK, stroke=9))
            else:
                with at(c, d*34, -214, 1, -d*14): c.drawOval(skia.Rect.MakeLTRB(-19, -28, 19, 28), P(INK)); circ(c, 6+look[0]*4, -10+look[1]*6, 7, WHITE)
        c.drawArc(skia.Rect.MakeLTRB(-12, -186, 12, -166), 20, 140, False, P(INK, stroke=5))
def ufo(c, x, y, t, s=1., beam=0, tilt=0):
    if beam > 0: poly(c, [(x-120*s, y+20), (x+120*s, y+20), (x+230, FL+60), (x-230, FL+60)], 0xFFFFF3A8, a=.55*beam); [c.drawOval(skia.Rect.MakeLTRB(x-150-70*k, lerp(y+60, FL+40, k)-16, x+150+70*k, lerp(y+60, FL+40, k)+16), P(WHITE, .5*beam, 7)) for k in [((t*.9+i/4) % 1) for i in range(4)]]; c.drawOval(skia.Rect.MakeLTRB(x-230, FL+36, x+230, FL+84), P(0xFFFFF3A8, .6*beam))
    with at(c, x, y, s, tilt):
        glow(c, 0, 0, 380, AL, .35); c.drawArc(skia.Rect.MakeLTRB(-120, -170, 120, 70), 180, 180, True, P(0xFFBFEFF6, .85)); alien(c, 0, -30, t, .36, 1, 40, sh=False); c.drawArc(skia.Rect.MakeLTRB(-120, -170, 120, 70), 180, 180, False, P(WHITE, .8, 7)); c.drawOval(skia.Rect.MakeLTRB(-270, -70, 270, 50), P(0xFF9AA6BC)); c.drawOval(skia.Rect.MakeLTRB(-270, -78, 270, 26), P(0xFFC6CFDF)); c.drawOval(skia.Rect.MakeLTRB(-130, 10, 130, 54), P(0xFFFFF3A8 if beam else 0xFF6A7690)); [circ(c, -210+i*70, -14+30*(1-((i-3)/3.4)**2)**.5, 13, CONF[(i+int(t*6)) % 5]) for i in range(7)]
def bat(c, x, y, k, lv, t):
    with at(c, x, y, max(.01, k)): rect(c, -118, -58, 216, 116, INK, r=24); rect(c, 100, -24, 20, 48, INK, r=7); rect(c, -102, -42, 184, 84, WHITE, r=12); col = 0xFFE8493A if lv < .3 else 0xFFF0B030 if lv < .7 else 0xFF4FBF7A; rect(c, -94, -34, 168*lv, 68, col, r=8, a=1 if lv > .2 or int(t*7) % 2 else .2); (poly(c, [(4, -30), (-24, 6), (-4, 6), (-14, 32), (18, -8), (-2, -8)], GOLD) if .1 < lv < .98 and t > T['bed'] else None)
def road(c, t):
    grad(c, -900, GT, 0xFF131A42, 0xFF55609C, -900, 2000); [circ(c, (i*197) % 1300-100, (i*131) % 900, 3.4, WHITE, .5+.5*abs(math.sin(t*2+i))) for i in range(34)]; circ(c, 200, 330, 60, 0xFFFFF3C4); city(c, t, 0, 0xFF2A346A, 1, n=9, seed=4); ground(c, 0xFF4A4F6E); [rect(c, -500+i*330, FL+300, 190, 16, WHITE, r=5, a=.35) for i in range(8)]; rect(c, 936, 620, 16, GT-600, 0xFF6B7290); rect(c, 850, 600, 100, 18, 0xFF6B7290, r=8); circ(c, 866, 632, 25, 0xFFFFF3C4); glow(c, 866, 640, 300, 0xFFFFF3C4, .4)
WHO = [(HERO, 'm', 1.42), (WIFE, 'w', 1.38), (DAD, 'm', 1.45), (GIRL, 'f', 1.36), (0xFF6B5AA8, 'm', 1.5)]
TIRED = lambda f, ph: wk(ph, f, .45, torso=20, head=26, a1=(14, 12), a2=(6, 4))
def paint(c, t):
    if on(t, T['in_'], T['back']): return inside(c, t)
    v = camk(t, (0, (540, 1040, 1.12)), (T['beam']-.3, (540, 960, 1.0), .5), (T['shine'], (540, 1040, 1.12), .4), (T['next_'], (540, 1000, 1.0), 0), (T['come'], (540, 940, .96), .5), (T['end'], (540, 1040, 1.12), .1))
    with view(c, v, 3*math.sin(t*46)*(on(t, T['beam'], T['in_']))):
        road(c, t)
        if t < T['next_']:
            uy = seg(t, (T['beam']-.7, -200), (T['beam'], 470, out), (T['in_'], 440)) if t < 5 else seg(t, (T['back'], 470), (T['shine'], 470), (T['shine']+.7, -300, lambda k: k*k)); bm = back(prog(t, T['beam'], .2)) if t < 5 else 1-prog(t, T['shine']-.1, .15); lift = inout(prog(t, T['up'], 1.2)) if t < 5 else 1-inout(prog(t, T['back']+.1, .8)); 
            if t > T['beam']-.7: ufo(c, UX+12*math.sin(t*2), uy, t, 1.15, max(0, bm), 3*math.sin(t*2.4))
            x = seg(t, (0, 130), (T['beam'], 500), (T['up'], UX)) if t < 5 else seg(t, (T['back'], UX), (T['walk'], UX), (T['next_'], 1250)); fresh = t > 5; y = FL+50-lift*760; sc = 1-.75*max(0, lift-.45)/.55 if lift > .45 else 1
            p = A_(t, (0, lambda q: TIRED(1, wx(seg(q, (0, 130), (T['beam'], 500)), man))), (T['beam']+.05, ps(1, torso=-8, head=-30, a1=(40, 80), a2=(-20, 0)), .15, back), (T['up'], lambda q: ps(1, torso=-6+8*math.sin(q*7), head=-20, a1=(130+20*math.sin(q*9), 150), a2=(-130+20*math.sin(q*8), -150), l1=(30+20*math.sin(q*11), 0), l2=(-30+20*math.sin(q*10), -40)), .15, inout), (T['back'], lambda q: ps(1, torso=-4, head=-6, a1=(110+8*math.sin(q*4), 130), a2=(-110, -130), l1=(10, 0), l2=(-14, -30)), 0, out), (T['shine']-.1, ps(1, torso=-10, head=-6, a1=(60, 150), a2=(-60, -150), l1=(18, 0), l2=(-18, 0)), .15, back), (T['walk'], lambda q: rn(q*2.8, 1), .12, inout)); w = fig(c, man(scale=1.42*sc), x, y, p, g=FL+50 if lift < .4 else False)
            if t < T['up'] or fresh and lift < .3: h = w['a2h']; rect(c, h[0]-52, h[1], 104, 76, 0xFF6B4A33, r=12)
            if t < T['beam']: bat(c, w['head'][0]+20, w['head'][1]-140, .6*pulse(t, .1, T['beam']-.1), .08, t); [circ(c, w['head'][0]+60+30*u, w['head'][1]+20, 12+10*u, WHITE, .5*(1-u)) for u in [(t*.9) % 1]]
            mark(c, '!?', x+110, 760, t, T['beam']+.05, WHITE, .6, 140)
            if fresh and t > T['shine']-.1: [spark4(c, w['head'][0]+dx, w['head'][1]+dy, 40*abs(math.sin(t*6+dx)), GOLD) for dx, dy in ((-130, 0), (140, 60), (-110, 260), (120, 300))]; bat(c, w['head'][0]+10, w['head'][1]-150, .6*pulse(t, T['shine'], T['walk']+.3), 1, t)
        else:                                                  # 次の日。うわさが広まっていた
            uy = seg(t, (T['come'], -260), (T['come']+.7, 430, out)); bm = back(prog(t, T['beam2'], .2)); q = inout(prog(t, T['beam2']+.2, 1.1))
            if t > T['come']: ufo(c, UX, uy, t, 1.15, max(0, bm), 3*math.sin(t*2.4))
            for i, (col, kd, s) in enumerate(WHO):
                a = T['next_']-.4+i*.35; tx = [560, 700, 420, 850, 280][i]; ht = t < a+.9; x = lerp(1250 if tx > 540 else -200, tx, prog(t, a, .9)); f = 1 if tx < 540 else -1; up_ = q*(780+i*20); who = P_(col, kd, scale=s*(1-.7*max(0, q-.5)/.5)); y = FL+50+(i % 2)*40-up_
                pp = TIRED(f, x*f/260) if ht else A_(t, (0, ps(f, torso=4, head=0, a1=(40, 110), a2=(30, 104))), (T['come']+.2, ps(f, torso=-6, head=-28, a1=(150, 170), a2=(30, 104)), .15, back), (T['tick'], ps(f, torso=-4, head=-16, a1=(130, 160), a2=(30, 104)), .15, inout), (T['beam2']+.15, lambda z: ps(f, torso=6*math.sin(z*6+i), head=-10, a1=(130, 150), a2=(-130, -150), l1=(24+14*math.sin(z*8+i), 0), l2=(-24, -30)), .2, inout)); w = fig(c, who, x, y, pp, g=None if up_ < 5 else FL+50 if up_ < 300 else False)
                if t < T['beam2']+.2: h = w['a2h']; pillow(c, h[0]+f*26, h[1]+20, 130, (0xFFE6ECF5, 0xFFF6D0DA, 0xFFD0E4F6, 0xFFF6EBC0, 0xFFDDF0D8)[i])
                if on(t, T['tick']+i*.1, T['beam2']): h = w['a1h']; k = back(prog(t, T['tick']+i*.1, .2)); rect(c, h[0]-34*k, h[1]-66*k, 68*k, 66*k, WHITE, r=8); text(c, str(i+1), h[0], h[1]-12*k, 58*max(.05, k), INK)
            mark(c, '!?', UX+230, 330, t, T['see'], WHITE, .8, 150); (sweat(c, UX, uy-150, t, 2) if on(t, T['see'], T['tick']) else None)
    flash(c, t, T['in_'], .4); flash(c, t, T['back'], .3); flash(c, t, T['next_'], .25, 0x131A42); shut(c, t, DUR, 1., 540, 800); 
def inside(c, t):
    v = camk(t, (0, (540, 1000, 1.06)), (T['scan'], (540, 1000, 1.18), .4), (T['low']+.4, (540, 1000, 1.04), .4), (T['bed'], (540, 1040, 1.12), .3), (T['full'], (540, 1000, 1.02), .3))
    with view(c, v, shake(t, (T['low'], 10))):
        grad(c, -500, GT, 0xFF2B4A66, 0xFF5E93A0, -900, 2000); [c.drawOval(skia.Rect.MakeLTRB(x-90, 480, x+90, 660), P(0xFF14204A)) or [circ(c, x-60+i*31 % 120, 520+i*43 % 110, 4, WHITE) for i in range(6)] or c.drawOval(skia.Rect.MakeLTRB(x-90, 480, x+90, 660), P(0xFFB4CCD6, stroke=14)) for x in (150, 540, 930)]; rect(c, -900, GT-190, 2900, 200, 0xFF4A7886); [circ(c, 40+i*90, GT-120, 14, CONF[(i+int(t*5)) % 5]) for i in range(12)]; ground(c, 0xFF7FB0B4); c.drawOval(skia.Rect.MakeLTRB(-60, FL-10, 1140, FL+190), P(0xFF93C4C4))
        lv = seg(t, (T['bed'], .06), (T['meal'], .3), (T['mass'], .62), (T['full'], 1.)); tired = t < T['bed']-.1
        if t < T['bed']:                                       # 調べる
            y = FL+40; w = fig(c, man, 540, y-40-14*math.sin(t*3), ps(1, torso=6+3*math.sin(t*3), head=20, a1=(20, 24), a2=(-16, -12), l1=(8, -4), l2=(-8, -14)), g=y); c.drawOval(skia.Rect.MakeLTRB(400, y-16, 680, y+22), P(0xFFFFF3A8, .7))
            if on(t, T['scan'], T['low']): k = (t-T['scan'])/(T['low']-T['scan']); sy = lerp(780, FL+20, .5-.5*math.cos(k*6.28*1.5)); rect(c, 390, sy, 300, 10, 0xFF9CFFC4); rect(c, 390, sy-60, 300, 60, 0xFF9CFFC4, a=.25)
            [alien(c, x, FL+90, t, 1.05, f, 50+20*math.sin(t*8) if t < T['low'] else 110, eye='open', look=(1, -1)) for x, f in ((210, 1), (880, -1))]; k = pulse(t, T['low'], T['bed'], .15, .1); bat(c, 540, 700, k, .06, t) if k > .02 else None; [mark(c, '!!', x, 1010, t, T['low']+.12, WHITE, .7, 130) for x in (210, 880)]
        else:                                                  # おもてなし
            bedr(c, 270, FL+60, 560, 0xFFE8EEF4, True); circ(c, 382, FL-182, 50, HERO); hp = t > T['bed']+.5; [c.drawArc(skia.Rect.MakeLTRB(382+d-10, FL-196, 382+d+10, FL-176), 190 if on(t, T['meal'], T['mass']) else 10, 160, False, P(WHITE, stroke=5)) for d in (-6, 24)]; q = back(prog(t, T['bed'], .25)); blanket(c, 270, FL+60, 560, 1.*q, 0xFFF6A85A, 180, t); star(c, 640, FL-190, 34, WHITE); (zz(c, 450, FL-250, t, WHITE) if hp and (t < T['meal'] or t > T['mass']) else None)
            alien(c, 200, FL+110, t, 1.05, 1, 20+14*math.sin(t*9), eye='happy')
            if on(t, T['meal']-.1, T['mass']+.3): k = pulse(t, T['meal']-.1, T['mass']+.3); ax = lerp(1250, 700, k); alien(c, ax, FL+130, t, 1.05, -1, 70, eye='happy'); bx, by = ax-100, FL-90; c.drawOval(skia.Rect.MakeLTRB(bx-70, by-20, bx+70, by+70), P(0xFFE8493A)); c.drawOval(skia.Rect.MakeLTRB(bx-72, by-14, bx+72, by+26), P(0xFFFFE9C0)); [circ(c, bx-30+i*30, by-50-60*((t*1.1+i*.3) % 1), 16, WHITE, .6*(1-((t*1.1+i*.3) % 1))) for i in range(3)]
            if t > T['mass']-.1: k = min(1, back(prog(t, T['mass']-.1, .3))); [alien(c, x, FL+130-30*abs(math.sin(t*12+i)), t, .9, -1 if i else 1, 60+40*math.sin(t*12+i), eye='happy') for i, x in ((0, lerp(-200, 420, k)), (1, lerp(1300, 760, k)))]; [note(c, 300+i*230, 880-80*((t*.9+i*.4) % 1), 1.4, 1-((t*.9+i*.4) % 1), GOLD) for i in range(3)]
            bat(c, 560, 740, back(prog(t, T['bed']+.2, .2)), lv, t); (lines(c, 560, 740, 16, 190, 260, GOLD, back(prog(t, T['full'], .15)), 0, 360, 12) if t > T['full'] else None)
    flash(c, t, T['bed'], .25)
    flash(c, t, T['in_'], .4); flash(c, t, T['back'], .3)
def sound(m):
    m.M('houkagonoyuzora', 0, T['beam']-.3, 4, .7, .1, .2); m.M('shinobiashi', T['up'], T['bed']-.1, 0, 1., .1, .05); m.M('capybaranoyume', T['bed'], T['back'], 12, 1.1, .1, .3); m.M('happytime', T['shine'], T['next_'], 20, 1.1, .05, .2); m.M('shinobiashi', T['line'], T['come'], 12, .8, .2, .1); m.M('happytime', T['tick'], DUR, 38, 1.05, .1, .5)
    m.steps(0, T['beam'], .42, .16); m.E(T['beam']-.7, 'ufo', .3, 3.4, 0, fi=.3, fo=.4, loop=True); m.E(T['beam'], 'warp1', .4, .8, fo=.2); m.E(T['beam']+.05, 'surprise', .3, .5); m.put(T['up'], sweep(300, 1200, 1.2), .12); m.E(T['in_'], 'inside_ufo1', .16, T['back']-T['in_'], 1, fi=.2, fo=.3, loop=True); m.E(T['in_']+.2, 'aliens_convo', .3, .9, fo=.2); m.E(T['scan'], 'control_buttons', .3, .8); [m.put(T['low']+i*.2, ding([740], .14, 14), .24) for i in range(3)]; m.E(T['low']+.1, 'surprise', .3, .5)
    m.E(T['bed'], 'poyo', .4); m.E(T['bed']+.5, 'snoring', .2, .7); m.E(T['meal'], 'sp_glock', .3); m.E(T['mass'], 'poyo', .24); [m.E(T['mass']+.2+i*.26, 'poka', .12, pitch=1.2) for i in range(4)]; m.E(T['full'], 'fanfare1', .4, .9, fo=.2); m.E(T['back'], 'warp2', .3, .8, fo=.2); m.E(T['shine']-.1, 'TTL_Star', .3, .8, fo=.3); m.E(T['shine'], 'ufo', .24, .7, 0, fo=.3); m.E(T['walk'], 'start_running', .4, .7, fo=.1)
    [m.steps(T['next_']-.2+i*.35, T['next_']+.6+i*.35, .3, .12, (-.3, .3)[i % 2]) for i in range(5)]; m.E(T['come'], 'ufo', .3, 4.4, 0, fi=.3, fo=.6, loop=True); m.E(T['see'], 'surprise', .4, .6); m.E(T['see']+.3, 'aliens_convo', .3, .6, 1, fo=.2); [m.put(T['tick']+i*.1, ding([1319+120*i], .16, 14), .2) for i in range(5)]; m.E(T['beam2'], 'warp1', .4, .8, fo=.2); m.put(T['beam2']+.2, sweep(300, 1300, 1.2), .1)
if __name__ == '__main__': main(paint, sound, DUR)
