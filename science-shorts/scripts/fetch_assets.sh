#!/usr/bin/env bash
# 実在の地球観測データ・地図素材をダウンロードする (出典と利用条件は CREDITS.md)
set -euo pipefail
cd "$(dirname "$0")/../assets/raw"
# NASA Blue Marble Next Generation w/ Topography and Bathymetry (2004年7月, 21600x10800, パブリックドメイン)
curl -fL -o bmng_topo_bathy_200407_21600.jpg \
  https://assets.science.nasa.gov/content/dam/science/esd/eo/images/bmng/bmng-topography-bathymetry/july/world.topo.bathy.200407.3x21600x10800.jpg
# Natural Earth 1:10m 陸地・湖 (パブリックドメイン)
curl -fL -O https://naciscdn.org/naturalearth/10m/physical/ne_10m_land.zip
curl -fL -O https://naciscdn.org/naturalearth/10m/physical/ne_10m_lakes.zip
# NOAA/NCEI OISST v2.1 日別 0.25° (2015年11月, 米国政府の公開データ)
mkdir -p oisst
for d in $(seq -w 1 30); do
  curl -fsL -o oisst/oisst-avhrr-v02r01.201511$d.nc \
    https://www.ncei.noaa.gov/data/sea-surface-temperature-optimum-interpolation/v2.1/access/avhrr/201511/oisst-avhrr-v02r01.201511$d.nc
done
# USGS 地震カタログ (パブリックドメイン) — 1 回の検索上限 2 万件のため期間を分割
mkdir -p usgs
Q="https://earthquake.usgs.gov/fdsnws/event/1/query?format=csv&orderby=time-asc"
curl -fsL -o usgs/world_m6_2004_2013.csv "$Q&starttime=2004-01-01&endtime=2014-01-01&minmagnitude=6"
J="$Q&minmagnitude=4.5&minlatitude=20&maxlatitude=50&minlongitude=120&maxlongitude=156"
curl -fsL -o usgs/a.csv "$J&starttime=1995-01-01&endtime=2010-01-01"
curl -fsL -o usgs/b.csv "$J&starttime=2010-01-01&endtime=2025-01-01"
(cat usgs/a.csv; tail -n +2 usgs/b.csv) > usgs/japan_m45_1995_2024.csv && rm usgs/a.csv usgs/b.csv
# プレート境界 PB2002 (Bird 2003, ODC-By 1.0)
[ -d tectonicplates ] || git clone --depth 1 https://github.com/fraxen/tectonicplates
# 月 (NASA SVS CGI Moon Kit) と BMNG 分割タイル D1 (日本付近の 240px/度)、気象庁の潮位推算値 (大浦)
mkdir -p moon jma
curl -fsL -o moon/lroc_color_poles_4k.tif https://svs.gsfc.nasa.gov/vis/a000000/a004700/a004720/lroc_color_poles_4k.tif
curl -fsL -o moon/ldem_3_8bit.jpg https://svs.gsfc.nasa.gov/vis/a000000/a004700/a004720/ldem_3_8bit.jpg
curl -fL -o bmng_D1_200407.jpg https://assets.science.nasa.gov/content/dam/science/esd/eo/images/bmng/bmng-topography-bathymetry/july/world.topo.bathy.200407.3x21600x21600.D1.jpg
curl -fsL -o jma/OU_2025.txt https://www.data.jma.go.jp/kaiyou/data/db/tide/suisan/txt/2025/OU.txt
