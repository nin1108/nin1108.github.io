"""ピクトグラムのコメディ Shorts「ネコと棚」(1080x1920 / 60fps) の映像を描く。
使い方: python render.py out.mp4                       … 全編
        python render.py --sheet a.png 列数 幅 時刻...  … 確認用の一覧
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from picto import *

W, H, DUR = 1080, 1920, 21.6
O, D, M, L = 0xFFE5662A, 0xFF47200F, 0xFFC98A5C, 0xFFF8BE8C
WALL, G1, G2, G3, INK, WHITE = 0xFFFCF3E9, 0xFFF3E4D3, 0xFFE4CFB8, 0xFFEBDAC6, 0xFF1B1819, 0xFFFFFFFF
FL = 1440
LV = (1170, 900, 630, 360)           # 棚板の上面 (下の段から)
IX = 452                             # 品物の x
MX, CX = 790, 292                    # 男とネコの定位置
T = dict(s1=.55, s2=.95, stare=1.2, push1=1.85, catch1=2.2, hop2=2.95, push2=3.6, catch2=3.98, hop3=4.65, push3=5.25, catch3=5.68, hop4=6.4, cu=6.95, paw=7.35, s4=7.62, plead=7.98, back4=8.7,
         push4=8.95, catch4=10.35, stable=11.3, hero=11.45, down=12.5, walk=12.95, sit=13.55, rub=13.95, love=14.85, melt=15.45, oh=15.8, crash=16.35, lap=17.0, tidy=19.0, p1=19.15, p2=19.42, p3=19.69, p4=19.96, done=20.3, hop1=20.45)
LOOP = 2*math.pi/DUR
def arc(p, q, k, h): return lerp(p[0], q[0], k), lerp(p[1], q[1], k)-4*h*k*(1-k)

# ---------------------------------------------------------------- 品物 (x,y は底の中央)
def band(c, x, y, rot): c.save(); c.translate(x, y); c.rotate(rot); rect(c, -24, -9, 48, 18, L, r=9); rect(c, -24, -9, 48, 18, D, r=9, stroke=4); rect(c, -7, -6, 14, 12, WHITE); c.restore()
def mug(c):
    c.drawArc(skia.Rect.MakeLTRB(24, -82, 78, -26), -90, 180, False, P(D, stroke=17)); rect(c, -46, -104, 92, 104, WHITE, r=12); rect(c, -46, -66, 92, 26, O); rect(c, -46, -104, 92, 104, D, r=12, stroke=9); band(c, -12, -24, -28)
def plant(c):
    for a, l in ((-38, 118), (-14, 150), (12, 158), (36, 122)):
        c.save(); c.translate(0, -84); c.rotate(a); q = skia.Path(); q.moveTo(0, 6); q.cubicTo(-34, -l*.4, -22, -l*.8, 0, -l); q.cubicTo(22, -l*.8, 34, -l*.4, 0, 6); c.drawPath(q, P(M)); c.drawPath(q, P(D, stroke=7)); c.restore()
    poly(c, [(-50, -86), (50, -86), (36, 0), (-36, 0)], O); poly(c, [(-50, -86), (50, -86), (36, 0), (-36, 0)], D, stroke=9); rect(c, -58, -100, 116, 26, O, r=6); rect(c, -58, -100, 116, 26, D, r=6, stroke=9); band(c, 8, -38, 32)
def clock(c, t=0):
    for s in (-1, 1): poly(c, [(s*30, -20), (s*44, 0)], D, stroke=13, close=False); circ(c, s*36, -112, 21, O); circ(c, s*36, -112, 21, D, stroke=8)
    circ(c, 0, -62, 56, WHITE); circ(c, 0, -62, 56, D, stroke=11)
    for a, l, w in ((t*720/DUR, 24, 9), (t*6480/DUR, 36, 7)): a = math.radians(a); poly(c, [(0, -62), (math.sin(a)*l, -62-math.cos(a)*l)], D, stroke=w, close=False)
    circ(c, 0, -62, 7, O); band(c, 26, -30, -42)
def fishy(c, x, y, s, face, col=O, open_=0):
    c.save(); c.translate(x, y); c.scale(s*face, s); q = skia.Path(); q.moveTo(34, 0); q.cubicTo(16, -28, -14, -24, -26, -3); q.lineTo(-48, -20); q.lineTo(-42, 0); q.lineTo(-48, 20); q.lineTo(-26, 3); q.cubicTo(-14, 24, 16, 28, 34, 0); q.close(); c.drawPath(q, P(col)); circ(c, 14, -5, 8, WHITE); circ(c, 16, -5, 4, INK)
    if open_: circ(c, 32, 5, 6, D)
    c.restore()
def bowl(c, t=0, panic=0, slosh=0):
    q = skia.Path(); q.moveTo(-44, -138); q.cubicTo(-104, -104, -98, -12, -42, 0); q.lineTo(42, 0); q.cubicTo(98, -12, 104, -104, 44, -138); q.close()
    c.drawPath(q, P(WHITE)); c.save(); c.clipPath(q, doAntiAlias=True)
    poly(c, [(-110, -104+slosh), (-40, -98-slosh*.4), (40, -102+slosh*.4), (110, -104-slosh), (110, 10), (-110, 10)], L, a=.75); rect(c, -90, -16, 180, 20, M)
    sp = 14 if panic else 1.8; fx = math.sin(t*sp)*(26 if panic else 24); fishy(c, fx, -58+math.sin(t*sp*.7)*8, .8, 1 if math.cos(t*sp) > 0 else -1, O, panic); c.restore()
    c.drawPath(q, P(D, stroke=9)); rect(c, -54, -148, 108, 16, D, r=8); c.drawArc(skia.Rect.MakeLTRB(-72, -112, 60, -14), 140, 60, False, P(WHITE, stroke=9))
ITEMS = [mug, plant, clock, bowl]
def item(c, i, x, y, rot=0, t=0, s=1., **k):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s); ITEMS[i](c, **({'t': t} if i > 1 else {}), **k); c.restore()

# ---------------------------------------------------------------- 男の芝居
fl = dict(floor=FL)
def mp(x=MX, **k): return pose(x, -1, floor=FL, **k)
two = dict(l1=(9, 0), l2=(-9, 0))
m_proud = mp(torso=-6, head=-6, a1=(52, -38), a2=(-54, 30), **two)
m_no = lambda t: mp(torso=12, head=4, a1=(92, 104+14*math.sin(t*22)), a2=(74, 90-14*math.sin(t*22)), l1=(18, 4), l2=(-16, -10))
m_dive = mp(790, torso=58, head=-30, a1=(-70, -40), h2=(548, 1300), l1=(78, 2), l2=(-58, -72))
m_phew = mp(MX, torso=8, head=10, a1=(20, 40), h2=(612, 1075), l1=(14, 2), l2=(-14, -10))
m_look = mp(torso=-10, head=-20, a1=(66, 100), a2=(-70, -100), l1=(14, 2), l2=(-14, -10))
C2 = (628, 858)
m_two = mp(torso=6, head=-12, h1=C2, a2=(-78, -108), l1=(14, 2), l2=(-14, -10))
m_two_no = lambda t: mp(MX+math.sin(t*26)*8, torso=2+3*math.sin(t*26), head=-16+16*math.sin(t*26), a1=(112, 124), a2=(-78, -108), l1=(14, 2), l2=(-14, -10))
leg = dict(l1=(88, 76), l2=(-3, 2))
def bal(amp, sp=9, **k):
    def f(t):
        s = math.sin(t*sp)*amp; q = dict(torso=-9+5*s, head=9-5*s, a1=(118+12*s, 132+10*s), a2=(-84-12*s, -114+10*s), l1=(88+7*s, 76+9*s), l2=(-3-4*s, 2+2*s)); q.update(k); return mp(**q)
    return f
m_hero = bal(.06, 3)
m_soft = mp(torso=-2, head=20, a1=(118, 132), a2=(-84, -114), **leg)
m_melt = mp(torso=22, head=44, a1=(40, 56), a2=(20, 50), l1=(20, -8), l2=(-6, -14))
m_oh = mp(torso=-10, head=-44, a1=(36, 70), a2=(-30, -6), l1=(12, 2), l2=(-12, -8))
def m_lap(t): k = math.sin(t*5.2); return mp(800, torso=-4, head=22+3*k, h1=(676+34*k, 1330), a2=(-34, -20), l1=(86, 88), l2=(80, 92))
def place(i):
    y = max(0, 967-(LV[i]-60)); return mp(655, torso=8, head=-14, h1=(IX+36, LV[i]-52), a2=(-70, -30), y=y, l1=(30 if y else 12, -34 if y else 2), l2=(-26, -60 if y else -8))
sn = (.12, back)
class Play:
    def __init__(s, k): s.k = k
    def at(s, t):
        cur = None
        for kt, p, d, e_ in s.k:
            if t < kt: break
            q = p(t) if callable(p) else p; cur = mix(cur, q, e_(prog(t, kt, d))) if d and cur else q
        return cur
MAN = Play([(0, m_proud, 0, out), (T['s1']+.12, m_look, *sn), (T['s2']+.05, m_no, *sn), (T['push1']+.05, m_dive, .24, out), (T['catch1']+.45, m_phew, .2, inout),
    (T['hop2']+.2, m_look, *sn), (T['push2']+.1, m_two, .2, out), (T['hop3']+.2, m_two_no, *sn), (T['push3']+.12, bal(.25), .2, out), (T['catch3'], bal(.8, 11), .1, out), (T['hop4']+.1, bal(.35), .25, inout),
    (T['back4'], bal(.25), 0, out), (T['push4']+.6, bal(.55, 5), .3, inout), (T['catch4'], bal(1.25, 10.5), .1, out), (T['catch4']+.5, bal(.7, 9), .25, inout), (T['stable'], m_hero, .14, back),
    (T['rub']+.15, m_soft, .22, inout), (T['melt'], m_melt, .2, inout), (T['oh'], m_oh, *sn), (T['crash']+.08, m_lap, 0, out),
    (T['tidy'], place(0), 0, out), (T['p2']-.1, place(1), .1, out), (T['p3']-.1, place(2), .1, out), (T['p4']-.1, place(3), .1, out), (T['done']-.12, dict(m_proud, y=0), .14, out)])

# ---------------------------------------------------------------- ネコ
CS = 1.12
def cp(hip, sh, hd, p1, p2, r1, r2, tm, te, eye=1, ex=0, ey=0, rot=0):
    return dict(hx=hip[0], hy=hip[1], sx=sh[0], sy=sh[1], dx=hd[0], dy=hd[1], ax=p1[0], ay=p1[1], bx=p2[0], by=p2[1], cx=r1[0], cy=r1[1], ex_=r2[0], ey_=r2[1], tmx=tm[0], tmy=tm[1], tx=te[0], ty=te[1], eye=eye, lx=ex, ly=ey, rot=rot)
def cmix(a, b, k): return {n: lerp(a[n], b[n], k) for n in a}
SIT = dict(hip=(-34, -46), sh=(12, -112), hd=(30, -176), p2=(24, -10), r1=(2, -12), r2=(-8, -12), tm=(-120, -6), te=(-132, -70))
c_sit = cp(p1=(42, -10), **SIT)
c_smug = cp(p1=(42, -10), eye=.55, ex=10, **SIT)
c_paw = cp(p1=(112, -62), ex=9, ey=4, **SIT)
c_stare = cp(p1=(118, -62), eye=.55, ex=11, ey=-1, **SIT)
c_push = cp(p1=(150, -60), eye=.55, ex=11, **dict(SIT, sh=(24, -106), hd=(46, -168)))
c_stand = cp((-62, -76), (56, -82), (100, -138), (70, -10), (44, -10), (-52, -10), (-80, -10), (-130, -120), (-110, -190), ex=6)
c_crouch = cp((-52, -52), (46, -46), (88, -92), (76, -10), (52, -10), (-34, -10), (-62, -10), (-120, -50), (-160, -90), ex=2, ey=-9)
c_leap = cp((-66, -70), (56, -96), (100, -138), (118, -150), (96, -164), (-112, -22), (-128, -44), (-130, -60), (-190, -40), ex=4, ey=-8)
c_down = cp((-62, -96), (52, -74), (92, -112), (92, -14), (66, -8), (-104, -100), (-118, -70), (-120, -150), (-150, -200), ex=6, ey=8)
def c_walk(t):
    s = math.sin(t*17); return cp((-62, -76-3*abs(s)), (56, -82), (100, -140), (60+30*s, -10-10*max(0, math.cos(t*17))), (60-30*s, -10), (-62-28*s, -10), (-62+28*s, -10), (-120, -130), (-96+10*s, -204), ex=7, ey=-3)
c_up = cp(p1=(42, -10), ex=6, ey=-10, **SIT)
def c_rub(t):
    k = math.sin((t-T['rub'])*6.2); return cp((-66, -76), (52, -84), (98, -150-6*k), (62, -10), (38, -10), (-54, -10), (-82, -10), (-92, -170), (-70+16*k, -232), eye=0, rot=-3+5*k)
def c_nap(t):
    b_ = math.sin(t*3.4)*3; return cp((-46, -44), (34, -44-b_), (78, -62-b_), (86, -12), (60, -10), (-20, -10), (-50, -10), (-104, -14), (-40, -6), eye=0)
class CPlay(Play):
    def at(s, t):
        cur = None
        for kt, p, d, e_ in s.k:
            if t < kt: break
            q = p(t) if callable(p) else p; cur = cmix(cur, q, e_(prog(t, kt, d))) if d and cur else q
        return cur
def hop(a): return [(a, c_crouch, .1, out), (a+.12, c_leap, .06, out), (a+.36, c_sit, .12, back)]
CAT = CPlay([(0, c_sit, 0, out), (.22, c_smug, .1, inout), (T['s1']-.2, c_paw, .1, out), (T['s1'], c_stare, .06, out), (T['s2']-.12, c_paw, .08, out), (T['s2'], c_stare, .06, out), (T['push1'], c_push, .06, out), (T['push1']+.4, c_smug, .16, inout)]
    + hop(T['hop2']) + [(T['push2']-.16, c_paw, .08, out), (T['push2'], c_push, .06, out), (T['push2']+.4, c_smug, .16, inout)] + hop(T['hop3']) + [(T['push3']-.12, c_paw, .07, out), (T['push3'], c_push, .06, out), (T['push3']+.4, c_smug, .16, inout)]
    + hop(T['hop4']) + [(T['paw'], c_paw, .16, inout), (T['s4'], c_stare, .07, out), (T['push4'], c_push, .08, out), (T['push4']+.45, c_smug, .16, inout),
    (T['down'], c_crouch, .1, out), (T['down']+.1, c_down, .08, out), (T['walk'], c_walk, .1, inout), (T['sit'], c_up, .14, back), (T['rub'], c_rub, .14, inout), (T['oh'], c_up, .1, back), (T['crash']+.08, c_nap, 0, out),
    (T['tidy'], c_up, 0, out), (T['hop1'], c_crouch, .1, out), (T['hop1']+.12, c_leap, .06, out), (T['hop1']+.38, c_sit, .12, back)])
def cat_pos(t):
    """(x, 足元 y, 向き)"""
    for i, k in ((1, 'hop2'), (2, 'hop3'), (3, 'hop4')):
        a = T[k]+.12
        if a <= t < a+.24: x, y = arc((CX, LV[i-1]), (CX, LV[i]), (t-a)/.24, 60); return x-30*math.sin(math.pi*(t-a)/.24), y, 1
    push = lambda a: 34*out(prog(t, a, .07))*(1-prog(t, a+.42, .18))
    if t < T['hop2']+.12: return CX+22*out(prog(t, T['s1'], .06))+22*out(prog(t, T['s2'], .06))-44*prog(t, T['push1']+.42, .2)+push(T['push1']), LV[0], 1
    if t < T['hop3']+.12: return CX+20*prog(t, T['push2']-.1, .1)*(1-prog(t, T['push2']+.42, .18))+push(T['push2']), LV[1], 1
    if t < T['hop4']+.12: return CX+20*prog(t, T['push3']-.1, .1)*(1-prog(t, T['push3']+.42, .18))+push(T['push3']), LV[2], 1
    if t < T['down']+.1: return CX+24*out(prog(t, T['s4'], .07))*(1-prog(t, T['push4']+.45, .18))+push(T['push4']), LV[3], 1
    if t < T['walk']: k = prog(t, T['down']+.1, .35); return lerp(CX, 420, k), lerp(LV[3], FL, k**1.7)-40*math.sin(math.pi*min(1, k*1.6))*(k < .6), 1
    if t < T['oh']: x = lerp(420, 600, prog(t, T['walk'], .6)); return x+lerp(0, 92, inout(prog(t, T['rub'], .3)))+(24*math.sin((t-T['rub'])*3.1) if t > T['rub'] else 0), FL, 1
    if t < T['crash']+.08: return lerp(690, 470, out(prog(t, T['oh'], .22))), FL, 1
    if t < T['tidy']: return 650, FL-88, -1
    a = T['hop1']+.12
    if t < a: return 330, FL, 1
    if t < a+.26: x, y = arc((330, FL), (CX, LV[0]), (t-a)/.26, 60); return x, y, 1
    return CX, LV[0], 1
def cat(c, x, y, face, p, t):
    c.save(); c.translate(x, y); c.scale(face*CS, CS); c.rotate(p['rot']); pt = P(INK); hip, sh, hd = (p['hx'], p['hy']), (p['sx'], p['sy']), (p['dx'], p['dy'])
    w = math.sin(t*LOOP*14)*10; q = skia.Path(); q.moveTo(hip[0]-20, hip[1]+4); q.quadTo(p['tmx'], p['tmy'], p['tx']+w, p['ty']+w*.4); c.drawPath(q, P(INK, stroke=21))
    for o, e_, r in ((hip, (p['ex_'], p['ey_']), 24), (sh, (p['bx'], p['by']), 17), (hip, (p['cx'], p['cy']), 24)): capsule(c, o, e_, r, 12, pt)
    capsule(c, hip, sh, 45, 37, pt); capsule(c, sh, hd, 34, 34, pt)
    a_ = (p['ax'], p['ay']); capsule(c, sh, a_, 19, 13, pt); circ(c, *a_, 15, INK)
    c.save(); c.translate(*hd); c.drawOval(skia.Rect.MakeLTRB(-52, -42, 52, 43), pt)
    for s in (-1, 1): poly(c, [(s*50, -14), (s*44, -74), (s*10, -40)], INK); poly(c, [(s*42, -34), (s*39, -58), (s*22, -40)], M)
    lx, ly = p['lx'], p['ly']; e_ = p['eye']
    for s in (-1, 1):
        ex = s*21+lx*.7; ey = -5+ly*.5
        if e_ < .2: c.drawArc(skia.Rect.MakeLTRB(ex-12, ey-6, ex+12, ey+14), 190, 160, False, P(WHITE, stroke=6))
        else:
            c.save(); c.clipRect(skia.Rect.MakeLTRB(ex-20, ey+16-32*e_, ex+20, ey+20)); c.drawOval(skia.Rect.MakeLTRB(ex-14, ey-16, ex+14, ey+16), P(WHITE)); c.drawOval(skia.Rect.MakeLTRB(ex-6+lx*.55, ey-12+ly*.5, ex+6+lx*.55, ey+12+ly*.5), pt); c.restore()
    poly(c, [(lx*.8-6, 13), (lx*.8+6, 13), (lx*.8, 20)], M)
    for s in (-1, 1):
        for dy in (-1, 1): poly(c, [(s*34+lx*.4, 15+dy*4), (s*70+lx*.3, 12+dy*11)], G2, stroke=4, close=False)
    c.restore(); c.restore()

# ---------------------------------------------------------------- 品物の動き
def scoot(i, t):
    a = [(T['s1'], 26), (T['s2'], 26)] if i == 0 else [(T['s4'], 40)] if i == 3 else []
    return sum(d*out(prog(t, s, .07)) for s, d in a)
PUSH, CATCH = [T['push1'], T['push2'], T['push3'], T['push4']], [T['catch1'], T['catch2'], T['catch3'], T['catch4']]
def held(i, t, man):
    """受け止めた品物の (x, 底 y, 回転)"""
    j = joints(man)
    if i == 0: h = j['a2h']; return h[0], h[1]+6-(0 if t < T['hop2'] else 16), 0
    if i == 1: h = j['a1h']; return h[0], h[1]-14, 0
    if i == 2: a, b_ = j['l1e'], j['l1h']; return lerp(a[0], b_[0], .72), lerp(a[1], b_[1], .72)-20, math.degrees(math.atan2(a[1]-b_[1], a[0]-b_[0]))
    h = j['head']; return h[0], h[1]-36, -(man['torso']+man['head'])*.9
def fallen(i): return [(1052, FL-40, 100), (915, FL-46, 84), (476, FL-4, 18), None][i]
def item_at(i, t, man):
    base = (IX, LV[i], 0)
    if t < PUSH[i]: return base[0]+scoot(i, t), base[1], 0
    if t < CATCH[i]:
        k = prog(t, PUSH[i], CATCH[i]-PUSH[i]); x0 = IX+scoot(i, PUSH[i]); a = held(i, CATCH[i], MAN.at(CATCH[i])); r0 = (300, -330, 380, 22)[i]
        if i == 3: q = .12*k+.88*k**1.75; return lerp(x0+70*out(min(1, k*4)), a[0], inout(k)), lerp(LV[3], a[1], q), math.sin(k*7)*r0*(1-k*.6)
        return lerp(x0, a[0], out(k)), lerp(LV[i], a[1], .15*k+.85*k*k), r0*k*(1-k)*1.2
    if t < T['melt']+.12: x, y, r = held(i, t, man); b_ = prog(t, CATCH[i], .16); return x, y-22*4*b_*(1-b_), r
    if t < T['crash']:
        x, y, r = held(i, T['melt']+.12, MAN.at(T['melt']+.12)); hang = out(prog(t, T['melt']+.12, .3)); k = prog(t, T['crash']-.2, .2)**2; hv = [(1000, 905), (590, 800), (560, 1080), (795, 700)][i]
        x, y = lerp(x, hv[0], hang), lerp(y, hv[1], hang)+math.sin(t*20+i)*3; e_ = (hv[0], (FL, FL, FL, 1120)[i]); return x, lerp(y, e_[1], k), r*(1-hang)+(18, -16, 22, 0)[i]*hang+k*60*(i < 3)
    p_ = T['p%d' % (i+1)]
    if t < T['tidy']: return None if i == 3 else fallen(i)
    if t < p_: return None if t < p_-.12 else (*joints(man)['a1h'], 0)
    b_ = prog(t, p_, .14); return base[0], base[1]-16*4*b_*(1-b_), 0

# ---------------------------------------------------------------- 部屋
def room(c, t):
    c.drawColor(WALL)
    rect(c, 640, 330, 330, 400, G2, r=14); rect(c, 662, 352, 286, 356, WHITE)                    # 窓
    circ(c, 850, 470, 54, L); 
    for x, y, s in ((735, 540, .5), (880, 620, .42)): cloud(c, x+10*math.sin(t*LOOP), y, s, L)
    rect(c, 798, 352, 14, 356, G2); rect(c, 662, 524, 286, 14, G2); rect(c, 618, 722, 374, 26, G2, r=8)
    for s in (0, 1): q = skia.Path(); x = 640 if s == 0 else 970; d = -1 if s else 1; q.moveTo(x-16*d, 316); q.lineTo(x+84*d, 316); q.quadTo(x+66*d, 520, x+8*d, 610); q.lineTo(x+20*d, 770); q.lineTo(x-24*d, 770); q.close(); c.drawPath(q, P(G1)); c.drawPath(q, P(G3, stroke=6))
    rect(c, 600, 300, 410, 20, M, r=10)
    rect(c, 1010, 980, 300, 460, G1); rect(c, 990, 960, 340, 28, G2); rect(c, 1034, 1010, 200, 120, G3); rect(c, 1034, 1150, 200, 120, G3)      # 棚
    rect(c, 1052, 620, 12, 340, G2); poly(c, [(985, 640), (1130, 640), (1100, 520), (1015, 520)], G2)       # 照明
    rect(c, -300, FL-44, 1700, 44, G1); rect(c, -300, FL, 1700, 1400, D); rect(c, -300, FL, 1700, 26, O)
    for n in range(8):
        y = FL+26+n*92; rect(c, -300, y+86, 1700, 6, 0xFF6B351C)
        for i in range(8): rect(c, -300+i*310+(n % 3)*110, y, 6, 88, 0xFF6B351C)
    c.drawOval(skia.Rect.MakeLTRB(470, FL+34, 1120, FL+120), P(M)); c.drawOval(skia.Rect.MakeLTRB(500, FL+42, 1090, FL+112), P(L, stroke=8))   # ラグ
def shelf(c):
    rect(c, 62, LV[3]-60, 470, FL-LV[3]+60, G1); 
    for i, y in enumerate(LV):
        r = random.Random(i+3); x = 84
        while x < 215-i*14: w, h = r.randint(20, 34), r.randint(96, 168); rect(c, x, y-h, w, h, (G2, G3, L)[r.randint(0, 2)], r=3); rect(c, x, y-h+18, w, 8, WALL); x += w+4
    for x in (50, 518): rect(c, x, LV[3]-72, 26, FL-LV[3]+72, G2)
    for y in LV: rect(c, 40, y, 512, 28, M, r=5); rect(c, 40, y+20, 512, 8, D, r=4, a=.35)

# ---------------------------------------------------------------- 場面
def heart(c, x, y, s, a=1., col=O, rot=0):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s); q = skia.Path(); q.moveTo(0, 26); q.cubicTo(-52, -8, -34, -44, 0, -18); q.cubicTo(34, -44, 52, -8, 0, 26); q.close(); c.drawPath(q, P(col, a)); c.restore()
def lines(c, x, y, n, r0, r1, col, k, a0=0, a1_=360, w=12, a_=1.):
    for i in range(n): a = math.radians(a0+(a1_-a0)*i/(n-1 if a1_-a0 < 360 else n)); poly(c, [(x+math.cos(a)*r0*k, y+math.sin(a)*r0*k), (x+math.cos(a)*r1*k, y+math.sin(a)*r1*k)], col, a=a_, stroke=w, close=False)
def note(c, x, y, s, a): c.save(); c.translate(x, y); c.scale(s, s); c.rotate(8); circ(c, -10, 24, 15, O, a); poly(c, [(2, 22), (2, -34), (28, -22)], O, a, 9, close=False); c.restore()
def drop_(c, x, y, s=1.): c.save(); c.translate(x, y); c.scale(s, s); q = skia.Path(); q.moveTo(0, -26); q.quadTo(22, 8, 0, 18); q.quadTo(-22, 8, 0, -26); c.drawPath(q, P(WHITE)); c.drawPath(q, P(O, stroke=6)); c.restore()
def scene(c, t):
    man = MAN.at(t)
    if T['stable'] <= t < T['down']+.2:              # 決めポーズの光
        k = out(prog(t, T['hero'], .16))*(1-prog(t, T['down'], .2)); room(c, t); c.save(); c.clipRect(skia.Rect.MakeLTRB(-300, -900, 1500, FL))
        for i in range(16): a = math.radians(i*22.5+t*22); poly(c, [(770, 960), (770+1900*math.cos(a-.09), 960+1900*math.sin(a-.09)), (770+1900*math.cos(a+.09), 960+1900*math.sin(a+.09))], L, a=.55*k)
        c.restore()
    else: room(c, t)
    shelf(c); x, y, f = cat_pos(t); cat_on_floor = T['walk'] <= t < T['tidy']
    if not cat_on_floor: cat(c, x, y, f, CAT.at(t), t)
    lap = T['crash']+.08 <= t < T['tidy']; pos = [item_at(i, t, man) for i in range(4)]
    near = PUSH[0] <= t < T['hop2']+.24
    front = lambda i: CATCH[i]-.05 <= t < T['melt']+.12
    for i in range(4):
        if pos[i] and not (i == 1 and front(i)) and not (i == 0 and near): item(c, i, *pos[i], t=t, **(dict(panic=1 if PUSH[3]-.9 < t < T['stable'] or T['melt'] < t < T['crash'] else 0, slosh=(16*math.sin(t*13) if PUSH[3] < t < T['stable'] else 0)) if i == 3 else {}))
    j = figure(c, man, O)
    if near: item(c, 0, *pos[0], t=t); h = j['a2h']; circ(c, *h, .2*S, O)
    if pos[1] and front(1): item(c, 1, *pos[1], t=t)
    if lap:                                          # 金魚鉢をかぶる
        h = j['head']; c.save(); c.translate(h[0], h[1]); c.rotate(man['torso']*-1+4); circ(c, 0, 0, 84, WHITE, a=.55); q = skia.Path(); q.addCircle(0, 0, 80); c.save(); c.clipPath(q, doAntiAlias=True); rect(c, -90, -34, 180, 130, L, a=.55); c.restore()
        a = t*2.6; fishy(c, math.cos(a)*50, -4+math.sin(a*1.7)*16, .62, -1 if math.sin(a) > 0 else 1, D); circ(c, 0, 0, 84, D, stroke=9); rect(c, -58, 72, 116, 17, D, r=8); c.drawArc(skia.Rect.MakeLTRB(-64, -64, 64, 64), 200, 50, False, P(WHITE, stroke=10)); c.restore()
    if cat_on_floor:
        cat(c, x, y, f, CAT.at(t), t)
        if lap: j2 = joints(man); pt = P(O); capsule(c, j2['sh'], j2['a1e'], .27*S, .23*S, pt); capsule(c, j2['a1e'], j2['a1h'], .23*S, .2*S, pt)
    fx(c, t, j, x, y, pos)
def fx(c, t, j, x, y, pos):
    hd = j['head']; u = t if t < 1 else t-DUR if t > DUR-1.3 else None
    if u is not None:
        for i in range(-3, 1):
            v = (u-i*.34)/.75
            if 0 < v < 1: note(c, hd[0]+70+(i % 2)*36-v*20, hd[1]-60-v*110, 1.15, math.sin(math.pi*v)**.5)
    for a, i in ((T['s1'], 0), (T['s2'], 0), (T['s4'], 3)):          # ズッ
        k = prog(t, a, .22)
        if 0 < k < 1:
            for n in range(3): xx = IX+scoot(i, t)-60-n*16; poly(c, [(xx, LV[i]-10-n*22), (xx-34*(1-k)-8, LV[i]-10-n*22)], D, a=1-k*.6, stroke=8, close=False)
    bang(c, 800, 780, '!', t, T['s1']+.14, O, .4); bang(c, 800, 770, '!?', t, T['hop2']+.22, O, .45); bang(c, 860, 740, '!!', t, T['hop4']+.2, O, .5)
    for i in range(3):                                               # 受け止めた印
        k = prog(t, CATCH[i], .2)
        if 0 < k < 1: lines(c, pos[i][0], pos[i][1]-50, 9, 90+50*k, 124+70*k, O, 1, 0, 360, 11, 1-k*.5)
    k = prog(t, CATCH[3], .24)
    if 0 < k < 1: lines(c, pos[3][0], pos[3][1]-60, 12, 120+70*k, 165+100*k, O, 1, 0, 360, 13, 1-k*.5)
    for a, n in ((T['catch1']+.3, 1), (T['catch2']+.15, 2), (T['catch3']+.2, 2), (T['catch4']+.3, 3)):      # 汗
        for i in range(n):
            v = (t-a-i*.12)/.5
            if 0 < v < 1: s = 1 if i % 2 else -1; drop_(c, hd[0]+s*(74+60*v), hd[1]-30-110*v*(1-v)*2, .9)
    if PUSH[3]+.1 < t < CATCH[3]:                                    # こぼれる水
        for i in range(5):
            v = ((t-PUSH[3])*1.3+i*.2) % 1; circ(c, pos[3][0]-40+i*20+math.sin(i*2.)*20*v, pos[3][1]-160-90*v*(1.2-v), 9*(1-v)+2, L)
    if T['hero']+.02 <= t < T['down']+.15:
        k = back(prog(t, T['hero']+.02, .16)); 
        for i, (dx, dy) in enumerate(((-300, -520), (250, -430), (-330, -130), (210, -60), (40, -680))):
            s = (22+8*math.sin(t*9+i*2))*k*(1-prog(t, T['down'], .15)); px, py = 790+dx, 1130+dy; poly(c, [(px, py-s*2), (px+s*.5, py-s*.5), (px+s*2, py), (px+s*.5, py+s*.5), (px, py+s*2), (px-s*.5, py+s*.5), (px-s*2, py), (px-s*.5, py-s*.5)], WHITE); poly(c, [(px, py-s*2), (px+s*.5, py-s*.5), (px+s*2, py), (px+s*.5, py+s*.5), (px, py+s*2), (px-s*.5, py+s*.5), (px-s*2, py), (px-s*.5, py-s*.5)], O, stroke=6)
    # ハート
    if T['rub'] <= t < T['oh']:
        for i in range(6):
            v = (t-T['rub']-.15-i*.27)/.9
            if 0 < v < 1: heart(c, x+30+(i % 3)*44-40+math.sin(v*6+i)*14, FL-230-190*v, .55+.25*(i % 2), math.sin(math.pi*v)**.6, O, 10*math.sin(i*3+v*4))
    if T['love'] <= t < T['oh']: k = back(prog(t, T['love'], .16), 2.6)*(1+.09*math.sin(t*15)); heart(c, 948, 600, 2.7*k, 1, O, 8)
    if T['oh']+.05 <= t < T['crash']-.1:
        for i in range(3):
            k = back(prog(t, T['oh']+.05+i*.1, .08))
            if k > 0: circ(c, 850+i*44, 800, 12*k, O)
    u = t-T['crash']                                                 # がしゃーん
    if 0 <= u < .95:
        r = random.Random(5)
        for i in range(26):
            a, d, s = r.uniform(0, 6.28), r.uniform(60, 420), r.uniform(70, 150); k = out(prog(u, 0, .22)); z = 1-prog(u, .34+r.uniform(0, .25), .3); px, py = 790+math.cos(a)*d*k, 1210+math.sin(a)*d*.62*k-40*u
            if z > 0: circ(c, px, min(py, FL-10), s*k*z+5, D); 
        r = random.Random(5)
        for i in range(26):
            a, d, s = r.uniform(0, 6.28), r.uniform(60, 420), r.uniform(70, 150); k = out(prog(u, 0, .22)); z = 1-prog(u, .34+r.uniform(0, .25), .3); px, py = 790+math.cos(a)*d*k, 1210+math.sin(a)*d*.62*k-40*u
            if z > 0: circ(c, px, min(py, FL-10), max(0, s*k*z-5), (WHITE, WALL, L)[i % 3])
    if T['lap']+.1 <= t < T['tidy']:
        for i in range(8):
            v = (t-T['lap']-.1-i*.27)/1.0
            if 0 < v < 1: heart(c, 690+(i % 3)*60+math.sin(v*5+i)*16, 1130-210*v, .6+.3*(i % 2), math.sin(math.pi*v)**.6, O, 12*math.sin(i*2+v*4))
    for i in range(4):
        k = prog(t, T['p%d' % (i+1)], .2)
        if 0 < k < 1: lines(c, IX, LV[i]-60, 9, 92+40*k, 126+60*k, O, 1, -200, 20, 11, 1-k*.5)

# ---------------------------------------------------------------- カメラ
S0, WIDE, CUT_C, CUT_M = (556, 1135, 1.36), (556, 945, 1.03), (420, 250, 2.0), (790, 930, 1.9)
def cam(t):
    if t < T['hop2']: return S0 if t < T['push1'] else tuple(lerp(a, b_, out(prog(t, T['push1'], .3))) for a, b_ in zip(S0, (600, 1160, 1.42)))
    if t < T['cu']:
        a = tuple(lerp(p, q, inout(prog(t, T['hop2']+.05, .35))) for p, q in zip((600, 1160, 1.42), (592, 1010, 1.12))); a = tuple(lerp(p, q, inout(prog(t, T['hop3']+.05, .35))) for p, q in zip(a, (572, 960, 1.06)))
        return tuple(lerp(p, q, inout(prog(t, T['hop4'], .3))) for p, q in zip(a, WIDE))
    if t < T['plead']: k = prog(t, T['cu'], 1.0); return CUT_C[0], CUT_C[1], lerp(1.9, 2.05, k)
    if t < T['back4']: k = prog(t, T['plead'], .7); return CUT_M[0], CUT_M[1], lerp(1.8, 2.0, k)
    if t < T['catch4']: k = inout(prog(t, T['push4']+.05, 1.35)); return lerp(420, 640, k), lerp(250, 830, k), lerp(2.05, 1.55, k)
    if t < T['down']: k = out(prog(t, T['catch4']+.02, .14)); q = out(prog(t, T['hero'], .14)); return lerp(640, 600, k), lerp(830, 985, k), lerp(lerp(1.55, 1.06, k), 1.14, q)
    if t < T['crash']+.08:
        a = tuple(lerp(p, q, inout(prog(t, T['down']+.1, .5))) for p, q in zip((600, 985, 1.14), (660, 1080, 1.3))); a = tuple(lerp(p, q, inout(prog(t, T['rub'], 1.2))) for p, q in zip(a, (690, 1120, 1.42)))
        return tuple(lerp(p, q, out(prog(t, T['oh'], .14))) for p, q in zip(a, (700, 1030, 1.16)))
    if t < T['tidy']: return tuple(lerp(p, q, inout(prog(t, T['crash']+.3, .9))) for p, q in zip((700, 1030, 1.16), (755, 1200, 1.55)))
    if t < T['done']: return WIDE
    return tuple(lerp(p, q, inout(prog(t, T['done']+.05, .45))) for p, q in zip(WIDE, S0))
CUTS = (T['cu'], T['plead'], T['back4'], T['tidy'])
SHAKES = [(T['crash'], 58, 6.5), (T['catch4'], 26, 9), (T['catch1'], 10, 12), (T['catch2'], 10, 12), (T['catch3'], 14, 11), (T['walk'], 8, 13)]+[(T['p%d' % i], 5, 14) for i in (1, 2, 3, 4)]
def shake(t): return sum(A*math.exp(-(t-s)*k)*math.cos((t-s)*62) for s, A, k in SHAKES if s <= t < s+1.2)
def smear(t): return sum(A*.42*math.exp(-(t-s)*k*1.1) for s, A, k in SHAKES if s <= t < s+.6 and A > 20)
def paint(c, t):
    v = smear(t); x, y, z = cam(t)
    if v > .6: p = skia.Paint(); p.setImageFilter(skia.ImageFilters.Blur(.01, v, skia.TileMode.kClamp)); c.saveLayer(None, p)
    c.save(); c.translate(W/2, H/2+shake(t)); c.scale(z, z); c.translate(-x, -y); scene(c, t); c.restore()
    if v > .6: c.restore()
HOT = [(.3, 1.3, 6), (1.8, 2.8, 10), (2.9, 4.1, 9), (4.6, 5.9, 9), (6.35, 6.9, 9), (7.3, 7.8, 6), (8.0, 8.7, 5), (8.9, 11.6, 6), (12.45, 13.0, 12), (13., 14.2, 4), (15.4, 16.2, 6), (16.1, 17.3, 12), (19.0, 21.0, 10)]
if __name__ == '__main__': run(paint, DUR, HOT, sys.argv[1:], WALL)
