"""YF-23-inspirert fly med én innvendig vifte i samme størrelse som KORP mini (44 cm spenn, 35 mm vifte).
Trekk fra originalen (skala ca. 1:30): ruterformet vinge med 40 graders for- og bakkant, V-hale der hver flate dreier i ett stykke,
inntak under vingen og eksosrenne oppe på bakkroppen. Endret: én vifte i midten i stedet for to motorer. Mål i mm, x bakover fra nesen."""
import sys, numpy as np, trimesh, geometry_mini as g
from geometry import naca_half, loft
Z = 1.5; B2 = 220.; SW = np.radians(40.); T = np.tan(SW); DV = 35.; X0, XB = 205. + DV, 614. + DV   # vingens for- og bakkant krysser senterlinjen her
TC, EDGE = .062, .6; VIFTE = 440.; XT = 657.; XEND = 706.; TW = 3.; XL = X0 + 28.; TIP = X0 + B2 * T; TIPB = XB - B2 * T                       # viftens forkant, dyseåpning, bakkroppens slutt
FLAP = dict(y0=62., y1=196., chord=42.); HALE = dict(x_le=501., cr=184., ct=32., l=158., vinkel=40., y=31., z=6., dreie=.46)
CG = 360.
x_le = lambda y: X0 + np.abs(y) * T
x_te = lambda y: XB - np.abs(y) * T
KROPP = np.array([(0, .5), (8, 5.5), (25, 11.5), (55, 18.5), (95, 24.5), (140, 28.5), (190, 31), (228, 32.3), (XL, 33.4)])
BAK = np.array([(573 + DV, 41.), (610 + DV, 40.), (640 + DV, 37.), (XEND, 30.)])
def bredde(x):
    v = np.where(x < XL, np.interp(x, *KROPP.T), np.minimum(np.minimum((x - X0) / T, B2), np.maximum((XB - x) / T, 0))); return np.where(x > 560 + DV, np.maximum(v, np.interp(x, *BAK.T)), v)
HOPP = np.array([(0, 1.), (15, 5.5), (45, 10.5), (90, 16), (140, 20.5), (190, 22.), (250, 21.5), (330, 21.5), (400 + DV / 2, 22.8), (450 + DV / 2, 23.), (540 + DV, 21.5), (600 + DV, 18.5), (640 + DV, 12.), (XEND, 3.5)])
HNED = np.array([(0, 1.), (15, 4.5), (45, 8.5), (90, 13), (140, 16.5), (200, 18.5), (300, 18.8), (440 + DV / 2, 18.8), (540 + DV, 18.3), (600 + DV, 15.5), (640 + DV, 11.), (XEND, 4.)])
glatt = lambda P, x: __import__("scipy.interpolate", fromlist=["x"]).PchipInterpolator(*P.T)(x)
def halve(x, y):
    y = np.abs(y); yr = np.clip(y, 40, B2); c = x_te(yr) - x_le(yr); s = (x - x_le(yr)) / c; hw = np.where((s > 0) & (s < 1), naca_half(s, TC) * c, 0)
    wb = np.minimum(np.interp(x, [0, XL, XL + 67, XL + 217, XL + 367, XEND], [1e3, 40, 46, 46, 42, 42]), np.maximum(bredde(x), .5)); r = np.clip(y / wb, 0, 1)
    b = lambda e: np.maximum(.5 * (1 + np.cos(np.pi * r**e)), 0); f = lambda H, e: (hw**3 + (H * b(e))**3)**(1 / 3) + EDGE
    return f(glatt(HOPP, x), 1.2) + 7.5 * np.exp(-((x - 128) / 34)**2) * np.exp(-(y / 11.5)**2), f(glatt(HNED, x), np.interp(x, [150, 270, 420, 560], [1.2, 1.9, 1.9, 1.3]))
def senk(X, Y, flaps):   # flaperon: dreier om en linje parallell med bakkanten. flaps kan være (styrbord, babord)
    a = np.broadcast_to(np.atleast_1d(flaps), 2) if np.size(flaps) < 2 else flaps; y = np.abs(Y); w = np.clip((y - FLAP["y0"]) / 3, 0, 1) * np.clip((FLAP["y1"] - y) / 3, 0, 1)
    return np.clip(X - (x_te(y) - FLAP["chord"]), 0, None) * np.tan(np.radians(np.where(Y > 0, a[0], a[1]))) * w
def vri(X, Y):   # vingen vris 3 grader ned mot tuppen, så tuppen steiler sist og flyet ikke løfter nesen selv
    y = np.abs(Y); w = np.clip((y - 80) / 140, 0, 1); w = w * w * (3 - 2 * w); return np.tan(np.radians(TW) * w) * (X - (.75 * x_le(y) + .25 * x_te(y)))
def hoved(flaps=0.):
    x = np.unique(np.r_[np.linspace(0, 40, 14), np.linspace(40, XL, 38), np.linspace(XL, TIP, 40), np.linspace(TIP, TIPB, 11), np.linspace(TIPB, 573 + DV, 40), np.linspace(573 + DV, XEND, 26)]); e = np.sin(np.linspace(0, np.pi / 2, 64)); e = np.unique(np.r_[-e, e])
    X = np.repeat(x[:, None], len(e), 1); Y = e[None] * bredde(x)[:, None]; u, l = halve(X, Y); d = senk(X, Y, flaps) - vri(X, Y); a, b = X.shape
    V = np.r_[np.stack([X, Y, u - d], -1).reshape(-1, 3), np.stack([X, Y, -l - d], -1).reshape(-1, 3)]; I = np.arange(a * b).reshape(a, b); J = I + a * b
    q = lambda p, q_, r, s: np.r_[np.stack([p, q_, r], -1).reshape(-1, 3), np.stack([p, r, s], -1).reshape(-1, 3)]
    F = [q(I[:-1, :-1], I[1:, :-1], I[1:, 1:], I[:-1, 1:]), q(J[:-1, :-1], J[:-1, 1:], J[1:, 1:], J[1:, :-1]), q(I[:-1, -1], I[1:, -1], J[1:, -1], J[:-1, -1]), q(I[:-1, 0], J[:-1, 0], J[1:, 0], I[1:, 0]), q(I[0, :-1], I[0, 1:], J[0, 1:], J[0, :-1]), q(I[-1, :-1], J[-1, :-1], J[-1, 1:], I[-1, 1:])]
    m = trimesh.Trimesh(V, np.concatenate(F), process=True); m.fix_normals(); return m
def akse(sd):   # halens dreiepunkt og retning ut langs flaten
    h = HALE; a = np.radians(h["vinkel"]); return np.array([h["x_le"] + h["dreie"] * h["cr"], sd * h["y"], h["z"]]), np.array([0, sd * np.cos(a), np.sin(a)])
def hale(sd, utslag=0., innover=16.):
    """Halvdel av V-halen. innover = hvor langt den stikker inn i kroppen. utslag > 0: bakkant opp."""
    h = HALE; p0, u = akse(sd); n = np.cross([1, 0, 0], u) * sd; s0 = -innover; k = lambda s: (h["x_le"] + max(s, 0) * T, h["cr"] + (h["ct"] - h["cr"]) * max(s, 0) / h["l"])
    pl = lambda x, t, p: np.array([0, h["y"] * sd, h["z"]]) + np.stack([x, 0 * x, 0 * x], -1) + p * u + t[:, None] * n
    m = g.ving((*k(0)[:1], k(0)[1], 0.), (*k(h["l"])[:1], k(h["l"])[1], h["l"]), .055, pl); r = g.ving((h["x_le"] + 30, h["cr"] - 62, s0), (h["x_le"] + 30, h["cr"] - 62, 1.), .055, pl); m = trimesh.boolean.union([m, r], engine="manifold")
    if utslag: m.apply_transform(trimesh.transformations.rotation_matrix(np.radians(utslag) * -sd, u, p0))
    return m
# inntak: parallellogram under vingens forkant, 3 mm klaring til kroppen, skrå kanter parallelt med vingen
A_ = np.array([(70., -2.), (52., -19.), (23., -19.), (47.5, -2.)]); C0 = np.array([47.5, -11.]); XV = VIFTE
def snitt(mer=0., skarp=False):
    from shapely.geometry import Polygon, LineString
    t = np.linspace(0, 2 * np.pi, 96, endpoint=False); h = np.arctan2(*(A_ - C0).T[::-1]) % (2 * np.pi); t = np.unique(np.r_[t, h, (h + .02) % 6.2831, (h - .02) % 6.2831]); q = Polygon(A_); q = q.buffer(mer, join_style=2) if skarp else q.buffer(-1.8).buffer(1.8 + mer, quad_segs=12)
    return np.array([(lambda k: k if k.geom_type == "Point" else list(k.geoms)[0])(q.exterior.intersection(LineString([C0, C0 + 80 * np.array([np.cos(a), np.sin(a)])]))).coords[0] for a in t]), t
leppe = lambda P: 259. + DV + .8391 * (P[:, 0] - 47.5) + .5 * (-2 - P[:, 1])
def bane(s, ut=0., start=0.):
    P0, t = snitt(ut, ut > 0); A0 = leppe(snitt()[0]) + start; R = []
    for w in (0., .12, .22, .32, .42, .52, .62, .72, .86, 1.):
        x = A0 + (XV - A0) * w; f = w * w * (3 - 2 * w); C = C0 + (np.array([6.5, Z]) - C0) * f; E = np.stack([(10.5 + ut) * np.cos(t), (17. + ut) * np.sin(t)], -1); Q = (P0 - C0) * (1 - f) + E * f + C; R.append(np.c_[x, s * Q[:, 0], Q[:, 1]])
    return R
def kanal(s):
    P0, t = snitt(); R = []
    for u, mer in ((0, 2.), (.6, 1.25), (1.6, .5), (3., .08)): P = snitt(mer)[0]; P[:, 1] = np.minimum(P[:, 1], -.4); R.append(np.c_[leppe(P0) + u, s * P[:, 0], P[:, 1]])
    Bn = bane(s, start=5.)
    for r in Bn[:2]: r[:, 2] = np.minimum(r[:, 2], -.4)
    m = loft(R + Bn); m.fix_normals(); return m
def kappe(s):
    R = bane(s, 1.6, .3)[:9]
    for r in R[:4]: r[:, 2] = np.minimum(r[:, 2], 1.)
    m = loft(R); m.fix_normals(); P, t = snitt(1.6, True); L = leppe(snitt()[0]); R = []
    for u, w, c1 in ((.3, 1., (0, 0)), (28, 1., (0, 0)), (60, .93, (45, -11)), (95, .76, (43, -9)), (130, .5, (41, -7)), (168, .1, (41, -5.5))): Q = np.array(c1) + (P - (C0 if w < 1 else 0)) * w; R.append(np.c_[L + u, s * Q[:, 0], np.minimum(Q[:, 1], 1.)])
    f = loft(R); f.fix_normals(); return trimesh.boolean.union([m, f], engine="manifold")
def flatror(P, n=64):   # superellipser (x, halv bredde, halv høyde, eksponent, z)
    t = np.linspace(0, 2 * np.pi, n, endpoint=False); c, s = np.cos(t), np.sin(t); m = loft([np.c_[np.full(n, x), a * np.sign(c) * abs(c)**(2 / e), z + b * np.sign(s) * abs(s)**(2 / e)] for x, a, b, e, z in P]); m.fix_normals(); return m
def stralerør(ut=0.): return flatror([(VIFTE - 3, 17.7 + ut, 17.7 + ut, 2, Z), (VIFTE + 40, 17.7 + ut, 17.7 + ut, 2, Z), (547, 17.4 + ut, 16.3 + ut, 2.2, Z), (605, 19.5 + ut, 12.2 + ut, 3.2, Z + .8), (XT, 22. + ut, 8.6 + ut, 6, Z + 1.6)] + ([(XT + 6, 22. + ut, 8.6 + ut, 6, Z + 1.6)] if not ut else []))
def renne():   # åpen eksosrenne bak dysen, videre ut bakover og oppover
    m = flatror([(XT, 23.5, 10.4, 8, Z + 1.6), (XT + 24, 24.5, 9.5, 8, Z + 3.5), (XEND + 6, 26., 9., 8, Z + 6.5)]); q = m.copy(); q.apply_translation((0, 0, 14)); return trimesh.boolean.union([m, q], engine="manifold")
def kile(ned=-37.): P = [(x, y, z) for x, b, z in ((205, 6, -14), (240, 8.5, -14), (415, 8.5, -14), (445, 5, -14), (245, 1.5, ned), (420, 1.5, ned), (209, 2.5, -22)) for y in (b, -b)]; return trimesh.convex.convex_hull(np.array(P, float))
b = lambda op, *m: getattr(trimesh.boolean, op)(list(m), engine="manifold")
def ytre(flaps=0., hu=(0., 0.), haler=True): return b("union", b("difference", hoved(flaps), renne()), b("difference", stralerør(1.2), g.boks(XT + 50, 0, 0, 100, 200, 200)), *([hale(1, hu[0]), hale(-1, hu[1])] if haler else []))
def planform():
    y = np.linspace(0, B2, 4001); c = (x_te(y) - x_le(y)) / 1e3; S = 2 * np.trapezoid(c, y / 1e3); return dict(S=S, b=2 * B2 / 1e3, MAC=2 * np.trapezoid(c**2, y / 1e3) / S)
par = lambda h: h if np.size(h) == 2 else (h, h)
def bygg(flaps=0., hale=0.): u = ytre(flaps, par(hale)); assert u.is_watertight and u.body_count == 1; return u
INNT = ((195., 0., -45.), (395., 80., 4.)); XS = 380.
def bygg_drift(flaps=0., hale=0.):
    kan = [b("intersection", kanal(s), g.boks(XS / 2, 0, 0, XS, 300, 300)) for s in (1, -1)]; m = b("difference", b("union", ytre(flaps, par(hale)), kappe(1), kappe(-1), kile()), *kan); m = max(m.split(only_watertight=False), key=lambda q: abs(q.volume)); n, c = m.face_normals, m.triangles_center; lab = np.zeros(len(n), int)
    lab[(n[:, 0] < -.99) & (abs(c[:, 0] - XS) < .05)] = 1; lab[(n[:, 0] > .99) & (abs(c[:, 0] - XT) < .05) & (abs(c[:, 1]) < 23.3) & (abs(c[:, 2] - Z - 1.6) < 9.9)] = 2; assert m.is_watertight and m.body_count == 1, (m.is_watertight, m.body_count); return m, lab
def skall(): return b("difference", b("union", ytre(haler=False), kappe(1), kappe(-1)), kanal(1), kanal(-1), stralerør())
def flapkutt(sd, gap=0.):   # prisme bak hengsellinjen, mellom ytterendene av flaperonen
    h = lambda y: x_te(np.array(y)) - FLAP["chord"] - gap; a, e = FLAP["y0"] - gap, FLAP["y1"] + gap; P = [(float(h(a)), a), (float(h(e)), e), (float(h(e)) + 90, e), (float(h(a)) + 90, a)]
    return trimesh.convex.convex_hull(np.array([(x, sd * y, z) for x, y in P for z in (-60, 60)], float))
def _fri(sd): import yf23_plass as pl; h = pl.fri_hale(sd); return max(h.split(only_watertight=False), key=lambda m: abs(m.volume))   # rot som går fri i +-20 grader
def deler3d():   # delene hver for seg, til simulatoren og til vektregning
    h = hoved(); D = {}; fl = {sd: b("intersection", h, flapkutt(sd)) for sd in (1, -1)}
    s = b("difference", b("union", b("difference", h, renne()), b("difference", stralerør(1.2), g.boks(XT + 50, 0, 0, 100, 200, 200)), kappe(1), kappe(-1)), kanal(1), kanal(-1), stralerør(), flapkutt(1, .6), flapkutt(-1, .6)); s = max(s.split(only_watertight=False), key=lambda q: q.area)
    return dict(skrog=s, flap_h=fl[1], flap_v=fl[-1], hale_h=_fri(1), hale_v=_fri(-1), kile=kile())
def eksport(pk):
    import vifte_mini as vm; D = deler3d(); cg = (CG, 1.5); s = D["skrog"]; kn = trimesh.util.concatenate([kanal(1), kanal(-1), stralerør()]); c = s.triangles_center; n = np.concatenate([trimesh.proximity.closest_point(kn, q)[1] for q in np.array_split(c, len(c) // 2500 + 1)])
    i = (n < .06) & (c[:, 0] > 262 + DV); L = lambda x, y=0., z=1.5: [float(y), float(z - cg[1]), float(x - cg[0])]; P = [["skrog", "gra", pk(s.submesh([np.where(~i)[0]], append=True, repair=False), cg), None], ["kanal", "mork", pk(s.submesh([np.where(i)[0]], append=True, repair=False), cg), None]]; ym = (FLAP["y0"] + FLAP["y1"]) / 2; a = np.radians(HALE["vinkel"]); k = np.hypot(1, T)
    for sd, nv in ((1, "h"), (-1, "v")): P.append(["flap_" + nv, "gul", pk(D["flap_" + nv], cg), L(x_te(ym) - FLAP["chord"], sd * ym, 0.), [1 / k, 0, -sd * T / k]]); q = akse(sd)[0]; P.append(["hale_" + nv, "gul", pk(D["hale_" + nv], cg), L(*q), [np.cos(a), sd * np.sin(a), 0]])
    V = vm.deler(); fl = lambda m: m.copy().apply_translation((VIFTE, 0, Z)); cc = trimesh.util.concatenate; P.append(["kile", "mork", pk(D["kile"], cg), None]); P.append(["vifte", "mork", pk(cc([fl(V[k]) for k in ("hus", "halekon", "motor")]), cg), None]); P.append(["rotor", "metall", pk(cc([fl(V[k]) for k in ("rotor", "nesekon")]), cg), L(VIFTE + 10)])
    return dict(navn="YF-23", deler=P, kam=[0, .044, (118 - CG) / 1e3], lengde=XEND, spenn=440)
if __name__ == "__main__":
    print({k: round(float(v), 4) for k, v in planform().items()}); m, l = bygg_drift(); print("yf23", m.bounds.round(1).tolist(), "flate cm2", round(m.area / 100), {k: round(float(m.area_faces[l == k].sum())) for k in (0, 1, 2)}); s = skall(); print("skall", s.is_watertight, s.body_count, round(s.area / 100), "cm2"); u, w = halve(np.array([VIFTE, VIFTE + 24, 250, 300]), np.array([12., 12, 15, 15])); print("høyder ved vifte (y=12) og batteri (y=15)", u.round(1), w.round(1))
