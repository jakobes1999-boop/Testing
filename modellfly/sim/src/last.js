import * as THREE from 'three';
export async function hent(n) { const D = window.KORP_DATA; if (D && D[n]) { const b = atob(D[n]), a = new Uint8Array(b.length); for (let i = 0; i < b.length; i++) a[i] = b.charCodeAt(i); return a.buffer; } const r = await fetch('data/' + n); if (!r.ok) throw Error(n); return r.arrayBuffer(); }
export const hentJson = async n => JSON.parse(new TextDecoder().decode(await hent(n)));
export async function hentBilde(n, { srgb = false, gjenta = false, aniso = 8, mip = true } = {}) {
  const u = URL.createObjectURL(new Blob([await hent(n)], { type: n.endsWith('png') ? 'image/png' : 'image/jpeg' })), im = new Image(); await new Promise((ok, f) => { im.onload = ok; im.onerror = f; im.src = u; }); URL.revokeObjectURL(u); const t = new THREE.Texture(im); if (srgb) t.colorSpace = THREE.SRGBColorSpace; if (gjenta) t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = aniso; t.generateMipmaps = mip; if (!mip) t.minFilter = THREE.LinearFilter; t.needsUpdate = true; return t;
}
