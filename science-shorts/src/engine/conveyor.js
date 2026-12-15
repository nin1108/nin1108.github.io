// 手続き的に組み立てるベルトコンベア (海のプレートの沈み込みのメタファー)
// ローカル座標: 長さ方向 +x (ベルト上面が +x へ進む), 幅 z, 上 y。全長 1。
// 「陸のプレート」は曲がって跳ね返る板 (createSlab)。
import * as THREE from 'three';
import { rng } from './util.js';

function beltTexture() {
  const c = document.createElement('canvas'); c.width = 512; c.height = 128;
  const g = c.getContext('2d');
  g.fillStyle = '#2a3038'; g.fillRect(0, 0, 512, 128);
  // ゴムの細かな凹凸
  const r = rng(77);
  for (let i = 0; i < 1800; i++) { g.fillStyle = `rgba(255,255,255,${r() * 0.04})`; g.fillRect(r() * 512, r() * 128, 2, 2); }
  // 進行方向を示すシェブロン (山形) 模様
  g.strokeStyle = '#4a5562'; g.lineWidth = 10; g.lineCap = 'round';
  for (let x = 0; x < 512; x += 64) {
    g.beginPath(); g.moveTo(x, 18); g.lineTo(x + 30, 64); g.lineTo(x, 110); g.stroke();
  }
  // 白いマーカー線 (動きが分かるように)
  g.fillStyle = 'rgba(235,245,255,0.85)'; g.fillRect(0, 0, 8, 128); g.fillRect(256, 0, 8, 128);
  const t = new THREE.CanvasTexture(c);
  t.wrapS = THREE.RepeatWrapping; t.wrapT = THREE.ClampToEdgeWrapping; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  return t;
}

export function createConveyor({ width = 0.32 } = {}) {
  const M = {
    frame: new THREE.MeshStandardMaterial({ color: '#c8d2dc', metalness: 0.85, roughness: 0.3, envMapIntensity: 1.1 }),
    paint: new THREE.MeshPhysicalMaterial({ color: '#2563FF', metalness: 0.3, roughness: 0.35, clearcoat: 0.6, envMapIntensity: 0.9 }),
    chrome: new THREE.MeshStandardMaterial({ color: '#ffffff', metalness: 1, roughness: 0.12, envMapIntensity: 1.2 }),
    rubber: new THREE.MeshStandardMaterial({ color: '#ffffff', roughness: 0.75, metalness: 0, map: beltTexture() }),
    dark: new THREE.MeshStandardMaterial({ color: '#1c2229', roughness: 0.6, metalness: 0.2 }),
  };
  const root = new THREE.Group(); const body = new THREE.Group(); root.add(body);
  const cast = m => { m.castShadow = true; m.receiveShadow = true; return m; };
  const L = 1, R = 0.045, W = width;
  // ベルト上面・下面 (テクスチャをスクロール)
  const top = cast(new THREE.Mesh(new THREE.BoxGeometry(L, 0.008, W), M.rubber)); top.position.y = R; body.add(top);
  const bot = cast(new THREE.Mesh(new THREE.BoxGeometry(L, 0.008, W), M.rubber)); bot.position.y = -R; body.add(bot);
  M.rubber.map.repeat.set(4, 1);
  // 両端のローラー (回転) + 中間ローラー
  const rollers = [];
  for (const x of [-L / 2, L / 2]) {
    const r = cast(new THREE.Mesh(new THREE.CylinderGeometry(R, R, W * 1.02, 40), M.rubber.clone()));
    r.material.map = null; r.material.color.set('#2a3038');
    r.rotation.x = Math.PI / 2; r.position.x = x; body.add(r); rollers.push(r);
    const axle = cast(new THREE.Mesh(new THREE.CylinderGeometry(R * 0.35, R * 0.35, W * 1.35, 20), M.chrome));
    axle.rotation.x = Math.PI / 2; axle.position.x = x; body.add(axle);
  }
  // サイドフレーム (青い塗装 + 金属の縁)
  for (const z of [-W / 2 - 0.018, W / 2 + 0.018]) {
    const side = cast(new THREE.Mesh(new THREE.BoxGeometry(L * 1.04, R * 2.6, 0.02), M.paint));
    side.position.set(0, 0, z); body.add(side);
    const lip = cast(new THREE.Mesh(new THREE.BoxGeometry(L * 1.04, 0.012, 0.03), M.frame));
    lip.position.set(0, R * 1.3 + 0.006, z); body.add(lip);
    for (const x of [-0.3, 0, 0.3]) {
      const bolt = cast(new THREE.Mesh(new THREE.CylinderGeometry(0.008, 0.008, 0.01, 12), M.chrome));
      bolt.rotation.x = Math.PI / 2; bolt.position.set(x, 0, z + Math.sign(z) * 0.012); body.add(bolt);
    }
  }
  // 脚 (後端側のみ: 前端は地下へ沈み込む)
  for (const x of [-0.42, -0.15]) for (const z of [-W / 2 - 0.018, W / 2 + 0.018]) {
    const leg = cast(new THREE.Mesh(new THREE.BoxGeometry(0.022, 0.3, 0.022), M.frame));
    leg.position.set(x, -0.18, z); body.add(leg);
  }
  // モーターボックス
  const motor = cast(new THREE.Mesh(new THREE.BoxGeometry(0.09, 0.07, 0.07), M.dark));
  motor.position.set(-L / 2 + 0.02, 0, -W / 2 - 0.07); body.add(motor);
  const cap = cast(new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 0.03, 24), M.chrome));
  cap.rotation.x = Math.PI / 2; cap.position.set(-L / 2 + 0.02, 0, -W / 2 - 0.11); body.add(cap);
  const led = new THREE.Mesh(new THREE.SphereGeometry(0.008, 12, 8), new THREE.MeshStandardMaterial({ color: '#7fd4ff', emissive: '#38BDF8', emissiveIntensity: 2.5 }));
  led.position.set(-L / 2 + 0.05, 0.036, -W / 2 - 0.07); body.add(led);

  // 位置 s (ベルトの移動距離, ローカル単位) を反映
  function setTravel(s) {
    M.rubber.map.offset.x = -(s / L) * M.rubber.map.repeat.x;
    for (const r of rollers) r.rotation.y = s / R;
  }
  return { root, body, setTravel, materials: M };
}

// 曲がって跳ね返る「陸のプレート」の板。+x が先端 (海溝側)。全長 1。
export function createSlab({ width = 0.45, thick = 0.06, segs = 40 } = {}) {
  const geo = new THREE.BoxGeometry(1, thick, width, segs, 1, 4);
  geo.translate(0.5, 0, 0);
  const base = geo.attributes.position.array.slice();
  const mat = new THREE.MeshPhysicalMaterial({
    color: '#efe3cf', roughness: 0.38, metalness: 0, clearcoat: 0.5, clearcoatRoughness: 0.3,
    emissive: '#ff2a10', emissiveIntensity: 0, transparent: true, opacity: 0.93, envMapIntensity: 0.8,
  });
  const mesh = new THREE.Mesh(geo, mat); mesh.castShadow = true; mesh.receiveShadow = true;
  const root = new THREE.Group(); const body = new THREE.Group(); root.add(body); body.add(mesh);
  // 断面の地層模様 (縁の帯)
  const edge = new THREE.Mesh(new THREE.BoxGeometry(1, thick * 0.35, width * 1.002, segs, 1, 1).translate(0.5, -thick * 0.2, 0),
    new THREE.MeshStandardMaterial({ color: '#b08a60', roughness: 0.8 }));
  const ebase = edge.geometry.attributes.position.array.slice();
  body.add(edge);
  // bend: 先端の沈み込み量 (ローカル単位, 正で下向き)
  function setBend(bend) {
    for (const [g, b] of [[geo, base], [edge.geometry, ebase]]) {
      const p = g.attributes.position.array;
      for (let i = 0; i < p.length; i += 3) {
        const x = b[i];
        const u = Math.max(0, (x - 0.15) / 0.85);
        p[i + 1] = b[i + 1] - bend * u * u * (3 - 2 * u) * (0.6 + 0.4 * u);
      }
      g.attributes.position.needsUpdate = true; g.computeVertexNormals();
    }
    const k = Math.min(1, Math.max(0, bend) / 0.16);
    mat.emissiveIntensity = k * 2.6; mat.color.setRGB(0.94 + 0.06 * k, 0.89 - 0.35 * k, 0.81 - 0.45 * k);
  }
  setBend(0);
  return { root, body, setBend, material: mat };
}
