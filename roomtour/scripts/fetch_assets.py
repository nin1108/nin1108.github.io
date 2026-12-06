#!/usr/bin/env python3
"""Download all CC0 assets used by the Lakeside Residence room tour from Poly Haven.

All Poly Haven assets are released under CC0 1.0 (public domain, commercial use OK,
no attribution required). https://polyhaven.com/license

Usage:  python3 fetch_assets.py [asset_dir]
Writes  asset_dir/asset_manifest.json  (id, type, author, files, license).
"""
import json, os, sys, urllib.request, concurrent.futures as cf

ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..', 'assets'))
API = 'https://api.polyhaven.com'

HDRIS = {'qwantani_dusk_2': '4k'}

TEXTURES = {  # id: resolution
    'laminate_floor_02': '2k', 'castle_wall_slates': '2k', 'plastered_wall_04': '2k',
    'rough_linen': '2k', 'curly_teddy_natural': '2k', 'velour_velvet': '1k', 'terry_cloth': '1k',
    'poly_wool_herringbone': '2k', 'white_oak_veneer': '2k', 'smoked_walnut_veneer': '2k',
    'washed_grey_oak_veneer': '2k', 'snow_02': '2k', 'rock_face': '2k', 'pine_bark': '1k',
    'granite_tile': '2k', 'fabric_leather_02': '1k', 'brushed_concrete': '2k',
}
TEX_MAPS = ['Diffuse', 'nor_gl', 'Rough', 'Displacement']

MODELS = {
    'mid_century_lounge_chair': '1k', 'modern_arm_chair_01': '1k', 'modern_coffee_table_01': '1k',
    'modern_wooden_cabinet': '1k', 'modern_ceiling_lamp_01': '1k', 'side_table_01': '1k',
    'potted_plant_01': '1k', 'potted_plant_02': '1k', 'potted_plant_04': '1k',
    'ceramic_vase_01': '1k', 'ceramic_vase_02': '1k', 'ceramic_vase_03': '1k', 'ceramic_vase_04': '1k',
    'decorative_book_set_01': '1k', 'throw_pillows_01': '1k', 'standing_picture_frame_01': '1k',
    'wooden_bowl_01': '1k', 'wooden_cutting_board': '1k', 'tea_set_01': '1k',
    'fir_tree_01': '1k', 'outdoor_table_chair_set_01': '1k',
    'wicker_basket_01': '1k', 'food_apple_01': '1k', 'lemon': '1k',
}


def get_json(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'roomtour-asset-fetcher'})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


def download(url, dst):
    if os.path.exists(dst) and os.path.getsize(dst) > 0:
        return dst
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    req = urllib.request.Request(url, headers={'User-Agent': 'roomtour-asset-fetcher'})
    with urllib.request.urlopen(req, timeout=300) as r, open(dst + '.part', 'wb') as f:
        while True:
            b = r.read(1 << 20)
            if not b:
                break
            f.write(b)
    os.replace(dst + '.part', dst)
    return dst


def main():
    jobs, manifest = [], []
    for aid, res in HDRIS.items():
        f = get_json(f'{API}/files/{aid}')['hdri'][res]['hdr']
        dst = os.path.join(ROOT, 'hdri', os.path.basename(f['url']))
        jobs.append((f['url'], dst)); manifest.append((aid, 'hdri', [dst]))
    for aid, res in TEXTURES.items():
        d = get_json(f'{API}/files/{aid}'); files = []
        for m in TEX_MAPS:
            if m in d and res in d[m]:
                fmt = 'jpg' if 'jpg' in d[m][res] else 'png'
                url = d[m][res][fmt]['url']
                dst = os.path.join(ROOT, 'textures', aid, os.path.basename(url))
                jobs.append((url, dst)); files.append(dst)
        manifest.append((aid, 'texture', files))
    for aid, res in MODELS.items():
        d = get_json(f'{API}/files/{aid}')['blend'][res]['blend']
        base = os.path.join(ROOT, 'models', aid)
        jobs.append((d['url'], os.path.join(base, os.path.basename(d['url']))))
        files = [os.path.join(base, os.path.basename(d['url']))]
        for rel, inc in d.get('include', {}).items():
            jobs.append((inc['url'], os.path.join(base, rel))); files.append(os.path.join(base, rel))
        manifest.append((aid, 'model', files))
    print(f'{len(jobs)} files to fetch')
    with cf.ThreadPoolExecutor(8) as ex:
        for i, r in enumerate(ex.map(lambda j: download(*j), jobs)):
            pass
    out = []
    for aid, typ, files in manifest:
        info = get_json(f'{API}/info/{aid}')
        out.append({'id': aid, 'type': typ, 'name': info.get('name'), 'authors': list(info.get('authors', {}).keys()),
                    'url': f'https://polyhaven.com/a/{aid}', 'license': 'CC0 1.0 (Poly Haven)',
                    'files': [os.path.relpath(f, ROOT) for f in files]})
    json.dump(out, open(os.path.join(ROOT, 'asset_manifest.json'), 'w'), indent=1, ensure_ascii=False)
    print('done', len(out), 'assets')


if __name__ == '__main__':
    main()
