import * as THREE from 'three'; import { inflateSync } from 'fflate';
// Data ligger enten som vedlagte skript (window.KORP_DATA, komprimert base64, virker uten nett) eller som filer ved siden av
export async function hent(n) {
  const D = window.KORP_DATA; if (D && D[n]) { const b = atob(D[n]), a = new Uint8Array(b.length); for (let i = 0; i < b.length; i++) a[i] = b.charCodeAt(i); if (!n.startsWith('naer_')) delete D[n]; await 0; if (a[0] == 1) return inflateSync(a.subarray(1)).buffer; return a.slice(1).buffer; }
  const r = await fetch('data/' + n); if (!r.ok) throw Error('Fant ikke ' + n); return r.arrayBuffer();
}
// Tilvalgte kart ligger i egne skript som hentes først når de trengs
export async function hentSkript(navn, si = () => {}) { const L = (window.KORP_TILVALG || {})[navn]; if (!L) return; for (let i = 0; i < L.length; i++) { si(i / L.length); await new Promise((ok, f) => { const s = document.createElement('script'); s.src = L[i]; s.onload = () => { s.remove(); ok(); }; s.onerror = () => f(Error('Fant ikke ' + L[i])); document.body.appendChild(s); }); } }
export const hentJson = async n => JSON.parse(new TextDecoder().decode(await hent(n)));
async function bilde(n) { const t = n.endsWith('png') ? 'image/png' : 'image/jpeg', blob = new Blob([await hent(n)], { type: t }), im = new Image(), u = URL.createObjectURL(blob); try { await new Promise((ok, f) => { im.onload = ok; im.onerror = () => f(Error('Bildet ' + n + ' lot seg ikke åpne')); im.src = u; }); } finally { setTimeout(() => URL.revokeObjectURL(u), 1000); } return im; }
export async function hentBilde(n, { srgb = false, gjenta = false, aniso = 8, mip = true, maks = 0 } = {}) {
  let im = await bilde(n); if (maks && im.width > maks) { const c = document.createElement('canvas'), k = maks / im.width; c.width = maks; c.height = Math.round(im.height * k); c.getContext('2d').drawImage(im, 0, 0, c.width, c.height); im = c; }
  const t = new THREE.Texture(im); if (srgb) t.colorSpace = THREE.SRGBColorSpace; if (gjenta) t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = aniso; t.generateMipmaps = mip; if (!mip) t.minFilter = THREE.LinearFilter; t.needsUpdate = true; return t;
}
export async function hentPiksler(n, W) { const im = await bilde(n), c = document.createElement('canvas'), w = W || im.width, h = Math.round(im.height * w / im.width); c.width = w; c.height = h; const g = c.getContext('2d', { willReadFrequently: true }); g.imageSmoothingEnabled = !!W; g.drawImage(im, 0, 0, w, h); return { d: g.getImageData(0, 0, w, h).data, w, h }; }
