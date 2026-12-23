// フレーム単位で決定論的に描画する科学解説ショート動画エンジン
// window.renderFrame(f) で任意のフレームを描画 (同じ f なら常に同じ画)。
import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { clamp, lerp, smooth, ease, env, track, popScale, noise1, mercY, lonX, invLerp } from './engine/util.js';
import { createMap, createSST, createDecal } from './engine/map.js';
import { createFan } from './engine/fan.js';
import { createCloud } from './engine/objects.js';
import * as FX from './engine/fx.js';
import { createQuakeLayer } from './engine/quakes.js';
import { createConveyor, createSlab } from './engine/conveyor.js';
import { createMoon, createCylinder, createTop } from './engine/props.js';

const params = new URLSearchParams(location.search);
// 画面サイズ (縦 1080x1920 / 横 1920x1080 など) は URL で指定
const W = +(params.get('w') || 1080), H = +(params.get('h') || 1920);
const LANDSCAPE = W > H;
{
  const st = document.getElementById('stage');
  st.style.width = W + 'px'; st.style.height = H + 'px';
  if (LANDSCAPE) st.classList.add('landscape');
  for (const id of ['gl', 'fx']) { const c = document.getElementById(id); c.width = W; c.height = H; c.style.width = W + 'px'; c.style.height = H + 'px'; }
}
const THEME = params.get('theme') || 'elnino';
const BASE = '../';

const glCanvas = document.getElementById('gl');
const fxCanvas = document.getElementById('fx');
const ctx = fxCanvas.getContext('2d');
const glowCanvas = new OffscreenCanvas(W, H);
const gctx = glowCanvas.getContext('2d');

const renderer = new THREE.WebGLRenderer({ canvas: glCanvas, antialias: true, preserveDrawingBuffer: true, powerPreference: 'high-performance' });
renderer.setPixelRatio(1); renderer.setSize(W, H, false);
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 0.98;
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;

const scene = new THREE.Scene();
const pmrem = new THREE.PMREMGenerator(renderer);
scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
const camera = new THREE.PerspectiveCamera(28, W / H, 0.5, 6000);

// 光源 (地図の陰影と同じ北西上方から) + 環境光
const sun = new THREE.DirectionalLight('#fff6ea', 2.25);
sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); sun.shadow.bias = -0.0004; sun.shadow.normalBias = 0.02; sun.shadow.radius = 4;
scene.add(sun); scene.add(sun.target);
scene.add(new THREE.HemisphereLight('#dbeeff', '#1d3340', 0.55));
// 影を受ける透明な面 (地図の上)
const shadowCatcher = new THREE.Mesh(new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2), new THREE.ShadowMaterial({ opacity: 0.42, color: '#001018' }));
shadowCatcher.receiveShadow = true; shadowCatcher.position.y = 0.12; shadowCatcher.renderOrder = 8; scene.add(shadowCatcher);

const ui = {
  subs: document.getElementById('subs'), kw: document.getElementById('keyword'), kwText: document.getElementById('kwText'),
  kwGlow: document.getElementById('kwGlow'), legend: document.getElementById('legend'), caption: document.getElementById('caption'),
  wipe: document.getElementById('wipe'), chapter: document.getElementById('chapter'), vcredit: document.getElementById('vcredit'), topshade: document.getElementById('topshade'), flash: document.getElementById('flash'), vignette: document.getElementById('vignette'),
};

let TL, NARR, map, sst, fan, props = [], API = null, decals = [], clouds = [], streams = [], QD = null, qLayers = [], conv = null, slab = null;

// ---- カメラ: (経度, 緯度, 画面幅に映る経度幅, 俯角) → Three.js カメラ ----
const tanH = Math.tan(THREE.MathUtils.degToRad(28 / 2)) * (W / H);
function camState(t) {
  const c = track(TL.camera.keys, t, ['w']);
  // 衝撃時の短いカメラシェイク
  let sx = 0, sy = 0;
  for (const s of TL.camera.shakes || []) {
    const u = (t - s.t) / s.dur;
    if (u < 0 || u > 1) continue;
    const a = s.amp * (1 - u) * (1 - u);
    sx += noise1(t * 55, 11) * a; sy += noise1(t * 55, 23) * a;
  }
  return { ...c, sx, sy };
}
function applyCamera(c) {
  const tx = lonX(c.lon) + c.sx * c.w, tz = -mercY(c.lat) + c.sy * c.w;
  const d = c.w / (2 * tanH);
  const p = THREE.MathUtils.degToRad(c.pitch);
  camera.position.set(tx, d * Math.cos(p), tz + d * Math.sin(p));
  camera.up.set(0, 0, -1);
  camera.lookAt(tx, 0, tz);
  camera.near = d * 0.05; camera.far = d * 6; camera.updateProjectionMatrix();
  camera.updateMatrixWorld();
  // 影カメラを視野に合わせる
  sun.target.position.set(tx, 0, tz);
  sun.position.set(tx - 0.55 * d, d * 1.1, tz - 0.6 * d);
  const sc = sun.shadow.camera, ext = c.w * 0.9;
  sc.left = -ext; sc.right = ext; sc.top = ext; sc.bottom = -ext; sc.near = 1; sc.far = d * 3; sc.updateProjectionMatrix();
  shadowCatcher.position.x = tx; shadowCatcher.position.z = tz; shadowCatcher.scale.set(c.w * 3, 1, c.w * 3);
  return d;
}
const _v = new THREE.Vector3();
function proj(x, y, z) {
  _v.set(x, y, z).project(camera);
  return { x: (_v.x * 0.5 + 0.5) * W, y: (-_v.y * 0.5 + 0.5) * H, ok: _v.z < 1 && _v.z > -1 };
}
function projObj(o) { o.getWorldPosition(_v); return proj(_v.x, _v.y, _v.z); }
// 画面上での 1 ワールド単位のピクセル数 (エフェクトの大きさ調整用)
function pxPerUnit(c) { return W / c.w; }

// ---- 扇風機の角度: 角速度エンベロープを数値積分 (決定論的) ----
let spinTable = [];
function buildSpin() {
  const dt = 1 / 600, n = Math.ceil(TL.duration / dt) + 2;
  spinTable = new Float32Array(n); let a = 0;
  for (let i = 0; i < n; i++) { spinTable[i] = a; a += env(TL.fan.rps, i * dt) * Math.PI * 2 * dt; }
}
// ベルトの移動距離 (速度エンベロープの積分) と、陸のプレートの曲がり (引きずり → 跳ね返り → 減衰振動)
let travelTable = null;
function travelAt(t) {
  if (!travelTable) { const dt = 1 / 600, n = Math.ceil(TL.duration / dt) + 2; travelTable = new Float32Array(n); let a = 0;
    for (let i = 0; i < n; i++) { travelTable[i] = a; a += env(TL.conveyor.speed, i * dt) * dt; } }
  const f = t * 600, i = Math.floor(f); return lerp(travelTable[i] || 0, travelTable[i + 1] || 0, f - i);
}
function bendAt(t, S) {
  if (t < S.snapAt) return S.maxBend * ease.inOutSine(invLerp(S.dragFrom, S.snapAt, t));
  const u = t - S.snapAt;  // 跳ね返り: 減衰振動
  return S.maxBend * Math.cos(u * 2 * Math.PI * S.freq) * Math.exp(-u * S.damp);
}
const spinAt = t => { const f = t * 600, i = Math.floor(f); return lerp(spinTable[i] || 0, spinTable[i + 1] || 0, f - i); };

async function init() {
  const mod = await import(`${BASE}themes/${THEME}/timeline.js`);
  NARR = await (await fetch(`${BASE}build/${THEME}/narration.json`)).json();
  TL = mod.buildTimeline(NARR);
  document.fonts && await document.fonts.ready;
  await Promise.all(['700', '900'].map(w => document.fonts.load(`${w} 64px "Noto Sans JP"`, 'エルニーニョ現象海面水温地震プレート月潮0123456789m')));
  map = await createMap(scene, renderer, BASE);
  if (TL.sst) sst = await createSST(scene, BASE);
  // デカール
  for (const D of TL.decals || []) {
    const o = createDecal(scene, D);
    o.spec = D; decals.push(o);
  }
  // 扇風機 (テーマで使う場合のみ)
  if (TL.fan) {
  fan = createFan();
  scene.add(fan.root);
  const fpos = TL.fan.at;
  fan.root.position.set(lonX(fpos[0]), 0.15, -mercY(fpos[1]));
  fan.root.scale.setScalar(TL.fan.size);
  fan.shadow = createDecal(scene, { kind: 'shadow', w: TL.fan.size * 0.9, d: TL.fan.size * 0.7, order: 7 });
  fan.shadow.mesh.position.set(lonX(fpos[0]) + TL.fan.size * 0.08, 0.1, -mercY(fpos[1]) + TL.fan.size * 0.05);
  buildSpin();
  }
  // 震源データ・プレート境界
  if (TL.quakes) {
    QD = await (await fetch(`${BASE}assets/build/quakes.json`)).json();
    for (const Q of TL.quakes) {
      const data = QD[Q.source];
      const o = createQuakeLayer(scene, data, { schedule: (i, r) => Q.schedule(i, r, data), mode: Q.mode, magMin: Q.magMin, magK: Q.magK });
      o.spec = Q; qLayers.push(o);
    }
  }
  // ベルトコンベア + 陸のプレート
  if (TL.conveyor) {
    const C = TL.conveyor;
    conv = createConveyor({ width: C.width });
    conv.root.position.set(lonX(C.at[0]), C.h, -mercY(C.at[1]));
    conv.root.rotation.set(0, THREE.MathUtils.degToRad(C.yaw), 0, 'YXZ');
    conv.body.rotation.z = THREE.MathUtils.degToRad(-C.dip);
    conv.root.scale.setScalar(C.size); scene.add(conv.root);
  }
  if (TL.slab) {
    const S = TL.slab;
    slab = createSlab({ width: S.width, thick: S.thick });
    slab.root.position.set(lonX(S.at[0]), S.h, -mercY(S.at[1]));
    slab.root.rotation.set(0, THREE.MathUtils.degToRad(S.yaw), 0);
    slab.root.scale.setScalar(S.size); scene.add(slab.root);
  }
  // 汎用の小道具 (テーマ側の init/update 関数で制御)
  API = { THREE, proj, projObj, LANDSCAPE, renderer, camera, sun, map, lonX, mercY, env, ease, popScale, clamp, lerp, smooth, invLerp, noise1, track, W, H, FX, scene, BASE };
  const makers = { moon: () => createMoon(BASE), cylinder: () => createCylinder(), top: () => createTop() };
  for (const P of TL.props || []) {
    const o = typeof P.make === 'function' ? await P.make(API) : await makers[P.make]();
    scene.add(o.root); P.init?.(o, API);
    props.push({ o, P });
  }
  // 雲
  for (const C of TL.clouds || []) {
    const g = createCloud(C.seed, C.dark || 0);
    g.position.set(lonX(C.lon), C.h, -mercY(C.lat));
    scene.add(g); clouds.push({ g, C });
  }
  if (TL.subStyle) ui.subs.classList.add(TL.subStyle);
  streams = (TL.streams || []).map(s => FX.makeStreams(s));
  if (TL.legend?.html) ui.legend.innerHTML = TL.legend.html;
  if (TL.caption?.html) ui.caption.innerHTML = TL.caption.html;
  if (NARR.speaker) ui.vcredit.textContent = NARR.speaker; // 音声クレジット (例: VOICEVOX:青山龍星)
  // 字幕データ
  document.fonts && await document.fonts.ready;
  await Promise.all(['700', '900'].map(w => document.fonts.load(`${w} 64px "Noto Sans JP"`, 'エルニーニョ現象海面水温地震プレート')));
  // 事前に一度描画してシェーダをコンパイル
  renderer.compile(scene, camera);
  window.READY = true;
}

function setUI(t) {
  // 字幕 (ナレーションと同期)
  let sub = null;
  for (const ln of NARR.lines) for (const s of ln.subs) if (t >= s.start - 0.04 && t < s.end + 0.12) sub = s;
  if (sub) {
    const a = smooth(sub.start - 0.04, sub.start + 0.06, t) * (1 - smooth(sub.end + 0.02, sub.end + 0.12, t));
    const y = lerp(10, 0, ease.outCubic(clamp((t - sub.start + 0.04) / 0.18)));
    ui.subs.textContent = sub.text; ui.subs.style.opacity = a; ui.subs.style.transform = `translate(-50%, calc(-50% + ${y}px))`;
  } else ui.subs.style.opacity = 0;

  // メインキーワード
  let shown = false;
  for (const K of TL.keywords) {
    if (t < K.t0 || t > K.t1 + 0.45) continue;
    shown = true;
    const u = t - K.t0;
    const inP = clamp(u / 0.42);
    // スライドイン + スケールアップ + モーションブラー + オーバーシュート
    const sIn = u < 0.24 ? lerp(1.9, 1.06, ease.outExpo(u / 0.24)) : lerp(1.06, 1.0, ease.inOutSine(clamp((u - 0.24) / 0.3)));
    const x = lerp(260, 0, ease.outExpo(clamp(u / 0.3)));
    const blur = lerp(22, 0, ease.outCubic(clamp(u / 0.26)));
    const out = smooth(K.t1, K.t1 + 0.4, t);
    const scale = sIn * (1 + 0.025 * (t - K.t0)) * lerp(1, 0.6, ease.inCubic(out));
    ui.kw.style.opacity = Math.min(1, inP * 3) * (1 - out);
    ui.kw.style.transform = `translate(calc(-50% + ${x}px), -50%) scale(${scale})`;
    ui.kwText.style.filter = `blur(${blur + out * 10}px)`;
    ui.kwText.textContent = K.text;
    ui.kw.className = K.color || '';
    if (K.size) ui.kwText.style.fontSize = K.size + 'px'; else ui.kwText.style.fontSize = '';
    const pulse = 1 + 0.12 * Math.exp(-u * 3) + 0.04 * Math.sin(u * 5);
    ui.kwGlow.style.opacity = clamp(u / 0.2) * (1 - out) * 0.9 * pulse;
    ui.kw.style.top = (K.y || 46) + '%';
  }
  if (!shown) ui.kw.style.opacity = 0;

  // 凡例 / 注記
  for (const [el, spec] of [[ui.legend, TL.legend], [ui.caption, TL.caption]]) {
    if (!spec) { el.style.opacity = 0; continue; }
    const a = smooth(spec.t0, spec.t0 + 0.3, t) * (1 - smooth(spec.t1, spec.t1 + 0.3, t));
    el.style.opacity = a; el.style.transform = `translate(-50%, ${lerp(-14, 0, ease.outCubic(clamp((t - spec.t0) / 0.4)))}px)`;
  }
  ui.topshade.style.opacity = TL.topShade ? env(TL.topShade, t) : 0;
  if (NARR.speaker && TL.voiceCredit) ui.vcredit.style.opacity = smooth(TL.voiceCredit.t0, TL.voiceCredit.t0 + 0.3, t) * (1 - smooth(TL.voiceCredit.t1, TL.voiceCredit.t1 + 0.3, t));
  // 章タイトル (長尺用)
  if (TL.chapters) {
    let shownC = false;
    for (const C of TL.chapters) {
      if (t < C.t0 || t > C.t1 + 0.6) continue;
      shownC = true;
      const a = smooth(C.t0, C.t0 + 0.45, t) * (1 - smooth(C.t1, C.t1 + 0.5, t));
      const u = clamp((t - C.t0) / 0.8);
      ui.chapter.style.opacity = a;
      ui.chapter.querySelector('.num').textContent = C.num;
      ui.chapter.querySelector('.ttl').textContent = C.title;
      ui.chapter.querySelector('.ttl').style.transform = `scale(${lerp(1.12, 1, ease.outExpo(u)) * (1 + 0.01 * (t - C.t0))})`;
      ui.chapter.querySelector('.ttl').style.filter = `blur(${lerp(10, 0, ease.outCubic(u))}px)`;
      ui.chapter.querySelector('.bar').style.width = lerp(0, 900, ease.outCubic(clamp((t - C.t0 - 0.2) / 0.8))) + 'px';
    }
    if (!shownC) ui.chapter.style.opacity = 0;
  }
  if (TL.pictoChapters) ui.chapter.style.opacity = 0;   // 章題は看板 (picto) で描く
  // 黒ワイプ
  const wu = TL.wipe ? clamp((t - TL.wipe.t0) / TL.wipe.dur) : 0;
  ui.wipe.style.transform = `translateX(${lerp(115, -15, ease.inOutCubic(wu))}%) skewX(-12deg)`;
  ui.wipe.style.opacity = wu > 0 ? 1 : 0;
}

window.renderFrame = function (f, sub = 0) {
  const t = (f + sub) / TL.fps;
  // ピクトグラムの全画面コント: 3D 地図は描かずに 2D だけで完結させる
  if (TL.picto && TL.picto.active(t)) {
    ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalCompositeOperation = 'source-over'; ctx.globalAlpha = 1; ctx.filter = 'none';
    ctx.clearRect(0, 0, W, H); TL.picto.draw(ctx, t);
    ui.vignette.style.opacity = 0; ui.flash.style.opacity = 0; setUI(t); ui.kw.style.opacity = 0;
    return true;
  }
  ui.vignette.style.opacity = 1;
  if (TL.mapFilter) glCanvas.style.filter = TL.mapFilter(t);
  const c = camState(t);
  applyCamera(c);
  const ppu = pxPerUnit(c);

  // 地図グレード (キーワード時に暗くする等)
  map.uniforms.uBright.value = env(TL.mapBright, t);
  // 海面水温レイヤー
  if (sst) {
  sst.u.opacity.value = env(TL.sst.opacity, t);
  sst.u.front.value = env(TL.sst.front, t);
  sst.u.gain.value = env(TL.sst.gain, t);
  sst.u.frontGlow.value = env(TL.sst.frontGlow, t);
  sst.u.time.value = t;
  sst.mesh.visible = sst.u.opacity.value > 0.001;
  }
  // 震源レイヤー
  for (const q of qLayers) {
    const Q = q.spec;
    q.u.uTime.value = t; q.u.uFade.value = env(Q.opacity, t);
    q.u.uPx.value = Q.px ? clamp(ppu / Q.px[0], Q.px[1], Q.px[2]) : 1;
    q.pts.visible = q.u.uFade.value > 0.001;
  }
  // ベルトコンベア: 出現ポップ + ベルトの移動距離 (速度エンベロープを数値積分)
  if (conv) {
    const C = TL.conveyor;
    const k = popScale(t, C.popIn, 0.34) * (1 - (C.popOut ? ease.inBack(clamp((t - C.popOut) / 0.3)) : 0));
    conv.body.scale.setScalar(Math.max(1e-4, k)); conv.root.visible = k > 0.001;
    conv.setTravel(travelAt(t));
  }
  if (slab) {
    const S = TL.slab;
    const k = popScale(t, S.popIn, 0.34) * (1 - (S.popOut ? ease.inBack(clamp((t - S.popOut) / 0.3)) : 0));
    slab.body.scale.setScalar(Math.max(1e-4, k)); slab.root.visible = k > 0.001;
    slab.setBend(bendAt(t, S));
  }

  // デカール
  for (const d of decals) {
    const D = d.spec, k = track(D.keys, t);
    d.mesh.position.set(lonX(k.lon), D.y ?? 0.08, -mercY(k.lat));
    d.mesh.scale.set(k.w, 1, k.d);
    d.mesh.rotation.y = k.rot || 0;
    d.u.opacity.value = env(D.opacity, t);
    d.u.time.value = t;
    d.mesh.visible = d.u.opacity.value > 0.001;
  }

  // 扇風機: 出現/退場スケール, ビルボード的な傾き, 回転
  const F = TL.fan;
  if (F) {
  let s = popScale(t, F.popIn, 0.34);
  if (t > F.popOut) s *= 1 - ease.inBack(clamp((t - F.popOut) / 0.3));
  fan.body.scale.setScalar(Math.max(1e-4, s));
  fan.root.visible = s > 0.001;
  fan.shadow.u.opacity.value = 0.55 * clamp(s);
  const tilt = THREE.MathUtils.degToRad(Math.max(0, F.viewPitch - c.pitch));
  fan.root.rotation.set(0, 0, 0);
  fan.root.rotateX(-tilt);
  fan.root.rotateY(THREE.MathUtils.degToRad(F.yaw));
  // 故障時の振動 + 首のガタつき
  const brk = smooth(F.breakAt, F.breakAt + 0.05, t) * (1 - smooth(F.breakAt + 0.6, F.breakAt + 1.6, t));
  fan.head.rotation.y = noise1(t * 40, 5) * 0.06 * brk;
  fan.head.rotation.x = -0.1 + noise1(t * 37, 9) * 0.04 * brk + 0.12 * smooth(F.breakAt + 0.3, F.breakAt + 1.8, t);
  const rps = env(F.rps, t);
  fan.setSpin(spinAt(t), rps);
  // LED: 青 → 故障後は赤く点滅
  const broken = t > F.breakAt;
  const blink = Math.floor(t * 6) % 2 === 0;
  fan.led.material.emissive.set(broken ? (blink ? '#ff2020' : '#300000') : '#38BDF8');
  }

  // 雲 (ポップイン + ゆっくり漂う)
  for (const { g, C } of clouds) {
    const k = popScale(t, C.t0, 0.36);
    g.visible = k > 0.001;
    g.scale.setScalar(Math.max(1e-4, k * C.size));
    g.position.x = lonX(C.lon) + Math.sin(t * 0.8 + C.seed) * 0.3;
    g.position.y = C.h + Math.sin(t * 1.3 + C.seed) * 0.15;
  }

  API.cam = c;
  for (const { o, P } of props) P.update?.(o, t, API);

  renderer.render(scene, camera);

  // ---- 2D オーバーレイ ----
  ctx.clearRect(0, 0, W, H); gctx.clearRect(0, 0, W, H);
  ctx.globalCompositeOperation = 'source-over'; gctx.globalCompositeOperation = 'lighter';
  for (const S of streams) {
    const st = env(S.spec.strength, t);
    FX.drawStreams(ctx, gctx, S, proj, t, st, S.spec.h ?? 0.6);
  }
  for (const U of TL.upwelling || []) FX.drawUpwelling(ctx, gctx, (x, y, z) => proj(x, y, z), t, U);
  for (const R of TL.rain || []) FX.drawRain(ctx, proj, t, R);
  for (const Hh of TL.heat || []) FX.drawHeat(ctx, gctx, proj, t, Hh);
  // プレート境界・地震波
  if (QD) for (const B of TL.boundaries || []) FX.drawBoundaries(ctx, gctx, proj, t, B, QD.boundaries.filter(B.filter));
  for (const Sh of TL.shocks || []) FX.drawShock(ctx, gctx, proj, t, Sh);
  // 電流・火花・煙 (扇風機のモーター位置から)
  const sp = fan ? projObj(fan.sparkAnchor) : proj(0, 0, 0);
  const fxScale = clamp(ppu / 24, 0.5, 1.5);
  for (const Sm of TL.smoke || []) FX.drawSmoke(ctx, sp, t, Sm, fxScale);
  let flash = 0;
  ctx.globalCompositeOperation = 'lighter';
  for (const E of TL.electric || []) flash = Math.max(flash, FX.drawElectric(ctx, gctx, sp, t, E, fxScale));
  for (const Sp of TL.sparks || []) FX.drawSparks(ctx, gctx, sp, t, Sp, fxScale);
  ctx.globalCompositeOperation = 'source-over';
  // 発光レイヤーを合成 (ソフトブルーム)
  ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.filter = 'blur(7px)'; ctx.drawImage(glowCanvas, 0, 0); ctx.filter = 'blur(18px)'; ctx.globalAlpha = 0.8; ctx.drawImage(glowCanvas, 0, 0); ctx.restore();
  if (TL.overlays) { // テーマ固有の 2D 描画 (発光は専用に合成)
    gctx.clearRect(0, 0, W, H);
    for (const O of TL.overlays) O(ctx, gctx, t, API, props);
    ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.filter = 'blur(7px)'; ctx.drawImage(glowCanvas, 0, 0); ctx.filter = 'blur(16px)'; ctx.globalAlpha = 0.7; ctx.drawImage(glowCanvas, 0, 0); ctx.restore();
  }
  for (const E of TL.ellipses || []) FX.drawEllipse(ctx, proj, t, E);
  for (const L of TL.labels || []) {
    const p = L.follow === 'fan' ? projObj(fan.frontAnchor) : L.xz ? proj(L.xz[0], L.h ?? 0.5, L.xz[1]) : proj(lonX(L.lon), L.h ?? 0.5, -mercY(L.lat));
    FX.drawLabel(ctx, p, t, L);
  }
  if (TL.picto) TL.picto.drawMap(ctx, t, API);
  if (TL.flash) flash = Math.max(flash, env(TL.flash, t));
  ui.flash.style.opacity = flash * 0.35;
  setUI(t);
  return true;
};

// 動きの速い区間はサブフレームを重ねてモーションブラーを付ける (レンダラ側で平均)
window.motionSamples = function (f) {
  const t = f / TL.fps, dt = 1 / TL.fps;
  if (TL.picto && TL.picto.active(t)) return TL.picto.motion(t);
  const a = camState(t), b = camState(t + dt);
  const zoom = Math.abs(Math.log(b.w / a.w)) * W;      // ズーム時の画面端の移動量 (px 相当)
  const pan = Math.hypot(lonX(b.lon) - lonX(a.lon), mercY(b.lat) - mercY(a.lat)) / a.w * W;
  const v = Math.max(zoom * 0.5, pan);
  if (v > 26) return 6; if (v > 12) return 4; if (v > 6) return 2; return 1;
};
window.getTimeline = () => ({ duration: TL.duration, fps: TL.fps, sfx: TL.sfx, narration: NARR, credits: TL.credits,
  fanRps: TL.fan?.rps || TL.hum || [[0, 0], [TL.duration, 0]], wind: TL.windSound || TL.streams?.[0]?.strength || [[0, 0], [TL.duration, 0]],
  music: TL.music || {}, stats: QD?.stats, chapters: TL.chapters || [] });

init().catch(e => { console.error(e); window.INIT_ERROR = String(e.stack || e); });
