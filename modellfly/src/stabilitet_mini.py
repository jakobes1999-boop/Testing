"""VLM: hvor mye gir hale, finner og tyngdepunkt? (potensialteori, uten kropp)"""
import numpy as np, aerosandbox as asb, design_mini as d
p = d.planform(); af = asb.Airfoil("naca0007"); tan = lambda g: np.tan(np.radians(g))
def fly(x, hale=True, finner=True, z=.02):
    W = [asb.Wing(symmetric=True, xsecs=[asb.WingXSec(xyz_le=[float(d.x_le(v)) / 1e3, v / 1e3, 0], chord=float(d.X_TE - d.x_le(v)) / 1e3, airfoil=af) for v in (0, 10, 22, 36, d.Y_CHINE, 88, 126, 164, 200)])]
    h, f = d.HALE, d.FINNE
    if hale: W.append(asb.Wing(symmetric=True, xsecs=[asb.WingXSec(xyz_le=[(h["x_le"] + (v - h["y0"]) * tan(h["sweep"])) / 1e3, v / 1e3, z], chord=c / 1e3, airfoil=af) for v, c in ((h["y0"], h["cr"]), (h["y1"], h["ct"]))]))
    if finner: W.append(asb.Wing(symmetric=True, xsecs=[asb.WingXSec(xyz_le=[(f["x_le"] + t * f["h"] * tan(f["sweep"])) / 1e3, (f["y"] - t * f["h"] * np.sin(np.radians(f["cant"]))) / 1e3, (12 + t * f["h"]) / 1e3], chord=(f["cr"] + t * (f["ct"] - f["cr"])) / 1e3, airfoil=af) for t in (0, 1)]))
    return asb.Airplane(xyz_ref=[x, 0, 0], wings=W, s_ref=p["S"], c_ref=p["MAC"], b_ref=p["b"])
def kjor(al, be, ns=2, nc=10, **k): return asb.VortexLatticeMethod(fly(.38, **k), asb.OperatingPoint(velocity=10, alpha=al, beta=be), spanwise_resolution=ns, chordwise_resolution=nc).run()
def np_x(**k):
    a, b = kjor(1, 0, **k), kjor(5, 0, **k); return 380 - (b["Cm"] - a["Cm"]) / (b["CL"] - a["CL"]) * p["MAC"] * 1e3
if __name__ == "__main__":
    print({k: round(float(v), 4) for k, v in p.items()})
    print("Noytralpunkt uten hale %.0f mm, med hale %.0f mm; 1%% MAC = %.1f mm" % (np_x(hale=False), np_x(), p["MAC"] * 10))
    r = np.radians(4); print("Cn_beta med finner %.3f, uten %.3f" % (kjor(5, 4)["Cn"] / r, kjor(5, 4, finner=False)["Cn"] / r))
    print("Cl_beta uten finner %.3f" % (kjor(5, 4, finner=False)["Cl"] / r))
