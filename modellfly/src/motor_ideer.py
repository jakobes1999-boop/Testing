"""Kreative motorideer gjennom samme modell: batteri -> motor -> vifte -> dyse -> flyets motstand (CFD). Alt er beregnet, ingenting er målt.
Viften regnes på midlere radius med faste bladvinkler, så både full gass, toppfart og rolig flyging kommer fra samme vifte.
python motor_ideer.py -> resultater/motor_ideer.json"""
import json, os, copy, numpy as np; from scipy.optimize import brentq, minimize_scalar; import vifte_optimal as vo
RHO, G = 1.225, 9.81; HER = os.path.dirname(os.path.abspath(__file__)); WH = .35 * 11.1 * .8     # brukbar energi i batteriet
S = .11508; _p = np.polyfit([-.2026, .2429, .628], [.0427, .0461, .1309], 2); CD = lambda CL: np.polyval(_p, CL)   # KORP mini fra CFD
class Motor:   # LAVA 1104 5500 KV. R er vikling, regulator og batteri samlet. Tomgangsstrømmen er valgt så 57 W gir 72 %
    def __init__(s, KV=5500., R=.23, I0=.98, m=5.3, U=11.1, Imax=7.7): s.KV, s.R, s.I0, s.m, s.U, s.Imax = KV, R, I0, m, U, Imax; s.Kt = 60 / (2 * np.pi * KV)
    def inn(s, rpm, Pa): I = Pa / (rpm * 2 * np.pi / 60) / s.Kt + s.I0 * (rpm / 54500.) ** .6; Um = rpm / s.KV + I * s.R; return Um * I + 1.2, I, Um     # +1,2 W til gyro, mottaker og servoer
class Vifte:
    def __init__(s, rt=17.35, ri=None, rn=7.2, B=7, c=8., kl=.35, forh=.9, K=.3, rpm=54500., Pa=41., Vd=0., stator=True, mot=None, ejektor=None, ekstra_eta=0.):
        s.__dict__.update(locals()); s.ri = ri or rt + kl; s.A = np.pi * (s.ri**2 - rn**2) * 1e-6; s.Ae = forh * s.A; s.rm = np.sqrt((rt**2 + rn**2) / 2) / 1e3
        o = vo.regn(rt=rt, rn=rn, B=B, c=c, kl=kl, stator=stator, rpm=rpm, P=Pa / .72, V0=Vd, K=K, forh=forh); s.eta_d = min(o["eta"] + ekstra_eta, .9); s.last = o["D"]
        U = rpm * 2 * np.pi / 60 * s.rm; g = lambda Vx: RHO * s.A * Vx * s._krav(Vx, Vd) - Pa * s.eta_d; Vx = brentq(g, max(Vd * forh * .5, 1), 200); Vt = Pa / (RHO * s.A * Vx) / U
        s.t1, s.t2 = U / Vx, (U - Vt) / Vx; s.z = (1 - s.eta_d) * U * Vt / (.5 * (U**2 + Vx**2))
    def _krav(s, Vx, V0):   # trykkarbeid pr. kg luft som dyse, inntak og fart krever
        d = .15 * max(0, 1 - 1 / s.forh**2) * Vx**2 / 2     # diffusortap når utløpet er større enn viften
        if s.ejektor: V1 = Vx / s.forh; return .5 * (V1**2 - V0**2) + s.ejektor(V1, V0, s.Ae)[1] + .5 * s.K * Vx**2 + d
        Ve = Vx / s.forh; return .5 * (Ve**2 - V0**2) + .5 * s.K * Vx**2 + d
    def punkt(s, rpm, V0):  # skyv [N] og akseleffekt [W]
        U = rpm * 2 * np.pi / 60 * s.rm
        def f(Vx): return U * (U - Vx * s.t2) - s.z * .5 * (U**2 + Vx**2) - .35 * (U - Vx * s.t1)**2 - s._krav(Vx, V0)
        xs = np.linspace(U / s.t2 * .999, U / s.t1 * .35, 60); v = [f(x) for x in xs]; k = next((i for i in range(59) if v[i] < 0 <= v[i + 1]), None)
        if k is None: return 0., 1.
        Vx = brentq(f, xs[k], xs[k + 1]); m = RHO * s.A * Vx; Ve = Vx / s.forh; T = s.ejektor(Ve, V0, s.Ae)[0] if s.ejektor else m * (Ve - V0); return T, max(m * U * (U - Vx * s.t2), .1)
    def full(s, V0):
        M = s.mot or Motor(); r = brentq(lambda r: M.inn(r, s.punkt(r, V0)[1])[2] - M.U, 8e3, M.KV * M.U * .999); T, P = s.punkt(r, V0); W, I, _ = M.inn(r, P)
        if I > M.Imax: r = brentq(lambda r: M.inn(r, s.punkt(r, V0)[1])[1] - M.Imax, 8e3, r); T, P = s.punkt(r, V0); W, I, _ = M.inn(r, P)     # databladets grense, 7,7 A
        return dict(T=T, W=W, I=I, rpm=r)
    def hold(s, D, V0):
        M = s.mot or Motor(); f = lambda r: s.punkt(r, V0)[0] - D
        if f(M.KV * M.U * .95) < 0: return None
        r = brentq(f, 9e3, M.KV * M.U * .95); return M.inn(r, s.punkt(r, V0)[1])[0]
def fly(v, m=219.6, dDA=0., n=1, navn="", wh=WH):   # n vifter, dDA ekstra motstandsareal [m2]
    W = m / 1000 * G; D = lambda V: .5 * RHO * V * V * (S * CD(W / (.5 * RHO * V * V * S)) + dDA) / n
    s = v.full(0); P12 = v.hold(D(12), 12); b = min(((v.hold(D(V), V) or 9e9) * n, V) for V in np.arange(7.5, 13.1, .5)); lo, hi = 10., 60.
    for _ in range(30): mi = (lo + hi) / 2; lo, hi = (mi, hi) if v.full(mi)["T"] > D(mi) else (lo, mi)
    f8 = v.full(9)["T"] * n; return dict(navn=navn, skyv=s["T"] * n / G * 1000, W=s["W"] * n, A=s["I"] * n, rpm=s["rpm"], TW=s["T"] * n / W, topp=lo * 3.6, P12=P12 * n, tid12=wh * 60 / (P12 * n), best=wh * 60 / b[0], bestV=b[1], stig=(f8 - n * D(9)) / W * 9, eta=v.eta_d, last=v.last, m=m)
def ejektor(ar, L=4., Kinn=.08, cf=.006, beta=1.03):
    """Kappe rundt dysen som drar med seg luft (Bernoulli). ar = kappeareal / dyseareal. Gir skyv og ekstra (negativt) mottrykk på viften."""
    def e(V1, V0, A1):
        A3 = ar * A1; A2 = A3 - A1; Dh = np.sqrt(4 * A3 / np.pi); fr = 4 * cf * L * Dh / Dh * .5
        def g(V2): pm = .5 * (V0**2 - (1 + Kinn) * V2**2); Vm = (V1 * A1 + V2 * A2) / A3; return pm * A3 + V1**2 * A1 + V2**2 * A2 - (beta + fr) * Vm**2 * A3
        V2 = brentq(g, V0 * .2, V1 * 1.5) if g(V0 * .2) * g(V1 * 1.5) < 0 else V0; pm = .5 * (V0**2 - (1 + Kinn) * V2**2); Vm = (V1 * A1 + V2 * A2) / A3; m = V1 * A1 + V2 * A2
        utv = .5 * V0**2 * .0055 * np.pi * Dh * L * Dh * 1.4     # friksjon utenpå kappen
        return RHO * (m * (beta * Vm - V0) - utv), pm
    return e
def optimal(**k):   # turtall holdes, blad og korde velges på nytt
    return Vifte(**k)
def blaast(T, V, bredde=.62, KV=.45, a=14., d=45.):
    """Jetklaff: strålen legges i en smal spalte langs bakkanten (Spence 1956, endelig sideforhold etter Maskell og Spence). Gir CL ved innfallsvinkel a og strålevinkel d."""
    A = .44**2 / S; q = .5 * RHO * V * V; Cm = T * (1 / (1 + KV)) ** .5 / (q * S * bredde); r = np.radians
    a2 = 2 * np.pi * (1 + .151 * Cm**.5 + .219 * Cm); d2 = (4 * np.pi * Cm * (1 + .151 * Cm**.5 + .139 * Cm)) ** .5; C = Cm * bredde; F = (A + 2 * C / np.pi) / (A + 2 + .604 * C**.5 + .876 * C); F0 = A / (A + 2)
    return F0 * 2 * np.pi * r(a), F * (a2 * r(a) * bredde + 2 * np.pi * r(a) * (1 - bredde) + d2 * r(d) * bredde * .8)
def varme(P, tid=None, T0=22., hA=.13, C=2.7, grense=100.):   # motorens temperatur: 5,3 g, kjøles av viftestrømmen. Returnerer sluttemperatur og tid til grensen
    q = P * .28; Te = T0 + q / hA; return Te, (np.inf if Te < grense else -C / hA * np.log((Te - grense) / (Te - T0)))
def alle():
    Br = Vifte(); R = [fly(Br, navn="I dag")]; ad = lambda tit, v, **k: R.append(fly(v, navn=tit, **k))
    dA = lambda Dy: .12 * np.pi / 4 * ((Dy + 1.6 + 4)**2 - 41**2) * 1e-6        # tykkere kropp rundt større vifte
    for f in (.7, .8, 1., 1.1, 1.2, 1.35): ad(f"Dyseareal {f*100:.0f} % av viften", Vifte(forh=f))
    ad("Klaring 0,2 mm", Vifte(kl=.2)); ad("Slipering, klaring 0,1 mm", Vifte(kl=.1))
    for k in (.2, .1): ad(f"Tap i inntak og kanal K={k}", Vifte(K=k))
    ad("9 blader", Vifte(B=9)); ad("17 blader, korde 5", Vifte(B=17, c=5.))
    ad("Motrotor i stedet for ledeskovler, samme effekt", Vifte(stator=True, ekstra_eta=.025), m=219.6 + 5.3 + 3)
    for Dy, rn, mm in ((40, 7.2, 3), (45, 7.2, 7), (50, 7.2, 12)): ad(f"{Dy} mm vifte, samme motor", Vifte(rt=Dy / 2 - .15 - .35, rn=rn, c=8. * Dy / 35, rpm=54500. * 35 / Dy, mot=Motor(KV=5500 * 35 / Dy, R=.07 + .16 * (Dy / 35)**2, I0=.98 * 35 / Dy)), m=219.6 + mm, dDA=dA(Dy))
    for n_ in (.5, .7, 1.): ad(f"To 35 mm vifter, {n_*57*2:.0f} W samlet", Vifte(Pa=41 * n_, rpm=54500. * n_**(1/3), mot=Motor(KV=5500 * n_**(1/3) * (1 if n_ == 1 else 1.0), R=.07 * 2 + .16 * n_**(-2/3), I0=.98 * n_**.5)), m=219.6 + 5.3 + 6 + 9, n=2, dDA=.12 * np.pi / 4 * 41**2 * 1e-6)
    for ar in (1.3, 1.6, 2., 2.5): ad(f"Ejektorkappe {ar} x dysen", Vifte(ejektor=ejektor(ar)), m=219.6 + 6 * ar / 1.6)
    glatt = dict(K=.15, kl=.2); f4 = lambda **k: Vifte(rpm=68000., Pa=41 * (68 / 54.5)**3, mot=Motor(U=14.8), **k); wh4 = .3 * 14.8 * .8
    ad("Glatt kanal og 0,2 mm klaring", Vifte(**glatt)); ad("4S-batteri alene, 300 mAh", f4(), m=219.6 + 6, wh=wh4); ad("Motor 2: glatt kanal, aluminium, 4S 300 mAh", f4(**glatt), m=219.6 + 1.5 + 6, wh=wh4)
    ad("40 mm med glatt kanal", Vifte(rt=19.65, ri=19.85, K=.15, c=9.1, rpm=54500. * 35 / 40, mot=Motor(KV=5500 * 35 / 40, R=.07 + .16 * (40 / 35)**2, I0=.98 * 35 / 40)), m=219.6 + 3, dDA=dA(40))
    return R
if __name__ == "__main__":
    R = alle(); r0 = R[0]
    for r in R: print(f"{r['navn']:50s} skyv {r['skyv']:4.0f} g  {r['W']:4.0f} W {r['A']:4.1f} A  T/W {r['TW']:.2f}  topp {r['topp']:3.0f}  12 m/s {r['P12']:4.1f} W  flytid {r['best']:4.1f} min @{r['bestV']:.1f}  stig {r['stig']:.1f}  eta {r['eta']:.2f} DF {r['last']:.2f}")
    json.dump(R, open(HER + "/../resultater/motor_ideer.json", "w"), indent=1, default=float)
    print("jetklaff:"); 
    for V in (5., 6., 7.): print(V, [round(float(x), 2) for x in blaast(Vifte().full(V)["T"], V)], "trenger CL", round(.2196 * G / (.5 * RHO * V * V * S), 2))
    for V0_, f_ in (("uten flaps", lambda V: blaast(1e-6, V)[0]), ("med flaps", lambda V: blaast(1e-6, V)[0] + .17), ("jetklaff", lambda V: blaast(Vifte().full(V)["T"], V)[1])): print("laveste fart ved 14 grader,", V0_, round(brentq(lambda V: f_(V) - .2196 * G / (.5 * RHO * V * V * S), 3, 9), 2))
    fin = 1 / (1 / .53 + 1.5); print("med aluminiumsskovler: sluttemperatur", {P: round(22 + P * .28 / (.13 + fin)) for P in (57, 114)}); print("varme:", {P: tuple(round(float(x), 1) for x in varme(P)) for P in (25, 40, 57, 80, 100, 120)})
