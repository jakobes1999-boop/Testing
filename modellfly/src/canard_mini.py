"""Hale kontra canard på KORP mini: nøytralpunkt fra VLM (uten kropp og finner)."""
import numpy as np, aerosandbox as asb, stabilitet_mini as s, design_mini as d
def fly(canard, z, x=.33):
    a = s.fly(x, hale=not canard, finner=False, z=z)
    if canard:  # samme areal og form som halen, foran vingen
        h = d.HALE; t = np.tan(np.radians(h["sweep"]))
        a.wings.append(asb.Wing(symmetric=True, xsecs=[asb.WingXSec(xyz_le=[(130 + (v - 38) * t) / 1e3, v / 1e3, z], chord=c / 1e3, airfoil=s.af) for v, c in ((38, h["cr"]), (150, h["ct"]))]))
    return a
def npx(canard, z, ns, nc):
    r = [asb.VortexLatticeMethod(fly(canard, z), asb.OperatingPoint(velocity=10, alpha=al), spanwise_resolution=ns, chordwise_resolution=nc).run() for al in (1, 5)]
    return 330 - (r[1]["Cm"] - r[0]["Cm"]) / (r[1]["CL"] - r[0]["CL"]) * s.p["MAC"] * 1e3
if __name__ == "__main__":
    for z in (.02, .04):
        for ns, nc in ((1, 8), (2, 10), (3, 10)): print(z, ns, nc, "NP hale %.0f, canard %.0f mm" % (npx(False, z, ns, nc), npx(True, z, ns, nc)), flush=True)
