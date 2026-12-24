"""Vekt og batteriplass fra 3D-geometrien for spenn og halestørrelse (V-hale bak)."""
import sys, numpy as np, design_mini as d
def sett(b):
    d.Y_TIP = b / 2; d.X_TIP = d.X_CHINE + (d.Y_TIP - d.Y_CHINE) * d.T; d._x = np.linspace(0, d.X_TIP, 9001); d.FLAPERON = {**d.FLAPERON, "y1": d.Y_TIP - 8}
for b in (400., 440.):
    sett(b); import geometry_mini as g, cfd_skall_mini as c
    U = g.lag(False); p = d.planform()
    for sk in (1., 1.2):
        U["vhale_h"], U["vhale_v"] = c.v_hale(1, 0, sk=sk, vinkel=42), c.v_hale(-1, 0, sk=sk, vinkel=42)
        for cg in (345,): L, m, xb, A = g.balanse(U, cg, ("vhale_h", "vhale_v")); print(f"spenn {b/10:.0f} hale x{sk}: S {p['S']:.4f} m2, skall {L[0][1]:.1f} g, total {m:.1f} g, batteri x {xb:.0f}, vingelast {m/p['S']/1e1/1e1*1:.1f} g/dm2")
    if b == 400: print([(n, round(v)) for n, v, _ in L])
    print("vanntett", {k: m.is_watertight for k, m in U.items()})
