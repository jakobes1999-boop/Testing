"""Ideell strømningsmodell: innvendig vifte med dyse kontra åpen propell. Overslag, ikke målinger.
Vifte: P*eta = 1/2 m (Ve^2 - V0^2) + 1/2 m K Vf^2 ; T = m (Ve - V0) ; m = rho Ae Ve"""
import numpy as np
from scipy.optimize import brentq
RHO = 1.225; G = 9.81
def areal(D, nav): return np.pi / 4 * (D**2 - nav**2) * 1e-6
def vifte(P, V0, forhold, A, eta=.55, K=.3):
    Ae = forhold * A
    f = lambda Ve: .5 * RHO * Ae * Ve * (Ve**2 - V0**2 + K * (Ve * forhold)**2) - P * eta
    Ve = brentq(f, 1, 300); return RHO * Ae * Ve * (Ve - V0) / G * 1000
def propell(P, V0, D, eta=.45):
    A = np.pi / 4 * D**2 * 1e-6
    f = lambda T: T * (V0 / 2 + np.sqrt(V0**2 / 4 + T / (2 * RHO * A))) - P * eta
    return brentq(f, 1e-4, 200) / G * 1000
if __name__ == "__main__":
    A = areal(30, 13)
    for K in (.15, .3, .5):
        print("K", K, {r: [round(vifte(110, v, r, A, K=K)) for v in (0, 7, 13, 19)] for r in (.75, .85, .9, 1.0, 1.1)})
    print("propell 76 mm / 102 mm, 110 W:", [[round(propell(110, v, D)) for v in (0, 7, 13, 19)] for D in (76, 102)])
    T = vifte(110, 0, .85, A)
    print("effekt for %.0f g statisk med 76 mm propell: %.0f W" % (T, brentq(lambda P: propell(P, 0, 76) - T, 1, 200)))
    B = areal(64, 28)
    print("64 mm, 750 W", {r: [round(vifte(750, v, r, B)) for v in (0, 10, 20, 30)] for r in (.85, 1.0)})
