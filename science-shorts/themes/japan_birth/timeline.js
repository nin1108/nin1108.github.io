// テーマ: 日本列島の誕生 (横 1920x1080 / 30fps / 約 4分45秒)
// 演出はすべてナレーションの発話時刻 (build/japan_birth/narration.json) に合わせて配置する。
import { mercY, lonX } from '../../src/engine/util.js';
import { createConveyor } from '../../src/engine/conveyor.js';

const J = async f => (await fetch(new URL('../../assets/build/' + f, import.meta.url))).json();
const META = await J('japan_meta.json');
const MAPMETA = await J('map_meta.json');
const GPS = await J('japan_gps.json');
const QK = await J('quakes.json');

const D2R = Math.PI / 180;
const P = (lon, lat) => [lonX(lon), -mercY(lat)];              // 地表のワールド座標 [x, z]

// ---- 観音開き (模式図): 現在の位置 k=0 → 大陸側に戻した位置 k=1 ----
// 西日本: 北九州付近を軸に反時計回りへ 40° 戻す / 東日本: 北海道北部を軸に時計回りへ 30° 戻す
const DOOR = {
  // 回転量・移動量は、西日本・東日本が互いにも大陸とも重ならず、大陸の海岸に寄り添う値を数値探索で決めた
  sw: { pivot: P(129.7, 33.9), rot: 40, shift: [-0.4, 1.2] },
  ne: { pivot: P(141.8, 44.6), rot: -35, shift: [-1.5, -2.0] },
};
function doorXZ(x, z, b, k) { // ワールド座標の点を、ブロック b の変換 (戻し量 k) で移す
  const d = DOOR[b], a = d.rot * k * D2R, c = Math.cos(a), s = Math.sin(a);
  const dx = x - d.pivot[0], dz = z - d.pivot[1];
  // Y 軸まわり回転 (上から見て反時計回りが正): x' = x cos + z sin, z' = -x sin + z cos
  return [d.pivot[0] + dx * c + dz * s + d.shift[0] * k, d.pivot[1] - dx * s + dz * c + d.shift[1] * k];
}
function undoorXZ(x, z, b, k) { // doorXZ の逆変換
  const d = DOOR[b], a = -d.rot * k * D2R, c = Math.cos(a), s = Math.sin(a);
  const dx = x - d.shift[0] * k - d.pivot[0], dz = z - d.shift[1] * k - d.pivot[1];
  return [d.pivot[0] + dx * c + dz * s, d.pivot[1] - dx * s + dz * c];
}
const invLat = y => (2 * Math.atan(Math.exp(y * D2R)) - Math.PI / 2) / D2R;
const COAST = { // 日本海側の海岸線 (裂け目・拡大軸の描画用)
  sw: [[130.0, 33.95], [131.0, 34.45], [132.4, 35.4], [133.5, 35.55], [134.5, 35.65], [135.5, 35.7], [136.1, 36.1], [136.7, 37.2], [137.3, 37.45], [137.85, 37.05]],
  ne: [[138.3, 37.8], [139.0, 38.05], [139.6, 38.7], [139.9, 39.6], [140.0, 40.4], [140.05, 41.2], [140.1, 41.6], [140.2, 42.5], [141.2, 43.2], [141.45, 43.9], [141.7, 44.5], [141.9, 45.3]],
};

export function buildTimeline(narr) {
  const L = Object.fromEntries(narr.lines.map(l => [l.id, l]));
  const S = id => L[id].start, E = id => L[id].start + L[id].dur;
  const subAt = txt => { for (const l of narr.lines) for (const s of l.subs) if (s.text === txt) return s.start; throw new Error(txt); };
  const ch = n => narr.lines.find(l => l.chapter === n).start;   // 章の最初の行の開始時刻
  const CH = [1, 2, 3, 4, 5, 6].map(ch);
  const titleAt = n => CH[n - 1] - 6.6;                            // 章タイトルの表示開始
  const DUR = narr.duration;

  // ---------------- 観音開きの戻し量 (西 / 東) ----------------
  const kSW = [[0, 0], [S('o2') - 0.2, 0], [S('o2') + 1.9, 1, 'inOutCubic'], [S('o3') + 0.4, 1], [S('o3') + 5.0, 0, 'inOutCubic'],
    [titleAt(1) + 1.0, 0], [titleAt(1) + 3.0, 1, 'inOutCubic'], [S('c1e') - 0.8, 1], [S('c1e') + 0.6, 0, 'inOutCubic'],
    [S('c2a') + 0.3, 0], [S('c2a') + 2.2, 1, 'inOutCubic'], [S('c2c'), 1], [E('c2c'), 0.72, 'inOutSine'], [S('c2d') + 0.6, 0.72], [E('c2d') + 0.2, 0, 'inOutSine']];
  const kNE = [[0, 0], [S('o2') - 0.1, 0], [S('o2') + 2.0, 1, 'inOutCubic'], [S('o3') + 0.6, 1], [S('o3') + 5.2, 0, 'inOutCubic'],
    [titleAt(1) + 1.0, 0], [titleAt(1) + 3.0, 1, 'inOutCubic'], [S('c1e') - 0.8, 1], [S('c1e') + 0.6, 0, 'inOutCubic'],
    [S('c2a') + 0.3, 0], [S('c2a') + 2.2, 1, 'inOutCubic'], [S('c2c'), 1], [E('c2c'), 0.75, 'inOutSine'], [S('c2e'), 0.75], [E('c2e') - 1.0, 0, 'inOutSine']];
  const doorsOn = [[0, 0], [S('o2') - 0.6, 0], [S('o2') - 0.3, 1], [S('c3a') - 6, 1], [S('c3a') - 5.5, 0]];

  // ---------------- 第4・5章: 地形の隆起と海面 ----------------
  const uplift = [[0, 0], [S('c4c') - 0.2, 0], [E('c4c') + 0.5, 1, 'inOutCubic'], [S('c5a') - 1, 1], [S('c5a') + 1, 0.45, 'inOutSine'], [E('c5e') + 2, 0.45], [S('c6a') - 3, 0]];
  const submerge = [[0, 0], [S('c4a') - 0.3, 0], [S('c4a') + 0.8, 1], [S('c4c') - 0.2, 1], [E('c4c') + 0.3, 0, 'inOutSine']];
  const seaLevel = [[0, 0], [S('c5b') + 0.3, 0], [E('c5b') + 0.6, -120, 'inOutSine'], [S('c5e') + 0.5, -120], [E('c5e') - 0.3, 0, 'inOutSine']];
  const terrainOn = [[0, 0], [S('c4a') - 3, 0], [S('c4a') - 2.5, 1], [S('c6a') - 2.5, 1], [S('c6a') - 2, 0]];

  // ---------------- 第1章: ベルトコンベア (海のプレート) の位置: 戻した西日本の太平洋側 ----------------
  const [cx, cz] = doorXZ(...P(134.6, 31.3), 'sw', 1);
  const [lx, lz] = doorXZ(...P(133.8, 33.4), 'sw', 1);
  const yawC = Math.atan2(-(lz - cz), lx - cx) / D2R;     // +x を陸の方向へ
  const conveyorPos = [cx + (lx - cx) * 0.05, cz + (lz - cz) * 0.05];
  const convLon = (lx + cx) / 2 + 360, convLat = invLat(-(lz + cz) / 2);   // カメラの注視点 (コンベアと陸の間)

  // ---------------- カメラ ----------------
  const K = (t, lon, lat, w, pitch, ease = 'premium') => ({ t, v: { lon, lat, w, pitch }, ease });
  const keys = [
    K(0, 136.5, 37.5, 110, 8), K(0.4, 136.5, 37.4, 104, 9, 'inOutSine'), K(2.9, 137.2, 37.6, 34, 18, 'inOutCubic'),     // 宇宙から日本へ (なめらかに加速・減速)
    K(S('o2') - 0.3, 137.0, 37.8, 32, 18, 'inOutSine'), K(S('o2') + 2.2, 134.5, 39.5, 38, 18), K(S('o3') + 5.2, 137.2, 37.6, 34, 20, 'inOutCubic'),
    K(E('o4') + 1.0, 137.2, 37.5, 32, 22, 'inOutSine'),
    // 第1章: 大陸の縁 → 付加体
    K(titleAt(1) + 3.2, 132.5, 38.5, 30, 24, 'inOutCubic'), K(S('c1b') - 0.3, 132.3, 38.3, 28, 30, 'inOutSine'),
    K(S('c1c'), convLon, convLat + 0.6, 15, 44, 'premium'), K(E('c1d'), convLon, convLat + 0.7, 13.5, 46, 'inOutSine'),
    K(S('c1e') + 0.8, 136.5, 36.4, 24, 22, 'premium'), K(E('c1f') + 2, 136.5, 36.2, 22.5, 24, 'inOutSine'),
    // 第2章: 日本海が開く
    K(S('c2a') + 0.2, 134.5, 39.8, 36, 16, 'inOutCubic'), K(S('c2c'), 134.4, 39.6, 33, 18, 'inOutSine'),
    K(S('c2d') + 0.3, 133.5, 36.6, 24, 20, 'premium'), K(E('c2d'), 133.8, 36.8, 23, 21, 'inOutSine'),
    K(S('c2e') + 0.3, 137.0, 39.6, 34, 18, 'premium'), K(E('c2e'), 137.0, 39.5, 33, 18, 'inOutSine'),
    K(S('c2f') + 0.3, 138.6, 36.3, 10, 40, 'premium'), K(E('c2f') + 2, 138.6, 36.2, 9.4, 42, 'inOutSine'),
    // 第3章: 南からの島々
    K(titleAt(3) + 2.5, 139.3, 33.4, 14, 30, 'inOutCubic'), K(S('c3b'), 139.3, 33.4, 13, 36, 'inOutSine'),
    K(S('c3c') - 0.6, 139.1, 34.7, 8.5, 40, 'premium'), K(E('c3e') + 2, 139.1, 34.8, 8.0, 42, 'inOutSine'),
    // 第4章: 隆起
    K(titleAt(4) + 2.5, 140.6, 38.6, 11, 40, 'inOutCubic'), K(S('c4b'), 140.6, 38.6, 10.5, 46, 'inOutSine'),
    K(S('c4c') + 0.2, 140.6, 38.6, 9.0, 56, 'premium'), K(E('c4c'), 140.7, 38.7, 8.6, 58, 'inOutSine'),
    K(S('c4d') + 2.2, 137.7, 36.4, 7.5, 58, 'premium'), K(E('c4d') + 0.5, 137.6, 36.4, 7.2, 58, 'inOutSine'),
    K(S('c4e') + 0.3, 137.5, 37.3, 22, 40, 'premium'), K(E('c4e') + 2, 137.5, 37.2, 21, 40, 'inOutSine'),
    // 第5章: 氷期の海面低下
    K(titleAt(5) + 2.5, 135.0, 37.8, 27, 24, 'inOutCubic'), K(S('c5c') + 0.3, 133.2, 34.6, 11, 34, 'premium'), K(E('c5c'), 133.0, 34.5, 10.5, 34, 'inOutSine'),
    K(S('c5d') + 0.3, 142.2, 44.5, 11, 30, 'premium'), K(E('c5d'), 142.2, 44.6, 10.5, 30, 'inOutSine'),
    K(S('c5e') + 0.5, 136.0, 37.6, 27, 22, 'premium'), K(E('c5e') + 2, 136.0, 37.6, 26, 22, 'inOutSine'),
    // 第6章: 今も動く
    K(titleAt(6) + 2.5, 137.6, 37.4, 26, 18, 'inOutCubic'), K(E('c6c'), 137.6, 37.3, 24, 20, 'inOutSine'),
    K(S('e1') + 0.2, 137.0, 37.6, 40, 14, 'premium'), K(DUR, 137.0, 37.6, 37, 16, 'inOutSine'),
  ];
  keys.sort((a, b) => a.t - b.t);

  // ---------------- 3D 小道具 ----------------
  const props = [];

  // (1) 日本を消した地図 + 西日本・東日本の切り抜き (観音開き)
  props.push({
    make: async A => {
      const { THREE } = A, tl = new THREE.TextureLoader();
      const tex = async f => { const t = await tl.loadAsync(A.BASE + 'assets/build/' + f); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; };
      const root = new THREE.Group();
      const plane = (m, map, y, order) => {
        const g = new THREE.PlaneGeometry(m.x1 - m.x0, m.y1 - m.y0).rotateX(-Math.PI / 2);
        const mat = new THREE.MeshBasicMaterial({ map, transparent: true, toneMapped: false, depthWrite: false });
        const mesh = new THREE.Mesh(g, mat); mesh.position.set((m.x0 + m.x1) / 2, y, -(m.y0 + m.y1) / 2); mesh.renderOrder = order; return mesh;
      };
      const nj = plane(META.cut.nojapan, await tex(META.cut.nojapan.file), 0.012, 2); root.add(nj);
      // 日本海の「まだ開いていない」暗がり
      const cv = document.createElement('canvas'); cv.width = cv.height = 256;
      const g2 = cv.getContext('2d'), gr = g2.createRadialGradient(128, 128, 20, 128, 128, 128);
      gr.addColorStop(0, 'rgba(4,20,30,1)'); gr.addColorStop(0.55, 'rgba(4,20,30,0.85)'); gr.addColorStop(1, 'rgba(4,20,30,0)');
      g2.fillStyle = gr; g2.fillRect(0, 0, 256, 256);
      const shTex = new THREE.CanvasTexture(cv); shTex.colorSpace = THREE.SRGBColorSpace;
      const shade = new THREE.Mesh(new THREE.PlaneGeometry(2, 2).rotateX(-Math.PI / 2),
        new THREE.MeshBasicMaterial({ map: shTex, transparent: true, opacity: 0, depthWrite: false, toneMapped: false }));
      shade.scale.set(8.5, 1, 6.0); shade.rotation.y = 0.62; shade.position.set(lonX(134.6), 0.016, -mercY(40.4)); shade.renderOrder = 3; root.add(shade);
      const blocks = {};
      for (const b of ['sw', 'ne']) {
        const m = META.cut.blocks[b];
        const pivot = new THREE.Group(); pivot.position.set(DOOR[b].pivot[0], 0.02, DOOR[b].pivot[1]);
        const mesh = plane(m, await tex(m.file), 0, 5);
        mesh.position.x -= DOOR[b].pivot[0]; mesh.position.z -= DOOR[b].pivot[1];
        const sh = plane(m, await tex(m.file.replace('.png', '_shadow.png')), -0.005, 4);
        sh.position.x -= DOOR[b].pivot[0]; sh.position.z -= DOOR[b].pivot[1];
        sh.material.opacity = 0;
        pivot.add(sh); pivot.add(mesh); root.add(pivot); blocks[b] = pivot; pivot.userData = { mesh, sh };
      }
      return { root, nj, shade, blocks };
    },
    update: (o, t, A) => {
      const on = A.env(doorsOn, t);
      const ks = { sw: A.env(kSW, t), ne: A.env(kNE, t) };
      // 両方とも元の位置にあるときは切り抜きを使わず元の地図を見せる (継ぎ目を出さない)
      o.root.visible = on > 0.001 && Math.max(ks.sw, ks.ne) > 0.0005;
      for (const b of ['sw', 'ne']) {
        const k = ks[b];
        o.blocks[b].rotation.y = DOOR[b].rot * k * D2R;
        o.blocks[b].position.set(DOOR[b].pivot[0] + DOOR[b].shift[0] * k, 0.02, DOOR[b].pivot[1] + DOOR[b].shift[1] * k);
        // 動いている間は影を落として「持ち上がった板」に見せる (影は南東へずらす)
        const moving = Math.min(1, 6 * k * (1 - k) + 0.35 * k);
        const ud = o.blocks[b].userData;
        ud.sh.material.opacity = 0.75 * moving;
        const a = -DOOR[b].rot * k * D2R, ox = 0.35 * moving, oz = 0.45 * moving;   // ワールドの南東方向をローカルへ
        ud.sh.position.x = (META.cut.blocks[b].x0 + META.cut.blocks[b].x1) / 2 - DOOR[b].pivot[0] + ox * Math.cos(a) + oz * Math.sin(a);
        ud.sh.position.z = -(META.cut.blocks[b].y0 + META.cut.blocks[b].y1) / 2 - DOOR[b].pivot[1] - ox * Math.sin(a) + oz * Math.cos(a);
      }
      o.shade.material.opacity = 0.45 * Math.pow(Math.max(ks.sw, ks.ne), 1.5);
    },
  });

  // (2) 第1章: ベルトコンベアと付加体のかたまり
  const CH1 = { t0: titleAt(1) + 3.0, t1: S('c1e') - 0.5 };
  const chunks = [];
  {
    const types = [['チャート', '#a8433a', 'box'], ['砂岩', '#c9b38b', 'box'], ['泥岩', '#6f6a63', 'box'], ['玄武岩', '#3d4a45', 'box'], ['海山', '#5b5048', 'cone']];
    const n = 16, a = S('c1b') - 0.5, b = E('c1d') - 1.2;
    for (let i = 0; i < n; i++) chunks.push({ type: types[i % types.length], t0: a + (b - a) * i / n, seed: i * 7 + 3 });
  }
  props.push({
    make: async A => {
      const { THREE } = A;
      const root = new THREE.Group();
      const conv = createConveyor({ width: 0.36 });
      conv.root.scale.setScalar(6); root.add(conv.root);
      conv.root.position.set(conveyorPos[0], 0.7, conveyorPos[1]);
      conv.root.rotation.set(0, yawC * D2R, 0); conv.body.rotation.z = -8 * D2R;
      const meshes = chunks.map((c, i) => {
        const mat = new THREE.MeshStandardMaterial({ color: c.type[1], roughness: 0.85, metalness: 0.02 });
        const geo = c.type[2] === 'cone' ? new THREE.ConeGeometry(0.05, 0.07, 24) : new THREE.BoxGeometry(0.085, 0.035 + (i % 3) * 0.008, 0.12);
        const m = new THREE.Mesh(geo, mat); m.castShadow = true; m.receiveShadow = true;
        if (c.type[2] === 'cone') { const cap = new THREE.Mesh(new THREE.ConeGeometry(0.024, 0.02, 24), new THREE.MeshStandardMaterial({ color: '#f2efe6', roughness: 0.7 })); cap.position.y = 0.03; m.add(cap); }
        conv.body.add(m); return m;
      });
      return { root, conv, meshes };
    },
    update: (o, t, A) => {
      const vis = t > CH1.t0 - 0.5 && t < CH1.t1 + 0.6;
      o.root.visible = vis; if (!vis) return;
      const k = A.popScale(t, CH1.t0, 0.4) * (1 - A.ease.inBack(A.clamp((t - CH1.t1) / 0.4)));
      o.conv.body.scale.setScalar(Math.max(1e-4, k));
      o.conv.setTravel(Math.max(0, t - CH1.t0) * 0.18);
      chunks.forEach((c, i) => {
        const m = o.meshes[i], u = (t - c.t0) / 2.6;      // ベルト上の移動 (0→1)
        if (u < 0) { m.visible = false; return; }
        m.visible = true;
        const slot = i, row = Math.floor(slot / 4), col = slot % 4;
        const sx = 0.505 - row * 0.03, sy = 0.07 + row * 0.03 + col * 0.004, sz = (col - 1.5) * 0.08;  // 付加体の積み重なり (新しいものほど海側・下)
        if (u < 1) { m.position.set(-0.45 + 0.93 * u, 0.065, ((c.seed % 5) - 2) * 0.05); m.rotation.set(0, 0, 0); }
        else {
          const v = A.ease.outCubic(A.clamp((u - 1) * 2.6));
          m.position.set(A.lerp(0.48, sx, v), A.lerp(0.065, sy, v) + Math.sin(v * Math.PI) * 0.03, A.lerp(((c.seed % 5) - 2) * 0.05, sz, v));
          m.rotation.set(0, 0, A.lerp(0, 0.5, v));
        }
      });
    },
  });

  // (3) 付加体の分布 (産総研 シームレス地質図)
  const accOn = [[0, 0], [S('c1e') + 0.4, 0], [S('c1e') + 1.4, 0.92], [E('c1f') + 2.5, 0.92], [S('c2a') - 0.5, 0]];
  props.push({
    make: async A => {
      const { THREE } = A, m = META.accretion;
      const t = await new THREE.TextureLoader().loadAsync(A.BASE + 'assets/build/' + m.file); t.colorSpace = THREE.SRGBColorSpace;
      t.magFilter = THREE.NearestFilter;
      const mesh = new THREE.Mesh(new THREE.PlaneGeometry(m.x1 - m.x0, m.y1 - m.y0).rotateX(-Math.PI / 2),
        new THREE.MeshBasicMaterial({ map: t, transparent: true, opacity: 0, depthWrite: false, toneMapped: false }));
      mesh.position.set((m.x0 + m.x1) / 2, 0.03, -(m.y0 + m.y1) / 2); mesh.renderOrder = 6;
      return { root: mesh };
    },
    update: (o, t, A) => { const a = A.env(accOn, t); o.root.visible = a > 0.001; o.root.material.opacity = a; },
  });

  // (4) 第3章: フィリピン海プレートのコンベアと火山島
  const CH3 = { t0: titleAt(3) + 2.8, t1: E('c3e') + 2.5 };
  const islandArrive = [S('c3c') + 0.2, S('c3d') + 0.6];
  props.push({
    make: async A => {
      const { THREE } = A;
      const root = new THREE.Group();
      const conv = createConveyor({ width: 0.34 });
      conv.root.scale.setScalar(5.5); root.add(conv.root);
      const [x, z] = P(139.4, 31.7);
      conv.root.position.set(x, 0.7, z); conv.root.rotation.set(0, 90 * D2R, 0); conv.body.rotation.z = -6 * D2R;
      const mkIsland = (coral) => {
        const g = new THREE.Group();
        const body = new THREE.Mesh(new THREE.ConeGeometry(0.6, 0.55, 48, 4), new THREE.MeshStandardMaterial({ color: '#5d6b45', roughness: 0.9, flatShading: false }));
        body.position.y = 0.275; body.castShadow = true; g.add(body);
        const top = new THREE.Mesh(new THREE.ConeGeometry(0.24, 0.2, 40), new THREE.MeshStandardMaterial({ color: '#6b5a4a', roughness: 0.9 }));
        top.position.y = 0.53; g.add(top);
        const crater = new THREE.Mesh(new THREE.CylinderGeometry(0.08, 0.05, 0.06, 32), new THREE.MeshStandardMaterial({ color: '#ff5a1f', emissive: '#ff3a10', emissiveIntensity: 1.6 }));
        crater.position.y = 0.62; g.add(crater);
        if (coral) { const ring = new THREE.Mesh(new THREE.TorusGeometry(0.66, 0.06, 12, 64), new THREE.MeshStandardMaterial({ color: '#f3f0e2', roughness: 0.6 })); ring.rotation.x = Math.PI / 2; ring.position.y = 0.03; g.add(ring); }
        g.scale.setScalar(1.3); root.add(g); return g;
      };
      return { root, conv, islands: [mkIsland(true), mkIsland(false)] };
    },
    update: (o, t, A) => {
      const vis = t > CH3.t0 - 0.5 && t < CH3.t1 + 0.6;
      o.root.visible = vis; if (!vis) return;
      const k = A.popScale(t, CH3.t0, 0.4) * (1 - A.ease.inBack(A.clamp((t - CH3.t1) / 0.4)));
      o.conv.body.scale.setScalar(Math.max(1e-4, k));
      o.conv.setTravel(Math.max(0, t - CH3.t0) * 0.16);
      // 島: コンベア上を北上 → 本州へ乗り上げる
      const ends = [[139.15, 35.35], [138.97, 34.95]];
      o.islands.forEach((g, i) => {
        const tA = islandArrive[i], t0 = tA - 5.0;
        const u = A.clamp((t - t0) / (tA - t0));
        const pop = A.popScale(t, t0, 0.35);
        const [x0, z0] = P(139.4, 29.9), [x1, z1] = P(139.35, 33.55), [x2, z2] = P(...ends[i]);
        let x, z, y = 0.95 + (1 - u) * 0.2;
        if (t < tA) { x = A.lerp(x0, x1, A.ease.inOutSine(u)); z = A.lerp(z0, z1, A.ease.inOutSine(u)); }
        else { const v = A.ease.outCubic(A.clamp((t - tA) / 0.6)); x = A.lerp(x1, x2, v); z = A.lerp(z1, z2, v); y = A.lerp(0.95, 0.1, v); }
        // 衝突後は地形に溶け込むように平たく
        const melt = A.clamp((t - tA - 1.2) / 1.5);
        g.position.set(x, y, z); g.scale.set(1.3 * pop, 1.3 * pop * (1 - 0.85 * melt), 1.3 * pop);
        g.visible = pop > 0.001 && melt < 0.999;
      });
    },
  });

  // (5) 第4・5章: 3D 地形 (標高・水深) — 隆起・東北の水没・氷期の海面
  props.push({
    make: async A => {
      const { THREE } = A, m = META.dem;
      const buf = await (await fetch(A.BASE + 'assets/build/' + m.file)).arrayBuffer();
      const dem = new THREE.DataTexture(new Float32Array(buf), m.w, m.h, THREE.RedFormat, THREE.FloatType);
      dem.minFilter = dem.magFilter = THREE.LinearFilter; dem.needsUpdate = true;
      const jt = MAPMETA.detail.find(d => d.file === 'map_detail_japan.jpg');
      const sat = await new THREE.TextureLoader().loadAsync(A.BASE + 'assets/build/' + jt.file); sat.colorSpace = THREE.SRGBColorSpace; sat.anisotropy = 8;
      const geo = new THREE.PlaneGeometry(m.x1 - m.x0, m.y1 - m.y0, 400, 420).rotateX(-Math.PI / 2);
      const u = {
        dem: { value: dem }, sat: { value: sat }, uUplift: { value: 0 }, uScale: { value: 1.0 / 4000 }, uSea: { value: 0 }, uSub: { value: 0 },
        uOn: { value: 0 }, texel: { value: new THREE.Vector2(1 / m.w, 1 / m.h) },
        satRect: { value: new THREE.Vector4(jt.x0, jt.x1, jt.y0, jt.y1) }, demRect: { value: new THREE.Vector4(m.x0, m.x1, m.y0, m.y1) },
        subRect: { value: new THREE.Vector4(lonX(139.0), lonX(143.0), mercY(37.0), mercY(41.8)) },
      };
      const mat = new THREE.ShaderMaterial({
        uniforms: u, transparent: true, toneMapped: false,
        vertexShader: `
          uniform sampler2D dem; uniform float uUplift, uScale; uniform vec4 demRect; uniform vec2 texel;
          varying vec2 vW; varying float vH; varying vec3 vN;
          float H(vec2 uv){ return texture2D(dem, vec2(uv.x, 1.0 - uv.y)).r; }
          void main(){
            vec4 w = modelMatrix * vec4(position, 1.0);
            vec2 uv = vec2((w.x - demRect.x) / (demRect.y - demRect.x), (-w.z - demRect.z) / (demRect.w - demRect.z));
            float h = H(uv); vH = h; vW = vec2(w.x, -w.z);
            float hx = max(H(uv + vec2(texel.x, 0.0)), 0.0) - max(H(uv - vec2(texel.x, 0.0)), 0.0);
            float hy = max(H(uv + vec2(0.0, texel.y)), 0.0) - max(H(uv - vec2(0.0, texel.y)), 0.0);
            vN = normalize(vec3(-hx * uScale * uUplift * 18.0, 1.0, hy * uScale * uUplift * 18.0));
            w.y = 0.03 + max(h, 0.0) * uScale * uUplift;
            gl_Position = projectionMatrix * viewMatrix * w;
          }`,
        fragmentShader: `
          uniform sampler2D sat; uniform vec4 satRect, subRect; uniform float uSea, uSub, uOn, uUplift;
          varying vec2 vW; varying float vH; varying vec3 vN;
          void main(){
            vec2 st = vec2((vW.x - satRect.x) / (satRect.y - satRect.x), (vW.y - satRect.z) / (satRect.w - satRect.z));
            vec3 c = texture2D(sat, st).rgb;
            // 陰影 (北西からの光) — 隆起量に応じて強調
            float sh = dot(vN, normalize(vec3(-0.6, 0.75, -0.5)));
            c *= mix(1.0, clamp(0.35 + sh * 0.95, 0.3, 1.35), uUplift);
            // 氷期: 海面より高くなった海底 = 陸地 (古い海岸平野の色)
            float exposed = step(vH, 0.0) * step(uSea, vH);
            vec3 landCol = mix(vec3(0.42, 0.45, 0.30), vec3(0.62, 0.58, 0.42), clamp(-vH / 120.0, 0.0, 1.0));
            c = mix(c, landCol, exposed * 0.92);
            float shore = exp(-pow((vH - uSea) / 6.0, 2.0)) * step(uSea, -1.0);
            c += vec3(0.6, 0.85, 1.0) * shore * 0.55;
            // 東北の水没 (模式図)
            float inSub = smoothstep(subRect.x - 0.6, subRect.x + 0.6, vW.x) * smoothstep(subRect.z - 1.2, subRect.z + 1.2, vW.y) * smoothstep(subRect.w + 0.8, subRect.w - 0.8, vW.y);
            float water = inSub * step(0.0, vH) * uSub;
            c = mix(c, vec3(0.05, 0.30, 0.40), water * 0.78);
            gl_FragColor = vec4(c, uOn);
            #include <colorspace_fragment>
          }`,
      });
      const mesh = new THREE.Mesh(geo, mat); mesh.position.set((m.x0 + m.x1) / 2, 0, -(m.y0 + m.y1) / 2); mesh.renderOrder = 7;
      return { root: mesh, u };
    },
    update: (o, t, A) => {
      const on = A.env(terrainOn, t); o.root.visible = on > 0.001;
      o.u.uOn.value = on; o.u.uUplift.value = A.env(uplift, t); o.u.uSea.value = A.env(seaLevel, t); o.u.uSub.value = A.env(submerge, t);
    },
  });

  // (6) 第4章: 東西から押す万力
  const viceT = [S('c4b') + 0.2, E('c4c') + 0.8];
  props.push({
    make: async A => {
      const { THREE } = A, root = new THREE.Group();
      const steel = new THREE.MeshStandardMaterial({ color: '#c3ccd6', metalness: 0.9, roughness: 0.28 });
      const paint = new THREE.MeshPhysicalMaterial({ color: '#2563FF', metalness: 0.3, roughness: 0.35, clearcoat: 0.6 });
      const jaws = [-1, 1].map(sgn => {
        const g = new THREE.Group();
        const jaw = new THREE.Mesh(new THREE.BoxGeometry(0.5, 1.1, 4.2), paint); jaw.position.y = 0.55; jaw.castShadow = true; g.add(jaw);
        const face = new THREE.Mesh(new THREE.BoxGeometry(0.08, 0.9, 4.0), steel); face.position.set(-sgn * 0.29, 0.55, 0); g.add(face);
        const rod = new THREE.Mesh(new THREE.CylinderGeometry(0.09, 0.09, 1.6, 24), steel); rod.rotation.z = Math.PI / 2; rod.position.set(sgn * 1.0, 0.55, 0); g.add(rod);
        root.add(g); return g;
      });
      return { root, jaws };
    },
    update: (o, t, A) => {
      const vis = t > viceT[0] - 0.2 && t < viceT[1] + 0.5; o.root.visible = vis; if (!vis) return;
      const k = A.popScale(t, viceT[0], 0.36) * (1 - A.ease.inBack(A.clamp((t - viceT[1]) / 0.35)));
      const push = A.ease.inOutSine(A.clamp((t - S('c4b') - 1.0) / (E('c4c') - S('c4b') - 1.0)));
      const [x, z] = P(140.7, 39.0);
      o.jaws.forEach((g, i) => {
        const sgn = i ? 1 : -1;
        g.position.set(x + sgn * (2.35 - 0.55 * push), 0, z); g.scale.setScalar(Math.max(1e-4, k));
      });
    },
  });

  // ---------------- 2D 描画 ----------------
  const overlays = [];
  // 第2章: 裂け目と拡大軸 (光る線)
  overlays.push((ctx, glow, t, A) => {
    const a = A.smooth(S('c2b') + 0.2, S('c2b') + 0.9, t) * (1 - A.smooth(S('c2f'), S('c2f') + 0.8, t));
    if (a <= 0) return;
    const ks = { sw: A.env(kSW, t), ne: A.env(kNE, t) };
    for (const b of ['sw', 'ne']) {
      // 拡大軸 = 戻した位置の海岸線と現在の海岸線の中間
      const pts = COAST[b].map(([lo, la]) => { const [x, z] = P(lo, la); const c = doorXZ(x, z, b, 1), m = doorXZ(x, z, b, ks[b]); return [(c[0] + m[0]) / 2, (c[1] + m[1]) / 2]; });
      ctx.beginPath(); glow.beginPath();
      pts.forEach(([x, z], i) => { const p = A.proj(x, 0.3, z); const j = (i % 2 ? 1 : -1) * 4; i ? (ctx.lineTo(p.x + j, p.y), glow.lineTo(p.x + j, p.y)) : (ctx.moveTo(p.x, p.y), glow.moveTo(p.x, p.y)); });
      ctx.strokeStyle = `rgba(255,214,150,${0.95 * a})`; ctx.lineWidth = 3; ctx.stroke();
      glow.strokeStyle = `rgba(255,90,30,${a})`; glow.lineWidth = 16; glow.stroke();
    }
  });
  // 第2章: 西日本の回転角の弧と「岩石の磁気」の方位磁針
  overlays.push((ctx, glow, t, A) => {
    const a = A.smooth(S('c2d') + 0.3, S('c2d') + 0.8, t) * (1 - A.smooth(E('c2d') + 1.5, E('c2d') + 2.2, t));
    if (a <= 0) return;
    const k = A.env(kSW, t), ang = DOOR.sw.rot * (1 - k);   // 開いた角度 (0→40)
    const c = A.proj(DOOR.sw.pivot[0], 0.3, DOOR.sw.pivot[1]);
    const ref = A.proj(...(() => { const [x, z] = doorXZ(...P(136.5, 35.4), 'sw', 1); return [x, 0.3, z]; })());
    const now = A.proj(...(() => { const [x, z] = doorXZ(...P(136.5, 35.4), 'sw', k); return [x, 0.3, z]; })());
    const r = Math.hypot(ref.x - c.x, ref.y - c.y);
    const a0 = Math.atan2(ref.y - c.y, ref.x - c.x), a1 = Math.atan2(now.y - c.y, now.x - c.x);
    ctx.save(); ctx.globalAlpha = a;
    ctx.setLineDash([10, 10]); ctx.strokeStyle = 'rgba(230,240,255,0.8)'; ctx.lineWidth = 2.5;
    ctx.beginPath(); ctx.moveTo(c.x, c.y); ctx.lineTo(ref.x, ref.y); ctx.stroke(); ctx.setLineDash([]);
    ctx.strokeStyle = '#38BDF8'; ctx.lineWidth = 4; ctx.beginPath(); ctx.moveTo(c.x, c.y); ctx.lineTo(now.x, now.y); ctx.stroke();
    ctx.strokeStyle = '#FFD447'; ctx.lineWidth = 5; ctx.beginPath(); ctx.arc(c.x, c.y, r * 0.8, Math.min(a0, a1), Math.max(a0, a1)); ctx.stroke();
    const am = (a0 + a1) / 2;
    ctx.font = '900 46px "Noto Sans JP"'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillStyle = '#FFD447';
    ctx.shadowColor = 'rgba(0,0,0,0.8)'; ctx.shadowBlur = 10;
    ctx.fillText(`約${Math.round(ang)}°`, c.x + Math.cos(am) * (r * 0.8 + 60), c.y + Math.sin(am) * (r * 0.8 + 60));
    // 方位磁針: 岩石が「できたとき (= 戻した位置)」の北を記録し、ブロックと一緒に回る
    const [mx0, mz0] = P(132.6, 34.9);
    const [bx, bz] = doorXZ(mx0, mz0, 'sw', 1);                       // できたときの位置
    const tipC = [bx, bz - 0.6];                                       // そのときの北
    const [cx2, cz2] = doorXZ(...undoorXZ(bx, bz, 'sw', 1), 'sw', k);  // 現在の位置
    const [tx2, tz2] = doorXZ(...undoorXZ(...tipC, 'sw', 1), 'sw', k);
    const m = A.proj(cx2, 0.3, cz2), tp = A.proj(tx2, 0.3, tz2), R = 46;
    const na = Math.atan2(tp.y - m.y, tp.x - m.x);
    ctx.shadowBlur = 0; ctx.fillStyle = 'rgba(2,14,24,0.75)'; ctx.beginPath(); ctx.arc(m.x, m.y, R, 0, 6.283); ctx.fill();
    ctx.strokeStyle = 'rgba(220,235,255,0.9)'; ctx.lineWidth = 3; ctx.stroke();
    ctx.save(); ctx.translate(m.x, m.y); ctx.rotate(na + Math.PI / 2);
    ctx.fillStyle = '#FF4D21'; ctx.beginPath(); ctx.moveTo(0, -R * 0.82); ctx.lineTo(9, 0); ctx.lineTo(-9, 0); ctx.closePath(); ctx.fill();
    ctx.fillStyle = '#e8eef5'; ctx.beginPath(); ctx.moveTo(0, R * 0.82); ctx.lineTo(9, 0); ctx.lineTo(-9, 0); ctx.closePath(); ctx.fill();
    ctx.restore();
    ctx.font = '700 28px "Noto Sans JP"'; ctx.fillStyle = 'rgba(160,225,255,0.95)'; ctx.shadowColor = 'rgba(0,0,0,0.85)'; ctx.shadowBlur = 8;
    ctx.fillText('岩石に残る磁気の向き', m.x, m.y + R + 30);
    ctx.restore();
  });
  // 第2章: フォッサマグナ
  const FM = [[137.87, 37.04], [138.38, 34.97], [139.15, 35.15], [140.1, 35.6], [139.6, 36.6], [138.55, 37.45]];
  overlays.push((ctx, glow, t, A) => {
    const a = A.smooth(S('c2f') + 0.6, S('c2f') + 1.4, t) * (1 - A.smooth(E('c2f') + 2.2, E('c2f') + 3.0, t));
    if (a <= 0) return;
    ctx.save(); ctx.beginPath(); glow.beginPath();
    FM.forEach(([lo, la], i) => { const [x, z] = P(lo, la); const p = A.proj(x, 0.3, z); i ? (ctx.lineTo(p.x, p.y), glow.lineTo(p.x, p.y)) : (ctx.moveTo(p.x, p.y), glow.moveTo(p.x, p.y)); });
    ctx.closePath(); glow.closePath();
    ctx.fillStyle = `rgba(255,120,40,${0.28 * a})`; ctx.fill();
    ctx.setLineDash([14, 10]); ctx.strokeStyle = `rgba(255,200,140,${0.95 * a})`; ctx.lineWidth = 4; ctx.stroke(); ctx.setLineDash([]);
    glow.strokeStyle = `rgba(255,90,30,${0.8 * a})`; glow.lineWidth = 14; glow.stroke();
    ctx.restore();
  });
  // 第4章: 押す力の矢印
  overlays.push((ctx, glow, t, A) => {
    const a = A.smooth(S('c4b') + 0.8, S('c4b') + 1.3, t) * (1 - A.smooth(E('c4c') + 0.3, E('c4c') + 0.8, t));
    if (a <= 0) return;
    for (const sgn of [-1, 1]) {
      const [x, z] = P(140.7 + sgn * 3.4, 39.0), [x2, z2] = P(140.7 + sgn * 2.75, 39.0);
      const p = A.proj(x, 1.3, z), q = A.proj(x2, 1.3, z2);
      const pulse = 0.5 + 0.5 * Math.sin(t * 6);
      ctx.save(); ctx.globalAlpha = a; ctx.strokeStyle = '#FFD447'; ctx.lineWidth = 14; ctx.lineCap = 'round';
      ctx.beginPath(); ctx.moveTo(p.x, p.y); ctx.lineTo(q.x, q.y); ctx.stroke();
      const ang = Math.atan2(q.y - p.y, q.x - p.x);
      ctx.fillStyle = '#FFD447'; ctx.beginPath(); ctx.moveTo(q.x + Math.cos(ang) * 34, q.y + Math.sin(ang) * 34);
      ctx.lineTo(q.x + Math.cos(ang + 2.4) * 30, q.y + Math.sin(ang + 2.4) * 30); ctx.lineTo(q.x + Math.cos(ang - 2.4) * 30, q.y + Math.sin(ang - 2.4) * 30); ctx.fill();
      glow.strokeStyle = `rgba(255,170,40,${0.6 + 0.4 * pulse})`; glow.lineWidth = 30; glow.beginPath(); glow.moveTo(p.x, p.y); glow.lineTo(q.x, q.y); glow.stroke();
      ctx.restore();
    }
  });
  // 第5章: 海面の深さメーター
  overlays.push((ctx, glow, t, A) => {
    const a = A.smooth(S('c5b') + 0.2, S('c5b') + 0.6, t) * (1 - A.smooth(E('c5e'), E('c5e') + 0.6, t));
    if (a <= 0) return;
    const lv = A.env(seaLevel, t);
    const X = 1640, Y0 = 250, Y1 = 640;
    ctx.save(); ctx.globalAlpha = a;
    ctx.fillStyle = 'rgba(2,14,24,0.6)'; ctx.beginPath(); ctx.roundRect(X - 70, Y0 - 90, 250, Y1 - Y0 + 150, 20); ctx.fill();
    ctx.font = '700 28px "Noto Sans JP"'; ctx.fillStyle = '#dff4ff'; ctx.textAlign = 'center'; ctx.fillText('海面の高さ', X + 55, Y0 - 45);
    ctx.fillStyle = 'rgba(56,189,248,0.25)'; ctx.fillRect(X, Y0, 30, Y1 - Y0);
    const yv = v => Y0 + (-v / 140) * (Y1 - Y0);
    ctx.fillStyle = '#38BDF8'; ctx.fillRect(X, yv(lv), 30, Y1 - yv(lv));
    ctx.strokeStyle = 'rgba(220,235,255,0.7)'; ctx.lineWidth = 2; ctx.font = '700 22px "Noto Sans JP"'; ctx.textAlign = 'left'; ctx.fillStyle = 'rgba(220,235,255,0.85)';
    for (const v of [0, -40, -80, -120]) { ctx.beginPath(); ctx.moveTo(X + 30, yv(v)); ctx.lineTo(X + 44, yv(v)); ctx.stroke(); ctx.fillText(v === 0 ? '今' : `${v}m`, X + 52, yv(v) + 8); }
    ctx.font = '900 48px "Noto Sans JP"'; ctx.fillStyle = '#ffffff'; ctx.textAlign = 'center'; ctx.shadowColor = '#2563FF'; ctx.shadowBlur = 18;
    ctx.fillText(`${Math.round(lv)}m`, X + 55, Y1 + 50);
    ctx.restore();
  });
  // 第6章: プレート境界と GPS の動き (実測)
  const gpsT = S('c6b') + 0.6;
  const japanB = new Set(['PA\\OK', 'OK/PA', 'ON/PS', 'AM/PS', 'OK-PS', 'PS/PA', 'OK-AM']);
  const qb = QK.boundaries.filter(b => japanB.has(b.name));
  const st = GPS.stations.filter((s, i) => i % 3 === 0);
  overlays.push((ctx, glow, t, A) => {
    const a = A.smooth(titleAt(6) + 3, titleAt(6) + 4, t) * (1 - A.smooth(DUR - 2.0, DUR - 1.2, t));
    if (a <= 0) return;
    A.FX.drawBoundaries(ctx, glow, A.proj, t, { t0: titleAt(6) + 3, draw: 1.2, width: 3.5, color: [255, 77, 33], alpha: 0.85 * a }, qb);
    const g = A.ease.outCubic(A.clamp((t - gpsT) / 2.0));
    if (g <= 0) return;
    const SC = 0.07; // 1 mm/年 → 0.07 度 (表示用に強調)
    ctx.save(); ctx.lineCap = 'round';
    for (const s of st) {
      const sp = Math.hypot(s[2], s[3]);
      const p = A.proj(s[0], 0.4, -s[1]), q = A.proj(s[0] + s[2] * SC * g, 0.4, -(s[1] + s[3] * SC * g));
      const col = sp > 25 ? '255,120,60' : sp > 12 ? '255,212,71' : '170,225,255';
      ctx.strokeStyle = `rgba(${col},${0.9 * a})`; ctx.lineWidth = 2.2; ctx.beginPath(); ctx.moveTo(p.x, p.y); ctx.lineTo(q.x, q.y); ctx.stroke();
      const ang = Math.atan2(q.y - p.y, q.x - p.x);
      ctx.fillStyle = `rgba(${col},${0.9 * a})`; ctx.beginPath(); ctx.moveTo(q.x, q.y); ctx.lineTo(q.x - Math.cos(ang - 0.5) * 7, q.y - Math.sin(ang - 0.5) * 7); ctx.lineTo(q.x - Math.cos(ang + 0.5) * 7, q.y - Math.sin(ang + 0.5) * 7); ctx.fill();
    }
    // 縮尺
    const X = 1560, Y = 960, len = 30 * SC; const p0 = A.proj(lonX(146.0), 0.4, -mercY(31.0)), p1 = A.proj(lonX(146.0) + len, 0.4, -mercY(31.0));
    const lpx = Math.abs(p1.x - p0.x);
    ctx.fillStyle = 'rgba(2,14,24,0.6)'; ctx.beginPath(); ctx.roundRect(X - 20, Y - 60, 340, 90, 14); ctx.fill();
    ctx.strokeStyle = '#FFD447'; ctx.lineWidth = 4; ctx.beginPath(); ctx.moveTo(X, Y); ctx.lineTo(X + lpx, Y); ctx.stroke();
    ctx.font = '700 24px "Noto Sans JP"'; ctx.fillStyle = '#e6f6ff'; ctx.textAlign = 'left'; ctx.fillText('= 年に3cm', X + lpx + 14, Y + 8);
    ctx.fillText('GPS観測点の動き（矢印）', X, Y - 26);
    ctx.restore();
  });

  // ---------------- テロップ類 ----------------
  const T = (text, lon, lat, t0, t1, size = 38, extra = {}) => ({ text, lon, lat, t0, t1, size, ...extra });
  const labels = [
    T('ユーラシア大陸', 127.5, 44.5, S('o2') + 1.2, E('o2') + 1.0, 40),
    T('大陸の縁', 131.0, 41.8, S('c1a') + 0.6, S('c1c'), 40),
    T('海のプレート', 0, 0, S('c1b') + 0.4, E('c1d'), 36, { h: 2.6, xz: [conveyorPos[0] - (lx - cx) * 0.3, conveyorPos[1] - (lz - cz) * 0.3 + 0.9] }),
    T('大陸の縁に積み重なる', 0, 0, S('c1c') + 3.0, E('c1d'), 34, { h: 3.2, xz: [lx, lz - 1.2] }),
    T('日本海', 134.8, 40.5, S('c2c') + 2.5, E('c2f') + 1, 46),
    T('西日本', 133.0, 35.4, S('c2d') + 1.2, E('c2d') + 1.5, 40, { h: 0.5 }),
    T('東日本', 140.6, 39.6, S('c2e') + 0.6, E('c2e') + 1.0, 40),
    T('フィリピン海プレート', 139.8, 31.3, S('c3b'), E('c3b') + 1, 34, { h: 2 }),
    T('丹沢', 139.15, 35.75, S('c3c') + 0.6, E('c3e') + 2, 44),
    T('伊豆半島', 138.4, 34.75, S('c3d') + 1.2, E('c3e') + 2, 44),
    T('海の底だった東北', 140.6, 41.9, S('c4a') + 1.0, S('c4c') + 0.5, 40),
    T('奥羽山脈', 140.8, 39.6, E('c4c') - 0.5, S('c4d') + 2.0, 40, { h: 1.6 }),
    T('日本アルプス', 137.6, 37.2, S('c4d') + 2.6, E('c4d') + 1.0, 42, { h: 1.6 }),
    T('瀬戸内海が陸地に', 133.2, 34.55, S('c5c') + 0.8, E('c5c') + 0.5, 40),
    T('本州・四国・九州はひとつの島', 133.5, 32.6, S('c5c') + 2.2, E('c5c') + 0.8, 36),
    T('サハリン', 143.0, 46.3, S('c5d') + 0.6, E('c5d') + 0.5, 38),
    T('宗谷海峡が陸続きに', 142.0, 45.75, S('c5d') + 1.4, E('c5d') + 0.5, 34),
    T('マンモスの化石', 142.6, 43.2, S('c5d') + 3.6, E('c5d') + 0.8, 34),
  ];

  const kw = (text, t0, t1, extra = {}) => ({ text, t0, t1, y: 44, ...extra });
  const keywords = [
    kw('日本列島の誕生', S('o4') + 0.2, titleAt(1) - 1.0, { size: 132 }),
    kw('付加体', subAt('「付加体」と呼びます') + 0.1, E('c1d') + 1.0, { size: 150 }),
    kw('フォッサマグナ', subAt('のちに「フォッサマグナ」と呼ばれる場所です') + 0.6, E('c2f') + 1.5, { size: 120, y: 30 }),
    kw('動く大地', subAt('つくられ続けている「動く大地」なのです') + 0.3, DUR - 0.8, { size: 150, y: 40 }),
  ];
  const chapters = [
    { num: '第1章', title: '大陸の縁で生まれた土台' }, { num: '第2章', title: '日本海が開いた' }, { num: '第3章', title: '南からやってきた島々' },
    { num: '第4章', title: '山脈が持ち上がる' }, { num: '第5章', title: '氷河期、日本は大陸とつながった' }, { num: '第6章', title: '今も動き続ける列島' },
  ].map((c, i) => ({ ...c, t0: titleAt(i + 1), t1: titleAt(i + 1) + 3.6 }));

  // 注記 (左上) — 時間帯ごとに切り替え
  const notes = [
    [S('o2') - 0.2, E('o3') + 1, '日本列島の動きは模式図です'],
    [titleAt(1) + 3, S('c1e') - 0.3, '付加体のでき方（模式図）'],
    [S('c1e') + 0.8, E('c1f') + 2.4, '地表に現れている付加体<small>産総研 20万分の1日本シームレス地質図V2より作成／多くは新しい地層や火山岩に覆われている</small>'],
    [S('c2a') + 0.3, E('c2f') + 2.5, '日本海の拡大と観音開き（模式図）<small>時期・回転量は研究により幅があります（約2800万〜1600万年前）</small>'],
    [titleAt(3) + 3, E('c3e') + 2.5, '伊豆・小笠原の島々の衝突（模式図）'],
    [S('c4a') + 0.5, E('c4e') + 2.5, '標高データを強調して表示（高さを約20倍）<small>地形: AWS Terrain Tiles（SRTM, ETOPO1, GEBCO ほか）／東北の水没は模式図</small>'],
    [S('c5b') + 0.5, E('c5e') + 2, '海底地形データで海面を120m下げた地図<small>現在の地形をもとにした推定。当時の地形とは細部が異なります</small>'],
    [gpsT, DUR - 1.5, 'GPS観測点の平均速度（ユーラシアプレート基準）<small>Nevada Geodetic Laboratory MIDAS／東北の東向きの動きは2011年の巨大地震後の余効変動</small>'],
  ];
  const noteOverlay = (ctx, glow, t, A) => {
    for (const [t0, t1, html] of notes) {
      const a = A.smooth(t0, t0 + 0.4, t) * (1 - A.smooth(t1, t1 + 0.4, t));
      if (a <= 0) continue;
      const [main, small] = html.replace('</small>', '').split('<small>');
      ctx.save(); ctx.globalAlpha = a; ctx.textAlign = 'left'; ctx.textBaseline = 'alphabetic';
      ctx.font = '700 30px "Noto Sans JP"'; const w1 = ctx.measureText(main).width;
      ctx.font = '700 21px "Noto Sans JP"'; const w2 = small ? ctx.measureText(small).width : 0;
      const w = Math.max(w1, w2) + 40, h = small ? 92 : 58;
      ctx.fillStyle = 'rgba(2,14,24,0.6)'; ctx.beginPath(); ctx.roundRect(36, 34, w, h, 14); ctx.fill();
      ctx.font = '700 30px "Noto Sans JP"'; ctx.fillStyle = '#e8f6ff'; ctx.fillText(main, 56, 74);
      if (small) { ctx.font = '700 21px "Noto Sans JP"'; ctx.fillStyle = 'rgba(205,230,245,0.88)'; ctx.fillText(small, 56, 108); }
      ctx.restore();
    }
  };
  overlays.push(noteOverlay);

  // ---------------- 効果音 ----------------
  const sfx = [[0.0, 'whoosh_big', -6], [0.05, 'shimmer', -15], [2.2, 'sub_hit', -10]];
  for (const c of chapters) sfx.push([c.t0, 'whoosh_big', -9], [c.t0 + 0.25, 'impact', -9], [c.t0 + 0.3, 'shimmer', -14]);
  for (const k of keywords) sfx.push([k.t0, 'impact', -8], [k.t0 + 0.02, 'shimmer', -14]);
  for (const l of labels) sfx.push([l.t0, 'blip', -16]);
  sfx.push([S('o2'), 'creak', -12], [S('o3') + 0.4, 'riser', -15],
    [CH1.t0, 'pop', -9], ...chunks.map(c => [c.t0 + 2.6, 'tick_bed', -24]).slice(0, 6),
    [S('c2b') + 0.2, 'zap', -14], [S('c2b') + 0.3, 'line_draw', -12], [S('c2c'), 'creak', -14], [S('c2d') + 0.3, 'line_draw', -13], [S('c2e'), 'creak', -14],
    [CH3.t0, 'pop', -9], [islandArrive[0], 'quake', -9], [islandArrive[0], 'impact_small', -8], [islandArrive[1], 'quake', -9], [islandArrive[1], 'impact_small', -8],
    [viceT[0], 'pop', -12], [S('c4b') + 1.0, 'creak', -19], [S('c4c'), 'air_rumble', -11], [S('c4c') + 0.3, 'riser', -14],
    [S('c5b') + 0.3, 'water', -12], [S('c5e') + 0.5, 'water', -13],
    [gpsT, 'tick_bed', -14], [S('e1'), 'whoosh_big', -9]);
  const shakes = [{ t: islandArrive[0], dur: 0.3, amp: 0.012 }, { t: islandArrive[1], dur: 0.3, amp: 0.012 }];

  return {
    duration: DUR, fps: 30,
    camera: { keys, shakes },
    mapBright: [[0, 0.92], [S('c5a') - 1, 0.92], [S('c5a') + 0.5, 0.78], [E('c5e') + 1.5, 0.78], [S('c6a') - 3, 0.92]],
    topShade: [[0, 0]],
    props, overlays, labels, keywords, chapters,
    flash: [[0, 0]],
    voiceCredit: { t0: 3.0, t1: DUR - 1.0 },
    sfx,
    music: { bpm: 84, breakAt: DUR + 10, rebuild: DUR + 10, hit: S('o4'), calm: 30, end: DUR - 0.5, tapeStop: false, long: true, gainDb: -15,
      chapters: CH.map(t => t - 6.6) },
    windSound: [[0, 0], [DUR, 0]], hum: [[0, 0], [DUR, 0]],
    credits: [],
  };
}
