#!/usr/bin/env python3
"""「日本列島の誕生」用のデータを作る。

1. accretion   : 産総研 20万分の1日本シームレス地質図V2 (Web API タイル, z7) から「付加体」の
                 凡例に一致する画素を抜き出し、形成年代で 3 色に塗り分けた RGBA テクスチャ
2. dem         : 地形タイル (AWS Terrain Tiles / Terrarium 形式, z8) から標高・水深 [m] の格子
3. cutouts     : 衛星地図 (map_detail_japan) から西日本・東日本の陸地を切り抜いた RGBA と、
                 陸地を海で埋めた「日本がない」地図 (観音開きの模式アニメーション用)
4. gps         : ネバダ大学 MIDAS (IGS14) の観測点速度から日本の観測点を選び、
                 ユーラシアプレート固定 (ITRF2014 PMM) に変換
出力は assets/build/japan_*.{png,jpg,bin,json}
"""
import io, json, math, os, sys, time, urllib.request
import numpy as np
from PIL import Image
from scipy import ndimage

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_map import merc_y, inv_merc_y, load_polys, raster_mask  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, 'assets', 'raw', 'japan'); os.makedirs(RAW, exist_ok=True)
OUT = os.path.join(ROOT, 'assets', 'build')
Image.MAX_IMAGE_PIXELS = None


def fetch(url, path):
    if os.path.exists(path) and os.path.getsize(path) > 0:
        return open(path, 'rb').read()
    for k in range(4):
        try:
            with urllib.request.urlopen(url, timeout=60) as r:
                b = r.read()
            open(path, 'wb').write(b); return b
        except Exception as e:  # noqa: BLE001
            if k == 3: raise
            time.sleep(2 ** k)


def tile_xy(lon, lat, z):
    n = 2 ** z
    x = (lon + 180) / 360 * n
    y = (1 - math.log(math.tan(math.radians(lat)) + 1 / math.cos(math.radians(lat))) / math.pi) / 2 * n
    return x, y


def mosaic(url_fmt, z, lon0, lon1, lat0, lat1, sub, mode='RGB'):
    x0, y0 = tile_xy(lon0, lat1, z); x1, y1 = tile_xy(lon1, lat0, z)
    tx0, ty0, tx1, ty1 = int(x0), int(y0), int(x1), int(y1)
    os.makedirs(os.path.join(RAW, sub), exist_ok=True)
    W = (tx1 - tx0 + 1) * 256; H = (ty1 - ty0 + 1) * 256
    img = Image.new(mode, (W, H))
    for tx in range(tx0, tx1 + 1):
        for ty in range(ty0, ty1 + 1):
            b = fetch(url_fmt.format(z=z, x=tx, y=ty), os.path.join(RAW, sub, f'{z}_{tx}_{ty}.png'))
            try:
                t = Image.open(io.BytesIO(b)).convert(mode)
            except Exception:  # noqa: BLE001  タイルが無い (海域など)
                continue
            img.paste(t, ((tx - tx0) * 256, (ty - ty0) * 256))
    return img, (tx0, ty0), z


def resample_to_merc(img_arr, origin, z, lon0, lon1, lat0, lat1, ppd, order=1):
    """Web メルカトルのタイルモザイクを、エンジンの座標 (経度一様, メルカトル Y) の格子へ。"""
    y0, y1 = float(merc_y(lat0)), float(merc_y(lat1))
    w = int(round((lon1 - lon0) * ppd)); h = int(round((y1 - y0) * ppd))
    lon = lon0 + (np.arange(w) + 0.5) / ppd
    lat = inv_merc_y(y1 - (np.arange(h) + 0.5) / ppd)
    X, Y = np.meshgrid(*[np.array(v) for v in (lon, lat)])
    px = ((X + 180) / 360 * 2 ** z - origin[0]) * 256 - 0.5
    py = ((1 - np.log(np.tan(np.radians(Y)) + 1 / np.cos(np.radians(Y))) / np.pi) / 2 * 2 ** z - origin[1]) * 256 - 0.5
    if img_arr.ndim == 2:
        return ndimage.map_coordinates(img_arr, [py, px], order=order, mode='nearest'), (w, h, y0, y1)
    return np.stack([ndimage.map_coordinates(img_arr[..., c], [py, px], order=order, mode='nearest') for c in range(img_arr.shape[2])], -1), (w, h, y0, y1)


def lx(lon): return lon - 360 if lon >= 30 else lon


# ------------------------------------------------------------------ 1. 付加体
def build_accretion():
    L = json.load(open(os.path.join(ROOT, 'assets', 'raw', 'gsj', 'legend.json')))
    acc = {}
    for l in L:
        if l['group_ja'] != '付加体': continue
        age = l['formationAge_ja'] + l['lithology_ja']
        if any(k in age for k in ('白亜紀', '古第三紀', '新第三紀')) and 'ジュラ紀-前期白亜紀' not in age: cls = 3
        elif any(k in age for k in ('三畳紀', 'ジュラ紀')): cls = 2
        else: cls = 1
        acc[(l['r'], l['g'], l['b'])] = cls
    lon0, lon1, lat0, lat1 = 122.0, 150.0, 24.0, 46.5
    img, origin, z = mosaic('https://gbank.gsj.jp/seamless/v2/api/1.2.1/tiles/{z}/{y}/{x}.png?layer=g', 7, lon0, lon1, lat0, lat1, 'gsj_tiles')
    a = np.asarray(img).astype(np.int32)
    key = a[..., 0] * 65536 + a[..., 1] * 256 + a[..., 2]
    lut = {r * 65536 + g * 256 + b: c for (r, g, b), c in acc.items()}
    cls = np.zeros(key.shape, np.uint8)
    for k, c in lut.items(): cls[key == k] = c
    # 同じクラス同士でわずかに膨張して輪郭の欠けを埋める
    out, (w, h, y0, y1) = resample_to_merc(cls.astype(np.float32), origin, z, lon0, lon1, lat0, lat1, 40.0, order=0)
    cols = {1: (167, 139, 250), 2: (56, 189, 248), 3: (45, 212, 191)}
    rgba = np.zeros((h, w, 4), np.uint8)
    for c, col in cols.items():
        m = out == c
        rgba[m, :3] = col; rgba[m, 3] = 230
    Image.fromarray(rgba, 'RGBA').save(os.path.join(OUT, 'japan_accretion.png'))
    frac = {c: float((cls == c).sum()) for c in cols}
    meta = dict(file='japan_accretion.png', x0=lx(lon0), x1=lx(lon1), y0=y0, y1=y1, classes={'1': 'ペルム紀以前', '2': '三畳紀〜ジュラ紀', '3': '白亜紀〜新第三紀'},
                pixels=frac, source='産総研地質調査総合センター 20万分の1日本シームレス地質図V2 (Web API, 政府標準利用規約2.0)')
    print('accretion', meta['pixels'])
    return meta


# ------------------------------------------------------------------ 2. 標高・水深
def build_dem():
    lon0, lon1, lat0, lat1 = 127.0, 147.0, 29.5, 46.0
    img, origin, z = mosaic('https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png', 8, lon0, lon1, lat0, lat1, 'terrarium')
    a = np.asarray(img).astype(np.float32)
    elev = a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768
    out, (w, h, y0, y1) = resample_to_merc(elev, origin, z, lon0, lon1, lat0, lat1, 40.0, order=1)
    out.astype(np.float32).tofile(os.path.join(OUT, 'japan_dem.bin'))
    meta = dict(file='japan_dem.bin', w=w, h=h, x0=lx(lon0), x1=lx(lon1), y0=y0, y1=y1, min=float(out.min()), max=float(out.max()),
                source='AWS Terrain Tiles (Terrarium, z8): SRTM, GMTED2010, ETOPO1, GEBCO ほか')
    # 氷期の海岸線の検証: -120m で陸になる面積
    print('dem', w, h, meta['min'], meta['max'], 'land0', float((out > 0).mean()), 'land-120', float((out > -120).mean()))
    return meta


# ------------------------------------------------------------------ 3. 切り抜き
def poly_in(p, cond): c = p.mean(0); return cond(c[0], c[1])


def build_cutouts():
    meta_map = json.load(open(os.path.join(OUT, 'map_meta.json')))
    jt = [d for d in meta_map['detail'] if d['file'] == 'map_detail_japan.jpg'][0]
    src = np.asarray(Image.open(os.path.join(OUT, jt['file'])).convert('RGB')).astype(np.float32)
    ppd = jt['w'] / (jt['x1'] - jt['x0'])
    land = load_polys('ne_10m_land.zip', 'ne_10m_land')
    # 日本の主要な島: 北緯 30.4〜45.6°, 東経 128.5〜145.4° の範囲に重心がある陸地 (大陸・サハリン・千島は除く)
    jp = [p for p in land if poly_in(p, lambda x, y: 128.5 <= x <= 145.9 and 30.4 <= y <= 45.6) and len(p) > 3
          and not (p[:, 0].min() < 131 and p[:, 1].max() > 42)]  # 大陸側を除外
    # 糸魚川-静岡構造線 (フォッサマグナ西縁) で東西に分割
    def west_of_istl(x, y):
        # 糸魚川 (137.87, 37.04) — 静岡 (138.38, 34.97) を結ぶ線の西側
        t = (y - 37.04) / (34.97 - 37.04)
        return x < 137.87 + t * (138.38 - 137.87)
    x0, x1, y0, y1 = jt['x0'], jt['x1'], jt['y0'], jt['y1']
    H, W = src.shape[:2]
    # 2 倍で描いて縮小 = 輪郭のアンチエイリアス
    full = np.asarray(raster_mask(jp, x0, x1, y0, y1, W * 2, H * 2).resize((W, H), Image.BILINEAR)).astype(np.float32) / 255
    # 本州は 1 つのポリゴンなので画素単位で東西に分ける
    lon = x0 + (np.arange(W) + 0.5) / ppd + 360  # 東経
    lat = inv_merc_y(y1 - (np.arange(H) + 0.5) / ppd)
    LON, LAT = np.meshgrid(lon, lat)
    west = west_of_istl(LON, LAT)
    blocks = {}
    for name, sel, bbox in [('sw', west, (128.4, 140.0, 30.9, 38.0)), ('ne', ~west, (137.6, 146.2, 34.4, 45.7))]:
        a = full * sel
        bx0, bx1, by0, by1 = bbox
        c0 = int((bx0 - 360 - x0) * ppd + 360 * 0) if False else int(((bx0 - 360) - x0) * ppd)
        c1 = int(((bx1 - 360) - x0) * ppd); r0 = int((y1 - merc_y(by1)) * ppd); r1 = int((y1 - merc_y(by0)) * ppd)
        rgb = src[r0:r1, c0:c1]; al = a[r0:r1, c0:c1]
        # 縁をわずかに明るく (切り抜きの立体感)
        edge = np.clip(ndimage.gaussian_filter(al, 2) - ndimage.gaussian_filter(al, 0.5), 0, 1)[..., None]
        rgba = np.concatenate([np.clip(rgb * (1 + 0.0 * edge), 0, 255), al[..., None] * 255], -1).astype(np.uint8)
        Image.fromarray(rgba, 'RGBA').save(os.path.join(OUT, f'japan_cut_{name}.png'))
        # 動かすときに浮いて見えるよう、ぼかした影 (黒 + アルファ)
        sh = np.clip(ndimage.gaussian_filter(al, 6) * 1.2, 0, 1)
        sh_rgba = np.zeros(al.shape + (4,), np.uint8); sh_rgba[..., 3] = (sh * 200).astype(np.uint8)
        Image.fromarray(sh_rgba, 'RGBA').save(os.path.join(OUT, f'japan_cut_{name}_shadow.png'))
        blocks[name] = dict(file=f'japan_cut_{name}.png', x0=lx(bx0), x1=lx(bx1), y0=float(merc_y(by0)), y1=float(merc_y(by1)))
    # 日本の陸地を周囲の海の色で埋めた地図 (正規化畳み込みによる穴埋め)
    sea = src.copy(); m = (full < 0.02).astype(np.float32)
    dil = ndimage.binary_dilation(full > 0.02, iterations=3)
    m[dil] = 0
    acc = sea * m[..., None]; wsum = m.copy()
    for s in (4, 10, 24, 60):
        num = np.stack([ndimage.gaussian_filter(acc[..., c], s) for c in range(3)], -1); den = ndimage.gaussian_filter(wsum, s)[..., None]
        fill = num / np.maximum(den, 1e-6)
        need = (den[..., 0] > 1e-4) & (wsum < 0.5)
        acc[need] = fill[need]; wsum[need] = 1
    filled = np.where(m[..., None] > 0, src, acc)
    Image.fromarray(np.clip(filled, 0, 255).astype(np.uint8)).save(os.path.join(OUT, 'japan_nojapan.jpg'), quality=92)
    return dict(blocks=blocks, nojapan=dict(file='japan_nojapan.jpg', x0=x0, x1=x1, y0=y0, y1=y1))


# ------------------------------------------------------------------ 4. GPS (MIDAS)
def build_gps():
    txt = fetch('https://geodesy.unr.edu/velocities/midas.IGS14.txt', os.path.join(RAW, 'midas.IGS14.txt')).decode()
    # ユーラシアプレートの回転極 (ITRF2014 PMM, Altamimi et al. 2017): mas/yr
    wx, wy, wz = (np.array([-0.085, -0.531, 0.770]) * math.pi / (180 * 3600 * 1000))
    R = 6371000.0
    st = []
    for ln in txt.splitlines():
        f = ln.split()
        if len(f) < 27: continue
        name, t0, t1, dur = f[0], float(f[2]), float(f[3]), float(f[4])
        ve, vn = float(f[8]), float(f[9])
        lat, lon = float(f[24]), float(f[25])
        lon = (lon + 180) % 360 - 180
        if not (129 <= lon <= 146 and 30.5 <= lat <= 45.6) or dur < 4: continue
        la, lo = math.radians(lat), math.radians(lon)
        # プレート運動 v = ω × r を東・北成分に
        X, Y, Z = R * math.cos(la) * math.cos(lo), R * math.cos(la) * math.sin(lo), R * math.sin(la)
        vx, vy, vz = wy * Z - wz * Y, wz * X - wx * Z, wx * Y - wy * X
        pe = -math.sin(lo) * vx + math.cos(lo) * vy
        pn = -math.sin(la) * math.cos(lo) * vx - math.sin(la) * math.sin(lo) * vy + math.cos(la) * vz
        st.append([round(lx(lon), 4), round(float(merc_y(lat)), 4), round((ve - pe) * 1000, 2), round((vn - pn) * 1000, 2), name, t0, t1])
    print('gps stations', len(st))
    return dict(stations=st, source='Nevada Geodetic Laboratory MIDAS velocities (IGS14), Blewitt et al. 2016; Eurasia fixed by ITRF2014 PMM')


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'cut':   # 切り抜きだけ作り直す
        m = json.load(open(os.path.join(OUT, 'japan_meta.json'))); m['cut'] = build_cutouts()
        json.dump(m, open(os.path.join(OUT, 'japan_meta.json'), 'w'), ensure_ascii=False, indent=1); sys.exit()
    if len(sys.argv) > 1 and sys.argv[1] == 'gps':
        g = build_gps(); json.dump(g, open(os.path.join(OUT, 'japan_gps.json'), 'w'), ensure_ascii=False, separators=(',', ':')); sys.exit()
    meta = dict(accretion=build_accretion(), dem=build_dem(), cut=build_cutouts())
    g = build_gps()
    json.dump(g, open(os.path.join(OUT, 'japan_gps.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
    json.dump(meta, open(os.path.join(OUT, 'japan_meta.json'), 'w'), ensure_ascii=False, indent=1)
    print('done')
