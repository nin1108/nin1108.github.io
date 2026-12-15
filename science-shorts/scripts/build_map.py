#!/usr/bin/env python3
"""NASA Blue Marble (topography + bathymetry) を Web メルカトル風の平面地図テクスチャに変換する。

- 入力: assets/raw/bmng_topo_bathy_200407_21600.jpg (21600x10800, 正距円筒図法)
        assets/raw/ne_10m_land.zip, ne_10m_lakes.zip (Natural Earth 1:10m 海岸線)
- 出力: assets/build/map_base.jpg            世界全体 (低解像度, 8192px 幅)
        assets/build/map_detail_{0,1}.jpg    太平洋〜南北アメリカの高解像度タイル
        assets/build/map_meta.json           各テクスチャの範囲 (ワールド座標)

ワールド座標: x = 経度 [deg] (-330〜30 に展開。太平洋が連続するように東経 30°以東は -360)
             y = メルカトル Y [deg 単位] = deg(ln(tan(pi/4 + lat/2)))
海は Natural Earth の陸地ポリゴンでマスクし、指定パレット (深海 #052B3B / 海洋 #08465B /
浅瀬 #19788C) で海底地形の陰影を保ったままカラーグレーディングする。
"""
import json, math, os, sys, zipfile, io
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import shapefile  # pyshp

Image.MAX_IMAGE_PIXELS = None
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, 'assets', 'raw')
OUT = os.path.join(ROOT, 'assets', 'build')
os.makedirs(OUT, exist_ok=True)

X_MIN, X_MAX = -330.0, 30.0           # 経度範囲 (展開済み)


def merc_y(lat):
    return np.degrees(np.log(np.tan(np.pi / 4 + np.radians(lat) / 2)))


def inv_merc_y(y):
    return np.degrees(2 * np.arctan(np.exp(np.radians(y))) - np.pi / 2)


def load_polys(zip_name, shp_name):
    z = zipfile.ZipFile(os.path.join(RAW, zip_name))
    shp = io.BytesIO(z.read(shp_name + '.shp'))
    dbf = io.BytesIO(z.read(shp_name + '.dbf'))
    shx = io.BytesIO(z.read(shp_name + '.shx'))
    r = shapefile.Reader(shp=shp, dbf=dbf, shx=shx)
    polys = []
    for s in r.shapes():
        pts = np.array(s.points)
        parts = list(s.parts) + [len(pts)]
        for a, b in zip(parts[:-1], parts[1:]):
            polys.append(pts[a:b])
    return polys


def raster_mask(polys, x0, x1, y0, y1, w, h, value=255, img=None):
    """polys (lon,lat) を、ワールド範囲 [x0,x1]x[y0,y1] の w x h 画像へ塗る (y は上が北)."""
    if img is None:
        img = Image.new('L', (w, h), 0)
    d = ImageDraw.Draw(img)
    for p in polys:
        lat = np.clip(p[:, 1], -85, 85)
        my = merc_y(lat)
        py = (y1 - my) / (y1 - y0) * h
        for shift in (0.0, -360.0):
            px = (p[:, 0] + shift - x0) / (x1 - x0) * w
            if px.max() < 0 or px.min() > w:
                continue
            if py.max() < 0 or py.min() > h:
                continue
            d.polygon(list(zip(px.tolist(), py.tolist())), fill=value)
    return img


def hex2rgb(h):
    h = h.lstrip('#')
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255.0


def grade(rgb, water):
    """rgb: float32 (h,w,3) 0..1, water: bool (h,w)."""
    out = rgb.copy()
    L = rgb[..., 0] * 0.2126 + rgb[..., 1] * 0.7152 + rgb[..., 2] * 0.0722
    # --- 海: 輝度 (=水深の陰影) をパレットへ写像 ---
    stops = [(0.00, '#03131B'), (0.08, '#052B3B'), (0.20, '#08465B'),
             (0.36, '#0F5B6F'), (0.55, '#19788C'), (0.75, '#3A97A0'), (1.0, '#6DBDBA')]
    xs = np.array([s[0] for s in stops], np.float32)
    cols = np.stack([hex2rgb(s[1]) for s in stops])
    t = np.clip((L - 0.04) / 0.60, 0, 1) ** 0.95
    oc = np.stack([np.interp(t, xs, cols[:, c]) for c in range(3)], -1)
    # 元画像の細部 (海底地形の陰影) を少し残す
    detail = (L - np.asarray(Image.fromarray((L * 255).astype(np.uint8)).filter(
        ImageFilter.GaussianBlur(6)), np.float32) / 255.0)[..., None]
    oc = np.clip(oc + detail * 0.9, 0, 1)
    # 海氷・棚氷など明るい部分は元色のまま
    icy = np.clip((L - 0.55) / 0.2, 0, 1)[..., None]
    oc = oc * (1 - icy) + rgb * icy
    # --- 陸: 軽いコントラストと彩度 ---
    gray = L[..., None]
    land = np.clip(gray + (rgb - gray) * 1.12, 0, 1)
    land = np.clip((land - 0.5) * 1.08 + 0.5 - 0.015, 0, 1)
    wm = water.astype(np.float32)[..., None]
    out = oc * wm + land * (1 - wm)
    return out


def build(src, x0, x1, lat0, lat1, ppd, name, polys_land, polys_lake, src_ext=None):
    """src_ext = (西端経度, 北端緯度, px/deg) — 省略時は全球 (-180, 90)。"""
    """src: 正距円筒 (H,W,3) uint8 (lon -180..180, lat 90..-90)."""
    SH, SW = src.shape[:2]
    y0, y1 = float(merc_y(lat0)), float(merc_y(lat1))
    w = int(round((x1 - x0) * ppd))
    h = int(round((y1 - y0) * ppd))
    print(f'{name}: {w}x{h}', flush=True)
    # 出力画素 -> 経度 / 緯度
    xs = x0 + (np.arange(w) + 0.5) / ppd
    lon = (xs + 180.0) % 360.0 - 180.0
    slon0, slat1, sppd = src_ext or (-180.0, 90.0, SW / 360.0)
    sx = ((lon - slon0) % 360.0) * sppd - 0.5
    ys = y1 - (np.arange(h) + 0.5) / ppd
    lat = inv_merc_y(ys)
    sy = (slat1 - lat) * sppd - 0.5
    # バイリニア補間 (行ごとに処理してメモリを抑える)
    ix0 = np.floor(sx).astype(np.int64); fx = (sx - ix0).astype(np.float32)[None, :, None]
    ix1 = np.clip(ix0 + 1, 0, SW - 1); ix0 = np.clip(ix0, 0, SW - 1)
    out = np.empty((h, w, 3), np.float32)
    CH = 512
    for r0 in range(0, h, CH):
        r1 = min(h, r0 + CH)
        syy = sy[r0:r1]
        iy0 = np.clip(np.floor(syy).astype(np.int64), 0, SH - 1)
        iy1 = np.clip(iy0 + 1, 0, SH - 1)
        fy = (syy - np.floor(syy)).astype(np.float32)[:, None, None]
        a = src[iy0][:, ix0].astype(np.float32); b = src[iy0][:, ix1].astype(np.float32)
        c = src[iy1][:, ix0].astype(np.float32); d = src[iy1][:, ix1].astype(np.float32)
        top = a + (b - a) * fx; bot = c + (d - c) * fx
        out[r0:r1] = (top + (bot - top) * fy) / 255.0
    # 陸地マスク (2 倍で描いて縮小 = アンチエイリアス)
    m = raster_mask(polys_land, x0, x1, y0, y1, w * 2, h * 2)
    m = raster_mask(polys_lake, x0, x1, y0, y1, w * 2, h * 2, value=0, img=m)
    m = np.asarray(m.resize((w, h), Image.BILINEAR), np.float32) / 255.0
    water = m < 0.5
    # 海岸線のエッジを滑らかにするため、グレード結果をマスクでブレンド
    g_w = grade(out, np.ones_like(water))
    g_l = grade(out, np.zeros_like(water))
    mm = m[..., None]
    res = g_l * mm + g_w * (1 - mm)
    Image.fromarray((np.clip(res, 0, 1) * 255 + 0.5).astype(np.uint8)).save(
        os.path.join(OUT, name + '.jpg'), quality=93, subsampling=0)
    return dict(file=name + '.jpg', x0=x0, x1=x1, y0=y0, y1=y1, lat0=lat0, lat1=lat1, w=w, h=h)


def add_region_hr(name, tile, tlon0, tlat1, lon0, lon1, lat0, lat1, ppd):
    """BMNG の 21600x21600 分割タイル (240 px/deg) から高解像度タイルを作る。
    例: python build_map.py --region-hr ariake bmng_D1_200407.jpg 90 90 129.2 131.4 32.3 33.9 240"""
    src = np.asarray(Image.open(os.path.join(RAW, tile)).convert('RGB'))
    land = load_polys('ne_10m_land.zip', 'ne_10m_land')
    lakes = load_polys('ne_10m_lakes.zip', 'ne_10m_lakes')
    x0 = lon0 - 360 if lon0 >= 30 else lon0
    x1 = lon1 - 360 if lon1 >= 30 else lon1
    m = build(src, x0, x1, lat0, lat1, ppd, f'map_detail_{name}', land, lakes, src_ext=(tlon0, tlat1, 240.0))
    mp = os.path.join(OUT, 'map_meta.json')
    meta = json.load(open(mp))
    meta['detail'] = [d for d in meta['detail'] if d['file'] != m['file']] + [m]
    json.dump(meta, open(mp, 'w'), indent=1)
    print('added', m['file'])


def add_region(name, lon0, lon1, lat0, lat1, ppd):
    """既存の map_meta.json に高解像度タイルを 1 枚追加する (テーマごとの拡大地域用)。
    例: python build_map.py --region japan 118 160 18 52 80"""
    src = np.asarray(Image.open(os.path.join(RAW, 'bmng_topo_bathy_200407_21600.jpg')).convert('RGB'))
    land = load_polys('ne_10m_land.zip', 'ne_10m_land')
    lakes = load_polys('ne_10m_lakes.zip', 'ne_10m_lakes')
    x0 = lon0 - 360 if lon0 >= 30 else lon0
    x1 = lon1 - 360 if lon1 >= 30 else lon1
    m = build(src, x0, x1, lat0, lat1, ppd, f'map_detail_{name}', land, lakes)
    mp = os.path.join(OUT, 'map_meta.json')
    meta = json.load(open(mp))
    meta['detail'] = [d for d in meta['detail'] if d['file'] != m['file']] + [m]
    json.dump(meta, open(mp, 'w'), indent=1)
    print('added', m['file'])


def main():
    if len(sys.argv) > 1 and sys.argv[1] == '--region-hr':
        a = sys.argv[2:]
        return add_region_hr(a[0], a[1], *map(float, a[2:9]))
    if len(sys.argv) > 1 and sys.argv[1] == '--region':
        a = sys.argv[2:]
        return add_region(a[0], *map(float, a[1:6]))
    src_path = os.path.join(RAW, 'bmng_topo_bathy_200407_21600.jpg')
    print('loading', src_path, flush=True)
    src = np.asarray(Image.open(src_path).convert('RGB'))
    land = load_polys('ne_10m_land.zip', 'ne_10m_land')
    lakes = load_polys('ne_10m_lakes.zip', 'ne_10m_lakes')
    meta = {'base': build(src, X_MIN, X_MAX, -85.0, 85.0, 8192 / 360.0, 'map_base', land, lakes),
            'detail': []}
    # 詳細タイル: 東経 150° 〜 西経 30°, 南緯 58° 〜 北緯 66°, 48 px/deg を 2 枚に分割
    for i, (a, b) in enumerate([(-210.0, -120.0), (-120.0, -30.0)]):
        meta['detail'].append(build(src, a, b, -58.0, 66.0, 48.0, f'map_detail_{i}', land, lakes))
    with open(os.path.join(OUT, 'map_meta.json'), 'w') as f:
        json.dump(meta, f, indent=1)
    print('done')


if __name__ == '__main__':
    main()
