import * as THREE from 'three'; import { hent, hentJson, hentBilde } from './last.js'; import { U } from './lys.js'; import { lagHoyde, lagBakke, lagBaner } from './bakke.js'; import { lagBygg } from './bygg.js'; import { bakTraer, lagTraer } from './traer.js'; import { lagHimmel } from './himmel.js';
export async function lagVerden(R, si = () => {}, o = {}) {
  const S = new THREE.Scene(); si('Leser kartet', .05); const m = await hentJson('meta.json'), hn = new Uint16Array(await hent('h_naer.bin')), hf = new Uint16Array(await hent('h_fjern.bin')), h = lagHoyde(hn, hf, m);
  const T = {}; for (const n of ['naer_a', 'naer_b', 'fjern_a', 'fjern_b']) T[n] = await hentBilde(n + '.png', { aniso: 4 }); for (const n of ['gress1', 'gress2', 'gress3', 'asfalt', 'grus', 'puss']) T[n] = await hentBilde(n + '.jpg', { srgb: true, gjenta: true });
  U.tLys.value = await hentBilde('lys.png', { mip: false, aniso: 1 }); U.uKart.value.set(m.bx, m.by, 1 / m.N, m.N); si('Bygger terrenget', .3); S.add(lagBakke(h, m, T), lagBaner(h, await hentJson('baner.json')));
  si('Setter opp bygningene', .5); S.add(lagBygg(await hent('bygg.bin'), await hentJson('bygg.json'), T)); si('Planter 32 000 trær', .65); const bak = await bakTraer(R, o.tre || 256); S.add(lagTraer(new Int16Array(await hent('traer.bin')), m.trs, bak, o.andel || 1));
  si('Himmel og lys', .85); const hi = lagHimmel(await hent('himmel.hdr'), R); S.add(hi.himmel); S.environment = hi.env; return { S, h, m, bak, hi };
}
