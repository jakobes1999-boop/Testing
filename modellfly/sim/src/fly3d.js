import * as THREE from 'three'; 
const b64 = s => { const b = atob(s), a = new Uint8Array(b.length); for (let i = 0; i < b.length; i++) a[i] = b.charCodeAt(i); return a.buffer; };
function glatte(g, ang) {   // arealvektede normaler med skarpe kanter over grensevinkelen. Tynne spikertrekanter får liten vekt, så flaten blir jevn
  const P = g.attributes.position.array, I = g.index.array, n = I.length / 3, F = new Float32Array(n * 3), A = new Float32Array(n), K = new Map(), H = new Int32Array(P.length / 3), ny = [], c = Math.cos(ang); for (let i = 0; i < H.length; i++) { const k = Math.round(P[i * 3] * 4e4) + ',' + Math.round(P[i * 3 + 1] * 4e4) + ',' + Math.round(P[i * 3 + 2] * 4e4); let q = K.get(k); if (q === undefined) { K.set(k, q = ny.length); ny.push([]); } H[i] = q; }
  for (let t = 0; t < n; t++) { const a = I[t * 3] * 3, b = I[t * 3 + 1] * 3, d = I[t * 3 + 2] * 3, x1 = P[b] - P[a], y1 = P[b + 1] - P[a + 1], z1 = P[b + 2] - P[a + 2], x2 = P[d] - P[a], y2 = P[d + 1] - P[a + 1], z2 = P[d + 2] - P[a + 2]; let x = y1 * z2 - z1 * y2, y = z1 * x2 - x1 * z2, z = x1 * y2 - y1 * x2; const l = Math.hypot(x, y, z) || 1e-12; F[t * 3] = x / l; F[t * 3 + 1] = y / l; F[t * 3 + 2] = z / l; A[t] = l; for (let k = 0; k < 3; k++) ny[H[I[t * 3 + k]]].push(t); }
  const Q = new Float32Array(n * 9), N = new Float32Array(n * 9); for (let t = 0; t < n; t++) for (let k = 0; k < 3; k++) { const i = I[t * 3 + k], L = ny[H[i]]; let rx = F[t * 3], ry = F[t * 3 + 1], rz = F[t * 3 + 2]; let st = 0, bi = t; for (const u of L) { const d = F[u * 3] * rx + F[u * 3 + 1] * ry + F[u * 3 + 2] * rz; if (d > c && A[u] > st) { st = A[u]; bi = u; } } rx = F[bi * 3]; ry = F[bi * 3 + 1]; rz = F[bi * 3 + 2]; let x = 0, y = 0, z = 0; for (const u of L) if (F[u * 3] * rx + F[u * 3 + 1] * ry + F[u * 3 + 2] * rz > c) { x += F[u * 3] * A[u]; y += F[u * 3 + 1] * A[u]; z += F[u * 3 + 2] * A[u]; } const l = Math.hypot(x, y, z) || 1, o = t * 9 + k * 3; N[o] = x / l; N[o + 1] = y / l; N[o + 2] = z / l; Q[o] = P[i * 3]; Q[o + 1] = P[i * 3 + 1]; Q[o + 2] = P[i * 3 + 2]; }
  const r = new THREE.BufferGeometry(); r.setAttribute('position', new THREE.BufferAttribute(Q, 3)); r.setAttribute('normal', new THREE.BufferAttribute(N, 3)); return r;
}
export function lagFly(F, env) {   // 1 enhet = 1 meter
  const G = new THREE.Group(), led = {}, mm = (c, r, m, k = 0) => new THREE.MeshPhysicalMaterial({ color: c, roughness: r, metalness: m, envMap: env, envMapIntensity: 1., clearcoat: k, clearcoatRoughness: .35, side: 2 });
  const M = { lys: mm(0x9aa4ad, .5, .0, .25), aksent: mm(0xd8481c, .5, 0, .25), mork: mm(0x1b1d20, .6, .1), metall: mm(0x9a9da2, .35, .7), gra: mm(0x59626b, .55, 0, .2), gul: mm(0xe6a413, .5, 0, .25) };
  for (const [n, ma, [v, f], led_, ax] of F.deler) {
    const p = new Int16Array(b64(v)), P = new Float32Array(p.length); for (let i = 0; i < p.length; i++) P[i] = p[i] / 40000; if (led_) for (let i = 0; i < P.length; i += 3) for (let k = 0; k < 3; k++) P[i + k] -= led_[k] / 1000;
    let g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setIndex(new THREE.BufferAttribute(new Uint16Array(b64(f)), 1)); g = glatte(g, .75); const m = new THREE.Mesh(g, M[ma]); m.castShadow = true; m.receiveShadow = true;
    const h = new THREE.Group(); if (led_) h.position.set(...led_.map(q => q / 1000)); h.add(m); G.add(h); led[n] = h; h.userData.akse = new THREE.Vector3(...(ax || [1, 0, 0]));
  }
  return { G, led, M };
}
