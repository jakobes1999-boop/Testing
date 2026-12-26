"""Tåler bladene kreftene? Bladet som bjelke med ekte tykkelsesprofil: sentrifugalkraft, luftkrefter, egenfrekvens med sentrifugalstivning, og hvor mye press tuppen tåler.
Farlig turtall: der bladets egenfrekvens treffer 2 pulser pr. omdreining (de to inntakene gir to vindkast i hver runde). python bladstyrke.py"""
import numpy as np; RHO, E, SF = 1270., 2.0e9, 45e6     # printet PETG langs lagene
def blad(B, c, rt, rn, t0, t1, dp, rpm, P, rho=RHO, E=E, sf=SF):
    r = np.linspace(rn, rt, 200) / 1e3; L = r[-1] - r[0]; x = r - r[0]; t = np.interp(r * 1e3, [rn, rt], [t0, t1]) / 1e3; c_ = c / 1e3; s = np.linspace(0, 1, 400); sh = np.sqrt(np.clip(1 - (2 * s**.72 - 1)**2, 0, 1)); kA, kI = np.trapezoid(sh, s), np.trapezoid(sh**3, s)
    A = kA * c_ * t; I = kI * c_ * t**3 / 12; w = rpm * 2 * np.pi / 60; S = np.array([np.trapezoid((rho * A * r)[i:], r[i:]) for i in range(200)]) * w * w     # strekk i snittet
    area = np.pi * (rt**2 - rn**2) * 1e-6; Fa = dp * area / B; Ft = P / w / ((rt + rn) / 2e3) / B; rm = (rt + rn) / 2e3 + .4e-3; M = np.hypot(Fa, Ft) * (rm - r[0]); Z = I[0] / (t[0] / 2)
    ph = [x**(k + 2) for k in range(5)]; d1 = [(k + 2) * x**(k + 1) for k in range(5)]; d2 = [(k + 2) * (k + 1) * x**k for k in range(5)]; g = lambda a, b, q: np.trapezoid(a * b * q, x)
    K = np.array([[g(a, b, E * I) for b in d2] for a in d2]); G = np.array([[g(a, b, S / w / w) for b in d1] for a in d1]); M_ = np.array([[g(a, b, rho * A) for b in ph] for a in ph])
    sk = np.diag([1 / L**(k + 2) for k in range(5)]); ei = lambda n: np.sqrt(np.sort(np.linalg.eigvals(np.linalg.solve(sk @ M_ @ sk, sk @ (K + G * (2 * np.pi * n)**2) @ sk)).real)[0]) / 2 / np.pi
    n = np.linspace(100, 1600, 600); f = np.array([ei(a) for a in n]); k = np.where(np.diff(np.sign(f - 2 * n)))[0]; return dict(strekk=S[0] / A[0] / 1e6, boy=M / Z / 1e6, f0=ei(1e-3), farlig=n[k[0]] * 60 if len(k) else None, tupp=sf * Z / L / 9.81 * 1e3, grense=sf / 1e6 / (S[0] / A[0] / 1e6 + M / Z / 1e6))
if __name__ == "__main__":
    V = [("35 mm, 7 blader (i dag)", 7, 8., 17.35, 7.2, 1.2, .95), ("35 mm, 9 blader, tykk rot", 9, 7., 17.5, 7.2, 1.5, .7), ("40 mm, 7 blader", 7, 7., 19.8, 7.2, 1.2, .95), ("40 mm, 7 blader, tykk rot", 7, 8., 19.8, 7.2, 1.8, .7), ("40 mm, 9 blader, tykk rot", 9, 7., 19.8, 7.2, 1.8, .7), ("40 mm, 11 blader, tykk rot", 11, 6.5, 19.8, 7.2, 1.6, .6), ("40 mm, 17 blader (tegnet)", 17, 4.5, 19.8, 7.2, .65, .52), ("40 mm, 17 blader, tykk rot", 17, 5., 19.8, 7.2, 1.1, .5)]
    for n, B, c, rt, rn, t0, t1 in V:
        for rpm, P, dp in ((54500, 41, 1000.), (68700, 82, 1600.)): a = blad(B, c, rt, rn, t0, t1, dp, rpm, P); print(f"{n:30s} {rpm} o/min  strekk {a['strekk']:4.1f} + bøy {a['boy']:4.1f} MPa  sikkerhet {a['grense']:.1f}  f0 {a['f0']:.0f} Hz  farlig turtall {a['farlig'] and round(a['farlig'], -2)}  tupp tåler {a['tupp']:.0f} g")
    a = blad(17, 4.5, 19.8, 7.2, .65, .52, 1000., 54500, 41, rho=2700, E=69e9, sf=200e6); print("17 blader i aluminium", {k: round(v, 1) if v else v for k, v in a.items()})
