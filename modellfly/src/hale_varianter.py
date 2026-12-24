"""VLM: dagens hale + finner mot uten hale og V-hale 45 grader (erstatter både hale og finner)."""
import numpy as np, aerosandbox as asb, stabilitet_mini as s, design_mini as d
h = d.HALE; tan = np.tan(np.radians(h["sweep"])); L = h["y1"] - h["y0"]; XR = 380.
def fly(var, sk=1.0, de=0.0, z=.02, dx=0.):
    a = s.fly(XR / 1e3, hale=var == "dagens", finner=var != "V", z=z)
    if var == "V":
        c, l = np.cos(np.pi / 4), L * sk
        a.wings.append(asb.Wing(symmetric=True, xsecs=[asb.WingXSec(xyz_le=[(h["x_le"] - 15 - dx + t * l * tan) / 1e3, (30 + t * l * c) / 1e3, .012 + t * l * c / 1e3], chord=ch * sk / 1e3, twist=de, airfoil=s.af) for t, ch in ((0, h["cr"]), (1, h["ct"]))]))
    elif var == "dagens" and de:
        for x in a.wings[1].xsecs: x.twist = de
    return a
def k(var, al, be=0, ns=2, nc=10, **q): return asb.VortexLatticeMethod(fly(var, **q), asb.OperatingPoint(velocity=8, alpha=al, beta=be), spanwise_resolution=ns, chordwise_resolution=nc).run()
if __name__ == "__main__":
    r = np.radians(4)
    for n, var, q in (("dagens", "dagens", {}), ("uten hale", "uten", {}), ("V 45, samme flater", "V", {}), ("V tett", "V", dict(dx=75.)), ("V oppå", "V", dict(dx=140.))):
        o = []
        for ns, nc in ((1, 8), (2, 10), (3, 10)):
            a, b, c = k(var, 1, ns=ns, nc=nc, **q), k(var, 5, ns=ns, nc=nc, **q), k(var, 5, 4, ns=ns, nc=nc, **q)
            e = k(var, 5, ns=ns, nc=nc, de=-5, **q)["Cm"] - b["Cm"] if var != "uten" else 0
            o.append([XR - (b["Cm"] - a["Cm"]) / (b["CL"] - a["CL"]) * s.p["MAC"] * 1e3, c["Cn"] / r, e / 5])
        o = np.array(o, float); print(f"{n:24s} NP {np.round(o[:,0])}  Cn_beta {np.round(o[:,1],3)}  dCm per grad hale {np.round(o[:,2],4)}", flush=True)
