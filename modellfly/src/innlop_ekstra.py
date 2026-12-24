"""Ekstra luft: (1) hjelpeluker foran viften, (2) ejektor bak viften (jetstrålen drar med uteluft i et blanderør). 1D, ikke målinger."""
import numpy as np, fremdrift as f
from scipy.optimize import fsolve
A = f.areal(30, 13); P, ETA, R = 110., .55, f.RHO
def ejektor(V0, r, K=.30, ut=.9, K2=.2, fr=.12, andel=.6):
    """r = ekstra innløpsareal / dyseareal; fr = friksjon i blanderøret (f L/D); andel = hvor stor del av ideell gevinst et kort rør gir."""
    T0 = f.vifte(P, V0, ut, A, K=K)
    if r == 0: return T0
    A1 = ut * A; A2 = r * A1; A3 = A1 + A2; m = .5 * R
    def F(x):
        V1, V2 = x; V3 = (A1 * V1 + A2 * V2) / A3; ps = m * V0**2 - m * V2 * abs(V2) * (1 + K2)
        return [(A1 * V1 * (ps + m * V1**2 - m * V0**2 + K * m * (V1 * ut)**2) - P * ETA) / 50, (ps * A3 + R * A1 * V1**2 + R * A2 * V2**2 - (R + m * fr) * A3 * V3**2) / .5]
    x, _, ok, _ = fsolve(F, [55, 15 + V0], full_output=True); assert ok == 1; V3 = (A1 * x[0] + A2 * x[1]) / A3
    T = R * A3 * V3 * (V3 - V0) / f.G * 1000; return T0 + (T - T0) * (andel if T > T0 else 1)
def start(Tk, CLmax=1.0, mu=.05, m=.235, mt=.045, S=.1058, CD=.13, CL=.45):
    Vr = 1.15 * np.sqrt(2 * m * f.G / (R * S * CLmax)); v = s = 0.; dt = .005
    while v < Vr: q = .5 * R * v * v; v += (.9 * Tk(v) / 1e3 * f.G - q * S * CD - mu * (max(m * f.G - q * S * CL, 0) + mt * f.G)) / (m + mt) * dt; s += v * dt
    return round(float(s), 1)
if __name__ == "__main__":
    for r in (0, .3, .6, 1.):
        print("ejektor r=%.1f" % r, {v: round(float(ejektor(v, r))) for v in (0, 4, 8, 13, 18)}, "ideelt", round(float(ejektor(0, r, andel=1))), "blanderør mm", round(float(np.sqrt(4 / np.pi * .9 * A * (1 + r)) * 1e3)))
    for navn, KL in (("skarp", .9), ("avrundet", .15)):
        print("luker foran,", navn, {ai: [round(f.vifte(P, v, .9, A, K=.15 + KL / ai**2)) for v in (0, 4, 8)] for ai in (.8, 1., 1.3, 1.6)})
    for n, mu in (("asfalt", .05), ("kort gress", .25)):
        T = lambda r: (lambda v, t=np.array([ejektor(x, r) for x in range(0, 10)]): np.interp(v, range(0, 10), t)); print("start", n, {r: start(T(r), mu=mu) for r in (0, .3, .6)}, "luker", start(lambda v, t=[f.vifte(P, x, .9, A, K=.15 + .15 / 1.6**2) for x in range(10)]: np.interp(v, range(10), t), mu=mu))
    # ny utgave (k9): letter ved ca. 14 grader, CL fra CFD med trimmet hale; 236 g
    for n, mu in (("asfalt", .05), ("kort gress", .25)):
        for lu, KL in (("uten luker", .30), ("med luker", .15 + .15 / 1.6**2)):
            t = [f.vifte(P, x, .9, A, K=KL) for x in range(12)]; print("ny", n, lu, {fl: start(lambda v: np.interp(v, range(12), t), CLmax=cl * 1.15**2, mu=mu, m=.236, CD=cd, CL=c0) for fl, cl, cd, c0 in (("uten flaps", .67, .09, .25), ("flaps 10", .725, .10, .33))})
