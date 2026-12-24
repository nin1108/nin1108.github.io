"""Shorts 30 本の共通部品 (1080x1920 / 60fps)"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..', 'five')]
from common import *
import common
from rusuban import dog
import snd
from snd import Mix, mosq, sweep, ding, quack
NAVY, WOOD, WOOD2, GOLD, CREAM = 0xFF2A3159, 0xFF9A6E48, 0xFF7A5638, 0xFFFFD75A, 0xFFFBEFD9
SIT_ = dict(l1=(86, 4), l2=(78, -4))
def main(paint, sound, dur):
    if sys.argv[1] == '--wav': m = Mix(dur); sound(m); m.save(sys.argv[2])
    else: run(paint, dur, sys.argv[1:])
# ---------------------------------------------------------------- 時間とカメラ
def A_(t, *k): return Play(*k).at(t)
def on(t, a, b): return a <= t < b
def pulse(t, a, b, i=.16, o=.14): return max(0, back(prog(t, a, i)))*(1-prog(t, b-o, o)) if a <= t < b else 0
def hop(t, a, d, h): k = prog(t, a, d); return h*4*k*(1-k) if a <= t < a+d else 0
def shake(t, *h): return sum(m*math.exp(-(t-a)*8)*math.cos((t-a)*60) for a, m in h if a <= t < a+1.5)
def camk(t, *keys):
    """(時刻, (x, y, 倍率), かける時間) の並び"""
    cur = keys[0][1]
    for a, v, *d in keys[1:]:
        if t < a: break
        cur = tuple(lerp(p, q, inout(prog(t, a, d[0] if d else .5))) for p, q in zip(cur, v))
    return cur
class view:
    def __init__(s, c, v, dy=0): s.m = cam(c, v[0], v[1]+dy, v[2])
    def __enter__(s): return s.m.__enter__()
    def __exit__(s, *a): return s.m.__exit__(*a)
# ---------------------------------------------------------------- 効果
def puff(c, x, y, t, a, s=1., col=WHITE, d=.6):
    """足元の土ぼこり"""
    u = (t-a)/d
    if 0 <= u < 1: [circ(c, x+q*(60+(50+i*42)*out(u))*s, y-(14+i*13)*u*s, (44-i*7)*(1-u)*s, col, .95) for i in range(4) for q in (-1, 1)]
def poof(c, x, y, t, a, s=1., col=WHITE, d=.5):
    """ぼわんと出る煙"""
    u = (t-a)/d
    if 0 <= u < 1: [circ(c, x+math.cos(i*.785)*150*out(u)*s, y+math.sin(i*.785)*130*out(u)*s, 80*(1-u)**.7*s, col) for i in range(8)]; circ(c, x, y, 120*(1-u)*s, col)
def dizzy(c, x, y, t, s=1.): [star(c, x+90*s*math.cos(t*6+i*2.1), y+24*s*math.sin(t*6+i*2.1), 23*s, GOLD) for i in range(3)]
def zz(c, x, y, t, col=INK, s=1.):
    for i in range(3): v = (t*.55+i/3) % 1; text(c, 'z', x+70*v*s+14*math.sin(v*9), y-190*v*s, (44+40*v)*s, col, math.sin(math.pi*v)**.6)
def hearts(c, x, y, t, a, b, n=.3, spread=120, s=1.):
    for i in range(int((b-a)/n)):
        v = (t-a-i*n)/1.2
        if 0 < v < 1: heart(c, x+((i*37 % 100)/50-1)*spread, y-230*v, s*(1+.4*(i % 2)), HERO if i % 2 else PINK2, math.sin(math.pi*v), 12*math.sin(i*3+v*4))
CONF = (0xFFFFD75A, 0xFFE8493A, 0xFF5FA8D3, 0xFF7DB86A, 0xFFEF9DB4)
def confetti(c, t, a, n=90, seed=3, y0=-100, sp=520, x0=-100, x1=1180, d=9.):
    if t < a: return
    r = random.Random(seed)
    for i in range(n):
        v, x, ph = r.uniform(.6, 1.3), r.uniform(x0, x1), r.uniform(0, 6.3); u = t-a-r.uniform(0, 1.6)
        if 0 < u < d:
            y = y0+sp*v*u
            if y < 2000:
                with at(c, x+60*math.sin(u*2.4+ph), y, 1, u*200*v+ph*50, math.cos(u*7*v+ph)): rect(c, -11, -17, 22, 34, CONF[i % 5], r=4)
def popper(c, x, y, t, a, dr=1, seed=1, n=26):
    """クラッカーの紙ふぶき"""
    u = t-a
    if not 0 <= u < 1.8: return
    r = random.Random(seed)
    for i in range(n):
        an, v = math.radians(r.uniform(35, 80)), r.uniform(700, 1500); k = (1-math.exp(-u*2.6))/2.6
        with at(c, x+dr*math.cos(an)*v*k, y-math.sin(an)*v*k+520*u*u, 1, u*400+i*40, math.cos(u*9+i)): rect(c, -10, -16, 20, 32, CONF[i % 5], r=4, a=1-prog(u, 1.3, .5))
def impact(c, x, y, t, a, r=100, col=INK, d=.35, n=14):
    v = prog(t, a, d)
    if a <= t < a+d: lines(c, x, y, n, r*(.7+.7*v), r*(1.2+1.1*v), col, 1, 0, 360, 13*(1-v)+3, 1-v*v)
def rays(c, x, y, t, col, a=.5, n=15, sp=30, r=1900): [poly(c, [(x, y), (x+r*math.cos(q-.09), y+r*math.sin(q-.09)), (x+r*math.cos(q+.09), y+r*math.sin(q+.09))], col, a=a) for q in [math.radians(i*360/n+t*sp) for i in range(n)]]
def bub(c, x, y, k, tx, ty, w=210, h=150, col=WHITE):
    """考えごとの吹き出し。with で中身を描く (tx,ty は頭の近く)"""
    k = max(.001, k)
    if k > .02: [circ(c, lerp(tx, x, .18+.2*i), lerp(ty, y, .18+.2*i), (11+i*7)*min(1, k*1.6), col) for i in range(2)]
    c_ = at(c, x, y, k)
    class B:
        def __enter__(s): c_.__enter__(); c.drawOval(skia.Rect.MakeLTRB(-w, -h, w, h), P(col)); return c
        def __exit__(s, *a): c_.__exit__()
    return B()
def flash(c, t, a, d=.3, col=0xFFFFFF):
    if abs(t-a) < d/2: c.drawColor((int(255*(1-abs(t-a)/(d/2))) << 24) | col)
def shut(c, t, a, d=.7, x=540, y=1000, col=0xFF1B1D2B):
    """丸くすぼんで閉じ、また開く場面転換。真ん中が a"""
    u = abs(t-a)/(d/2)
    if u < 1: q = skia.Path(); q.addRect(skia.Rect.MakeLTRB(-10, -10, W+10, H+10)); q.addCircle(x, y, 1500*u**1.6); q.setFillType(skia.PathFillType.kEvenOdd); c.drawPath(q, P(col))
def dim(c, a, col=0xFF161B3A):
    if a > .003: c.drawRect(skia.Rect.MakeLTRB(-3000, -5000, 4000, 5000), P(col, a))
# ---------------------------------------------------------------- 部屋と家具 (x は中央、y は床)
def room(c, wall=CREAM, wall2=None, floor=0xFFD9B98C, skirt=None):
    grad(c, -700, GT, wall, wall2 or mixc(wall, WHITE, .35), -1500, 2600); c.drawRect(skia.Rect.MakeLTRB(-1500, -4000, 2600, -699), P(wall)); rect(c, -1500, GT-26, 4100, 28, skirt or mixc(wall, 0xFF9A7650, .3)); rect(c, -1500, GT, 4100, 1700, floor); rect(c, -1500, GT, 4100, 12, mixc(floor, INK, .18))
def outdoor(c, t, sky=(0xFF8FD0EE, 0xFFEAF7FA), grass=0xFF8CC56A, clouds=((180, 420, 1.3), (880, 300, 1.1), (560, 640, .8)), hills=True):
    c.drawRect(skia.Rect.MakeLTRB(-1500, -4000, 2600, -899), P(sky[0])); grad(c, -900, GT, sky[0], sky[1], -1500, 2600); [cloud_(c, x+20*math.sin(t*.4+i), y, s, mixc(WHITE, sky[1], .1)) for i, (x, y, s) in enumerate(clouds)]
    if hills: [c.drawOval(skia.Rect.MakeLTRB(x0, y0, x1, 2100), P(mixc(grass, WHITE, w))) for x0, y0, x1, w in ((-900, 1200, 700, .3), (300, 1240, 2100, .2))]
    rect(c, -1500, GT, 4100, 1700, grass); rect(c, -1500, GT, 4100, 12, mixc(grass, INK, .16))
def city(c, t, sky, col, lit=0, off=0, n=9, seed=3, y=GT):
    """遠くのビル。lit は窓明かり"""
    r = random.Random(seed)
    for i in range(n):
        w, h = r.uniform(130, 220), r.uniform(220, 560); x = (i*190-off) % (n*190)-300; rect(c, x, y-h, w, h+20, col)
        if lit: [rect(c, x+22+a*44, y-h+30+b*62, 18, 26, 0xFFF6D98A, a=lit) for a in range(int(w//44)-0) for b in range(int(h//62)) if r.random() < .45 and x+22+a*44+18 < x+w-8]
def wind(c, x, y, w, h, nite=0, t=0, sky=None, moon=True):
    """窓"""
    window(c, x, y, w, h, sky or mixc(0xFFBFE3F2, 0xFF1B2450, nite)); c.save(); c.clipRect(skia.Rect.MakeXYWH(x, y, w, h))
    if nite < 1 and not sky: cloud_(c, x+w*.6, y+h*.4, .8, WHITE, 1-nite)
    if nite > 0:
        [circ(c, x+(i*61+20) % w, y+(i*97+30) % h, 3.4, WHITE, nite) for i in range(14)]
        if moon: circ(c, x+w*.72, y+h*.26, min(w, h)*.12, 0xFFFFF3C4, nite)
    c.restore(); frame_(c, x, y, w, h)
def rug(c, x, y, w=300, col=0xFF7FA9B8): c.drawOval(skia.Rect.MakeLTRB(x-w, y-34, x+w, y+40), P(col)); c.drawOval(skia.Rect.MakeLTRB(x-w+26, y-24, x+w-26, y+30), P(mixc(col, WHITE, .3), stroke=8))
def tbl(c, x, y=None, w=420, h=300, col=WOOD):
    y = FL if y is None else y; shadow(c, x-w/2+10, x+w/2-10, y-2, 1.2); [rect(c, x+d*(w/2-34)-13, y-h+20, 26, h-22, mixc(col, INK, .25), r=5) for d in (-1, 1)]; rect(c, x-w/2, y-h, w, 34, col, r=12)
def stool(c, x, y=None, col=0xFF8A6A4A): y = FL if y is None else y; shadow(c, x-80, x+80, y-2); rect(c, x-72, y-178, 144, 26, col, r=10); [rect(c, x+d, y-156, 18, 156, mixc(col, INK, .25)) for d in (-58, 40)]
def sofa(c, x, y=None, w=640, col=0xFF6C8FA8):
    y = FL if y is None else y; dk = mixc(col, INK, .18); shadow(c, x-w/2-10, x+w/2+10, y, 1.4); [rect(c, x+d*(w/2-50)-14, y-34, 28, 34, WOOD2) for d in (-1, 1)]; rect(c, x-w/2+30, y-400, w-60, 300, col, r=50); [rect(c, x-w/2+50+i*(w/2-50), y-380, w/2-60, 200, mixc(col, WHITE, .08), r=36) for i in range(2)]; rect(c, x-w/2+20, y-196, w-40, 170, dk, r=26); rect(c, x-w/2+40, y-206, w-80, 66, mixc(col, WHITE, .16), r=28); [rect(c, x+d*(w/2-44)-46, y-284, 92, 256, col, r=40) for d in (-1, 1)]
def plant(c, x, y=None, s=1., t=0):
    y = FL if y is None else y; shadow(c, x-50*s, x+50*s, y-2)
    with at(c, x, y, s):
        for i, (a, l) in enumerate(((-52, 170), (-26, 220), (4, 250), (30, 210), (56, 165))):
            with at(c, 0, -100, 1, a+2*math.sin(t*1.5+i)): c.drawOval(skia.Rect.MakeLTRB(-24, -l, 24, 0), P((0xFF5FA868, 0xFF4E9A57)[i % 2]))
        poly(c, [(-56, -110), (56, -110), (42, 0), (-42, 0)], 0xFFD9835A); rect(c, -62, -122, 124, 30, 0xFFC97048, r=8)
def lampst(c, x, y=None, on_=0): y = FL if y is None else y; shadow(c, x-50, x+50, y-2); rect(c, x-6, y-520, 12, 510, 0xFF6B5A4A); c.drawOval(skia.Rect.MakeLTRB(x-54, y-18, x+54, y+6), P(0xFF6B5A4A)); poly(c, [(x-50, y-640), (x+50, y-640), (x+86, y-510), (x-86, y-510)], mixc(0xFFE9D9B8, 0xFFFFE08A, on_)); glow(c, x, y-570, 330, 0xFFFFE08A, .5*on_) if on_ else None
def pic(c, x, y, w, h, bg=WHITE, col=WOOD): rect(c, x-w/2-14, y-h/2-14, w+28, h+28, col, r=6); rect(c, x-w/2, y-h/2, w, h, bg)
def box(c, x, y, w, h, col=0xFFD0A06A, tape=True):
    """段ボール箱"""
    rect(c, x-w/2, y-h, w, h, col, r=5); rect(c, x-w/2, y-h, w, min(26, h*.12), mixc(col, INK, .12), r=5)
    if tape: rect(c, x-w*.07, y-h, w*.14, h*.34, 0xFFE9CF9E)
def tv(c, x, y, w=420, h=250, t=0, on_=1): rect(c, x-w/2, y-h, w, h, INK, r=14); rect(c, x-w/2+14, y-h+14, w-28, h-28, mixc(0xFF3A4450, (0xFF9CD3E6, 0xFFF7D68A, 0xFFE99AA8)[int(t*1.7) % 3], on_), r=6); rect(c, x-60, y, 120, 14, INK, r=5)
def phone(c, x, y, s=1., rot=0, scr=0xFFDDF3FF):
    with at(c, x, y, s, rot): rect(c, -28, -52, 56, 104, INK, r=11); rect(c, -21, -43, 42, 84, scr, r=5)
def pillow(c, x, y, w=150, col=0xFFE6ECF5): rect(c, x-w/2, y-54, w, 58, col, r=27)
def coin(c, x, y, s=1., rot=0):
    with at(c, x, y, s, rot): circ(c, 0, 0, 30, 0xFFE0A526); circ(c, 0, 0, 23, 0xFFFFD75A); rect(c, -5, -12, 10, 24, 0xFFE0A526, r=4)
def gift(c, x, y, s=1., col=0xFFE8493A, rib=0xFFFFE08A, w=120, h=104):
    with at(c, x, y, s): rect(c, -w/2, -h, w, h, col, r=8); rect(c, -w/2-8, -h-4, w+16, 28, mixc(col, WHITE, .14), r=7); rect(c, -11, -h-4, 22, h+4, rib); [c.drawOval(skia.Rect.MakeLTRB(*b), P(rib, stroke=11)) for b in ((-46, -h-40, -2, -h-6), (2, -h-40, 46, -h-6))]
def cake(c, x, y, s=1., cand=3, t=0, lit=1):
    with at(c, x, y, s):
        c.drawOval(skia.Rect.MakeLTRB(-150, -16, 150, 18), P(0xFFE9E3D8)); rect(c, -116, -110, 232, 112, 0xFFFFF6EA, r=20); rect(c, -116, -52, 232, 20, 0xFFF3B7C2); [circ(c, -88+i*44, -112, 19, 0xFFE8493A) for i in range(5)]; q = skia.Path(); q.moveTo(-116, -92)
        for i in range(cand):
            cx = (i-(cand-1)/2)*52; rect(c, cx-6, -176, 12, 54, (0xFF5FA8D3, 0xFFF0A92E, 0xFF7DB86A)[i % 3], r=4)
            if lit: glow(c, cx, -192, 46, GOLD, .7); c.drawOval(skia.Rect.MakeLTRB(cx-8, -212+3*math.sin(t*17+i), cx+8, -178), P(0xFFFFB03A))
def bird(c, x, y, face, t, s=1., fly=0, col=0xFF8E9AA6, bob=0):
    """ハト"""
    with at(c, x, y, s, 0, s*face):
        if not fly: shadow(c, -34, 34, 0, .7); [poly(c, [(d, -24), (d+4, -2), (d+14, -2)], 0xFFE58D3C, stroke=5, close=False) for d in (-8, 8)]
        q = skia.Path(); q.moveTo(-70, -34); q.quadTo(-10, -78, 34, -56); q.quadTo(36, -18, 0, -18); q.quadTo(-34, -18, -70, -34); c.drawPath(q, P(col)); hx = 36+bob*14; circ(c, hx, -76, 21, mixc(col, INK, .15)); capsule(c, (24, -50), (hx, -74), 20, 16, P(mixc(col, 0xFF4E9A78, .5))); poly(c, [(hx+17, -80), (hx+38, -72), (hx+17, -68)], 0xFFF0A92E); circ(c, hx+7, -80, 4.5, WHITE)
        if fly: w = math.sin(t*34); poly(c, [(-24, -50), (18, -50), (-14, -50-86*w)], mixc(col, INK, .18))
        else: q = skia.Path(); q.moveTo(-54, -36); q.quadTo(-10, -66, 20, -46); q.quadTo(4, -26, -54, -36); c.drawPath(q, P(mixc(col, INK, .18)))
def kitty(c, x, y, face, p, t, k=1., **o): cat(c, x, y, face, p, t, k, **o)
C_ = nk                                       # ネコのポーズ集 (C_.c_sit など)
def nap(t): return nk.c_nap(t)
def onhead(c, w, face=1):
    """頭の座標系 (上が -y、前が +x)。r は w['r']"""
    return at(c, *w['head'], 1, math.degrees(math.atan2(w['head'][0]-w['sh'][0], w['sh'][1]-w['head'][1])), face)
def bedr(c, x, y, w, col=0xFFB98A5E, pil=True):
    """ベッドの台。x は頭側の端。布団は blanket で上から描く"""
    dk = mixc(col, INK, .2); shadow(c, x-10, x+w+10, y, 1.3); rect(c, x-20, y-340, 34, 340, dk, r=12); rect(c, x+w-14, y-230, 34, 230, dk, r=12); rect(c, x, y-130, w, 56, col, r=6); rect(c, x, y-196, w, 74, 0xFFF4F1EA, r=20)
    if pil: rect(c, x+18, y-246, 170, 66, WHITE, r=32); rect(c, x+18, y-246, 170, 66, 0xFFDDE3EC, r=32, stroke=4)
def blanket(c, x, y, w, hump=1., col=0xFF6F86C9, x0=190, t=0):
    b = 3*math.sin(t*2.2); q = skia.Path(); q.moveTo(x+x0, y-112); q.lineTo(x+x0-6, y-206); q.cubicTo(x+x0+60, y-206-(74+b)*hump, x+w*.6, y-206-(80+b)*hump, x+w-16, y-204); q.lineTo(x+w-14, y-112); q.close(); c.drawPath(q, P(col)); q = skia.Path(); q.moveTo(x+x0-6, y-206); q.lineTo(x+x0, y-112); c.drawPath(q, P(mixc(col, WHITE, .45), stroke=22))
def lying(c, x, y, col, r=46, dx=104): circ(c, x+dx, y-262+20, r, col)
def eyes2(c, x, y, r, look=(0, 0), mode='open', k=1.):
    """正面の目。mode: open sleep happy wide half"""
    for d in (-1, 1):
        ex = x+d*r*.42
        if mode in ('open', 'wide'): h = r*(.36 if mode == 'open' else .5)*k; c.drawOval(skia.Rect.MakeLTRB(ex-r*.27, y-h, ex+r*.27, y+h), P(WHITE)); circ(c, ex+look[0]*r*.13, y+look[1]*r*.18, r*.13, INK)
        elif mode == 'half': rect(c, ex-r*.27, y-r*.04, r*.54, r*.3, WHITE, r=r*.1); circ(c, ex+look[0]*r*.13, y+r*.1, r*.12, INK)
        else: c.drawArc(skia.Rect.MakeLTRB(ex-r*.27, y-r*.2, ex+r*.27, y+r*.24), 10 if mode == 'sleep' else 190, 160, False, P(WHITE, stroke=r*.12))
def front(c, x, y, col, s=1., kind='m', sit=False, lean=0, head=0, a1=(8, 4), a2=(8, 4), look=(0, 0), eye='open', old=0, sh=True, sq=1., legs=(6, 6), gray=False):
    """正面を向いた人。a1 は画面右の腕、a2 は左の腕 (外側へ +)。頭などの画面座標を返す"""
    if sh: shadow(c, x-70*s, x+70*s, y, s)
    pt = P(col); hy = -300 if not sit else -188; c.save(); c.translate(x, y); c.scale(s, s*sq)
    if sit: [(capsule(c, (d*24, hy+4), (d*44, hy+28), 38, 37, pt), capsule(c, (d*44, hy+30), (d*42, -20), 29, 21, pt)) for d in (-1, 1)]
    else: [capsule(c, (d*21, hy), (d*21+d*math.sin(math.radians(legs[i]))*280, -20), 31, 21, pt) for i, d in enumerate((1, -1))]
    c.save(); c.translate(0, hy); c.rotate(lean); t_ = -205; q = skia.Path(); q.addRoundRect(skia.Rect.MakeLTRB(-56, t_-30, 56, 26), 44, 44); c.drawPath(q, pt)
    if kind in 'fw' and not sit: poly(c, [(-40, -60), (40, -60), (92, 110), (-92, 110)], col)
    hands = []
    for d, a in ((1, a1), (-1, a2)):
        sx, sy = d*48, t_+6; ex, ey = sx+d*math.sin(math.radians(a[0]))*98, sy+math.cos(math.radians(a[0]))*98; hx, hy_ = ex+d*math.sin(math.radians(a[1]))*92, ey+math.cos(math.radians(a[1]))*92; capsule(c, (sx, sy), (ex, ey), 22, 19, pt); capsule(c, (ex, ey), (hx, hy_), 19, 17, pt); hands.append((hx, hy_))
    c.translate(0, t_-20); c.rotate(head); r = 48; hc = (0, -66)
    if kind == 'f': [circ(c, 0, -118, 22, col)]
    if kind == 'w': rect(c, -56, -112, 112, 130, col, r=50)
    circ(c, *hc, r, col)
    if old: c.drawArc(skia.Rect.MakeLTRB(-46, -112, 46, -20), 180, 180, False, P(0xFFF1EEE8, stroke=17)); (circ(c, 0, -122, 20, 0xFFF1EEE8) if kind == 'f' else None)
    if eye: eyes2(c, 0, hc[1]+6, r, look, eye)
    c.restore()
    if sit: [circ(c, d*44, hy+28, 30, mixc(col, WHITE, .14)) for d in (-1, 1)]
    c.restore()
    a = math.radians(lean); hx, hy2 = math.sin(a)*(-t_+20)+math.sin(a+math.radians(head))*66, hy-math.cos(a)*(-t_+20)-math.cos(a+math.radians(head))*66
    rot = lambda p: (x+(p[0]*math.cos(a)-p[1]*math.sin(a))*s, y+(hy+p[0]*math.sin(a)+p[1]*math.cos(a))*s*sq)
    return dict(head=(x+hx*s, y+hy2*s*sq), r=48*s, a1h=rot(hands[0]), a2h=rot(hands[1]))
