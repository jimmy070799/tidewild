// Loads GLBs, swaps in game materials, and wraps skinned models in a Puppet that code can pose bone by bone.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { clone as skClone } from 'three/addons/utils/SkeletonUtils.js';
import { detail } from './world.js';
const FILES = ['castaway', 'tools', 'world', 'pudgel', 'snapclaw', 'fernback', 'skirl', 'cragbuck', 'kitefin', 'dredgemaw', 'leviathan'], FLATF = { world: 1, tools: 1, leviathan: 1 };
const STD = o => new THREE.MeshStandardMaterial({ vertexColors: true, ...o });
function matFor(src, ctx) {
  const n = src.name.replace(/\.\d+$/, ''), w = ctx === 'world', fine = ctx === 'castaway' || ctx === 'tools';
  switch (n) {
    case 'skin': return detail(STD({ roughness: ctx === 'kitefin' || ctx === 'dredgemaw' ? .55 : .85 }), { scale: ctx === 'pudgel' || ctx === 'snapclaw' ? 1.6 : ctx === 'leviathan' ? .5 : .7, amt: .3, bump: .6 });
    case 'hard': case 'glaze': return detail(STD({ roughness: n === 'glaze' ? .18 : fine ? .42 : .5, metalness: fine ? .15 : 0 }), { scale: fine ? 3 : .5, amt: .4, bump: n === 'glaze' ? .15 : .6 });
    case 'tuft': return detail(STD({ roughness: .9, side: THREE.DoubleSide }), { amt: .2, bump: 0, soft: true });
    case 'cloth': return detail(STD({ roughness: .92, side: THREE.DoubleSide }), { scale: w ? .7 : 4, amt: .3, bump: .5 });
    case 'drum': return detail(STD({ roughness: .42 }), { scale: .5, amt: .2, bump: .2 });
    case 'glass': return new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .12, metalness: .1, transparent: true, opacity: .62, side: THREE.DoubleSide, depthWrite: false, emissive: 0x6fb8d8, emissiveIntensity: .16 });
    case 'rocky': return detail(STD({ roughness: .93 }), { scale: .22, amt: .6, bump: 1 });
    case 'crystal': return detail(STD({ roughness: .22, emissive: 0x3a2a2a, emissiveIntensity: .12 }), { scale: .3, amt: .25, bump: .2 });
    case 'leaf': return detail(STD({ roughness: .82, side: THREE.DoubleSide }), { scale: .4, amt: .35, bump: 0, sway: .010, soft: true });
    default: { const e = src.emissive.clone(), k = { glow: 1.5, glowfire: 2.6 }[n] ?? 2; return new THREE.MeshStandardMaterial({ color: src.color, emissive: e.getHex() ? e : src.color, emissiveIntensity: k, roughness: .5 }); }
  }
}
export async function loadAll(onP) {
  const L = new GLTFLoader(), lib = { world: {}, tools: {}, leviathan: {}, rig: {} }; let done = 0;
  await Promise.all(FILES.map(async f => {
    const g = await L.loadAsync(`assets/models/${f}.glb`), cache = new Map(), M = m => cache.get(m.name) || cache.set(m.name, matFor(m, f)).get(m.name);
    if (FLATF[f]) { g.scene.updateMatrixWorld(true); g.scene.traverse(o => { if (!o.isMesh) return; let nm = o.name; if (!g.scene.children.includes(o)) nm = o.parent.name; (lib[f][nm] || (lib[f][nm] = [])).push({ geo: o.geometry, mat: M(o.material) }); }); }
    else { g.scene.traverse(o => { if (o.isMesh) { o.material = M(o.material); o.frustumCulled = false; } }); lib.rig[f] = g.scene; }
    onP(++done / FILES.length);
  })); return lib;
}
const E = new THREE.Euler(), Q = new THREE.Quaternion();
export class Puppet {
  constructor(src, shadow, ownMats = false) {
    this.g = skClone(src); this.bones = {}; this.mesh = {}; this.cur = {}; this.mats = new Set(); const map = new Map();
    this.g.traverse(o => { if (o.isBone) this.bones[o.name] = o; if (o.isMesh) { this.mesh[o.name] = o; o.castShadow = shadow && !o.name.startsWith('glass'); o.receiveShadow = shadow; if (ownMats) { if (!map.has(o.material)) { const m = o.material.clone(); if (o.material.userData.flash) { const f = { value: 0 }, src = o.material; m.userData = { flash: f }; m.onBeforeCompile = (s, r) => { src.onBeforeCompile(s, r); s.uniforms.uFlash = f; }; m.customProgramCacheKey = src.customProgramCacheKey; } map.set(o.material, m); } o.material = map.get(o.material); } this.mats.add(o.material); } });
    this.g.updateMatrixWorld(true); this.rest = {}; this.restW = {}; for (const n in this.bones) { this.rest[n] = this.bones[n].position.clone(); this.restW[n] = this.bones[n].getWorldPosition(new THREE.Vector3()); this.cur[n] = [0, 0, 0]; } this.root = [0, 0, 0]; this.scl = {};
  }
  // pose = {bone:[x,y,z], _p:[x,y,z]}, k = stiffness (higher snaps faster)
  apply(pose, k, dt) {
    const a = 1 - Math.exp(-k * dt); for (const n in this.bones) { const c = this.cur[n], t = pose[n]; for (let i = 0; i < 3; i++) { c[i] += ((t ? t[i] || 0 : 0) - c[i]) * a; } this.bones[n].quaternion.setFromEuler(E.set(c[0], c[1], c[2], 'YXZ')); }
    const r = pose._p; for (let i = 0; i < 3; i++) this.root[i] += ((r ? r[i] || 0 : 0) - this.root[i]) * a; const b = this.bones.root, q = this.rest.root; if (b) b.position.set(q.x + this.root[0], q.y + this.root[1], q.z + this.root[2]);
  }
  flash(v) { for (const m of this.mats) if (m.userData.flash) m.userData.flash.value = v; }
  world(bone, off, out) { return out.copy(off).applyMatrix4(this.bones[bone].matrixWorld); }
}
const ss = t => t * t * (3 - 2 * t);
// keyframes [[time, pose], ...] over a base pose
export function sample(kf, t, base) {
  let a = kf[0], b = kf[kf.length - 1]; for (let i = 0; i < kf.length - 1; i++) if (t >= kf[i][0] && t < kf[i + 1][0]) { a = kf[i]; b = kf[i + 1]; break; } if (t >= b[0]) a = b; const u = a === b ? 1 : ss(Math.max(0, Math.min(1, (t - a[0]) / (b[0] - a[0])))), o = { ...base };
  for (const n of new Set([...Object.keys(a[1]), ...Object.keys(b[1])])) { const z = base[n] || [0, 0, 0], p = a[1][n] || z, q = b[1][n] || z; o[n] = [0, 1, 2].map(i => (p[i] || 0) + ((q[i] || 0) - (p[i] || 0)) * u); } return o;
}
