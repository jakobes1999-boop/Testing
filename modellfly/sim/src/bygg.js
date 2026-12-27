import * as THREE from 'three'; import { U, LYS, SLUTT } from './lys.js';
export function lagBygg(buf, meta, T) {
  const mat = new THREE.ShaderMaterial({ uniforms: { ...U, puss: { value: T.puss } }, side: 2,
    vertexShader: `attribute vec2 uv2_; attribute vec4 farge; uniform vec3 uO; varying vec3 w,n; varying vec2 t; varying vec3 c; varying float ty,et_; void main(){ w=position*.02+uO; n=normal; t=uv2_*.02; c=farge.rgb; ty=floor(farge.a*255.+.5); et_=floor(ty/16.); ty-=et_*16.; gl_Position=projectionMatrix*viewMatrix*vec4(w,1.); }`.replace('uniform vec3 uO;', '').replace('position*.02+uO', '(modelMatrix*vec4(position,1.)).xyz'),
    fragmentShader: LYS + `varying vec3 w,n; varying vec2 t; varying vec3 c; varying float ty,et_; uniform sampler2D puss;
float boks(vec2 p,vec2 b,vec2 a){ vec2 d=smoothstep(b+a,b-a,abs(p)); return d.x*d.y; }
void main(){ vec3 N=normalize(n); vec3 alb=pow(c,vec3(2.2)); { float gm=dot(alb,vec3(.3,.6,.1)); alb=mix(vec3(gm),alb,mix(1.,.72,smoothstep(.35,.8,(max(alb.r,max(alb.g,alb.b))-min(alb.r,min(alb.g,alb.b)))/max(max(alb.r,max(alb.g,alb.b)),.01)))); } float rel=t.y; vec3 V=normalize(cameraPosition-w); float glass=0.,gl=0.; float av=length(w-cameraPosition);
 if(ty>11.5){ // lykter, benker, hekker, netting og murer
   if(ty>14.5){ vec2 b=vec2(t.x*1.6,t.y*3.4); b.x+=.5*mod(floor(b.y),2.); vec2 bf=fract(b); alb*=.72+.42*h21(floor(b)); alb*=1.-.45*(1.-smoothstep(12.,45.,av))*(1.-smoothstep(.03,.12,min(min(bf.x,1.-bf.x),min(bf.y,1.-bf.y)))); }
   else if(ty>13.5){ vec2 q=vec2(t.x+t.y,t.x-t.y)*9.; vec2 fw=fwidth(q); vec2 d=abs(fract(q)-.5); float m=max(smoothstep(.5-.05-fw.x,.5-.05+fw.x,d.x),smoothstep(.5-.05-fw.y,.5-.05+fw.y,d.y)); m=mix(m,.22,smoothstep(.35,1.,max(fw.x,fw.y))); m=max(m,smoothstep(.03+fwidth(t.y),.03,abs(t.y-1.27))); if(m<h21(gl_FragCoord.xy)*.98+.01) discard; }
   else if(ty>12.5){ float a_=stoy(w.xz*7.+w.y*5.),b_=stoy(vec2(w.x-w.z,w.y)*17.); alb*=.45+.55*a_+.5*b_*b_; N=normalize(N+(vec3(a_,b_,stoy(w.zy*9.))-.5)*1.1); }
 } else if(ty>7.5){ // tak
   if(ty>9.5){ float r=fract(t.y*3.6); float f=1.-smoothstep(25.,110.,av); alb*=.86+.22*stoy(vec2(t.x*3.,floor(t.y*3.6)))*f+.12*stoy(w.xz*.4); alb*=1.-.35*f*(1.-smoothstep(0.,.16,r)); }
   else alb*=.8+.35*stoy(w.xz*.35)+.1*stoy(w.xz*2.3);
 } else {
   float et=ty<.5?3.25:ty<2.5?2.85:3.5; float y=t.y-(ty<.5?.9:.55); vec2 q=vec2(t.x,y/et); vec2 id=floor(q),f=fract(q)-.5; vec2 fw=max(fwidth(q),vec2(1e-4)); float r=h21(id+floor(c.rg*91.)); 
   vec2 hb=ty<.5?vec2(.19,.29):ty<1.5?vec2(.27,.23):ty<2.5?vec2(.20,.21):ty<3.5?vec2(.40,.30):vec2(.3,.2); f.y-=ty<.5?.02:.05; vec2 aa=fw*.75;
   float vis=step(0.,y)*(et_>14.5?1.:step(id.y,et_-.5))*(ty>3.5&&ty<4.5?0.:1.); if(ty>4.5) vis*=step(.45,r); if(ty>1.5&&ty<2.5) vis*=step(.22,r);
   float ram=boks(f,hb+vec2(.035,.03),aa)*vis, rute=boks(f,hb,aa)*vis; float spr=(1.-smoothstep(.012,.012+aa.x*1.5,abs(f.x)))*(ty<2.5?1.:0.)+(1.-smoothstep(.012,.012+aa.y*1.5,abs(f.y-hb.y*.35)))*(ty<.5?1.:0.); float skj=max(1.-max(fw.x,fw.y)*2.2,0.);
   vec3 v0=alb; vec3 pt=texture2D(puss,vec2(w.x+w.z,w.y)*.31).rgb; 
   if(ty<.5) alb*=pt*1.35*(.9+.18*stoy(vec2(t.x*.7,w.y*.5)));
   else if(ty<1.5||ty>4.5){ vec2 b=vec2(t.x*3.1*4.,w.y*13.3); b.x+=.5*mod(floor(b.y),2.); vec2 bf=fract(b); float fu=1.-smoothstep(10.,45.,av); alb*=.82+.3*h21(floor(b))*fu+.12*stoy(w.xz+w.y)+(1.-fu)*.15; alb=mix(alb,vec3(.42,.39,.35),fu*.7*(1.-smoothstep(.03,.1,min(bf.x,1.-bf.x)*.35)*smoothstep(.03,.12,min(bf.y,1.-bf.y)))); }
   else if(ty<2.5){ float b=fract(w.y*6.5); alb*=1.-.32*(1.-smoothstep(20.,70.,av))*(1.-smoothstep(0.,.14,b)); alb*=.92+.14*stoy(vec2(t.x*2.,floor(w.y*6.5))); }
   else alb*=.9+.18*stoy(vec2(floor(t.x),floor(w.y/3.5))*3.7);
   if(y<0.) alb=mix(vec3(.26,.25,.24),alb,.25);
   if(ty<.5) alb=mix(alb,v0*1.25+.03,(1.-smoothstep(.03,.05,abs(fract(q.y)-.015)))*skj*step(0.,y));
   vec3 rf=ty>2.5?vec3(.10,.11,.12):vec3(.78,.77,.73); alb=mix(alb,rf,ram*(1.-rute)); glass=rute*(1.-clamp(spr,0.,1.)*skj); alb=mix(alb,rf,rute*clamp(spr,0.,1.)*skj); 
   vec3 inne=mix(vec3(.03,.035,.04),vec3(.45,.42,.36),step(.72,h21(id*1.7+3.))*smoothstep(-.02,.02,abs(f.x)-hb.x*.45)*.8); alb=mix(alb,inne,glass);
   alb*=1.-.35*boks(f-vec2(0.,hb.y-.015),vec2(hb.x,.03),aa)*vis*skj; gl=r;
 }
 vec2 L=lysAt(w.xz+N.xz*1.6,rel+(ty>7.5?1.:.2)); float ao=ty>7.5?1.:mix(.55,1.,clamp(rel/12.,0.,1.))*mix(L.y,1.,.45); vec3 u=belys(alb,N,L.x*flySk(w),ao);
 if(glass>.01){ vec3 nn=normalize(N+vec3(gl-.5,(fract(gl*7.)-.5),fract(gl*13.)-.5)*.02); vec3 r=reflect(-V,nn); float fr=.06+.94*pow(1.-max(dot(V,nn),0.),4.); vec3 him=r.y>0.?mix(vec3(.95,1.,1.08),vec3(.28,.46,.85),clamp(r.y*1.8,0.,1.))*1.35:vec3(.16,.18,.13); float hor=smoothstep(-.02,.18,r.y-.12*stoy(r.xz*9.)); u=mix(u,mix(vec3(.13,.16,.10),him,hor),fr*glass)+uSolF*2.*glass*pow(max(dot(r,uSol),0.),900.); }
 gl_FragColor=vec4(dis(u,w),1.); ${SLUTT} }` });
  const G = new THREE.Group();
  for (const [cx, z0, cz, n, ni, o, det] of meta) {
    const g = new THREE.BufferGeometry(), a = new THREE.InterleavedBuffer(new Int16Array(buf, o, n * 4), 4);
    g.setAttribute('position', new THREE.InterleavedBufferAttribute(a, 3, 0)); g.setAttribute('normal', new THREE.InterleavedBufferAttribute(new THREE.InterleavedBuffer(new Int8Array(buf, o + n * 8, n * 4), 4), 3, 0, true)); g.setAttribute('uv2_', new THREE.BufferAttribute(new Int16Array(buf, o + n * 12, n * 2), 2)); g.setAttribute('farge', new THREE.BufferAttribute(new Uint8Array(buf, o + n * 16, n * 4), 4, true)); g.setIndex(new THREE.BufferAttribute(new Uint32Array(buf, o + n * 20, ni), 1));
    const m = new THREE.Mesh(g, mat); m.position.set(cx, z0, cz); m.scale.setScalar(.02); m.updateMatrix(); m.matrixAutoUpdate = false; g.computeBoundingSphere(); if (det) m.userData.det = [cx, cz]; G.add(m);
  }
  G.userData.mat = mat; G.userData.naer = (x, z, R) => { for (const m of G.children) if (m.userData.det) m.visible = Math.hypot(m.userData.det[0] - x, m.userData.det[1] - z) < R; };   // små detaljer tegnes bare i nærheten
  return G;
}
