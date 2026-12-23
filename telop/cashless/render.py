"""cashless.ymmp を読んで見本 mihon.mp4 を描き、渡す用の zip を作る。
使い方: python3 render.py NotoSansJP-Bold.ttf [コマ番号 ...]   (コマ番号を付けると、その静止画だけを stills/ に書き出す)
YMM4 の代わりに描く簡易版。対応しているのは、このプロジェクトで使っている項目だけ。必要: Pillow, numpy, ffmpeg"""
import json, os, subprocess, sys, zipfile
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); W, H = 1920, 1080
TTF = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else ''
P = json.load(open(os.path.join(HERE, 'cashless.ymmp'), encoding='utf-8-sig')); T = P['Timeline']; ITEMS = sorted(T['Items'], key=lambda i: i['Layer'])
kind = lambda i: i['$type'].split(',')[0].split('.')[-1]
rgb = lambda c: tuple(int(c[k:k + 2], 16) for k in (3, 5, 7))

def val(a, it, f):
    """中間点で区切った直線移動の値"""
    v = [x['Value'] for x in a['Values']]
    if len(v) == 1: return v[0]
    k = [0, *it['KeyFrames']['Frames'], it['Length']]; t = f - it['Frame']; assert len(k) == len(v)
    for i in range(len(v) - 1):
        if t <= k[i + 1]: return v[i] + (v[i + 1] - v[i]) * (t - k[i]) / (k[i + 1] - k[i])
    return v[-1]

@lru_cache(None)
def picture(n):
    """テキスト 1 つを等倍で描いた画像 (中心 = 行全体の中心)"""
    it = ITEMS[n]; size = val(it['FontSize'], it, it['Frame']); font = ImageFont.truetype(TTF, size)
    lines = it['Text'].split('\r\n'); asc, desc = font.getmetrics(); lh = asc + desc; pad = 40
    w = int(max(font.getlength(l) for l in lines)) + pad * 2; h = lh * len(lines) + pad * 2; im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    layers, total = [(0, rgb(it['FontColor']))], 0
    for e in it['VideoEffects']: total += e['StrokeThickness']['Values'][0]['Value']; layers.append((total, rgb(e['StrokeBrush']['Parameter']['Color'])))
    for sw, c in reversed(layers):
        for i, l in enumerate(lines): d.text((w / 2 - font.getlength(l) / 2, pad + asc + lh * i), l, font=font, fill=c, stroke_width=sw, stroke_fill=c, anchor='ls')
    return im.convert('RGBa')

def frame(f):
    out = Image.new('RGBa', (W, H), (0, 0, 0, 255)); group = None
    for n, it in enumerate(ITEMS):
        on = it['Frame'] <= f < it['Frame'] + it['Length']
        if kind(it) == 'GroupItem':
            if on: group = (it, it['Layer'] + it['GroupRange'])
            continue
        if not on: continue
        if kind(it) == 'ShapeItem': out.paste((*rgb(it['ShapeParameter']['Brush']['Parameter']['Color']), 255), (0, 0, W, H)); continue
        x, y, z = val(it['X'], it, f), val(it['Y'], it, f), val(it['Zoom'], it, f) / 100
        if group and it['Layer'] <= group[1] and it['Layer'] > group[0]['Layer']:
            g = group[0]; gz = val(g['Zoom'], g, f) / 100; x, y, z = x * gz + val(g['X'], g, f), y * gz + val(g['Y'], g, f), z * gz
        im = picture(n); cx, cy = W / 2 + x, H / 2 + y
        if cy + im.height * z / 2 < 0 or cy - im.height * z / 2 > H: continue
        s = 1 / z
        t = im.transform((W, H), Image.AFFINE, (s, 0, im.width / 2 - cx * s, 0, s, im.height / 2 - cy * s), Image.BICUBIC)
        out = blend(out, t)
    return out.convert('RGBA').convert('RGB')

def blend(a, b):
    """乗算済みアルファの重ね合わせ"""
    A, B = np.asarray(a, np.uint16), np.asarray(b, np.uint16); r = B + (A * (255 - B[..., 3:]) + 127) // 255
    return Image.frombytes('RGBa', a.size, np.minimum(r, 255).astype(np.uint8).tobytes())

def job(f): return frame(f).tobytes()

if __name__ == '__main__':
    if len(sys.argv) > 2:
        os.makedirs(os.path.join(HERE, 'stills'), exist_ok=True)
        for f in map(int, sys.argv[2:]): frame(f).save(os.path.join(HERE, 'stills', f'{f:04d}.png'))
        sys.exit()
    mp4 = os.path.join(HERE, 'mihon.mp4'); vi = T['VideoInfo']
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(vi['FPS']), '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p',
                           '-c:v', 'libx264', '-crf', '15', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-movflags', '+faststart', mp4], stdin=subprocess.PIPE)
    with ProcessPoolExecutor(os.cpu_count()) as ex:
        for b in ex.map(job, range(T['Length']), chunksize=8): ff.stdin.write(b)
    ff.stdin.close(); assert ff.wait() == 0
    # 渡す用の zip。readme は Windows のメモ帳向けに BOM と CRLF を付ける
    name = ImageFont.truetype(TTF, 10).getname(); assert name == ('Noto Sans JP', 'Bold'), name
    ofl = open(os.path.join(HERE, '../../editor/fonts/AbashiriMincho-OFL.txt'), encoding='utf-8').read(); ofl = ofl[ofl.index('This Font Software is licensed'):]
    text = lambda s: ('\ufeff' + s.replace('\r\n', '\n').replace('\n', '\r\n')).encode()
    with zipfile.ZipFile(os.path.join(HERE, 'cashless_ymm4.zip'), 'w', zipfile.ZIP_DEFLATED) as z:
        for f in ('cashless.ymmp', 'mihon.mp4'): z.write(os.path.join(HERE, f), 'cashless_ymm4/' + f)
        z.write(TTF, 'cashless_ymm4/font/NotoSansJP-Bold.ttf')
        z.writestr('cashless_ymm4/font/OFL.txt', text("Copyright 2014-2021 Adobe (http://www.adobe.com/), with Reserved Font Name 'Source'\n\n" + ofl))
        z.writestr('cashless_ymm4/readme.txt', text(open(os.path.join(HERE, 'readme.txt'), encoding='utf-8').read()))
