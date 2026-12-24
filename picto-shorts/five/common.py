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
def lab(c, s, x, y, t, t0, hold=.9, size=120, col=INK, bg=WHITE):
    if not t0 <= t < t0+hold: return
    k = back(prog(t, t0, .16), 2.4)*(1-prog(t, t0+hold-.14, .14)); w = font(size).measureText(s)+size*.7
    with at(c, x, y, max(.01, k)): rect(c, -w/2, -size*.72, w, size*1.42, bg, r=size*.3); text(c, s, 0, size*.36, size, col)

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
