"""Rask potensialteori (VLM): løftestigning, nøytralpunkt, retningsstabilitet."""
import numpy as np, aerosandbox as asb, design as d
p = d.planform(); y = np.r_[0, 12, 28, 48, 68, d.Y_CHINE, 135, 190, 245, d.Y_TIP]
af = asb.Airfoil("naca0008")
def plane(x_cg, de=0.0):
    wing = asb.Wing(symmetric=True, xsecs=[asb.WingXSec(xyz_le=[float(d.x_le(v)) / 1e3, v / 1e3, 0], chord=float(d.X_TE - d.x_le(v)) / 1e3, airfoil=af) for v in y])
    f = d.FIN; a = np.radians(f["cant"])
    fin = asb.Wing(symmetric=True, xsecs=[asb.WingXSec(xyz_le=[(f["x_le"] + t * f["h"] * np.tan(np.radians(f["sweep"]))) / 1e3, (f["y"] - t * f["h"] * np.sin(a)) / 1e3, t * f["h"] * np.cos(a) / 1e3], chord=(f["cr"] + t * (f["ct"] - f["cr"])) / 1e3, airfoil=af) for t in (0, .5, 1)])
    return asb.Airplane(xyz_ref=[x_cg, 0, 0], wings=[wing, fin], s_ref=p["S"], c_ref=p["MAC"], b_ref=p["b"])
def run(al, be=0, x=.6):
    return asb.VortexLatticeMethod(plane(x), asb.OperatingPoint(velocity=15, alpha=al, beta=be), spanwise_resolution=3, chordwise_resolution=12).run()
if __name__ == "__main__":
    a, b = run(0), run(4); cla = (b["CL"] - a["CL"]) / np.radians(4); cma = (b["Cm"] - a["Cm"]) / np.radians(4)
    xnp = .6 - cma / cla * p["MAC"]; c = run(6, 4, xnp - .10 * p["MAC"])
    print({k: round(float(v), 4) for k, v in p.items()})
    print("CLa/rad %.3f  NP x=%.0f mm  CG(10%% margin)=%.0f mm" % (cla, xnp * 1e3, (xnp - .10 * p["MAC"]) * 1e3))
    print("Cn_beta/rad %.4f  Cl_beta/rad %.4f (kun potensialteori, uten kropp)" % (c["Cn"] / np.radians(4), c["Cl"] / np.radians(4)))
