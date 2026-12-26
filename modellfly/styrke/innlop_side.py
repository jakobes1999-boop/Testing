"""Kart over luftkvalitet for et sideinnløp (ellipse 12x11 mm, sentrum y,z) ved gitt x: snitt/dårligste femdel av totaltrykk."""
import sys, numpy as np, pyvista as pv; from pathlib import Path
R = Path(__file__).resolve().parent.parent; sys.path[:0] = [str(R / "cfd"), str(R / "src")]
import strom, design_mini as d, geometry_mini as g
d.sett(**d.KAND["k9"][0]); V = 8.; t = np.linspace(0, 2 * np.pi, 16, endpoint=False)
c = sys.argv[1]; G, _ = strom.les(c); ut = [Path(c).name]
for x in (245., 262., 285.):
    for y in (28, 35, 42):
        rad = []
        for z in (17, 22, 27, -14, -20):
            P = np.array([(x, y + 12 * r * np.cos(q), z + 11 * r * np.sin(q)) for r in (.25, .55, .75, .95) for q in t]); u, l = g.halve(P[:, 0], P[:, 1]); P = P[(P[:, 2] > u + .7) | (P[:, 2] < -l - .7)]
            if len(P) < 32: rad.append("   -    "); continue
            s = pv.PolyData(P / 1e3).sample(G); k = s["vtkValidPointMask"].astype(bool); U = s["U"][k]; T = (s["p"][k] + .5 * (U**2).sum(1)) / (.5 * V * V); rad.append(f"{T.mean():.2f}/{np.sort(T)[:max(1, len(T) // 5)].mean():.2f}")
        ut.append(f"  x {x:.0f} y {y}: " + "  ".join(f"z{z:+d} {r}" for z, r in zip((17, 22, 27, -14, -20), rad)))
print("\n".join(ut))
