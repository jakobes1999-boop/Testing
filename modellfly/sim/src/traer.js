import * as THREE from 'three'; import { U, LYS, SLUTT } from './lys.js';
export const ANT = 6;   // ask, osp, eik, stor eik, furu, busk
export function tremateriale(bak) {
  const mat = new THREE.ShaderMaterial({ uniforms: { ...U, tF: { value: bak.farge }, tA: { value: bak.alfa }, tN: { value: bak.norm }, uM: { value: bak.maal.map(q => new THREE.Vector3(q.h, q.r, q.S)) } }, side: 2,
    vertexShader: `attribute vec4 a; attribute vec3 b; uniform float uTid; uniform vec3 uM[${ANT}]; varying vec2 v0,v1; varying float bl,rd,hh,ry; varying vec3 w,sen; varying vec2 fot;
void main(){ vec3 M=uM[int(b.x+.5)]; float sc=a.w/M.x; float bs=min(1.35,max(.7,b.z/(M.y*sc)));
 vec3 d=cameraPosition-(a.xyz+vec3(0.,a.w*.5,0.)); float L=length(d); vec3 v=d/L; float el=asin(clamp(v.y,-1.,1.)); float rot=b.y*6.2832; float az=atan(v.x,v.z)-rot; az=mod(az+12.5664,6.2832)/6.2832*8.; float k0=floor(az); bl=smoothstep(.25,.75,az-k0); float k1=mod(k0+1.,8.); k0=mod(k0,8.);
 float e=el>.42?1.:0.; float ce=e>.5?.85:.08; float ro=(b.x*2.+e)/${bak.rader.toFixed(1)}; vec2 q=position.xy+.5; v0=vec2((k0+q.x)/8.,ro+q.y/${bak.rader.toFixed(1)}); v1=vec2((k1+q.x)/8.,ro+q.y/${bak.rader.toFixed(1)});
 vec3 hf=normalize(vec3(v.x,0.,v.z)+1e-4); vec3 rt=vec3(hf.z,0.,-hf.x); float te=clamp(el,-.1,1.35); te=e>.5?te:clamp(el,-.05,.42); vec3 up=normalize(vec3(-hf.x*sin(te),cos(te),-hf.z*sin(te)));
 float S=M.z*sc; float vaie=sin(uTid*1.3+a.x*.3+a.z*.2)*.012*a.w*q.y*q.y; w=a.xyz+vec3(0.,S*.5,0.)+rt*(position.x*S*bs+vaie)+up*position.y*S; w+=v*b.z*.35*0.; rd=b.y; hh=a.w; ry=rot; fot=a.xz; sen=vec3(b.z,a.y,L); gl_Position=projectionMatrix*viewMatrix*vec4(w,1.); }`,
    fragmentShader: LYS + `uniform sampler2D tF,tA,tN; varying vec2 v0,v1; varying float bl,rd,hh,ry; varying vec3 w,sen; varying vec2 fot;
void main(){ float al=mix(texture2D(tA,v0,-.6).r,texture2D(tA,v1,-.6).r,bl); vec3 c=mix(texture2D(tF,v0,-.6).rgb,texture2D(tF,v1,-.6).rgb,bl); float tr=.5*clamp(1.-sen.z/900.,.25,1.); if(al<tr) discard; vec3 nn=mix(texture2D(tN,v0).rgb,texture2D(tN,v1).rgb,bl); vec3 n=normalize(nn*2.-1.); float cr=cos(ry),sr=sin(ry); n=vec3(n.x*cr+n.z*sr,n.y,-n.x*sr+n.z*cr);
 vec3 alb=c; alb=pow(alb,vec3(1.15))*(.72+.5*fract(rd*17.3)); alb*=mix(vec3(1.12,1.02,.75),vec3(.82,1.,.86),fract(rd*5.7)); float rel=max(w.y-sen.y,0.);
 vec2 L=lysMyk(fot+uSol.xz*(sen.x*1.5+1.)+(vec2(fract(rd*31.),fract(rd*57.))-.5)*2.,rel+1.5+(stoy(w.xz*1.1+w.y*1.7)-.5)*3.,2.6+hh*.12); L.x=.10+.90*L.x; float nl=dot(n,uSol); vec3 gj=alb*vec3(1.1,1.25,.45)*uSolF*.16*max(-dot(normalize(w-cameraPosition),-uSol)*.5+.5,0.)*L.x; vec3 u=belys(alb,n,L.x*smoothstep(-.35,.7,nl)*1.05,mix(.5,1.,rel/hh))+gj; gl_FragColor=vec4(dis(u,w),1.); ${SLUTT} }` });
  mat.extensions.derivatives = true; return mat;
}
export function lagTraer(D, sk, bak, andel = 1) {
  const n = D.length / 6 | 0, G = new THREE.Group(), fl = new Map(); let s = 7; const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647;
  for (let i = 0; i < n; i++) { if (andel < 1 && rnd() > andel && Math.hypot(D[i * 6], D[i * 6 + 1]) / sk > 420) continue; const x = D[i * 6] / sk, z = D[i * 6 + 1] / sk, k = Math.floor(x / 270) + ',' + Math.floor(z / 270); if (!fl.has(k)) fl.set(k, []); const h = D[i * 6 + 3] / 100, q = rnd(); const art = h < 3.6 ? 5 : q < .09 && h > 7 ? 4 : h > 17 ? 3 : q < .4 ? 0 : q < .62 ? 1 : 2; fl.get(k).push([x, D[i * 6 + 2] / 100, z, h, art, rnd(), D[i * 6 + 4] / 100]); }
  const mat = tremateriale(bak);
  for (const L of fl.values()) { const g = new THREE.InstancedBufferGeometry(), p = new THREE.PlaneGeometry(1, 1); g.index = p.index; g.setAttribute('position', p.attributes.position); const A = new Float32Array(L.length * 4), B = new Float32Array(L.length * 3), bb = new THREE.Box3(); L.forEach((q, i) => { A.set([q[0], q[1] - .15, q[2], q[3]], i * 4); B.set([q[4], q[5], q[6]], i * 3); bb.expandByPoint(new THREE.Vector3(q[0], q[1] + q[3] / 2, q[2])); }); g.setAttribute('a', new THREE.InstancedBufferAttribute(A, 4)); g.setAttribute('b', new THREE.InstancedBufferAttribute(B, 3)); g.instanceCount = L.length; g.boundingSphere = bb.getBoundingSphere(new THREE.Sphere()); g.boundingSphere.radius += 25; const m = new THREE.Mesh(g, mat); G.add(m); }
  return G;
}
