import * as THREE from 'three'; import { mergeVertices, toCreasedNormals } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
const b64 = s => { const b = atob(s), a = new Uint8Array(b.length); for (let i = 0; i < b.length; i++) a[i] = b.charCodeAt(i); return a.buffer; };
export function lagFly(F, env) {   // 1 enhet = 1 meter
  const G = new THREE.Group(), led = {}, mm = (c, r, m, k = 0) => new THREE.MeshPhysicalMaterial({ color: c, roughness: r, metalness: m, envMap: env, envMapIntensity: 1., clearcoat: k, clearcoatRoughness: .35, side: 2 });
  const M = { lys: mm(0x9aa4ad, .5, .0, .25), aksent: mm(0xd8481c, .5, 0, .25), mork: mm(0x1b1d20, .6, .1), metall: mm(0x9a9da2, .35, .7), gra: mm(0x59626b, .55, 0, .2), gul: mm(0xe6a413, .5, 0, .25) };
  for (const [n, ma, [v, f], led_, ax] of F.deler) {
    const p = new Int16Array(b64(v)), P = new Float32Array(p.length); for (let i = 0; i < p.length; i++) P[i] = p[i] / 40000; if (led_) for (let i = 0; i < P.length; i += 3) for (let k = 0; k < 3; k++) P[i + k] -= led_[k] / 1000;
    let g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setIndex(new THREE.BufferAttribute(new Uint16Array(b64(f)), 1)); g = toCreasedNormals(g, .55); const m = new THREE.Mesh(g, M[ma]); m.castShadow = true; m.receiveShadow = true;
    const h = new THREE.Group(); if (led_) h.position.set(...led_.map(q => q / 1000)); h.add(m); G.add(h); led[n] = h; h.userData.akse = new THREE.Vector3(...(ax || [1, 0, 0]));
  }
  return { G, led, M };
}
