"""YouTube のチャンネルアイコン (800x800) を描く。使い方: python icon.py 出力フォルダ [確認用一覧.png]
円形に切り抜かれるので、大事な絵は中心から半径 360 以内に収める。"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from picto import *
from PIL import Image, ImageDraw, ImageFont
G, GD, GL = 0xFF1B853D, 0xFF0F3A1E, 0xFF6DB587
B, BD, BL = 0xFF1B62B2, 0xFF0F2B50, 0xFF7AB3E2
PALE, INK, WHITE = 0xFFF4F4F4, 0xFF1A1A1C, 0xFFFFFFFF

def path(c, col, *seg, stroke=0, close=True):
    """seg: 始点 (x,y)、以降 (x,y) は直線、(cx,cy,x,y) は曲線"""
    p = skia.Path(); p.moveTo(*seg[0])
    for q in seg[1:]: p.lineTo(*q) if len(q) == 2 else p.quadTo(*q)
    if close: p.close()
    c.drawPath(p, P(col, stroke=stroke))
def mark(c, txt, x, y, size, col, rot=8):
    f = skia.Font(skia.Typeface('Inter', skia.FontStyle.BoldItalic()), size); w = f.measureText(txt)
    c.save(); c.translate(x, y); c.rotate(rot); c.drawString(txt, -w/2, 0, f, P(col)); c.drawString(txt, -w/2, 0, f, P(col, stroke=size*.06)); c.restore()

def man(c):
    """A: 驚く主人公"""
    c.drawColor(G)
    for i in range(24):                                   # 集中線
        if i % 2: continue
        a, b = math.radians(i*15-4), math.radians(i*15+4); poly(c, [(400, 400), (400+800*math.cos(a), 400+800*math.sin(a)), (400+800*math.cos(b), 400+800*math.sin(b))], 0xFF23924A)
    pt = P(WHITE); capsule(c, (400, 672), (400, 980), 138, 126, pt)
    for s in (-1, 1):                                     # 両手を上げる
        sh, el, hand = (400+s*92, 640), (400+s*214, 596), (400+s*226, 424); capsule(c, sh, el, 58, 50, pt); capsule(c, el, hand, 50, 44, pt)
    circ(c, 400, 402, 116, WHITE)
    mark(c, '!?', 404, 238, 218, INK, 6)
def ninja(c):
    """B: 麺をすする忍者"""
    c.drawColor(G); circ(c, 400, 400, 330, 0xFF23924A)
    c.save(); c.translate(-14, 26); c.scale(.93, .93)
    for k in (0, 1): path(c, INK, (250, 590), (130, 540+k*40, 84-k*-14, 610+k*88), (150, 640+k*50, 290, 670))
    for o in range(4):                                    # 麺
        x = 584+o*30; path(c, WHITE, (520, 452+o*7), (x, 420+o*10, x, 640), stroke=18, close=False)
    capsule(c, (330, 740), (330, 1000), 170, 190, P(INK)); circ(c, 350, 350, 222, INK)
    rect(c, 336, 268, 228, 100, PALE, r=42); circ(c, 474, 318, 32, INK)
    for y in (0, 58): poly(c, [(748, 392+y), (548, 500+y*.7)], INK, stroke=22, close=False)      # 箸
    path(c, WHITE, (500, 620), (752, 620), (722, 850), (530, 850)); path(c, GD, (508, 676), (745, 676), (732, 776), (520, 776)); rect(c, 480, 592, 292, 46, INK, r=20)
    capsule(c, (360, 700), (520, 744), 62, 48, P(INK)); c.restore()
def kappa(c):
    """C: 水面からじっと見る河童"""
    c.drawColor(BL); circ(c, 400, 330, 300, 0xFF9CC8EC)
    beak = ((440, 372), (590, 372, 668, 430), (590, 492, 430, 486))
    path(c, WHITE, *beak); path(c, INK, *beak, stroke=22); poly(c, [(500, 430), (655, 430)], INK, stroke=14, close=False)
    circ(c, 370, 390, 206, INK)
    path(c, INK, (230, 236), (510, 236), (640, 322), (548, 306), (520, 312), (330, 300), (262, 450), (222, 372), (140, 462), (156, 344), (56, 380), (160, 274))
    for col, st in ((INK, 40), (WHITE, 0)): c.drawOval(skia.Rect.MakeLTRB(246, 172, 494, 246), P(col, stroke=st))
    rect(c, 386, 326, 150, 70, WHITE, r=32); circ(c, 492, 361, 25, INK)
    pts = [(x, 560+math.sin(x*.0195)*20) for x in range(-10, 821, 10)]
    poly(c, pts+[(820, 820), (-10, 820)], B); poly(c, pts, WHITE, stroke=20, close=False)
    path(c, BL, (250, 668), (400, 690, 550, 668), stroke=16, close=False); path(c, BL, (320, 726), (400, 738, 480, 726), stroke=16, close=False)
def half(c):
    """D: 半分は主人公、半分は忍者"""
    for x, bg, fg in ((0, G, WHITE), (400, BL, INK)):
        c.save(); c.clipRect(skia.Rect.MakeXYWH(x, 0, 400, 800)); c.drawColor(bg)
        capsule(c, (400, 800), (400, 1000), 262, 262, P(fg)); circ(c, 400, 326, 190, fg)
        if x: 
            for k in (0, 1): path(c, INK, (500, 560), (640, 480+k*60, 716-k*20, 566+k*92), (640, 590+k*50, 500, 640))
            rect(c, 330, 268, 214, 88, PALE, r=40); circ(c, 458, 312, 28, INK)
        c.restore()
ICONS = dict(A_odoroki=man, B_ninja=ninja, C_kappa=kappa, D_hanbun=half)
if __name__ == '__main__':
    ims = []
    for n, f in ICONS.items():
        sf = skia.Surface(1600, 1600)
        with sf as c: c.scale(2, 2); f(c)
        im = Image.fromarray(sf.toarray(colorType=skia.kRGBA_8888_ColorType)[:, :, :3]).resize((800, 800), Image.LANCZOS); im.save(f'{sys.argv[1]}/{n}.png', optimize=True); ims.append(im)
    if len(sys.argv) > 2:                                  # 円形・小サイズでの見え方
        sh = Image.new('RGB', (1720, 620), 'white')
        for k, (im, name) in enumerate(zip(ims, 'ABCD')):
            x = 20+k*425
            for s, dx, dy in ((400, 0, 20), (98, 40, 460), (48, 190, 485), (24, 290, 497)):
                m = Image.new('L', (s*4, s*4)); ImageDraw.Draw(m).ellipse((0, 0, s*4-1, s*4-1), fill=255); sh.paste(im.resize((s, s), Image.LANCZOS), (x+dx, dy), m.resize((s, s), Image.LANCZOS))
            ImageDraw.Draw(sh).text((x+186, 572), name, fill='black', font=ImageFont.truetype('DejaVuSans-Bold.ttf', 38))
        sh.save(sys.argv[2])
