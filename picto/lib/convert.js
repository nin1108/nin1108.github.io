// 部品 (tracks) の動きを 1 コマずつ調べ、必要な所だけ中間点にして YMM4 (.ymmp) のデータにする。
const VER = 'YukkuriMovieMaker, Version=4.34.1.0, Culture=neutral, PublicKeyToken=null';
let FPS, END, DIR, images, camera; // project() で設定
const r2 = (v) => { const r = Math.round(v * 100) / 100; return Object.is(r, -0) ? 0 : r; };
const anim = (vals) => (vals.every((v) => Math.abs(v - vals[0]) < 0.005)
  ? { Values: [{ Value: r2(vals[0]) }], Span: 0.0, AnimationType: 'なし' }
  : { Values: vals.map((v) => ({ Value: r2(v) })), Span: 0.0, AnimationType: '直線移動' });
const brush = (c) => ({ Type: `YukkuriMovieMaker.Plugin.Brush.SolidColorBrushPlugin, ${VER}`, Parameter: { $type: 'YukkuriMovieMaker.Plugin.Brush.SolidColorBrushParameter, YukkuriMovieMaker', Color: c } });
const argb = (c) => '#FF' + c.slice(1).toUpperCase();

/** 調べた値の列から、直線でつないでも誤差が許容内になる最小限のコマを選ぶ */
function reduce(S, tol) {
  const n = S.length - 1, keep = new Set([0, n]), K = Object.keys(tol);
  const go = (a, b) => {
    if (b - a < 2) return;
    let worst = 0, at = -1;
    for (let i = a + 1; i < b; i++) { const u = (i - a) / (b - a); for (const k of K) { const e = Math.abs(S[i][k] - (S[a][k] + (S[b][k] - S[a][k]) * u)) / tol[k]; if (e > worst) { worst = e; at = i; } } }
    if (worst > 1) { keep.add(at); go(a, at); go(at, b); }
  };
  go(0, n); return [...keep].sort((a, b) => a - b);
}

/** 1 アイテムの各コマの値 */
export function values(it, t) {
  const v = it.at ? it.at(t) : {}, o = { o: v.o ?? 100, r: v.r ?? 0, z: v.z ?? 100 };
  let x = v.x, y = v.y;
  if (it.kind === 'image') {
    const { box: b, s } = images[it.file];
    if (x == null) { x = b[0] + b[2] / 2 + (v.dx || 0); y = b[1] + b[3] / 2 + (v.dy || 0); }
    o.z /= s; o.zx = v.zx ?? 100; o.zy = v.zy ?? 100;
  } else if (it.kind === 'line') {
    // 点の座標はアイテムの位置からの相対。位置の指定がなければ画面中央を基準にする
    if (x == null) { x = 960; y = 540; v.pts.forEach((p, i) => { o['x' + i] = p[0] - 960; o['y' + i] = p[1] - 540; }); } else v.pts.forEach((p, i) => { o['x' + i] = p[0]; o['y' + i] = p[1]; });
    o.w = v.w;
  } else if (it.kind === 'circle') o.d = Math.max(0, v.d); else { o.w = v.w; o.h = v.h; }
  o.X = x - 960; o.Y = y - 540;
  return o;
}
const TOL = (k) => (k === 'o' ? 2 : k === 'r' ? 0.5 : k[0] === 'z' ? 0.8 : k === 'd' || k === 'w' || k === 'h' ? 1 : 1.2);

function common(k, it, layer, name) {
  return {
    FadeIn: 0.0, FadeOut: 0.0, Blend: 'Normal', IsInverted: false, IsClippingWithObjectAbove: false, IsAlwaysOnTop: false, IsZOrderEnabled: false, VideoEffects: [],
    Group: 0, Frame: it.start, Layer: layer, KeyFrames: { Frames: k.slice(1, -1), Count: k.length - 2 }, Length: it.end - it.start,
    PlaybackRate: 100.0, ContentOffset: '00:00:00', Remark: name + (it.label ? ` / ${it.label}` : ''), IsLocked: false, IsHidden: false,
  };
}
const sampled = (it, f) => Array.from({ length: it.end - it.start + 1 }, (_, i) => f(it.start + i === it.end ? it.end / FPS - 1e-5 : (it.start + i) / FPS + 1e-9));

function visual(it, layer, name) {
  const S = sampled(it, (t) => values(it, t)), tol = Object.fromEntries(Object.keys(S[0]).map((k) => [k, TOL(k)]));
  const k = reduce(S, tol), A = (c) => anim(k.map((i) => S[i][c])), fixed = (n) => anim([n]);
  const pos = { X: A('X'), Y: A('Y'), Z: fixed(0), Opacity: A('o'), Zoom: A('z'), Rotation: A('r') }, com = common(k, it, layer, name);
  if (it.kind === 'image') {
    const zx = A('zx'), zy = A('zy');
    if (zx.Values.length > 1 || zy.Values.length > 1 || zx.Values[0].Value !== 100 || zy.Values[0].Value !== 100) com.VideoEffects = [{ $type: 'YukkuriMovieMaker.Project.Effects.ZoomEffect, YukkuriMovieMaker', Zoom: fixed(100), ZoomX: zx, ZoomY: zy, IsNearestNeighbor: false, IsEnabled: true, Remark: '' }];
    return { $type: 'YukkuriMovieMaker.Project.Items.ImageItem, YukkuriMovieMaker', FilePath: `${DIR}parts\\${it.file}.png`, ...pos, ...com };
  }
  let plugin, param;
  const size = (m, d, w, h) => ({ SizeMode: m, Size: d, AspectRate: fixed(0), Width: w, Height: h, StrokeThickness: fixed(it.stroke || 4000), Brush: brush(argb(it.color)) });
  if (it.kind === 'circle') { plugin = 'Circle'; param = { $type: 'YukkuriMovieMaker.Project.Items.CircleShapeParameter, YukkuriMovieMaker', ...size('SizeAspect', A('d'), fixed(100), fixed(100)) }; }
  else if (it.kind === 'rect') { plugin = 'Quadrilateral'; param = { $type: 'YukkuriMovieMaker.Project.Items.RectangleShapeParameter, YukkuriMovieMaker', Round: fixed(0), ...size('WidthHeight', fixed(100), A('w'), A('h')) }; }
  else {
    plugin = 'Line'; const n = Object.keys(S[0]).filter((c) => /^x\d/.test(c)).length;
    param = {
      $type: 'YukkuriMovieMaker.Shape.LineShapeParameter, YukkuriMovieMaker', LineType: 'Straight', DashStyle: 'Solid', Thickness: A('w'), LengthRate: fixed(100), DashOffset: fixed(0), IsClosed: !!it.fill,
      Points: Array.from({ length: n }, (_, i) => ({ X: A('x' + i), Y: A('y' + i) })), Brush: brush(it.stroke === 'none' ? '#00000000' : argb(it.stroke || it.color)), FillBrush: brush(it.fill ? argb(it.color) : '#00000000'),
      DashCap: 'Round', StartCap: 'Round', EndCap: 'Round', LineJoin: 'Round', MiterLimit: fixed(100), TipShapeType: `YukkuriMovieMaker.Shape.LineShapePlugin, ${VER}`, TipShapeParameter: null,
    };
  }
  return { $type: 'YukkuriMovieMaker.Project.Items.ShapeItem, YukkuriMovieMaker', ShapeType2: `YukkuriMovieMaker.Shape.${plugin}ShapePlugin, ${VER}`, ShapeParameter: param, ...pos, ...com };
}
function group(it, layer, range, groupName) {
  const S = sampled(it, camera).map((c) => ({ X: c.x, Y: c.y, z: c.z * 100 })), k = reduce(S, { X: 0.8, Y: 0.8, z: 0.15 }), A = (c) => anim(k.map((i) => S[i][c])), f = (n) => anim([n]);
  return { $type: 'YukkuriMovieMaker.Project.Items.GroupItem, YukkuriMovieMaker', GroupRange: range, IsGroupOnly: false, IsCompressFrame: false, X: A('X'), Y: A('Y'), Z: f(0), Opacity: f(100), Zoom: A('z'), Rotation: f(0), ...common(k, it, layer, groupName) };
}
/** 時間が重ならない部品は同じレイヤーに詰める (奥→手前の順は守る) */
function place(list, base) {
  const done = [];
  for (const tr of list) {
    const hit = (a) => a.items.some((x) => tr.items.some((y) => x.start < y.end && y.start < x.end));
    // 効果どうしは前後を問わないので、空いている所に入れる
    let lay = done.reduce((m, d) => (hit(d) && !(tr.free && d.free) ? Math.max(m, d.lay + 1) : m), base);
    while (tr.free && done.some((d) => d.lay === lay && hit(d))) lay++;
    done.push({ ...tr, lay });
  }
  return [done, done.reduce((m, d) => Math.max(m, d.lay), base) + 1];
}
/** def = { name, dir, FPS, END, under (カメラの影響を受けない背景), tracks, overlays, images, camera, cameraCuts, groupName } */
export function project(def, sounds) {
  ({ FPS, END, dir: DIR, images = {}, camera } = def);
  const items = [], [under, cam] = place(def.under || [], 0); // 背景があれば 1 段使う
  const top = def.under ? cam : 0, base = top + 1, [world, next] = place(def.tracks, base);
  for (const tr of under) for (const it of tr.items) items.push(visual(it, tr.lay, tr.name));
  for (const c of def.cameraCuts) items.push(group(c, top, next - base, def.groupName || 'カメラ'));
  for (const tr of world) for (const it of tr.items) items.push(visual(it, tr.lay, tr.name));
  const [over, a0] = place(def.overlays || [], next); for (const tr of over) for (const it of tr.items) items.push(visual(it, tr.lay, tr.name));
  const f = (n) => anim([n]);
  sounds.forEach(([file, name, start, len], i) => items.push({
    $type: 'YukkuriMovieMaker.Project.Items.AudioItem, YukkuriMovieMaker', IsWaveformEnabled: true, FilePath: `${DIR}sound\\${file}.wav`, AudioTrackIndex: 0, Volume: f(100), Pan: f(0), PlaybackRate: 100.0, ContentOffset: '00:00:00', FadeIn: 0.0, FadeOut: 0.0, IsLooped: false,
    EchoIsEnabled: false, EchoInterval: 0.1, EchoAttenuation: 40.0, AudioEffects: [], Group: 0, Frame: start, Layer: a0 + i, KeyFrames: { Frames: [], Count: 0 }, Length: Math.min(len, END - start), Remark: `音 / ${name}`, IsLocked: false, IsHidden: false,
  }));
  return {
    FilePath: `${DIR}${def.name}.ymmp`,
    Timeline: {
      VideoInfo: { FPS, Hz: 48000, Width: 1920, Height: 1080 },
      VerticalLine: { IsEnabled: false, StartFrame: 0, LineType: 'BPM', Line: { $type: 'YukkuriMovieMaker.Project.VerticalBPMLine, YukkuriMovieMaker.Plugin', BPM: 100.0 }, Group: 4 },
      Items: items, LayerSettings: { Items: [] }, CurrentFrame: 0, Length: END, MaxLayer: a0 + sounds.length - 1,
    },
    Characters: [], CollapsedGroups: [],
  };
}
