"""ピクトグラム Shorts の共通部品: 図形・人形・芝居の時間割・書き出し"""
import math, random
import numpy as np
import skia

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
def pose(x, face, torso=0, head=0, a1=(10, 15), a2=(-10, -5), l1=(5, 0), l2=(-5, 0), y=0, rot=0, h1=None, h2=None, m1=None, m2=None, floor=0):
    """h1/h2 は手先の画面座標、m1/m2 は頭の中心から見た手先の位置。指定すると腕の角度を逆算する"""
    p = dict(x=x, face=face, torso=torso, head=head, y=y, rot=rot, floor=floor,
             a1u=a1[0], a1l=a1[1], a2u=a2[0], a2l=a2[1], l1u=l1[0], l1l=l1[1], l2u=l2[0], l2l=l2[1])
    hd = joints(p)['head']
    if m1: h1 = hd[0]+m1[0]*face, hd[1]+m1[1]
    if m2: h2 = hd[0]+m2[0]*face, hd[1]+m2[1]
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
    ox, oy = p['x'], p['floor']-low-p['y']
    return {k: (v[0]+ox, v[1]+oy) for k, v in j.items()}
def mix(a, b, k):
    q = {}
    for n in a:
        if n == 'face': q[n] = b[n]; continue
        if n in ('x', 'y', 'floor'): q[n] = lerp(a[n], b[n], k); continue
        d = (b[n]-a[n]+180) % 360-180; q[n] = a[n]+d*k
    return q
def figure(c, p, col, behind=None, front=None, hat=None):
    """behind: 胴より奥、front: 手前の腕の奥、hat: 頭の飾り (頭の座標系、前が +x)"""
    j = joints(p); pt = P(col)
    if behind: behind(c, j)
    for n in ('a2', 'l2', 'l1'):
        o = j['sh'] if n[0] == 'a' else j['hip']; r = (.36, .30, .24) if n[0] == 'l' else (.27, .23, .2)
        capsule(c, o, j[n+'e'], r[0]*S, r[1]*S, pt); capsule(c, j[n+'e'], j[n+'h'], r[1]*S, r[2]*S, pt)
    capsule(c, j['sh'], j['hip'], .5*S, .4*S, pt)
    circ(c, *j['head'], .5*S, col)
    if hat:
        c.save(); c.translate(*j['head']); c.rotate(p['face']*(p['torso']+p['head']-p['rot'])); c.scale(p['face'], 1); hat(c); c.restore()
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

def bang(c, x, y, txt, t, t0, col=0xFF000000, hold=.85):
    if not t0 <= t < t0+hold: return
    k = back(prog(t, t0, .14), 3); a = 1-prog(t, t0+hold-.18, .18)
    f = skia.Font(skia.Typeface('Inter', skia.FontStyle.BoldItalic()), 150)
    c.save(); c.translate(x, y-prog(t, t0+hold-.18, .18)*18); c.rotate(7); c.scale(k, k)
    p = P(col, a); w = f.measureText(txt)
    p2 = P(col, a, 9)
    c.drawString(txt, -w/2, 0, f, p); c.drawString(txt, -w/2, 0, f, p2); c.restore()

def cloud(c, x, y, s, G):
    p = skia.Path()
    for q in (skia.Rect.MakeXYWH(-90, -40, 180, 44),): p.addRoundRect(q, 22, 22)
    for cx, cy, r in ((-22, -48, 46), (34, -36, 32)): 
        o = skia.Path(); o.addCircle(cx, cy, r); p = skia.Op(p, o, skia.PathOp.kUnion_PathOp)
    c.save(); c.translate(x, y); c.scale(s, s); c.drawPath(p, P(0xFFFFFFFF)); c.drawPath(p, P(G, stroke=8/s)); c.restore()

# ---------------------------------------------------------------- 書き出し
def run(paint, dur, hot, argv, bg=0xFFF4F4F4, W=1080, H=1920, FPS=60):
    """paint(canvas, t) を動きぶれ (1 コマを細かく分けて平均) つきで書き出す"""
    import os, subprocess
    from multiprocessing import get_context
    from PIL import Image
    global _frame
    def _frame(i):
        t0 = i/FPS+1e-6; n = next((h[2] for h in hot if h[0] <= t0 < h[1]), 2)
        acc = np.zeros((H, W, 4), np.uint16); sf = skia.Surface(W, H)
        for k in range(n):
            with sf as c: c.clear(bg); paint(c, t0+k/n*.92/FPS)
            acc += sf.toarray(colorType=skia.kRGBA_8888_ColorType)
        return ((acc+n//2)//n).astype(np.uint8)[:, :, :3]
    ctx = get_context('fork'); last = round(dur*FPS)
    if argv[0] == '--sheet':       # --sheet out.png 列数 幅 時刻...
        cols, w = int(argv[2]), int(argv[3]); ts = [float(x) for x in argv[4:]]; h = w*H//W
        with ctx.Pool(4) as p: ims = p.map(_call, [min(round(x*FPS), last-1) for x in ts])
        sh = Image.new('RGB', (cols*(w+6), -(-len(ts)//cols)*(h+6)))
        for n, im in enumerate(ims): sh.paste(Image.fromarray(im).resize((w, h), 1), (n % cols*(w+6), n//cols*(h+6)))
        sh.save(argv[1]); return
    a, b_ = (int(argv[1]), int(argv[2])) if len(argv) > 2 else (0, last)
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
        '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-c:v', 'libx264', '-preset', 'medium', '-crf', '15', '-pix_fmt', 'yuv420p',
        '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', argv[0]], stdin=subprocess.PIPE)
    with ctx.Pool(4) as p:
        for b in p.imap(_call, range(a, b_), chunksize=4): ff.stdin.write(b.tobytes())
    ff.stdin.close(); raise SystemExit(ff.wait())
def _call(i): return _frame(i)
