"""「人の一生」(1920x1080 / 30fps、約5分) を描く。
使い方: python film.py seg 名前 out.mp4        … 1 場面だけ動画に
        python film.py sheet out.png 列 幅 名前:時刻 ...  … 確認用の一覧
        python film.py all out.mp4 [開始コマ 終了コマ]    … 全編 (音なし)"""
import subprocess
from multiprocessing import get_context
from base import *
import scenes1 as s1, scenes2 as s2
S_ = [('title', s1.title, 9, None), ('corridor', s1.corridor, 11, None), ('meet', s1.meet, 5.5, (0, 0)), ('grip1', s1.grip1, 5, (0, 0)), ('sapling', s1.sapling, 7, (0, 0)), ('crawl', s1.crawl, 5, (0, 1)), ('firststep', s1.firststep, 9, (1, 1)),
      ('pillar', s1.pillar, 5.4, (3, 5.99)), ('river', s1.river, 6.2, (5, 5)), ('school', s1.school, 8, (6, 6)), ('summer', s1.summer, 8, (8, 8)), ('relay', s1.relay, 8, (10, 10)), ('fireworks', s1.fireworks, 6.5, (11, 12)),
      ('doorslam', s2.doorslam, 8.2, (14, 14)), ('umbrella', s2.umbrella_, 9, (15, 15)), ('grad', s2.grad_, 3.4, (18, 18)), ('station1', s2.station1, 9.8, (18, 18)), ('room1', s2.room1, 6.8, (18, 19)), ('work', s2.work, 12.6, (22, 25)),
      ('reunion', s2.reunion, 8.6, (26, 26)), ('propose', s2.propose, 7.8, (28, 28)), ('wedding', s2.wedding, 6.8, (29, 29)), ('corridor2', s2.corridor2, 8.7, (31, 31)), ('grip2', s2.grip2, 3.8, (31, 31)), ('steps2', s2.steps2, 6.2, (32, 33)),
      ('school2', s2.school2, 6.9, (37, 37)), ('door2', s2.door2, 7.2, (45, 45)), ('hospital', s2.hospital, 10.8, (48, 48)), ('funeral', s2.funeral, 9.8, (48, 48)), ('station2', s2.station2, 9.8, (55, 55)), ('retire', s2.retire, 5.4, (65, 65)),
      ('grandkid', s2.grandkid, 7.6, (70, 71)), ('bench', s2.bench, 15, (72, 79)), ('lastbed', s2.lastbed, 8.6, (88, 88)), ('grip3', s2.grip3, 7, (88, 88, lambda t: 1-prog(t, 4.4, 1.6))), ('road', s2.road, 20, None),
      ('epilogue', s2.epilogue, 10.6, (0, 1, lambda t: prog(t, .8, .8)*(1-prog(t, 7.4, .8)))), ('credits', s2.credits, 7.4, None)]
DARK = {'fireworks', 'river', 'room1', 'propose', }
START = []; _t = 0
for s in S_: START.append(_t); _t += s[2]
TOTAL = _t; NAMES = [s[0] for s in S_]
XF = {}                                      # 場面 → 入り方。既定は 0.4 秒のクロスフェード
def scene_at(i, c, t):
    c.save(); c.clipRect(skia.Rect.MakeWH(W, H)); S_[i][1](c, t, S_[i][2]); c.restore()
def paint(c, T_):
    i = max(k for k in range(len(S_)) if START[k] <= T_+1e-9); t = T_-START[i]; kind, L_ = XF.get(NAMES[i], ('fade', .4))
    if i and t < L_ and kind == 'fade':
        scene_at(i-1, c, S_[i-1][2]+t)
        with fade(c, inout(t/L_)): scene_at(i, c, t)
    else:
        scene_at(i, c, t)
        if i and t < L_ and kind in ('white', 'black'): c.drawColor(((int(255*(1-inout(t/L_)))) << 24) | (0xFFFFFF if kind == 'white' else 0))
    a = S_[i][3]
    if a:
        prev = next((S_[k][3][1] for k in range(i-1, -1, -1) if S_[k][3]), None); age = lerp(a[0], a[1], clamp(t/S_[i][2]))
        if prev is not None and t < .8 and a[0] > prev and NAMES[i] != 'epilogue': age = lerp(prev, a[0], out(prog(t, 0, .8)))
        vis = 1. if prev is not None else prog(t, .6, .8); 
        if len(a) > 2: vis *= a[2](t) if callable(a[2]) else a[2]
        lifeline(c, age, vis, WHITE if NAMES[i] in DARK else INK)
def _frame(args):
    i, n = args; acc = np.zeros((H, W, 4), np.uint16); sf = skia.Surface(W, H)
    for k in range(n):
        with sf as c: c.clear(0xFFFFFFFF); paint(c, i/FPS+k/n*.6/FPS)
        acc += sf.toarray(colorType=skia.kRGBA_8888_ColorType)
    return ((acc+n//2)//n).astype(np.uint8)[:, :, :3]
def write(path, a, b, n=4, crf=18):
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-c:v', 'libx264', '-preset', 'medium', '-crf', str(crf), '-pix_fmt', 'yuv420p',
        '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', path], stdin=subprocess.PIPE)
    with get_context('fork').Pool(4) as p:
        for im in p.imap(_frame, [(i, n) for i in range(a, b)], chunksize=6): ff.stdin.write(im.tobytes())
    ff.stdin.close(); return ff.wait()
if __name__ == '__main__':
    m, *a = sys.argv[1:]
    if m == 'sheet':
        from PIL import Image
        cols, w = int(a[1]), int(a[2]); h = w*H//W; ts = []
        for q in a[3:]:
            n, tt = q.split(':'); ts += [START[NAMES.index(n)]+float(x) for x in tt.split(',')]
        with get_context('fork').Pool(4) as p: ims = p.map(_frame, [(round(x*FPS), 2) for x in ts], chunksize=1)
        sh = Image.new('RGB', (cols*(w+6), -(-len(ts)//cols)*(h+6)))
        for n, im in enumerate(ims): sh.paste(Image.fromarray(im).resize((w, h), 1), (n % cols*(w+6), n//cols*(h+6)))
        sh.save(a[0])
    elif m == 'seg': i = NAMES.index(a[0]); write(a[1], round(START[i]*FPS), round((START[i]+S_[i][2])*FPS), 3, 20)
    elif m == 'all': r = (int(a[1]), int(a[2])) if len(a) > 2 else (0, round(TOTAL*FPS)); sys.exit(write(a[0], *r))
    elif m == 'list': [print(f'{START[i]:7.2f} {S_[i][2]:5.1f} {NAMES[i]}') for i in range(len(S_))]; print(TOTAL)
