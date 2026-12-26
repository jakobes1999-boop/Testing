"""Hvor god luft får innløpet? Andel av flyfartens trykkenergi (totaltrykk) og lokal fart ved ulike plasseringer, fra CFD med lukket innløp."""
import sys, numpy as np, pyvista as pv; from pathlib import Path
R = Path(__file__).resolve().parent.parent; sys.path[:0] = [str(R / "cfd"), str(R / "src")]; sys.argv = sys.argv[:1] + sys.argv[1:]
import strom, design_mini as d, geometry_mini as g
d.sett(**d.KAND["k9"][0]); V = 8.
for c in sys.argv[1:]:
    G, _ = strom.les(c); print(Path(c).name)
    for n, x, yc, zc, a, b in (("under (dagens, MiG)", 247, 27, -24, 14, 6), ("rygg", 283, 0, 38.2, 24, 10), ("kinn", 222, 36.5, -13.2, 14, 9), ("luker på toppen", 352, 14, 32, 8, 5)):
        t_ = np.linspace(0, 2 * np.pi, 16, endpoint=False); P = [(x, yc + a * r * np.cos(q), zc + b * r * np.sin(q)) for r in (.3, .6, .9) for q in t_]; P = [(x_, abs(y), z) for x_, y, z in P]; u, l = g.halve(np.array([q[0] for q in P]), np.array([q[1] for q in P])); P = [q for q, uu, ll in zip(P, u, l) if q[2] > uu + .5 or q[2] < -ll - .5]
        s = pv.PolyData(np.array(P) / 1e3).sample(G); k = s["vtkValidPointMask"].astype(bool); U = s["U"][k]; q = .5 * V * V; t = (s["p"][k] + .5 * (U**2).sum(1)) / q; w = U.mean(0)
        print(f"  {n:22s} totaltrykk {t.mean():.2f}, dårligste femdel {np.sort(t)[:max(1, len(t) // 5)].mean():.2f}; fart {np.linalg.norm(U, axis=1).mean() / V:.2f}, retning opp {np.degrees(np.arctan2(w[2], w[0])):.0f} side {np.degrees(np.arctan2(w[1], w[0])):.0f} grader; punkter {k.sum()} av 48")
