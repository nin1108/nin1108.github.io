// 手続き的に組み立てる卓上扇風機 (PBR マテリアル / 可動部は個別制御)
// ローカル座標: 高さ 1 (y 上), 正面 +z。羽根は head.blades を z 軸回りに回転させる。
import * as THREE from 'three';

function roundedRect(w, h, r) {
  const s = new THREE.Shape(), x = -w / 2, y = -h / 2;
  s.moveTo(x + r, y); s.lineTo(x + w - r, y); s.quadraticCurveTo(x + w, y, x + w, y + r);
  s.lineTo(x + w, y + h - r); s.quadraticCurveTo(x + w, y + h, x + w - r, y + h);
  s.lineTo(x + r, y + h); s.quadraticCurveTo(x, y + h, x, y + h - r);
  s.lineTo(x, y + r); s.quadraticCurveTo(x, y, x + r, y);
  return s;
}

export function createFan() {
  const M = {
    plastic: new THREE.MeshPhysicalMaterial({ color: '#e8ecef', roughness: 0.4, metalness: 0, clearcoat: 0.55, clearcoatRoughness: 0.22, envMapIntensity: 0.9 }),
    plasticShade: new THREE.MeshPhysicalMaterial({ color: '#dfe5ea', roughness: 0.45, metalness: 0, clearcoat: 0.3, envMapIntensity: 0.8 }),
    guard: new THREE.MeshStandardMaterial({ color: '#eef2f5', roughness: 0.26, metalness: 0.72, envMapIntensity: 1.0 }),
    chrome: new THREE.MeshStandardMaterial({ color: '#ffffff', roughness: 0.1, metalness: 1.0, envMapIntensity: 1.2 }),
    blade: new THREE.MeshPhysicalMaterial({ color: '#eaf4ff', roughness: 0.22, metalness: 0, transparent: true, opacity: 0.9, clearcoat: 0.8, side: THREE.DoubleSide, envMapIntensity: 0.9, depthWrite: false }),
    rubber: new THREE.MeshStandardMaterial({ color: '#27313b', roughness: 0.72, metalness: 0 }),
    accent: new THREE.MeshStandardMaterial({ color: '#2f6bff', roughness: 0.35, metalness: 0.2, emissive: '#0b2a8a', emissiveIntensity: 0.4 }),
    led: new THREE.MeshStandardMaterial({ color: '#7fd4ff', emissive: '#38BDF8', emissiveIntensity: 2.4, roughness: 0.3 }),
  };
  const root = new THREE.Group();      // 地図上の位置・向き
  const body = new THREE.Group();      // 出現スケール用
  root.add(body);
  const cast = m => { m.castShadow = true; m.receiveShadow = true; return m; };

  // --- 台座 (角丸の押し出し + ベベル) ---
  const baseGeo = new THREE.ExtrudeGeometry(roundedRect(0.62, 0.44, 0.15), { depth: 0.05, bevelEnabled: true, bevelSize: 0.022, bevelThickness: 0.022, bevelSegments: 5, curveSegments: 24 });
  baseGeo.rotateX(-Math.PI / 2); baseGeo.translate(0, 0.022, 0);
  const base = cast(new THREE.Mesh(baseGeo, M.plastic)); body.add(base);
  // 台座下部の陰影帯 (ゴム足)
  const footGeo = new THREE.ExtrudeGeometry(roundedRect(0.58, 0.40, 0.14), { depth: 0.012, bevelEnabled: false, curveSegments: 24 });
  footGeo.rotateX(-Math.PI / 2);
  body.add(cast(new THREE.Mesh(footGeo, M.rubber)));
  // 操作ボタン + LED
  for (let i = 0; i < 3; i++) {
    const b = cast(new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.032, 0.03, 24), i === 0 ? M.accent : M.plasticShade));
    b.position.set(-0.1 + i * 0.085, 0.105, 0.14); body.add(b);
  }
  const led = new THREE.Mesh(new THREE.SphereGeometry(0.014, 16, 12), M.led); led.position.set(0.17, 0.1, 0.16); body.add(led);

  // --- 支柱 + 首の関節 ---
  const pole = cast(new THREE.Mesh(new THREE.CylinderGeometry(0.042, 0.07, 0.36, 32), M.plastic));
  pole.position.set(0, 0.27, -0.06); body.add(pole);
  const collar = cast(new THREE.Mesh(new THREE.TorusGeometry(0.062, 0.014, 12, 32), M.chrome));
  collar.rotation.x = Math.PI / 2; collar.position.set(0, 0.2, -0.06); body.add(collar);
  const knuckle = cast(new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.05, 0.15, 32), M.plasticShade));
  knuckle.rotation.z = Math.PI / 2; knuckle.position.set(0, 0.47, -0.06); body.add(knuckle);
  for (const sx of [-1, 1]) {
    const cap = cast(new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 0.012, 24), M.chrome));
    cap.rotation.z = Math.PI / 2; cap.position.set(sx * 0.081, 0.47, -0.06); body.add(cap);
  }

  // --- ヘッド (首振り/チルト可能) ---
  const head = new THREE.Group(); head.position.set(0, 0.6, -0.02); head.rotation.x = -0.1; body.add(head);
  // モーターハウジング
  const motorGeo = new THREE.SphereGeometry(0.15, 48, 32); motorGeo.scale(1, 1, 1.15);
  const motor = cast(new THREE.Mesh(motorGeo, M.plastic)); motor.position.z = -0.13; head.add(motor);
  const neck = cast(new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.06, 0.14, 24), M.plasticShade));
  neck.position.set(0, -0.1, -0.1); head.add(neck);
  const vent = cast(new THREE.Mesh(new THREE.TorusGeometry(0.11, 0.008, 8, 40), M.plasticShade)); vent.position.z = -0.27; head.add(vent);

  // ガード (前面ドーム + 背面ドーム + 外周リム)
  const R = 0.31;
  const guard = new THREE.Group(); head.add(guard);
  const domeZ = (r, front) => (front ? 0.085 : -0.07) * (1 - Math.pow(r / R, 2)) + (front ? 0.0 : -0.005);
  const rim = cast(new THREE.Mesh(new THREE.TorusGeometry(R, 0.016, 12, 96), M.guard)); guard.add(rim);
  const rim2 = cast(new THREE.Mesh(new THREE.TorusGeometry(R - 0.012, 0.007, 8, 96), M.chrome)); rim2.position.z = 0.012; guard.add(rim2);
  for (const front of [true, false]) {
    for (const r of front ? [0.08, 0.135, 0.19, 0.245] : [0.1, 0.18, 0.25]) {
      const ring = cast(new THREE.Mesh(new THREE.TorusGeometry(r, 0.0045, 6, 80), M.guard));
      ring.position.z = domeZ(r, front); guard.add(ring);
    }
    const n = front ? 28 : 18;
    for (let i = 0; i < n; i++) {
      const a = (i / n) * Math.PI * 2, pts = [];
      for (let k = 0; k <= 12; k++) {
        const r = 0.05 + (R - 0.05) * (k / 12);
        const sw = front ? 0.35 * (k / 12) : 0; // 前面スポークは渦状に
        pts.push(new THREE.Vector3(Math.cos(a + sw) * r, Math.sin(a + sw) * r, domeZ(r, front)));
      }
      const tube = cast(new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 16, 0.0038, 5), M.guard));
      guard.add(tube);
    }
  }
  // 中央バッジ
  const badge = cast(new THREE.Mesh(new THREE.CylinderGeometry(0.055, 0.055, 0.016, 40), M.plastic));
  badge.rotation.x = Math.PI / 2; badge.position.z = 0.09; guard.add(badge);
  const badgeRing = new THREE.Mesh(new THREE.TorusGeometry(0.045, 0.006, 8, 40), M.accent); badgeRing.position.z = 0.099; guard.add(badgeRing);

  // 羽根 (3 枚) + スピナー
  const blades = new THREE.Group(); blades.position.z = 0.0; head.add(blades);
  const bladeShape = new THREE.Shape();
  bladeShape.moveTo(0.03, -0.03);
  bladeShape.bezierCurveTo(0.12, -0.085, 0.25, -0.1, 0.275, -0.02);
  bladeShape.bezierCurveTo(0.29, 0.05, 0.2, 0.1, 0.11, 0.08);
  bladeShape.bezierCurveTo(0.07, 0.065, 0.04, 0.04, 0.03, 0.03);
  bladeShape.lineTo(0.03, -0.03);
  const bladeGeo = new THREE.ExtrudeGeometry(bladeShape, { depth: 0.006, bevelEnabled: true, bevelSize: 0.003, bevelThickness: 0.003, bevelSegments: 2, curveSegments: 20 });
  // ピッチ角: 半径方向軸 (x) 回りにねじる
  const pos = bladeGeo.attributes.position;
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i), y = pos.getY(i), z = pos.getZ(i);
    const tw = 0.5 - 0.6 * x; // 根元ほど強いピッチ
    pos.setY(i, y * Math.cos(tw) - z * Math.sin(tw));
    pos.setZ(i, y * Math.sin(tw) + z * Math.cos(tw));
  }
  bladeGeo.computeVertexNormals();
  const bladeSet = (opacity) => {
    const g = new THREE.Group();
    const mat = M.blade.clone(); mat.opacity = opacity;
    for (let i = 0; i < 3; i++) { const b = new THREE.Mesh(bladeGeo, mat); b.rotation.z = (i / 3) * Math.PI * 2; b.castShadow = opacity > 0.5; g.add(b); }
    g.userData.mat = mat; return g;
  };
  // ゴースト (モーションブラー近似) — 回転速度に応じて不透明度を配分
  const ghosts = [];
  for (let k = 0; k < 6; k++) { const g = bladeSet(0.9); blades.add(g); ghosts.push(g); }
  const spinner = cast(new THREE.Mesh(new THREE.SphereGeometry(0.048, 32, 16, 0, Math.PI * 2, 0, Math.PI / 2), M.chrome));
  spinner.rotation.x = Math.PI / 2; spinner.position.z = 0.012; blades.add(spinner);
  // 高速回転時の残像ディスク
  const discMat = new THREE.MeshBasicMaterial({ color: '#dceeff', transparent: true, opacity: 0, depthWrite: false, side: THREE.DoubleSide });
  const disc = new THREE.Mesh(new THREE.RingGeometry(0.05, 0.285, 64, 1), discMat); disc.position.z = 0.004; head.add(disc);

  // 煙・火花の発生位置 (モーター背面)
  const sparkAnchor = new THREE.Object3D(); sparkAnchor.position.set(0.05, 0.08, -0.16); head.add(sparkAnchor);
  const frontAnchor = new THREE.Object3D(); frontAnchor.position.set(0, 0, 0.12); head.add(frontAnchor);

  // 角速度 (rev/s) と角度、ブレ表現を更新
  function setSpin(angle, revPerSec) {
    const sp = Math.abs(revPerSec);
    const blur = Math.min(1, sp / 9);
    const spread = Math.min(0.9, sp * 0.05); // ゴーストの角度幅 (rad)
    ghosts.forEach((g, k) => {
      g.rotation.z = -(angle - (k / ghosts.length) * spread);
      const w = k === 0 ? 1 - 0.75 * blur : (0.32 * blur) * (1 - k / ghosts.length);
      g.userData.mat.opacity = Math.max(0, w) * 0.92;
      g.visible = g.userData.mat.opacity > 0.01;
    });
    discMat.opacity = 0.22 * blur;
  }
  setSpin(0, 0);
  return { root, body, head, blades, setSpin, sparkAnchor, frontAnchor, led, materials: M };
}
