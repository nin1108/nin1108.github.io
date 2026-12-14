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
