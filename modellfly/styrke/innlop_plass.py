"""Hvor god luft får innløpet? Andel av flyfartens trykkenergi (totaltrykk) og lokal fart ved ulike plasseringer, fra CFD med lukket innløp."""
import sys, numpy as np, pyvista as pv; from pathlib import Path
R = Path(__file__).resolve().parent.parent; sys.path[:0] = [str(R / "cfd"), str(R / "src")]; sys.argv = sys.argv[:1] + sys.argv[1:]
import strom, design_mini as d, geometry_mini as g
d.sett(**d.KAND["k9"][0]); V = 8.
for c in sys.argv[1:]:
    G, _ = strom.les(c); print(Path(c).name)
    for n, X, Y, sd in (("under kanten (dagens)", (238, 256), (18, 36), -1), ("under, midt på", (238, 256), (0, 12), -1), ("topp, foran", (238, 256), (12, 36), 1), ("topp, midt på ryggen", (300, 340), (0, 15), 1), ("topp, side bak", (300, 340), (18, 36), 1)):
        P = []
        for x in np.linspace(*X, 5):
            for y in np.linspace(*Y, 6):
                u, l = g.halve(np.array([x]), np.array([y])); [P.append((x, y, (u[0] + h) if sd > 0 else -(l[0] + h))) for h in (2, 5, 8, 12, 16)]
        s = pv.PolyData(np.array(P) / 1e3).sample(G); k = s["vtkValidPointMask"].astype(bool); U = s["U"][k]; q = .5 * V * V; t = (s["p"][k] + .5 * (U**2).sum(1)) / q
        print(f"  {n:24s} totaltrykk snitt {t.mean():.2f}, dårligste femdel {np.sort(t)[:len(t) // 5].mean():.2f}; fart {np.linalg.norm(U, axis=1).mean() / V:.2f}; punkter {k.sum()}")
