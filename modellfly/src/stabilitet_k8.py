"""VLM for kandidat 8: lav haleflate + skrå finner. NP, Cn_beta, Cl_beta og haleeffekt mot finnestørrelse."""
import numpy as np, design_mini as d
d.sett(**d.KAND["k8"][0])
import aerosandbox as asb, stabilitet_mini as s
h = d.HALE; tan = np.tan(np.radians(h["sweep"])); L = h["y1"] - h["y0"]
def fly(sk, v, dx, de=0.):
    a = s.fly(.38, finner=False); c, q, l = np.cos(np.radians(v)), np.sin(np.radians(v)), L * sk
    for x in a.wings[1].xsecs: x.twist = de
    a.wings.append(asb.Wing(symmetric=True, xsecs=[asb.WingXSec(xyz_le=[(h["x_le"] - 15 - dx + t * l * tan) / 1e3, (30 + t * l * c) / 1e3, .012 + t * l * q / 1e3], chord=ch * sk / 1e3, airfoil=s.af) for t, ch in ((0, h["cr"]), (1, h["ct"]))])); return a
def k(al, be, *g, ns=2, nc=10, **q): r = asb.VortexLatticeMethod(fly(*g, **q), asb.OperatingPoint(velocity=8, alpha=al, beta=be), spanwise_resolution=ns, chordwise_resolution=nc).run(); return {i: float(np.ravel(r[i])[0]) for i in ("CL", "Cm", "Cn", "Cl")}
if __name__ == "__main__":
    print({i: round(float(v), 4) for i, v in s.p.items()})
    for sk in (.75, .6):
        for ns in (1, 2):
            a, b, c, e = k(1, 0, sk, 50., 75., ns=ns), k(5, 0, sk, 50., 75., ns=ns), k(5, 4, sk, 50., 75., ns=ns), k(5, 0, sk, 50., 75., ns=ns, de=-5)
            print(f"finne x{sk} ns{ns}: NP {380-(b['Cm']-a['Cm'])/(b['CL']-a['CL'])*s.p['MAC']*1e3:.0f}  Cnb(cg380) {c['Cn']/np.radians(4):.3f}  Clb {c['Cl']/np.radians(4):.3f}  dCm/grad {(e['Cm']-b['Cm'])/5:.4f}  finnevekt {4*(h['cr']+h['ct'])/2*L*sk**2/1e6*270:.1f} g", flush=True)
