// Felles lys: sol med forhåndsberegnet skygge fra høydedata, himmellys, dis.
import * as THREE from 'three';
export const SOL = new THREE.Vector3(Math.sin(222 * Math.PI / 180) * Math.cos(42 * Math.PI / 180), Math.sin(42 * Math.PI / 180), -Math.cos(222 * Math.PI / 180) * Math.cos(42 * Math.PI / 180));
export const U = {
  tLys: { value: null }, uKart: { value: new THREE.Vector4() }, uStor: { value: new THREE.Vector4(0, 0, 0, 0) }, uSol: { value: SOL }, uSolF: { value: new THREE.Color(3.3, 3.0, 2.55) }, uHim: { value: new THREE.Color(.98, 1.2, 1.55) }, uBak: { value: new THREE.Color(.50, .50, .38) },
  uDis: { value: new THREE.Color(.60, .72, .88) }, uDisT: { value: 1 / 9500 }, uTid: { value: 0 }, uFly: { value: new THREE.Vector4(0, -99, 0, .3) }, tSk: { value: null }, uSkM: { value: new THREE.Matrix4().makeScale(0, 0, 0) }, uSkH: { value: 0 }
};
export const LYS = /* glsl */`
uniform sampler2D tLys; uniform vec4 uKart; uniform vec3 uSol,uSolF,uHim,uBak,uDis; uniform float uDisT,uTid; uniform vec4 uFly; uniform sampler2D tSk; uniform mat4 uSkM; uniform float uSkH;
vec2 lysTex(vec2 xz){ return vec2((xz.x-uKart.x)*uKart.z, 1.-(-xz.y-uKart.y)*uKart.z); }
// x: sol 0..1 i høyden h over bakken, y: himmelandel
vec2 lysAt(vec2 xz,float h){ vec2 t=lysTex(xz); vec4 q=texture2D(tLys,vec2(t.x,1.-t.y)); float s=q.r*q.r*63.75; float inne=step(0.,t.x)*step(t.x,1.)*step(0.,t.y)*step(t.y,1.); return vec2(mix(1.,1.-smoothstep(h+.15,h+1.1,s),inne),mix(1.,q.g,inne)); }
// mykere utgave til trær: kronene slipper lys gjennom
vec2 lysMyk(vec2 xz,float h,float m){ vec2 t=lysTex(xz); vec4 q=texture2D(tLys,vec2(t.x,1.-t.y)); float s=q.r*q.r*63.75; float inne=step(0.,t.x)*step(t.x,1.)*step(0.,t.y)*step(t.y,1.); return vec2(mix(1.,1.-smoothstep(h-m,h+m,s),inne),mix(1.,q.g,inne)); }
// skyggen av flyet: uskarp i takt med høyden, fordi sola ikke er et punkt
float flySk(vec3 w){ vec4 q=uSkM*vec4(w,1.); if(q.x<=0.||q.x>=1.||q.y<=0.||q.y>=1.||q.w<.5) return 1.; float k=max(dot(w-cameraPosition,w-cameraPosition),1.); return 1.-texture2D(tSk,q.xy,uSkH).r*step(w.y,uFly.y+.2); }
vec3 belys(vec3 alb,vec3 n,float sol,float ao){ float d=max(dot(n,uSol),0.); vec3 hi=mix(uBak,uHim,n.y*.5+.5); return alb*(uSolF*d*sol+hi*mix(.25,1.,ao)); }
vec3 dis(vec3 c,vec3 w){ vec3 v=w-cameraPosition; float l=length(v); float f=1.-exp(-l*uDisT); float s=pow(max(dot(v/l,uSol),0.),6.); return mix(c,uDis*1.25+vec3(.35,.28,.18)*s,f*.9); }
float h21(vec2 p){ p=fract(p*vec2(123.34,456.21)); p+=dot(p,p+45.32); return fract(p.x*p.y); }
float stoy(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x),f.y); }
`;
export const SLUTT = `
#include <tonemapping_fragment>
#include <colorspace_fragment>
`;
