"""VLM: hva gir mer løft? Løft ved gitt fart og vinkel (CL*S) mot dagens vinge, uten hale."""
import numpy as np, aerosandbox as asb, design_mini as d
af = asb.Airfoil("naca0007"); cam = asb.Airfoil("naca2407")
def ving(sweep=50., dte=0., ytip=200., profil=af, fl=0., fc=32.):
    T = np.tan(np.radians(sweep)); xk = lambda y: np.interp(y, d.y_kant(np.linspace(0, 270, 3000)), np.linspace(0, 270, 3000)) if y <= 50 else 270 + (y - 50) * T
    Y = [0, 12, 26, 40, 50, 56, 100, 150, ytip - 8, ytip]; X = [float(xk(y)) for y in Y]; C = [555 + dte - x for x in X]
    xs = [asb.WingXSec(xyz_le=[x / 1e3, y / 1e3, 0], chord=c / 1e3, airfoil=profil, control_surfaces=[asb.ControlSurface(name="f", symmetric=True, deflection=fl if 56 <= y < ytip - 8 else 0, hinge_point=1 - fc / c)]) for x, y, c in zip(X, Y, C)]
    S = 2 * np.trapezoid(C, Y) / 1e6; return asb.Airplane(xyz_ref=[.38, 0, 0], wings=[asb.Wing(symmetric=True, xsecs=xs)], s_ref=S, c_ref=.33, b_ref=2 * ytip / 1e3), S
def kjor(al, **q): a, S = ving(**q); r = asb.VortexLatticeMethod(a, asb.OperatingPoint(velocity=8, alpha=al), spanwise_resolution=1, chordwise_resolution=12).run(); return float(np.ravel(r["CL"])[0]) * S, float(np.ravel(r["Cm"])[0]) * S, S
if __name__ == "__main__":
    b = None
    for n, q in (("dagens", {}), ("sveip 45", dict(sweep=45.)), ("sveip 40", dict(sweep=40.)), ("bakkant +30 mm", dict(dte=30.)), ("spenn 44 cm", dict(ytip=220.)), ("spenn 44, sveip 45", dict(ytip=220., sweep=45.)), ("krumt profil 2 %", dict(profil=cam)), ("flaps 20, 32 mm", dict(fl=20.)), ("flaps 20, 50 mm", dict(fl=20., fc=50.)), ("flaps 30, 50 mm", dict(fl=30., fc=50.))):
        L, M, S = kjor(12, **q); L0, M0, _ = kjor(2, **q); NP = 380 - (M - M0) / (L - L0) * 330
        b = b or (L, S); print(f"{n:20s} areal {S/b[1]:.3f}  løft ved 12° {L/b[0]:.3f}  NP {NP:.0f}  moment {M*1e3:.2f}  ekstra vekt {(S-b[1])*2*270:.1f} g", flush=True)
