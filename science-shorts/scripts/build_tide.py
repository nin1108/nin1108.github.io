#!/usr/bin/env python3
"""気象庁の潮位予測 (毎時) を調和解析し、「月がない場合 = 太陽による潮のみ」の推定曲線を作る。

入力: assets/raw/jma/<CODE>_<YEAR>.txt  (気象庁 潮位表テキスト, https://www.data.jma.go.jp/kaiyou/db/tide/suisan/)
出力: assets/build/tide_<CODE>.json
  hours: 表示区間の時刻 (時間), real: 予測潮位 (cm), sun: 太陽起潮力による分潮のみの推定 (cm)
推定方法: 1 年分の毎時値に主要 13 分潮を最小二乗で当てはめ、太陽による成分
  S2 + P1 + K1 の太陽寄与 (約 31%) + K2 の太陽寄与 (約 32%) を平均潮位に加える
  (比率は Cartwright & Tayler 1971 の平衡潮振幅から)。
"""
import json, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
code = sys.argv[1] if len(sys.argv) > 1 else 'OU'
year = int(sys.argv[2]) if len(sys.argv) > 2 else 2025
lines = open(os.path.join(ROOT, 'assets', 'raw', 'jma', f'{code}_{year}.txt')).read().splitlines()
vals = []
for ln in lines:
    if len(ln) < 80: continue
    vals += [int(ln[i * 3:i * 3 + 3]) for i in range(24)]
h = np.array(vals, float); t = np.arange(len(h))  # 1/1 0時 (JST) からの時間
# 分潮の角速度 (度/時)
SPD = {'M2': 28.9841042, 'S2': 30.0, 'N2': 28.4397295, 'K2': 30.0821373, 'K1': 15.0410686, 'O1': 13.9430356,
       'P1': 14.9589314, 'Q1': 13.3986609, 'M4': 57.9682084, 'MS4': 58.9841042, 'MN4': 57.4238337, 'Sa': 0.0410686, 'Ssa': 0.0821373}
cols = [np.ones_like(t, float)]
for k, w in SPD.items():
    a = np.radians(w) * t
    cols += [np.cos(a), np.sin(a)]
A = np.stack(cols, 1)
coef, *_ = np.linalg.lstsq(A, h, rcond=None)
fit = A @ coef
amp = {}
comp = {}
for i, k in enumerate(SPD):
    c, s = coef[1 + 2 * i], coef[2 + 2 * i]
    amp[k] = round(float(np.hypot(c, s)), 1)
    a = np.radians(SPD[k]) * t
    comp[k] = c * np.cos(a) + s * np.sin(a)
resid = float(np.sqrt(np.mean((fit - h) ** 2)))
sun = coef[0] + comp['S2'] + comp['P1'] + 0.31 * comp['K1'] + 0.32 * comp['K2']
# 大潮を含む 4 日間を表示区間に: 日潮差が最大の日を中心に
daily = h[:len(h) // 24 * 24].reshape(-1, 24)
d0 = int(np.argmax(daily.max(1) - daily.min(1)))
s0 = max(0, (d0 - 1) * 24); s1 = s0 + 96
import datetime as dt
day0 = dt.date(year, 1, 1) + dt.timedelta(days=s0 // 24)
out = {'station': code, 'stationName': '大浦（佐賀県・有明海）' if code == 'OU' else code, 'year': year,
       'start': day0.isoformat(), 'hours': list(range(96)),
       'real': [round(float(x), 1) for x in h[s0:s1]], 'sun': [round(float(x), 1) for x in sun[s0:s1]],
       'mean': round(float(coef[0]), 1), 'amp_cm': amp, 'fit_rms_cm': round(resid, 1),
       'range_real_cm': round(float(h[s0:s1].max() - h[s0:s1].min()), 1),
       'range_sun_cm': round(float(sun[s0:s1].max() - sun[s0:s1].min()), 1),
       'source': '気象庁 潮位表 (推算値) ' + f'{year}年 {code}', 'method': 'harmonic least squares (13 constituents); sun = S2 + P1 + 0.31*K1 + 0.32*K2'}
json.dump(out, open(os.path.join(ROOT, 'assets', 'build', f'tide_{code}.json'), 'w'), ensure_ascii=False, indent=1)
print({k: out[k] for k in ['start', 'mean', 'amp_cm', 'fit_rms_cm', 'range_real_cm', 'range_sun_cm']})
