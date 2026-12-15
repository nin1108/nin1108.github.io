#!/usr/bin/env python3
"""USGS 地震カタログとプレート境界 (Bird 2003, PB2002) を描画用 JSON に変換する。

入力: assets/raw/usgs/world_m6_2004_2013.csv   世界の M6 以上 (2004-2013)
      assets/raw/usgs/japan_m45_1995_2024.csv  日本周辺 (北緯20-50°, 東経120-156°) の M4.5 以上 (1995-2024)
      assets/raw/tectonicplates/PB2002_boundaries.*
出力: assets/build/quakes.json
  world: [[x, y, mag, depth_km, inBox], ...]   x = 経度 (-330..30 展開), y = メルカトル Y (度)
  japan: [[x, y, mag, depth_km, t01], ...]      t01 = 期間内の時刻 (0..1)
  stats: 日本周辺ボックスの件数と割合
  boundaries: [{name, a, b, type, pts:[[x,y],...]}, ...]  (日付変更線で分割済み)
"""
import csv, json, math, os, sys
from datetime import datetime
import shapefile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, 'assets', 'raw'); OUT = os.path.join(ROOT, 'assets', 'build')
BOX = (122.0, 150.0, 24.0, 46.0)   # 「日本周辺」: 東経122-150°, 北緯24-46°


def X(lon): return round(lon - 360 if lon >= 30 else lon, 3)
def Y(lat): return round(math.degrees(math.log(math.tan(math.pi / 4 + math.radians(max(-85, min(85, lat))) / 2))), 3)


def main():
    world, k = [], 0
    for r in csv.DictReader(open(os.path.join(RAW, 'usgs', 'world_m6_2004_2013.csv'))):
        lon, lat = float(r['longitude']), float(r['latitude'])
        inb = int(BOX[0] <= lon <= BOX[1] and BOX[2] <= lat <= BOX[3]); k += inb
        world.append([X(lon), Y(lat), float(r['mag']), round(float(r['depth'] or 0), 1), inb])
    rows = list(csv.DictReader(open(os.path.join(RAW, 'usgs', 'japan_m45_1995_2024.csv'))))
    t0 = datetime.fromisoformat('1995-01-01T00:00:00+00:00').timestamp()
    t1 = datetime.fromisoformat('2025-01-01T00:00:00+00:00').timestamp()
    japan = []
    for r in rows:
        ts = datetime.fromisoformat(r['time'].replace('Z', '+00:00')).timestamp()
        japan.append([X(float(r['longitude'])), Y(float(r['latitude'])), float(r['mag']),
                      round(float(r['depth'] or 0), 1), round((ts - t0) / (t1 - t0), 5)])
    bnd = []
    rd = shapefile.Reader(os.path.join(RAW, 'tectonicplates', 'PB2002_boundaries'))
    for sr in rd.iterShapeRecords():
        rec = sr.record.as_dict()
        seg = []
        prev = None
        for lon, lat in sr.shape.points:
            p = [X(lon), Y(lat)]
            if prev is not None and abs(p[0] - prev[0]) > 180:
                if len(seg) > 1: bnd.append({'name': rec['Name'], 'a': rec['PlateA'], 'b': rec['PlateB'], 'type': rec['Type'], 'pts': seg})
                seg = []
            seg.append(p); prev = p
        if len(seg) > 1: bnd.append({'name': rec['Name'], 'a': rec['PlateA'], 'b': rec['PlateB'], 'type': rec['Type'], 'pts': seg})
    stats = {'world_m6_2004_2013': len(world), 'box_m6_2004_2013': k, 'share': round(k / len(world), 4),
             'box': {'lon': BOX[:2], 'lat': BOX[2:]}, 'japan_m45_1995_2024': len(japan)}
    json.dump({'world': world, 'japan': japan, 'boundaries': bnd, 'stats': stats,
               'source': 'USGS ComCat (earthquake.usgs.gov/fdsnws/event/1), PB2002 (Bird 2003, G-cubed 4(3) 1027)'},
              open(os.path.join(OUT, 'quakes.json'), 'w'), separators=(',', ':'))
    print(stats)


if __name__ == '__main__':
    main()
