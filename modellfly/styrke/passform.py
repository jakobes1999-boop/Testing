"""Overlapper noen deler, og får innmaten plass? Tall er mm3 overlapp (0 = passer)."""
import sys, itertools, numpy as np, trimesh; from pathlib import Path
R = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(R / "src")); import printdeler as p, vifte_mini as vm, geometry_mini as g
D, X = p.lag(); Z = g.Z_AKSE; V = lambda a, b: float(p.I(a, b).volume) if np.all(a.bounds[0] < b.bounds[1]) and np.all(b.bounds[0] < a.bounds[1]) else 0.
f = [(a, b, round(V(D[a], D[b]), 1)) for a, b in itertools.combinations(D, 2)]; print("deler mot deler over 5 mm3:", [q for q in f if q[2] > 5])
H = {"batteri 500": g.boks(267, 0, 2.5, 58, 17, 30), "batteri 350": g.boks(237, 0, 0, 42, 21, 22), "regulator 500": g.boks(218, 0, -9, 30, 16, 7), "regulator 350": g.boks(173, 0, -6.6, 30, 16, 7), "gyro og mottaker": g.boks(169, 0, 5, 24, 16, 10), "servo h": g.boks(434.9, 47, -.4, 26, 20, 8), "servo v": g.boks(434.9, -47, -.4, 26, 20, 8), "halens servo": g.boks(470, 0, 22.8, 26, 20, 8),
     "vingerør h": g.stang((452, 19, Z), (452, 191, Z), 2), "vingerør v": g.stang((452, -19, Z), (452, -191, Z), 2)}
for k, m in vm.deler().items():
    if k != "trakt": H["vifte " + k] = m.copy().apply_translation((g.VIFTE_X, 0, Z))
for k, m in H.items(): t = [(n, round(V(m, q), 1)) for n, q in D.items()]; print(f"{k:18s}", [q for q in t if q[1] > 1] or "passer", "| i luftkanal: %.0f mm3" % V(m, X["kanal"]), "| utenfor skroget: %.0f mm3" % float(p.K(m, X["ytre"]).volume))
print("ringspant i luftkanal: %.1f mm3" % V(D["p_ringspant"], X["kanal"]))
