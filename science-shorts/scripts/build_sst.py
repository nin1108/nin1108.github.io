#!/usr/bin/env python3
"""NOAA OISST v2.1 (日別 0.25°) の海面水温平年差 (anom) を月平均し、地図と同じ投影のテクスチャにする。

出力:
  assets/build/sst_anom.png   R = 平年差を [-4, +6] ℃ → [0, 255] に正規化, G = 海域マスク (海岸線は Natural Earth で鮮明化)
  assets/build/sst_cmap.png   256x1 カラーマップ (青 → 水色 → 緑 → 黄 → 橙 → 赤 → 深紅 → 紫)
  assets/build/sst_meta.json  範囲・期間・出典
"""
import glob, json, os, sys
import numpy as np
import netCDF4 as nc
from PIL import Image
from scipy import ndimage

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_map import merc_y, inv_merc_y, load_polys, raster_mask, hex2rgb  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, 'assets', 'raw')
OUT = os.path.join(ROOT, 'assets', 'build')
VMIN, VMAX = -4.0, 6.0


def main(pattern='oisst/oisst-avhrr-v02r01.201511*.nc'):
    files = sorted(glob.glob(os.path.join(RAW, pattern)))
    acc = None; cnt = None
    for f in files:
        d = nc.Dataset(f)
        a = d.variables['anom'][0, 0]
        v = np.ma.filled(a.astype(np.float32), np.nan)
        if acc is None:
            acc = np.zeros_like(v); cnt = np.zeros_like(v)
            lat = d.variables['lat'][:].astype(np.float64); lon = d.variables['lon'][:].astype(np.float64)
        ok = np.isfinite(v)
        acc[ok] += v[ok]; cnt[ok] += 1
    mean = np.where(cnt > 0, acc / np.maximum(cnt, 1), np.nan)
    print('files', len(files), 'nino3.4 mean',
          np.nanmean(mean[(lat >= -5) & (lat <= 5)][:, (lon >= 190) & (lon <= 240)]))
    # 陸地 (NaN) を最近傍の海の値で埋めて、補間時に海岸が欠けないようにする
    nanm = ~np.isfinite(mean)
    idx = ndimage.distance_transform_edt(nanm, return_distances=False, return_indices=True)
    filled = mean[tuple(idx)]

    # 出力範囲: 東経 90° 〜 西経 20° / 南緯 60° 〜 北緯 62°, 12 px/deg
    x0, x1, lat0, lat1, ppd = -270.0, -20.0, -60.0, 62.0, 12.0
    y0, y1 = float(merc_y(lat0)), float(merc_y(lat1))
    w = int(round((x1 - x0) * ppd)); h = int(round((y1 - y0) * ppd))
    xs = x0 + (np.arange(w) + 0.5) / ppd
    lonq = xs % 360.0
    ys = y1 - (np.arange(h) + 0.5) / ppd
    latq = inv_merc_y(ys)
    # 0.25° グリッドの格子座標 (lat 昇順, lon 0.125 始まり)
    gi = (latq - lat[0]) / 0.25
    gj = (lonq - lon[0]) / 0.25
    GI, GJ = np.meshgrid(gi, gj, indexing='ij')
    val = ndimage.map_coordinates(filled, [GI, GJ], order=3, mode='wrap')
    # 高解像度の陸地マスク
    land = load_polys('ne_10m_land.zip', 'ne_10m_land')
    m = raster_mask(land, x0, x1, y0, y1, w * 2, h * 2)
    m = np.asarray(m.resize((w, h), Image.BILINEAR), np.float32) / 255.0
    ocean = 1.0 - m
    # 海氷域や元データ欠損が広い高緯度はフェード
    r = np.clip((val - VMIN) / (VMAX - VMIN), 0, 1)
    img = np.zeros((h, w, 4), np.uint8)
    img[..., 0] = (r * 255 + 0.5).astype(np.uint8)
    img[..., 1] = (ocean * 255 + 0.5).astype(np.uint8)
    img[..., 3] = 255
    Image.fromarray(img, 'RGBA').save(os.path.join(OUT, 'sst_anom.png'))

    # カラーマップ: 値 (℃) と色, 不透明度
    stops = [(-3.0, '#2563FF', 0.50), (-1.5, '#38BDF8', 0.32), (-0.5, '#5FD3C4', 0.10), (0.0, '#5FD3C4', 0.06),
             (0.5, '#9BE07A', 0.22), (1.0, '#FFD447', 0.58), (1.8, '#FF9A2E', 0.80),
             (2.6, '#FF4D21', 0.90), (3.4, '#D61A2E', 0.94), (4.2, '#9E0F45', 0.96),
             (5.2, '#6B1B8F', 0.97)]
    vs = np.linspace(VMIN, VMAX, 256)
    sv = np.array([s[0] for s in stops]); cols = np.stack([hex2rgb(s[1]) for s in stops]); al = np.array([s[2] for s in stops])
    cm = np.zeros((1, 256, 4), np.uint8)
    for c in range(3):
        cm[0, :, c] = (np.interp(vs, sv, cols[:, c]) * 255 + 0.5).astype(np.uint8)
    cm[0, :, 3] = (np.interp(vs, sv, al) * 255 + 0.5).astype(np.uint8)
    Image.fromarray(cm, 'RGBA').save(os.path.join(OUT, 'sst_cmap.png'))
    meta = dict(file='sst_anom.png', cmap='sst_cmap.png', x0=x0, x1=x1, y0=y0, y1=y1, vmin=VMIN, vmax=VMAX,
                period='2015-11-01/2015-11-30', days=len(files),
                source='NOAA/NCEI OISST v2.1 (AVHRR-only), daily 0.25°, variable "anom" (climatology: 1971-2000 OI.v2 SST)')
    json.dump(meta, open(os.path.join(OUT, 'sst_meta.json'), 'w'), indent=1)
    print('sst', w, h)


if __name__ == '__main__':
    main()
