// 衛星地図 (NASA Blue Marble) / 海面水温レイヤー (NOAA OISST) / 地表デカール
import * as THREE from 'three';

const loader = new THREE.TextureLoader();
const load = url => new Promise((res, rej) => loader.load(url, res, undefined, rej));

// 地図タイル用シェーダ: 明るさ・彩度・コントラストを一括制御 (トーンマッピング対象外)
const mapVS = `varying vec2 vUv; varying vec3 vW; void main(){ vUv = uv; vec4 w = modelMatrix*vec4(position,1.0); vW = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }`;
const mapFS = `
uniform sampler2D map; uniform float uBright; uniform float uSat; uniform vec2 uEdge; uniform vec3 uBg; varying vec2 vUv; varying vec3 vW;
void main(){
  vec3 c = texture2D(map, vUv).rgb;
  float my = -vW.z;
  float edge = smoothstep(uEdge.y, uEdge.y - 14.0, my) * smoothstep(uEdge.x, uEdge.x + 6.0, my);
  c = mix(uBg, c, edge);
  float l = dot(c, vec3(0.2126,0.7152,0.0722));
  c = mix(vec3(l), c, uSat) * uBright;
  gl_FragColor = vec4(c, 1.0);
  #include <colorspace_fragment>
}`;

export async function createMap(scene, renderer, base) {
  const meta = await (await fetch(base + 'assets/build/map_meta.json')).json();
  const uniforms = { uBright: { value: 1 }, uSat: { value: 1 } };
  const aniso = Math.min(8, renderer.capabilities.getMaxAnisotropy());
  const group = new THREE.Group();
  const add = async (m, h, order) => {
    const tex = await load(base + 'assets/build/' + m.file);
    tex.colorSpace = THREE.SRGBColorSpace;
    tex.anisotropy = aniso;
    tex.minFilter = THREE.LinearMipmapLinearFilter;
    tex.generateMipmaps = true;
    const w = m.x1 - m.x0, d = m.y1 - m.y0;
    const geo = new THREE.PlaneGeometry(w, d);
    geo.rotateX(-Math.PI / 2);
    const mat = new THREE.ShaderMaterial({
      uniforms: { map: { value: tex }, uBright: uniforms.uBright, uSat: uniforms.uSat, uEdge: { value: new THREE.Vector2(meta.base.y0, meta.base.y1) }, uBg: { value: new THREE.Color('#02090e') } },
      vertexShader: mapVS, fragmentShader: mapFS, toneMapped: false,
    });
    const mesh = new THREE.Mesh(geo, mat);
    mesh.position.set((m.x0 + m.x1) / 2, h, -(m.y0 + m.y1) / 2);
    mesh.renderOrder = order;
    group.add(mesh);
  };
  await add(meta.base, 0, 0);
  let k = 0;
  for (const d of meta.detail) await add(d, 0.004 + 0.002 * k++, 1);
  scene.add(group);
  // 地図の外側 (宇宙のような暗い背景)
  scene.background = new THREE.Color('#02090e');
  return { group, uniforms, meta };
}

// 海面水温平年差レイヤー: 東進するリビール + 前線の発光
export async function createSST(scene, base) {
  const meta = await (await fetch(base + 'assets/build/sst_meta.json')).json();
  const tex = await load(base + 'assets/build/' + meta.file);
  tex.colorSpace = THREE.NoColorSpace; tex.generateMipmaps = true; tex.minFilter = THREE.LinearMipmapLinearFilter;
  const cmap = await load(base + 'assets/build/' + meta.cmap);
  cmap.colorSpace = THREE.SRGBColorSpace; cmap.wrapS = cmap.wrapT = THREE.ClampToEdgeWrapping; cmap.generateMipmaps = false; cmap.minFilter = THREE.LinearFilter;
  const u = {
    tex: { value: tex }, cmap: { value: cmap }, vmin: { value: meta.vmin }, vmax: { value: meta.vmax },
    front: { value: -400 }, westEdge: { value: -280 }, gain: { value: 1 }, opacity: { value: 0 }, time: { value: 0 },
    frontGlow: { value: 0 },
  };
  const w = meta.x1 - meta.x0, d = meta.y1 - meta.y0;
  const geo = new THREE.PlaneGeometry(w, d); geo.rotateX(-Math.PI / 2);
  const mat = new THREE.ShaderMaterial({
    uniforms: u, transparent: true, depthWrite: false, toneMapped: false,
    vertexShader: `varying vec2 vUv; varying vec3 vW; void main(){ vUv=uv; vec4 w = modelMatrix*vec4(position,1.0); vW=w.xyz; gl_Position=projectionMatrix*viewMatrix*w; }`,
    fragmentShader: `
      uniform sampler2D tex; uniform sampler2D cmap; uniform float vmin, vmax, front, westEdge, gain, opacity, time, frontGlow;
      varying vec2 vUv; varying vec3 vW;
      float h(vec2 p){ return fract(sin(dot(p, vec2(127.1,311.7)))*43758.5453); }
      float n2(vec2 p){ vec2 i=floor(p), f=fract(p); f=f*f*(3.0-2.0*f);
        return mix(mix(h(i),h(i+vec2(1,0)),f.x), mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x), f.y); }
      void main(){
        vec4 s = texture2D(tex, vUv);
        float v = mix(vmin, vmax, s.r) * gain;
        vec4 c = texture2D(cmap, vec2(clamp((v - vmin)/(vmax - vmin), 0.0, 1.0), 0.5));
        float x = vW.x;
        // 前線の揺らぎ (自然な境界)
        float wob = (n2(vec2(vW.z*0.18, time*0.6)) - 0.5) * 7.0 + (n2(vec2(vW.z*0.6, 3.0)) - 0.5) * 3.0;
        float wob2 = (n2(vec2(vW.z*0.07, 1.7)) - 0.5) * 18.0;
        float rev = smoothstep(front + 6.0, front - 20.0, x + wob + wob2) * smoothstep(westEdge - 15.0, westEdge, x);
        float my = -vW.z; rev *= smoothstep(78.0, 66.0, my) * smoothstep(-74.0, -60.0, my) * smoothstep(-268.0, -255.0, x) * smoothstep(-22.0, -32.0, x);
        float a = c.a * s.g * rev * opacity;
        // 前線付近の発光 (暖水域が広がる瞬間を強調)
        float edge = exp(-pow((x + wob + wob2 - front + 6.0) / 7.0, 2.0)) * smoothstep(0.8, 2.2, v) * s.g * smoothstep(40.0, 10.0, abs(my));
        vec3 col = c.rgb + vec3(1.0, 0.55, 0.25) * edge * frontGlow * 0.6;
        a = max(a, edge * frontGlow * 0.45 * opacity);
        gl_FragColor = vec4(col, a);
        #include <colorspace_fragment>
      }`,
  });
  const mesh = new THREE.Mesh(geo, mat);
  mesh.position.set((meta.x0 + meta.x1) / 2, 0.05, -(meta.y0 + meta.y1) / 2);
  mesh.renderOrder = 5;
  scene.add(mesh);
  return { mesh, u, meta };
}

// 汎用デカール (地表に貼る発光パッチ)。kind: 'warm' | 'cold' | 'dry' | 'shadow'
const decalFS = `
uniform vec3 colA; uniform vec3 colB; uniform float opacity; uniform float time; uniform float kind; uniform float seed;
varying vec2 vUv;
float h(vec2 p){ return fract(sin(dot(p, vec2(127.1,311.7)))*43758.5453); }
float n2(vec2 p){ vec2 i=floor(p), f=fract(p); f=f*f*(3.0-2.0*f);
  return mix(mix(h(i),h(i+vec2(1,0)),f.x), mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x), f.y); }
float fbm(vec2 p){ float a=0.5, s=0.0; for(int i=0;i<5;i++){ s+=a*n2(p); p*=2.03; a*=0.5; } return s; }
vec2 vor(vec2 p){ vec2 i=floor(p), f=fract(p); float d1=8.0, d2=8.0;
  for(int y=-1;y<=1;y++) for(int x=-1;x<=1;x++){ vec2 g=vec2(x,y); vec2 o=vec2(h(i+g+seed), h(i+g+seed+7.1));
    float d=length(g+o-f); if(d<d1){ d2=d1; d1=d; } else if(d<d2) d2=d; }
  return vec2(d1,d2); }
void main(){
  vec2 p = vUv*2.0-1.0; float r = length(p);
  if (kind < 0.5) { // シャドウ (接地影)
    float a = exp(-r*r*3.2) * opacity; gl_FragColor = vec4(0.0,0.02,0.04,a); return; }
  float n = fbm(vUv*4.0 + vec2(time*0.15, -time*0.05) + seed);
  float body = smoothstep(1.0, 0.25, r + (n-0.5)*0.55);
  vec3 col = mix(colA, colB, smoothstep(0.2, 0.9, n + (1.0-r)*0.4));
  float a = body * (0.55 + 0.45*n);
  if (kind > 2.5) { // 乾燥: 地割れ模様
    vec2 v = vor(vUv*7.0);
    float crack = 1.0 - smoothstep(0.02, 0.09, v.y - v.x);
    col = mix(col, vec3(0.16,0.05,0.02), crack*0.75*body);
    a = max(a*0.85, crack*body*0.8);
  }
  gl_FragColor = vec4(col, a*opacity);
  #include <colorspace_fragment>
}`;

export function createDecal(scene, { kind = 'warm', w = 10, d = 10, colA = '#FF8A2A', colB = '#FFD447', seed = 1, blending = 'normal', order = 6 }) {
  const kinds = { shadow: 0, warm: 1, cold: 2, dry: 3 };
  const u = {
    colA: { value: new THREE.Color(colA) }, colB: { value: new THREE.Color(colB) }, opacity: { value: 0 },
    time: { value: 0 }, kind: { value: kinds[kind] }, seed: { value: seed },
  };
  const geo = new THREE.PlaneGeometry(1, 1); geo.rotateX(-Math.PI / 2);
  const mat = new THREE.ShaderMaterial({
    uniforms: u, transparent: true, depthWrite: false, toneMapped: false,
    blending: blending === 'add' ? THREE.AdditiveBlending : THREE.NormalBlending,
    vertexShader: `varying vec2 vUv; void main(){ vUv=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.0); }`,
    fragmentShader: decalFS,
  });
  const mesh = new THREE.Mesh(geo, mat);
  mesh.scale.set(w, 1, d);
  mesh.position.y = 0.08;
  mesh.renderOrder = order;
  scene.add(mesh);
  return { mesh, u };
}
