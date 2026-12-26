import * as THREE from 'three'; import { Tree, TreePreset } from '@dgreenheck/ez-tree'; import { U, LYS, SLUTT } from './lys.js';
// trær bakes til bildekort fra 8 retninger og 2 høyder, så 32 000 trær koster nesten ingenting
export const ARTER = [['Ash Medium', 1], ['Aspen Medium', 1], ['Oak Medium', 1], ['Oak Large', 1], ['Pine Medium', 1], ['Bush 1', 1]];
export const vent = ms => new Promise(r => setTimeout(r, ms));
export async function bakTraer(R, C = 256) {
  const nA = 8, nE = 2, W = C * nA, H = C * nE * ARTER.length, maal = [];
  const rt = () => new THREE.WebGLRenderTarget(W, H, { generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter, anisotropy: 4 }); const farge = rt(), norm = rt(); farge.texture.colorSpace = THREE.NoColorSpace;
  const old = { t: R.getRenderTarget(), a: R.autoClear, c: R.getClearColor(new THREE.Color()), al: R.getClearAlpha(), tm: R.toneMapping, cs: R.outputColorSpace }; R.toneMapping = THREE.NoToneMapping; R.autoClear = false;
  R.setClearColor(0x2c3d17, 0); for (const t of [farge, norm]) { R.setRenderTarget(t); R.setScissorTest(false); R.clear(); }
  for (let a = 0; a < ARTER.length; a++) {
    const t = new Tree(); t.loadPreset(ARTER[a][0]); t.options.seed = 1200 + a * 77; t.generate(); await vent(250);
    const sc = new THREE.Scene(); sc.add(t); t.updateMatrixWorld(true); const bb = new THREE.Box3().setFromObject(t), h = bb.max.y, r = Math.max(-bb.min.x, bb.max.x, -bb.min.z, bb.max.z), S = Math.max(h, 2 * r); maal.push({ h, r, S });
    const mf = {}, mk = (k, m) => { const map = m.map || null, blad = k == 'blad'; const f = new THREE.ShaderMaterial({ side: 2, uniforms: { map: { value: map }, tint: { value: new THREE.Color(m.color || 0xffffff) } }, vertexShader: `varying vec2 v; varying vec3 n; varying vec3 q; void main(){ v=uv; q=position; n=normal; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`, fragmentShader: `uniform sampler2D map; uniform vec3 tint; varying vec2 v; varying vec3 n,q; void main(){ vec4 c=texture2D(map,v); ${blad ? `if(c.a<.5) discard; float lu=dot(c.rgb,vec3(.3,.6,.1)); c.rgb=mix(c.rgb,vec3(.56,.80,.27)*lu*1.12,${ARTER[a][0].startsWith('Aspen') ? '.95' : ARTER[a][0].startsWith('Pine') ? '.0' : '.45'});` : ''} float d=length(q-vec3(0.,${(h * .58).toFixed(2)},0.))/${(S * .5).toFixed(2)}; float ao=${blad ? 'mix(.38,1.08,smoothstep(.1,.95,d))' : '.7'}; gl_FragColor=vec4(c.rgb*ao,1.); }` });
      const nn = new THREE.ShaderMaterial({ side: 2, uniforms: { map: { value: map } }, vertexShader: `varying vec2 v; varying vec3 n,q; void main(){ v=uv; n=normal; q=position; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`, fragmentShader: `uniform sampler2D map; varying vec2 v; varying vec3 n,q; void main(){ vec4 c=texture2D(map,v); ${blad ? 'if(c.a<.5) discard;' : ''} vec3 k=normalize(q-vec3(0.,${(h * .45).toFixed(2)},0.)); vec3 m=normalize(${blad ? 'k+n*.35*sign(dot(n,k))' : 'n'}); gl_FragColor=vec4(m*.5+.5,1.); }` }); return [f, nn]; };
    const ms = []; t.traverse(o => { if (o.isMesh) ms.push([o, mk(o.material.alphaTest > 0 || o.material.transparent || o === t.leavesMesh ? 'blad' : 'bark', o.material)]); });
    for (const [o] of ms) if (o.material.map && !o.material.map.image) await vent(500);
    for (let e = 0; e < nE; e++) for (let k = 0; k < nA; k++) {
      const az = k / nA * Math.PI * 2, el = e ? .85 : .08, cam = new THREE.OrthographicCamera(-S / 2, S / 2, S / 2, -S / 2, .1, S * 6); const m = new THREE.Vector3(0, S / 2, 0); cam.position.set(Math.sin(az) * Math.cos(el), Math.sin(el), Math.cos(az) * Math.cos(el)).multiplyScalar(S * 3).add(m); cam.lookAt(m);
      [farge, norm].forEach((T, i) => { for (const [o, q] of ms) o.material = q[i]; R.setRenderTarget(T); T.viewport.set(k * C, (a * nE + e) * C, C, C); T.scissor.set(k * C, (a * nE + e) * C, C, C); T.scissorTest = true; R.setRenderTarget(T); R.render(sc, cam); });
    }
    t.traverse(o => { if (o.isMesh) o.geometry.dispose(); });
  }
  R.setRenderTarget(old.t); R.autoClear = old.a; R.setClearColor(old.c, old.al); R.toneMapping = old.tm; return { farge: farge.texture, norm: norm.texture, maal, rader: nE * ARTER.length };
}
export function lagTraer(D, sk, bak, andel = 1) {
  const n = D.length / 6 | 0, G = new THREE.Group(), fl = new Map(); let s = 7; const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647;
  for (let i = 0; i < n; i++) { if (andel < 1 && rnd() > andel && Math.hypot(D[i * 6], D[i * 6 + 1]) / sk > 420) continue; const x = D[i * 6] / sk, z = D[i * 6 + 1] / sk, k = Math.floor(x / 270) + ',' + Math.floor(z / 270); if (!fl.has(k)) fl.set(k, []); const h = D[i * 6 + 3] / 100, q = rnd(); const art = h < 3.6 ? 5 : q < .09 && h > 7 ? 4 : h > 17 ? 3 : q < .4 ? 0 : q < .62 ? 1 : 2; fl.get(k).push([x, D[i * 6 + 2] / 100, z, h, art, rnd(), D[i * 6 + 4] / 100]); }
  const mat = new THREE.ShaderMaterial({ uniforms: { ...U, tF: { value: bak.farge }, tN: { value: bak.norm }, uM: { value: bak.maal.map(q => new THREE.Vector3(q.h, q.r, q.S)) } }, side: 2,
    vertexShader: `attribute vec4 a; attribute vec3 b; uniform float uTid; uniform vec3 uM[${ARTER.length}]; varying vec2 v0,v1; varying float bl,rd,hh,ry; varying vec3 w,sen; varying vec2 fot;
void main(){ vec3 M=uM[int(b.x+.5)]; float sc=a.w/M.x; float bs=min(1.35,max(.7,b.z/(M.y*sc)));
 vec3 d=cameraPosition-(a.xyz+vec3(0.,a.w*.5,0.)); float L=length(d); vec3 v=d/L; float el=asin(clamp(v.y,-1.,1.)); float rot=b.y*6.2832; float az=atan(v.x,v.z)-rot; az=mod(az+12.5664,6.2832)/6.2832*8.; float k0=floor(az); bl=smoothstep(.25,.75,az-k0); float k1=mod(k0+1.,8.); k0=mod(k0,8.);
 float e=el>.42?1.:0.; float ce=e>.5?.85:.08; float ro=(b.x*2.+e)/${bak.rader.toFixed(1)}; vec2 q=position.xy+.5; v0=vec2((k0+q.x)/8.,ro+q.y/${bak.rader.toFixed(1)}); v1=vec2((k1+q.x)/8.,ro+q.y/${bak.rader.toFixed(1)});
 vec3 hf=normalize(vec3(v.x,0.,v.z)+1e-4); vec3 rt=vec3(hf.z,0.,-hf.x); float te=clamp(el,-.1,1.35); te=e>.5?te:clamp(el,-.05,.42); vec3 up=normalize(vec3(-hf.x*sin(te),cos(te),-hf.z*sin(te)));
 float S=M.z*sc; float vaie=sin(uTid*1.3+a.x*.3+a.z*.2)*.012*a.w*q.y*q.y; w=a.xyz+vec3(0.,S*.5,0.)+rt*(position.x*S*bs+vaie)+up*position.y*S; w+=v*b.z*.35*0.; rd=b.y; hh=a.w; ry=rot; fot=a.xz; sen=vec3(b.z,a.y,L); gl_Position=projectionMatrix*viewMatrix*vec4(w,1.); }`,
    fragmentShader: LYS + `uniform sampler2D tF,tN; varying vec2 v0,v1; varying float bl,rd,hh,ry; varying vec3 w,sen; varying vec2 fot;
void main(){ vec4 c=mix(texture2D(tF,v0,-.6),texture2D(tF,v1,-.6),bl); float tr=.5*clamp(1.-sen.z/900.,.25,1.); if(c.a<tr) discard; vec4 nn=mix(texture2D(tN,v0),texture2D(tN,v1),bl); vec3 n=normalize(nn.xyz/max(nn.a,.01)*2.-1.); float cr=cos(ry),sr=sin(ry); n=vec3(n.x*cr+n.z*sr,n.y,-n.x*sr+n.z*cr);
 vec3 alb=c.rgb/max(c.a,.01); alb=pow(alb,vec3(1.15))*(.72+.5*fract(rd*17.3)); alb*=mix(vec3(1.12,1.02,.75),vec3(.82,1.,.86),fract(rd*5.7)); float rel=max(w.y-sen.y,0.);
 vec2 L=lysAt(fot+uSol.xz*(sen.x*1.5+1.),rel+1.5); float nl=dot(n,uSol); vec3 gj=alb*vec3(1.1,1.25,.45)*uSolF*.16*max(-dot(normalize(w-cameraPosition),-uSol)*.5+.5,0.)*L.x; vec3 u=belys(alb,n,L.x*smoothstep(-.35,.7,nl)*1.05,mix(.5,1.,rel/hh))+gj; gl_FragColor=vec4(dis(u,w),1.); ${SLUTT} }` });
  mat.extensions.derivatives = true;
  for (const L of fl.values()) { const g = new THREE.InstancedBufferGeometry(), p = new THREE.PlaneGeometry(1, 1); g.index = p.index; g.setAttribute('position', p.attributes.position); const A = new Float32Array(L.length * 4), B = new Float32Array(L.length * 3), bb = new THREE.Box3(); L.forEach((q, i) => { A.set([q[0], q[1] - .15, q[2], q[3]], i * 4); B.set([q[4], q[5], q[6]], i * 3); bb.expandByPoint(new THREE.Vector3(q[0], q[1] + q[3] / 2, q[2])); }); g.setAttribute('a', new THREE.InstancedBufferAttribute(A, 4)); g.setAttribute('b', new THREE.InstancedBufferAttribute(B, 3)); g.instanceCount = L.length; g.boundingSphere = bb.getBoundingSphere(new THREE.Sphere()); g.boundingSphere.radius += 25; const m = new THREE.Mesh(g, mat); G.add(m); }
  return G;
}
