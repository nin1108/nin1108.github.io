"""ピクトグラムのコメディ Shorts「釣り」(1080x1920 / 60fps) の映像を描く。
使い方: python render.py out.mp4                       … 全編
        python render.py out.mp4 開始コマ 終了コマ      … 一部だけ描き直す
        python render.py --sheet a.png 列数 幅 時刻...  … 確認用の一覧
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from picto import *

W, H, DUR = 1080, 1920, 22.0
B, D, M, L = 0xFF1B62B2, 0xFF0F2B50, 0xFF5F8AB8, 0xFF7AB3E2
SKY, G1, G2, G3, INK, WHITE = 0xFFF5F6F7, 0xFFE6E8EA, 0xFFCBCFD3, 0xFFD9DCDF, 0xFF1A1A1C, 0xFFFFFFFF
SEA = (0xFFD9E8F5, 0xFFC2D9EC, 0xFFABC9E2, 0xFF95B8D6)
LOOP = 2*math.pi/DUR                 # この倍数の速さなら終わりと始まりがつながる
WL, BOT = 1240, 4200                 # 水面と海底
DECK, BX, MX, BAGX = WL-10, 590, 745, 372

T = dict(toss=.95, plop=1.5, dive=1.62, hit=3.6, pick=4.45, angry=4.7, up=5.5, fish=5.75,
         d1=6.45, p1=6.8, t1=7.45, s1=7.95, k1=8.2, d2=8.4, p2=8.6, t2=9.05, s2=9.5, k2=9.7, d3=9.8, p3=9.95, t3=10.35, s3=10.8, k3=11.0,
         bite=11.95, down=13.0, tug=13.55, crouch=14.35, launch=14.6, burst=15.0, slam=15.6, land=16.75, point=17.15, bow=17.6, leave=18.2, splash=18.6,
         gift=18.85, catch=19.4, cheer=19.45, close=20.2, open=20.25, drink=20.55, peek=21.05)

# ---------------------------------------------------------------- 小道具
def can(c, x, y, rot=0, s=1.):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s)
    rect(c, -33, -52, 66, 104, WHITE, r=12); rect(c, -33, -24, 66, 50, B); poly(c, [(-12, 14), (0, -14), (12, 14)], WHITE)
    rect(c, -33, -52, 66, 104, D, r=12, stroke=8); rect(c, -20, -63, 40, 10, D, r=5); c.restore()
def boot(c, x, y, rot=0, s=1.):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s); p = skia.Path()
    p.moveTo(-38, -88); p.lineTo(34, -88); p.lineTo(32, 6); p.quadTo(86, 14, 92, 58); p.lineTo(-40, 58); p.close()
    c.drawPath(p, P(B)); c.drawPath(p, P(D, stroke=8)); rect(c, -46, 52, 144, 20, D, r=7); rect(c, -46, -100, 88, 24, WHITE, r=8); rect(c, -46, -100, 88, 24, D, r=8, stroke=8); c.restore()
def tire(c, x, y, rot=0, s=1.):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s)
    for i in range(12): c.rotate(30); rect(c, -13, -98, 26, 24, D, r=4)
    circ(c, 0, 0, 64, D, stroke=48); circ(c, 0, 0, 62, M, stroke=7); c.restore()
KIND = dict(can=can, boot=boot, tire=tire)
def bag(c, x, y, s=1., t=0):
    """x,y は底の中央。ゴミがぎっしり詰まった袋"""
    c.save(); c.translate(x, y); c.scale(s, s); p = skia.Path()
    p.moveTo(-20, -262); p.cubicTo(-60, -230, -150, -200, -146, -90); p.cubicTo(-144, -10, -90, 0, 0, 0)
    p.cubicTo(90, 0, 144, -10, 146, -90); p.cubicTo(150, -200, 60, -230, 20, -262); p.close()
    c.drawPath(p, P(WHITE)); c.save(); c.clipPath(p, doAntiAlias=True)
    tire(c, -62, -70, 10, .72); boot(c, 62, -72, -14, .72); can(c, 6, -150, 24, .85); can(c, 92, -158, -40, .7); boot(c, -72, -178, 150, .6); can(c, 4, -36, 80, .75)
    for i in range(-6, 7): 
        for sg in (-1, 1): poly(c, [(i*52-150*sg, -280), (i*52+150*sg, 10)], L, a=.75, stroke=5, close=False)
    c.restore(); c.drawPath(p, P(D, stroke=11)); poly(c, [(-46, -296), (0, -258), (46, -296), (30, -248), (-30, -248)], D); rect(c, -30, -270, 60, 18, D, r=8); c.restore()
def fish(c, x, y, rot=0, s=1., col=B, flip=1):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s*flip, s); p = skia.Path()
    p.moveTo(78, 0); p.cubicTo(40, -52, -30, -46, -58, -6); p.lineTo(-104, -40); p.lineTo(-92, 0); p.lineTo(-104, 40); p.lineTo(-58, 6); p.cubicTo(-30, 46, 40, 52, 78, 0); p.close()
    c.drawPath(p, P(col)); circ(c, 42, -10, 8, WHITE); poly(c, [(16, -28), (6, 0), (16, 28)], WHITE, stroke=6, close=False); c.restore()
def anger(c, x, y, s=1., col=INK, a=1.):
    c.save(); c.translate(x, y); c.scale(s, s)
    for i in range(4):
        c.save(); c.rotate(90*i); p = skia.Path(); p.moveTo(10, -44); p.quadTo(10, -10, 44, -10); c.drawPath(p, P(col, a, 12)); c.restore()
    c.restore()
def note(c, x, y, s, a):
    c.save(); c.translate(x, y); c.scale(s, s); c.rotate(8); circ(c, -10, 24, 15, B, a); poly(c, [(2, 22), (2, -34), (28, -22)], B, a, 9, close=False); c.restore()
def bubbles(c, x, y0, t, t0, n, seed, dur=1.6, spread=60, rise=520):
    r = random.Random(seed)
    for i in range(n):
        u = t-t0-r.uniform(0, dur*.5); ox, rad, sp = r.uniform(-spread, spread), r.uniform(6, 20), r.uniform(.7, 1.2)
        if 0 < u < dur:
            y = y0-rise*sp*u
            if y > WL+20: circ(c, x+ox+math.sin(u*7+i)*14, y, rad, WHITE, a=(1-prog(u, dur-.3, .3)), stroke=6)
def splash(c, x, t, t0, pw=1., seed=1):
    u = t-t0
    if not 0 <= u < 1.1: return
    r = random.Random(seed); y0 = WL+4
    k = math.sin(math.pi*clamp(u/.42))
    if u < .42:                       # 水柱
        c.save(); c.clipRect(skia.Rect.MakeLTRB(-400, -900, 1500, y0+8))
        for dx, h, w in ((-118, 74, 26), (118, 82, 26), (-64, 150, 34), (64, 160, 34), (0, 235, 40)):
            capsule(c, (x+dx*pw, y0+10), (x+dx*1.5*pw, y0+10-h*k*pw), w*pw, w*.3*pw, P(L if dx else B))
        c.restore()
    for i in range(int(12*pw+4)):
        vx, vy, rad = r.uniform(-330, 330)*pw**.6, r.uniform(-1050, -380)*pw**.55, r.uniform(6, 17)*pw**.4
        y = y0+vy*u+2300*u*u
        if y < y0+8: circ(c, x+vx*u, y, rad*(1-u*.45), (B, L, M)[i % 3])
    for i in (0, 1):                  # 波紋
        v = u-.08-i*.16
        if 0 < v < .8: c.drawOval(skia.Rect.MakeLTRB(x-250*pw*v-30, WL+2-20*v, x+250*pw*v+30, WL+24+26*v), P(WHITE, 1-v/.8, 7))

# ---------------------------------------------------------------- 船のゆれ
def boat(t):
    dy, a = math.sin(t*2.0)*6, math.sin(t*1.7+.6)*1.1
    def kick(t0, amp, f=9, d=3.2): u = t-t0; return amp*math.exp(-u*d)*math.cos(u*f) if u >= 0 else 0
    k = inout(prog(t, T['bite'], .25))*(1-prog(t, T['burst'], .2))
    a += k*(-5.5+math.sin(t*31)*1.0); dy += k*(16+math.sin(t*27)*3)
    a += kick(T['slam'], -15)+kick(T['land'], 5, 11, 4)+kick(T['leave'], 4, 9, 4)
    dy += kick(T['slam'], 46, 10)+kick(T['land'], 22, 11, 4)
    a += -2.2*prog(t, T['slam'], .3)*(t < T['close']); 
    return dy, a
def boat_l(t):                       # 終わりのゆれを冒頭に合わせる
    if t < T['drink']: return boat(t)
    e_, s_ = boat(t), boat(t-DUR); k = inout(prog(t, T['drink'], DUR-T['drink'])); return lerp(e_[0], s_[0], k), lerp(e_[1], s_[1], k)
def world(p, t):
    dy, a = boat_l(t); r = math.radians(a); x, y = p[0]-BX, p[1]-WL
    return BX+x*math.cos(r)-y*math.sin(r), WL+dy+x*math.sin(r)+y*math.cos(r)

# ---------------------------------------------------------------- 男の芝居 (船の座標系)
seat = dict(l1=(84, -4), l2=(76, -12), floor=DECK)
m_drink = pose(MX, -1, torso=-10, head=-20, m1=(76, 40), a2=(20, 50), **seat)
m_drink2 = pose(MX, -1, torso=-15, head=-28, m1=(80, 22), a2=(20, 50), **seat)
m_look = pose(MX, -1, torso=4, head=6, a1=(38, 118), a2=(20, 50), **seat)
m_throw = pose(MX, -1, torso=-8, head=0, a1=(196, 232), a2=(35, 70), **seat)
m_fish = pose(MX, -1, torso=6, head=4, h1=(MX-92, 1016), h2=(MX-58, 1048), **seat)
m_bored = pose(MX, -1, torso=20, head=24, h1=(MX-88, 1050), h2=(MX-54, 1076), **seat)
m_yank = pose(MX, -1, torso=-16, head=-6, h1=(MX-104, 900), h2=(MX-76, 938), **seat)
m_flick = pose(MX+6, -1, torso=-24, head=-4, a1=(158, 176), a2=(140, 165), **seat)
stand = dict(l1=(34, 10), l2=(-22, -34), floor=DECK)
m_fight = pose(MX+38, -1, torso=-26, head=6, h1=(MX-86, 958), h2=(MX-58, 992), **stand)
m_fight2 = pose(MX+48, -1, torso=-36, head=2, h1=(MX-80, 930), h2=(MX-50, 966), **stand)
m_gasp = pose(MX+46, -1, torso=-22, head=-30, a1=(130, 165), a2=(-70, -120), **stand)
m_land = pose(MX+20, -1, torso=26, head=16, a1=(30, 10), a2=(10, -10), **seat)
m_look_up = pose(MX, -1, torso=-10, head=-28, a1=(40, 90), a2=(24, 70), **seat)
m_bow = pose(MX+40, -1, torso=58, head=26, a1=(60, 88), a2=(50, 80), **seat)
m_cheer = pose(MX, -1, torso=-10, head=-12, a1=(150, 176), a2=(-150, -172), **seat)
m_open = pose(MX, -1, torso=8, head=14, h1=(MX-84, 1000), h2=(MX-62, 985), **seat)
snap = (.13, back)
MAN = Track([(0, m_drink2, 0, out), (.42, m_drink, .1, inout), (.52, m_drink2, .1, inout), (.8, m_look, *snap), (T['toss'], m_throw, .13, out),
    (1.35, m_look, .2, inout), (T['up'], m_fish, 0, out), 
    (T['p1'], m_yank, .1, back), (T['t1'], m_flick, .1, out), (T['t1']+.4, m_fish, .16, inout),
    (T['p2'], m_yank, .1, back), (T['t2'], m_flick, .1, out), (T['t2']+.35, m_fish, .16, inout),
    (T['p3'], m_yank, .1, back), (T['t3'], m_flick, .1, out), (T['t3']+.4, m_bored, .3, inout),
    (T['bite']+.05, m_fight, *snap), (T['bite']+.42, m_fight2, .14, inout), (T['bite']+.62, m_fight, .14, inout), (T['bite']+.82, m_fight2, .14, inout),
    (T['burst'], m_gasp, *snap), (T['land'], m_land, 0, out), (T['land']+.18, m_look_up, *snap), (T['bow'], m_bow, .14, out), (T['leave']+.35, m_look_up, .18, inout),
    (T['cheer'], m_cheer, *snap), (T['close'], m_open, 0, out), (T['drink'], m_drink, .16, back), (T['drink']+.35, m_drink2, .1, inout), (T['drink']+.6, m_drink, .1, inout), (T['drink']+.85, m_drink2, .1, inout)])
def rod(t):
    """(手元, 角度, しなり)。角度 0 = 左水平、+ = 上"""
    j = joints(MAN.at(t)); rest = t < T['up'] or t >= T['burst']
    if rest: return (610, WL-112), 38, 0
    if t >= T['up']:
        a, b_ = 34, 12
        for p, tt_, e_ in ((T['p1'], T['t1'], .4), (T['p2'], T['t2'], .35), (T['p3'], T['t3'], .4)):
            if p <= t: a = lerp(34, 62, back(prog(t, p, .1))); b_ = 34*(1-prog(t, p, .2))+12
            if tt_ <= t: a = lerp(62, 100, out(prog(t, tt_, .1))); a = lerp(a, 34, inout(prog(t, tt_+e_-.02, .16)))
        for d in (T['d1'], T['d1']+.17, T['d2'], T['d3']):
            if d <= t < d+.12: b_ += 26*math.sin((t-d)/.12*math.pi)
        k = back(prog(t, T['bite'], .12)); return j['a1h'], lerp(a, 44, k), lerp(b_, 250+math.sin(t*33)*16, k)
def rod_tip(r):
    (x, y), a, b_ = r; a = math.radians(a); n = 430
    return x-math.cos(a)*n, y-math.sin(a)*n+b_
FX = 190
def floaty(t):
    y = WL+math.sin(t*3)*5
    for d in (T['d1'], T['d1']+.17, T['d2'], T['d3']):
        if d <= t < d+.15: y += 34*math.sin((t-d)/.15*math.pi)
    return y
CATCH = [('can', T['p1'], T['t1'], T['s1']), ('boot', T['p2'], T['t2'], T['s2']), ('tire', T['p3'], T['t3'], T['s3'])]
def arc(p, q, k, h): return lerp(p[0], q[0], k), lerp(p[1], q[1], k)-4*h*k*(1-k)

# ---------------------------------------------------------------- 河童の芝居
kn = dict(floor=BOT); KX = 560
k_nap = pose(KX+80, 1, rot=90, head=8, a1=(150, 262), a2=(150, 262), l1=(48, -46), l2=(26, 104), **kn)
k_nap['l2l'] = 96
k_hit = pose(KX, 1, torso=-14, head=-18, a1=(120, 160), a2=(-100, -140), l1=(70, 10), l2=(-40, -80), y=130, **kn)
k_ouch = pose(KX, 1, torso=12, head=16, m1=(-6, -52), a2=(-24, 40), l1=(16, 2), l2=(-14, -10), **kn)
k_pick = pose(KX+34, 1, torso=62, head=-8, a1=(26, 20), a2=(-20, -40), l1=(60, -30), l2=(10, -40), **kn)
k_angry = pose(KX, 1, torso=-8, head=-26, a1=(140, 176), a2=(-34, 34), l1=(20, 4), l2=(-20, -10), **kn)
k_angry2 = pose(KX, 1, torso=-2, head=-26, a1=(112, 150), a2=(-34, 34), l1=(20, 4), l2=(-20, -10), **kn)
KB = 640
k_line = pose(KB, -1, torso=4, head=-22, a1=(128, 168), a2=(70, 130), l1=(18, 2), l2=(-18, -8), **kn)
k_tug = pose(KB, -1, torso=22, head=-26, a1=(92, 128), a2=(50, 100), l1=(34, 2), l2=(-22, -34), **kn)
k_crouch = pose(420, -1, torso=26, head=-30, a1=(150, 172), a2=(-150, -174), l1=(88, -40), l2=(76, -50), **kn)
up = dict(a1=(166, 174), a2=(-166, -174))
k_rise = pose(300, 1, torso=4, head=-10, l1=(8, -6), l2=(-10, -20), floor=0, **up)
k_hang = pose(0, 1, torso=6, head=-4, l1=(86, -26), l2=(40, -64), floor=0, **up)
k_cross = pose(0, 1, torso=-6, head=8, a1=(38, 118), a2=(30, 124), l1=(24, 6), l2=(-24, -6), floor=0)
k_point = pose(0, 1, torso=12, head=10, a1=(58, 60), a2=(-36, 34), l1=(26, 6), l2=(-26, -8), floor=0)
k_nod = pose(0, 1, torso=4, head=34, a1=(38, 118), a2=(30, 124), l1=(24, 6), l2=(-24, -6), floor=0)
k_dive = pose(0, -1, torso=0, head=-10, rot=-128, a1=(170, 178), a2=(160, 172), l1=(6, -8), l2=(-8, -20), floor=0)
KAP1 = Track([(0, k_nap, 0, out), (T['hit'], k_hit, .1, out), (T['hit']+.34, k_ouch, .13, lambda k: k*k), (T['pick'], k_pick, .12, out),
    (T['angry'], k_angry, *snap)]+[(T['angry']+.24+i*.12, (k_angry2, k_angry)[i % 2], .1, inout) for i in range(5)])
KAP2 = Track([(0, k_line, 0, out), (T['tug'], k_tug, .09, out), (T['tug']+.16, k_line, .1, inout), (T['tug']+.32, k_tug, .09, out), (T['tug']+.5, k_line, .1, inout), (T['crouch'], k_crouch, .14, out)])
def kappa(c, p, front=None):
    def shell(c, j):
        a, b_ = j['sh'], j['hip']; ang = math.degrees(math.atan2(a[1]-b_[1], a[0]-b_[0]))+90
        c.save(); c.translate((a[0]+b_[0])/2, (a[1]+b_[1])/2); c.rotate(ang); c.scale(p['face'], 1)
        o = skia.Rect.MakeLTRB(-84, -98, 30, 104); c.drawOval(o, P(M)); c.drawOval(o, P(INK, stroke=11))
        poly(c, [(-34, -88), (-52, -34), (-52, 34), (-34, 94)], INK, stroke=7, close=False)
        for y in (-34, 34): poly(c, [(-52, y), (-80, y*1.15)], INK, stroke=7, close=False)
        c.restore()
    def hat(c):
        # くちばし
        q = skia.Path(); q.moveTo(20, -4); q.quadTo(52, -4, 72, 14); q.quadTo(52, 32, 18, 30); q.close()
        c.drawPath(q, P(WHITE)); c.drawPath(q, P(INK, stroke=8)); poly(c, [(36, 14), (68, 14)], INK, stroke=5, close=False)
        circ(c, 0, 0, .5*S, INK); rect(c, 4, -14, 29, 13, WHITE, r=6)
        # お皿と、まわりのぎざぎざの髪
        poly(c, [(-34, -36), (34, -36), (62, -16), (40, -20), (30, -20), (-14, -20), (-26, 14), (-36, -4), (-54, 16), (-50, -10), (-74, -2), (-50, -26)], INK)
        o = skia.Rect.MakeLTRB(-30, -48, 30, -32); c.drawOval(o, P(INK, stroke=9)); c.drawOval(o, P(WHITE))
    return figure(c, p, INK, behind=shell, hat=hat, front=front)
HEADN = joints(k_nap)['head']

def haul(t):
    """海底から打ち上がるまでの (進み, 高さ, 袋の x, 袋の底 y)"""
    k = prog(t, T['launch'], .4); rise = (BOT-WL-200)*k**1.7; lift = back(prog(t, T['crouch']+.02, .14))
    return k, rise, lerp(330, 420, lift), (BOT-540 if k > 0 else lerp(BOT, BOT-330, lift))-rise
def leap(t):
    """飛び出してから船に落ちるまでの河童の (x, 足元 y)"""
    top = (330, 905)
    if t < T['burst']+.22: k = out(prog(t, T['burst']-.02, .24)); return lerp(170, top[0], k), lerp(WL+480, top[1], k)
    if t < T['slam']-.09: u = t-T['burst']-.22; return top[0]+u*30, top[1]-10*math.sin(u*9)
    k = prog(t, T['slam']-.09, .09)**2; return lerp(top[0]+9, BAGX, k), lerp(top[1], DECK-262, k)
def fly(t):
    """船に跳ね上げられた男の高さと回転"""
    d = T['land']-T['slam']; k = clamp((t-T['slam'])/d); return 4*1750*k*(1-k), k*720

# ---------------------------------------------------------------- 背景
def background(c, t):
    c.drawColor(SKY)
    c.save(); c.translate(860, 300); circ(c, 0, 0, 104, B); c.rotate(t*360/DUR)
    for i in range(12): c.rotate(30); poly(c, [(-22, -128), (22, -128), (0, -170)], B)
    c.restore()
    d = 26*math.sin(t/DUR*2*math.pi)
    cloud(c, 270+d, 330, 1.25, B); cloud(c, 560-d, 520, .85, B); cloud(c, 80-d*.6, 620, .8, B)
    for p, col in (([(-200, WL), (40, 1010), (150, 1080), (300, 1000), (520, 1130), (700, WL)], G1), ([(560, WL), (760, 1100), (860, 1140), (1010, 1040), (1300, WL)], G1), ([(-200, WL), (-40, 1120), (180, 1180), (330, WL)], G3)):
        poly(c, [(x, y+20) for x, y in p], col)
    rect(c, 122, 1010, 40, 190, G2); poly(c, [(112, 1012), (172, 1012), (142, 972)], G2); rect(c, 126, 1030, 32, 24, SKY); rect(c, 106, 1190, 72, 60, G2)
def wave_y(x, t, amp=9): return WL+math.sin(x*.019+t*LOOP*8)*amp+math.sin(x*.043-t*LOOP*6)*amp*.4
def sea(c, t):
    for i, col in enumerate(SEA):
        y0 = 0 if i == 0 else 560+(i-1)*760
        pts = [(x, wave_y(x, t+i) + y0 + (math.sin(x*.009+i*2+t*.6)*34 if i else 0)) for x in range(-300, 1421, 20)]
        poly(c, pts+[(1420, BOT+900), (-300, BOT+900)], col)
        if i == 0: poly(c, pts, B, stroke=11, close=False)
    for x, w, a in ((180, 120, .30), (470, 70, .22), (760, 150, .26)):      # 光の筋
        poly(c, [(x, WL+14), (x+w, WL+14), (x+w-330, WL+1500), (x-520, WL+1500)], WHITE, a=a*.7)
def seabed(c, t):
    r = random.Random(4)
    for x, h, w in ((60, 420, 250), (330, 250, 300), (820, 520, 320), (1080, 330, 280)):       # 岩かげ
        poly(c, [(x-w*.7, BOT+10), (x-w*.35, BOT-h*.8), (x, BOT-h), (x+w*.4, BOT-h*.7), (x+w*.7, BOT+10)], 0xFF86ABCC)
    # 河童の家
    rect(c, 770, BOT-300, 250, 300, 0xFF7099BF); poly(c, [(715, BOT-290), (895, BOT-450), (1075, BOT-290)], 0xFF5C87B0); rect(c, 850, BOT-190, 90, 190, 0xFF5C87B0, r=40); circ(c, 895, BOT-345, 26, SEA[3])
    for x0, h, ph in ((60, 420, 0), (112, 300, 1), (1040, 360, 2), (20, 250, 3), (700, 170, 4)):                             # 海藻
        pts = [(x0+math.sin(k*.9+t*1.6+ph)*20*(k/10), BOT-h*k/10) for k in range(11)]; poly(c, pts, M, stroke=24, close=False)
    rect(c, -300, BOT, 1700, 1000, B)
    for i in range(-6, 24): poly(c, [(i*62, BOT+84), (i*62+31, BOT+26), (i*62+62, BOT+84)], D)
    rect(c, -300, BOT+82, 1700, 1000, D)
    for i in range(46): x, y = r.uniform(-50, 1130), r.uniform(BOT+120, BOT+680); rect(c, x, y, r.uniform(24, 70), 16, B, r=8)
    for x in (250, 955): 
        c.save(); c.translate(x, BOT+30); 
        for k in range(5): c.save(); c.rotate(72*k); poly(c, [(-12, -8), (0, -40), (12, -8)], L); c.restore()
        circ(c, 0, 0, 14, L); c.restore()
def swimmers(c, t):
    for i, (y, sp, s, col, x0) in enumerate(((1700, 90, .8, M, 60), (2080, -140, .9, B, 1000), (2350, 160, .7, B, -80), (2500, 160, .55, B, -180), (2430, 160, .5, B, -260), (2900, -120, 1.15, M, 1050), (3250, 130, .85, D, 0))):
        x = (x0+sp*t+300) % 1700-300; fish(c, x, y+math.sin(t*3+i)*12, 0, s, col, 1 if sp > 0 else -1)
    for x, y in ((840, 2650), (180, 3080)):                      # くらげ
        yy = y+math.sin(t*2+x)*30; c.drawArc(skia.Rect.MakeLTRB(x-62, yy-62, x+62, yy+62), 180, 180, True, P(WHITE)); c.drawArc(skia.Rect.MakeLTRB(x-62, yy-62, x+62, yy+62), 180, 180, True, P(M, stroke=8))
        for k in (-36, 0, 36): poly(c, [(x+k+math.sin(q*1.2+t*4)*9, yy+8+q*20) for q in range(5)], M, stroke=8, close=False)

# ---------------------------------------------------------------- 船と男
def hull(c, tint=None):
    p = skia.Path(); p.moveTo(228, WL-104); p.lineTo(948, WL-104); p.quadTo(940, WL+30, 860, WL+74); p.lineTo(330, WL+74); p.quadTo(262, WL+30, 228, WL-104); p.close()
    if tint: c.drawPath(p, P(tint)); return
    c.drawPath(p, P(D)); rect(c, 212, WL-122, 752, 30, B, r=12); rect(c, 300, WL-62, 560, 12, M, r=6)
def fishing_line(c, t, r):
    if t < T['up'] or t >= T['burst']: return
    tip = world(rod_tip(r), t); col = P(D, stroke=4)
    fl = True
    for kind, p, th, s in CATCH:
        if p <= t < th+.42: fl = False
    if t >= T['bite']:
        _, _, bx, by = haul(t); end = (bx, by-275); poly(c, [tip, (tip[0]-10+math.sin(t*70)*2, min(WL+30, end[1])), end], D, stroke=4, close=False); return
    if fl:
        y = floaty(t); q = skia.Path(); q.moveTo(*tip); q.quadTo(lerp(tip[0], FX, .4)+20, lerp(tip[1], y, .6), FX, y-30); c.drawPath(q, col)
        poly(c, [(FX, y), (FX+6, WL+430)], D, stroke=4, close=False)
        circ(c, FX, y-8, 20, WHITE); c.drawArc(skia.Rect.MakeLTRB(FX-20, y-28, FX+20, y+12), 180, 180, True, P(B)); circ(c, FX, y-8, 20, D, stroke=6); poly(c, [(FX, y-28), (FX, y-44)], D, stroke=6, close=False)
        q = skia.Path(); q.moveTo(FX+6, WL+430); q.lineTo(FX+6, WL+462); q.arcTo(skia.Rect.MakeLTRB(FX-26, WL+446, FX+6, WL+482), 0, 170, False); c.drawPath(q, P(D, stroke=6))
def caught(t):
    """釣れたゴミの (種類, x, y, 回転, 糸つき)"""
    for kind, p, th, s in CATCH:
        if p <= t < th:
            tip = world(rod_tip(rod(t)), t); k = back(prog(t, p, .2), 1.4); sw = math.sin((t-p)*9)*20*math.exp(-(t-p)*2)
            tx, ty = tip[0]+sw*1.6, tip[1]+300
            return kind, lerp(FX, tx, k), lerp(WL+60, ty, k), sw*.8, True
        if th <= t < s:
            tip = world(rod_tip(rod(th-.01)), th); k = prog(t, th, s-th); x, y = arc((tip[0], tip[1]+300), (1005, WL+30), k, 330); return kind, x, y, 620*k, False
        if s <= t < s+.9:
            u = t-s; return kind, 1005-90*u, WL+60+720*u, 260+u*140, False
def man_and_boat(c, t):
    dy, a = boat_l(t); man = MAN.at(t); r = rod(t)
    c.save(); c.translate(BX, WL+dy); c.rotate(a); c.translate(-BX, -WL)
    rect(c, MX-20, WL-150, 90, 46, M, r=8)                       # 腰かけ
    man = dict(man, torso=man['torso']+math.sin(t*LOOP*10)*.8)
    def draw_rod():
        tip = rod_tip(r); (hx, hy), an, b_ = r; an = math.radians(an); q = skia.Path(); q.moveTo(hx+math.cos(an)*66, hy+math.sin(an)*66); q.lineTo(hx, hy)
        c.drawPath(q, P(D, stroke=17)); q = skia.Path(); q.moveTo(hx, hy); q.quadTo(hx-math.cos(an)*300, hy-math.sin(an)*300, *tip); c.drawPath(q, P(D, stroke=9)); circ(c, hx-math.cos(an)*26, hy-math.sin(an)*26+14, 15, D)
    if t < T['up'] or t >= T['burst']: draw_rod()
    def front(c, j):
        h, hd = j['a1h'], j['head']
        if T['up'] <= t < T['burst']: draw_rod()
        if t < T['toss']+.06 or t >= T['close']:
            sip = prog(t, T['drink'], .12) if t >= T['close'] else 1-prog(t, .8, .1)
            can(c, h[0]-14*(1-sip)-2, h[1]-34*(1-sip)-18*sip, lerp(0, 62, sip), .95)
    up_, rot = fly(t) if T['slam'] <= t < T['land'] else (0, 0)
    if up_: man = dict(m_gasp, y=up_, rot=rot)
    j = figure(c, man, B, front=front)
    # 袋と、その上の河童
    if T['slam'] <= t < T['close']:
        sq = 1+.10*math.exp(-(t-T['slam'])*9)*math.cos((t-T['slam'])*30)
        c.save(); c.translate(BAGX, DECK-4); c.scale(2-sq, sq); bag(c, 0, 0); c.restore()
        if t < T['leave']+.02:
            k = Track([(0, k_cross, 0, out), (T['point'], k_point, *snap), (T['bow']-.02, k_cross, *snap), (T['bow']+.24, k_nod, .1, inout), (T['bow']+.38, k_cross, .1, inout)]).at(t)
            if t < T['slam']+.14: k = mix(k_hang, k_cross, back(prog(t, T['slam'], .14)))
            c.save(); c.translate(BAGX, DECK-256); kappa(c, k); c.restore()
    # もらった魚
    if T['catch'] <= t < T['close']:
        u = t-T['catch']; fish(c, 560, WL-130-abs(math.sin(u*13))*52*math.exp(-u*1.1), math.sin(u*26)*16, 1.15, L)
    hull(c); c.restore()
    return j
def above(c, t):
    background(c, t)
    u = (t+.5) % 11                                              # かもめ
    for k in (0, 1):
        x, y = -100+u*190-k*130, 760-u*14+k*60; f = math.sin(t*8+k)*24
        q = skia.Path(); q.moveTo(x-52, y-12-f); q.quadTo(x-22, y-26, x, y); q.quadTo(x+22, y-26, x+52, y-12-f); c.drawPath(q, P(B, stroke=11))
    # 最後にのぞく河童
    if t >= T['peek']:
        k = out(prog(t, T['peek'], .25))*(1-inout(prog(t, DUR-.22, .2)))
        p = pose(0, -1, torso=0, head=0, floor=0); hd = joints(p)['head']
        c.save(); c.translate(1004, WL-40-hd[1]+(1-k)*150+math.sin(t*5)*3); c.scale(1, 1); kappa(c, p); c.restore()
    man_and_boat(c, t)
    sea(c, t)
    dy, a = boat_l(t); c.save()                                  # 水面下の船底
    clip = skia.Path(); clip.addPoly([skia.Point(x, wave_y(x, t)+5) for x in range(-300, 1421, 20)]+[skia.Point(1420, WL+400), skia.Point(-300, WL+400)], True); c.clipPath(clip, doAntiAlias=True)
    c.translate(BX, WL+dy); c.rotate(a); c.translate(-BX, -WL); hull(c, 0xFF9DBFDF); c.restore()
def splashes(c, t):
    for x, t0, pw, s in ((1005, T['plop'], .8, 1), (FX, T['p1']+.03, .7, 2), (1005, T['s1'], .8, 3), (FX, T['p2']+.03, .9, 4), (1005, T['s2'], 1., 5), (FX, T['p3']+.03, 1.05, 6), (1005, T['s3'], 1.3, 7),
                         (180, T['burst'], 2.3, 8), (250, T['slam']+.02, 1.2, 9), (900, T['slam']+.05, 1.1, 10), (170, T['splash'], 1.5, 11), (170, T['gift'], .8, 12)): splash(c, x, t, t0, pw, s)

def scene(c, t):
    above(c, t); swimmers(c, t); seabed(c, t)
    # 最初の缶
    if T['toss']+.06 <= t < T['up']:
        if t < T['plop']: k = prog(t, T['toss']+.06, T['plop']-T['toss']-.06); x, y = arc((830, 905), (1005, WL), k, 190); can(c, x, y, 40+500*k, .95)
        elif t < T['hit']:
            k = prog(t, T['plop'], T['hit']-T['plop']); q = inout(k)*.8+k*.2; x = lerp(1005, HEADN[0], inout(k))+math.sin(k*17)*34*(1-k); y = lerp(WL+20, HEADN[1]-86, q); can(c, x, y, 540+k*560, .95+.15*k); bubbles(c, x, y, t, T['plop']+.1, 10, 5, 1.1, 40, 300)
        elif t < T['pick']+.08: k = prog(t, T['hit'], .5); x, y = arc((HEADN[0], HEADN[1]-86), (KX+190, BOT-38), k, 190); can(c, x, y, 1100+k*340, 1.1)
    # 投げ返しの後、怒りの泡が上がる
    for i, tk in enumerate((T['k1'], T['k2'], T['k3'])):
        u = t-tk
        if 0 <= u < 1.15:
            y = 1960-560*u; r = (44, 56, 74)[i]; x = 850-i*70+math.sin(u*8)*16
            if y > WL+r: circ(c, x, y, r, WHITE); circ(c, x, y, r, B, stroke=8); anger(c, x, y, r/78, INK)
    ob = caught(t); r = rod(t)
    if ob:
        kind, x, y, rot, on = ob
        if on: poly(c, [world(rod_tip(r), t), (x, y-50)], D, stroke=4, close=False)
        elif t < next(q for q in CATCH if q[0] == kind)[2]+.42: tip = world(rod_tip(r), t); poly(c, [tip, (tip[0]-30, tip[1]+150)], D, stroke=4, close=False)
        KIND[kind](c, x, y, rot, dict(can=1.05, boot=1.1, tire=1.1)[kind])
    fishing_line(c, t, r); splashes(c, t)
    if t < T['up']+.2:
        def hold(c, j):
            if t >= T['pick']+.08: can(c, j['a1h'][0]+4, j['a1h'][1]-30, 10, 1.1)
        p = KAP1.at(t)
        if t < T['hit']: p = dict(p, torso=p['torso']+math.sin(t*2.6)*1.5)
        j = kappa(c, p, hold)
        if t < T['hit']:                                           # いびきの泡
            k = (t*.8) % 1; circ(c, j['head'][0]+64+k*14, j['head'][1]-20-k*18, 10+34*k, WHITE, stroke=7)
        for i in range(8):                                         # ぶつかった印
            k = prog(t, T['hit'], .2)
            if 0 < k < 1: a = math.radians(i*45+20); q = HEADN[0], HEADN[1]-60; poly(c, [(q[0]+math.cos(a)*(50+60*k), q[1]+math.sin(a)*(50+60*k)), (q[0]+math.cos(a)*(80+90*k), q[1]+math.sin(a)*(80+90*k))], INK, a=1-k*.5, stroke=11, close=False)
        if t >= T['angry']: k = back(prog(t, T['angry']+.05, .14), 3); anger(c, j['head'][0]-92, j['head'][1]-74, 1.15*k*(1+.08*math.sin(t*30)), INK)
        bang(c, KX+40, BOT-690, '!?', t, T['hit']+.12, INK, .75)
        bubbles(c, HEADN[0], HEADN[1], t, T['hit'], 10, 9, 1.0, 90, 420)
    if T['down'] <= t < T['burst']:
        k, rise, bx, by = haul(t); p = KAP2.at(t)
        if k > 0: p = dict(mix(k_crouch, dict(k_rise, face=-1, x=420, floor=BOT), out(prog(t, T['launch'], .1))), y=rise)
        if k > 0: bubbles(c, 420, BOT-100-rise, t, T['launch'], 26, 6, .7, 130, -300)
        kappa(c, p); bag(c, bx, by, 1.05 if k == 0 else 1.)
        if T['tug'] <= t < T['tug']+.6:
            for s in (T['tug'], T['tug']+.32):
                k2 = prog(t, s, .2)
                if 0 < k2 < 1:
                    for sg in (-1, 1): poly(c, [(560+sg*(60+30*k2), BOT-600+26*k2), (560+sg*(76+44*k2), BOT-570+26*k2)], INK, a=1-k2*.6, stroke=10, close=False)
    if T['burst'] <= t < T['slam']:
        x, y = leap(t); p = mix(k_rise, k_hang, back(prog(t, T['burst']+.1, .16))); c.save(); c.translate(x, y); j = kappa(c, dict(p, x=0)); c.restore()
        bag(c, x+(j['a1h'][0]+j['a2h'][0])/2, y+min(j['a1h'][1], j['a2h'][1])+22)
    if T['leave'] <= t < T['splash']+.1:                          # 帰る
        k = prog(t, T['leave'], T['splash']-T['leave']); q0 = world((BAGX, DECK-256), T['leave']); x, y = arc(q0, (150, WL+330), k, 300)
        p = mix(dict(k_cross, face=-1), k_dive, out(prog(k, .05, .4))); c.save(); c.clipRect(skia.Rect.MakeLTRB(-400, -900, 1500, WL+8)); c.translate(x, y); kappa(c, p); c.restore()
    if T['gift'] <= t < T['catch']:
        k = prog(t, T['gift'], T['catch']-T['gift']); x, y = arc((170, WL+20), (560, WL-140), k, 560); fish(c, x, y, lerp(-70, 60, k)+math.sin(t*30)*10, 1.15, L)
        for i in range(5): v = clamp(k-.07*i); q = arc((170, WL+20), (560, WL-140), v, 560); circ(c, q[0]-10, q[1]+24, 9-i, L, a=.9-.15*i)
    # 気持ちの記号
    for i in range(3):
        v = (t-T['fish']-i*.12)/.45
        if 0 < v < 1: note(c, (690, 590, 770)[i]-v*50, (700, 740, 650)[i]-v*90, 1.25, math.sin(math.pi*v)**.5)
    bang(c, 800, 660, '!', t, T['d1']+.1, B, .32); bang(c, 830, 660, '?', t, T['p1']+.24, B, .42)
    bang(c, 800, 660, '!', t, T['d2']+.05, B, .2); bang(c, 830, 660, '?', t, T['p2']+.16, B, .3)
    bang(c, 830, 660, '??', t, T['p3']+.12, B, .34); bang(c, 880, 600, '!?', t, T['bite']+.12, B, .8)
    if T['cheer']+.05 <= t < T['close']:
        k = back(prog(t, T['cheer']+.05, .15))
        for i in range(12):
            a = math.radians(i*30+t*40); q = (560, WL-160); r0, r1 = 118*k, (160 if i % 2 else 186)*k
            if math.sin(a) < .35: poly(c, [(q[0]+math.cos(a)*r0, q[1]+math.sin(a)*r0), (q[0]+math.cos(a)*r1, q[1]+math.sin(a)*r1)], B, stroke=11, close=False)
    if T['open']+.02 <= t < T['open']+.3:                         # プシュ
        k = prog(t, T['open']+.02, .28)
        for i in range(5): a = math.radians(-150+i*30); circ(c, 640+math.cos(a)*(30+80*k), 925+math.sin(a)*(30+80*k), 9*(1-k)+2, L)

# ---------------------------------------------------------------- カメラ
CLOSE, WIDE, SEAB = (775, 960, 1.9), (540, 960, 1.), (560, BOT-400, 1.22)
CAMS = [(0, CLOSE, 0, out), (T['dive'], (560, BOT-400, 1.22), T['hit']-T['dive']-.25, inout), (T['angry'], (560, BOT-440, 1.36), .12, out), (T['up'], WIDE, 0, out),
    (T['p1'], (560, 930, 1.06), .12, out), (T['t1']+.1, WIDE, .2, inout), (T['p3']+.75, (520, 1000, 1.12), .9, inout), (T['bite']+.02, (540, 990, 1.05), .1, out),
    (T['down'], (520, BOT-420, 1.14), .42, inout), (T['launch'], (540, 960, 1.), .4, lambda k: k**1.7), (T['burst']-.02, (540, 870, .9), .12, out), (T['slam']+.02, (540, 890, .95), .1, out), (T['land'], (540, 930, 1.), .14, out),
    (T['close'], CLOSE, 0, out)]
def cam(t):
    cur = CAMS[0][1]
    for kt, v, d, e_ in CAMS:
        if t < kt: break
        k = e_(prog(t, kt, d)) if d else 1; cur = tuple(lerp(a, b_, k) for a, b_ in zip(cur, v))
    return cur
SHAKES = [(T['hit'], 16, 11), (T['burst'], 34, 8), (T['slam'], 66, 6.5), (T['land'], 26, 10), (T['splash'], 10, 11), (T['k3'], 14, 10), (T['k2'], 8, 12), (T['k1'], 5, 12)]
def shake(t): return sum(A*math.exp(-(t-s)*k)*math.cos((t-s)*62) for s, A, k in SHAKES if s <= t < s+1.2)
def smear(t):
    v = sum(A*.42*math.exp(-(t-s)*k*1.1) for s, A, k in SHAKES if s <= t < s+.6 and A > 20)
    d = abs(cam(t+.008)[1]-cam(max(0, t-.008))[1]) if not any(abs(t-x) < .02 for x in (T['up'], T['close'])) else 0
    return max(v, min(40, d*.35))
def paint(c, t):
    x, y, z = cam(t); v = smear(t); whip = 0
    if T['up']-.14 <= t < T['up']: whip = prog(t, T['up']-.14, .14)**2
    if T['up'] <= t < T['up']+.2: whip = -(1-out(prog(t, T['up'], .2)))
    y -= whip*900 if whip > 0 else whip*700; v = max(v, abs(whip)*60)
    layer = v > .6
    if layer: p = skia.Paint(); p.setImageFilter(skia.ImageFilters.Blur(.01, v, skia.TileMode.kClamp)); c.saveLayer(None, p)
    c.save(); c.translate(W/2, H/2+shake(t)); c.scale(z, z); c.translate(-x, -y); scene(c, t); c.restore()
    if layer: c.restore()
HOT = [(.4, .6, 6), (.78, 1.6, 10), (1.6, 3.5, 5), (3.55, 4.1, 10), (4.4, 5.75, 8), (6.4, 7.05, 8), (7.4, 8.0, 8), (8.38, 11.1, 8), (11.9, 12.95, 8), (12.95, 13.45, 14), (13.5, 14.35, 8), (14.35, 15.35, 14), (15.45, 16.95, 14), (17.1, 17.3, 8), (17.55, 19.6, 8), (20.5, 20.75, 8), (21., 21.4, 5)]
if __name__ == '__main__': run(paint, DUR, HOT, sys.argv[1:], SKY)
