import * as THREE from 'three'; import { U, LYS, SLUTT } from './lys.js';
export function lagHoyde(naer, fjern, m) {   // høyde over havet i lokale koordinater (x øst, z sør)
  const bil = (A, n, fx, fy) => { fx = Math.min(Math.max(fx, 0), n - 1.001); fy = Math.min(Math.max(fy, 0), n - 1.001); const i = fx | 0, j = fy | 0, u = fx - i, v = fy - j, k = j * n + i; return ((A[k] * (1 - u) + A[k + 1] * u) * (1 - v) + (A[k + n] * (1 - u) + A[k + n + 1] * u) * v) / 200 + 60; };
  return (x, z) => Math.abs(x) < 409 && Math.abs(z) < 409 ? bil(naer, 821, x + 410, z + 410) : bil(fjern, 811, (x - m.bx) / 4, (z + m.by + 3240) / 4);
}
// farger på langt og klipt gress, felles for bakken og stråene
export const GRESS = /* glsl */`
void gressfarge(vec2 p,out vec3 lang,out vec3 klipp){ float m1=stoy(p*.031),m2=stoy(p*.17+9.),m3=stoy(p*.9);
  vec3 a2=mix(texture2D(g2,p*.42).rgb,texture2D(g2,p*.093+.3).rgb,.45); vec3 a1=mix(texture2D(g1,p*.36).rgb,texture2D(g1,p*.071).rgb,.4);
  lang=mix(a2,a1*1.15,smoothstep(.25,.8,m1)*.65); lang=mix(lang,lang*vec3(1.22,1.08,.72),smoothstep(.55,.95,m2)*.55); lang*=.74+.42*m1+.12*(m3-.5);
  vec3 k3=mix(texture2D(g3,p*.55).rgb,texture2D(g3,p*.11).rgb,.4); float str=smoothstep(-.12,.12,sin(p.x*.62+p.y*.23)); klipp=mix(k3*vec3(.92,.9,.95),a2,.32)*(.80+.10*str)*(.84+.3*m1); klipp=mix(klipp,klipp*vec3(1.2,1.03,.8),smoothstep(.6,1.,m2)*.4); lang*=vec3(.86,.80,.98); klipp*=vec3(.84,.78,.98); lang=mix(vec3(dot(lang,vec3(.3,.6,.1))),lang,.86); klipp=mix(vec3(dot(klipp,vec3(.3,.6,.1))),klipp,.84); }
`;
function rutenett(h, x0, x1, z0, z1, d, hull) {
  const nx = Math.round((x1 - x0) / d) + 1, nz = Math.round((z1 - z0) / d) + 1, P = new Float32Array(nx * nz * 3), N = new Float32Array(nx * nz * 3), I = [];
  for (let j = 0, k = 0; j < nz; j++) for (let i = 0; i < nx; i++, k += 3) { const x = x0 + i * d, z = z0 + j * d, s = d * .5; P[k] = x; P[k + 1] = h(x, z); P[k + 2] = z; const a = (h(x - s, z) - h(x + s, z)) / (2 * s), b = (h(x, z - s) - h(x, z + s)) / (2 * s), l = Math.hypot(a, 1, b); N[k] = a / l; N[k + 1] = 1 / l; N[k + 2] = b / l; }
  for (let j = 0; j < nz - 1; j++) for (let i = 0; i < nx - 1; i++) { const x = x0 + (i + .5) * d, z = z0 + (j + .5) * d; if (hull && Math.abs(x) < hull && Math.abs(z) < hull) continue; const a = j * nx + i; I.push(a, a + nx, a + 1, a + 1, a + nx, a + nx + 1); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.BufferAttribute(N, 3)); g.setIndex(new THREE.BufferAttribute(new Uint32Array(I), 1)); return g;
}
function del(g, d, mat, G) {   // samme punkter, egen trekantliste for hver rute
  const P = g.attributes.position.array, I = g.index.array, R = new Map(); for (let i = 0; i < I.length; i += 3) { const k = I[i] * 3, n = Math.floor(P[k] / d) * 1000 + Math.floor(P[k + 2] / d); let L = R.get(n); if (!L) R.set(n, L = []); L.push(I[i], I[i + 1], I[i + 2]); }
  for (const L of R.values()) { const q = new THREE.BufferGeometry(); q.setAttribute('position', g.attributes.position); q.setAttribute('normal', g.attributes.normal); q.setIndex(new THREE.BufferAttribute(new Uint32Array(L), 1)); const b = new THREE.Box3(), v = new THREE.Vector3(); for (let i = 0; i < L.length; i += 3) b.expandByPoint(v.fromArray(P, L[i] * 3)); b.expandByScalar(9); q.boundingSphere = b.getBoundingSphere(new THREE.Sphere()); const m = new THREE.Mesh(q, mat); m.matrixAutoUpdate = false; G.add(m); }
}
export function lagBakke(h, m, T) {
  const mat = new THREE.ShaderMaterial({
    uniforms: { ...U, nA: { value: T.naer_a }, nB: { value: T.naer_b }, fA: { value: T.fjern_a }, fB: { value: T.fjern_b }, g1: { value: T.gress1 }, g2: { value: T.gress2 }, g3: { value: T.gress3 }, as: { value: T.asfalt }, gr: { value: T.grus } },
    vertexShader: `varying vec3 w,n; void main(){ w=position; n=normal; gl_Position=projectionMatrix*viewMatrix*vec4(position,1.); }`,
    fragmentShader: LYS + `varying vec3 w,n; uniform sampler2D nA,nB,fA,fB,g1,g2,g3,as,gr;
` + GRESS + `
vec3 kant(vec3 v,float k){ return smoothstep(.5-k,.5+k,v); }
void main(){
  vec2 p=w.xz; float av=length(w-cameraPosition); vec3 A,B; float px=clamp(av*.0016,.0,1.);
  vec2 un=vec2((p.x+410.)/820.,(410.-p.y)/820.); vec2 uf=vec2((p.x-uKart.x)*uKart.z,(-p.y-uKart.y)*uKart.z);
  if(un.x>.002&&un.x<.998&&un.y>.002&&un.y<.998){ A=texture2D(nA,un).rgb; B=texture2D(nB,un).rgb; float k=clamp(px*2.5,.18,.5); A=kant(A,k); B.rg=smoothstep(.5-k,.5+k,B.rg); }
  else { A=texture2D(fA,uf).rgb; B=texture2D(fB,uf).rgb; float k=clamp(px,.2,.5); A=kant(A,k); B.rg=smoothstep(.5-k,.5+k,B.rg); }
  float m1=stoy(p*.031),m2=stoy(p*.17+9.),m3=stoy(p*.9); float nr=1.-smoothstep(8.,60.,av); vec3 lang,klipp; gressfarge(p,lang,klipp);
  vec3 kunst=vec3(.075,.16,.05)*(.86+.28*texture2D(g3,p*1.7).g+.1*m2);
  vec3 asf=mix(texture2D(as,p*.23).rgb,texture2D(as,p*.041).rgb,.5)*.50*(.82+.3*m1); vec3 bel=mix(texture2D(as,p*.5).rgb,vec3(.42,.40,.37),.55)*.62; vec2 hq=fract(p*vec2(2.5,5.)+vec2(floor(p.y*5.)*.5,0.)); bel*=1.-.22*nr*(1.-smoothstep(0.,.07,min(min(hq.x,1.-hq.x)*.5,min(hq.y,1.-hq.y))));
  vec3 grs=mix(texture2D(gr,p*.55).rgb,texture2D(gr,p*.13).rgb,.4)*vec3(.62,.62,.64);
  vec3 c=lang; c=mix(c,klipp,B.r); c=mix(c,kunst,B.g); c=mix(c,grs,A.b); c=mix(c,bel,A.g); c=mix(c,asf,A.r);
  float vann=smoothstep(.10,.3,B.b)*(1.-smoothstep(.52,.6,B.b)),sand=smoothstep(.52,.8,B.b); c=mix(c,vec3(.50,.27,.17)*(.85+.3*m3),sand*step(p.x,-140.)*step(-180.,p.x)*step(20.,p.y)); 
  c=mix(c,vec3(.62,.54,.40)*(.85+.25*m3),sand*(1.-step(p.x,-140.)*step(-180.,p.x)*step(20.,p.y)));
  vec3 N=normalize(n); vec2 L=lysAt(p,0.); 
  vec3 u=belys(c,N,L.x*flySk(w),mix(L.y*L.y*.4+L.y*.6,1.,.12));
  if(vann>.01){ vec3 v=normalize(cameraPosition-w); vec3 vn=normalize(vec3((stoy(p*1.3+uTid*.5)-.5)*.12,1.,(stoy(p*1.3-uTid*.4+7.)-.5)*.12)); float f=.03+.97*pow(1.-max(dot(v,vn),0.),5.); vec3 r=reflect(-v,vn); vec3 him=mix(vec3(.75,.85,1.),vec3(.25,.45,.85),clamp(r.y*1.6,0.,1.))*1.3; vec3 va=mix(vec3(.05,.06,.035)*(L.x+.5),him*mix(.35,1.,L.y),f)+uSolF*pow(max(dot(r,uSol),0.),180.)*L.x; u=mix(u,va,vann); }
  gl_FragColor=vec4(dis(u,w),1.); ${SLUTT} }`
  });
  const G = new THREE.Group(), x0 = m.bx, z0 = -m.by - 3240; del(rutenett(h, -410, 410, -410, 410, 2), 102.5, mat, G); del(rutenett(h, x0, x0 + 3240, z0, z0 + 3240, 8, 404), 405, mat, G); return G;
}
// hvite streker og mål på banene
export function lagBaner(h, B) {
  const P = [], I = []; const hv = [];
  const strek = (a, b, w) => { const l = Math.hypot(b[0] - a[0], b[1] - a[1]), n = Math.max(1, Math.ceil(l / 4)), ux = (b[0] - a[0]) / l, uy = (b[1] - a[1]) / l; for (let i = 0; i <= n; i++) { const x = a[0] + (b[0] - a[0]) * i / n, y = a[1] + (b[1] - a[1]) * i / n, k = P.length / 3; for (const s of [-w / 2, w / 2]) { const X = x - uy * s, Y = y + ux * s; P.push(X, h(X, -Y) + .035, -Y); } if (i) I.push(k - 2, k - 1, k, k, k - 1, k + 1); } };
  const maal = [];
  for (const [q, sp, su] of B) {
    let [a, b, c, d] = q; const L = (p, r) => Math.hypot(p[0] - r[0], p[1] - r[1]); if (L(a, b) < L(b, c)) [a, b, c, d] = [b, c, d, a];
    const l = L(a, b), w = L(b, c); if (!['soccer', 'rugby_union', 'rugby', 'tennis', 'basketball'].includes(sp) || l < 18) continue;
    const inn = sp == 'soccer' || sp.startsWith('rugby') ? 2 : 1, ux = [(b[0] - a[0]) / l, (b[1] - a[1]) / l], uy = [(c[0] - b[0]) / w, (c[1] - b[1]) / w], p = (s, t) => [a[0] + ux[0] * s + uy[0] * t, a[1] + ux[1] * s + uy[1] * t], W = .11;
    const rute = (s0, t0, s1, t1) => { strek(p(s0, t0), p(s1, t0), W); strek(p(s1, t0), p(s1, t1), W); strek(p(s1, t1), p(s0, t1), W); strek(p(s0, t1), p(s0, t0), W); };
    if (sp == 'tennis' && l > 30) continue;
    rute(inn, inn, l - inn, w - inn); strek(p(l / 2, inn), p(l / 2, w - inn), W);
    if (sp == 'soccer' && l > 60) { const r = 9.15; for (let i = 0; i < 40; i++) { const f = i / 40 * 6.2832, g = (i + 1) / 40 * 6.2832; strek(p(l / 2 + r * Math.cos(f), w / 2 + r * Math.sin(f)), p(l / 2 + r * Math.cos(g), w / 2 + r * Math.sin(g)), W); } for (const e of [0, 1]) { const s = x => e ? l - inn - x : inn + x; const bx = (dd, hw) => { strek(p(s(0), w / 2 - hw), p(s(dd), w / 2 - hw), W); strek(p(s(dd), w / 2 - hw), p(s(dd), w / 2 + hw), W); strek(p(s(dd), w / 2 + hw), p(s(0), w / 2 + hw), W); }; bx(16.5, 20.15); bx(5.5, 9.16); maal.push([p(s(0), w / 2 - 3.66), p(s(0), w / 2 + 3.66), p(s(-1.8), w / 2 - 3.66), p(s(-1.8), w / 2 + 3.66), 2.44]); } }
    if (sp == 'rugby_union') for (const e of [6, l - 6]) { strek(p(e, inn), p(e, w - inn), W); maal.push([p(e, w / 2 - 2.8), p(e, w / 2 + 2.8), null, null, 8]); }
  }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setIndex(I);
  const mat = new THREE.ShaderMaterial({ uniforms: U, side: 2, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4, vertexShader: `varying vec3 w; void main(){ w=position; gl_Position=projectionMatrix*viewMatrix*vec4(position,1.); }`, fragmentShader: LYS + `varying vec3 w; void main(){ vec2 L=lysAt(w.xz,0.); vec3 c=vec3(.72)*(.7+.4*stoy(w.xz*2.)); gl_FragColor=vec4(dis(belys(c,vec3(0.,1.,0.),L.x*flySk(w),L.y),w),1.); ${SLUTT} }` });
  const G = new THREE.Group(); G.add(new THREE.Mesh(g, mat));
  const hvit = new THREE.MeshStandardMaterial({ color: 0xf4f4f2, roughness: .5 }), ror = (x0, y0, z0, x1, y1, z1, r) => { const a = new THREE.Vector3(x0, y0, z0), b = new THREE.Vector3(x1, y1, z1), m = new THREE.Mesh(new THREE.CylinderGeometry(r, r, a.distanceTo(b), 8), hvit); m.position.copy(a).add(b).multiplyScalar(.5); m.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), b.sub(a).normalize()); G.add(m); };
  for (const [a, b, c, d, H] of maal) { const ya = h(a[0], -a[1]), yb = h(b[0], -b[1]); ror(a[0], ya, -a[1], a[0], ya + H, -a[1], .06); ror(b[0], yb, -b[1], b[0], yb + H, -b[1], .06); if (c) { ror(a[0], ya + H, -a[1], b[0], yb + H, -b[1], .06); ror(a[0], ya + H, -a[1], c[0], ya + .1, -c[1], .025); ror(b[0], yb + H, -b[1], d[0], yb + .1, -d[1], .025); ror(c[0], ya + .1, -c[1], d[0], yb + .1, -d[1], .025); } else ror(a[0], ya + 3, -a[1], b[0], yb + 3, -b[1], .06); }
  return G;
}

export function lagKontakthoyde(h, m) {   // høyden i det tegnede trekantnettet, så flyet aldri svever eller synker
  const tri = (x0, z0, d, x, z) => { const fx = (x - x0) / d, fz = (z - z0) / d, i = Math.floor(fx), j = Math.floor(fz), u = fx - i, v = fz - j, X = x0 + i * d, Z = z0 + j * d, a = h(X + d, Z), b = h(X, Z + d); if (u + v < 1) { const c = h(X, Z); return c + u * (a - c) + v * (b - c); } const c = h(X + d, Z + d); return c + (1 - u) * (b - c) + (1 - v) * (a - c); };
  return (x, z) => Math.abs(x) < 408 && Math.abs(z) < 408 ? tri(-410, -410, 2, x, z) : tri(m.bx, -m.by - 3240, 8, x, z);
}
export function lagFjern(hm, hv, m, farge) {   // byen og åsene rundt: 10 x 10 km og 32 x 32 km
  const G = new THREE.Group(), x0 = m.bx, x1 = m.bx + 3240, z0 = -m.by - 3240, z1 = -m.by;
  const lag = (A, n, d0, trinn, hull, senk, kart) => {
    const r = n * d0 / 2, k = Math.floor(n / trinn), P = new Float32Array(k * k * 3), I = [], inne = (x, z, g) => x > hull[0] + g && x < hull[1] - g && z > hull[2] + g && z < hull[3] - g, X = i => -r + (i * trinn + .5) * d0;
    for (let j = 0, q = 0; j < k; j++) for (let i = 0; i < k; i++, q += 3) { const x = X(i), z = X(j); P[q] = x; P[q + 2] = z; P[q + 1] = A[j * trinn * n + i * trinn] / 50 - 60 - (inne(x, z, 0) ? senk : 0); }
    for (let j = 0; j < k - 1; j++) for (let i = 0; i < k - 1; i++) { const e = d0 * trinn * 1.5; if (inne(X(i), X(j), e) && inne(X(i + 1), X(j + 1), e)) continue; const a = j * k + i; I.push(a, a + k, a + 1, a + 1, a + k, a + k + 1); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setIndex(new THREE.BufferAttribute(new Uint32Array(I), 1)); g.computeVertexNormals();
    const M = new THREE.Mesh(g, new THREE.ShaderMaterial({ uniforms: { ...U, k: { value: farge } }, vertexShader: `varying vec3 w,n; void main(){ w=position; n=normal; gl_Position=projectionMatrix*viewMatrix*vec4(position,1.); }`, fragmentShader: LYS + `varying vec3 w,n; uniform sampler2D k; uniform vec4 uStor; void main(){ if(w.x>uStor.x+4.&&w.x<uStor.z-4.&&w.z>uStor.y+4.&&w.z<uStor.w-4.) discard; vec3 c; ${kart ? 'c=texture2D(k,vec2(w.x/10000.+.5,.5-w.z/10000.)).rgb; c=c*c*1.05;' : 'c=mix(vec3(.012,.024,.009),vec3(.03,.045,.016),stoy(w.xz*.004)); if(w.y<1.5) c=vec3(.02,.045,.075);'} vec3 N=normalize(n); gl_FragColor=vec4(dis(belys(c,N,1.,1.),w),1.); ${SLUTT} }` })); M.frustumCulled = false; M.matrixAutoUpdate = false; M.renderOrder = -5; G.add(M);
  };
  lag(hm, 500, 20, 2, [x0, x1, z0, z1], 14, true); lag(hv, 400, 80, 2, [-5000, 5000, -5000, 5000], 60, false); return G;
}
