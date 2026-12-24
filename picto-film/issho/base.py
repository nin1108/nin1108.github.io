"""「人の一生」の共通部品: 人物・小道具・背景"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'picto-shorts', 'lib'))
from picto import *
W, H, FPS = 1920, 1080, 30
FL = 880                                     # 人が立つ高さ
GT = FL-28                                   # 床や地面の奥の端 (壁との境目)。足元はこれより手前に来る
# 人物の色。主人公はずっと同じ色なので、何歳でも見分けられる
HERO, DAD, MOM, WIFE, GIRL, KID = 0xFFE5583A, 0xFF2E4A78, 0xFF3A8C7C, 0xFFE3A21A, 0xFFD6588C, 0xFF5FA052
SHADE = (0xFF8E9AA6, 0xFFA3ADB7, 0xFF7C8894, 0xFF95A1AC)
INK, WHITE, PAPER = 0xFF23262B, 0xFFFFFFFF, 0xFFFBF7F0
UMB = 0xFF2F9FC9                             # 物語をつなぐ傘
PINK, PINK2 = 0xFFF6B9C9, 0xFFEF9DB4
FONT = {}
def font(size, bold=True):
    k = (size, bold)
    if k not in FONT:
        d = os.environ.get('ISSHO_FONTS', os.path.join(HERE, 'fonts'))
        FONT[k] = skia.Font(skia.Typeface.MakeFromFile(os.path.join(d, 'ZenMaru7.ttf' if bold else 'ZenMaru5.ttf')), size)
    return FONT[k]
def text(c, s, x, y, size, col, a=1., bold=True, align=.5, gap=0):
    f = font(size, bold); ws = [f.measureText(ch) for ch in s]; w = sum(ws)+gap*(len(s)-1); x -= w*align
    for ch, q in zip(s, ws): c.drawString(ch, x, y, f, P(col, a)); x += q+gap
def mixc(a, b, k):
    k = clamp(k); return 0xFF000000 | sum(int(lerp((a >> s) & 255, (b >> s) & 255, k)) << s for s in (16, 8, 0))
def grad(c, y0, y1, a, b, x0=-600, x1=2520):
    p = skia.Paint(Shader=skia.GradientShader.MakeLinear([skia.Point(0, y0), skia.Point(0, y1)], [a, b])); c.drawRect(skia.Rect.MakeLTRB(x0, y0, x1, y1), p)
def glow(c, x, y, r, col, a=1.):
    p = skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial(skia.Point(x, y), max(1, r), [(col & 0xFFFFFF) | (int(255*clamp(a)) << 24), col & 0xFFFFFF])); c.drawCircle(x, y, r, p)
class at:
    """with at(c, x, y, 拡大, 回転): その場所を原点にして描く"""
    def __init__(s, c, x=0, y=0, k=1., rot=0, kx=None): s.a = (c, x, y, k, rot, kx)
    def __enter__(s): c, x, y, k, rot, kx = s.a; c.save(); c.translate(x, y); c.rotate(rot); c.scale(k if kx is None else kx, k); return c
    def __exit__(s, *a): s.a[0].restore()
class cam:
    def __init__(s, c, x, y, z, dy=0): s.a = (c, x, y, z, dy)
    def __enter__(s): c, x, y, z, dy = s.a; c.save(); c.translate(W/2, H/2+dy); c.scale(z, z); c.translate(-x, -y)
    def __exit__(s, *a): s.a[0].restore()
class fade:
    def __init__(s, c, a, blur=0): s.c, s.a, s.b = c, a, blur
    def __enter__(s):
        p = skia.Paint(); p.setAlphaf(clamp(s.a))
        if s.b > .4: p.setImageFilter(skia.ImageFilters.Blur(s.b, s.b, skia.TileMode.kClamp))
        s.c.saveLayer(None, p)
    def __exit__(s, *a): s.c.restore()

# ---------------------------------------------------------------- 人物
AGE_S = [(0, .24), (1, .27), (2, .32), (3, .35), (5, .45), (6, .48), (8, .50), (10, .55), (13, .62), (15, .67), (18, .72), (60, .72), (80, .68), (90, .66)]
AGE_H = [(0, 1.9), (1, 1.75), (3, 1.5), (6, 1.32), (10, 1.18), (13, 1.1), (18, 1.), (90, 1.)]
def interp(tb, a): return float(np.interp(a, [q[0] for q in tb], [q[1] for q in tb]))
def ps(face=1, **k): return pose(0, face, **dict(dict(a1=(9, 14), a2=(-9, -3), l1=(5, 1), l2=(-6, -4)), **k))
def wk(ph, face=1, amp=1., **k):
    """歩き。ph は 1 で 2 歩"""
    f = ph*2*math.pi; s, q = math.sin(f), math.cos(f)
    return ps(face, **dict(dict(torso=4, a1=(-28*s*amp, -28*s*amp+20), a2=(28*s*amp, 28*s*amp+20), l1=(26*s*amp, 26*s*amp-7-32*max(0, q)*amp), l2=(-26*s*amp, -26*s*amp-7-32*max(0, -q)*amp)), **k))
def rn(ph, face=1, **k):
    f = ph*2*math.pi; s, q = math.sin(f), math.cos(f)
    return ps(face, **dict(dict(torso=18, head=-8, a1=(-60*s, -60*s+80), a2=(60*s, 60*s+80), l1=(18+50*s, 18+50*s-24-72*max(0, q)), l2=(18-50*s, 18-50*s-24-72*max(0, -q)), y=24*abs(q)), **k))
SITC = dict(l1=(88, 2), l2=(80, -6))           # いすに座る
SITF = dict(l1=(96, -80), l2=(90, -84))         # 正座
KNEEL = dict(l1=(88, 2), l2=(4, -86))           # 片ひざ立ち
CRAWL = dict(torso=78, head=-44, l1=(6, -86), l2=(-6, -88))
sn = (.14, back)
class Play:
    """(時刻, ポーズ or 関数, かける時間, 動き方) の並び"""
    def __init__(s, *k): s.k = k
    def at(s, t):
        cur = None
        for kt, p, *r in s.k:
            if cur is not None and t < kt: break
            q = p(t) if callable(p) else p; d, e_ = r if len(r) == 2 else (0, out)
            cur = mix(cur, q, e_(prog(t, kt, d))) if d and cur else q
        return cur
class Who:
    def __init__(s, col, kind='m', age=30, old=0, scale=1., acc=()): s.col, s.kind, s.age, s.old, s.k, s.acc = col, kind, age, old, scale, acc
    def __call__(s, **k): q = Who(s.col, s.kind, s.age, s.old, s.k, s.acc); q.__dict__.update({('k' if n == 'scale' else n): v for n, v in k.items()}); return q
    @property
    def s(s): return interp(AGE_S, s.age)*s.k
def shadow(c, x0, x1, y, k=1.): c.drawOval(skia.Rect.MakeLTRB(x0, y-9*k-2, x1, y+9*k+3), P(0xFF1A1410, .17*k))
def fig(c, who, x, y, p, front=None, behind=None, a=1., g=None):
    """人物を足元 (x, y) に描き、関節の画面座標を返す。g は影を落とす地面の高さ (跳んでいるとき)、False なら影なし"""
    s, hf, col, f = who.s, interp(AGE_H, who.age), who.col, p['face']
    if who.old: p = dict(p, torso=p['torso']+16*who.old, head=p['head']-10*who.old)
    if who.old > .4: col = mixc(col, 0xFFB9B4AC, .22*who.old)
    j = joints(p); sh, hip = j['sh'], j['hip']; ux, uy = (j['head'][0]-sh[0])/(1.13*S), (j['head'][1]-sh[1])/(1.13*S); hr = .5*hf*S
    hd = (sh[0]+ux*(.63*S+hr), sh[1]+uy*(.63*S+hr)); j['head'] = hd; W_ = {k: (x+v[0]*s, y+v[1]*s) for k, v in j.items()}; W_['r'] = hr*s
    if g is not False:
        gy = y if g is None else g; up_ = max(0, gy-y)+p.get('y', 0)*s; lows = [W_[n][0] for n in ('l1h', 'l2h', 'l1e', 'l2e', 'a1h', 'a2h', 'hip', 'sh') if W_[n][1] > y-p.get('y', 0)*s-.75*S*s] or [W_['hip'][0]]
        m, w = (min(lows)+max(lows))/2, (max(lows)-min(lows))/2+.55*S*s; k = clamp(1-up_/320, .25, 1); shadow(c, m-w*k, m+w*k, gy, k*clamp(s/.5, .6, 1))
    c.save(); c.translate(x, y); c.scale(s, s); pt = P(col); rot = f*(p['torso']+p['head']-p['rot'])
    if behind: behind(c, W_, x, y, s)
    def limb(n):
        o = sh if n[0] == 'a' else hip; r = (.36, .30, .24) if n[0] == 'l' else (.27, .23, .2)
        capsule(c, o, j[n+'e'], r[0]*S, r[1]*S, pt); capsule(c, j[n+'e'], j[n+'h'], r[1]*S, r[2]*S, pt)
    limb('a2')
    if 'bag' in who.acc:                      # ランドセル
        m = lerp(hip[0], sh[0], .62), lerp(hip[1], sh[1], .62); an = math.degrees(math.atan2(sh[1]-hip[1], sh[0]-hip[0]))+90
        with at(c, *m, 1, an, f): rect(c, -112, -72, 84, 128, INK, r=22); rect(c, -112, -72, 84, 62, 0xFF7A2B22, r=20); rect(c, -84, -14, 24, 22, WHITE, r=5)
    limb('l2'); limb('l1')
    if who.kind in 'fwd':                     # スカート
        dx = (j['l1e'][0]+j['l2e'][0])/2-hip[0]; dy = (j['l1e'][1]+j['l2e'][1])/2-hip[1]; L_ = math.hypot(dx, dy) or 1; dx, dy = dx/L_, dy/L_; nx, ny = -dy, dx
        up = lerp(hip[0], sh[0], .3), lerp(hip[1], sh[1], .3); e_ = hip[0]+dx*1.35*S, hip[1]+dy*1.35*S; path = skia.Path(); path.moveTo(up[0]+nx*.4*S, up[1]+ny*.4*S); path.lineTo(e_[0]+nx*.88*S, e_[1]+ny*.88*S); path.lineTo(e_[0]-nx*.88*S, e_[1]-ny*.88*S); path.lineTo(up[0]-nx*.4*S, up[1]-ny*.4*S); path.close(); c.drawPath(path, pt)
    capsule(c, sh, hip, .5*S, .4*S, pt)
    if 'tie' in who.acc: b = lerp(sh[0], hip[0], .5)+f*.30*S, lerp(sh[1], hip[1], .5); poly(c, [(sh[0]+f*.30*S, sh[1]-6), (b[0]+10, b[1]), (b[0]-f*4, b[1]+20), (b[0]-10, b[1])], WHITE)
    with at(c, *hd, 1, rot, f):
        if who.kind in 'fF': circ(c, -.62*hr, -.72*hr, .42*hr, col)
        if who.kind in 'wW':
            q = skia.Path(); q.moveTo(-.2*hr, -hr); q.cubicTo(-1.5*hr, -1.0*hr, -1.45*hr, .3*hr, -1.2*hr, 1.55*hr); q.quadTo(-.7*hr, 1.2*hr, -.35*hr, .5*hr); q.close(); c.drawPath(q, pt)
        if who.kind == 'd':
            for sx, r_ in ((-1.12, -34), (.55, 24)):
                with at(c, sx*hr, -.35*hr, 1, r_): c.drawOval(skia.Rect.MakeLTRB(-.28*hr, -.2*hr, .28*hr, 1.0*hr), pt)
        circ(c, 0, 0, hr, col)
        if who.old > .4:
            c.drawArc(skia.Rect.MakeLTRB(-hr*.93, -hr*.93, hr*.93, hr*.93), 150, 130, False, P(0xFFF1EEE8, stroke=hr*.34))
            if who.kind in 'fwFW': circ(c, -.8*hr, -.72*hr, .36*hr, 0xFFF1EEE8)
        if 'cap' in who.acc: c.drawArc(skia.Rect.MakeLTRB(-hr*1.02, -hr*1.12, hr*1.02, hr*.7), 180, 180, True, P(INK)); rect(c, -hr*.1, -hr*.3, hr*1.5, hr*.2, INK, r=8)
        if 'yellow' in who.acc: c.drawArc(skia.Rect.MakeLTRB(-hr*1.03, -hr*1.15, hr*1.03, hr*.6), 180, 180, True, P(0xFFF7C93B)); rect(c, -hr*1.25, -hr*.36, hr*2.5, hr*.2, 0xFFF7C93B, r=9)
    if front: front(c, W_, x, y, s)
    limb('a1'); c.restore(); return W_
def lh(who, x, y, wx, wy): return (wx-x)/who.s, (wy-y)/who.s     # 画面の点を人物の座標に
def bundle(c, x, y, s=1., rot=0, wob=0):
    """おくるみの赤ちゃん"""
    with at(c, x, y, s, rot+wob): c.drawOval(skia.Rect.MakeLTRB(-62, -34, 46, 40), P(WHITE)); c.drawOval(skia.Rect.MakeLTRB(-62, -34, 46, 40), P(0xFFD9D2C6, stroke=5)); circ(c, 40, -14, 29, HERO); c.drawArc(skia.Rect.MakeLTRB(4, -52, 76, 26), 100, 190, False, P(WHITE, stroke=14))

# ---------------------------------------------------------------- 小道具
def petals(c, t, n=40, seed=1, a=1., col=PINK, x0=-100, x1=2020, y0=-60, y1=1140, sp=95, wind=70, size=1.):
    r = random.Random(seed); h = y1-y0; w = x1-x0
    for i in range(n):
        v, s, ph = r.uniform(.6, 1.4), r.uniform(7, 14)*size, r.uniform(0, 6.3); y = y0+(r.uniform(0, h)+t*sp*v) % h; x = x0+(r.uniform(0, w)+t*wind*v+math.sin(t*1.4+ph)*46) % w
        with at(c, x, y, 1, t*80*v+ph*60, math.cos(t*2.2*v+ph)): q = skia.Path(); q.moveTo(0, -s); q.cubicTo(s*1.1, -s*.5, s*.8, s*.8, 0, s); q.cubicTo(-s*.8, s*.8, -s*1.1, -s*.5, 0, -s); c.drawPath(q, P(col if i % 3 else mixc(col, WHITE, .45), a))
def rain(c, t, a=.6, n=130, seed=2, slant=-90):
    r = random.Random(seed)
    for i in range(n): v = r.uniform(.8, 1.3); y = (r.uniform(0, 1300)+t*1700*v) % 1300-110; x = r.uniform(-60, 2100)+slant*(y/1080); poly(c, [(x, y), (x+slant*.05*v, y+52*v)], WHITE, a=a*v*.7, stroke=3.4, close=False)
    for i in range(26): u = (t*2.4+r.random()) % 1; x = r.uniform(0, 1920); y = FL+r.uniform(8, 180); c.drawOval(skia.Rect.MakeLTRB(x-26*u, y-6*u, x+26*u, y+6*u), P(WHITE, a*(1-u), 3))
def snow(c, t, a=1., n=110): 
    r = random.Random(4)
    for i in range(n): v = r.uniform(.5, 1.3); y = (r.uniform(0, 1200)+t*95*v) % 1200-60; x = r.uniform(0, 1920)+math.sin(t*1.1+i)*30; circ(c, x, y, 4+5*v, WHITE, a=a)
def tree(c, x, y, g, season='spring', t=0, col=None):
    """桜の木。g は育ち具合 (0 = 苗木、1 = 大木)"""
    if g < .1:
        k = g/.1; h = 70+60*k; sw = math.sin(t*2)*3; q = skia.Path(); q.moveTo(x, y); q.quadTo(x+sw, y-h*.6, x+sw*2, y-h); c.drawPath(q, P(0xFF7A5A40, stroke=9))
        for dy, s in ((.55, -1), (.75, 1), (1., -1), (1., 1)):
            with at(c, x+sw*2*dy, y-h*dy, 1, s*48+sw): c.drawOval(skia.Rect.MakeLTRB(-9 if s > 0 else -33, -34, 33 if s > 0 else 9, 0), P(0xFF7DB86A))
        return
    h = 620*g; w = 34+64*g; bark = 0xFF6E5040; sw = math.sin(t*1.1)*4*g
    q = skia.Path(); q.moveTo(x-w*.62, y); q.quadTo(x-w*.28, y-h*.25, x-w*.3, y-h*.5); q.lineTo(x+w*.3, y-h*.5); q.quadTo(x+w*.3, y-h*.2, x+w*.66, y); q.close(); c.drawPath(q, P(bark))
    for dx, dy, r_ in ((-.40, .74, .22), (.42, .78, .2), (-.16, .95, .17), (.2, .98, .15), (-.52, .56, .13), (.56, .58, .13)): capsule(c, (x, y-h*.44), (x+h*dx+sw, y-h*dy), w*r_*1.2, w*.07, P(bark))
    if season == 'winter':
        for dx, dy in ((-.62, .86), (-.3, 1.02), (.62, .9), (.05, 1.08), (.34, 1.05)): capsule(c, (x+h*dx*.6+sw, y-h*dy*.8), (x+h*dx+sw, y-h*dy), w*.09, w*.04, P(bark))
        for dx, dy in ((-.40, .745), (.42, .785), (-.16, .955)): c.drawOval(skia.Rect.MakeLTRB(x+h*dx-w*.6+sw, y-h*dy-w*.22, x+h*dx+w*.6+sw, y-h*dy+w*.1), P(WHITE))
        return
    pal = dict(spring=(PINK2, PINK, 0xFFFBD6E0), summer=(0xFF4E9A57, 0xFF66B06A, 0xFF85C585), autumn=(0xFFCF6A2E, 0xFFE58D3C, 0xFFF0AE57))[season] if col is None else col
    for lay, col_ in enumerate(pal):
        for i, (dx, dy, r_) in enumerate(((-.50, .62, .26), (.50, .64, .26), (-.30, .86, .29), (.32, .88, .28), (0, .74, .33), (0, 1.05, .27), (-.60, .80, .17), (.62, .82, .17))): circ(c, x+h*(dx-.05*lay)+sw*(1+i % 3*.4), y-h*(dy+.045*lay), h*r_*(1-.2*lay), col_)
def umbrella(c, x, y, rot=0, s=1., op=1.):
    """x,y は持ち手"""
    with at(c, x, y, s, rot):
        poly(c, [(0, 30), (0, -230)], INK, stroke=8, close=False); c.drawArc(skia.Rect.MakeLTRB(-26, 14, 0, 46), 0, 180, False, P(INK, stroke=8))
        if op > .5:
            w = 200; q = skia.Path(); q.moveTo(-w, -140); q.cubicTo(-w*.8, -300, w*.8, -300, w, -140)
            for i in range(4): x0 = w-i*w/2; q.quadTo(x0-w/4, -172, x0-w/2, -140)
            q.close(); c.drawPath(q, P(UMB)); c.save(); c.clipPath(q, doAntiAlias=True)
            for i in (-1, 1): q2 = skia.Path(); q2.moveTo(0, -272); q2.quadTo(i*70, -230, i*w/2, -140); c.drawPath(q2, P(0xFF23799A, stroke=6))
            star(c, 0, -205, 22, WHITE); c.restore(); poly(c, [(0, -255), (0, -278)], INK, stroke=8, close=False)
        else: poly(c, [(-15, -30), (15, -30), (6, -225), (-6, -225)], UMB)
def star(c, x, y, r, col, rot=0, a=1.): poly(c, [(x+math.sin(math.radians(rot+36*i))*(r if i % 2 == 0 else r*.45), y-math.cos(math.radians(rot+36*i))*(r if i % 2 == 0 else r*.45)) for i in range(10)], col, a=a)
def spark4(c, x, y, r, col, a=1.): poly(c, [(x, y-r), (x+r*.24, y-r*.24), (x+r, y), (x+r*.24, y+r*.24), (x, y+r), (x-r*.24, y+r*.24), (x-r, y), (x-r*.24, y-r*.24)], col, a=a)
def heart(c, x, y, s, col=HERO, a=1., rot=0):
    with at(c, x, y, s, rot): q = skia.Path(); q.moveTo(0, 26); q.cubicTo(-52, -8, -34, -44, 0, -18); q.cubicTo(34, -44, 52, -8, 0, 26); q.close(); c.drawPath(q, P(col, a))
def tear(c, x, y, s=1., a=1.):
    with at(c, x, y, s): q = skia.Path(); q.moveTo(0, -20); q.quadTo(17, 6, 0, 14); q.quadTo(-17, 6, 0, -20); c.drawPath(q, P(0xFF8FC7E8, a))
def lines(c, x, y, n, r0, r1, col, k=1., a0=0, a1=360, w=8, a=1.):
    for i in range(n): q = math.radians(a0+(a1-a0)*i/(n-1 if a1-a0 < 360 else n)); poly(c, [(x+math.cos(q)*r0*k, y+math.sin(q)*r0*k), (x+math.cos(q)*r1*k, y+math.sin(q)*r1*k)], col, a=a, stroke=w, close=False)
def mark(c, s, x, y, t, t0, col=INK, hold=.8, size=86):
    if not t0 <= t < t0+hold: return
    k = back(prog(t, t0, .14), 3); a = 1-prog(t, t0+hold-.18, .18)
    with at(c, x, y-(1-a)*14, k, 6): text(c, s, 0, 0, size, col, a)
def onigiri(c, x, y, s=1., rot=0, bite=0):
    with at(c, x, y, s, rot):
        q = skia.Path(); q.moveTo(0, -36); q.cubicTo(16, -36, 44, 18, 38, 30); q.quadTo(34, 38, 0, 38); q.quadTo(-34, 38, -38, 30); q.cubicTo(-44, 18, -16, -36, 0, -36); c.drawPath(q, P(WHITE)); c.drawPath(q, P(0xFFD8D2C8, stroke=4)); rect(c, -17, 8, 34, 30, INK, r=4)
        if bite:
            for i in range(bite): circ(c, 22-i*22, -24+i*2, 17, 0xFFF1EADF if bite < 0 else mixc(PAPER, 0xFFC9D3E4, .5))
def parcel(c, x, y, s=1., rot=0):
    with at(c, x, y, s, rot): rect(c, -40, -26, 80, 54, 0xFF4C8C5C, r=16); poly(c, [(-8, -24), (-34, -50), (-26, -20)], 0xFF3C7349); poly(c, [(8, -24), (34, -50), (26, -20)], 0xFF3C7349); circ(c, 0, -24, 11, 0xFF3C7349); [circ(c, -22+i*22, 6, 4, WHITE) for i in range(3)]
def cloud_(c, x, y, s, col=WHITE, a=1.):
    with at(c, x, y, s):
        for dx, dy, r in ((-56, 0, 34), (-16, -24, 46), (36, -12, 38), (72, 6, 28)): circ(c, dx, dy, r, col, a)
        rect(c, -88, -4, 188, 38, col, r=19, a=a)
def window(c, x, y, w, h, sky, a=1.): rect(c, x-12, y-12, w+24, h+24, 0xFFD9CDBB, r=8); rect(c, x, y, w, h, sky)
def frame_(c, x, y, w, h): rect(c, x+w/2-5, y, 10, h, 0xFFD9CDBB); rect(c, x, y+h/2-5, w, 10, 0xFFD9CDBB); rect(c, x-24, y+h+8, w+48, 18, 0xFFC9BAA4, r=6)
def clock(c, x, y, r, hh):
    circ(c, x, y, r, WHITE); circ(c, x, y, r, INK, stroke=r*.12); [circ(c, x+math.sin(math.radians(i*30))*r*.76, y-math.cos(math.radians(i*30))*r*.76, r*.045, INK) for i in range(12)]
    for an, l, w in ((hh*30, .46, .12), (hh*360, .7, .08)): a = math.radians(an); poly(c, [(x, y), (x+math.sin(a)*l*r, y-math.cos(a)*l*r)], INK, stroke=r*w, close=False)
def door(c, x, y, w, h, op=0, col=0xFFB98A5E, inside=0xFFFFF2CF):
    """x,y は床の中央。op で手前に開く"""
    rect(c, x-w/2-14, y-h-14, w+28, h+14, mixc(col, INK, .25), r=6); rect(c, x-w/2, y-h, w, h, inside)
    k = 1-.78*op; rect(c, x-w/2, y-h, w*k, h, col, r=3); rect(c, x-w/2+w*k*.16, y-h*.9, w*k*.68, h*.36, mixc(col, WHITE, .16), r=5); rect(c, x-w/2+w*k*.16, y-h*.46, w*k*.68, h*.38, mixc(col, WHITE, .16), r=5); circ(c, x-w/2+w*k*.88, y-h*.47, 10, 0xFFF3D27A)
def bed(c, x, y, w=420, col=0xFFCBD8E4):
    shadow(c, x-w/2-20, x+w/2+20, y-2)
    rect(c, x-w/2-14, y-190, 24, 190, 0xFF9AA7B4, r=6); rect(c, x+w/2-10, y-140, 24, 140, 0xFF9AA7B4, r=6); rect(c, x-w/2, y-104, w, 44, WHITE, r=14); rect(c, x-w/2, y-70, w, 30, 0xFFB4C0CC, r=6)
def grip(c, t, cA, cB, bg, k=1., small=1., old=0, let=0., big2=False):
    """指をにぎる手のアップ。cA: 差し出す指、cB: にぎる手。small: にぎる手の大きさ"""
    c.drawColor(bg); glow(c, 960, 520, 900, WHITE, .75); sk = P(cA); b = math.sin(t*2)*3
    with at(c, 960, 560+b, 1.18, -4):
        x = -70+60*let*0
        capsule(c, (-1000, 60), (-430, 30), 210, 170, sk); capsule(c, (-430, -40), (x+90, -34), 78, 58, sk)              # 人さし指
        for i, (dy, l) in enumerate(((62, -250), (140, -290), (206, -340))): capsule(c, (-520, dy), (l, dy+6), 74, 62, sk); poly(c, [(l-130, dy-36), (l-40, dy-34)], mixc(cA, INK, .18), stroke=7, close=False)
        capsule(c, (-560, -120), (-330, -196), 84, 58, sk)
        rect(c, x+72, -66, 62, 44, mixc(cA, WHITE, .45), r=20)
        if old:
            for i in range(3): poly(c, [(-250+i*20, -86), (-262+i*20, 6)], mixc(cA, INK, .16), stroke=5, close=False)
        g = back(prog(k, 0, 1.), 1.2) if k < 1 else 1; g = g*(1-let); s = small; pb = P(cB); hx, hy = lerp(-20, 40, 1-min(1, s))+(1-g)*330, -30+let*190
        capsule(c, (1100, 120), (hx+150*s, hy+16), 150*s, 118*s, pb); circ(c, hx+80*s, hy+6, 122*s, cB)
        dk = mixc(cB, INK, .16)
        for i in range(4):
            fx = hx-30*s-i*0+[0, 8, 14, 26][i]*s; fy = hy+(-78+i*50)*s; ex = lerp(fx-60*s, fx-118*s, g); ey = lerp(fy-70*s*(i < 2)+30*s*(i > 1), fy, g)
            capsule(c, (fx+70*s, fy), (ex, ey), 34*s, 28*s, P(dk)); capsule(c, (fx+74*s, fy), (ex+4*s, ey), 29*s, 23*s, pb)
        capsule(c, (hx+60*s, hy+96*s), (lerp(hx-40*s, hx-108*s, g), hy+128*s), 36*s, 28*s, pb)
        if cB == cA: pass
def lifeline(c, age, a=1., col=INK, y=1034):
    """画面下の年齢の線"""
    if a <= 0: return
    x0, x1 = 210, 1710; x = lerp(x0, x1, clamp(age/90)); rect(c, x0, y-2, x1-x0, 4, col, r=2, a=.22*a); rect(c, x0, y-3, x-x0, 6, HERO, r=3, a=.95*a); circ(c, x, y, 13, WHITE, a); circ(c, x, y, 13, HERO, a, 7)
    s = f'{int(age)}'; 
    if col == INK: f = font(62); w = f.measureText(s); c.drawString(s, x-14-w/2, y-30, f, P(WHITE, .6*a, 12)); c.drawString('歳', x-14+w/2+5, y-31, font(30), P(WHITE, .6*a, 9))
    w = font(62).measureText(s); text(c, s, x-14, y-30, 62, col, a*.95); text(c, '歳', x-14+w/2+20, y-31, 30, col, a*.85)
