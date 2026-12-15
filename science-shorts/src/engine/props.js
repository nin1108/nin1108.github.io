// 汎用の 3D 小道具: 月 (NASA LRO テクスチャ) / ガラスのメスシリンダー (潮位計) / コマ (地軸)
import * as THREE from 'three';
import { rng } from './util.js';

const loader = new THREE.TextureLoader();
const load = url => new Promise((res, rej) => loader.load(url, res, undefined, rej));
const cast = m => { m.castShadow = true; m.receiveShadow = true; return m; };

// ---------- 月 ----------
export async function createMoon(base) {
  const map = await load(base + 'assets/build/moon_color.jpg'); map.colorSpace = THREE.SRGBColorSpace; map.anisotropy = 8;
  const bump = await load(base + 'assets/build/moon_bump.jpg');
  const mat = new THREE.MeshStandardMaterial({ map, bumpMap: bump, bumpScale: 2.2, roughness: 1, metalness: 0, emissive: '#b8c4d6', emissiveMap: map, emissiveIntensity: 0.12 });
  const mesh = new THREE.Mesh(new THREE.SphereGeometry(1, 96, 64), mat);
  mesh.castShadow = false;
  const root = new THREE.Group(); const body = new THREE.Group(); root.add(body); body.add(mesh);
  return { root, body, mesh, material: mat };
}

// ---------- メスシリンダー (高さ 1, 半径 0.13) ----------
function gradTexture() {
  const c = document.createElement('canvas'); c.width = 256; c.height = 1024;
  const g = c.getContext('2d');
  g.clearRect(0, 0, 256, 1024);
  g.fillStyle = 'rgba(255,255,255,0.95)';
  g.font = '700 54px "Noto Sans JP"'; g.textAlign = 'left'; g.textBaseline = 'middle';
  // 0〜6m を高さ 0.08〜0.92 に (1m ごとに大目盛り)
  for (let i = 0; i <= 60; i++) {
    const y = 1024 - (0.08 + 0.84 * i / 60) * 1024;
    const major = i % 10 === 0, mid = i % 5 === 0;
    g.fillRect(20, y - (major ? 4 : 2), major ? 90 : mid ? 60 : 36, major ? 8 : 4);
    if (major) g.fillText(`${i / 10}m`, 120, y);
  }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  return t;
}
export function createCylinder() {
  const root = new THREE.Group(); const body = new THREE.Group(); root.add(body);
  const R = 0.13;
  const glass = new THREE.MeshPhysicalMaterial({ color: '#eaf6ff', roughness: 0.05, metalness: 0, transparent: true, opacity: 0.22,
    clearcoat: 1, clearcoatRoughness: 0.05, envMapIntensity: 1.6, side: THREE.DoubleSide, depthWrite: false });
  const tube = new THREE.Mesh(new THREE.CylinderGeometry(R, R, 1, 64, 1, true), glass); tube.position.y = 0.5; tube.renderOrder = 20; body.add(tube);
  const lip = cast(new THREE.Mesh(new THREE.TorusGeometry(R, 0.008, 12, 64), new THREE.MeshPhysicalMaterial({ color: '#f4fbff', roughness: 0.1, transparent: true, opacity: 0.6, clearcoat: 1 })));
  lip.rotation.x = Math.PI / 2; lip.position.y = 1; body.add(lip);
  const foot = cast(new THREE.Mesh(new THREE.CylinderGeometry(R * 1.9, R * 2.1, 0.05, 6), new THREE.MeshPhysicalMaterial({ color: '#dfeaf2', roughness: 0.15, transparent: true, opacity: 0.75, clearcoat: 1 })));
  foot.position.y = 0.025; body.add(foot);
  // 目盛り (前面のみ)
  const grad = new THREE.Mesh(new THREE.CylinderGeometry(R * 1.01, R * 1.01, 1, 64, 1, true, -Math.PI * 0.42, Math.PI * 0.84),
    new THREE.MeshBasicMaterial({ map: gradTexture(), transparent: true, depthWrite: false, toneMapped: false }));
  grad.position.y = 0.5; grad.renderOrder = 22; body.add(grad);
  // 水 (高さを潮位で変える)
  const waterMat = new THREE.MeshPhysicalMaterial({ color: '#1aa3d6', roughness: 0.15, transparent: true, opacity: 0.72, clearcoat: 0.6, emissive: '#0b5c85', emissiveIntensity: 0.35, envMapIntensity: 1.2, depthWrite: false });
  const water = new THREE.Mesh(new THREE.CylinderGeometry(R * 0.96, R * 0.96, 1, 64), waterMat);
  water.renderOrder = 21; body.add(water);
  const surf = new THREE.Mesh(new THREE.CircleGeometry(R * 0.96, 64), new THREE.MeshBasicMaterial({ color: '#9fe8ff', transparent: true, opacity: 0.85, toneMapped: false, depthWrite: false }));
  surf.rotation.x = -Math.PI / 2; surf.renderOrder = 23; body.add(surf);
  function setLevel(l) { // l: 0..1 (シリンダー内の水面の高さ)
    const h = Math.max(0.01, l);
    water.scale.y = h; water.position.y = h / 2 + 0.05; surf.position.y = h + 0.05;
  }
  setLevel(0.5);
  return { root, body, setLevel, waterTop: surf };
}

// ---------- コマ (独楽) — 地軸のメタファー。高さ 1, 先端が原点 ----------
function topTexture() {
  const c = document.createElement('canvas'); c.width = 1024; c.height = 64;
  const g = c.getContext('2d');
  const bands = ['#d8b07a', '#c0392b', '#d8b07a', '#1f5fbf', '#d8b07a', '#e2b93b', '#d8b07a', '#c0392b', '#d8b07a'];
  const w = 1024 / bands.length;
  bands.forEach((b, i) => { g.fillStyle = b; g.fillRect(i * w, 0, w + 1, 64); });
  // 木目
  const r = rng(91);
  for (let i = 0; i < 260; i++) { g.strokeStyle = `rgba(90,55,25,${0.05 + r() * 0.08})`; g.lineWidth = 1 + r() * 2; const x = r() * 1024; g.beginPath(); g.moveTo(x, 0); g.lineTo(x + (r() - 0.5) * 20, 64); g.stroke(); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  return t;
}
export function createTop() {
  const root = new THREE.Group();     // 位置 (先端が地面に接する点)
  const tilt = new THREE.Group();     // 傾き (歳差の向き + 傾き角)
  const spin = new THREE.Group();     // 自転
  root.add(tilt); tilt.add(spin);
  // 胴体: 回転体 (ろくろ挽き) — プロファイル (半径, 高さ)
  const prof = [[0.0, 0.0], [0.03, 0.02], [0.1, 0.09], [0.22, 0.2], [0.34, 0.31], [0.4, 0.38], [0.41, 0.42], [0.38, 0.47], [0.25, 0.52], [0.09, 0.55], [0.0, 0.555]]
    .map(([r, y]) => new THREE.Vector2(r, y + 0.05));
  const bodyGeo = new THREE.LatheGeometry(prof, 96);
  // 縞模様を高さ方向に貼る (uv.y は経路に沿う)
  const body = cast(new THREE.Mesh(bodyGeo, new THREE.MeshPhysicalMaterial({ map: topTexture(), roughness: 0.35, clearcoat: 0.8, clearcoatRoughness: 0.15, envMapIntensity: 0.9 })));
  body.material.map.rotation = Math.PI / 2; body.material.map.center.set(0.5, 0.5);
  spin.add(body);
  // 芯棒 (金属) と先端
  const metal = new THREE.MeshStandardMaterial({ color: '#e6e9ee', metalness: 1, roughness: 0.15, envMapIntensity: 1.2 });
  const shaft = cast(new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.035, 0.42, 32), metal)); shaft.position.y = 0.8; spin.add(shaft);
  const knob = cast(new THREE.Mesh(new THREE.SphereGeometry(0.05, 32, 16), metal)); knob.position.y = 1.0; spin.add(knob);
  const tip = cast(new THREE.Mesh(new THREE.ConeGeometry(0.03, 0.07, 24), metal)); tip.rotation.x = Math.PI; tip.position.y = 0.035; spin.add(tip);
  // 回転が分かる目印 (上面の白い点)
  const dot = new THREE.Mesh(new THREE.SphereGeometry(0.035, 16, 12), new THREE.MeshStandardMaterial({ color: '#ffffff', emissive: '#ffffff', emissiveIntensity: 0.4 }));
  dot.position.set(0.25, 0.56, 0); spin.add(dot);
  const axisTop = new THREE.Object3D(); axisTop.position.y = 1.35; spin.add(axisTop);
  return { root, tilt, spin, axisTop };
}
