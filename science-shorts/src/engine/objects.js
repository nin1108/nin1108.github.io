// 天候アイコン用の 3D 雨雲
import * as THREE from 'three';
import { rng } from './util.js';

export function createCloud(seed = 1, dark = 0.0) {
  const r = rng(seed);
  const g = new THREE.Group();
  const top = new THREE.MeshStandardMaterial({ color: new THREE.Color().setHSL(0.58, 0.12, 0.93 - dark * 0.25), roughness: 0.95, metalness: 0, envMapIntensity: 0.6 });
  const bottom = new THREE.MeshStandardMaterial({ color: new THREE.Color().setHSL(0.6, 0.16, 0.72 - dark * 0.3), roughness: 1, metalness: 0, envMapIntensity: 0.4 });
  const geo = new THREE.IcosahedronGeometry(1, 4);
  const puffs = [
    [0, 0.25, 0, 0.62], [-0.55, 0.05, 0.05, 0.45], [0.55, 0.08, -0.04, 0.48], [-0.25, 0.48, -0.08, 0.42],
    [0.3, 0.5, 0.05, 0.4], [0.95, -0.05, 0.05, 0.32], [-0.95, -0.08, 0.0, 0.3], [0.05, 0.02, 0.32, 0.45], [0.0, 0.02, -0.3, 0.42],
  ];
  for (const [x, y, z, s] of puffs) {
    const j = 0.9 + r() * 0.2;
    const m = new THREE.Mesh(geo, y < 0.1 ? bottom : top);
    m.position.set(x, y, z); m.scale.set(s * j, s * j * 0.86, s * j);
    m.castShadow = true; g.add(m);
  }
  // 底面を平らにする
  const flat = new THREE.Mesh(new THREE.CylinderGeometry(1.05, 0.95, 0.12, 40), bottom);
  flat.position.y = -0.18; flat.scale.set(1.0, 1, 0.42); flat.castShadow = true; g.add(flat);
  return g;
}
