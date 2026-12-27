"""Hylse som lar en kjøpt 30 mm vifte stå der den printede 35 mm viften skulle stått, i KORP mini og YF-23. Samme ytre form som det printede huset (37 x 37 mm).
Mål viften når den kommer og kjør på nytt: python adapter_vifte.py <ytre diameter> <lengde på rett del> [indre diameter]
Standard: 33,0 x 20 x 30 mm (XFly Galaxy X3 30 mm; lengden er ikke oppgitt av butikken og MÅ måles). Skriver stl/adapter/*.stl i printstilling."""
import sys, numpy as np, trimesh, vifte_mini as v, geometry_mini as g
def deler(dy=33., L=20., di=30.):
    RY, X0, X1 = v.RI + v.VEGG, -3., 34.; rs = dy / 2 + .12; ri = di / 2; LI = 8.5; xs = X0 + LI; xe = xs + L + .2; assert rs + .45 < RY and xe < X1 - 5, "viften er for stor for hylsa"
    t = np.linspace(0, 1, 14); gl = lambda a, b: [(1 - q) * a + q * b for q in t * t * (3 - 2 * t)]
    foran = [(xs, RY), (X0, RY), *[(X0 + LI * a, r) for a, r in zip(t, gl(v.RI, ri))], (xs, rs), (xs, RY)][:-1]          # munning som snevrer jevnt inn fra 35,4 til viftens indre mål
    D = {"hylse": v.dreid([(X0, RY), *[(X0 + LI * a, r) for a, r in zip(t, gl(v.RI, ri))], (xs, rs), (X1, rs), (X1, RY)], 160)}
    D["ring"] = v.dreid([(xe, rs - .15), *[(xe + (X1 - xe) * a, r) for a, r in zip(t, gl(ri, min(v.RI, rs - .55)))], (X1, rs - .15)], 160)      # skyves inn bakfra, holder viften og utvider kanalen jevnt igjen
    spor = g.boks(X1 - 10, 0, RY - 1, 24, 5, 6); D = {k: v.dif(m, spor) for k, m in D.items()}; return D      # spor til de tre motorledningene
if __name__ == "__main__":
    a = [float(q) for q in sys.argv[1:]]; D = deler(*a); ut = g.UT / "stl/adapter"; ut.mkdir(parents=True, exist_ok=True)
    for k, m in D.items():
        p = m.copy(); p.apply_transform(trimesh.transformations.rotation_matrix(np.radians(-90), (0, 1, 0))); p.apply_translation(-np.array([0, 0, p.bounds[0, 2]])); p.export(ut / f"adapter_{k}.stl"); print(k, "tett", m.is_watertight, "biter", m.body_count, p.extents.round(1).tolist(), "mm, %.1f g i PETG" % (m.volume / 1e3 * 1.27))
