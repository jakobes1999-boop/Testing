"""Lager deler til bildene av motorideene (stl i mappen som gis)."""
import sys, os, numpy as np, trimesh, vifte_mini as v, geometry_mini as g
ut = sys.argv[1]; D = v.deler(); lag = lambda n, m: m.export(os.path.join(ut, n + ".stl")); T = trimesh.transformations
def kutt(m, a0=200, a1=340, r=60):   # fjerner et kakestykke av huset så man ser inn
    a = np.radians(np.linspace(a0, a1, 24)); p = np.vstack([[0, 0], np.c_[r * np.cos(a), r * np.sin(a)]]); from shapely.geometry import Polygon
    k = trimesh.creation.extrude_polygon(Polygon(p), 300); k.apply_transform(T.rotation_matrix(np.pi / 2, (0, 1, 0)) @ T.rotation_matrix(np.pi / 2, (0, 0, 1))); k.apply_translation((-100, 0, 0)); return v.dif(m, k)
XP = v.X_P; RI = v.RI; skall = lambda ri, x0, x1, t=v.VEGG: v.dif(v.syl(x0, x1, 0, 0, ri + t, 160), v.syl(x0 - 1, x1 + 1, 0, 0, ri, 160))
sk = v.skovl(v.statorkant, v.RN - .8, RI + .3, v.CS, XP + 6.2, lambda r: 1., 1); kjerne = v.dif(v.dreid([(XP, 0), (XP, v.RN), (XP + 12.5, v.RN), (XP + 12.5, 0)]), v.syl(XP + 2, XP + 14, 0, 0, v.RN - .8, 64))
stator = v.uni([kjerne] + [v.rx(sk, 2 * np.pi * k / 5) for k in range(5)])
lag("rotor", v.uni([D["rotor"], D["nesekon"]])); lag("stator", stator); lag("motor", D["motor"]); lag("halekon", D["halekon"]); lag("hus", skall(RI, -3, XP + 12.5)); lag("hus_kutt", kutt(skall(RI, -3, XP + 12.5)))
# glatt kanal: avrundet innløp og jevn overgang til dysen
x = np.linspace(-42, -3, 40); s = (x + 42) / 39; r = RI + 7.5 * (1 - s)**2.4; pr = [(a, b) for a, b in zip(x, r)] + [(XP + 12.5, RI)] + [(q, RI - 1.4 * (3 * t * t - 2 * t**3)) for t, q in zip(np.linspace(0, 1, 16), np.linspace(XP + 14, XP + 44, 16))]
kanal = v.dreid(pr + [(a, b + 1.) for a, b in pr[::-1]]); lag("kanal_kutt", kutt(kanal))
# ejektorkappe
x1 = XP + 34; RA = RI * 1.42; x = np.linspace(-6, 0, 16); le = [(x1 + 6 - 6 * np.cos(a), RA + 5 * (1 - np.sin(a))) for a in np.linspace(0, np.pi / 2, 12)]; pr = le + [(x1 + 82, RA)]
lag("dyse_kutt", kutt(v.dreid([(XP + 12.5, RI), (x1 + 8, RI - .9), (x1 + 8, RI - .1), (XP + 12.5, RI + .8)]))); lag("kappe_kutt", kutt(v.dreid(pr + [(a, b + 1.2) for a, b in pr[::-1]])))
# 17 blader
kant = lambda r: v.rotorkant(r); bl = v.skovl(kant, v.RF - .5, v.RT, 5.0, 4.4, lambda r: np.interp(r, [v.RN, v.RT], [.9, .65]), 1)
nav = v.dreid([(0, 0)] + [(q, v.RF + (v.RN - v.RF) * np.sin(np.pi / 2 * min(1, q / (v.LR - 1.5)))**1.3) for q in np.linspace(0, v.LR, 14)] + [(v.LR, 0)]); lag("rotor17", v.uni([nav, D["nesekon"]] + [v.rx(bl, 2 * np.pi * k / 17) for k in range(17)]))
# 40 mm
q = 40 / 35; st = lambda m: (lambda c: (c.apply_transform(np.diag([1., q, q, 1.])), c)[1])(m.copy())
bl4 = v.skovl(v.rotorkant, v.RF - .5, v.RT, 9.1, 4.4, lambda r: np.interp(r, [v.RN, v.RT], [1.1, .8]), 1); b4 = [v.rx(bl4, 2 * np.pi * k / 7) for k in range(7)]
def strekk(m):
    m = m.copy(); r = np.hypot(m.vertices[:, 1], m.vertices[:, 2]); n = np.where(r > v.RN, v.RN + (r - v.RN) * (19.85 - v.RN) / (v.RT - v.RN), r); m.vertices[:, 1:] *= (n / np.maximum(r, 1e-6))[:, None]; return m
lag("rotor40", v.uni([nav, D["nesekon"]] + [strekk(b) for b in b4])); lag("stator40", v.uni([kjerne] + [strekk(v.rx(sk, 2 * np.pi * k / 5)) for k in range(5)])); lag("hus40_kutt", kutt(skall(20.2, -3, XP + 12.5)))
# batterier: 3 og 4 celler, 48 x 17 mm
def bat(n):
    L = []
    for k in range(n): b = g.boks(0, 0, (k + .5) * 5.4 - n * 2.7, 48, 17, 5.1); L.append(b)
    return trimesh.util.concatenate(L)
lag("bat3", bat(3)); lag("bat4", bat(4))
# jetklaff: vingestykke med kanal og spalte
def ving(y0, y1, hul=True):
    c = 150.; t = .5 * (1 - np.cos(np.linspace(0, np.pi, 50))); f = 5 * .115 * (.2969 * np.sqrt(t) - .126 * t - .3516 * t**2 + .2843 * t**3 - .1036 * t**4); o = np.c_[t * c, f * c]; u = np.c_[t * c, -f * c * .8]; P = np.vstack([o, u[::-1][1:-1]]); from shapely.geometry import Polygon
    p = Polygon(P).buffer(0)
    if hul:
        i = p.buffer(-1.1); s1 = Polygon([(70, -30), (148, -30), (148, 30), (70, 30)]).intersection(i); s0 = Polygon([(22, -30), (66, -30), (66, 30), (22, 30)]).intersection(i); p = p.difference(s1).difference(s0).difference(Polygon([(136, -.9), (160, -.9), (160, .9), (136, .9)]))
    m = trimesh.creation.extrude_polygon(p if p.geom_type == "Polygon" else max(p.geoms, key=lambda a: a.area), y1 - y0); m.apply_transform(T.rotation_matrix(np.pi / 2, (1, 0, 0))); m.apply_translation((0, y1, 0)); return m
from shapely.geometry import Polygon as Pg
c = 150.; t = .5 * (1 - np.cos(np.linspace(0, np.pi, 50))); f = 5 * .115 * (.2969 * np.sqrt(t) - .126 * t - .3516 * t**2 + .2843 * t**3 - .1036 * t**4); p = Pg(np.vstack([np.c_[t * c, f * c], np.c_[t * c, -f * c * .8][::-1][1:-1]])).buffer(0); i = p.buffer(-1.2); boks = lambda a, b, lo=-30, hi=30: Pg([(a, lo), (b, lo), (b, hi), (a, hi)])
hel = p.difference(boks(72, 145).intersection(i)).difference(boks(20, 68).intersection(i)).difference(boks(138, 160, -.75, .75))
ms = []
for q in (hel.geoms if hasattr(hel, "geoms") else [hel]):
    if q.area > 1: m = trimesh.creation.extrude_polygon(q, 170); m.apply_transform(T.rotation_matrix(np.pi / 2, (1, 0, 0))); ms.append(m)
lag("jetving", trimesh.util.concatenate(ms))
s = np.linspace(0, 1, 30); jx = 146 + 75 * s; jz = -.2 - 46 * s**1.6; th = .7 + 1.6 * s; j = Pg(np.vstack([np.c_[jx, jz + th], np.c_[jx, jz - th][::-1]])); m = trimesh.creation.extrude_polygon(j, 166); m.apply_transform(T.rotation_matrix(np.pi / 2, (1, 0, 0))); m.apply_translation((0, -2, 0)); lag("jetstrale", m)
