// The island: turtle-shaped terrain, biomes, ocean, sky, weather, grass and scattered scenery.
import * as THREE from 'three';
import { L as T } from './i18n.js';
export const SIZE = 720, HALF = 360;
const lerp = (a, b, t) => a + (b - a) * t; export const clamp = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x; export const smooth = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
export function rng(s) { return () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
function h2(x, y) { let h = Math.imul(x, 374761393) ^ Math.imul(y, 668265263); h = Math.imul(h ^ h >>> 13, 1274126177); return ((h ^ h >>> 16) >>> 0) / 4294967296; }
export function vn(x, y) { const a = Math.floor(x), b = Math.floor(y), u = x - a, v = y - b, s = u * u * (3 - 2 * u), t = v * v * (3 - 2 * v); return lerp(lerp(h2(a, b), h2(a + 1, b), s), lerp(h2(a, b + 1), h2(a + 1, b + 1), s), t); }
export function fbm(x, y, o = 4) { let s = 0, a = .5, n = 0; for (let i = 0; i < o; i++) { s += a * vn(x, y); n += a; a *= .5; x = x * 2.03 + 17.1; y = y * 2.03 + 9.7; } return s / n; }
// ---- silhouette: body, head (north), four fins, tail. sd > 0 is land, in metres from the shore.
const LOBES = [[0, 10, 172, 208, 0], [0, -262, 44, 72, 0], [-196, -118, 100, 40, -.62], [196, -118, 100, 40, .62], [-158, 188, 78, 34, .72], [158, 188, 78, 34, -.72], [0, 254, 22, 62, 0]];
export function shore(x, z) {
  let m = -1e9; for (const [a, b, rx, rz, r] of LOBES) { const c = Math.cos(r), s = Math.sin(r), dx = x - a, dz = z - b, u = (dx * c - dz * s) / rx, v = (dx * s + dz * c) / rz, d = (1 - Math.hypot(u, v)) * Math.min(rx, rz), k = 22, h = clamp(.5 + .5 * (d - m) / k); m = m < -1e8 ? d : lerp(m, d, h) + k * h * (1 - h); }
  return m + (fbm(x * .022 + 3, z * .022 + 8, 4) - .5) * 26;
}
// biomes: 0 meadow, 1 jungle, 2 fen, 3 shellcrown
export const BIO = [[14, 128, 112], [-122, 8, 104], [128, 30, 98], [0, -104, 118]];
export const BNAME = [T('Fernreach', '蕨原'), T('The Deepgreen', '深绿林'), T('The Sunken Fen', '沉水泽'), T('The Shellcrown', '甲冠高地'), T('The Shore', '海岸')];
export function weights(x, z) { const wx = x + (fbm(x * .018, z * .018, 3) - .5) * 56, wz = z + (fbm(x * .018 + 40, z * .018 + 9, 3) - .5) * 56; let s = 0; const w = BIO.map(([a, b, r]) => { const d = Math.hypot(wx - a, wz - b) / r, v = Math.exp(-d * d * 2.4) + 1e-9; s += v; return v; }); return w.map(v => v / s); }
export function biomeAt(x, z) { if (getH(x, z) < 2.1 && shore(x, z) < 30) return 4; const w = weights(x, z); let k = 0; for (let i = 1; i < 4; i++) if (w[i] > w[k]) k = i; return k; }
// hexagonal scutes: distance to the nearest plate edge (0 at seam .. 1 at centre)
function hex(x, z, s) { const q = (Math.sqrt(3) / 3 * x - z / 3) / s, r = 2 / 3 * z / s; let a = Math.round(q), c = Math.round(r), b = Math.round(-q - r); const da = Math.abs(a - q), dc = Math.abs(c - r), db = Math.abs(b + q + r); if (da > db && da > dc) a = -b - c; else if (dc >= db) c = -a - b; const cx = s * (Math.sqrt(3) * a + Math.sqrt(3) / 2 * c), cz = s * 1.5 * c, dx = Math.abs(x - cx), dz = Math.abs(z - cz); return { e: 1 - Math.max(dx, dx * .5 + dz * .866) / (s * .866), cx, cz }; }
export const POOLS = [[52, 104, 21], [-116, 60, 15], [96, 64, 17], [150, 4, 16], [-52, 176, 9]];
export const ARENA = { skirl: [-158, -36, 24, 8.5], cragbuck: [74, -128, 24, 0], dredgemaw: [146, 76, 26, .7] }, CROWN = [0, -100];
const dome = (x, z) => { const d = Math.hypot(x, (z + 100) * 1.02) / 150; return 58 * Math.exp(-d * d * 2.3); };
function genH(x, z, w) {
  const sd = shore(x, z), n = fbm(x * .011, z * .011, 5), n2 = fbm(x * .04 + 5, z * .04, 4); if (sd < 0) return Math.max(-22, sd * .16 + sd * smooth(-8, -60, sd) * .22 + (n2 - .5) * 1.2);
  const hx = hex(x + (n2 - .5) * 5, z + (n2 - .5) * 5, 19), D = dome(x, z), h = [3.4 + (n - .5) * 7 + n2 * 1.3, 6.4 + (n - .4) * 15 + n2 * 2.2, .75 + (n2 - .5) * 2.4 + (n - .5) * 2.2, 6 + D * .55 + dome(hx.cx, hx.cz) * .45 + smooth(0, .42, hx.e) * 3.4 + n2 * .8];
  let y = 0; for (let i = 0; i < 4; i++) y += h[i] * w[i]; const inl = smooth(4, 46, sd); y = lerp(.15 + sd * .085, Math.max(y, .35 - w[2] * .9), inl);
  for (const [a, b, r] of POOLS) { const d = Math.hypot(x - a, z - b) + (n2 - .5) * 7; y = lerp(-1.9, y, smooth(r * .55, r * 1.35, d)); }
  { const d = Math.hypot(x, z + 100); y = lerp(63.5, y, smooth(11, 25, d)); }
  for (const k in ARENA) { const [a, b, r, l] = ARENA[k], d = Math.hypot(x - a, z - b); if (d < r * 1.7) y = lerp(l || 34, y, smooth(r * .8, r * 1.7, d)); }
  for (const [a, b, r, l] of FLAT) { const d = Math.hypot(x - a, z - b); if (d < r * 1.8) y = lerp(l, y, smooth(r * .7, r * 1.8, d)); }
  return y;
}
const FLAT = [[8, 196, 15, 2.5], [30, 150, 16, 3.6], [0, -262, 12, 5]];
export const START = [6, 214], WRECK = [19, 224];
export const N = 361, STEP = SIZE / (N - 1), H = new Float32Array(N * N);
export function getH(x, z) { const u = clamp((x + HALF) / STEP, 0, N - 1.001), v = clamp((z + HALF) / STEP, 0, N - 1.001), i = u | 0, j = v | 0, a = u - i, b = v - j, k = j * N + i; return a + b < 1 ? H[k] + (H[k + 1] - H[k]) * a + (H[k + N] - H[k]) * b : H[k + N + 1] + (H[k + N] - H[k + N + 1]) * (1 - a) + (H[k + 1] - H[k + N + 1]) * (1 - b); }
export function normalAt(x, z, o = new THREE.Vector3()) { return o.set(getH(x - 1, z) - getH(x + 1, z), 2, getH(x, z - 1) - getH(x, z + 1)).normalize(); }
export const fresh = (x, z) => shore(x, z) > 26; // lakes and pools; the sea is not for drinking
// ---- colliders + interactables in a hash grid
const GRID = new Map(), CELL = 10, key = (x, z) => Math.floor(x / CELL) * 1000 + Math.floor(z / CELL);
export function addCol(o) { const k = key(o.x, o.z); (GRID.get(k) || GRID.set(k, []).get(k)).push(o); return o; }
export function delCol(o) { const a = GRID.get(key(o.x, o.z)); if (a) { const i = a.indexOf(o); if (i >= 0) a.splice(i, 1); } }
export function near(x, z, r, fn) { for (let i = Math.floor((x - r) / CELL); i <= Math.floor((x + r) / CELL); i++) for (let j = Math.floor((z - r) / CELL); j <= Math.floor((z + r) / CELL); j++) { const a = GRID.get(i * 1000 + j); if (a) for (const o of a) fn(o); } }
export function pushOut(p, r) { near(p.x, p.z, r + 6, o => { if (!o.r || o.off) return; const dx = p.x - o.x, dz = p.z - o.z, d = Math.hypot(dx, dz), m = r + o.r; if (d < m && d > 1e-4 && !(p.y > (o.top ?? 1e9))) { p.x = o.x + dx / d * m; p.z = o.z + dz / d * m; } }); }
// ---- shared shader bits
export const U = { time: { value: 0 }, wind: { value: 1 }, noise: { value: null }, center: { value: new THREE.Vector3() }, wet: { value: 0 }, glow: { value: 1 }, calm: { value: 0 }, flow: { value: new THREE.Vector2() } };
{ const s = 128, d = new Uint8Array(s * s * 4), pv = (x, y, f) => { const a = Math.floor(x), b = Math.floor(y), u = x - a, v = y - b, S = u * u * (3 - 2 * u), T = v * v * (3 - 2 * v), q = (i, j) => h2((i % f + f) % f + f * 31, (j % f + f) % f); return lerp(lerp(q(a, b), q(a + 1, b), S), lerp(q(a, b + 1), q(a + 1, b + 1), S), T); };
  for (let j = 0; j < s; j++) for (let i = 0; i < s; i++) { let a = 0, n = 0, am = .5; for (const f of [4, 8, 16, 32, 64]) { a += am * pv(i / s * f, j / s * f, f); n += am; am *= .62; } const k = (j * s + i) * 4; d[k] = a / n * 255; d[k + 1] = pv(i / s * 16, j / s * 16, 16) * 255; d[k + 2] = pv(i / s * 6, j / s * 6, 6) * 255; d[k + 3] = 255; }
  const t = new THREE.DataTexture(d, s, s); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.needsUpdate = true; U.noise.value = t; }
// Adds grain + bump to vertex-coloured models, plus optional wind sway.
export function detail(m, { scale = .5, amt = .35, bump = .5, sway = 0, soft = false } = {}) {
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, { uNz: U.noise, uTime: U.time, uWind: U.wind, uFlash: m.userData.flash || (m.userData.flash = { value: 0 }) });
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vOp;varying vec3 vOn;uniform float uTime,uWind;').replace('#include <begin_vertex>', `#include <begin_vertex>
      vOp=position*${scale.toFixed(3)};vOn=abs(normal);${sway ? `
      #ifdef USE_INSTANCING
      vec3 ip=(instanceMatrix*vec4(position,1.)).xyz;
      #else
      vec3 ip=(modelMatrix*vec4(position,1.)).xyz;
      #endif
      float sw=${sway.toFixed(3)}*uWind*max(0.,position.y);transformed.x+=sin(uTime*1.6+ip.x*.35+ip.z*.2+position.y*.5)*sw;transformed.z+=cos(uTime*1.25+ip.z*.4)*sw*.7;` : ''}`);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec3 vOp;varying vec3 vOn;uniform sampler2D uNz;uniform float uFlash;
      float tri(vec3 p){vec3 w=vOn*vOn;w/=(w.x+w.y+w.z+1e-4);return dot(w,vec3(texture2D(uNz,p.zy).r,texture2D(uNz,p.xz).r,texture2D(uNz,p.xy).r));}`)
      .replace('#include <color_fragment>', `#include <color_fragment>\nfloat gr=tri(vOp);diffuseColor.rgb*=1.+(gr-.5)*${(amt * 2.4).toFixed(3)};`)
      .replace('#include <normal_fragment_maps>', bump ? `#include <normal_fragment_maps>\n{vec3 dx=dFdx(-vViewPosition),dy=dFdy(-vViewPosition);float hx=dFdx(gr),hy=dFdy(gr);vec3 r1=cross(dy,normal),r2=cross(normal,dx);float dt=dot(dx,r1);vec3 g=sign(dt)*(hx*r1+hy*r2);normal=normalize(abs(dt)*normal-${(bump * .16).toFixed(3)}*g);}` : '#include <normal_fragment_maps>')
      .replace('#include <opaque_fragment>', 'outgoingLight=mix(outgoingLight,vec3(1.,.93,.8)*1.2,uFlash);\n#include <opaque_fragment>');
    if (soft) s.fragmentShader = s.fragmentShader.replace('#include <normal_fragment_begin>', THREE.ShaderChunk.normal_fragment_begin.replace('float faceDirection = gl_FrontFacing ? 1.0 : - 1.0;', 'float faceDirection = 1.0;'));
  };
  m.customProgramCacheKey = () => 'd' + [scale, amt, bump, sway, soft]; return m;
}
export class World {
  constructor(scene, lib, high) { this.scene = scene; this.lib = lib; this.high = high; this.chunks = []; this.nodes = []; this.falling = []; this.rain = 0; this.nextRain = 240; this.tm = .3; this.fires = []; }
  init() {
    for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) { const x = -HALF + i * STEP, z = -HALF + j * STEP; H[j * N + i] = genH(x, z, weights(x, z)); }
    this.colorMap(); this.terrain(); this.water(); this.skyDome(); this.lights(); this.scatter(); this.grass(); this.weather();
  }
  colorMap() {
    const S = 512, d = new Uint8Array(S * S * 4), c = new THREE.Color(), t = new THREE.Color(), C = s => new THREE.Color(s);
    const P = [[C('#5c9136'), C('#a8b64a')], [C('#2c5c2c'), C('#5d8a34')], [C('#4c6136'), C('#8a8a4c')], [C('#5f8a76'), C('#a9bf8c')]], sand = C('#ecd6a2'), wet = C('#b89a68'), seam = C('#33534e'), snow = C('#cfdde6'), mud = C('#5a4a34');
    for (let j = 0; j < S; j++) for (let i = 0; i < S; i++) {
      const x = -HALF + (i + .5) / S * SIZE, z = -HALF + (j + .5) / S * SIZE, w = weights(x, z), n = fbm(x * .05, z * .05, 4), n2 = fbm(x * .04 + 5, z * .04, 4), k = (j * S + i) * 4, y = getH(x, z), sd = shore(x, z); c.setRGB(0, 0, 0); for (let b = 0; b < 4; b++) { t.copy(P[b][0]).lerp(P[b][1], smooth(.32, .68, n)); c.r += t.r * w[b]; c.g += t.g * w[b]; c.b += t.b * w[b]; }
      const hx = hex(x + (n2 - .5) * 5, z + (n2 - .5) * 5, 19), sm = (1 - smooth(.02, .16, hx.e)) * smooth(.35, .7, w[3]); c.lerp(seam, sm * .8); const sn = smooth(46, 57, y + (n - .5) * 16) * (1 - sm * .85); c.lerp(snow, sn);
      const bs = 1 - smooth(16, 32, sd + (n - .5) * 16); c.lerp(sand, bs * (y < 4 ? 1 : 0)); c.lerp(wet, (1 - smooth(-.3, .7, y)) * .7 * bs); let pd = 1e9; for (const [a, b, r] of POOLS) pd = Math.min(pd, Math.hypot(x - a, z - b) - r); c.lerp(mud, (1 - smooth(0, 5, pd)) * .6 * (1 - bs)); const ar = Math.min(...Object.values(ARENA).map(([a, b, r]) => Math.hypot(x - a, z - b) / r)); c.lerp(mud, (1 - smooth(.55, 1, ar + (n - .5) * .5)) * .55);
      const gr = (w[0] + w[1] * .75 + w[2] * .8 + w[3] * .5) * smooth(.5, 1.3, y) * smooth(24, 38, sd + (n - .5) * 16) * (1 - sn) * (1 - sm) * smooth(.24, .46, n + .12) * smooth(.5, 1, ar) * smooth(0, 4, pd);
      d[k] = c.r ** .4545 * 255; d[k + 1] = c.g ** .4545 * 255; d[k + 2] = c.b ** .4545 * 255; d[k + 3] = clamp(gr) * 255; }
    const x = this.cmap = new THREE.DataTexture(d, S, S); x.magFilter = x.minFilter = THREE.LinearFilter; x.needsUpdate = true;
    const hm = this.hmap = new THREE.DataTexture(new Float32Array(H), N, N, THREE.RedFormat, THREE.FloatType); hm.magFilter = hm.minFilter = THREE.NearestFilter; hm.needsUpdate = true;
  }
  terrain() {
    const g = new THREE.PlaneGeometry(SIZE, SIZE, N - 1, N - 1).rotateX(-Math.PI / 2), p = g.attributes.position; for (let i = 0; i < p.count; i++) p.setY(i, H[i]); g.computeVertexNormals();
    // render in tiles so far tiles are culled
    const T = 10, q = (N - 1) / T, nm = g.attributes.normal; this.tiles = [];
    const m = this.tmat = new THREE.MeshStandardMaterial({ roughness: .95 }); m.onBeforeCompile = s => {
      Object.assign(s.uniforms, { uC: { value: this.cmap }, uNz: U.noise, uWet: U.wet });
      s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vW;varying vec3 vN2;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvW=position;vN2=normal;');
      s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vW;varying vec3 vN2;uniform sampler2D uC,uNz;uniform float uWet;').replace('#include <color_fragment>', `
        vec4 bc=texture2D(uC,(vW.xz+${HALF}.)/${SIZE}.);vec3 col=pow(bc.rgb,vec3(2.2));float n1=texture2D(uNz,vW.xz*.11).r,n2=texture2D(uNz,vW.xz*.017).r,n3=texture2D(uNz,vW.xz*.6).r;
        float sl=1.-normalize(vN2).y;float rk=smoothstep(.16,.34,sl+(n1-.5)*.18);vec3 rc=mix(col*.55,vec3(.27,.25,.23),.55)*(.7+.9*texture2D(uNz,vec2((vW.x+vW.z)*.05,vW.y*.16)).r);
        float salt=0.;col*=.72+.38*n1+.34*(n3-.5)+.3*n2;col=mix(col,rc,rk*(1.-salt*.7));
        col=mix(col,vec3(.36,.33,.22),smoothstep(-.2,-5.,vW.y)*.8);float gr=n1*.6+n3*.5;diffuseColor.rgb=col*(1.-uWet*.3);`)
        .replace('#include <roughnessmap_fragment>', 'float roughnessFactor=mix(.95,.55,max(uWet*.7,salt*.6));').replace('#include <normal_fragment_maps>', '{vec3 dx=dFdx(-vViewPosition),dy=dFdy(-vViewPosition);float hx=dFdx(gr),hy=dFdy(gr);vec3 r1=cross(dy,normal),r2=cross(normal,dx);float dt=dot(dx,r1);vec3 g=sign(dt)*(hx*r1+hy*r2);normal=normalize(abs(dt)*normal-.11*g);}');
    };
    for (let a = 0; a < T; a++) for (let b = 0; b < T; b++) { const pos = new Float32Array((q + 1) ** 2 * 3), nor = new Float32Array(pos.length), ix = []; let top = -99; for (let j = 0; j <= q; j++) for (let i = 0; i <= q; i++) { const s = ((b * q + j) * N + a * q + i) * 3, k = (j * (q + 1) + i) * 3; for (let c = 0; c < 3; c++) { pos[k + c] = p.array[s + c]; nor[k + c] = nm.array[s + c]; } top = Math.max(top, p.array[s + 1]); if (i < q && j < q) { const v = j * (q + 1) + i; ix.push(v, v + q + 1, v + 1, v + 1, v + q + 1, v + q + 2); } }
      if (top < -13) continue; const t = new THREE.BufferGeometry(); t.setAttribute('position', new THREE.BufferAttribute(pos, 3)); t.setAttribute('normal', new THREE.BufferAttribute(nor, 3)); t.setIndex(ix); const o = new THREE.Mesh(t, m); o.receiveShadow = true; this.scene.add(o); this.tiles.push(o); }
    g.dispose();
  }
  water() {
    const m = this.wmat = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: .07, metalness: .05, transparent: true }); m.onBeforeCompile = s => { Object.assign(s.uniforms, { uTime: U.time, uNz: U.noise, uH: { value: this.hmap }, uFlow: U.flow }); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec2 vW;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvW=(modelMatrix*vec4(position,1.)).xz;');
      s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec2 vW;uniform float uTime;uniform vec2 uFlow;uniform sampler2D uNz,uH;').replace('#include <color_fragment>', `
        vec2 hu=(vW+${HALF}.)/${STEP.toFixed(4)};float dp=22.;if(hu.x>0.&&hu.y>0.&&hu.x<${N - 1}.&&hu.y<${N - 1}.){ivec2 hi=ivec2(floor(hu));vec2 hf=fract(hu);dp=-mix(mix(texelFetch(uH,hi,0).r,texelFetch(uH,hi+ivec2(1,0),0).r,hf.x),mix(texelFetch(uH,hi+ivec2(0,1),0).r,texelFetch(uH,hi+ivec2(1,1),0).r,hf.x),hf.y);}
        vec2 vN=vW+uFlow;float nn=texture2D(uNz,vN*.07+uTime*.02).r,n3=texture2D(uNz,vN*.21-uTime*.03).r;float ed=smoothstep(318.,357.,max(abs(vW.x),abs(vW.y)));float dq=dp+ed*20.+sin(uTime*.7+nn*5.)*.13;vec3 shal=vec3(.10,.62,.56),mid=vec3(.02,.30,.40),deep=vec3(.006,.085,.17);vec3 wc=mix(shal,mid,smoothstep(.4,5.,dq));wc=mix(wc,deep,smoothstep(4.,19.,dq));
        float foam=smoothstep(.24,.0,dq+(n3-.5)*.4)+smoothstep(.10,.0,abs(fract(dq*.55+uTime*.11+nn*.35)-.5)-.02)*smoothstep(1.9,.5,dq)*smoothstep(.42,.62,n3)*.7;float cap=smoothstep(.70,.78,texture2D(uNz,vN*.035+uTime*.012).r*.6+n3*.4)*smoothstep(5.,14.,dq);foam=clamp(foam+cap*.5,0.,1.);
        diffuseColor.rgb=mix(wc,vec3(.93,.97,.95),foam);diffuseColor.a=mix(smoothstep(-.03,.25,dq)*.55+smoothstep(.3,4.5,dq)*.4+smoothstep(5.,12.,dq)*.05,.95,foam*.8)*smoothstep(-.06,.05,dp);`)
        .replace('#include <normal_fragment_maps>', '{vec2 vN=vW+uFlow;vec2 a=vN*.10+vec2(uTime*.04,uTime*.03),b=vN*.27-vec2(uTime*.04,-uTime*.06);float e=.02;float q=texture2D(uNz,a).r*1.4+texture2D(uNz,b).r;float qx=texture2D(uNz,a+vec2(e,0.)).r*1.4+texture2D(uNz,b+vec2(e,0.)).r-q,qy=texture2D(uNz,a+vec2(0.,e)).r*1.4+texture2D(uNz,b+vec2(0.,e)).r-q;float far=1./(1.+length(vViewPosition)*.012);vec3 wn=normalize(vec3(-qx*.85*far,1.,-qy*.85*far));normal=normalize((viewMatrix*vec4(wn,0.)).xyz);}'); };
    const w = this.sea = new THREE.Mesh(new THREE.PlaneGeometry(5600, 5600).rotateX(-Math.PI / 2), m); w.receiveShadow = false; w.renderOrder = 1; this.scene.add(w);
  }
  skyDome() {
    this.sky = { top: new THREE.Color(), mid: new THREE.Color(), low: new THREE.Color(), sun: new THREE.Vector3(0, 1, 0), k: { value: 0 }, r: { value: 0 }, sc: new THREE.Color() }; const S = this.sky;
    const m = new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, depthTest: false, fog: false, uniforms: { a: { value: S.top }, b: { value: S.mid }, c: { value: S.low }, s: { value: S.sun }, sc: { value: S.sc }, night: S.k, rain: S.r, uTime: U.time, uNz: U.noise },
      vertexShader: 'varying vec3 d;void main(){d=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);gl_Position.z=gl_Position.w;}',
      fragmentShader: `varying vec3 d;uniform vec3 a,b,c,s,sc;uniform float night,rain,uTime;uniform sampler2D uNz;
      void main(){vec3 v=normalize(d);float h=v.y;vec3 col=mix(c,b,smoothstep(-.02,.22,h));col=mix(col,a,smoothstep(.15,.75,h));float sd=max(dot(v,s),0.);col+=sc*(pow(sd,6.)*.22+pow(sd,60.)*.35+smoothstep(.9993,.9997,sd)*4.)*(1.-rain*.85);
      vec3 mv=-s;float md=dot(v,mv);col+=vec3(.75,.8,1.)*night*(smoothstep(.9988,.9992,md)*.9*(.7+.5*texture2D(uNz,v.xy*3.).r)+pow(max(md,0.),90.)*.18)*(1.-rain);
      if(h>0.){vec2 q=v.xz/(h+.12);float cl=texture2D(uNz,q*.035+uTime*.0011).r*.65+texture2D(uNz,q*.11-uTime*.0016).r*.35;float k=smoothstep(.54-rain*.3,.74-rain*.22,cl)*smoothstep(0.,.18,h);vec3 cc=mix(mix(c,vec3(1.),.45)*(1.-.8*night)+sc*pow(sd,3.)*.35,b*.6+vec3(.04),smoothstep(.6,.86,cl)*.55+rain*.5);col=mix(col,cc,k*.85);
      vec3 g=floor(v*190.);float st=fract(sin(dot(g,vec3(12.9,78.2,37.7)))*43758.5);col+=vec3(.9,.95,1.)*step(.9975,st)*night*(1.-k)*(.5+.5*sin(uTime*2.+st*900.))*smoothstep(.02,.2,h)*(1.-rain);}
      gl_FragColor=vec4(col,1.);}` });
    this.dome = new THREE.Mesh(new THREE.SphereGeometry(900, 32, 20), m); this.dome.frustumCulled = false; this.dome.renderOrder = -10; this.scene.add(this.dome);
    this.scene.fog = new THREE.FogExp2(0x9ab0b8, 0.0030);
  }
  lights() {
    const s = this.sun = new THREE.DirectionalLight(0xffffff, 3); s.castShadow = this.high; s.shadow.mapSize.set(2048, 2048); const c = s.shadow.camera; c.left = c.bottom = -46; c.right = c.top = 46; c.near = 10; c.far = 260; s.shadow.bias = -.0006; s.shadow.normalBias = .06; this.scene.add(s, s.target);
    this.hemi = new THREE.HemisphereLight(0xffffff, 0x445533, 1); this.scene.add(this.hemi); this.fl = []; for (let i = 0; i < 2; i++) { const l = new THREE.PointLight(0xff8a3a, 0, 22, 1.7); this.scene.add(l); this.fl.push(l); }
  }
  // instanced props: list = [{x,z,s,ry,...}]; node lists can be hidden one by one
  place(name, list, { cast = true, far = 0, node = null } = {}) {
    const src = this.lib.world[name], low = this.lib.world[name + '_lo']; if (!src || !list.length) return; const B = new Map(), CS = far ? 72 : low ? 60 : 120, d = new THREE.Object3D(); for (const t of list) { const k = Math.floor((t.x + HALF) / CS) * 50 + Math.floor((t.z + HALF) / CS); (B.get(k) || B.set(k, []).get(k)).push(t); }
    for (const a of B.values()) for (const lod of low ? [0, 1] : [0]) { const ims = (lod ? low : src).map(({ geo, mat }) => { const im = new THREE.InstancedMesh(geo, mat, a.length); im.castShadow = cast && this.high && !lod; im.receiveShadow = this.high; return im; });
      a.forEach((t, i) => { t.y ??= getH(t.x, t.z); d.position.set(t.x, t.y - (t.sink || 0), t.z); d.rotation.set(t.tx || 0, t.ry || 0, t.tz || 0); d.scale.set(t.s, t.s * (t.sy || 1), t.s); d.updateMatrix(); ims.forEach(im => im.setMatrixAt(i, d.matrix)); if (node) { t.m = d.matrix.clone(); (t.ims ||= []).push(...ims.map(im => [im, i])); } });
      ims.forEach(im => { im.computeBoundingSphere(); this.scene.add(im); }); const bs = ims[0].boundingSphere; this.chunks.push({ ims, x: bs.center.x, z: bs.center.z, r: bs.radius, far, lod: low ? 1 + lod : 0 }); }
  }
  hideNode(t, hide) { const z = new THREE.Matrix4().makeScale(0, 0, 0); for (const [im, i] of t.ims) { im.setMatrixAt(i, hide ? z : t.m); im.instanceMatrix.needsUpdate = true; } t.gone = hide; }
  scatter() {
    const r = rng(77), L = {}, put = (n, o) => (L[n] || (L[n] = [])).push(o), dens = this.high ? 1 : .6, V = new THREE.Vector3(), S = (a, c) => a + (c - a) * r();
    const keep = (x, z, m) => { for (const [a, b, q] of [...FLAT, ...Object.values(ARENA)]) if (Math.hypot(x - a, z - b) < q * m) return false; return Math.hypot(x, z + 100) > 15; };
    const spaced = new Map(), ok = (x, z, d) => { const k = [Math.floor(x / 4), Math.floor(z / 4)]; for (let i = -2; i <= 2; i++) for (let j = -2; j <= 2; j++) for (const [a, b, c] of spaced.get((k[0] + i) * 1000 + k[1] + j) || []) if (Math.hypot(a - x, b - z) < Math.max(c, d)) return false; const q = k[0] * 1000 + k[1]; (spaced.get(q) || spaced.set(q, []).get(q)).push([x, z, d]); return true; };
    const trees = {}, node = (nm, kind, o) => { const t = { cd: 0, kind, nm, ...o, id: this.nodes.length }; (trees[nm] ||= []).push(t); this.nodes.push(t); addCol(t); return t; };
    ok(...WRECK, 9); ok(...START, 4); put('wreck', { x: WRECK[0], z: WRECK[1], s: 1, ry: .9, tz: .16, sink: .35 }); addCol({ x: WRECK[0], z: WRECK[1], r: 2.4 });
    for (let n = 0; n < 17000; n++) {
      const x = S(-318, 318), z = S(-345, 330), y = getH(x, z); if (y < -7) continue; const sd = shore(x, z), sl = 1 - normalAt(x, z, V).y, q = r(), ry = r() * 6.28, b = biomeAt(x, z);
      if (y < -1.2) { if (sd < 0 && sd > -60 && q < .16 && ok(x, z, 4)) put(q < .1 ? 'coral' : 'rock_a', { x, z, s: S(.8, 2), ry, sink: .2 }); continue; }
      const tree = (nm, s, cr, d, hp = 5) => { if (sl > .3 || y < .1 || !keep(x, z, 1.05) || !ok(x, z, d)) return; node(nm, 'tree', { x, z, s, ry, sink: .15, r: cr * s, tree: 1, hp, mh: hp }); }, rock = (nm, s, cr) => { if (!keep(x, z, 1) || !ok(x, z, 3)) return; put(nm, { x, z, s, ry, sink: .25 * s, sy: S(.7, 1.2) }); if (cr * s > .5) addCol({ x, z, r: cr * s, top: y + s * cr * 1.3 }); };
      if (b === 4) { if (sd < 2) continue; if (q < .05) tree(q < .03 ? 'palm_a' : 'palm_b', S(.85, 1.3), .24, 6, 4); else if (q < .065) rock('rock_a', S(.4, 1.3), .9); else if (q < .12 && ok(x, z, 1.5)) put('dunegrass', { x, z, s: S(.7, 1.3), ry }); else if (q < .15 && y < 1.5) put('shells', { x, z, s: S(.6, 1.1), ry }); }
      if (b === 0) { if (q < .05) tree(q < .034 ? 'tree_broad' : 'tree_bloom', S(.8, 1.35), .4, 7.5, 5); else if (q < .06) tree('palm_a', S(.9, 1.2), .24, 7, 4); else if (q < .075) rock(q < .068 ? 'rock_a' : 'rock_b', S(.4, 1.1), .85); else if (q < .12) put('scrub', { x, z, s: S(.6, 1.1), ry }); else if (q < .17) put('fern', { x, z, s: S(.6, 1.1), ry }); }
      if (b === 1) { if (q < .2) tree(q < .11 ? 'tree_jungle1' : 'tree_jungle2', S(.75, 1.2), .55, 7.5, 8); else if (q < .3) tree('tree_fern', S(.8, 1.4), .24, 4, 3); else if (q < .32) rock('rock_b', S(.6, 1.5), 1.1); else if (q < .44) put('bigleaf', { x, z, s: S(.7, 1.5), ry }); else if (q < .60) put('fern', { x, z, s: S(.8, 1.8), ry }); }
      if (b === 2) { if (q < .10) tree('tree_mangrove', S(.8, 1.3), .5, 6.5, 6); else if (q < .13) tree('tree_fern', S(.7, 1.1), .24, 5, 3); else if (q < .145) rock('rock_a', S(.5, 1.2), .9); else if (q < .3 && y < 1.2 && y > -.6) put('reed', { x, z, s: S(.7, 1.25), ry }); else if (q < .4) put('fern', { x, z, s: S(.6, 1.2), ry }); }
      if (b === 3) { if (q < .09) tree('tree_pine', S(.7, 1.35), .3, 6, 5); else if (q < .13) rock(y > 44 ? 'rock_snow' : 'rock_b', S(.5, 1.7), 1.05); else if (q < .145 && ok(x, z, 9) && keep(x, z, 1.4)) { const s = S(.7, 1.1), nn = normalAt(x, z, V); put(q < .14 ? 'scute_a' : 'scute_b', { x, z, s, ry, sink: .5, tx: nn.z * .7, tz: -nn.x * .7 }); } else if (q < .19) put('scrub', { x, z, s: S(.5, .9), ry }); }
    }
    for (const [a, b, q] of POOLS) for (let i = 0; i < 9; i++) { const t = r() * 6.28, d = q * S(.1, .7), x = a + Math.cos(t) * d, z = b + Math.sin(t) * d; if (getH(x, z) < -.4) put('lily', { x, z, y: .02, s: S(.7, 1.3), ry: t }); }
    for (const k in ARENA) { const [x, z, q] = ARENA[k]; for (let i = 0; i < 3; i++) put('bones', { x: x + Math.cos(i * 2.1) * q * .8, z: z + Math.sin(i * 2.1) * q * .8, s: S(.9, 1.5), ry: i }); }
    for (const [x, z] of NESTS) put('nest', { x, z, s: 1.4, ry: x });
    // hand-gathered and mined nodes: [model, kind, biomes, count, collider radius]
    const NODE = [['drift', 'hand', [4], 70, 0], ['pebble', 'hand', [4, 0, 3], 95, 0], ['grassy', 'hand', [0, 1, 2], 120, 0], ['bush', 'hand', [0, 1], 90, 0], ['herb', 'hand', [0, 1, 3], 60, 0], ['sleepcap', 'hand', [1, 2], 75, 0], ['stonenode', 'mine', [0, 3, 1, 4], 95, .95], ['orenode', 'mine', [3], 60, .95], ['orenode', 'mine', [1, 2], 12, .95]];
    for (const [nm, kind, bs, cnt, cr] of NODE) { let k = 0, g = 0; while (k < cnt && g++ < 12000) { const x = S(-310, 310), z = S(-335, 320), y = getH(x, z); if (y < .25 || y > 60) continue; const b = biomeAt(x, z); if (!bs.includes(b) || normalAt(x, z, V).y < .86 || !keep(x, z, .8) || !ok(x, z, cr ? 4 : 2)) continue; node(nm, kind, { x, z, s: S(.85, 1.25), ry: r() * 6.28, r: cr, hp: 6, mh: 6, top: cr ? y + 1.6 : undefined }); k++; } }
    // a generous patch by the wreck so the first minutes flow
    for (const [nm, x, z] of [['drift', 1, 219], ['drift', 9, 220], ['drift', -5, 214], ['drift', 13, 211], ['drift', -9, 220], ['pebble', 3, 209], ['pebble', -3, 207], ['pebble', 12, 206], ['pebble', -11, 211], ['grassy', 6, 203], ['grassy', -2, 200], ['grassy', 11, 199], ['grassy', 0, 194], ['bush', 15, 194], ['bush', -9, 197], ['bush', 21, 188], ['stonenode', 24, 200], ['stonenode', -16, 190]]) { const c = nm === 'stonenode' ? .95 : 0; node(nm, c ? 'mine' : 'hand', { x, z, s: 1, ry: x, r: c, hp: 6, mh: 6 }); }
    for (const k in trees) { const small = !/^(tree|palm)/.test(k); this.place(k, trees[k], { far: small ? 120 : 0, node: 1, cast: k !== 'grassy' }); }
    const fl = trees.bush.map(t => ({ x: t.x, z: t.z, s: t.s, ry: t.ry, of: t })); this.place('bush_fruit', fl, { far: 80, node: 1, cast: false }); fl.forEach(f => f.of.fruit = f);
    for (const k in L) { const small = /fern|scrub|bigleaf|reed|shells|dunegrass|lily/.test(k); this.place(k, small ? L[k].filter(() => r() < dens) : L[k], { far: small ? 100 : 0, node: small ? 1 : null, cast: !/scrub|shells|dunegrass|lily|coral/.test(k) }); }
    this.small = Object.keys(L).filter(k => /fern|scrub|bigleaf|reed|shells|dunegrass/.test(k)).flatMap(k => L[k]); this.bottles = NOTES.map(([x, z], i) => ({ x, z, s: 1.3, ry: x, i })); this.place('bottle', this.bottles, { node: 1 }); this.byId = this.nodes;
  }
  footprint(list) {
    const d = this.cmap.image.data; this.al ||= d.filter((_, i) => i % 4 === 3); for (let i = 0; i < this.al.length; i++) d[i * 4 + 3] = this.al[i]; for (const [x, z, r] of list) { const c = SIZE / 512, n = Math.ceil(r / c); const i0 = Math.round((x + HALF) / c - .5), j0 = Math.round((z + HALF) / c - .5); for (let j = j0 - n; j <= j0 + n; j++) for (let i = i0 - n; i <= i0 + n; i++) if (i >= 0 && j >= 0 && i < 512 && j < 512) d[(j * 512 + i) * 4 + 3] = 0; } this.cmap.needsUpdate = true;
    for (const t of this.small) { if (!t.ims) continue; const h = list.some(([x, z, r]) => Math.hypot(t.x - x, t.z - z) < r); if (h !== !!t.gone) this.hideNode(t, h); }
  }
  // a cut tree tips over, then sinks
  fell(t, a) { this.hideNode(t, true); t.off = true; const g = new THREE.Group(), i = new THREE.Group(); for (const { geo, mat } of this.lib.world[t.nm]) { const m = new THREE.Mesh(geo, mat); m.castShadow = this.high; i.add(m); } i.rotation.y = t.ry; g.position.set(t.x, t.y - .1, t.z); i.scale.setScalar(t.s); g.add(i); this.scene.add(g); this.falling.push({ g, a, t: 0, v: 0, r: 0 }); }
  grass() {
    const n = this.high ? 50000 : 15000, R = this.high ? 33 : 24, g = new THREE.InstancedBufferGeometry(), v = [], ix = []; const K = this.high ? 3 : 2; for (let i = 0; i <= K; i++) { const u = i / K; v.push(-1 + u, u, 0, 1 - u, u, 0); } for (let i = 0; i < K; i++) { const a = i * 2; ix.push(a, a + 1, a + 3, a, a + 3, a + 2); } g.setAttribute('position', new THREE.Float32BufferAttribute(v, 3)); g.setIndex(ix);
    const o = new Float32Array(n * 4), r = rng(5); for (let i = 0; i < n; i++) o.set([(r() * 2 - 1) * R, (r() * 2 - 1) * R, r(), r()], i * 4); g.setAttribute('off', new THREE.InstancedBufferAttribute(o, 4)); g.instanceCount = n;
    const m = new THREE.MeshStandardMaterial({ roughness: .9, side: THREE.DoubleSide }); this.gu = { uP: { value: new THREE.Vector3() } }; m.onBeforeCompile = s => { Object.assign(s.uniforms, { uC: { value: this.cmap }, uH: { value: this.hmap }, uTime: U.time, uWind: U.wind, uCen: U.center, uP: this.gu.uP, uNz: U.noise });
      s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>\nattribute vec4 off;uniform sampler2D uC,uH,uNz;uniform float uTime,uWind;uniform vec3 uCen,uP;varying vec3 vG;
        float hAt(vec2 p){vec2 u=clamp((p+${HALF}.)/${STEP.toFixed(4)},0.,${N - 2}.);ivec2 i=ivec2(floor(u));vec2 f=fract(u);float a=texelFetch(uH,i,0).r,b=texelFetch(uH,i+ivec2(1,0),0).r,c=texelFetch(uH,i+ivec2(0,1),0).r,d=texelFetch(uH,i+ivec2(1,1),0).r;return f.x+f.y<1.?a+(b-a)*f.x+(c-a)*f.y:d+(c-d)*(1.-f.x)+(b-d)*(1.-f.y);}`)
        .replace('#include <beginnormal_vertex>', 'vec3 objectNormal=vec3(0.,1.,0.);').replace('#include <begin_vertex>', `vec2 w=mod(off.xy-uCen.xz+${R}.,${2 * R}.)-${R}.+uCen.xz;vec4 bc=texture2D(uC,(w+${HALF}.)/${SIZE}.);float ds=length(w-uCen.xz)/${R}.;float keep=step(off.z,bc.a)*(1.-smoothstep(.72,1.,ds));
        float hh=(.26+.42*off.w)*(.55+.9*texture2D(uNz,w*.021).r)*keep;float an=off.w*40.;vec2 dir=vec2(cos(an),sin(an));float wv=texture2D(uNz,w*.018+vec2(uTime*.045,uTime*.02)).r;float bend=(wv-.35)*1.1*uWind+.18;vec2 pv=w-uP.xz;float pd=length(pv);float ps=smoothstep(1.1,.2,pd)*step(abs(uP.y-hAt(w)),1.5);
        vec3 transformed=vec3(w.x,hAt(w)-.03,w.y);float t=position.y;transformed.xz+=dir*position.x*.021*(1.+ds)*step(.001,hh);transformed.y+=t*hh*(1.-ps*.75);transformed.xz+=(vec2(.8,.45)*bend+(off.xy-floor(off.xy)-.5)*.5)*hh*t*t;transformed.xz+=normalize(pv+.001)*ps*t*.35;vec3 gc=pow(bc.rgb,vec3(2.2));vG=mix(gc*.55,gc*1.35+vec3(.05,.05,.0),t)*(.85+.3*off.w)*(.8+.5*wv);`);
      s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vG;').replace('#include <color_fragment>', 'diffuseColor.rgb=vG;').replace('#include <normal_fragment_begin>', THREE.ShaderChunk.normal_fragment_begin.replace('float faceDirection = gl_FrontFacing ? 1.0 : - 1.0;', 'float faceDirection = 1.0;')); };
    const q = this.gmesh = new THREE.Mesh(g, m); q.frustumCulled = false; q.receiveShadow = this.high; this.scene.add(q);
  }
  weather() {
    const n = this.high ? 2600 : 900, g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-.5, -.5, 0, .5, -.5, 0, .5, .5, 0, -.5, .5, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]); const o = new Float32Array(n * 4); for (let i = 0; i < n * 4; i++) o[i] = Math.random(); g.setAttribute('off', new THREE.InstancedBufferAttribute(o, 4)); g.instanceCount = n;
    this.wu = { rain: { value: 0 }, snow: { value: 0 }, ember: { value: 0 }, spore: { value: 0 }, light: { value: new THREE.Color() } };
    const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { ...this.wu, uTime: U.time, uCen: U.center }, vertexShader: `attribute vec4 off;uniform float rain,snow,ember,spore,uTime;uniform vec3 uCen;varying vec2 q;varying vec4 c;uniform vec3 light;
      void main(){float t=uTime;float k=off.w;vec4 cum=vec4(rain,snow,ember,spore);int ty=k<.62?0:3;if(snow>rain&&snow>.01)ty=1;if(ember>.01&&ember>rain&&ember>snow)ty=k<.5?2:3;float am=ty==0?rain:ty==1?snow:ty==2?ember:spore;vec3 B=vec3(26.,18.,26.);vec3 v=ty==0?vec3(1.5,-22.,.5):ty==1?vec3(1.4*sin(t*.5+k*9.)*.2+.9,-1.6-k,.5):ty==2?vec3(.5,1.1+k,.3):vec3(.25,.05,.15);
      vec3 p=mod(off.xyz*B*2.+v*t-uCen,B*2.)-B+uCen;if(ty!=0)p+=vec3(sin(t+k*40.),sin(t*.7+k*20.),cos(t*.8+k*30.))*.35;vec4 mv=viewMatrix*vec4(p,1.);vec2 sz=ty==0?vec2(.014,.62):ty==1?vec2(.07+.05*k):ty==2?vec2(.05+.04*k):vec2(.045);mv.xy+=position.xy*sz*step(fract(k*17.),am);q=position.xy*2.;c=ty==0?vec4(light*.9+.1,.35):ty==1?vec4(light+.2,.85):ty==2?vec4(3.,1.1,.3,.9*(.5+.5*sin(t*5.+k*90.))):vec4(1.6,1.7,.9,.55*(.5+.5*sin(t*1.5+k*60.)));if(ty==0)q.y*=.2;gl_Position=projectionMatrix*mv;}`,
      fragmentShader: 'varying vec2 q;varying vec4 c;void main(){float a=smoothstep(1.,.2,length(q));gl_FragColor=vec4(c.rgb,c.a*a);}' });
    const w = new THREE.Mesh(g, m); w.frustumCulled = false; w.renderOrder = 5; this.scene.add(w);
  }
  isNight() { return this.tm < .21 || this.tm > .79; }
  update(dt, P, cam, live) {
    if (live) { this.tm = (this.tm + dt / (this.isNight() ? 420 : 840)) % 1; this.nextRain -= dt; if (this.nextRain < 0) { this.raining = !this.raining; this.nextRain = this.raining ? 50 + Math.random() * 50 : 240 + Math.random() * 240; } }
    const w = weights(P.x, P.z), kb = Math.min(1, dt * .8); this.bw ??= w.slice(); for (let i = 0; i < 4; i++) this.bw[i] += (w[i] - this.bw[i]) * kb; const B = this.bw, hi = this.hi = (this.hi ?? 0) + (smooth(42, 58, P.y) - (this.hi ?? 0)) * kb; this.rain += ((this.raining ? 1 : 0) * (1 - hi) - this.rain) * Math.min(1, dt * .3); U.wet.value = clamp(this.rain * 1.3);
    const day = smooth(.2, .3, this.tm) * (1 - smooth(.72, .82, this.tm)), dusk = Math.max(0, 1 - Math.abs(this.tm - .25) / .075) + Math.max(0, 1 - Math.abs(this.tm - .76) / .08), S = this.sky, C = (o, a, b, c) => o.set(a).lerp(TMP.set(b), day).lerp(TMP.set(c), clamp(dusk) * .75); this.dayK = day;
    C(S.top, 0x0a1434, 0x2a78c8, 0x4a4a92); C(S.mid, 0x182a50, 0x8cc8e4, 0xe08a7a); C(S.low, 0x24385a, 0xd4ecec, 0xffc088);
    const tint = (a, k) => { k = Math.min(1, k); S.low.lerp(TMP.set(a).multiplyScalar(.25 + .75 * day), k); S.mid.lerp(TMP.set(a).multiplyScalar(.2 + .7 * day), k * .5); }; tint(0xa8d49a, B[1] * .4); tint(0xb8c49a, B[2] * .45); tint(0xc4d8e8, hi * .4);
    const gr = this.rain * .75; TMP.setRGB(.42, .48, .52).multiplyScalar(.2 + .8 * day); S.top.lerp(TMP, gr); S.mid.lerp(TMP, gr); S.low.lerp(TMP, gr); S.k.value = 1 - day; S.r.value = this.rain;
    const a = (this.tm - .25) * Math.PI * 2, sd = S.sun.set(Math.cos(a), Math.sin(a) * .85, .42).normalize(); const moon = sd.y < .02, dir = V1.copy(sd).multiplyScalar(moon ? -1 : 1); if (dir.y < .16) { dir.y = .16; dir.normalize(); }
    S.sc.set(0xfff0d8).lerp(TMP.set(0xff9a50), clamp(dusk)); const up = smooth(-.05, .16, Math.abs(sd.y)); this.sun.color.set(moon ? 0x8fa8e0 : 0xfff2dc).lerp(TMP.set(0xffa060), moon ? 0 : clamp(dusk) * .8); this.sun.intensity = (moon ? 1.1 : 3.5) * up * (1 - this.rain * .6);
    this.hemi.color.copy(S.mid).lerp(TMP.set(0xffffff), .35); this.hemi.groundColor.set(0x7a7050); this.hemi.intensity = (.8 + .95 * day) * (1 - this.rain * .15);
    const f = this.scene.fog; f.color.copy(S.low).lerp(S.mid, .3); f.density = (.0023 + B[1] * .0026 + B[2] * .0032 + this.rain * .004 + (1 - day) * .001) * (P.y > 30 ? .8 : 1) * (this.fogK ?? 1);
    U.time.value += dt; U.wind.value = .8 + this.rain * .9 + hi * .8; U.center.value.copy(cam.position); const fw = V2.set(0, 0, -1).applyQuaternion(cam.quaternion); fw.y = 0; fw.normalize(); U.center.value.addScaledVector(fw, this.high ? 26 : 17); this.gu.uP.value.copy(P);
    const W = this.wu; W.rain.value = clamp(this.rain); W.snow.value = clamp((hi - .3) * 1.5); W.ember.value = 0; W.spore.value = clamp(B[1] * (1.1 - .6 * day) + (1 - day) * (B[0] * .8 + B[2])); W.light.value.copy(S.low);
    this.dome.renderOrder = -10; this.dome.position.copy(cam.position); this.sea.position.set(Math.round(P.x / 40) * 40, 0, Math.round(P.z / 40) * 40); const px = 92 / 2048 * 8, sx = Math.round(P.x / px) * px, sz = Math.round(P.z / px) * px; this.sun.target.position.set(sx, P.y, sz); this.sun.position.set(sx + dir.x * 130, P.y + dir.y * 130, sz + dir.z * 130);
    const fs = this.fires.map(q => [Math.hypot(q.x - P.x, q.z - P.z), q]).sort((p, q) => p[0] - q[0]); this.fl.forEach((l, i) => { const q = fs[i]; if (q && q[0] < 70) { l.position.set(q[1].x, q[1].y + q[1].h, q[1].z); l.intensity = (q[1].k || 1) * (14 + 26 * (1 - day)) * (.85 + .15 * Math.sin(U.time.value * 11 + i) * Math.sin(U.time.value * 7.3)); } else l.intensity = 0; });
    const cx = cam.position.x, cz = cam.position.z; for (const c of this.chunks) { const d = Math.hypot(c.x - cx, c.z - cz) - c.r; if (c.far) { const v = d < c.far * (this.high ? 1 : .6); for (const im of c.ims) im.visible = v; } else if (c.lod) { const nr = d < (this.high ? 14 : 4); for (const im of c.ims) im.visible = nr === (c.lod === 1); } }
    if (live) for (const t of this.nodes) if (t.cd > 0) { t.cd -= dt; if (t.cd <= 0) { if (Math.hypot(t.x - P.x, t.z - P.z) < 30 || this.blocked?.(t)) t.cd = 20; else this.regrow(t); } }
    for (let i = this.falling.length - 1; i >= 0; i--) { const q = this.falling[i]; q.t += dt; q.v += dt * (1.2 + q.r * 4); q.r = Math.min(1.5, q.r + q.v * dt); if (q.r >= 1.5 && !q.hit) { q.hit = true; this.onFell?.(q); } q.g.quaternion.setFromAxisAngle(V1.set(Math.cos(q.a), 0, -Math.sin(q.a)), q.r); if (q.t > 4) q.g.position.y -= dt * 1.2; if (q.t > 6) { this.scene.remove(q.g); this.falling.splice(i, 1); } }
  }
  regrow(t) { t.cd = 0; t.off = false; t.hp = t.mh; if (t.fruit && !t.gone) this.hideNode(t.fruit, false); else this.hideNode(t, false); }
}
const TMP = new THREE.Color(), V1 = new THREE.Vector3(), V2 = new THREE.Vector3();
export const NESTS = [[-34, -146], [44, -56], [4, -286], [-10, -268], [-60, -92]];
// drift bottles: messages from the last keeper
export const NOTES = [[2, 211], [34, 146], [-104, 74], [-150, 176], [150, 20], [188, -118], [-196, -124], [3, -278]];
