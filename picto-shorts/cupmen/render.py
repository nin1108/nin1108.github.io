"""ピクトグラムのコメディ Shorts「カップ麺の3分」(1080x1920 / 60fps) の映像を描く。
使い方: python render.py out.mp4            … 全編
        python render.py --still 9.9 a.png  … 1 枚だけ
        python render.py --sheet a.png      … 一覧
"""
import math, random, subprocess, sys
from multiprocessing import Pool
import numpy as np
import skia

W, H, FPS = 1080, 1920, 60
DUR = 22.6          # 差し込み前の長さ。下の T はこの時間で書いてある
INS = 2.4           # 差し込む場面「棚から新しいカップ麺を出す」の長さ
TOTAL = DUR+INS
FLOOR, CEIL = 1400, 215
G, D, M, L = 0xFF1B853D, 0xFF0F3A1E, 0xFF5F9E76, 0xFF6DB587
WALL, G1, G2, G3 = 0xFFF4F4F4, 0xFFE4E4E4, 0xFFC9C9C9, 0xFFD7D7D7
INK, WHITE = 0xFF1C1C1C, 0xFFFFFFFF

# ---------------------------------------------------------------- 道具
def P(c, a=1.0, stroke=0):
    p = skia.Paint(AntiAlias=True, Color=c)
    if a < 1: p.setAlphaf(max(0, a))
    if stroke:
        p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(stroke)
        p.setStrokeCap(skia.Paint.kRound_Cap); p.setStrokeJoin(skia.Paint.kRound_Join)
    return p
def rect(c, x, y, w, h, col, r=0, a=1.0, stroke=0):
    c.drawRoundRect(skia.Rect.MakeXYWH(x, y, w, h), r, r, P(col, a, stroke))
def circ(c, x, y, r, col, a=1.0, stroke=0): c.drawCircle(x, y, r, P(col, a, stroke))
def poly(c, pts, col, a=1.0, stroke=0, close=True):
    p = skia.Path(); p.moveTo(*pts[0])
    for q in pts[1:]: p.lineTo(*q)
    if close: p.close()
    c.drawPath(p, P(col, a, stroke))
def capsule(c, a, b, ra, rb, paint):
    """太さの違う 2 つの円をなめらかにつないだ手足"""
    dx, dy = b[0]-a[0], b[1]-a[1]; d = math.hypot(dx, dy)
    c.drawCircle(*a, ra, paint); c.drawCircle(*b, rb, paint)
    if d < abs(ra-rb)+1e-6: return
    base, off = math.atan2(dy, dx), math.acos((ra-rb)/d)
    pts = [(p[0]+r*math.cos(base+s*off), p[1]+r*math.sin(base+s*off))
           for p, r, s in ((a, ra, 1), (b, rb, 1), (b, rb, -1), (a, ra, -1))]
    path = skia.Path(); path.addPoly([skia.Point(*q) for q in pts], True); c.drawPath(path, paint)

clamp = lambda x, a=0., b=1.: max(a, min(b, x))
lerp = lambda a, b, k: a+(b-a)*k
def prog(t, a, d): return clamp((t-a)/d) if d > 0 else float(t >= a)
def out(k): return 1-(1-k)**3
def inout(k): return k*k*(3-2*k)
def back(k, s=1.9): k -= 1; return 1+k*k*((s+1)*k+s)

# ---------------------------------------------------------------- 人形
# 角度は度。0 = 真下、+ = 向いている側。手足は (付け根側, 先側)
S = 78
UA, LA, UL, LL, TO = 1.3, 1.22, 1.72, 1.72, 2.35
def pose(x, face, torso=0, head=0, a1=(10, 15), a2=(-10, -5), l1=(5, 0), l2=(-5, 0), y=0, rot=0, h1=None, h2=None):
    """h1/h2 は手先の画面座標。指定すると腕の角度を逆算する"""
    p = dict(x=x, face=face, torso=torso, head=head, y=y, rot=rot,
             a1u=a1[0], a1l=a1[1], a2u=a2[0], a2l=a2[1], l1u=l1[0], l1l=l1[1], l2u=l2[0], l2l=l2[1])
    for n, h in (('a1', h1), ('a2', h2)):
        if h:
            sx, sy = joints(p)['sh']
            dx, dy = (h[0]-sx)*face, h[1]-sy
            d = clamp(math.hypot(dx, dy), 12, (UA+LA)*S*.999)
            a = math.degrees(math.atan2(dx, dy))
            u, l = UA*S, LA*S
            A = math.degrees(math.acos(clamp((u*u+d*d-l*l)/(2*u*d), -1, 1)))
            B = math.degrees(math.acos(clamp((l*l+d*d-u*u)/(2*l*d), -1, 1)))
            p[n+'u'], p[n+'l'] = a-A, a+B      # ひじは後ろ下に曲げる
    return p
def joints(p):
    f, r0 = p['face'], p['rot']
    def go(o, ang, ln): a = math.radians(ang+r0); return (o[0]+f*math.sin(a)*ln*S, o[1]+math.cos(a)*ln*S)
    hip = (0, 0); j = dict(hip=hip)
    sh = go(hip, 180-p['torso'], TO); j['sh'] = sh
    j['head'] = go(sh, 180-p['torso']-p['head'], 1.13)
    for n, o, u, l in (('a1', sh, UA, LA), ('a2', sh, UA, LA), ('l1', hip, UL, LL), ('l2', hip, UL, LL)):
        e = go(o, p[n+'u'], u); j[n+'e'] = e; j[n+'h'] = go(e, p[n+'l'], l)
    rad = dict(hip=.42, sh=.5, head=.5, a1e=.23, a2e=.23, a1h=.2, a2h=.2, l1e=.3, l2e=.3, l1h=.24, l2h=.24)
    low = max(j[k][1]+rad[k]*S for k in j)
    ox, oy = p['x'], FLOOR-low-p['y']
    return {k: (v[0]+ox, v[1]+oy) for k, v in j.items()}
def mix(a, b, k):
    q = {}
    for n in a:
        if n == 'face': q[n] = b[n]; continue
        if n in ('x', 'y'): q[n] = lerp(a[n], b[n], k); continue
        d = (b[n]-a[n]+180) % 360-180; q[n] = a[n]+d*k
    return q
def figure(c, p, col, t=0, ninja=False, wind=0.0, front=None):
    j = joints(p); pt = P(col)
    if ninja:   # 首巻き
        n = lerp(j['sh'][0], j['head'][0], .45), lerp(j['sh'][1], j['head'][1], .45)
        up = -1 if j['head'][1] < j['sh'][1] else 1
        for i in (0, 1):
            pts = []
            for k in range(9):
                u = k/8; w = math.sin(t*9-u*5+i*1.2)*14*u
                if up < 0: pts.append((n[0]-p['face']*u*(150-i*26), n[1]+u*(34+i*30)*(1-wind)-u*150*wind+w))
                else: pts.append((n[0]-p['face']*(14+i*24)*(1 if u > .2 else u*5)+w*.6, n[1]+u*(112-i*26)))
            poly(c, pts, col, stroke=22, close=False)
    for n in ('a2', 'l2', 'l1'):
        o = j['sh'] if n[0] == 'a' else j['hip']; big = n[0] == 'l'
        r = (.36, .30, .24) if big else (.27, .23, .2)
        capsule(c, o, j[n+'e'], r[0]*S, r[1]*S, pt); capsule(c, j[n+'e'], j[n+'h'], r[1]*S, r[2]*S, pt)
    capsule(c, j['sh'], j['hip'], .5*S, .4*S, pt)
    circ(c, *j['head'], .5*S, col)
    if ninja:   # 目もと
        c.save(); c.translate(*j['head'])
        c.rotate(p['face']*(p['torso']+p['head']-p['rot']))
        rect(c, (2 if p['face'] > 0 else -.5*S), -.17*S, .5*S-2, .25*S, WALL, r=8); c.restore()
    if front: front(c, j)
    capsule(c, j['sh'], j['a1e'], .27*S, .23*S, pt); capsule(c, j['a1e'], j['a1h'], .23*S, .2*S, pt)
    return j
class Track:
    """(時刻, ポーズ, 動く時間, 動き方) の並び。止め → すばやい動き、で芝居をつける"""
    def __init__(s, keys): s.k = keys
    def at(s, t):
        cur = s.k[0][1]; start = None
        for i, (kt, p, d, e) in enumerate(s.k):
            if t < kt: break
            prev = cur
            cur = mix(prev, p, e(prog(t, kt, d))) if d > 0 else p
        return cur

# ---------------------------------------------------------------- 小道具
CUPX, TTOP = 520, FLOOR-150
def cup(c, x, y, rot=0, lid=True, sc=1.0, steam=0, t=0):
    """x,y は底の中央"""
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(sc, sc)
    body = [(-42, 0), (42, 0), (58, -126), (-58, -126)]
    poly(c, body, WHITE); 
    poly(c, [(-46.5, -34), (46.5, -34), (54, -94), (-54, -94)], G)
    pts = [(math.cos(a*.42)*(2.2+a*1.25), -64+math.sin(a*.42)*(2.2+a*1.25)) for a in range(17)]
    poly(c, pts, WHITE, stroke=6, close=False)
    poly(c, body, D, stroke=8)
    if lid: rect(c, -68, -142, 136, 18, D, r=6); rect(c, 50, -138, 34, 10, D, r=4)
    else: rect(c, -66, -136, 132, 14, D, r=7)
    c.restore()
    if steam: 
        for i in (-1, 0, 1):
            pts = [(x+i*34+math.sin(u*5+t*5+i)*9, y-165-u*78) for u in [k/10 for k in range(11)]]
            poly(c, pts, L, a=steam, stroke=9, close=False)
def kettle(c, hand, rot):
    c.save(); c.translate(*hand); c.rotate(rot)
    c.drawArc(skia.Rect.MakeLTRB(-52, -4, 52, 92), 180, 180, False, P(D, stroke=13))
    poly(c, [(-60, 120), (60, 120), (48, 44), (-48, 44)], D); rect(c, -64, 108, 128, 18, D, r=9)
    poly(c, [(-44, 104), (-112, 48), (-94, 40), (-40, 74)], D)
    rect(c, -13, 30, 26, 18, D, r=6); rect(c, -40, 84, 80, 9, M, r=4)
    c.restore()
    a = math.radians(rot); q = (-104, 43)
    return hand[0]+q[0]*math.cos(a)-q[1]*math.sin(a), hand[1]+q[0]*math.sin(a)+q[1]*math.cos(a)
def sticks(c, hand, ang, col, ln=150):
    for o in (-6, 6):
        a = math.radians(ang+o*.55)
        poly(c, [(hand[0]-math.sin(a)*38, hand[1]+math.cos(a)*38), (hand[0]+math.sin(a)*ln, hand[1]-math.cos(a)*ln)], col, stroke=9, close=False)
SEG = {'0': 'abcdef', '1': 'bc', '2': 'abged', '3': 'abgcd', '4': 'fgbc', '5': 'afgcd', '6': 'afgedc', '7': 'abc', '8': 'abcdefg', '9': 'abcdfg'}
def digit(c, ch, x, y, w, h, on, off):
    k = 22; h2 = h/2; e0, e1 = k*.12, k*.62
    def hs(yy): return [(x+e0, yy), (x+e1, yy-k/2), (x+w-e1, yy-k/2), (x+w-e0, yy), (x+w-e1, yy+k/2), (x+e1, yy+k/2)]
    def vs(xx, y0, y1): return [(xx, y0+e0), (xx+k/2, y0+e1), (xx+k/2, y1-e1), (xx, y1-e0), (xx-k/2, y1-e1), (xx-k/2, y0+e1)]
    s = dict(a=hs(y), g=hs(y+h2), d=hs(y+h), f=vs(x, y, y+h2), b=vs(x+w, y, y+h2), e=vs(x, y+h2, y+h), c=vs(x+w, y+h2, y+h))
    for n, p in s.items(): poly(c, p, on if n in SEG[ch] else off)
def timer(c, txt, alarm=False, pop=0):
    x, y, w, h = 330, 500, 420, 230
    c.save(); c.translate(540, 615); c.scale(1+pop*.07, 1+pop*.07); c.translate(-540, -615)
    rect(c, 400, y-26, 60, 34, M, r=8); rect(c, 620, y-26, 60, 34, M, r=8)
    rect(c, x, y, w, h, L, r=22); 
    bg, on, off = (G, WHITE, 0xFF2B9450) if alarm else (WHITE, G, 0xFFEDF3EF)
    rect(c, x+14, y+14, w-28, h-28, bg, r=12)
    for ch, dx in zip(txt.replace(':', ''), (58, 194, 300)): digit(c, ch, x+dx, y+50, 68, 130, on, off)
    for yy in (90, 142): circ(c, x+160, y+yy, 11, on)
    c.restore()
def bang(c, x, y, txt, t, t0, col=G, hold=.85):
    if not t0 <= t < t0+hold: return
    k = back(prog(t, t0, .14), 3); a = 1-prog(t, t0+hold-.18, .18)
    f = skia.Font(skia.Typeface('Inter', skia.FontStyle.BoldItalic()), 150)
    c.save(); c.translate(x, y-prog(t, t0+hold-.18, .18)*18); c.rotate(7); c.scale(k, k)
    p = P(col, a); w = f.measureText(txt)
    p2 = P(col, a, 9)
    c.drawString(txt, -w/2, 0, f, p); c.drawString(txt, -w/2, 0, f, p2); c.restore()

# ---------------------------------------------------------------- 時間割
T = dict(lid=1.3, wide=1.72, black=2.4, out=2.55, pan=3.15, peek=4.25, zoom=4.95, room=5.32,
         one=6.25, ten=7.15, c3=8.05, c2=8.6, c1=9.15, zero=9.7, boom=9.9, q=11.05, dash=11.9, eat=12.65,
         done=14.55, put=15.0, bow=15.35, smoke=16.15, look=17.05, flip=17.45, new=18.45, pour=19.35,
         d1=20.35, d2=20.75, d3=21.15, q2=21.6, back=22.22)
HOLES = [(230, T['boom']), (540, T['d2']), (850, T['d3'])]
MX, NX = 800, 235
sit = dict(l1=(97, -80), l2=(90, -84))
KH = (622, 940)
up = dict(l1=(6, -84), l2=(-2, -88))
m_pour = pose(MX-2, -1, torso=2, head=6, h1=KH, a2=(25, 70), **up)
m_lid = pose(MX, -1, torso=20, head=14, h1=(CUPX+22, TTOP-150), a2=(25, 70), **sit)
m_seat = pose(MX, -1, torso=2, head=-6, a1=(32, 82), a2=(22, 70), **sit)
m_slump = pose(MX, -1, torso=62, head=22, a1=(62, 100), a2=(50, 95), **sit)
m_ready = pose(MX, -1, torso=-4, head=8, a1=(150, 172), a2=(60, 105), **sit)
m_lean = pose(MX, -1, torso=16, head=8, a1=(140, 160), a2=(70, 100), **sit)
m_stab = pose(MX, -1, torso=26, head=10, h1=(CUPX+110, TTOP-215), a2=(70, 100), **sit)
m_leap = pose(815, -1, torso=-20, head=-12, a1=(118, 150), a2=(-95, -60), l1=(78, 40), l2=(-8, -28), y=95)
m_stag = pose(835, -1, torso=-16, head=-8, a1=(95, 135), a2=(-70, -35), l1=(55, 8), l2=(-12, -30))
m_reach = pose(830, -1, torso=26, head=-14, a1=(98, 100), a2=(82, 88), l1=(52, -8), l2=(-22, -48))
m_no = pose(800, -1, torso=16, head=-30, a1=(100, 130), a2=(92, 125), l1=(12, -82), l2=(2, -86))
m_orz = pose(935, -1, torso=76, head=26, a1=(4, 0), a2=(-4, -8), l1=(2, -86), l2=(-6, -88))
m_up = pose(935, -1, torso=70, head=-32, a1=(6, 2), a2=(-4, -8), l1=(2, -86), l2=(-6, -88))
m_hold = pose(MX, -1, torso=10, head=8, h1=(650, 1165), a2=(60, 110), **sit)
m_hero = pose(860, -1, torso=-4, head=-14, a1=(172, 178), a2=(-40, 40), l1=(88, 4), l2=(4, -84))
m_gaze = pose(MX-5, -1, torso=-6, head=-34, h1=KH, a2=(25, 70), **up)
snap = (.13, back)
MAN = Track([(0, m_pour, 0, out), (T['lid'], m_lid, *snap), (T['wide']+.02, m_seat, *snap),
    (T['one'], m_slump, 0, out), (T['ten'], m_ready, 0, out), (T['c3'], m_lean, *snap), (T['zero'], m_stab, .16, inout),
    (T['boom']+.03, m_leap, .16, out), (T['boom']+.55, m_stag, .14, lambda k: k*k),
    (T['dash']+.22, m_reach, *snap), (T['eat']+.55, m_no, *snap), (T['eat']+1.25, m_orz, .22, out),
    (T['look'], m_up, *snap), (T['flip'], m_hold, .14, out), (T['new'], m_hero, .15, back),
    (T['pour'], m_pour, 0, out), (T['q2'], m_gaze, *snap), (T['back']+.1, m_pour, .16, inout)])
n_fall = pose(NX, 1, torso=10, a1=(150, 170), a2=(-150, -120), l1=(50, -40), l2=(10, -50), y=1300)
n_land = pose(NX, 1, torso=30, head=-24, a1=(60, 30), a2=(-128, -120), l1=(98, 2), l2=(-62, -84))
n_stand = pose(NX, 1, torso=4, a1=(35, 125), a2=(25, 110), l1=(12, 2), l2=(-12, -6))
n_grab = pose(NX+20, 1, torso=34, head=-10, h1=(CUPX-50, TTOP-70), a2=(-60, -80), l1=(48, 2), l2=(-28, -40))
n_got = pose(NX-20, 1, torso=-8, head=-4, a1=(118, 160), a2=(-35, 20), l1=(14, 2), l2=(-14, -6))
n_eat = pose(NX-20, 1, torso=4, head=12, h1=(NX+88, 1034), h2=(NX+160, 940), l1=(14, 2), l2=(-14, -6))
n_drink = pose(NX-20, 1, torso=-16, head=-20, h1=(NX+92, 905), h2=(NX+70, 960), l1=(14, 2), l2=(-14, -6))
n_eat2 = pose(NX-20, 1, torso=-3, head=2, h1=(NX+80, 1008), h2=(NX+150, 912), l1=(14, 2), l2=(-14, -6))
n_puha = pose(NX-20, 1, torso=-14, head=-22, a1=(38, 84), a2=(-30, 30), l1=(14, 2), l2=(-14, -6))
n_put = pose(NX+20, 1, torso=30, head=0, h1=(CUPX-50, TTOP-70), a2=(-40, -60), l1=(48, 2), l2=(-28, -40))
n_pray = pose(NX, 1, torso=0, head=0, a1=(38, 140), a2=(34, 136), l1=(4, 0), l2=(-4, 0))
n_bow = pose(NX, 1, torso=48, head=14, a1=(72, 175), a2=(66, 171), l1=(4, 0), l2=(-4, 0))
e = T['eat']
NIN = Track([(T['boom'], n_fall, 0, out), (T['boom']+.001, n_land, .07, lambda k: k), (T['q']+.35, n_stand, *snap),
    (T['dash'], n_grab, .09, out), (T['dash']+.2, n_got, *snap), (e, n_eat, *snap),
    (e+.5, n_eat2, .1, out), (e+.75, n_eat, .1, out), (e+1.1, n_eat2, .1, out), (e+1.3, n_eat, .1, out), (e+1.42, n_drink, *snap),
    (T['done'], n_puha, *snap), (T['put'], n_put, *snap), (T['bow'], n_pray, *snap), (T['bow']+.25, n_bow, .16, out)])
CAMS = [(0, (645, 1245, 1.9), 0, out), (T['wide'], (540, 960, 1.0), .16, back), (T['room'], (580, 905, 1.12), 0, out),
    (T['c3'], (588, 895, 1.2), .12, out), (T['c2'], (596, 885, 1.28), .12, out), (T['c1'], (604, 878, 1.36), .12, out),
    (T['boom'], (540, 960, 1.0), .07, out), (T['eat'], (470, 1090, 1.25), .18, out), (T['put'], (540, 960, 1.0), .2, inout),
    (T['look'], (675, 1130, 1.33), .3, inout), (T['new'], (690, 1030, 1.38), .15, out), (T['pour'], (645, 1245, 1.9), 0, out),
    (T['d1']-.1, (540, 960, 1.0), .14, inout), (T['back'], (645, 1245, 1.9), .3, inout)]
def cam(t):
    cur = CAMS[0][1]
    for kt, v, d, e_ in CAMS:
        if t < kt: break
        k = e_(prog(t, kt, d)) if d else 1; cur = tuple(lerp(a, b, k) for a, b in zip(cur, v))
    return cur
SHAKES = [(T['boom']+.07, 62, 6.5), (T['d1'], 26, 11), (T['d2'], 26, 11), (T['d3'], 40, 9), (T['smoke'], 10, 10), (T['wide'], 7, 12), (T['put']+.13, 8, 14)]
def shake(t): return sum(A*math.exp(-(t-s)*k)*math.cos((t-s)*62) for s, A, k in SHAKES if s <= t < s+1.2)
def smear(t): return sum(A*.42*math.exp(-(t-s)*k*1.1) for s, A, k in SHAKES if s <= t < s+.6 and A > 20)

# ---------------------------------------------------------------- 部屋
def bricks(c, x0, y0, x1, y1, base):
    rect(c, x0, y0, x1-x0, y1-y0, G)
    y, n = base, 0
    while y < y1:
        x = x0-(n % 2)*118-40
        while x < x1: rect(c, x, y, 216, 56, D); x += 236
        y += 76; n += 1
def shards(t, t0, x0, seed, n=16):
    """天井のかけら。放物線で落ちて床で止まる"""
    r = random.Random(seed); u = t-t0
    for i in range(n):
        x, vx, vy = x0+r.uniform(-110, 110), r.uniform(-190, 260), r.uniform(-150, 700)
        w, h, rot, vr = r.uniform(16, 62), r.uniform(14, 34), r.uniform(0, 180), r.uniform(-500, 500)
        dl = r.uniform(0, .25)
        v = max(0, u-dl); y = CEIL+vy*v+1500*v*v; g = FLOOR-h/2
        if y > g:
            tl = (-vy+math.sqrt(vy*vy+4*1500*(g-CEIL)))/3000; y = g; v = tl; rot = 0; vr = 0
        if u >= dl: yield x+vx*v, y, w, h, rot+vr*v, D if i % 3 else G
def room(c, t):
    c.drawColor(WALL)
    # 遠くの家具 (灰色)
    rect(c, -300, 850, 470, 26, G2); rect(c, 20, 770, 60, 80, G1); rect(c, 96, 800, 46, 50, G1)
    rect(c, -200, 1080, 360, 34, G2); rect(c, -200, 1110, 320, 290, G2); rect(c, -40, 1160, 120, 90, G1); rect(c, -40, 1275, 120, 90, G1)
    rect(c, 905, 760, 420, 640, G2); rect(c, 935, 792, 300, 190, G1); rect(c, 935, 1012, 300, 360, G1); rect(c, 955, 850, 16, 90, G2); rect(c, 955, 1050, 16, 130, G2)
    rect(c, 262, 1190, 330, 210, G1); rect(c, 280, 1212, 140, 80, G3); rect(c, 434, 1212, 140, 80, G3); rect(c, 280, 1306, 294, 74, G3)
    # 天井と床
    bricks(c, -600, -629, 1700, CEIL, -609)
    bricks(c, -600, FLOOR, 1700, 2500, FLOOR+20)
    for i, (hx, h0) in enumerate(HOLES):
        if t < h0: continue
        r = random.Random(i+5); w = 128
        top = [(hx-w*.72, -629), (hx+w*.72, -629)]
        pts = [(hx+w*r.uniform(.8, 1.12), lerp(-629, CEIL+2, k/12)) for k in range(13)] + [(hx-w*r.uniform(.8, 1.12), lerp(CEIL+2, -629, k/12)) for k in range(13)]
        poly(c, pts, WALL)
    # タイマー
    marks = [(0, '3:00'), (T['room'], '2:00'), (T['one'], '1:00'), (T['ten'], '0:10'), (T['c3'], '0:03'), (T['c2'], '0:02'), (T['c1'], '0:01'), (T['zero'], '0:00'), (T['pour'], '3:00')]
    mt, txt = [m for m in marks if m[0] <= t][-1]
    alarm = T['zero'] <= t < T['q']+.4 and int((t-T['zero'])*5) % 2 == 0
    pops = 1-prog(t, T['wide']+.1 if mt == 0 else mt, .18) if (mt or t > T['wide']+.1) else 0
    timer(c, txt, alarm, pops)
def props_and_people(c, t):
    man = MAN.at(t); nin_on = T['boom'] <= t < T['smoke']+.1
    man = dict(man, torso=man['torso']+math.sin(t*3.2)*.8)
    if T['done'] > t > T['eat']+1.3: man['torso'] += math.sin(t*34)*1.2          # くやしい
    if T['pour'] > t > T['new']+.1: man['y'] = 0
    # ちゃぶ台
    rect(c, 382, TTOP, 276, 26, M, r=6); rect(c, 420, TTOP+20, 26, 130, M); rect(c, 594, TTOP+20, 26, 130, M)
    # 天井から落ちる粉 (前ぶれ)
    for s in (T['c3']+.2, T['c2']+.05, T['c1']+.0, T['c1']+.3):
        r = random.Random(int(s*100))
        for i in range(7):
            v = t-s-r.uniform(0, .12)
            if 0 < v < .9: circ(c, 230+r.uniform(-90, 90), CEIL+900*v*v+20*v, r.uniform(4, 10), G, a=1-prog(v, .6, .3))
    taken = T['dash']+.09 <= t < T['put']+.13
    mhold = T['flip']+.1 <= t < T['new']
    gone = T['new'] <= t < T['pour']
    pouring = t < T['lid'] or t >= T['pour']
    def man_front(c, j):
        h = j['a1h']
        if T['ten'] <= t < T['boom']+.05:
            ang = lerp(-12, -115, inout(prog(t, T['zero'], .16))); sticks(c, h, ang, D)
        if T['new'] <= t < T['pour']: cup(c, h[0]-8, h[1]+18, rot=-6, sc=1.12)
        if mhold:
            up = inout(prog(t, T['flip']+.3, .16)); cup(c, h[0]-14, h[1]+46-up*70, rot=-178*up, lid=False)
    # カップ (卓上)
    if not (taken or mhold or gone):
        empty = T['put'] <= t < T['pour']
        lid = T['lid']+.08 <= t < T['zero']+.1 or T['boom'] <= t < T['dash']+.1
        st = 1. if lid or pouring else 0
        cup(c, CUPX, TTOP, lid=lid, steam=(0.9 if (st and not empty) else 0), t=t)
    if nin_on:
        nin = NIN.at(t)
        def nin_front(c, j):
            h = j['a1h']; 
            if taken:
                eating = T['eat'] <= t < T['done']
                hd = j['head']; drink = T['eat']+1.42 <= t < T['done']
                if drink: cup(c, hd[0]+146, hd[1]+92, rot=-52, lid=False)
                else: cup(c, h[0]+18, h[1]+58, rot=-6*eating, lid=t < T['eat'])
                if eating and not drink:
                    rim = (h[0]+14, h[1]-66); m_ = (hd[0]+30, hd[1]+16); sl = math.sin(t*60)*5
                    c.save(); c.clipRect(skia.Rect.MakeLTRB(0, 0, W, rim[1]))
                    for o in (-14, -2, 10):
                        p = skia.Path(); p.moveTo(m_[0], m_[1]+o*.45); p.cubicTo(m_[0]+56+o, m_[1]-14+o*.5, rim[0]+o+sl+6, m_[1]+20, rim[0]+o, rim[1]+10); c.drawPath(p, P(G, stroke=8))
                    c.restore()
        wind = 1-prog(t, T['boom']+.07, .35) if t < T['q'] else 0
        j = figure(c, nin, INK, t, True, wind, nin_front)
        if T['eat'] <= t < T['eat']+1.42:
            hd = j['head']; sticks(c, j['a2h'], 296, INK, 92)
            for i in range(3):   # すする汁しぶき
                for s in (T['eat']+.5, T['eat']+1.1):
                    v = t-s
                    if 0 < v < .3: circ(c, hd[0]+60+i*20+v*170, hd[1]+10-v*260+900*v*v+i*14, 6, L)
        if T['done']+.1 <= t < T['put']: # ぷはー
            v = t-T['done']-.1; hd = j['head']
            for i in range(3): circ(c, hd[0]+70+i*34+v*70, hd[1]-26-i*24-v*40, 10+i*7, L, a=1-prog(v, .2, .2))
    j = figure(c, man, G, t, front=man_front)
    if pouring:
        tilt = -34 if (t < T['lid']-.1 or t >= T['pour']) else 0
        q = kettle(c, (j['a1h'][0], j['a1h'][1]-6), tilt)
        if t < T['lid']-.14 or t >= T['pour']:
            top = TTOP-128
            pts = []
            for k in range(9):
                u = k/8; pts.append((lerp(q[0], CUPX+8, u**.55)+math.sin(t*50+u*6)*1.5, lerp(q[1], top, u)))
            poly(c, pts, L, stroke=15, close=False)
            for i in range(5):
                v = (t*2.6+i*.2) % 1; s = (i-2)*26
                circ(c, CUPX+8+s*v, top-70*v+110*v*v, 6*(1-v)+1, L)
        # カップを前面に描き直して湯を中に見せる
        c.save(); c.clipRect(skia.Rect.MakeLTRB(0, TTOP-130, W, H)); cup(c, CUPX, TTOP, lid=False); c.restore()
    if T['lid'] <= t < T['lid']+.3: # ふたを閉めた印
        k = prog(t, T['lid']+.1, .18)
        if k > 0:
            for a in (-150, -120, -60, -30):
                r0, r1 = 90+60*out(k), 115+80*out(k); a = math.radians(a)
                poly(c, [(CUPX+math.cos(a)*r0, TTOP-120+math.sin(a)*r0), (CUPX+math.cos(a)*r1, TTOP-120+math.sin(a)*r1)], G, a=1-k*.6, stroke=10, close=False)
    if mhold and t > T['flip']+.45: # しずくが 1 つ
        v = t-T['flip']-.48; y = joints(man)['a1h'][1]+135+1500*v*v if v > 0 else 0
        if 0 < v and y < FLOOR-10: circ(c, joints(man)['a1h'][0]-14, y, 9, G)
    if T['new'] <= t < T['pour']: # 2 個目の輝き
        h = joints(man)['a1h']; k = back(prog(t, T['new']+.08, .16)); 
        for i in range(12):
            a = math.radians(i*30+t*40); r0, r1 = 130*k, (178 if i % 2 else 205)*k
            poly(c, [(h[0]-8+math.cos(a)*r0, h[1]-50+math.sin(a)*r0), (h[0]-8+math.cos(a)*r1, h[1]-50+math.sin(a)*r1)], L, stroke=12, close=False)
    u = t-T['boom']-.05
    if 0 < u < 1.2:
        for i, (vx, vy, vr) in enumerate(((60, -900, 900), (-150, -760, -700))):
            y = 1030+vy*u+1300*u*u
            if y < FLOOR-60: c.save(); c.translate(640+vx*u, y); c.rotate(vr*u); rect(c, -75, -5, 150, 10, D, r=5); c.restore()
    if t >= T['boom']:
        u = t-T['smoke']; fade = 1-prog(u, .25, .2)
        if fade > 0:
            for x, y, w, h, r, col in shards(t, T['boom'], 230, 4):
                c.save(); c.translate(x, y); c.rotate(r); rect(c, -w/2, -h/2, w, h, col, a=fade); c.restore()
    # 煙玉
    u = t-T['smoke']
    if 0 <= u < .95:
        r = random.Random(3); puffs = []
        for i in range(22):
            a, d, s = r.uniform(0, 6.28), r.uniform(30, 210), r.uniform(60, 125); dl = r.uniform(0, .12)
            k = out(prog(u, dl, .3)); z = 1-prog(u, .42+dl*2, .35)
            puffs.append((NX+math.cos(a)*d*k, 1160+math.sin(a)*d*1.05*k-60*u, s*k*z, i))
        for x, y, s, i in puffs: 
            if s > 1: circ(c, x, y, s+9, G)
        for x, y, s, i in puffs: 
            if s > 1: circ(c, x, y, s, [WHITE, 0xFFE3F0E7, L][i % 3])
    # おかわりの忍者たち
    for i, (hx, h0) in enumerate([(230, T['d1']), (540, T['d2']), (850, T['d3'])]):
        if t < h0: continue
        k = back(prog(t, h0, .16), 2.2); bob = math.sin((t-h0)*7+i)*7
        p = pose(0, 1 if i < 2 else -1, torso=0, head=0, rot=180, a1=(74+i*8, 150), a2=(-70, -148), l1=(4, 0), l2=(-4, 0))
        q = joints(p); dy = CEIL-75-q['hip'][1]+(k-1)*330+bob*(k > .9)
        c.save(); c.translate(hx, dy); 
        fj = figure(c, p, INK, t+i, True, 0, lambda c, j: sticks(c, j['a1h'], 180-p['face']*14, INK, 120)); c.restore()
        if i:
            for x, y, w, h, r, col in shards(t, h0, hx, 20+i, 10):
                c.save(); c.translate(x, y); c.rotate(r); rect(c, -w/2, -h/2, w, h, col, a=1-prog(t, T['back'], .2)); c.restore()
    bang(c, 800, 830, '!?', t, T['q'])
    bang(c, 850, 860, '!?', t, T['q2'], hold=.6)
def draw_room(c, t):
    x, y, z = cam(t); sy = shake(t)
    c.save(); c.translate(W/2, H/2+sy); c.scale(z, z); c.translate(-x, -y)
    room(c, t); props_and_people(c, t); c.restore()

# ---------------------------------------------------------------- 差し込み: 棚から新しいカップ麺を出してくる
# u = 0〜INS 秒。空のカップを片づけ、棚を開け、新しいカップを持って元の場所へ戻る
F = dict(idea=.0, toss=.2, walk=.42, step=.6, reach=.82, open=.96, grab=1.42, pull=1.58, turn=1.8, close=1.84, sit=2.04)
f_idea = pose(MX, -1, torso=0, head=-8, h1=(650, 1165), a2=(60, 110), **sit)
f_toss = pose(MX, -1, torso=4, head=0, a1=(112, 104), a2=(60, 100), **sit)
f_walk = pose(822, 1, torso=10, a1=(-34, -6), a2=(40, 62), l1=(36, 10), l2=(-28, -46))
f_step = pose(846, 1, torso=6, a1=(34, 60), a2=(-28, -6), l1=(14, 2), l2=(-14, -34))
f_knob = pose(858, 1, torso=4, h1=(948, 892), a2=(-14, 10), l1=(12, 2), l2=(-14, -8))
f_open = pose(846, 1, torso=-8, head=-4, h1=(925, 872), a2=(-40, -10), l1=(18, 4), l2=(-14, -8))
f_grab = pose(866, 1, torso=14, h1=(974, 918), a2=(-30, -4), l1=(24, 4), l2=(-20, -14))
f_pull = pose(842, 1, torso=-4, h1=(938, 1012), a2=(24, 96), l1=(14, 2), l2=(-14, -8))
f_turn = pose(826, -1, torso=8, a1=(44, 104), a2=(30, 92), l1=(32, 8), l2=(-26, -44))
FETCH = Track([(0, m_hold, 0, out), (F['idea']+.02, f_idea, *snap), (F['toss'], f_toss, .1, out), (F['walk'], f_walk, .15, out), (F['step'], f_step, .15, inout),
    (F['reach'], f_knob, .11, out), (F['open'], f_open, *snap), (F['grab'], f_grab, .12, out), (F['pull'], f_pull, *snap), (F['turn'], f_turn, .15, out), (F['sit'], m_hold, .2, out)])
def fetch(c, u):
    t = T['new']-.02; look, shelf = cam(t), (838, 1010, 1.15)
    k = inout(prog(u, F['walk']-.06, .26))*(1-inout(prog(u, F['turn']+.02, .3))); x, y, z = [lerp(a, b, k) for a, b in zip(look, shelf)]
    sy = sum(A*math.exp(-(u-s)*11)*math.cos((u-s)*62) for s, A in ((F['open']+.08, 7), (F['close']+.1, 7)) if u >= s)
    c.save(); c.translate(W/2, H/2+sy); c.scale(z, z); c.translate(-x, -y); room(c, t)
    # 棚のとびら (上の段)。開くと中に買い置きが並ぶ
    op = back(prog(u, F['open'], .14), 1.2)*(1-inout(prog(u, F['close'], .1)))
    if op > .01:
        w = 300*min(1, op); rect(c, 935, 792, 300, 190, G1); c.save(); c.clipRect(skia.Rect.MakeXYWH(935, 792, w, 190))
        rect(c, 935, 792, 300, 190, D)
        for i, cx in enumerate((990, 1085, 1180)):
            if i or u < F['grab']+.1: cup(c, cx, 974, sc=.7)
        c.restore(); e_ = 935+w; d = 74*clamp(op)
        poly(c, [(e_, 792), (e_+d, 768), (e_+d, 1006), (e_, 982)], G2); poly(c, [(e_+12, 812), (e_+d-12, 794), (e_+d-12, 980), (e_+12, 962)], G1)
    rect(c, 382, TTOP, 276, 26, M, r=6); rect(c, 420, TTOP+20, 26, 130, M); rect(c, 594, TTOP+20, 26, 130, M)
    man = FETCH.at(u); man = dict(man, torso=man['torso']+math.sin(t*3.2)*.8)
    def front(c, j):
        h = j['a1h']
        if u < F['toss']+.04: cup(c, h[0]-14, h[1]-24, rot=-178, lid=False)
        if u >= F['grab']+.1:
            k = prog(u, F['grab']+.1, .12); cup(c, h[0]+lerp(16, -8, k)*(1 if man['face'] > 0 else 1), h[1]+lerp(54, 18, k), rot=-6*k, sc=lerp(.7, 1.12, k))
    j = figure(c, man, G, u, front=front)
    v = (u-F['toss']-.04)/.36
    if 0 <= v < 1: cup(c, lerp(610, -60, v), 1140-420*4*v*(1-v)*.6+v*180, rot=-178-430*v, lid=False)       # 空のカップを片づける
    k = back(prog(u, F['open']+.1, .16))*(1-prog(u, F['grab'], .1))
    if k > .02:
        for i in range(7):
            a = math.radians(-142+i*20); r0, r1 = 1.0, (1.17 if i % 2 else 1.25); q = lambda m: (1088+math.cos(a)*205*(m*k+.02), 872+math.sin(a)*150*(m*k+.02))
            poly(c, [q(r0), q(r1)], L, stroke=12, close=False)
    bang(c, 800, 925, '!', u, F['idea']+.03, hold=.42)
    c.restore()

# ---------------------------------------------------------------- 外
def cloud(c, x, y, s):
    p = skia.Path()
    for q in (skia.Rect.MakeXYWH(-90, -40, 180, 44),): p.addRoundRect(q, 22, 22)
    for cx, cy, r in ((-22, -48, 46), (34, -36, 32)): 
        o = skia.Path(); o.addCircle(cx, cy, r); p = skia.Op(p, o, skia.PathOp.kUnion_PathOp)
    c.save(); c.translate(x, y); c.scale(s, s); c.drawPath(p, P(WHITE)); c.drawPath(p, P(G, stroke=8/s)); c.restore()
def bird(c, x, y, s, t):
    f = math.sin(t*19); c.save(); c.translate(x, y); c.rotate(-8); c.scale(s, s); pt = P(G)
    capsule(c, (-18, 6), (12, 0), 9, 17, pt); circ(c, 27, -12, 14, G); poly(c, [(36, -20), (55, -11), (37, -5)], G)
    poly(c, [(-16, -2), (-62, -10), (-46, 4), (-60, 18), (-14, 15)], G)
    p = skia.Path(); p.moveTo(14, -6); p.quadTo(6, -40*f-6, -34, -72*f-6); p.quadTo(-32, -28*f-4, -16, 4); p.close(); c.drawPath(p, pt); c.restore()
def roof(c, cx, y, w, h, top, col):
    p = skia.Path(); p.moveTo(cx-w/2, y); p.quadTo(cx-top/2-60, y-h*.22, cx-top/2, y-h); p.lineTo(cx+top/2, y-h); p.quadTo(cx+top/2+60, y-h*.22, cx+w/2, y); p.close(); c.drawPath(p, P(col))
def draw_out(c, t):
    pan = 1500*inout(prog(t, T['pan'], .95)); z = 1; bx = 540; by = 960
    zk = prog(t, T['zoom'], .42)
    if zk > 0: z = 1+2.6*zk**2.6; by, bx = lerp(960, 1290, zk**.6), lerp(540, 560, zk)
    c.save(); c.translate(W/2, H/2); c.scale(z, z); c.translate(-bx, -by); c.drawColor(0xFFFCFDFC)
    def layer(f): c.save(); c.translate(0, -pan*f)
    layer(.62)   # 空
    c.save(); c.translate(250, 430); circ(c, 0, 0, 138, G); c.rotate(t*24)
    for i in range(10): c.rotate(36); poly(c, [(-30, -168), (30, -168), (0, -222)], G)
    c.restore(); d = t*16
    cloud(c, 700+d, 520, 1.35); cloud(c, 430+d*1.4, 850, .95); cloud(c, 960+d*.8, 960, 1.15)
    u = t-T['out']
    for k, (y, s, dl) in enumerate(((700, 1.5, .0), (800, 1.0, .1), (610, 1.1, .18))): bird(c, -120+1150*(u-dl), y-60*(u-dl), s, t+k*.13)
    c.restore()
    layer(.45); r = random.Random(8); x = -300  # 遠い町
    while x < 1400:
        w, h = r.randint(90, 230), r.randint(130, 420); y = 1960-h
        rect(c, x, y, w+2, 1400, 0xFFF0F1F0)
        if r.random() < .5: poly(c, [(x-20, y), (x+w/2, y-70), (x+w+20, y)], 0xFFF0F1F0)
        x += w
    c.restore(); layer(.6); x = -350; r = random.Random(14)
    while x < 1400:
        w, h = r.randint(260, 380), r.randint(60, 260); y = 2110-h
        rect(c, x+30, y, w-60, 1300, G1); poly(c, [(x, y+2), (x+70, y-90), (x+w-70, y-90), (x+w, y+2)], G1); x += w+r.randint(-20, 60)
    c.restore(); layer(1)
    for px in (70, 985):                          # 電柱
        rect(c, px-11, 2020, 22, 1100, G2); rect(c, px-75, 2075, 150, 14, G2); rect(c, px-55, 2130, 110, 12, G2); rect(c, px+14, 2170, 38, 62, G2, r=8)
    for oy in (2068, 2124):
        for a, b in ((-845, 70), (70, 985), (985, 1900)):
            p = skia.Path(); p.moveTo(a, oy); p.quadTo((a+b)/2, oy+110, b, oy); c.drawPath(p, P(G2, stroke=5))
    # 棟の陰から忍者
    if t >= T['peek']:
        k = back(prog(t, T['peek'], .15)); p = pose(520, 1, torso=6, a1=(70, 150), a2=(-70, -140), l1=(4, 0), l2=(-4, 0)); j = joints(p)
        c.save(); c.translate(0, 2478-j['hip'][1]+(1-k)*330); figure(c, p, INK, t, True); c.restore()
    # 日本家屋
    rect(c, 322, 2560, 436, 240, D); roof(c, 540, 2590, 640, 190, 300, D); rect(c, 370, 2386, 340, 24, G, r=8)
    for i in (0, 1): rect(c, 420+i*128, 2630, 112, 86, WHITE)
    for i in (0, 1): rect(c, 473+i*128, 2630, 7, 86, D)
    roof(c, 540, 2860, 980, 130, 520, G); rect(c, 170, 2850, 740, 250, D)
    for i in range(4): rect(c, 420+i*72, 2885, 64, 215, 0xFFE9F2EC); 
    for i in range(4): rect(c, 449+i*72, 2885, 6, 215, D)
    for i in range(3): rect(c, 420, 2935+i*52, 282, 6, D)
    rect(c, 230, 2915, 110, 86, WHITE); rect(c, 282, 2915, 7, 86, D); rect(c, 760, 2915, 110, 86, WHITE); rect(c, 812, 2915, 7, 86, D)
    rect(c, 72, 2850, 26, 250, D)                 # 松
    for x, y, w in ((85, 2870, 190), (60, 2800, 160), (100, 2735, 120)): rect(c, x-w/2, y-52, w, 62, G if w != 160 else M, r=31)
    rect(c, -600, 3095, 2300, 900, G); 
    for i in range(-14, 40): poly(c, [(i*62, 3172), (i*62+31, 3118), (i*62+62, 3172)], D)
    rect(c, -600, 3170, 2300, 900, D); c.restore(); c.restore()

# ---------------------------------------------------------------- 1 枚を描く
def blurred(c, fn, t, sx, sy, a=1.0):
    p = skia.Paint(); 
    if a < 1: p.setAlphaf(a)
    if sx > .4 or sy > .4: p.setImageFilter(skia.ImageFilters.Blur(max(sx, .01), max(sy, .01), skia.TileMode.kClamp))
    c.saveLayer(None, p); fn(c, t); c.restore()
def paint(c, t):
    """差し込みぶんを考えて、元の時間割の絵か差し込みの絵を選ぶ"""
    if t < T['new']: base(c, t)
    elif t < T['new']+INS: fetch(c, t-T['new'])
    else: base(c, t-INS)
def base(c, t):
    if T['black'] <= t < T['out']: c.drawColor(0xFF000000); return
    if T['out'] <= t < T['room']+.02:
        s = 46*prog(t, T['zoom']+.05, .32)**1.6
        blurred(c, draw_out, t, s, s)
        k = prog(t, T['zoom']+.27, .1)
        if k > 0: blurred(c, draw_room, T['room'], 50, 50, k)
        f = 1-prog(t, T['out'], .22)
        if f > 0: rect(c, 0, 0, W, H, 0xFF000000, a=f)
        return
    s = 46*(1-out(prog(t, T['room'], .4))) if T['room'] <= t < 7 else 0
    if t >= T['back']: s = 26*math.sin(math.pi*prog(t, T['back'], .3))
    v = smear(t); (blurred(c, draw_room, t, s, max(s, v)) if s > .4 or v > .6 else draw_room(c, t))
HOT = [(1.28, 1.95), (3.1, 4.5), (8.0, 8.2), (8.55, 8.75), (9.1, 9.3), (9.65, 10.8), (11.35, 12.3), (12.6, 12.9), (14.5, 15.8), (16.1, 17.4), (18.4, 18.7), (20.2, 21.6), (22.2, 22.6)]
def frame(i):
    t0 = i/FPS+1e-6; q = t0 if t0 < T['new'] else t0-INS
    n = 10 if T['new'] <= t0 < T['new']+INS else 36 if T['boom']-.02 <= q < T['boom']+.2 else 12 if any(a <= q < b for a, b in HOT) else 3
    acc = np.zeros((H, W, 4), np.float32); sf = skia.Surface(W, H)
    for k in range(n):
        with sf as c: c.clear(WALL); paint(c, t0+k/n*.92/FPS)
        acc += sf.toarray(colorType=skia.kRGBA_8888_ColorType)
    return (acc/n+.5).astype(np.uint8)
def fb(i): return frame(i)[:, :, :3].tobytes()
if __name__ == '__main__':
    a = sys.argv[1:]
    from PIL import Image
    if a[0] == '--still': Image.fromarray(frame(round(float(a[1])*FPS))[:, :, :3]).save(a[2]); sys.exit()
    if a[0] == '--sheet':
        ts = [float(x) for x in a[2:]] or [i*.5 for i in range(46)]
        with Pool(4) as p: ims = p.map(frame, [min(round(x*FPS), int(TOTAL*FPS)-1) for x in ts])
        cols = 8; sh = Image.new('RGB', (cols*270, -(-len(ts)//cols)*480))
        for n, im in enumerate(ims): sh.paste(Image.fromarray(im[:, :, :3]).resize((264, 470)), (n % cols*270, n//cols*480))
        sh.save(a[1]); sys.exit()
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
        '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-c:v', 'libx264', '-preset', 'slow', '-crf', '15', '-pix_fmt', 'yuv420p',
        '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', a[0]], stdin=subprocess.PIPE)
    with Pool(4) as p:
        for b in p.imap(fb, range(round(TOTAL*FPS)), chunksize=4): ff.stdin.write(b)
    ff.stdin.close(); sys.exit(ff.wait())
