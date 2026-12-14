// テーマ: エルニーニョ現象はなぜ起きるのか (20 秒)
// すべての演出はこのファイルのデータで決まる。別テーマはこのファイルと script.json を差し替える。
// 座標は [経度, 緯度] (西経は負)。時間は秒。
import { mercY, lonX } from '../../src/engine/util.js';

const P = (lon, lat) => [lonX(lon), -mercY(lat)]; // 地表 [x, z]

export function buildTimeline(narr) {
  const fanAt = [-78.6, -3.2];
  const T = {
    duration: 20.0,
    fps: 60,

    // ---------------- カメラ ----------------
    // lon/lat: 注視点, w: 画面幅に映る経度幅 (度), pitch: 俯角 (0 = 真上から)
    camera: {
      keys: [
        { t: 0.00, v: { lon: -99, lat: 42, w: 26, pitch: 8 } },
        { t: 0.10, v: { lon: -99, lat: 41.6, w: 25.4, pitch: 8 }, ease: 'linear' },
        { t: 1.00, v: { lon: -91, lat: 6, w: 112, pitch: 12 }, ease: 'premium' },       // 北米から急速ズームアウト
        { t: 3.00, v: { lon: -92, lat: 5, w: 107, pitch: 12 }, ease: 'inOutSine' },     // 微細なプッシュイン
        { t: 4.35, v: { lon: -117, lat: 1, w: 116, pitch: 14 }, ease: 'premium' },      // 風を追って西へパン
        { t: 6.00, v: { lon: -119, lat: 1, w: 112, pitch: 14 }, ease: 'inOutSine' },
        { t: 6.62, v: { lon: -81, lat: 3.5, w: 46, pitch: 34 }, ease: 'outExpo' },       // 扇風機へ高速接近
        { t: 8.90, v: { lon: -80.6, lat: 3.2, w: 41, pitch: 36 }, ease: 'inOutSine' },
        { t: 9.75, v: { lon: -128, lat: 2, w: 132, pitch: 16 }, ease: 'premium' },        // 太平洋へ引き
        { t: 12.90, v: { lon: -127, lat: 2, w: 124, pitch: 17 }, ease: 'inOutSine' },
        { t: 13.45, v: { lon: -140, lat: 10, w: 176, pitch: 22 }, ease: 'outExpo' },      // 高速ズームアウト
        { t: 15.90, v: { lon: -141, lat: 10, w: 168, pitch: 22 }, ease: 'inOutSine' },
        { t: 16.75, v: { lon: -156, lat: 2, w: 186, pitch: 14 }, ease: 'premium' },       // 世界地図へ
        { t: 20.00, v: { lon: -155, lat: 2, w: 178, pitch: 16 }, ease: 'inOutSine' },
      ],
      shakes: [
        { t: 6.97, dur: 0.18, amp: 0.018 },
        { t: 7.72, dur: 0.12, amp: 0.01 },
        { t: 13.27, dur: 0.15, amp: 0.005 },
      ],
    },
    topShade: [[0, 0], [9.2, 0], [9.5, 1]],
    mapBright: [[0, 0.98], [12.95, 0.98], [13.3, 0.78, 'outCubic'], [15.7, 0.8], [16.4, 0.96]],

    // ---------------- 扇風機 (貿易風のメタファー) ----------------
    fan: {
      at: fanAt, size: 24, yaw: -58, viewPitch: 62, popIn: 0.95, popOut: 15.85, breakAt: 6.97,
      // 回転速度 (rev/s)
      rps: [[0, 0], [2.95, 0], [3.6, 13, 'inCubic'], [6.97, 13], [7.08, 8.5, 'outCubic'], [7.55, 7.2], [7.75, 4.2, 'outCubic'], [8.8, 0.25, 'outCubic'], [9.4, 0]],
    },

    // ---------------- 風・海流の流線 ----------------
    streams: [
      { // 貿易風 (東 → 西)
        seed: 11, count: 40, x0: lonX(-89), dir: -1, y0: mercY(-1), spreadY: 15, spreadX: 3, length: 100, wave: 1.4, converge: 0.35,
        speed: 0.5, stagger: 0.5, t0: 3.1, h: 3.5, particles: 70,
        strength: [[0, 0], [3.15, 0], [3.85, 1, 'outCubic'], [6.97, 1], [7.3, 0.55, 'outCubic'], [8.6, 0.1, 'outCubic'], [9.4, 0]],
      },
      { // 暖水の東進 (ケルビン波のイメージ) — 模式表現
        seed: 23, count: 22, x0: lonX(-190), dir: 1, y0: mercY(0), spreadY: 8, spreadX: 6, length: 95, wave: 0.8, converge: 0.1,
        speed: 0.42, stagger: 0.4, t0: 9.35, h: 0.8, particles: 30, color: [255, 214, 160], particleColor: [255, 190, 120], widthScale: 0.9,
        strength: [[0, 0], [9.35, 0], [9.9, 0.85, 'outCubic'], [12.2, 0.85], [12.9, 0, 'inOutSine']],
      },
    ],

    // ---------------- 地表デカール (模式的な暖水・冷水・乾燥) ----------------
    decals: [
      { kind: 'warm', colA: '#FF7A2A', colB: '#FFD447', seed: 2, blending: 'normal',
        keys: [{ t: 3.3, v: { lon: -128, lat: 1, w: 36, d: 15, rot: 0 } }, { t: 6.1, v: { lon: -176, lat: 2, w: 62, d: 19, rot: 0 }, ease: 'inOutSine' }],
        opacity: [[3.3, 0], [3.9, 0.82], [5.9, 0.82], [6.4, 0]] },
      { kind: 'cold', colA: '#1E6FFF', colB: '#8FE6FF', seed: 5, blending: 'add',
        keys: [{ t: 4.2, v: { lon: -82.8, lat: -7.5, w: 8, d: 26, rot: -0.38 } }, { t: 6.2, v: { lon: -83.2, lat: -7.5, w: 10, d: 30, rot: -0.38 } }],
        opacity: [[4.25, 0], [4.75, 0.85], [5.95, 0.85], [6.45, 0]] },
      // 世界の天候: 乾燥・干ばつ (地割れ + 赤橙の発光)
      { kind: 'dry', colA: '#FF4D21', colB: '#FFB347', seed: 7, keys: [{ t: 0, v: { lon: 134, lat: -4, w: 22, d: 17, rot: 0.1 } }],
        opacity: [[17.25, 0], [17.55, 0.85, 'outCubic'], [19.6, 0.85]] },
      { kind: 'dry', colA: '#FF4D21', colB: '#FFB347', seed: 9, keys: [{ t: 0, v: { lon: 145, lat: -25, w: 30, d: 24, rot: -0.2 } }],
        opacity: [[17.6, 0], [17.9, 0.85, 'outCubic'], [19.6, 0.85]] },
    ],

    // ---------------- 海面水温 (NOAA OISST 2015年11月の実測平年差) ----------------
    sst: {
      opacity: [[0, 0], [9.0, 0], [9.35, 1], [15.9, 1], [16.6, 0.32]],
      front: [[0, -205], [9.1, -205], [12.3, -70, 'inOutSine']],       // 暖水域が東へ広がるリビール
      gain: [[0, 0.5], [9.1, 0.5], [12.5, 1.0, 'inOutSine']],          // 0.5 → 1.0 倍 (最終状態が実測値)
      frontGlow: [[0, 0], [9.2, 0], [9.5, 1], [12.0, 1], [12.7, 0]],
    },

    // ---------------- 2D エフェクト ----------------
    upwelling: [{ t0: 4.45, t1: 5.95, rings: 3, radius: 4.5, points: [P(-81.8, -4.5), P(-79.6, -9.5), P(-77.0, -13.5)] }],
    electric: [{ t0: 6.95, dur: 0.6, seed: 3 }, { t0: 7.70, dur: 0.38, seed: 9 }, { t0: 8.15, dur: 0.18, seed: 15 }],
    sparks: [{ t0: 6.97, count: 80, seed: 5 }, { t0: 7.72, count: 50, seed: 8 }],
    smoke: [{ t0: 7.1, dur: 1.9, count: 16, seed: 4, alpha: 1 }],
    ellipses: [{ cx: lonX(-127), cy: mercY(-1), rx: 54, ry: 15.5, rot: 0.04, start: -2.75, t0: 10.95, draw: 0.5, t1: 12.95, seed: 3, width: 8 }],
    clouds: [
      { lon: -92, lat: -4, h: 9, size: 13, seed: 3, t0: 16.6, dark: 0.35 },
      { lon: -97, lat: 30, h: 9, size: 13, seed: 8, t0: 16.95, dark: 0.15 },
    ],
    rain: [
      { ...xz(-92, -4), w: 19, d: 9, top: 7.5, count: 70, seed: 3, t0: 16.75 },
      { ...xz(-97, 30), w: 19, d: 9, top: 7.5, count: 70, seed: 8, t0: 17.1 },
    ],
    heat: [
      { ...xz(134, -4), w: 15, d: 12, height: 11, count: 10, seed: 2, t0: 17.25 },
      { ...xz(145, -25), w: 18, d: 12, height: 11, count: 9, seed: 5, t0: 17.6 },
    ],

    // ---------------- 地名・補足ラベル (水色) ----------------
    labels: [
      { text: '南アメリカ', lon: -60, lat: -15, t0: 1.45, t1: 2.95 },
      { text: '太平洋', lon: -128, lat: -20, t0: 1.8, t1: 2.95 },
      { text: '貿易風', lon: -110, lat: 9.5, t0: 3.6, t1: 6.0, size: 46 },
      { text: '暖かい海水', lon: -150, lat: 10.5, t0: 4.05, t1: 6.0 },
      { text: '冷たい海水', lon: -94, lat: -15, t0: 4.6, t1: 6.0, size: 38 },
      { text: '中部〜東部の太平洋', lon: -127, lat: 21, t0: 11.4, t1: 12.95, size: 44 },
      { text: '大雨', lon: -92, lat: -16, t0: 16.8, t1: 19.5, size: 50 },
      { text: '多雨', lon: -97, lat: 20, t0: 17.15, t1: 19.5, size: 50 },
      { text: '干ばつ', lon: 134, lat: -14, t0: 17.4, t1: 19.5, size: 50 },
      { text: '干ばつ', lon: 147, lat: -38, t0: 17.75, t1: 19.5, size: 50 },
    ],

    keywords: [{ text: 'エルニーニョ', t0: 13.25, t1: 15.75, y: 45 }],
    legend: { t0: 9.45, t1: 12.95 },
    caption: { t0: 16.5, t1: 19.45, html: 'エルニーニョ時に起こりやすい天候の傾向<small>※季節・年によって現れ方は異なります（NOAA / 気象庁の解説より）</small>' },
    wipe: { t0: 19.52, dur: 0.42 },
    voiceCredit: { t0: 16.5, t1: 19.45 },   // 音声クレジット表記 (VOICEVOX 利用規約)

    // ---------------- 効果音キュー (秒, 名前, 音量 dB) ----------------
    sfx: [
      [0.0, 'whoosh_big', -4], [0.02, 'sub_hit', -8],
      [0.95, 'pop', -5], [1.45, 'blip', -12], [1.8, 'blip', -13],
      [2.95, 'motor_start', -9], [3.15, 'wind', -8], [3.6, 'blip', -12], [3.35, 'whoosh', -12],
      [4.05, 'blip', -13], [4.45, 'air_rumble', -9], [4.6, 'blip', -13],
      [6.0, 'whoosh', -5],
      [6.95, 'zap', -4], [6.97, 'sparks', -6], [6.97, 'impact_small', -8], [6.97, 'motor_stop', -7],
      [7.70, 'zap', -8], [7.72, 'sparks', -9], [8.15, 'zap', -14],
      [8.9, 'whoosh', -7], [9.35, 'riser', -11], [9.45, 'blip', -12],
      [10.95, 'scribble', -10], [11.4, 'blip', -12],
      [12.9, 'whoosh_big', -5], [13.25, 'impact', -3], [13.27, 'shimmer', -10],
      [15.85, 'pop_out', -10], [15.95, 'whoosh', -7],
      [16.6, 'pop', -8], [16.75, 'rain', -12], [16.95, 'pop', -9], [17.25, 'pop', -9], [17.6, 'pop', -9],
      [16.5, 'blip', -13],
      [19.5, 'whoosh_big', -5], [19.86, 'sub_hit', -6],
    ],
    // BGM の構成 (秒): 故障でテープストップ → ビルド → キーワードで最大 → ワイプで終止
    music: { bpm: 120, key: 'A', breakAt: 6.97, rebuild: 9.0, hit: 13.25, calm: 16.0, end: 19.86 },
    credits: [],
  };
  return T;
}

function xz(lon, lat) { const [x, z] = [lonX(lon), -mercY(lat)]; return { x, z }; }
