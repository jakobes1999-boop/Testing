"""Deler KORP mini i printbare deler (alle innenfor 180 x 180 x 180 mm). Skriver stl/print/*.stl i printstilling og styrke/deler.json.
Skallet lages av sliceren: 1 vegg 0,45 mm og 5 % gyroid. Hulrom (kanal, batterirom, viftelomme, rør) er skåret ut her."""
import json, sys, numpy as np, trimesh, design_mini as d, geometry_mini as g
from cfd_skall_mini import v_hale
vg, vh = d.KAND["k10"]; d.sett(**vg); Z = g.Z_AKSE; NESE = 45.; J = (150., 282., 409., 455.2, 555.); YV = 75.; XS, XH = 452., 505.
U = lambda *m: trimesh.boolean.union(list(m), engine="manifold"); K = lambda a, *b: trimesh.boolean.difference([a, *b], engine="manifold"); I = lambda *m: trimesh.boolean.intersection(list(m), engine="manifold")
B = lambda x0, x1, y0, y1, z0, z1: trimesh.creation.box(bounds=((x0, y0, z0), (x1, y1, z1)))
S = lambda p, q, r, n=32: trimesh.creation.cylinder(r, segment=(p, q), sections=n)
def kropp():
    D = g.lag(False); hel = g.kortnese(g.hoved(140, 60), NESE); bak = g.bakkropp(); n = d.DYSE
    ytre = U(hel, bak, g.ror([(n["x0"] - 25, 0, Z, 16.9, 16.9), (n["x0"], 0, Z, n["r0"], n["r0"]), (n["x1"], 0, Z, n["r1"], n["r1"])]))
    rom = K(U(B(155, 236, -18, 18, -14, 19), B(200, 318, -11.3, 11.3, -18, 19)), vid_kanal())
    luke = B(175, 318, -14, 14, 18.5, 60)
    kabel = U(S((300, 0, 21.5), (480, 0, 21.5), 2.6, 16), S((160, 0, 16), (300, 0, 16), 2.6, 16)); lomme = S((371.5, 0, Z), (409.3, 0, Z), 18.75, 72)
    servo = U(*[B(427.5, 448, s * 47 - 10.5, s * 47 + 10.5, -4.6, 30) for s in (1, -1)], B(459, 481, -9.5, 9.5, 18.7, 40), *[S((438, s * 40, 3), (438, s * 14, 20.5), 2.2, 16) for s in (1, -1)])
    ring = U(S((XS - 3.2, 0, Z), (XS + 3.2, 0, Z), 22.4, 72), S((XS, -41, Z), (XS, 41, Z), 3.7))
    return ytre, D["kanal"], [rom, luke, kabel, lomme, servo, ring]
def vid_kanal():  # innløpskanalene med 1 mm vegg utenpå, så batterirommet ikke går inn i dem
    a, b = 14.5, .95 * np.pi * (17.7**2 - 7.2**2) / 2 / np.pi / 14.5; e = 1.
    return U(*[g.ror([(236, s * 27, -21, a + e, b * 1.15 + e), (256, s * 27, -15.5, a + e, b + e), (292, s * 23, -8, 13 + e, 9.5 + e), (332, s * 14, -1, 11.5 + e, 13 + e), (375, s * 6.5, Z, 10.5 + e, 17 + e)]) for s in (1, -1)])
def flapkutt(s): return B(XH, 700, *sorted((s * 56., s * 212.)), -60, 60)
def lag():
    ytre, kanal, hull = kropp(); D = {}
    fin = {s: v_hale(s, 0, **vh) for s in (1, -1)}
    kjerne = g.loft([g.ring(x, a - 5, u - 5, l - 5) for x, a, u, l in ((475, 30, 21, 18), (525, 37, 27.2, 23.3), (560, 40, 26.5, 23), (605, 37, 23.5, 20.5), (646, 31, 20.5, 17.8))])
    skjerm = U(kjerne, B(400, 700, -24, 24, -30, 14.5))
    for s, n in ((1, "h"), (-1, "v")): D["finne_" + n] = K(fin[s], skjerm)
    spor = [D[n].copy().apply_translation((0, q, 0)) for n in ("finne_h", "finne_v") for q in (-.15, .15)]
    # tapper 2 mm karbon i skjøtene, rør 4 mm og bakre styrepinne til vingepanelene, akselhull til halen
    tapp = [S((x - 7, s * y, z), (x + 7, s * y, z), 1.1, 16) for x, P in ((J[0], ((16, 0),)), (J[1], ((42, 1.5),)), (J[2], ((36, 0), (62, 3))), (J[3], ((64, 3), (0, -20))), (J[4], ((29, 1),))) for y, z in P for s in (1, -1)]
    ror = [S((XS, s * 18.8, Z), (XS, s * 192, Z), 2.12, 24) for s in (1, -1)] + [S((488, s * (YV - 14), 3.), (488, s * (YV + 14), 3.), 1.1, 16) for s in (1, -1)]
    luker = [g.boks(352, s * 14, -20, 28, 17, 26) for s in (1, -1)]; aksel = [S((632, s * 18.5, Z), (632, s * 60, Z), 1.1, 16) for s in (1, -1)]
    rygg = K(ytre, kanal, *hull, *spor, *tapp, *ror, *luker, *aksel, flapkutt(1), flapkutt(-1), B(168, 412, -.7, .7, -60, -17.5))
    gr = (0,) + J + (700,); navn = ("1_nese", "2_forkropp", "3_viftekropp", "4_ringkropp", "5_vingekropp", "6_bakkropp")
    for k, (a, b) in enumerate(zip(gr[:-1], gr[1:])): D[navn[k]] = I(rygg, B(a, b, -YV, YV, -90, 90))
    D["1_nese"] = I(K(g.kortnese(g.hoved(140, 60), NESE), *tapp), B(0, J[0], -YV, YV, -90, 90))
    for s, n in ((1, "h"), (-1, "v")):
        D["vinge_" + n] = I(rygg, B(0, XH, *sorted((s * YV, s * 260)), -90, 90))
        fl = I(g.hoved(140, 60), B(XH + .8, 700, *sorted((s * 56.8, s * 211.2)), -60, 60)); 
        skr = trimesh.creation.box((12, 400, 40)); skr.apply_translation((-6, 0, -20)); skr.apply_transform(trimesh.transformations.rotation_matrix(np.radians(-22), (0, 1, 0))); zt = float(g.halve(np.array([XH + 1]), np.array([130.]))[0][0]); skr.apply_translation((XH + .8, s * 134, zt - 1.2))
        horn = K(I(B(XH + 2, XH + 9, *sorted((s * 57, s * 58.6)), -15, 0), S((XH + 5.5, s * 50, -7), (XH + 5.5, s * 66, -7), 9)), S((XH + 5.5, s * 50, -12), (XH + 5.5, s * 66, -12), .6, 12)); D["flaperon_" + n] = U(K(fl, skr), horn)
        h = K(U(g.hale(s), K(I(B(626, 640, *sorted((s * 38, s * 39.8)), Z, Z + 17), S((632, s * 30, Z + 7), (632, s * 45, Z + 7), 10)), S((632, s * 30, Z + 14), (632, s * 45, Z + 14), .6, 12))), S((632, s * 30, Z), (632, s * 78, Z), 1.05, 16)); D["hale_" + n] = h
    hel = g.kortnese(g.hoved(140, 60), NESE); D["luke"] = K(I(hel, B(175.3, 317.7, -13.7, 13.7, 18.5, 60)), hull[2])
    ned = hel.copy(); ned.apply_translation((0, 0, 1.2)); [D.__setitem__("sugeluke_" + n, I(K(hel, ned), g.boks(352, s * 14, -20, 27, 16, 26))) for s, n in ((1, "h"), (-1, "v"))]
    D["p_ringspant"] = K(U(S((XS - 2.5, 0, Z), (XS + 2.5, 0, Z), 22.0, 72), S((XS, -40.5, Z), (XS, 40.5, Z), 3.5)), S((XS - 9, 0, Z), (XS + 9, 0, Z), 17.6, 72), S((XS, -60, Z), (XS, 60, Z), 2.08, 24))
    sn = I(hel, B(J[0], J[0] + 1.2, -90, 90, -90, 90)); D["p_nesespant"] = K(sn, *tapp, *[S((140, y, z), (160, y, z), r_) for y, z, r_ in ((0, 0, 8), (26, 0, 5), (-26, 0, 5), (0, 17, 5))])
    D["2_forkropp"] = K(D["2_forkropp"], B(0, J[0] + 1.2, -90, 90, -90, 90))
    for a, b, n in ((170, 290, "f"), (290, 410, "b")): D["t_slitesaale_" + n] = B(a, b, -.6, .6, -29, -18)
    return D, dict(ytre=ytre, kanal=kanal, hull=hull)
def still(n, m):
    """Snur delen til printstilling (flat side ned) og legger den på 0."""
    m = m.copy(); R = trimesh.transformations.rotation_matrix; r = np.radians
    if n in ("1_nese",): m.apply_transform(R(r(90), (0, 1, 0)))          # skjøteflaten ned
    elif n[0] in "23456" or n in ("p_ringspant", "p_nesespant"): m.apply_transform(R(r(-90), (0, 1, 0))) # x opp: framsiden ned
    elif n.startswith(("vinge", "flaperon", "hale")): m.apply_transform(R(r(90 if n.endswith("h") else -90), (1, 0, 0)))  # spenn opp
    elif n.startswith("finne"): m.apply_transform(R(r((90 - vh["vinkel"]) * (1 if n.endswith("h") else -1)), (1, 0, 0)))  # spenn opp
    elif n.startswith("t_"): m.apply_transform(R(r(90), (1, 0, 0)))
    elif n.startswith("sugeluke"): m.apply_transform(R(r(-90), (0, 1, 0)))  # på høykant
    if n.startswith("vinge") : m.apply_transform(R(r(45), (0, 0, 1)))
    m.apply_translation(-np.array([m.bounds[:, 0].mean(), m.bounds[:, 1].mean(), m.bounds[0, 2]])); return m
if __name__ == "__main__":
    D, _ = lag(); ut = g.UT / "stl/print"; ut.mkdir(parents=True, exist_ok=True); [q.unlink() for q in ut.glob("*.stl")]; js = {}
    for n, m in sorted(D.items()):
        L = [p for p in m.split(only_watertight=False) if abs(p.volume) > 20]; m = trimesh.util.concatenate(L) if len(L) > 1 else (L[0] if L else m); p = still(n, m); p.export(ut / f"{n}.stl"); e = p.extents
        js[n] = dict(cg=[round(float(v), 1) for v in m.center_mass], vol=round(float(m.volume) / 1e3, 1), areal=round(float(m.area) / 100, 1)); print(f"{n:16s} tett {m.is_watertight} biter {len(L)}  {e[0]:.0f} x {e[1]:.0f} x {e[2]:.0f} mm  vol {m.volume/1e3:6.1f} cm3  flate {m.area/100:6.1f} cm2  x {m.bounds[0,0]:.0f}-{m.bounds[1,0]:.0f}")
    (g.UT / "styrke/deler.json").write_text(json.dumps(js, indent=0))
