"""Flytid og balanse mot batteristørrelse. Motstand fra CFD (k8: CD 0,0377 ved CL 0,24), viftemodell fra fremdrift.py."""
import sys, numpy as np, fremdrift as f, slanking as s, geometry_mini as g
from scipy.optimize import brentq
A = f.areal(30, 13); S = .1058
def effekt(W, V, ekstra=1.15):  # W i kg; ekstra = innløp, spalter og hengsler
    q = .5 * 1.225 * V * V; CL = W * 9.81 / q / S; CD = (.030 + .135 * CL**2) * ekstra; D = q * S * CD / 9.81 * 1000
    return brentq(lambda P: .9 * f.vifte(P, V, .9, A, K=.3) - D, 2, 400), D
if __name__ == "__main__":
    for navn, r, ek in (("tralle", s.ny, 1.15), ("understell", s.stell, 1.4), ("tralle+dyse", s.ny + s.tvc, 1.15), ("understell+dyse", s.stell + s.tvc, 1.4)):
        for mah, b in ((350, 31), (500, 47)):
            m = sum(a for a, _ in r) + b + s.kropp[0] * 270 + (s.hale[0] + s.fin[0]) * 200
            e = mah / 1000 * 11.1 * .8 * 60; P = np.mean([effekt(m / 1000, v, ek)[0] for v in (11, 13)])
            print(f"{navn:18s} {mah} mAh {m:5.1f} g  rolig {e/P:.1f} min, blandet {e/(.75*P+.25*110):.1f}, full gass {e/110:.1f}  landing {(2*m/1000*9.81/(1.225*S*1.0084))**.5:.2f} m/s  strøm {110/11.1:.1f} A av {.025*mah:.1f} A")
