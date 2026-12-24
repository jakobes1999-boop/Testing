"""Halerutenett med VLM for hver plassering: NP, Cn_beta og haleeffekt mot størrelse (sk) og V-vinkel. Bruk: python optimaliser.py <bak|tett|opp> <utfil>"""
import sys, json, numpy as np, aerosandbox as asb, stabilitet_mini as s, design_mini as d
h = d.HALE; tan = np.tan(np.radians(h["sweep"])); L = h["y1"] - h["y0"]; XR = 380.
def fly(dx, sk, v, de=0.):
    a = s.fly(XR / 1e3, hale=False, finner=False); c, q, l = np.cos(np.radians(v)), np.sin(np.radians(v)), L * sk
    a.wings.append(asb.Wing(symmetric=True, xsecs=[asb.WingXSec(xyz_le=[(h["x_le"] - 15 - dx + t * l * tan) / 1e3, (30 + t * l * c) / 1e3, .012 + t * l * q / 1e3], chord=ch * sk / 1e3, twist=de, airfoil=s.af) for t, ch in ((0, h["cr"]), (1, h["ct"]))])); return a
def k(al, be, *g, de=0., ns=2, nc=10): return asb.VortexLatticeMethod(fly(*g, de=de), asb.OperatingPoint(velocity=8, alpha=al, beta=be), spanwise_resolution=ns, chordwise_resolution=nc).run()
def punkt(dx, sk, v, **q):
    a, b, c, e = k(1, 0, dx, sk, v, **q), k(5, 0, dx, sk, v, **q), k(5, 4, dx, sk, v, **q), k(5, 0, dx, sk, v, de=-5, **q); A = (h["cr"] + h["ct"]) / 2 * L * sk**2 / 1e6
    f = lambda x: float(np.ravel(x)[0])
    return dict(sk=sk, vinkel=v, NP=f(XR - (b["Cm"] - a["Cm"]) / (b["CL"] - a["CL"]) * s.p["MAC"] * 1e3), Cnb=f(c["Cn"] / np.radians(4)), Clb=f(c["Cl"] / np.radians(4)), Cmd=f((e["Cm"] - b["Cm"]) / 5), CLd=f((e["CL"] - b["CL"]) / 5), CLa=f((b["CL"] - a["CL"]) / 4), g=4 * A * 270)
if __name__ == "__main__":
    dx = d.VHALE[sys.argv[1]]["dx"]; R = []
    for sk in (1., 1.2, 1.4):
        for v in (35., 42., 50.): R.append(punkt(dx, sk, v)); print(sys.argv[1], {a: round(b, 4) for a, b in R[-1].items()}, flush=True); json.dump(R, open(sys.argv[2], "w"))
