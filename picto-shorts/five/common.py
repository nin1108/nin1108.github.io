"""Shorts 5 本の共通部品 (1080x1920 / 60fps)。人物などは「人の一生」の部品を使う"""
import os, sys, subprocess
from multiprocessing import get_context
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', '..', 'picto-film', 'issho'))
import base
base.W, base.H, base.FL, base.GT = 1080, 1920, 1440, 1404
from base import *
import scenes1 as _s1
cat, nk = _s1.cat, _s1.nk
W, H, FL, GT, FPS = 1080, 1920, 1440, 1404, 60
K = 1.35                                     # Shorts では人物を大きめに
def P_(col, kind='m', age=30, **k): return Who(col, kind, age, scale=k.pop('scale', K), **k)
def lin(t, *pts): return float(np.interp(t, [p[0] for p in pts], [p[1] for p in pts]))
def seg(t, *pts):
    """(時刻, 値, 動き方) の並び。値へ向かう動き方を指定できる lin"""
    for (a, u, *_), (b, v, *e_) in zip(pts, pts[1:]):
        if t < b: return lerp(u, v, (e_[0] if e_ else inout)(prog(t, a, b-a))) if t > a else u
    return pts[-1][1]
def wx(x, who): return x/(250*who.s)
def rx(x, who): return x/(520*who.s)
def note(c, x, y, s, a, col=HERO):
    with at(c, x, y, s, 8): circ(c, -10, 24, 15, col, a); poly(c, [(2, 22), (2, -34), (28, -22)], col, a, 9, close=False)
def notes(c, x, y, t, t0, t1, col=HERO):
    for i in range(int((t1-t0)/.4)):
        v = (t-t0-i*.4)/.9
        if 0 < v < 1: note(c, x+40+(i % 2)*34, y-60-120*v, 1.2, math.sin(math.pi*v)**.5, col)
def vrain(c, t, a, y0=300, y1=FL, n=150, x0=-80, x1=1200, seed=2):
    r = random.Random(seed); h = y1-y0
    for i in range(n): v = r.uniform(.8, 1.3); y = y0+(r.uniform(0, h)+t*2100*v) % h; x = r.uniform(x0, x1)-60*(y-y0)/h; poly(c, [(x, y), (x-4, min(y1, y+58*v))], 0xFFCFE4F2, a=a*v*.8, stroke=5, close=False)
    for i in range(16): u = (t*2.6+r.random()) % 1; x = r.uniform(0, W); y = FL+r.uniform(-20, 120); c.drawOval(skia.Rect.MakeLTRB(x-30*u, y-7*u, x+30*u, y+7*u), P(WHITE, a*(1-u), 4))
def sun(c, x, y, r, t, col=0xFFFFD75A):
    glow(c, x, y, r*3.2, col, .5); circ(c, x, y, r, col)
    for i in range(12):
        q = math.radians(i*30+t*24); poly(c, [(x+math.cos(q-.1)*r*1.22, y+math.sin(q-.1)*r*1.22), (x+math.cos(q)*r*1.62, y+math.sin(q)*r*1.62), (x+math.cos(q+.1)*r*1.22, y+math.sin(q+.1)*r*1.22)], col)
def ground(c, col, line=None, y=None): y = GT if y is None else y; rect(c, -600, y, 2300, 1400, col); rect(c, -600, y, 2300, 14, line or mixc(col, INK, .16))
def sweat(c, x, y, t, n=2):
    for i in range(n): v = (t*1.5+i*.5) % 1; s = 1 if i % 2 else -1; tear(c, x+s*(56+50*v), y-34-90*v*(1-v)*2, 1.25, 1-v*.6)
def _pop(t, t0, hold): return max(.001, back(prog(t, t0, .16), 2.4)*(1-prog(t, t0+hold-.14, .14))) if t0 <= t < t0+hold else 0
# 言葉の代わりに使う絵。画面に日本語は出さない
def cal(c, n, x, y, t, t0, hold=.9, s=1.):
    """日めくりカレンダー"""
    k = _pop(t, t0, hold)
    if not k: return
    with at(c, x, y, k*s):
        rect(c, -92, -92, 184, 190, INK, r=26); rect(c, -82, -82, 164, 170, WHITE, r=20); rect(c, -82, -82, 164, 50, 0xFFE8493A, r=18); rect(c, -82, -50, 164, 18, 0xFFE8493A); [rect(c, d-7, -106, 14, 40, INK, r=7) for d in (-42, 42)]; text(c, str(n), 0, 70, 104, INK)
        f = prog(t, t0+.04, .24)
        if 0 < f < 1: q = lerp(118, 0, f); rect(c, -82, -32, 164, q, 0xFFEDE7DC, r=6)
def plus5(c, x, y, t, t0, hold=.9, s=1., bg=WHITE, fg=INK):
    """「あと5分」の印: 時計と +5"""
    k = _pop(t, t0, hold)
    if not k: return
    with at(c, x, y, k*s):
        rect(c, -168, -74, 336, 148, bg, r=52); circ(c, -86, 0, 52, WHITE if bg != WHITE else 0xFFEDF1F5); circ(c, -86, 0, 52, fg, stroke=9)
        q = skia.Path(); q.moveTo(-86, 0); [q.lineTo(-86+38*math.sin(math.radians(u)), -38*math.cos(math.radians(u))) for u in range(0, 31, 6)]; q.close(); c.drawPath(q, P(0xFFE8493A)); poly(c, [(-86, -34), (-86, 0), (-68, 14)], fg if bg == WHITE else INK, stroke=9, close=False); text(c, '+5', 66, 40, 112, fg)
def sleepy(c, x, y, t, t0, hold, s=1.):
    """「早く寝よう」の吹き出し: 月とベッド"""
    k = _pop(t, t0, hold)
    if not k: return
    with at(c, x, y, k*s): 
        [circ(c, 40+i*30, 128+i*34, 22-i*6, WHITE) for i in range(2)]; c.drawOval(skia.Rect.MakeLTRB(-210, -118, 210, 118), P(WHITE)); rect(c, -122, 26, 200, 26, 0xFF9A7650, r=8); rect(c, -122, -6, 16, 74, 0xFF9A7650, r=6); rect(c, 66, 10, 16, 58, 0xFF9A7650, r=6); circ(c, -78, 8, 20, HERO); rect(c, -54, -6, 122, 36, 0xFF8FB4DC, r=16); circ(c, 118, -40, 32, 0xFFF3C648); circ(c, 132, -50, 27, WHITE); [text(c, 'z', -30+i*36, -30-i*20, 44+i*8, INK) for i in range(3)]
def bell(c, x, y, t, t0, hold, s=1.):
    k = _pop(t, t0, hold)
    if not k: return
    with at(c, x, y, k*s, 20*math.sin(t*34)*(1-prog(t, t0+.45, .3))): q = skia.Path(); q.moveTo(-70, 46); q.cubicTo(-46, 20, -56, -72, 0, -72); q.cubicTo(56, -72, 46, 20, 70, 46); q.close(); c.drawPath(q, P(0xFFF3B63A)); c.drawPath(q, P(INK, stroke=9)); circ(c, 0, 60, 15, INK); circ(c, 0, -80, 11, INK)
    [c.drawArc(skia.Rect.MakeLTRB(x-120-34*i, y-120-34*i, x+120+34*i, y+120+34*i), a0, 50, False, P(INK, k*.8, 10)) for i in range(2) for a0 in (155, -25)]
def daybreak(c, x, y, t, t0, hold, s=1.):
    k = _pop(t, t0, hold)
    if not k: return
    with at(c, x, y, k*s): c.save(); c.clipRect(skia.Rect.MakeLTRB(-200, -200, 200, 40)); up_ = lerp(70, 0, out(prog(t, t0, .45))); circ(c, 0, 40+up_, 70, 0xFFF9B93A); [poly(c, [(math.cos(q)*92, 40+up_+math.sin(q)*92), (math.cos(q)*132, 40+up_+math.sin(q)*132)], 0xFFF9B93A, stroke=15, close=False) for q in [math.radians(a) for a in range(-170, 0, 32)]]; c.restore(); rect(c, -170, 40, 340, 14, INK, r=7)
def buzz(c, x, y, t, t0, hold, col=WHITE, r=80):
    if t0 <= t < t0+hold: a = 1-prog(t, t0+hold-.15, .15); j = 5*math.sin(t*80); [c.drawArc(skia.Rect.MakeLTRB(x-r-26*i+j, y-r-26*i, x+r+26*i+j, y+r+26*i), a0, 56, False, P(col, a, 9)) for i in range(2) for a0 in (152, -28)]
def ha(c, x, y, t, t0, hold, col, face=1):
    """笑い声の線"""
    if t0 <= t < t0+hold: a = 1-prog(t, t0+hold-.12, .12); w = 8*math.sin(t*34); [poly(c, [(x+face*(60+w), y+d*34), (x+face*(108+w), y+d*52)], col, a=a, stroke=13, close=False) for d in (-1, 0, 1)]
import re as _re
_text = base.text
def text(c, s, *a, **k):
    assert not _re.search('[ぁ-んァ-ヶー一-龥]', s), '画面に日本語の文字を出さない: '+s
    return _text(c, s, *a, **k)
base.text = text

def run(paint, dur, argv, n=3, bg=0xFFFFFFFF):
    """paint(canvas, t) を動きぶれつきで書き出す。argv: out.mp4 か --sheet out.png 列 幅 時刻..."""
    global _fr
    def _fr(i):
        acc = np.zeros((H, W, 4), np.uint16); sf = skia.Surface(W, H)
        for k in range(n):
            with sf as c: c.clear(bg); paint(c, i/FPS+1e-6+k/n*.85/FPS)
            acc += sf.toarray(colorType=skia.kRGBA_8888_ColorType)
        return ((acc+n//2)//n).astype(np.uint8)[:, :, :3]
    last = round(dur*FPS); ctx = get_context('fork')
    if argv[0] == '--sheet':
        from PIL import Image
        cols, w = int(argv[2]), int(argv[3]); ts = [float(x) for x in argv[4:]]; h = w*H//W
        with ctx.Pool(4) as p: ims = p.map(_c, [min(round(x*FPS), last-1) for x in ts], chunksize=1)
        sh = Image.new('RGB', (cols*(w+6), -(-len(ts)//cols)*(h+6)))
        for q, im in enumerate(ims): sh.paste(Image.fromarray(im).resize((w, h), 1), (q % cols*(w+6), q//cols*(h+6)))
        return sh.save(argv[1])
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p',
        '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', argv[0]], stdin=subprocess.PIPE)
    with ctx.Pool(4) as p:
        for im in p.imap(_c, range(last), chunksize=5): ff.stdin.write(im.tobytes())
    ff.stdin.close(); raise SystemExit(ff.wait())
def _c(i): return _fr(i)
