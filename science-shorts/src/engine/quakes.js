// 震源の点群レイヤー (USGS カタログ)。各点は出現時刻を持ち、ポップ + 閃光で現れる。
// mode: 0 = 規模で発光 (白〜橙), 1 = 震源の深さで色分け, 2 = 世界図 (枠内を赤く強調)
import * as THREE from 'three';

const VS = `
attribute float aMag; attribute float aDepth; attribute float aT; attribute float aHi;
uniform float uTime; uniform float uPx; uniform float uMode; uniform float uMagMin; uniform float uMagK; uniform float uFade;
varying float vA; varying vec3 vCol; varying float vFlash;
vec3 depthCol(float d){
  // 0km 赤 → 60km 橙 → 150km 黄 → 300km 水色 → 600km 青紫
  vec3 c0 = vec3(1.0,0.30,0.13), c1 = vec3(1.0,0.60,0.18), c2 = vec3(1.0,0.83,0.28), c3 = vec3(0.22,0.74,0.97), c4 = vec3(0.42,0.32,0.95);
  if (d < 60.0) return mix(c0, c1, d/60.0);
  if (d < 150.0) return mix(c1, c2, (d-60.0)/90.0);
  if (d < 300.0) return mix(c2, c3, (d-150.0)/150.0);
  return mix(c3, c4, clamp((d-300.0)/300.0, 0.0, 1.0));
}
void main(){
  float u = uTime - aT;
  vec4 mv = modelViewMatrix * vec4(position, 1.0);
  gl_Position = projectionMatrix * mv;
  if (u < 0.0) { gl_PointSize = 0.0; vA = 0.0; return; }
  // 0 → 1.08 → 1.0 のポップ
  float p = u < 0.12 ? 1.08 * (1.0 - pow(1.0 - u/0.12, 3.0)) : mix(1.08, 1.0, clamp((u-0.12)/0.15, 0.0, 1.0));
  vFlash = exp(-u * 7.0);
  float s = (2.6 + max(0.0, aMag - uMagMin) * uMagK) * uPx;
  gl_PointSize = s * p * (1.0 + 1.6 * vFlash) * 2.2;  // 2.2 = ハロー分の余白
  vA = uFade;
  if (uMode < 0.5) vCol = mix(vec3(1.0,0.62,0.25), vec3(1.0,0.95,0.85), clamp((aMag-5.0)/2.0, 0.0, 1.0));
  else if (uMode < 1.5) vCol = depthCol(aDepth);
  else vCol = aHi > 0.5 ? vec3(1.0,0.22,0.16) : vec3(0.75,0.9,1.0);
}`;
const FS = `
varying float vA; varying vec3 vCol; varying float vFlash;
void main(){
  if (vA <= 0.001) discard;
  vec2 c = gl_PointCoord * 2.0 - 1.0; float r = length(c) * 2.2;  // r=1 がコアの縁
  float core = smoothstep(1.0, 0.75, r);
  float halo = exp(-r * r * 0.9) * 0.55;
  float ring = vFlash * smoothstep(0.25, 0.0, abs(r - (1.0 + (1.0 - vFlash) * 1.1))) * 0.9;
  vec3 col = mix(vCol, vec3(1.0), 0.35 * core + 0.6 * vFlash * core);
  float a = max(core * 0.95, halo + ring) * vA;
  if (a < 0.003) discard;
  gl_FragColor = vec4(col, a);
  #include <colorspace_fragment>
}`;

// data: [[x, y, mag, depth, extra], ...], schedule(i, row) → 出現時刻 (秒)
export function createQuakeLayer(scene, data, { schedule, mode = 0, magMin = 4.5, magK = 3.2, h = 0.3, order = 9 }) {
  const n = data.length;
  const pos = new Float32Array(n * 3), mag = new Float32Array(n), dep = new Float32Array(n), tt = new Float32Array(n), hi = new Float32Array(n);
  // 大きい地震を後に描く (手前に来る)
  const idx = [...data.keys()].sort((a, b) => data[a][2] - data[b][2]);
  idx.forEach((i, k) => {
    const r = data[i];
    pos[k * 3] = r[0]; pos[k * 3 + 1] = h + r[2] * 0.01; pos[k * 3 + 2] = -r[1];
    mag[k] = r[2]; dep[k] = r[3]; hi[k] = r[4] || 0; tt[k] = schedule(i, r);
  });
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  g.setAttribute('aMag', new THREE.BufferAttribute(mag, 1));
  g.setAttribute('aDepth', new THREE.BufferAttribute(dep, 1));
  g.setAttribute('aT', new THREE.BufferAttribute(tt, 1));
  g.setAttribute('aHi', new THREE.BufferAttribute(hi, 1));
  const u = { uTime: { value: 0 }, uPx: { value: 1 }, uMode: { value: mode }, uMagMin: { value: magMin }, uMagK: { value: magK }, uFade: { value: 1 } };
  const mat = new THREE.ShaderMaterial({ uniforms: u, vertexShader: VS, fragmentShader: FS, transparent: true, depthWrite: false, depthTest: false, toneMapped: false });
  const pts = new THREE.Points(g, mat);
  pts.frustumCulled = false; pts.renderOrder = order;
  scene.add(pts);
  return { pts, u };
}
