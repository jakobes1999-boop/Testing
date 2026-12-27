// Flyfysikk med 6 frihetsgrader. Verden: x øst, y opp, z sør (m). Flyakser: x styrbord, y opp, z bakover. Ingen avhengigheter, så den kan testes i node.
const G = 9.81, RHO = 1.2, R2D = 180 / Math.PI, klem = (v, a, b) => v < a ? a : v > b ? b : v, bland = (a, b, t) => a + (b - a) * t, glatt = (a, b, x) => { const t = klem((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
export { klem, bland, glatt };
export function rot(q, v) { const [x, y, z, w] = q, tx = 2 * (y * v[2] - z * v[1]), ty = 2 * (z * v[0] - x * v[2]), tz = 2 * (x * v[1] - y * v[0]); return [v[0] + w * tx + y * tz - z * ty, v[1] + w * ty + z * tx - x * tz, v[2] + w * tz + x * ty - y * tx]; }
export const rotInv = (q, v) => rot([-q[0], -q[1], -q[2], q[3]], v);
const kryss = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
// Vifte og batteri for hvert fly. A dyseareal, T0 statisk skyv, P effekt og V spenning ved full gass, H rotorens dreieimpuls, tak = gassgrense satt i senderen
const TRYKT = { A: 735e-6, P: 57, V: 11.1, T0: 1.315, tau: .16, mAh: 350, ri: .075, H: 1.2e-3, tak: 1 };
export const VIFTER = { korp: TRYKT, yf23: { ...TRYKT, mAh: 500, ri: .055 }, sr71: { A: 1816e-6, P: 360, V: 11.1, T0: 5.7, tau: .22, mAh: 2200, ri: .022, H: 0, tak: 1 } };
// Jetutgavene 2.0. Motordata fra JetCats datablad: T0 skyv pr. motor (N), nI tomgang som andel av fullt turtall, e slik at skyv = T0 * n^e treffer både tomgang og full gass, md luft gjennom motoren (kg/s), ff drivstoff ved tomgang og full gass (ml/min), rpm.
// Anslag: mb kald luft som følger med rundt motoren og bare får igjen 65 % av farten, tid til full gass ca. 4 s, H rotorens dreieimpuls
Object.assign(VIFTER, { sr71j: { jet: true, ant: 2, T0: 24, nI: 85 / 245, e: 4.14, md: .05, mb: .096, ff: [12, 90], rpm: 245e3, H: .34, tak: 1, V: 12, tank: 1000 }, yf23j: { jet: true, ant: 1, T0: 63, nI: 50 / 165, e: 3.47, md: .16, mb: .12, ff: [70, 240], rpm: 165e3, H: .6, tak: 1, V: 12, tank: 1500 } });
export const SKALA = { sr71j: ['sr71', 1.8], yf23j: ['yf23', 2.5] };
const KJØPT = { A: 560e-6, P: 122, T0: 1.57, tau: .14, H: .7e-3, mAh: 500, ri: .055, tak: .86 };   // 30 mm vifte fra butikk: oppgitt 200 g ved 10 A, regnet med 160 g montert
export function medYtelse(a, ytelse, navn = 'korp') {   // «svak»: 14 % mindre skyv, 7 % tyngre og mer motstand, slik små printede vifter og fly ofte blir
  const V0 = VIFTER[navn], sv = ytelse == 'svak', kj = ytelse == 'kjøpt' && !V0.jet && navn != 'sr71', vf = { ...V0, ...(kj ? KJØPT : {}) }; if (sv) vf.T0 *= .858; vf.Ve0 = vf.jet ? 0 : Math.sqrt(vf.T0 / RHO / vf.A); const dm = kj && navn == 'korp' ? .016 : 0, km = sv ? 1.07 : 1 + dm / a.m;
  return { ...a, vf, miks: a.mikser && a.mikser[kj ? 'kjøpt' : sv ? 'svak' : 'plan'], neser: a.neser && a.neser[kj ? 'kjøpt' : sv ? 'svak' : 'plan'], farter: vf.jet && a.farter && a.farter[sv ? 'svak' : 'plan'], m: a.m * km, I: a.I.map(x => x * km), tab: sv ? { ...a.tab, CX: a.tab.CX.map((x, i) => x - .006 * Math.cos(a.tab.a[i] / R2D)) } : a.tab };
}
export const strale = (vf, n, V) => { V = Math.max(V, 0); let v = V + vf.Ve0 * n + .01; const c = (vf.Ve0 * n) ** 3; for (let i = 0; i < 9; i++) v -= (v * v * v - v * V * V - c) / (3 * v * v - V * V + 1e-6); return v > V ? v : V; };   // starter alltid over løsningen, så den kan ikke hoppe   // strålefart ved turtall n og flyfart V, konstant effekt
const OCV = [[0, 9.6], [.05, 10.5], [.12, 10.95], [.3, 11.25], [.5, 11.45], [.7, 11.8], [.9, 12.3], [1, 12.6]];
const ocv = s => { for (let i = 1; i < OCV.length; i++) if (s <= OCV[i][0]) return bland(OCV[i - 1][1], OCV[i][1], (s - OCV[i - 1][0]) / (OCV[i][0] - OCV[i - 1][0])); return 12.6; };
export function tabell(A, V, a) { let i = 0; while (i < A.length - 2 && a > A[i + 1]) i++; const n = A.length, t = (a - A[i]) / (A[i + 1] - A[i]), h = A[i + 1] - A[i], m0 = i ? (V[i + 1] - V[i - 1]) / (A[i + 1] - A[i - 1]) : (V[1] - V[0]) / (A[1] - A[0]), m1 = i < n - 2 ? (V[i + 2] - V[i]) / (A[i + 2] - A[i]) : (V[n - 1] - V[n - 2]) / (A[n - 1] - A[n - 2]); if (t <= 0) return V[i] + m0 * (a - A[i]); if (t >= 1) return V[i + 1] + m1 * (a - A[i + 1]); const t2 = t * t, t3 = t2 * t; return (2 * t3 - 3 * t2 + 1) * V[i] + (t3 - 2 * t2 + t) * h * m0 + (-2 * t3 + 3 * t2) * V[i + 1] + (t3 - t2) * h * m1; }

export class Vind {   // middelvind med høydeprofil, Dryden-turbulens, og le bak hus og trær
  constructor(fart = 2.5, fra = 225, kast = 1, hinder = null, h = null) { Object.assign(this, { fart, fra, kast, hinder, h, u: 0, v: 0, w: 0, w2: 0, pg: 0, s: 12345, kul: 0 }); }
  n() { let a = 0; for (let i = 0; i < 6; i++) { this.s = (this.s * 16807) % 2147483647; a += this.s / 2147483647; } return (a - 3) * 1.414; }
  steg(dt, p, agl, V) {
    const hh = Math.max(agl, .3), prof = klem(Math.log(hh / .05) / Math.log(10 / .05), .25, 1.7); let le = 0; const a = this.fra * Math.PI / 180, dx = Math.sin(a), dz = -Math.cos(a);   // retning mot der vinden kommer fra
    if (this.hinder && this.fart > .1) for (const d of [6, 14, 26, 42]) { const o = this.hinder(p[0] + dx * d, p[2] + dz * d); if (o > agl) le = Math.max(le, (1 - d / 60) * klem((o - agl) / 5, 0, 1)); }
    this.kul += (le - this.kul) * klem(dt * 1.5, 0, 1); const Vm = this.fart * prof * (1 - .55 * this.kul), hf = Math.max(hh * 3.28, 10), sw = .1 * this.fart * this.kast * (1 + 1.3 * this.kul), su = sw / Math.pow(.177 + .000823 * hf, .4), Lu = hf / Math.pow(.177 + .000823 * hf, 1.2) / 3.28, Lw = Math.max(hh, 3), U = Math.max(V, 2);
    const f1 = (x, L, s) => { const k = U * dt / L; return x * (1 - k) + s * Math.sqrt(2 * k) * this.n(); }; this.u = f1(this.u, Lu, su); this.v = f1(this.v, Lu, su); this.w2 = f1(this.w2, Lw, sw); this.w += (this.w2 - this.w) * klem(U * dt / Lw * 3, 0, 1); this.pg = f1(this.pg, 1.2, sw * .55);
    const sp = Vm + this.u; return [-dx * sp - dz * this.v, this.w * klem(hh / 3, .15, 1), -dz * sp + dx * this.v];
  }
}

export class Fly {
  constructor(aero, kropp, miljo, valg = {}) { this.a = aero.vf ? aero : medYtelse(aero); this.vf = this.a.vf; this.k = kropp; this.m = miljo; this.gyro = 1; this.valg = valg; this.nullstill(); }
  nullstill() { Object.assign(this, { nm: this.k.utslag.nese0 ?? 2.5, p: [0, 50, 0], v: [0, 0, 0], q: [0, 0, 0, 1], o: [0, 0, 0], n: 0, soc: 1, volt: 12.6, amp: 0, ror: { fh: 0, fv: 0, hh: 0, hv: 0 }, traller: false, vrak: false, skade: [], tid: 0, hendelser: [], alfa: 0, beta: 0, tas: 0, gf: 1, klaff: 0, trim: this.trim ?? 0, iro: 0, hjulUt: 1, hjulNed: true, kontakt: 0, lufttid: 0, V0: [0, 0, 0], bakkeTid: 0, mWh: 0, mx: 0, ml: 0 }); if (this.vf.jet) { this.n = this.vf.nI; this.volt = 12; } this.finnTrim(); }
  miks(g, M = this.a.miks) { if (!M || this.utenMiks) return 0; const x = klem(g, 0, 1) * (M.length - 1), i = Math.min(M.length - 2, Math.floor(x)); return bland(M[i], M[i + 1], x - i); }   // haletrim etter gass, som en miks i senderen
  fartsgass() { const L = this.a.farter; if (!L) return null; const V = this.tas; if (V <= L[0]) return 0; for (let i = 1; i < L.length; i++) if (V < L[i]) return (i - 1 + (V - L[i - 1]) / (L[i] - L[i - 1])) / (L.length - 1); return 1; }   // jetflyene har fartsmåler: trimmen følger farten, ikke gassen, for de bruker lang tid på å komme opp i fart
  finnTrim(CLt = this.valg.CLt || .22) {   // haleutslag som gir balanse ved rolig marsj
    const a = this.a, T = a.tab; let al = 4; for (let i = 0; i < 40; i++) { const hs = this.trimgr || 0; const o = this.k.delta ? a.flap : a.hale, sg = this.k.delta ? -1 : 1, cz = -tabell(T.a, T.CZ, al) - 2 * sg * o.CZ[0] * hs; al += (CLt - cz) / .05 * .5; this.trimgr = -(tabell(T.a, T.Cm, al)) / (2 * sg * o.Cm[0]); } this.alTrim = al; return this.trimgr; }
  plasser(p, kurs, V = 0, stig = 0, traller = false) { this.nullstill(); this.p = p.slice(); const h = -kurs / R2D, s = stig / R2D, qy = [0, Math.sin(h / 2), 0, Math.cos(h / 2)], qx = [Math.sin(s / 2), 0, 0, Math.cos(s / 2)]; this.q = [qy[3] * qx[0], qy[1] * qx[3], -qy[1] * qx[0], qy[3] * qx[3]]; this.v = rot(this.q, [0, 0, -V]); this.traller = traller; this.agl = p[1] - this.m.h(p[0], p[2]); }
  get vinkler() { const f = rot(this.q, [0, 0, -1]), u = rot(this.q, [0, 1, 0]), r = rot(this.q, [1, 0, 0]); return { stig: Math.asin(klem(f[1], -1, 1)) * R2D, krenk: Math.atan2(-r[1], u[1]) * R2D, kurs: (Math.atan2(f[0], -f[2]) * R2D + 360) % 360 }; }
  styr(dt, s) {   // spaker -> ror. Gyroen demper rotasjon, nybegynnermodus retter opp flyet
    const a = this.a, p = -this.o[2] * R2D, q = this.o[0] * R2D, r = -this.o[1] * R2D, V = Math.max(this.tas, 5), kv = klem(121 / (V * V), .62, 1.6), W = this.vinkler, ex = x => x * (.62 + .38 * x * x); let roll = 0, stig = 0, gir = 0; const fk = this.k.vref ? klem((this.k.vref / V) ** 2, .06, 1.5) : 1, fs = Math.pow(Math.min(fk, 1), .8);   // jetflyene: mindre utslag og svakere gyro når farten øker, ellers ville rorene rive av vingene
    const F = this.k.utslag, gj = this.fartsgass(), gm = gj == null ? this.traller ? .6 : s.gass : gj + (s.gass - gj) * klem((this.tas - 28) / 12, 0, .5), N = this.a.neser; this.nm += ((N && !this.utenMiks ? Math.min(F.nese0 ?? 2.5, this.miks(gm, N)) : F.nese0 ?? 2.5) - this.nm) * klem(dt / .8, 0, 1); gir = ex(s.gir || 0) * F.gir;
    if (this.gyro == 2) { const kt = ex(s.roll) * (this.k.krenk || 50), st = ex(s.stig) * (F.nese || 20) * (s.stig > 0 ? klem(.5 + s.gass * .85, .5, 1) : 1), kr = klem(W.krenk, -80, 80); let e = kt - W.krenk; if (e > 180) e -= 360; if (e < -180) e += 360; roll = klem(e * .30, -14, 14) - p * .055; const cb = Math.max(Math.cos(kr / R2D), .5); stig = klem((st + this.nm - W.stig) * .42, -13, 13) - (q - Math.min(9.81 / V * R2D * Math.sin(Math.abs(kr) / R2D) * Math.tan(Math.abs(kr) / R2D), 60)) * .055 + (1 / cb - 1) * 5; if (Math.abs(W.krenk) > 100) stig *= .15; gir = gir * fs - r * .02 * fk; roll *= fk; stig *= fk; }
    else { const kg = this.k.vref ? fk : kv; roll = ex(s.roll) * F.roll * fs; stig = ex(s.stig) * F.stig * fs; gir *= fs; if (this.gyro == 1) { roll -= p * .032 * kg; stig -= (q) * .045 * kg; gir -= (r) * .03 * kg; } }
    if (this.k.vref && this.kontakt && s.stig > 0) stig = Math.max(stig, s.stig * F.bakke);   // på bakken: fullt høyderor for å løfte nesen
    this.klaff += klem((this.k.delta ? 0 : s.klaff || 0) * 12 - this.klaff, -14 * dt, 14 * dt); this.mx += (this.miks(gm) - this.mx) * klem(dt / 1.2, 0, 1); const h0 = this.trimgr + this.mx + (s.trim || 0) + stig + this.klaff * (this.klaffMix ?? .35); const mal = { fh: klem(this.klaff - roll, -28, 28), fv: klem(this.klaff + roll, -28, 28), hh: h0, hv: h0 };
    if (this.k.delta) { mal.fh = klem(-h0 - roll, -24, 24); mal.fv = klem(-h0 + roll, -24, 24); mal.hh = gir; mal.hv = -gir; }   // elevoner styrer både stig og rull, finnene styrer sideveis
    if (this.k.vhale) { mal.hh = h0 - gir * .6; mal.hv = h0 + gir * .6; } const hl = this.k.halemaks || [-26, 30]; mal.hh = klem(mal.hh, hl[0], hl[1]); mal.hv = klem(mal.hv, hl[0], hl[1]);
    const st = this.volt > 5 ? 520 * dt : 0; for (const k in mal) this.ror[k] += klem((mal[k] - this.ror[k]) * klem(dt / .018, 0, 1), -st, st);
  }
  luft(va, agl, pg) {   // va: fart gjennom lufta i flyakser. Gir kraft og moment i flyakser
    const a = this.a, T = a.tab, u = -va[2], vy = va[0], w = -va[1], V = Math.hypot(u, vy, w); this.tas = V; if (V < .05) return [[0, 0, 0], [0, 0, 0]];
    const al = Math.atan2(w, u) * R2D, be = Math.asin(klem(vy / V, -1, 1)), q = .5 * RHO * V * V, aa = Math.abs(al), n = T.a.length, lo = T.a[0] - 3, hi = T.a[n - 1]; this.alfa = al; this.beta = be * R2D;
    const at = klem(al, lo, hi + 2); let CX = tabell(T.a, T.CX, at), CZ = tabell(T.a, T.CZ, at), Cm = tabell(T.a, T.Cm, at); const pl = al > hi - 1 ? glatt(hi - 1, hi + 18, al) : al < lo + 2 ? glatt(-lo - 2, -lo + 14, -al) : 0;
    const sa = Math.sin(al / R2D), CN = 1.55 * sa * (1 + .25 * Math.abs(sa)), xcp = this.k.xcp * Math.abs(sa) + .0 , bak = aa > 90 ? -1 : 1; if (pl) { CX = bland(CX, -.05 * Math.cos(al / R2D), pl); CZ = bland(CZ, -CN, pl); Cm = bland(Cm, -CN * xcp, pl); }
    CX -= .005 * (1 - pl) + (this.k.vref ? .010 * this.hjulUt : 0); const cb = Math.cos(be); CX *= cb;   // påslag for lag, sprekker og hengsler
     CZ *= cb * cb; Cm *= cb * cb; const te = klem((at - 4) / 16, 0, 1.3), I = (o, k) => bland(o[k][0], o[k][1], te), ek = 1 - .75 * glatt(24, 48, aa), R = this.ror; let CY = 0, Cl = 0, Cn = 0;
    for (const [o, h, v] of [[a.flap, R.fh, R.fv], [a.hale, R.hh, R.hv]]) { const ms = x => ek * (Math.abs(x) > 18 ? Math.sign(x) * (18 + (Math.abs(x) - 18) * .5) : x), s = ms(h), t = ms(v); CX -= Math.abs(I(o, 'CX')) * (Math.abs(s) * Math.min(1, Math.abs(s) / 12) + Math.abs(t) * Math.min(1, Math.abs(t) / 12)); CZ += I(o, 'CZ') * (s + t); Cm += I(o, 'Cm') * (s + t); Cl += I(o, 'Cl') * (s - t); Cn += I(o, 'Cn') * (s - t); CY += I(o, 'CY') * (s - t); }
    const tb = klem((at - 6) / 14, 0, 1.2), J = k => bland(a.beta[k][0], a.beta[k][1], tb), sb = Math.sin(be), lb = 1 - .6 * glatt(26, 50, aa); CY += J('CY') * sb; Cl += J('Cl') * sb * lb; Cn += J('Cn') * sb * (1 - .85 * glatt(26, 55, aa));
    const p = -this.o[2] + pg, qr = this.o[0], r = -this.o[1], kb = a.b / 2 / Math.max(V, 3), kc = a.c / 2 / Math.max(V, 3), D = a.demp, dl = (1 - .5 * glatt(22, 45, aa)); Cl += (D.p.Cl * p + D.r.Cl * r) * kb * dl; Cn += (D.p.Cn * p * dl + D.r.Cn * r) * kb; CY += (D.p.CY * p + D.r.CY * r) * kb; Cm += D.q.Cm * qr * kc; CZ -= D.q.CL * qr * kc * dl;
    if (aa > 26 && aa < 90) { this.iro += (Math.sin(this.tid * 13.1) * Math.sin(this.tid * 5.7) - this.iro) * .02; Cl += .035 * this.iro * glatt(26, 36, aa) * cb; }   // urolig rulling når virvlene brister
    const hb = Math.max(agl, .04) / a.b, g_ = (16 * hb) ** 2 / (1 + (16 * hb) ** 2); if (hb < 1.2) { const CL = -CZ * Math.cos(al / R2D), ci = Math.max(CL * CL, 0) / (Math.PI * 1.68 * .75) * (1 - g_); CX += ci * Math.cos(al / R2D); CZ *= 1 + .12 * Math.exp(-hb * 5); }
    const F = q * a.S, fx = CX * F, fy = CY * F, fz = CZ * F; this.cl = -CZ; this.L = -fz; return [[fy, -fz, -fx], [Cm * F * a.c, -Cn * F * a.b, -Cl * F * a.b]];
  }
  steg(dt, s) {
    const a = this.a, K = this.k, M = this.m, gass = this.vrak || this.volt < 9.3 ? 0 : klem(s.gass, 0, 1); this.tid += dt; const h0 = M.h(this.p[0], this.p[2]), agl = this.p[1] - h0; this.agl = agl;
    const vi = M.vind ? M.vind.steg(dt, this.p, agl, this.tas) : [0, 0, 0]; this.vind = vi; const va = rotInv(this.q, [this.v[0] - vi[0], this.v[1] - vi[1], this.v[2] - vi[2]]); this.styr(dt, s);
    // batteri, regulator og vifte
    const B = this.vf, uf = Math.max(-va[2], 0); let Fj, ram;
    if (B.jet) {   // turbin: skyvet er lineært med gassen, men turtallet kommer langsomt etter, tregest fra tomgang. Tom tank gir motorstans
      const TI = B.nI ** B.e, tom = this.soc <= 0 || this.vrak, mal = tom ? 0 : Math.pow(TI + (1 - TI) * gass, 1 / B.e); this.n += klem(mal - this.n, -.26 * dt, (.05 + .2 * this.n) * dt); const t = this.n ** B.e; this.ml = tom ? 0 : B.ant * bland(B.ff[0], B.ff[1], klem((t - TI) / (1 - TI), 0, 1)); if (!this.evig) this.soc = Math.max(0, this.soc - this.ml * dt / 60 / B.tank); this.watt = 0; this.amp = 0;
      Fj = B.ant * B.T0 * t; ram = B.ant * (B.md + .35 * B.mb) * Math.min(1, this.n * 1.05); this.skyv = Fj - ram * uf;
    } else {
    const vk = this.volt / B.V, nm = Math.pow(gass * B.tak, .75) * Math.pow(vk, .8); this.n += (nm - this.n) * klem(dt / (nm > this.n ? B.tau : B.tau * 2.2), 0, 1); const P = B.P * this.n ** 3 + 1.2 + (gass > 0 ? .8 : 0), v0 = ocv(this.soc); this.amp = P / Math.max(this.volt, 6); this.volt += (v0 - this.amp * B.ri - this.volt) * klem(dt * 20, 0, 1); if (!this.evig) this.soc = Math.max(0, this.soc - this.amp * dt / 3.6 / B.mAh); this.watt = P;
    const Ve = strale(B, this.n, uf), mp = RHO * B.A * Ve, sug = Math.min(1, this.n * 6); Fj = mp * Ve * sug; ram = mp * sug; this.skyv = Fj - ram * uf;
    }
    let [F, Mo] = this.luft(va, agl, M.vind ? M.vind.pg : 0); F[2] -= Fj; F[0] -= ram * va[0]; F[1] -= ram * va[1]; F[2] -= ram * va[2]; const [ix, iy] = K.inntak; Mo[0] += -ram * va[1] * 0 + (ix[1] * -ram * va[2] - ix[2] * -ram * va[1]); Mo[1] += ix[2] * -ram * va[0]; Mo[0] += -K.dyse[1] * Fj * -1 * -1;
    if (!B.jet) Mo[2] += B.H * this.n * this.n; const Hr = B.H * this.n; Mo[0] += -Hr * this.o[1] * -1; Mo[1] += -Hr * this.o[0];   // rest av motormoment og gyrovirkning fra rotoren
    const am = B.jet ? a.m - a.mdriv * (1 - this.soc) : a.m; this.masse = am; let Fw = rot(this.q, F), tung = am; Fw[1] -= am * G;
    // kontakt med bakken
    if (K.understell) this.hjulUt = klem(this.hjulUt + (this.hjulNed ? 1 : -1) * dt / 1.4, 0, 1); let N = 0; const pk = this.traller || (K.understell && this.hjulUt > .9) ? K.hjul.concat(K.punkt) : K.punkt; this.kontakt = 0;
    for (const c of pk) {
      const rw = rot(this.q, c.p), x = this.p[0] + rw[0], z = this.p[2] + rw[2], g = M.h(x, z), d = g - (this.p[1] + rw[1]); if (d <= 0) { c.i = 0; continue; }
      const ow = rot(this.q, this.o), vp = kryss(ow, rw); vp[0] += this.v[0]; vp[1] += this.v[1]; vp[2] += this.v[2]; const e = .5, nx = M.h(x - e, z) - M.h(x + e, z), nz = M.h(x, z - e) - M.h(x, z + e), nl = Math.hypot(nx, 1, nz), n = [nx / nl, 1 / nl, nz / nl], vn = vp[0] * n[0] + vp[1] * n[1] + vp[2] * n[2];
      if (!c.i) { c.i = 1; this.treff(c, -vn, Math.hypot(vp[0], vp[1], vp[2])); } const f = Math.max(0, K.stiv * Math.min(d, .05) - K.demp * vn * Math.min(1, d / .004)); N += f; this.kontakt++; const t = [vp[0] - n[0] * vn, vp[1] - n[1] * vn, vp[2] - n[2] * vn]; let ft;
      if (c.hjul) { const sv = c.styr ? klem((s.gir || 0) + (s.roll || 0) * .8, -1, 1) * .38 / (1 + this.tas * .22) : 0, fr = rot(this.q, [Math.sin(sv), 0, -Math.cos(sv)]), l = t[0] * fr[0] + t[1] * fr[1] + t[2] * fr[2], si = [t[0] - fr[0] * l, t[1] - fr[1] * l, t[2] - fr[2] * l], sl = Math.hypot(...si), k1 = -(M.rull(x, z) + (K.vref && !c.styr && !gass && s.stig > .3 ? .28 : 0)) * f * Math.tanh(l * 4), k2 = sl > 1e-4 ? -Math.min(.75 * f, sl * 14 * (K.fr || 1)) / sl : 0; ft = [fr[0] * k1 + si[0] * k2, fr[1] * k1 + si[1] * k2, fr[2] * k1 + si[2] * k2]; }
      else { const tl = Math.hypot(...t), mu = (c.mu || .45) * M.frik(x, z), k = tl > 1e-4 ? -Math.min(mu * f, tl * 9 * (K.fr || 1)) / tl : 0; ft = [t[0] * k, t[1] * k, t[2] * k]; }
      const fw = [n[0] * f + ft[0], n[1] * f + ft[1], n[2] * f + ft[2]]; Fw[0] += fw[0]; Fw[1] += fw[1]; Fw[2] += fw[2]; const mb = rotInv(this.q, kryss(rw, fw)); Mo[0] += mb[0]; Mo[1] += mb[1]; Mo[2] += mb[2];
    }
    if (this.traller) { tung += .045 * .8; this.uN = this.kontakt ? 0 : (this.uN || 0) + dt; if (this.uN > .04 && this.tid > .4 || (N < .05 * am * G && this.v[1] > .05 && this.tid > .5)) { this.traller = false; this.hendelser.push({ t: 'lettet', V: this.tas }); } }
    const ax = Fw[0] / tung, ay = Fw[1] / (this.traller ? am : tung), az = Fw[2] / tung; this.v[0] += ax * dt; this.v[1] += ay * dt; this.v[2] += az * dt; for (let i = 0; i < 3; i++) this.p[i] += this.v[i] * dt; this.g = this.g === undefined ? 1 : this.g + ((rotInv(this.q, [ax, ay + G, az])[1]) / G - this.g) * klem(dt * 25, 0, 1);
    // rotasjon med fullt treghetsmoment
    const [Ix, Iy, Iz, Ik] = a.I, o = this.o, H = [Ix * o[0], Iy * o[1] + Ik * o[2], Ik * o[1] + Iz * o[2]], c = kryss(o, H), T = [Mo[0] - c[0], Mo[1] - c[1], Mo[2] - c[2]], D = Iy * Iz - Ik * Ik; o[0] += T[0] / Ix * dt; o[1] += (T[1] * Iz - T[2] * Ik) / D * dt; o[2] += (T[2] * Iy - T[1] * Ik) / D * dt; for (let i = 0; i < 3; i++) o[i] = klem(o[i], -40, 40);
    const q = this.q, hx = o[0] * dt / 2, hy = o[1] * dt / 2, hz = o[2] * dt / 2, [x, y, z, w] = q; q[0] = x + w * hx + y * hz - z * hy; q[1] = y + w * hy + z * hx - x * hz; q[2] = z + w * hz + x * hy - y * hx; q[3] = w - x * hx - y * hy - z * hz; const l = 1 / Math.hypot(...q); for (let i = 0; i < 4; i++) q[i] *= l;
    // hus, trær og gjerder
    if (M.hinder && agl < 65 && !this.vrak) { const o_ = M.hinder(this.p[0], this.p[2]); if (o_ > agl + .1 && o_ > 1.6) { const Vb = Math.hypot(...this.v); this.krasj(M.hus && M.hus(this.p[0], this.p[2]) ? 'hus' : 'tre', Vb); } }
    if (this.kontakt && !this.traller) this.bakkeTid += dt; else if (!this.kontakt) { this.lufttid += dt; this.bakkeTid = 0; }
    if (!isFinite(this.p[0] + this.q[0] + this.o[0])) { this.vrak = true; this.nullstill(); }
  }
  treff(c, vn, V) {   // grensene følger krasjberegningene: nesen tar ca. 10 J, kilen tåler rundt 14 g med dobbel margin
    if (c.hjul && !this.vrak && this.k.understell && vn > 3.2) { this.hendelser.push({ t: 'treff', del: 'hjul', vn, V, grad: vn > 5 ? 2 : 1 }); if (vn > 5) this.krasj('hjul', V, vn); return; } if (c.hjul || this.vrak || vn < .8) return; const gr = { kile: [2.4, 4.2], nese: [2.2, 9], tupp: [2.6, 6.5], hale: [2.4, 6], inntak: [2.0, 5], bak: [2.2, 5.5], finne: [1.5, 4.5] }[c.t] || [2.4, 5]; const e = { t: 'treff', del: c.t, vn, V }; if (vn > gr[1]) { e.grad = 2; this.krasj(c.t, V, vn); } else if (vn > gr[0]) { e.grad = 1; if (!this.skade.includes(c.t)) this.skade.push(c.t); } else e.grad = 0; this.hendelser.push(e);
  }
  krasj(hva, V, vn) { if (this.vrak) return; this.vrak = true; this.hendelser.push({ t: 'krasj', hva, V, vn }); if (hva == 'tre' || hva == 'hus') { for (let i = 0; i < 3; i++) { this.v[i] *= i == 1 ? .2 : -.12; this.o[i] = (Math.sin(this.tid * 91 + i * 2) * 9); } } }
}
// Blackbird: tre hjul som tåler landing, kontaktpunkter under gondoler, nese og vingetupper
function kroppSr(cg) {
  const f = (x, y, z) => [y / 1000, z / 1000 - cg[2], x / 1000 - cg[0]], P = []; for (const [x, y, z, t] of [[2, 0, 0, 'nese'], [235, 0, -19, 'nese'], [560, 148, -27, 'gondol'], [860, 148, -25, 'gondol'], [830, 257, 3, 'tupp'], [998, 0, 0, 'bak'], [800, 0, -21, 'bak'], [850, 126, 108, 'finne'], [900, 126, 108, 'finne'], [196, 0, 31, 'bak'], [560, 0, 25, 'bak']]) for (const s of y ? [1, -1] : [1]) P.push({ p: f(x, s * y, z), t, mu: .42 });
  const zb = -88, hj = [{ p: f(235, 0, zb), hjul: true, styr: true, t: 'hjul' }, { p: f(612, 78, zb), hjul: true, t: 'hjul' }, { p: f(612, -78, zb), hjul: true, t: 'hjul' }];
  return { punkt: P, hjul: hj, understell: true, delta: true, hvile: [cg[2] - zb / 1000 - .004, 0], inntak: [[0, -cg[2], .53 - cg[0]]], dyse: [0, -cg[2], .905 - cg[0]], vhale: false, utslag: { roll: 7, stig: 7.5, gir: 7, nese: 18, nese0: 3 }, xcp: .14, stiv: 2600, demp: 16 };
}
// kontaktpunkter i m fra tyngdepunktet: x styrbord, y opp, z bakover
export function kropp(navn, cg) {
  if (SKALA[navn]) {   // jetutgavene: samme punkter i større målestokk, hjul på begge
    const [fra, sk] = SKALA[navn], c0 = cg.map(x => x / sk), K = kropp(fra, c0), f = (x, y, z) => [y / 1000, z / 1000 - c0[2], x / 1000 - c0[0]]; let zb = -88;
    if (fra == 'yf23') { zb = -82; K.punkt = K.punkt.filter(p => p.t != 'kile').concat([[250, -19], [330, -19], [430, -18]].map(([x, z]) => ({ p: f(x, 0, z), t: 'bak', mu: .42 }))); K.hjul = [{ p: f(160, 0, zb), hjul: true, styr: true, t: 'hjul' }, { p: f(380, 80, zb), hjul: true, t: 'hjul' }, { p: f(380, -80, zb), hjul: true, t: 'hjul' }]; K.understell = true; }
    for (const p of K.punkt.concat(K.hjul)) p.p = p.p.map(x => x * sk); K.inntak = K.inntak.map(p => p.map(x => x * sk)); K.dyse = K.dyse.map(x => x * sk); K.hvile = [(c0[2] - zb / 1000) * sk - .004, 0]; const yf = fra == 'yf23';
    return Object.assign(K, { stiv: yf ? 22000 : 18000, demp: yf ? 150 : 115, fr: yf ? 12 : 8, vref: yf ? 24 : 27, krenk: 62, utslag: yf ? { ...K.utslag, nese: 15, bakke: 10 } : { ...K.utslag, bakke: 10 } });
  }
  if (navn == 'sr71') return kroppSr(cg);
  const K = navn == 'korp' ? { b: [[200, 0, -39, 'kile'], [380, 0, -39, 'kile'], [47, 0, 0, 'nese'], [482, 219, 0, 'tupp'], [545, 219, 0, 'tupp'], [700, 150, 1, 'hale'], [676, 0, -16, 'bak'], [238, 51, -20, 'inntak'], [610, 97, 88, 'finne'], [172, 0, 31, 'bak'], [460, 0, 28, 'bak']], hj: [235, 450, 80], inn: [250, -10.5], dyse: 1.5, vhale: false, utslag: { roll: 8, stig: 11, gir: 14, nese: 17, nese0: 2.5 }, xcp: .16 }
    : { b: [[245, 0, -37, 'kile'], [420, 0, -37, 'kile'], [2, 0, 0, 'nese'], [427, 219, 0, 'tupp'], [463, 219, 1, 'tupp'], [704, 28, -4, 'bak'], [297, 52, -20, 'inntak'], [636, 152, 107, 'finne'], [660, 152, 107, 'finne'], [128, 0, 29, 'bak'], [470, 0, 24, 'bak']], hj: [250, 455, 80], inn: [307, -11], dyse: 3.1, vhale: true, halemaks: [-20, 20], utslag: { roll: 7.5, stig: 6.5, gir: 9, nese: 11, nese0: 4.2 }, xcp: .15 };
  const f = (x, y, z) => [y / 1000, z / 1000 - cg[2], x / 1000 - cg[0]], P = []; for (const [x, y, z, t] of K.b) for (const s of y ? [1, -1] : [1]) P.push({ p: f(x, s * y, z), t, mu: t == 'kile' ? .38 : .5 });
  const hjul = []; for (const x of [K.hj[0], K.hj[1]]) for (const s of [1, -1]) hjul.push({ p: f(x, s * K.hj[2], x == K.hj[0] ? -83 : -60), hjul: true, t: 'hjul' }); return { punkt: P, hjul, inntak: [f(K.inn[0], 0, K.inn[1])], dyse: f(660, 0, K.dyse), vhale: K.vhale, halemaks: K.halemaks, utslag: K.utslag, xcp: K.xcp, stiv: 900, demp: 4.5 };
}
