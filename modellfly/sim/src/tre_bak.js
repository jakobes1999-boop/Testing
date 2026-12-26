import * as THREE from 'three'; import { Tree, TreePreset } from '@dgreenheck/ez-tree'; 
// Kjøres én gang (bak_traer.sh): trær bakes til bildekort fra 8 retninger og 2 høyder, så 32 000 trær koster nesten ingenting
const tett = (o, b, l) => { for (const k in b) Object.assign(o.branch[k], b[k]); Object.assign(o.leaves, l); };
export const ARTER = [   // norsk preg: tettere løv, bjørk med hengende greiner, gran helt ned til bakken
  ['Ash Medium', o => tett(o, { children: { 0: 10, 1: 5, 2: 4 }, start: { 1: .24, 2: .2, 3: 0 }, length: { 0: 40, 1: 24, 2: 11, 3: 5 } }, { count: 20, size: 3.1 })],
  ['Aspen Medium', o => { o.branch.levels = 3; tett(o, { children: { 0: 22, 1: 4, 2: 3 }, start: { 1: .22, 2: .2, 3: .1 }, angle: { 1: 52, 2: 40, 3: 50 }, length: { 0: 50, 1: 15, 2: 8, 3: 6 }, radius: { 0: 1.05, 1: .4, 2: .6, 3: .6 }, gnarliness: { 0: .04, 1: .14, 2: .16, 3: .1 } }, { count: 15, size: 2.0, start: 0 }); o.branch.force.strength = -.035; }],
  ['Oak Medium', o => tett(o, { children: { 0: 9, 1: 5, 2: 4 } }, { count: Math.round(o.leaves.count * 1.7), size: o.leaves.size * 1.12 })],
  ['Oak Large', o => tett(o, { children: { 0: 11, 1: 5, 2: 4 } }, { count: Math.round(o.leaves.count * 1.6), size: o.leaves.size * 1.15 })],
  ['Pine Medium', o => tett(o, { children: { 0: 170 }, start: { 1: .07 }, length: { 0: 52, 1: 17 }, angle: { 1: 104 } }, { count: 46, size: 1.55 })],
  ['Bush 1', o => tett(o, {}, { count: Math.round(o.leaves.count * 1.8) })]];
export const vent = ms => new Promise(r => setTimeout(r, ms));
export async function bakTraer(R, C = 256) {
  const nA = 8, nE = 2, W = C * nA, H = C * nE * ARTER.length, maal = [];
  const rt = () => new THREE.WebGLRenderTarget(W, H, { generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter, anisotropy: 4 }); const farge = rt(), norm = rt(); farge.texture.colorSpace = THREE.NoColorSpace;
  const old = { t: R.getRenderTarget(), a: R.autoClear, c: R.getClearColor(new THREE.Color()), al: R.getClearAlpha(), tm: R.toneMapping, cs: R.outputColorSpace }; R.toneMapping = THREE.NoToneMapping; R.autoClear = false;
  R.setClearColor(0x000000, 0); for (const t of [farge, norm]) { R.setRenderTarget(t); R.setScissorTest(false); R.clear(); }
  for (let a = 0; a < ARTER.length; a++) {
    const t = new Tree(); t.loadPreset(ARTER[a][0]); t.options.seed = 1200 + a * 77; ARTER[a][1](t.options); t.generate(); await vent(250);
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
  R.setRenderTarget(old.t); R.autoClear = old.a; R.setClearColor(old.c, old.al); R.toneMapping = old.tm; return { rtF: farge, rtN: norm, maal, rader: nE * ARTER.length };
}

(async () => { const q = new URLSearchParams(location.search), C = +(q.get('c') || 320), R = new THREE.WebGLRenderer({ antialias: false, preserveDrawingBuffer: true }); R.outputColorSpace = THREE.LinearSRGBColorSpace; const b = await bakTraer(R, C), W = C * 8, H = C * b.rader; window.UT = { maal: b.maal, rader: b.rader };
  for (const [n, k] of [['farge', b.rtF], ['norm', b.rtN]]) { const px = new Uint8Array(W * H * 4); R.readRenderTargetPixels(k, 0, 0, W, H, px); const c = document.createElement('canvas'); c.width = W; c.height = H; const g = c.getContext('2d'), im = g.createImageData(W, H); for (let y = 0; y < H; y++) for (let x = 0; x < W * 4; x++) im.data[(H - 1 - y) * W * 4 + x] = px[y * W * 4 + x]; if (n == 'norm') for (let i = 3; i < im.data.length; i += 4) im.data[i] = 255; let ut = ''; for (let i = 0; i < im.data.length; i += 1 << 15) ut += String.fromCharCode.apply(null, im.data.subarray(i, i + (1 << 15))); window.UT[n] = btoa(ut); window.UT.W = W; window.UT.H = H; }
  document.title = 'klar'; })();
