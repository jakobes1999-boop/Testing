"""Blackbird: SR-71 i skala ca. 1:32,7. 1000 mm lang, 517 mm spenn, to 40 mm vifter i gondolene, understell. Mål i mm, x bakover fra nesen.
Fra originalen: 60 graders forkant, vingeareal 167 m2, kjøler langs nesen, gondoler med kjegle, helt dreibare finner som heller 15 grader inn."""
import numpy as np, trimesh, geometry_mini as g
from geometry import naca_half, loft
M = 1000 / 32.74; B2 = 8.47 * M; T = np.tan(np.radians(60)); XTIP, XTE, XTT = 27.0 * M, 29.3 * M, 28.75 * M; YG, ZG = 148., 0.; XLIP, XSPISS, XDYSE = 525., 462., 905.; RI = 20.8; VIFTE = 640.
TC, EDGE, TW = .052, .5, 3.; ELEV = dict(inn=(33., 117., 55.), ute=(179., 243., 40.)); FIN = dict(x=733., cr=142., ct=76., h=84., sveip=40., helling=15., z=25., dreie=.5); CG = 577.
KJOL = np.array([(0, .5), (10, 3.), (30, 8.), (60, 15.5), (100, 24.), (150, 32.5), (210, 40.), (280, 45.5), (360, 50.), (430, 52.5), (470, 53.5)])
HOPP = np.array([(0, .8), (15, 4.2), (40, 8.8), (80, 14.2), (130, 19.), (190, 22.5), (260, 24.5), (340, 25.), (700, 25.), (800, 23.5), (880, 20.), (950, 12.5), (985, 6.), (1000, 1.2)])
HNED = np.array([(0, .8), (15, 3.4), (40, 7.), (80, 11.2), (130, 15.), (190, 18.), (260, 20.), (340, 21.), (700, 21.), (800, 20.), (880, 17.), (950, 10.5), (985, 5.), (1000, 1.2)])
KR = np.array([(0, .8), (15, 4.5), (40, 9.5), (80, 15.), (130, 20.), (190, 23.5), (260, 25.5), (340, 26.), (700, 26.), (800, 25.), (880, 22.5), (950, 15.), (985, 7.5), (1000, 1.5)])   # halv bredde av rørkroppen
HALEB = np.array([(XTE - 4, 34.), (XTE + 20, 27.), (940, 19.), (975, 10.5), (1000, 1.5)])
pch = lambda P, x: __import__("scipy.interpolate", fromlist=["x"]).PchipInterpolator(*P.T)(x)
x_le = lambda y: XTIP - (B2 - np.abs(y)) * T
x_te = lambda y: XTE - (XTE - XTT) * np.clip((np.abs(y) - 175) / (B2 - 175), 0, 1)
XV = 470.
def bredde(x):
    v = np.where(x < XV, pch(KJOL, np.minimum(x, 470.)), np.minimum(B2 - (XTIP - x) / T, B2)); s = np.clip((x - (XTT - 26)) / 26, 0, 1); v = np.minimum(v, B2 - 14 * (1 - np.sqrt(1 - s**2)))   # avrundet tupp bak
    return v
def halve(x, y, w):
    y = np.abs(y); yr = np.clip(y, 30, B2 - .5); c = x_te(yr) - x_le(yr); s = (x - x_le(yr)) / c; hw = np.where((s > 0) & (s < 1), naca_half(np.clip(s, 1e-6, 1), TC) * c, 0); r = np.clip(y / np.maximum(pch(KR, x), .5), 0, 1); hb = np.sqrt(1 - r**2)
    k = np.clip(1 - y / np.maximum(w, .5), 0, 1); kj = 10.5 * np.clip(x / 160, 0, 1) * np.where(x < 560, 1, np.clip((700 - x) / 140, 0, 1)) * k**1.05   # kjølen fyller ut mellom kropp og kant
    f = lambda H: (hw**3 + (H * hb)**3 + kj**3)**(1 / 3) + EDGE; u = f(pch(HOPP, x)); u = u + 7. * np.exp(-((x - 196) / 40)**2) * np.exp(-(y / 13.)**2); return u, f(pch(HNED, x))
def senk(X, Y, e):
    a = np.broadcast_to(np.atleast_1d(e), 2) if np.size(e) < 2 else e; y = np.abs(Y); d = 0
    for y0, y1, c in ELEV.values(): d = d + np.clip(X - (x_te(y) - c), 0, None) * np.tan(np.radians(np.where(Y > 0, a[0], a[1]))) * np.clip((y - y0) / 2.5, 0, 1) * np.clip((y1 - y) / 2.5, 0, 1)
    return d
def vri(X, Y): y = np.abs(Y); w = np.clip((y - 60) / (B2 - 60), 0, 1); w = w * w * (3 - 2 * w); return np.tan(np.radians(TW) * w) * (X - (.6 * x_le(y) + .4 * x_te(y)))
def hoved(elev=0.):
    x = np.unique(np.r_[np.linspace(0, 40, 14), np.linspace(40, XV, 44), np.linspace(XV, XTIP, 52), np.linspace(XTIP, XTT, 14), np.linspace(XTT, XTE, 5)]); t = np.unique(np.r_[np.linspace(-1, 1, 141), 0.]); e = t
    def flate(x, W, bak=None):
        X = np.repeat(x[:, None], len(e), 1); rk = np.minimum(pch(KR, x), .72 * W)[:, None]; W_ = W[:, None]; a_ = np.abs(t)[None]; Y = np.sign(t)[None] * np.where(a_ <= .5, rk * np.sin(np.pi * a_), rk + (W_ - rk) * np.sin(np.pi / 2 * np.clip(2 * a_ - 1, 0, 1)))   # nettlinjer langs kroppens kant, så overgangen blir jevn
        if bak is not None: X = np.where(X > x_te(Y), x_te(Y), X)
        u, l = halve(X, Y, W[:, None]); d = senk(X, Y, elev) - vri(X, Y) if bak is not None else 0; a, b = X.shape; V = np.r_[np.stack([X, Y, u - d], -1).reshape(-1, 3), np.stack([X, Y, -l - d], -1).reshape(-1, 3)]; I = np.arange(a * b).reshape(a, b); J = I + a * b; q = lambda p, q_, r, s: np.r_[np.stack([p, q_, r], -1).reshape(-1, 3), np.stack([p, r, s], -1).reshape(-1, 3)]
        F = [q(I[:-1, :-1], I[1:, :-1], I[1:, 1:], I[:-1, 1:]), q(J[:-1, :-1], J[:-1, 1:], J[1:, 1:], J[1:, :-1]), q(I[:-1, -1], I[1:, -1], J[1:, -1], J[:-1, -1]), q(I[:-1, 0], J[:-1, 0], J[1:, 0], I[1:, 0]), q(I[0, :-1], I[0, 1:], J[0, 1:], J[0, :-1]), q(I[-1, :-1], J[-1, :-1], J[-1, 1:], I[-1, 1:])]
        m = trimesh.Trimesh(V, np.concatenate(F), process=False); m.merge_vertices(); m.update_faces(m.nondegenerate_faces()); m.remove_unreferenced_vertices(); m.fix_normals(); return m
    x = x[x <= XTT + .01]; ving = flate(np.r_[x, np.linspace(XTT, XTE, 5)[1:]], bredde(np.r_[x, np.linspace(XTT, XTE, 5)[1:]]), 1)
    xk = np.linspace(520, 1000, 60); t_ = np.linspace(0, 2 * np.pi, 56, endpoint=False); kr = loft([np.c_[np.full(56, a), (pch(KR, a) - .15) * np.cos(t_), np.where(np.sin(t_) > 0, pch(HOPP, a) - .15, pch(HNED, a) - .15) * np.sin(t_)] for a in xk]); kr.fix_normals()   # rørkroppen bak, forbi vingens bakkant
    return trimesh.boolean.union([ving, kr], engine="manifold")
def dreid(P, sd, n=72):   # omdreiningslegeme om gondolens akse
    m = trimesh.creation.revolve(np.array([(r, x) for x, r in P], float), sections=n); m.apply_transform(np.array([[0, 0, 1., 0], [1., 0, 0, sd * YG], [0, 1., 0, ZG], [0, 0, 0, 1]])); m.fix_normals(); return m
YTTER = [(XLIP, RI), (XLIP - .4, RI + .7), (XLIP + 1, RI + 1.5), (540, 23.9), (565, 25.6), (610, 26.8), (680, 27.2), (780, 27.), (840, 25.4), (880, 22.6), (XDYSE, 19.4)]
spiss = lambda sd: dreid([(XSPISS, 0)] + [(XSPISS + a, 10.4 * (1 - (1 - a / 90)**1.45)) for a in np.linspace(4, 90, 12)] + [(VIFTE, 10.4), (VIFTE, 0)], sd)
def gondol(sd): return dreid([(XLIP, 0)] + YTTER + [(XDYSE, 0)], sd)
def kanal(sd, x1=XDYSE + 2): return dreid([(XLIP - 3, 0), (XLIP - 3, RI + .8), (XLIP, RI + .2), (XLIP + 4, RI - .3), (580, 20.8), (VIFTE - 5, 21.6), (VIFTE + 52, 21.6), (760, 20.5), (860, 18.), (x1, 17.), (x1, 0)], sd)
def fin_akse(sd): h = FIN; a = np.radians(h["helling"]); return np.array([h["x"] + h["dreie"] * h["cr"], sd * YG, h["z"]]), np.array([0, -sd * np.sin(a), np.cos(a)])
def fin(sd, utslag=0., inn=3.):
    h = FIN; p0, u = fin_akse(sd); n = np.cross([1, 0, 0], u); tx = np.tan(np.radians(h["sveip"])); pl = lambda x, t, p: np.array([0, sd * YG, h["z"]]) + np.stack([x, 0 * x, 0 * x], -1) + p * u + t[:, None] * n
    m = g.ving((h["x"] - inn * tx, h["cr"] + inn * .2, -inn), (h["x"] + h["h"] * tx, h["ct"], h["h"]), .06, pl)
    if utslag: m.apply_transform(trimesh.transformations.rotation_matrix(np.radians(utslag), u, p0))
    return m
b = lambda op, *m: getattr(trimesh.boolean, op)(list(m), engine="manifold"); par = lambda h: h if np.size(h) == 2 else (h, h)
def ytre(elev=0., fu=(0., 0.), finner=True): return b("union", hoved(elev), gondol(1), gondol(-1), *([fin(1, fu[0], 6.), fin(-1, fu[1], 6.)] if finner else []))
def planform(): y = np.linspace(0, B2, 4001); c = (x_te(y) - x_le(y)) / 1e3; S = 2 * np.trapezoid(c, y / 1e3); return dict(S=S, b=2 * B2 / 1e3, MAC=2 * np.trapezoid(c**2, y / 1e3) / S)
XS = 536.; INNT = ((440., 110., -32.), (575., 186., 32.))
def bygg_drift(elev=0., fin_=0.):   # til vindtunnelen: avsug 11 mm inne i inntaket, stråle ut av dysen
    fu = par(fin_); kan = [b("difference", b("intersection", kanal(s), g.boks(XS / 2, 0, 0, XS, 500, 300)), spiss(s)) for s in (1, -1)]; m = b("difference", b("union", ytre(elev, fu), *[b("intersection", spiss(s), g.boks(300, 0, 0, 2 * (XS + 6 - 300), 500, 300)) for s in (1, -1)]), *kan); m = max(m.split(only_watertight=False), key=lambda q: abs(q.volume)); n, c = m.face_normals, m.triangles_center; lab = np.zeros(len(n), int); r = np.hypot(abs(c[:, 1]) - YG, c[:, 2] - ZG)
    lab[(n[:, 0] < -.99) & (abs(c[:, 0] - XS) < .05)] = 1; lab[(n[:, 0] > .99) & (abs(c[:, 0] - XDYSE) < .05) & (r < 19.5)] = 2; assert m.is_watertight and m.body_count == 1, (m.is_watertight, m.body_count); return m, lab
def skall(): return b("difference", ytre(finner=False), kanal(1), kanal(-1))
HJUL = dict(nese=(235., 0.), hoved=(612., 78.)); BAKKE = -88.; RH = (15., 19.)
def understell(ned=1.):   # (navn, del, dreiepunkt): legger og hjul. Trekkes fram og inn når ned = 0
    D = []; cyl = lambda p, q, r, n=20: trimesh.creation.cylinder(r, segment=(p, q), sections=n)
    for nv, (x, y), r, w, z0 in (("nese", HJUL["nese"], RH[0], 7., -14.), ("hoved_h", HJUL["hoved"], RH[1], 9., -8.), ("hoved_v", (HJUL["hoved"][0], -HJUL["hoved"][1]), RH[1], 9., -8.)):
        z = BAKKE + r; s = 1 if y >= 0 else -1; L = [cyl((x, y, z0), (x, y, z + 6), 2.4), cyl((x, y, z + 8), (x, y, z - .1), 1.6)]; dk = []
        for k in ((-1, 1)): c = y + k * (w * .5 + 2.); dk.append(cyl((x, c - w / 2, z), (x, c + w / 2, z), r, 40)); L.append(cyl((x, y - w - 2, z), (x, y + w + 2, z), 1.4))
        D.append((nv, trimesh.util.concatenate(L), trimesh.util.concatenate(dk), (x, y, z0), (x, y, z)))
    return D
def kutt(sd, y0, y1, c, gap=0.):   # elevon bak hengsellinjen
    h = lambda y: float(x_te(np.array(y))) - c - gap; P = [(h(y0 - gap), y0 - gap), (h(y1 + gap), y1 + gap), (h(y1) + 90, y1 + gap), (h(y0) + 90, y0 - gap)]; return trimesh.convex.convex_hull(np.array([(x, sd * y, z) for x, y in P for z in (-24, 24)], float))
def deler3d():
    ving = hoved(); gon = b("union", gondol(1), gondol(-1)); kr = 27.; ut = {}; rest = b("union", gon, g.boks(800, 0, 0, 500, 2 * kr, 80)); K = {(k, sd): (sd, *e) for sd in (1, -1) for k, e in ELEV.items()}
    sk = b("difference", skall(), *[b("difference", kutt(*k, .7), rest) for k in K.values()]); c = sk.triangles_center; r = np.hypot(abs(c[:, 1]) - YG, c[:, 2] - ZG); inn = (r < 22.2) & (c[:, 0] > XLIP + 6); n = sk.face_normals
    sub = lambda i: sk.submesh([np.where(i)[0]], append=True, repair=False); ut["skrog"] = sub(~inn); ut["kanal"] = sub(inn)
    for (k, sd), q in K.items(): ut["flap" + ("" if k == "inn" else "2") + ("_h" if sd > 0 else "_v")] = b("difference", b("intersection", ving, kutt(*q)), rest)
    return ut
def glass():   # frontrute i to deler, lagt 0,3 mm utenpå skroget
    V, F = [], []
    for sd in (1, -1):
        for x0, x1, a0, a1 in ((158, 181, 1.2, 12.5), (184, 206, 5., 14.)):
            X, Y = np.meshgrid(np.linspace(x0, x1, 9), np.linspace(0, 1, 9)); Y = a0 + (a1 - a0) * Y * (.55 + .45 * (X - x0) / (x1 - x0)) if a0 < 2 else a0 + (a1 - a0) * Y; u, _ = halve(X, Y, bredde(X.ravel()).reshape(X.shape)); n = len(V) and sum(len(v) for v in V); I = np.arange(81).reshape(9, 9) + (n or 0); f = np.r_[np.stack([I[:-1, :-1], I[:-1, 1:], I[1:, 1:]], -1).reshape(-1, 3), np.stack([I[:-1, :-1], I[1:, 1:], I[1:, :-1]], -1).reshape(-1, 3)]; V.append(np.stack([X, sd * Y, u + .3], -1).reshape(-1, 3)); F.append(f if sd > 0 else f[:, ::-1])
    return trimesh.Trimesh(np.concatenate(V), np.concatenate(F), process=False)
def rotor(sd):
    R = [dreid([(VIFTE + 4, 0), (VIFTE + 4, 8.5), (VIFTE + 18, 9.8), (VIFTE + 18, 0)], sd, 32)]
    for k in range(12): bl = trimesh.creation.box((9, 11, .9)); T_ = trimesh.transformations; bl.apply_transform(T_.rotation_matrix(np.radians(38), (0, 1, 0))); bl.apply_translation((VIFTE + 10, 0, 15.2)); bl.apply_transform(T_.rotation_matrix(2 * np.pi * k / 12, (1, 0, 0))); bl.apply_translation((0, sd * YG, ZG)); R.append(bl)
    return trimesh.util.concatenate(R)
def eksport(pk):
    cg = (CG, 1.); D = deler3d(); L = lambda x, y=0., z=1.: [float(y), float(z - cg[1]), float(x - cg[0])]; P = [["skrog", "blaa", pk(D["skrog"], cg), None], ["kanal", "mork", pk(D["kanal"], cg), None], ["glass", "glass", pk(glass(), cg), None]]; cc = trimesh.util.concatenate
    for sd, nv in ((1, "h"), (-1, "v")):
        for k, n_ in (("flap", "inn"), ("flap2", "ute")): y0, y1, c = ELEV[n_]; ha, hb = float(x_te(np.array(y0))) - c, float(x_te(np.array(y1))) - c; l = np.hypot(hb - ha, y1 - y0); P.append([f"{k}_{nv}", "blaa2", pk(D[f"{k}_{nv}"], cg), L((ha + hb) / 2, sd * (y0 + y1) / 2, 0.), [(y1 - y0) / l, 0, sd * (hb - ha) / l]])
        q, u = fin_akse(sd); P.append(["hale_" + nv, "blaa", pk(fin(sd), cg), L(*q), [float(u[1]), float(u[2]), 0.]]); P.append(["spiss_" + nv, "titan", pk(spiss(sd), cg), None]); P.append(["rotor" if sd > 0 else "rotor_v", "metall", pk(rotor(sd), cg), L(VIFTE + 10, sd * YG, ZG)])
    for nv, legg, dekk, hf, hh in understell(): P.append(["stell_" + nv, "metall", pk(legg, cg), L(*hf), [1, 0, 0]]); P.append(["hjul_" + nv, "gummi", pk(dekk, cg), L(*hf), [1, 0, 0], "stell_" + nv])
    return dict(navn="Blackbird", deler=P, kam=[0, .040, (196 - CG) / 1e3], lengde=1000, spenn=517)
if __name__ == "__main__":
    print({k: round(float(v), 4) for k, v in planform().items()}); m, l = bygg_drift(); print("sr71", m.bounds.round(1).tolist(), "flate cm2", round(m.area / 100), {k: round(float(m.area_faces[l == k].sum())) for k in (0, 1, 2)}, "MAC-forkant", round(float(np.interp(planform()["MAC"] * 1e3, (x_te(np.linspace(B2, 0, 500)) - x_le(np.linspace(B2, 0, 500))), x_le(np.linspace(B2, 0, 500)))))); s = skall(); print("skall", s.is_watertight, s.body_count, round(s.area / 100), "cm2")
