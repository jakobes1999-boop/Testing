"""3D-modell av KORP mini: ytre skall, kontrollflater, vifte, kanal og komponenter. Skriver STL og web/model.json."""
import json, base64, sys, numpy as np, trimesh
from pathlib import Path
import design_mini as d
from geometry import naca_half, loft
UT = Path(__file__).resolve().parent.parent
H_UP, H_LO, TC, EDGE, Z_AKSE = 23.5, 19.5, .07, .6, 1.5   # k11: slankere kropp (k10 hadde 27 og 23)
VIFTE_X, VIFTE_L, VIFTE_R = 375., 24., 18.5  # 35 mm vifte, se vifte_mini.py
tan = lambda g: np.tan(np.radians(g))
def body_h(x): return np.interp(x, [0, 15, 40, 80, 120, 170, 260, 495, 555], [.06, .25, .5, .76, .9, .97, 1, 1, .95])
def halve(x, y):
    yr = np.maximum(y, d.Y_CHINE); c = d.X_TE - d.x_le(yr); s = (x - d.x_le(yr)) / c
    hw = np.where(s > 0, naca_half(s, TC) * c, 0); r = np.clip(y / np.minimum(d.y_kant(x), d.Y_CHINE), 0, 1)
    b = np.maximum(.5 * (1 + np.cos(np.pi * r**1.15)), 0) * body_h(x); f = lambda H: (hw**3 + (H * b)**3)**(1 / 3) + EDGE
    z = 0.
    if d.KRUM:  # NACA-middellinje (p = 0,4) i ytterving, tones inn fra kroppen
        t = np.clip(s, 0, 1); z = d.KRUM * c * np.where(t < .4, (.8 * t - t**2) / .16, (.2 + .8 * t - t**2) / .36) * np.clip((y - 45) / 30, 0, 1)
    return f(H_UP) + 6 * np.exp(-((x - 172) / 34)**2) * np.exp(-(y / 13)**2) + z, f(H_LO) - z
def hoved(nx=90, n=44):
    x = np.unique(np.r_[np.linspace(0, 40, 12), np.linspace(40, d.X_TE, nx)]); e = np.sin(np.linspace(0, np.pi / 2, n)); e = np.unique(np.r_[-e, e])
    X = np.repeat(x[:, None], len(e), 1); Y = e[None] * d.y_kant(x)[:, None]; u, l = halve(X, np.abs(Y)); a, b = X.shape
    V = np.r_[np.stack([X, Y, u], -1).reshape(-1, 3), np.stack([X, Y, -l], -1).reshape(-1, 3)]; I = np.arange(a * b).reshape(a, b); J = I + a * b
    q = lambda p, q_, r, s: np.r_[np.stack([p, q_, r], -1).reshape(-1, 3), np.stack([p, r, s], -1).reshape(-1, 3)]
    F = [q(I[:-1, :-1], I[1:, :-1], I[1:, 1:], I[:-1, 1:]), q(J[:-1, :-1], J[:-1, 1:], J[1:, 1:], J[1:, :-1]), q(I[:-1, -1], I[1:, -1], J[1:, -1], J[:-1, -1]),
         q(I[:-1, 0], J[:-1, 0], J[1:, 0], I[1:, 0]), q(I[0, :-1], I[0, 1:], J[0, 1:], J[0, :-1]), q(I[-1, :-1], J[-1, :-1], J[-1, 1:], I[-1, 1:])]
    m = trimesh.Trimesh(V, np.concatenate(F), process=True); m.fix_normals(); return m
def kortnese(m, k, x0=238.):
    """Kort ned nesen k mm med jevn overgang; spissen flyttes fra x = 0 til x = k."""
    m = m.copy(); v = m.vertices.copy(); w = np.clip(1 - v[:, 0] / x0, 0, None); v[:, 0] += k * w**2; m.vertices = v; return m
def ring(x, a, bu, bl, y0=0, z0=0, n=48):
    t = np.linspace(0, 2 * np.pi, n, endpoint=False); z = np.sin(t); return np.stack([np.full(n, x), y0 + a * np.cos(t), z0 + np.where(z > 0, bu, bl) * z], -1)
def bakkropp(kort=0.):
    f = lambda x: 540 + (x - 540) * (1 - kort / 106.)  # bare delen bak vingen kortes
    return loft([ring(475, 30, 20.6, 17.6), ring(525, 37, 24, 20.4), ring(f(560), 40, 23.8, 20.3), ring(f(605), 37, 22.2, 19), ring(f(646), 31, 20.3, 17.6)])
def ving(rot, tip, tc, plass, n=24):
    s = .5 * (1 - np.cos(np.linspace(0, np.pi, n))); R = []
    for xl, c, p in (rot, tip):
        th = naca_half(s, tc) * c + .45; R.append(plass(np.r_[xl + s * c, (xl + s * c)[::-1]], np.r_[th, -th[::-1]], p))
    return loft(R)
def hale(sd):
    h = d.HALE; f = lambda x, t, p: np.stack([x, np.full_like(x, sd * p), t + Z_AKSE], -1)
    return ving((h["x_le"], h["cr"], h["y0"]), (h["x_le"] + (h["y1"] - h["y0"]) * tan(h["sweep"]), h["ct"], h["y1"]), .06, f)
def finne(sd):
    f = d.FINNE; a = np.radians(f["cant"]); g = lambda x, t, z: np.stack([x, sd * (f["y"] - 4 - z * np.sin(a) + t * np.cos(a)), 6 + z * np.cos(a) + t * np.sin(a)], -1)
    return ving((f["x_le"], f["cr"], 0.), (f["x_le"] + f["h"] * tan(f["sweep"]), f["ct"], f["h"]), .06, g)
def boks(x, y, z, l, b, h): return trimesh.creation.box((l, b, h), trimesh.transformations.translation_matrix((x, y, z)))
def ror(pkt):  # rør langs (x, y, z, a, b)
    return loft([ring(x, a, b, b, y, z) for x, y, z, a, b in pkt])
def hjul(x, y, z, r, b):
    m = trimesh.creation.cylinder(r, b, sections=36); m.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, (1, 0, 0))); m.apply_translation((x, y, z)); return m
def stang(p, q, r=1.1): return trimesh.creation.cylinder(r, segment=(p, q), sections=10)
bo = lambda op, *m: getattr(trimesh.boolean, op)(list(m), engine="manifold")
def lag(finner=True, kort=0.):
    f = d.FLAPERON; D = {}; hel = hoved(); kutt = []
    for sd, nv in ((1, "h"), (-1, "v")):
        ym = sd * (f["y0"] + f["y1"]) / 2; b = f["y1"] - f["y0"]; xh = d.X_TE - f["chord"]
        kutt.append(boks(xh + 30, ym, 0, 60, b, 60)); D["flaperon_" + nv] = bo("intersection", hel, boks(xh + 31.2, ym, 0, 60, b - 1.6, 60)); D["hale_" + nv] = hale(sd)
    n = {**d.DYSE, 'x0': d.DYSE['x0'] - kort, 'x1': d.DYSE['x1'] - kort}; innv = []
    # innløp under nesekanten, 95 % av viftearealet til sammen: to ellipser
    Av = np.pi * (17.7**2 - 7.2**2); a, b = 14.5, .95 * Av / 2 / np.pi / 14.5
    for sd in (1, -1): innv.append(ror([(238, sd * 27, -21, a, b * 1.15), (256, sd * 27, -15.5, a, b), (292, sd * 23, -8, 13, 9.5), (332, sd * 14, -1, 11.5, 13), (VIFTE_X, sd * 6.5, Z_AKSE, 10.5, 17)]))
    kanal = bo("union", *innv, ror([(VIFTE_X - 4, 0, Z_AKSE, 17.7, 17.7), (VIFTE_X + 35, 0, Z_AKSE, 17.7, 17.7), (n["x0"], 0, Z_AKSE, 16.4, 16.4), (n["x1"] + 2, 0, Z_AKSE, 15.3, 15.3)]))
    skall = bo("difference", bo("union", hel, bakkropp(kort), *([finne(1), finne(-1)] if finner else [])), *kutt, *innv)
    D["skall"] = skall; D["kanal"] = kanal
    D["dyse"] = bo("difference", ror([(n["x0"], 0, Z_AKSE, n["r0"], n["r0"]), (n["x1"], 0, Z_AKSE, n["r1"], n["r1"])]), ror([(n["x0"] - 2, 0, Z_AKSE, 16.6, 16.6), (n["x1"] + 2, 0, Z_AKSE, 15.3, 15.3)]))
    hus = trimesh.creation.annulus(17.7, VIFTE_R, VIFTE_L, sections=48); hus.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, (0, 1, 0))); hus.apply_translation((VIFTE_X + VIFTE_L / 2, 0, Z_AKSE)); D["viftehus"] = hus
    nav = trimesh.creation.cylinder(6.5, VIFTE_L, sections=32); nav.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, (0, 1, 0))); nav.apply_translation((VIFTE_X + VIFTE_L / 2, 0, Z_AKSE)); bl = [nav]
    for k in range(12):
        p = trimesh.creation.box((7, .9, 9)); p.apply_transform(trimesh.transformations.rotation_matrix(np.radians(35), (0, 0, 1))); p.apply_translation((0, 0, 10.4)); p.apply_transform(trimesh.transformations.rotation_matrix(k * np.pi / 6, (1, 0, 0))); p.apply_translation((VIFTE_X + 6, 0, Z_AKSE)); bl.append(p)
    D["rotor"] = trimesh.util.concatenate(bl); return D
# masse (g) og plassering (x); skallets tyngdepunkt regnes fra overflaten
def balanse(D, cg, hale=("hale_h", "hale_v"), mb=42, ekstra=()):
    fl = [D[k] for k in ("skall", "flaperon_h", "flaperon_v", *hale)]; A = sum(m.area for m in fl); xs = sum(m.area * m.triangles_center.T[0] @ m.area_faces / m.area for m in fl) / A
    g = A / 1e6 * .45e-3 * 600 * 1e3
    L = [("Skall i LW-PLA", g, xs), ("Ribber og motorfeste", 22, 375), ("Karbonrør og hengsler", 12, 425), ("Lim og skruer", 10, xs), ("Vifte med motor", 15, VIFTE_X + 12), ("Fartsregulator", 10, 215),
         ("3 servoer", 14, 389), ("Mottaker og gyro", 10, 202), ("Kabler", 8, 225), ("Slitesåle under buken", 5, 290), *ekstra]
    m = sum(a[1] for a in L) + mb; return L, m, (m * cg - sum(a[1] * a[2] for a in L)) / mb, A / 1e6
def plass(x0, x1, by):  # ledig høyde (under, over) for en boks med bredde by
    x = np.linspace(x0, x1, 20); u, l = halve(x, np.full(20, by / 2.)); return round(float(l.min() - 1), 1), round(float(u.min() - 1), 1)
if __name__ == "__main__":
    D = lag(); print({k: (m.is_watertight, len(m.faces)) for k, m in D.items()})
    L, m, xb, A = balanse(D, float(sys.argv[1]) if len(sys.argv) > 1 else 340); print("flate %.3f m2, total %.0f g, skall x=%.0f, batteri x=%.0f" % (A, m, L[0][2], xb)); print("plass batteri 58x30:", plass(xb - 29, xb + 29, 30))
    print("plass vifte (trenger 16-19):", plass(VIFTE_X, VIFTE_X + 24, 25), "bounds", D["skall"].bounds.round().tolist())
