"""キャッシュレス納付テロップ動画の YMM4 プロジェクト (cashless.ymmp) を作る。  python3 build.py
見本 mp4 と zip は render.py が作る。動きの数値は参考動画 (e-Tax の PR 動画) を 1 コマずつ測ったもの。"""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
FPS, END = 60, 900
VER = 'YukkuriMovieMaker, Version=4.34.1.0, Culture=neutral, PublicKeyToken=null'
GREEN, DARK, TEAL, PALE = '#87CD25', '#004205', '#004035', '#F0FFE8'
FONT = 'Noto Sans JP'

# ---- 動き ----------------------------------------------------------------
# 下から来て、少し行き過ぎてから止まる (0=出発点, 1=止まる位置)。押し上げられる側も同じ動きをする
PUSH = [0, .06, .17, .31, .47, .64, .80, .93, 1.02, 1.07, 1.09, 1.085, 1.07, 1.05, 1.03, 1.015, 1.005, 1]
# フリックで入る: 最初が最も速く、すっと止まる
FLICK_IN = [0, .30, .50, .64, .74, .815, .87, .91, .94, .96, .975, .985, .992, .997, 1]
# フリックで出る: 約 1.5 倍ずつ加速して画面の上へ消える
FLICK_OUT = [0] + [-4 * 1.5 ** n for n in range(1, 15)]
FLICK = len(FLICK_OUT) - 1   # 出るのにかかるコマ数
NEXT = 8                     # 出始めてから次の文字が入り始めるまで
BELOW = 900                  # 画面の下に隠れる位置

# ---- 台本 ----------------------------------------------------------------
# テロップ: (名前, 文字, 大きさ, 種類, 出るコマ, [(コマ, Y, 拡大率), ...])  最初の要素が止まる位置、以降は押し上げられた後の位置
A, B, C, D = 270, 480, 690, END      # 各場面が終わる (フリックが始まる) コマ
sA, sB, sC, sD = 0, A + NEXT, B + NEXT, C + FLICK + 2
SCENES = [
    ('ダイレクト納付', sA, A, [
        ('方法はたくさん！', '方法はたくさん!', 205, 'sub', 0, [(0, 0, 100), (60, -200, 82), (124, -365, 62)]),
        ('見出し', 'ダイレクト納付', 235, 'main', 60, [(60, 120, 100), (124, -100, 100)]),
        ('説明', 'e-Taxの操作で\n届出した口座から引き落とし!', 112, 'sub', 124, [(124, 245, 100)]),
    ]),
    ('振替納税', sB, B, [
        ('見出し', '振替納税', 350, 'main', sB, [(sB, 0, 100), (sB + 58, -210, 82)]),
        ('説明', '届出した口座から\n自動で引き落とし!', 138, 'sub', sB + 58, [(sB + 58, 205, 100)]),
    ]),
    ('そのほかの方法', sC, C, [
        ('電子納税', '電子納税', 168, 'main', sC, [(sC, 0, 130), (sC + 36, -160, 115), (sC + 72, -305, 100)]),
        ('クレジットカード納付', 'クレジットカード納付', 168, 'main', sC + 36, [(sC + 36, 130, 100), (sC + 72, 0, 100)]),
        ('スマホ納付', 'スマホ納付', 168, 'main', sC + 72, [(sC + 72, 305, 100)]),
    ]),
    ('締め', sD, END, [
        ('楽にできる！', '楽にできる!', 270, 'sub', sD, [(sD, 0, 100), (sD + 54, -175, 74)]),
        ('キャッシュレス納付', 'キャッシュレス納付', 190, 'main', sD + 54, [(sD + 54, 130, 100)]),
    ]),
]

# ---- YMM4 のデータ --------------------------------------------------------
def r2(v): return round(float(v), 2) + 0.0
def anim(vals):
    if all(abs(v - vals[0]) < .005 for v in vals): return dict(Values=[dict(Value=r2(vals[0]))], Span=0.0, AnimationType='なし')
    return dict(Values=[dict(Value=r2(v)) for v in vals], Span=0.0, AnimationType='直線移動')
def one(v): return anim([v])
def argb(c): return '#FF' + c[1:].upper()
def brush(c): return dict(Type=f'YukkuriMovieMaker.Plugin.Brush.SolidColorBrushPlugin, {VER}', Parameter={'$type': 'YukkuriMovieMaker.Plugin.Brush.SolidColorBrushParameter, YukkuriMovieMaker', 'Color': argb(c)})
def outline(px, c): return {'$type': 'YukkuriMovieMaker.Project.Effects.OutlineEffect, YukkuriMovieMaker', 'StrokeThickness': one(px), 'Blur': one(0), 'X': one(0), 'Y': one(0), 'Opacity': one(100), 'Zoom': one(100), 'Rotation': one(0), 'StrokeBrush': brush(c), 'IsOutlineOnly': False, 'IsAngular': False, 'IsEnabled': True, 'Remark': ''}

def common(start, length, layer, frames, remark, fx=()):
    return dict(FadeIn=0.0, FadeOut=0.0, Blend='Normal', IsInverted=False, IsClippingWithObjectAbove=False, IsAlwaysOnTop=False, IsZOrderEnabled=False, VideoEffects=list(fx),
                Group=0, Frame=start, Layer=layer, KeyFrames=dict(Frames=frames, Count=len(frames)), Length=length, PlaybackRate=100.0, ContentOffset='00:00:00', Remark=remark, IsLocked=False, IsHidden=False)

def reduce(rows, tol):
    """直線でつないでも誤差が tol 以内になる、最小限のコマを選ぶ"""
    keep = {0, len(rows) - 1}
    def go(a, b):
        worst, at = 1, None
        for i in range(a + 1, b):
            u = (i - a) / (b - a)
            for c, t in enumerate(tol):
                e = abs(rows[i][c] - (rows[a][c] + (rows[b][c] - rows[a][c]) * u)) / t
                if e > worst: worst, at = e, i
        if at is not None: keep.add(at); go(a, at); go(at, b)
    go(0, len(rows) - 1); return sorted(keep)

def path(start, end, stops, table0):
    """テロップの各コマの (Y, 拡大率)"""
    rows = []
    for f in range(start, end + 1):
        y, z = BELOW, 40.0                         # 小さいまま下から来て、大きくなりながら止まる
        for i, (t, ty, tz) in enumerate(stops):
            tb = table0 if i == 0 else PUSH
            if f < t: break
            p = tb[min(f - t, len(tb) - 1)]
            y, z = y + (ty - y) * p, z + (tz - z) * p
        rows.append((y, z))
    return rows

def visual(start, rows, layer, remark, fx, end):
    k = reduce(rows, (1.5, .5)); assert end - start == len(rows) - 1
    return dict(X=one(0), Y=anim([rows[i][0] for i in k]), Z=one(0), Opacity=one(100), Zoom=anim([rows[i][1] for i in k]), Rotation=one(0), **common(start, end - start, layer, k[1:-1], remark, fx))

items = [{'$type': 'YukkuriMovieMaker.Project.Items.ShapeItem, YukkuriMovieMaker', 'ShapeType2': f'YukkuriMovieMaker.Shape.QuadrilateralShapePlugin, {VER}',
          'ShapeParameter': {'$type': 'YukkuriMovieMaker.Project.Items.RectangleShapeParameter, YukkuriMovieMaker', 'Round': one(0), 'SizeMode': 'WidthHeight', 'Size': one(100), 'AspectRate': one(0), 'Width': one(1920), 'Height': one(1080), 'StrokeThickness': one(4000), 'Brush': brush(GREEN)},
          **dict(X=one(0), Y=one(0), Z=one(0), Opacity=one(100), Zoom=one(100), Rotation=one(0)), **common(0, END, 0, [], '背景')}]
top = 1
for si, (name, s, e, telops) in enumerate(SCENES):
    last = min(e + FLICK, END)
    # 場面のグループ: 止まっている間もごくゆっくり近づき、最後にまとめて上へフリック
    rows = [(FLICK_OUT[f - e] if e < f < END else 0, 100 + 2.5 * (f - s) / (last - s)) for f in range(s, last + 1)]
    items.append({'$type': 'YukkuriMovieMaker.Project.Items.GroupItem, YukkuriMovieMaker', 'GroupRange': len(telops), 'IsGroupOnly': False, 'IsCompressFrame': False,
                  **visual(s, rows, top, f'場面{si + 1} {name}' + (' / まとめて上へフリック' if e < END else ''), (), last)})
    for ti, (label, text, size, kind, start, stops) in enumerate(telops):
        # 場面の先頭のテロップはフリックで入り、2 つ目以降は前のテロップを押し上げながら入る
        rows = path(start, last, stops, FLICK_IN if start == s else PUSH)
        color = TEAL if kind == 'main' else DARK
        fx = [outline(round(size * .012, 1), color)] + ([outline(15, PALE)] if kind == 'main' else [])   # 同じ色の細い縁で角を丸くし、見出しは淡い縁を重ねる
        items.append({'$type': 'YukkuriMovieMaker.Project.Items.TextItem, YukkuriMovieMaker', 'Text': text.replace('\n', '\r\n'), 'Decorations': [], 'Font': FONT, 'FontSize': one(size), 'LineHeight2': one(100), 'LetterSpacing2': one(0),
                      'WordWrap': 'NoWrap', 'MaxWidth': one(1920), 'BasePoint': 'CenterCenter', 'FontColor': argb(color), 'Style': 'Normal', 'StyleColor': '#FF000000', 'Bold': True, 'Italic': False,
                      'IsTrimEndSpace': False, 'IsDevidedPerCharacter': False, 'DisplayInterval': 0.0, 'HideInterval': 0.0,
                      **visual(start, rows, top + 1 + ti, f'場面{si + 1} {label}', fx, last)})
    top += 1 + len(telops)

project = {'FilePath': 'cashless.ymmp', 'Timeline': {
    'VideoInfo': dict(FPS=FPS, Hz=48000, Width=1920, Height=1080),
    'VerticalLine': {'IsEnabled': False, 'StartFrame': 0, 'LineType': 'BPM', 'Line': {'$type': 'YukkuriMovieMaker.Project.VerticalBPMLine, YukkuriMovieMaker.Plugin', 'BPM': 100.0}, 'Group': 4},
    'Items': items, 'LayerSettings': {'Items': []}, 'CurrentFrame': 0, 'Length': END, 'MaxLayer': top - 1}, 'Characters': [], 'CollapsedGroups': []}

if __name__ == '__main__':
    with open(os.path.join(HERE, 'cashless.ymmp'), 'w', encoding='utf-8-sig') as f: json.dump(project, f, ensure_ascii=False, indent=1)
    print('アイテム', len(items), 'レイヤー', top, '中間点 最大', max(i['KeyFrames']['Count'] for i in items))
