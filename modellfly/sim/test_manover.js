// node test_manover.js [fly] [cgFram i mm] : harde manøvrer. Måler største angrepsvinkel, om flyet slipper taket, og hva det gjør uten spak på ulik gass
const { buildSync } = require('esbuild'), fs = require('fs'), path = require('path'), o = '/tmp/man_' + process.pid + '.cjs'; buildSync({ entryPoints: [path.join(__dirname, 'src/fysikk.js')], bundle: true, format: 'cjs', platform: 'node', outfile: o }); const F = require(o), A = JSON.parse(fs.readFileSync(path.join(__dirname, 'data/aero.json'))); fs.unlinkSync(o);
const dt = 1 / 600, N = process.argv[2] ? process.argv[2].split(',') : Object.keys(A), dx = +(process.argv[3] || 0) / 1e3, luft = v => ({ h: () => 340, vind: v ? new F.Vind(v, 200, 1) : null, hinder: null, rull: () => .09, frik: () => 1 });
const S = (o = {}) => ({ roll: 0, stig: 0, gir: 0, gass: .6, klaff: 0, trim: 0, ...o });
function flytt(a) { return dx ? { ...a, cg: [a.cg[0] - dx, a.cg[1], a.cg[2]], tab: { ...a.tab, Cm: a.tab.Cm.map((m, i) => m + a.tab.CZ[i] * dx / a.c) }, hale: { ...a.hale, Cm: a.hale.Cm.map((m, i) => m + a.hale.CZ[i] * dx / a.c) }, flap: { ...a.flap, Cm: a.flap.Cm.map((m, i) => m + a.flap.CZ[i] * dx / a.c) } } : a; }
const ny = (n, V, g, v = 0) => { const a = F.medYtelse(flytt(A[n]), 'plan', n), f = new F.Fly(a, F.kropp(n, a.cg), luft(v)); f.gyro = g; f.plasser([0, 400, 0], 0, V); f.n = .75; if (v) { const w = f.m.vind; for (let i = 0; i < 6000; i++) w.steg(dt, f.p, 60, V); const u = w.steg(dt, f.p, 60, V); for (let i = 0; i < 3; i++) f.v[i] += u[i]; } return f; };
const glid = (s, k, v) => { const c = s[k], u = Math.abs(v) > Math.abs(c) && v * c >= 0, r = (u ? 2.6 : 6.5) * dt; s[k] = c + F.klem(v - c, -r, r); };   // tastaturet i simulatoren
let sum = {};
for (const n of N) { const Vk = n == 'sr71' ? [16, 22, 28] : [10, 14, 18]; console.log('==', n, dx ? `tyngdepunkt ${dx * 1e3} mm fram` : '');
  for (const g of [2, 1]) {
    // 1) uten spak på fast gass i 10 s: hvor mye stiger nesen?
    const L = []; for (const gass of [.4, .6, .8, 1]) { const f = ny(n, Vk[1], g); let m = 0; for (let i = 0; i < 12 / dt; i++) { f.steg(dt, S({ gass, roll: F.klem(-f.vinkler.krenk * .02, -1, 1) })); if (f.tid > 3) m = Math.max(m, Math.abs(f.vinkler.stig)); } L.push(`${gass}: ${f.vinkler.stig.toFixed(0)}° (maks ${m.toFixed(0)}) ${(f.tas * 3.6).toFixed(0)} km/t ${(f.p[1] - 400).toFixed(0)} m`); }
    console.log([, 'gyro      ', 'nybegynner'][g], 'uten spak, gass', L.join(' | '));
    // 2) harde manøvrer
    for (const [navn, sty] of [['bratt sving, full opp', t => t < .55 ? { roll: 1 } : t < 6 ? { stig: 1 } : {}], ['opp og ned annethvert halve sekund', t => t < 6 ? { stig: Math.floor(t * 2) % 2 ? -1 : 1 } : {}], ['side til side', t => t < 6 ? { roll: Math.floor(t * 1.5) % 2 ? -1 : 1 } : {}], ['siderorspark', t => t < 5 ? { gir: Math.floor(t) % 2 ? -1 : 1 } : {}], ['alt samtidig', t => t < 7 ? { roll: Math.sin(t * 5.1) > 0 ? 1 : -1, stig: Math.sin(t * 3.3) > -.2 ? 1 : -.5, gir: Math.sin(t * 7.7) > .3 ? 1 : 0 } : {}]]) { const L = []; let am = 0, bm = 0, slapp = 0, rg = 0;
      for (const V of Vk) for (const v of [0, 6]) { const f = ny(n, V, g, v), s = S({ gass: .8 }); let tap = 0, a1 = 0, b1 = 0; for (let i = 0; i < 9 / dt; i++) { const m = sty(i * dt); for (const k of ['roll', 'stig', 'gir']) glid(s, k, m[k] || 0); f.steg(dt, s); a1 = Math.max(a1, f.alfa); b1 = Math.max(b1, Math.abs(f.beta)); if (f.alfa > 26 || Math.abs(f.beta) > 24) tap += dt; } am = Math.max(am, a1); bm = Math.max(bm, b1); if (tap > .25) slapp++; rg = Math.max(rg, tap); }
      console.log('   ', navn.padEnd(36), `største alfa ${am.toFixed(0)}, skli ${bm.toFixed(0)}, slapp taket i ${slapp} av 6 (${rg.toFixed(1)} s)`); (sum[n] ??= [0, 0])[0] += slapp; sum[n][1] += 6; }
  } }
console.log('slapp taket:', JSON.stringify(sum));
