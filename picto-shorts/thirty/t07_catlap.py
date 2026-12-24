"""7. ひざのネコ: 寝てしまったので、動けない"""
from kit import *
DUR = 18.8; man = P_(HERO, scale=1.5); SX = 560
T = dict(hop=.7, nap=1.3, phone=2.4, toe=3.2, fail=4.2, bell=4.7, wave=5.2, wc=6.3, warp=7.6, wend=11.0, wake=11.4, go=12.1, free=12.6, stand=13.2, numb=13.9, fall=14.7, back=15.9, nap2=16.8)
def season(t):
    """0 春 1 夏 2 秋 3 冬 (早送りの間)"""
    return clamp((t-T['warp']-.5)/(T['wend']-T['warp']-.7), 0, .999)*4
def age(t): return inout(prog(t, T['warp']+.4, T['wend']-T['warp']-.6)) if t < T['wake']+99 else 0
def outside(c, x, y, w, h, t):
    wp = on(t, T['warp'], T['wend']); se = season(t); nite = (.5-.5*math.cos((t-T['warp'])*9)) if wp else 0; k = int(se); fr = se-k; sk = [0xFFBFE3F2, 0xFF7CC8EE, 0xFFF3D3A0, 0xFFD3DDE8]; gr = [0xFF9CCB7C, 0xFF6FB060, 0xFFC99A54, 0xFFF4F7FA]; ink = mixc(sk[k], 0xFF1B2450, nite*.85); window(c, x, y, w, h, ink); c.save(); c.clipRect(skia.Rect.MakeXYWH(x, y, w, h)); rect(c, x, y+h*.72, w, h, mixc(gr[k], 0xFF1B2450, nite*.5)); tree(c, x+w*.62, y+h*.8, .42, ('spring', 'summer', 'autumn', 'winter')[k if t > T['warp'] else 1], t)
    if wp:
        if k == 0: petals(c, t*2, 16, 1, 1, PINK, x, x+w, y, y+h, 95, 70, .8)
        if k == 2: petals(c, t*2, 16, 1, 1, 0xFFE58D3C, x, x+w, y, y+h, 95, 70, .9)
        if k == 3: [circ(c, x+(i*61+20+t*30) % w, y+(i*47+t*200*(1+i % 3*.3)) % h, 5, WHITE) for i in range(18)]
        an = (t-T['warp'])*9; circ(c, x+w/2-math.sin(an)*w*.0+w*.4*math.cos(an*.5), y+h*.3, 30, mixc(0xFFFFE08A, 0xFFFFF3C4, nite))
    if on(t, T['bell'], T['wc']):                             # 窓の外の配達の人
        k_ = pulse(t, T['bell']+.1, T['wc']-.1, .2, .2); front(c, x+w*.3, y+h+240-180*k_, 0xFF3F7F5A, .72, 'm', a1=(150+16*math.sin(t*14), 170+20*math.sin(t*14)), look=(1, 0), sh=False); c.drawArc(skia.Rect.MakeLTRB(x+w*.3-36, y+h+240-180*k_-452, x+w*.3+36, y+h+240-180*k_-380), 180, 180, True, P(INK)); box(c, x+w*.3-70, y+h+100-180*k_, 90, 74)
    c.restore(); frame_(c, x, y, w, h); return nite
def beard(c, w, k, f=1):
    if k <= .02: return
    r = w['r']
    with onhead(c, w, f): q = skia.Path(); q.moveTo(-r*.5, r*.1); q.quadTo(r*.4, r*.5, r*.96, r*.1); q.cubicTo(r*1.2, r*(.6+1.4*k), r*.6, r*(.8+3.2*k), r*.2, r*(.9+3.4*k)); q.cubicTo(-r*.3, r*(.8+2.*k), -r*.7, r*.9, -r*.5, r*.1); q.close(); c.drawPath(q, P(0xFFB9643F)); [poly(c, [(-r*(.4+i*.3), -r*.7), (-r*(.9+i*.3)-20*k, -r*(.7-i*.4)+30*k)], HERO, stroke=16*k+2, close=False) for i in range(3)]
def web(c, k):
    if k > .1: [poly(c, [(1090, 380), (1090-math.cos(a)*230*k, 380+math.sin(a)*230*k)], WHITE, a=.8, stroke=4, close=False) for a in (.1, .5, .9, 1.35)]; [poly(c, [(1090-math.cos(a)*r*k, 380+math.sin(a)*r*k) for a in (.1, .5, .9, 1.35)], WHITE, a=.8, stroke=4, close=False) for r in (80, 140, 200)]
def paint(c, t):
    g = age(t) if t < T['back']+.6 else age(t)*(1-prog(t, T['nap2']+.9, .5)); v = camk(t, (0, (560, 1030, 1.14)), (T['nap'], (600, 1100, 1.4), .5), (T['phone']-.1, (600, 1060, 1.16), .4), (T['wc'], (580, 1060, 1.3), .4), (T['warp']-.2, (540, 1010, 1.06), .5), (T['wake'], (600, 1080, 1.34), .4), (T['free'], (560, 1040, 1.12), .4))
    with view(c, v, shake(t, (T['fall']+.12, 18))):
        room(c, 0xFFE3EEF0, 0xFFF6FAF8, 0xFFD2B48A); n = outside(c, 90, 430, 330, 380, t); clock(c, 620, 500, 74, 10+t*.05+(max(0, t-T['warp'])*14 if t < T['wend'] else 47.6)); web(c, g); plant(c, 60, FL, 1.15+.9*g, t); rug(c, 640, FL+40, 420, 0xFFE8C7A0)
        sofa(c, SX, FL, 640, 0xFF7E9A6A); tbl(c, 1010, FL+40, 230, 190); buz = on(t, T['phone'], T['fail']); phone(c, 990+(5*math.sin(t*90) if buz else 0), FL-168, .9, -78, 0xFF9CE0A0 if buz else 0xFFDDE6EC); 
        if buz: buzz(c, 985, FL-180, t, T['phone'], T['fail']-T['phone'], INK, 70)
        if on(t, T['bell'], T['bell']+.9): bell(c, 880, 620, t, T['bell'], .9, .9)
        # 男
        if t < T['stand']: 
            j = 5*math.sin(t*34) if on(t, T['wc'], T['warp']) else 0; w = fig(c, man, SX+j*.4, FL+12, A_(t, *ACT)); lap = (w['hip'][0]+110, w['hip'][1]-36)
        else:
            x = seg(t, (T['stand'], SX), (T['numb'], SX+10), (T['fall'], SX-130)); fl = t > T['fall']+.1; w = fig(c, man, x, FL+(12 if not fl else 90), A_(t, *ACT), g=None)
        beard(c, w, g, 1); 
        if on(t, T['wc'], T['warp']+.3): sweat(c, *w['head'], t, 3); k = pulse(t, T['wc']+.1, T['warp']-.1); wcbub(c, w, k, t)
        if on(t, T['toe']+.1, T['fail']): f_ = w['l1h']; lines(c, f_[0]+30, f_[1], 5, 26, 50, INK, 1, -60, 60, 7)
        mark(c, '!', w['head'][0]+110, w['head'][1]-40, t, T['phone']+.05, INK, .5, 120)
        if t > T['numb']-.05 and t < T['back']: [poly(c, [(w[n][0]+(-34+22*i), w[n][1]-20), (w[n][0]+(-22+22*i), w[n][1]-44), (w[n][0]+(-30+22*i), w[n][1]-48), (w[n][0]+(-14+22*i), w[n][1]-76)], 0xFFF0B429, stroke=7, close=False) for n in ('l1e', 'l1h') for i in (0, 2) if int(t*12+i) % 3]
        if t > T['fall']+.1: puff(c, w['hip'][0], FL+90, t, T['fall']+.12, 2.); (dizzy(c, w['head'][0], w['head'][1]-70, t, .9) if t < T['back'] else None)
        # ネコ
        if t < T['hop']+.4:
            q = prog(t, T['hop'], .4); lx, ly = SX+110, FL-330; kitty(c, lerp(lin(t, (0, 830), (T['hop'], 830)), lx, q), lerp(FL+50, ly, q)-220*math.sin(math.pi*q), -1, C_.c_crouch if 0 == q and t > T['hop']-.2 else C_.c_up if q == 0 else C_.c_leap, t, 1.05, g=FL+50 if q == 0 else False)
        elif t < T['go']:
            cp = C_.c_sit if t < T['nap'] else nap(t) if t < T['wake'] else dict(C_.c_crouch, eye=.6) if t < T['go']-.25 else C_.c_smug; kitty(c, lap[0]-10, lap[1]+8, 1, cp, t, 1.05, g=False)
        elif t < T['back']-.6: q = prog(t, T['go'], .3); x = lerp(SX+110, 830, q) if q < 1 else 830+(t-T['go']-.3)*420; (kitty(c, x, lerp(FL-330, FL+60, q)-90*math.sin(math.pi*q), 1, C_.c_down if q < 1 else C_.c_walk(t), t, 1.05, g=FL+60) if x < 1350 else None)
        else:
            bx, by = w['hip'][0]+10, w['hip'][1]-34; x = seg(t, (T['back']-.6, 1260), (T['back'], 960)); q = prog(t, T['back'], .35); kitty(c, lerp(x, bx, q), lerp(FL+60, by, q)-200*math.sin(math.pi*q), -1, C_.c_walk(t) if t < T['back'] else C_.c_leap if q < 1 else C_.c_sit if t < T['nap2'] else nap(t), t, 1.05, g=False if q else None)
        if on(t, T['nap']+.2, T['nap']+1.2) : hearts(c, w['head'][0]+20, w['head'][1]-60, t, T['nap'], T['nap']+1., .25, 80)
        if on(t, T['nap']+.2, T['wake']) or t > T['nap2']: zz(c, (lap[0] if t < T['wake'] else w['hip'][0])+70, (lap[1] if t < T['wake'] else w['hip'][1])-110, t, INK, .75)
        mark(c, '…', w['head'][0]+60, w['head'][1]-120, t, T['nap2']+.2, INK, 1.2, 140)
        if t > T['back']+1.6: tear(c, w['head'][0]+20, w['head'][1]+30+20*((t*1.2) % 1), 1.1, 1-((t*1.2) % 1))
        dim(c, .38*n)
    shut(c, t, DUR, .8, 560, 1150); shut(c, t, 0, .8, 560, 1000)
def wcbub(c, w, k, t):
    if k <= .02: return
    with bub(c, 760, 560, k, w['head'][0]+40, w['head'][1]-50, 190, 150): rect(c, -70, -76, 60, 92, 0xFFDDE6EC, r=12); c.drawOval(skia.Rect.MakeLTRB(-40, -4, 84, 40), P(0xFFDDE6EC)); poly(c, [(-30, 24), (66, 24), (36, 86), (-10, 86)], 0xFFDDE6EC); c.drawOval(skia.Rect.MakeLTRB(-34, -12, 88, 16), P(0xFFB4C0CC)); circ(c, 110, -70, 26, 0xFFF4F1EA); circ(c, 110, -70, 26, 0xFFB4C0CC, stroke=6); circ(c, 110, -70, 8, 0xFFB4C0CC)
SITS = dict(l1=(86, 4), l2=(78, -4))
ACT = [(0, ps(1, torso=-10, head=4, a1=(36, 80), a2=(20, 60), **SITS)), (T['hop']+.4, ps(1, torso=-14, head=-6, a1=(110, 140), a2=(100, 130), **SITS), .1, back), (T['nap'], lambda q: ps(1, torso=-4, head=20, a1=(38+9*math.sin(q*5), 72+6*math.sin(q*5)), a2=(24, 60), **SITS), .3, inout), (T['phone']+.05, ps(1, torso=-8, head=-6, a1=(30, 90), a2=(20, 80), **SITS), .1, back), (T['phone']+.5, lambda q: ps(1, torso=0, head=-4, a1=(88+3*math.sin(q*30), 90), a2=(20, 70), **SITS), .15, out), (T['toe'], lambda q: ps(1, torso=-22, head=10, a1=(20, 60), a2=(10, 50), l1=(94+3*math.sin(q*26), 88+4*math.sin(q*31)), l2=(78, -4)), .2, inout), (T['fail'], ps(1, torso=-2, head=22, a1=(20, 60), a2=(14, 50), **SITS), .2, inout),
    (T['bell']+.1, ps(-1, torso=0, head=-6, a1=(30, 40), a2=(-60, -80), l1=(-86, -4), l2=(-78, 4)), .12, inout), (T['wave'], lambda q: ps(-1, torso=0, head=-6, a1=(140, 164+18*math.sin(q*14)), a2=(-60, -80), l1=(-86, -4), l2=(-78, 4)), .12, inout), (T['wc'], lambda q: ps(1, torso=14+3*math.sin(q*31), head=10, a1=(30, 70+6*math.sin(q*31)), a2=(26, 66), l1=(86, 4+7*math.sin(q*40)), l2=(80, 2-7*math.sin(q*40))), .15, inout), (T['warp'], ps(1, torso=-8, head=16, a1=(24, 60), a2=(14, 54), **SITS), .4, inout),
    (T['wake']+.1, ps(1, torso=-8, head=0, a1=(90, 120), a2=(80, 110), **SITS), .12, back), (T['go']+.3, ps(1, torso=0, head=-4, a1=(150, 172), a2=(140, 165), **SITS), .14, back), (T['stand'], ps(1, torso=-10, head=-10, a1=(150, 172), a2=(-150, -172), l1=(10, 0), l2=(-10, -6)), .16, back), (T['numb'], lambda q: ps(1, torso=8*math.sin(q*13), head=-10, a1=(100, 80+20*math.sin(q*17)), a2=(-100, -80), l1=(20+16*math.sin(q*19), -30+20*math.sin(q*23)), l2=(-14+16*math.sin(q*21), -20)), .14, inout), (T['fall'], ps(1, rot=-86, torso=0, head=0, a1=(170, 176), a2=(150, 168), l1=(8, 2), l2=(-6, -10)), .16, out)]
def sound(m):
    m.M('nichinichikorekoujitsu', 0, T['warp'], 2, .9, .1, .2); m.M('mikenekonowaltz', T['warp'], T['wake'], 25, 1.1, .1, .3); m.M('nichinichikorekoujitsu', T['nap2']-.2, DUR, 2, .8, .2, .5)
    m.E(T['hop'], 'swish1_1', .2, .3); m.E(T['hop']+.4, 'poyo', .34); m.E(T['hop']+.05, 'cat3a', .3); m.E(T['nap']+.1, 'cat_purring', .4, 1.2, fo=.3); m.E(T['phone'], 'mobile_vibration1', .5, .6, .2, .3); m.E(T['phone']+.8, 'mobile_vibration1', .5, .9, .2, .3); m.E(T['toe'], 'limp', .24, .9); m.E(T['fail'], 'loser', .24, .5, fo=.2)
    m.E(T['bell'], 'door_chime1', .5, .9); m.E(T['wave'], 'poyo', .14); m.E(T['wc'], 'drip_down1', .4, 1.3, loop=True); m.E(T['wc']+.1, 'heartbeats', .4, 1.2, 0); m.E(T['warp'], 'clock_ticking', .3, 3.3, 0, pitch=2.6, loop=True); m.E(T['warp']+.5, 'warbler1', .2, .8); m.E(T['warp']+1.3, 'sp_minmin', .2, .7, fi=.1, fo=.2); m.E(T['warp']+2.0, 'insects_sing_in_fall1', .14, .7, 6, fi=.1, fo=.2); m.E(T['warp']+2.7, 'night_wind1', .3, .7, 2, fi=.1, fo=.3)
    m.E(T['wake'], 'cat1a', .3); m.E(T['go'], 'swish1_1', .2, .3); m.E(T['go']+.3, 'stamp', .2, .2); m.E(T['free']-.1, 'sp_celesta', .4); m.E(T['stand'], 'fanfare1', .4, .7, fo=.05); [m.put(T['numb']+i*.13, sweep(1400, 1800, .07), .1) for i in range(7)]; m.E(T['fall']+.12, 'put_large_bag', .8); m.E(T['fall']+.15, 'idiot', .22, .8, 0, fo=.3); m.E(T['back'], 'poyo', .3); m.E(T['nap2'], 'cat_purring', .4, 1.4, fo=.5)
if __name__ == '__main__': main(paint, sound, DUR)
