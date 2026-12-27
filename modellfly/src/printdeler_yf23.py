"""Deler YF-23 i printbare deler (alle innenfor 180 x 180 x 180 mm). Skriver stl/print_yf23/*.stl i printstilling og styrke/deler_yf23.json.
Som KORP: 1 vegg 0,40-0,45 mm og litt gyroid lages av sliceren. Rom, kanaler, lommer, rør og hengselspalter er skåret ut her. python printdeler_yf23.py [sjekk]"""
import json, sys, itertools, numpy as np, trimesh, yf23 as y, yf23_hale as yh, geometry_mini as g
E_ = dict(engine="manifold"); U = lambda *m: trimesh.boolean.union(list(m), **E_); K = lambda a, *b: trimesh.boolean.difference([a, *b], **E_); I = lambda *m: trimesh.boolean.intersection(list(m), **E_)
B = lambda x0, x1, y0, y1, z0, z1: trimesh.creation.box(bounds=((x0, min(y0, y1), z0), (x1, max(y0, y1), z1))); S = lambda p, q, r, n=32: trimesh.creation.cylinder(r, segment=(p, q), sections=n); R = trimesh.transformations.rotation_matrix; r_ = np.radians
Z, XV, YV, XS = y.Z, y.VIFTE, 100., 445.; J = (125., 296., 474.4, 590.); BAT = (206., 58., 31., 17.5)   # skjøter, batteri (midt, lengde, bredde, høyde)
SV = (26.6, 20.6, 8.8)   # servolomme for EMAX ES9251 II: 26 x 20 x 8 mm
HS = dict(yh.SERVO, x=399., l=26., b=20., h=8.); FS = (490., 73., 1.2)   # haleservo og flapservo (x, y, z midt)
def krymp(sk, d=1.2):   # skallet krympet med ca. d mm i y og z: snittet av forskjøvne kopier. Holder rommene unna ytterveggen
    k = [np.r_[0, np.cos(a), np.sin(a)] * d for a in np.arange(8) * np.pi / 4]; return I(*[sk.copy().apply_translation(v) for v in k])
def opp(P, w, topp=60.): return trimesh.convex.convex_hull(np.array([np.array(q) + [i * w, j * w, z] for q in P for i in (1, -1) for j in (1, -1) for z in (-w, topp)]))
def hull():
    """Alt som skjæres ut av skallet, unntatt luftkanalen."""
    H = {}; xb, lb, bb, hb = BAT
    H["elektronikk"] = I(U(B(46, 98, -11.2, 11.2, -6.5, 7.5), B(96, 140, -14.3, 14.3, -8., 9.), B(138, 245, -bb / 2 - .6, bb / 2 + .6, -9.4, hb - 9.4 + 1), B(243, 330, -11, 11, -9, 9), B(225, 292, -15, 15, -9.4, 9)), U(krymp(y.ytre(haler=False)), B(103, 229, -12.9, 12.9, 0, 40)))   # regulator i nesen, gyro og mottaker, batteri med plass til å flyttes bakover
    H["luke"] = B(100, 232, -13.2, 13.2, 8., 60); H["kabel"] = U(*[S(a, b, 1.9, 16) for v in ([(322, 0, 5), (373, 0, 9), (397, 0, 14), (421, 0, 18), (438, 0, 20)], *[[(322, q * 7, 3), (337, q * 27, 4), (349, q * 42, 6), (361, q * 48, 6), (388, q * 46, 3)] for q in (1, -1)]) for a, b in zip(v[:-1], v[1:])])   # motorledninger midt på, servoledninger utenom luftkanalene
    H["vifte"] = S((XV - 3.6, 0, Z), (XV + 34.4, 0, Z), 18.75, 72); P = yh.deler(0., HS); st, ht = P["_ender"]; p0, u = y.akse(1); L = []
    lo = P["arm"].vertices[P["arm"].vertices[:, 2].argmin()]
    for m in (B(HS["x"] - SV[0] / 2, HS["x"] + SV[0] / 2, HS["y"] - SV[1] / 2, HS["y"] + SV[1] / 2, HS["z"] - SV[2] / 2, 40), opp([st + [-9, 0, 0], st + [4, 0, 0]], 2.6), opp([st, ht], 1.5), opp([lo, P["arm"].center_mass], 4.2), opp([p0 - u * 14.8, p0], 3.4),
              B(FS[0] - SV[0] / 2, FS[0] + SV[0] / 2, FS[1] - SV[1] / 2, FS[1] + SV[1] / 2, FS[2] - SV[2] / 2, 40), S((FS[0] - 6, 60, FS[2]), (425, 45, 4.), 1.9, 16)): m.fix_normals(); L += [m, yh.speil(m, -1)]
    H["halerom"] = U(*[K(m, y.stralerør(1.2)) for m in L]); H["ror"] = U(*[S((XS, s * 18.8, Z), (XS, s * 178, Z - .6), 2.12, 24) for s in (1, -1)], *[S((540, s * (YV - 13), .5), (540, s * (YV + 13), .5), 1.1, 16) for s in (1, -1)]); return H
def spant(hull_=False):   # ringspant av PETG rundt viften: vingerøret festes i det
    d = .3 if hull_ else 0.; m = U(S((XS - 2.5 - d, 0, Z), (XS + 2.5 + d, 0, Z), 21.2 + d, 72), S((XS, -40, Z), (XS, 40, Z), 3.5 + d)); return m if hull_ else K(m, S((XS - 9, 0, Z), (XS + 9, 0, Z), 18.75, 72), S((XS, -60, Z), (XS, 60, Z), 2.08, 24))
def lag():
    sk = K(U(y.ytre(haler=False), y.kappe(1), y.kappe(-1)), y.kanal(1), y.kanal(-1), y.stralerør(), y.flapkutt(1, .7), y.flapkutt(-1, .7)); H = hull(); D = {}; hel = y.hoved()
    P_ = {J[0]: ((21, 0),), J[1]: ((27, -6), (0, 17)), J[2]: ((34, 2), (70, 2)), J[3]: ((33, 0),)}
    tapp = [S((x - 7, s * a, z), (x + 7, s * a, z), 1.1, 16) for x, P in P_.items() for a, z in P for s in (1, -1)]
    alt = K(sk, *H.values(), spant(True), *tapp); gr = (-5.,) + J + (720.,); navn = ("1_nese", "2_forkropp", "3_viftekropp", "4_vingekropp", "5_bakkropp")
    for n, a, b in zip(navn, gr[:-1], gr[1:]): D[n] = I(alt, B(a, b, -YV, YV, -90, 90))
    for s, n in ((1, "h"), (-1, "v")):
        D["vinge_" + n] = I(alt, B(200, 720, s * YV, s * 260, -90, 90)); fl = I(hel, y.flapkutt(s)); hx = lambda q: float(y.x_te(np.array(q))) - y.FLAP["chord"]
        ym = 66.; horn = K(I(B(hx(ym) + 1, hx(ym) + 9, s * (ym - .8), s * (ym + .8), -14, 0), S((hx(ym) + 5, s * 50, -7.5), (hx(ym) + 5, s * 80, -7.5), 8.5)), S((hx(ym) + 4.5, s * 50, -12), (hx(ym) + 4.5, s * 80, -12), .6, 12))
        # skrå forkant under hengsellinjen, så flapsen kan gå ned uten å ta borti
        a0, a1 = y.FLAP["y0"] - 5, y.FLAP["y1"] + 5; k = trimesh.convex.convex_hull(np.array([(hx(q) + dx, s * q, z) for q in (a0, a1) for dx, z in ((-3, 1.6), (0, 1.6), (6.5, -14), (-3, -14))], float)); D["flaperon_" + n] = U(K(fl, k), horn)
        p0, u = y.akse(s); h = y._fri(s); D["hale_" + n] = K(h, S(p0 - u * 20, p0 + u * 48.5, 1.55, 24))
    D["luke"] = K(I(y.ytre(haler=False), B(100.3, 231.7, -12.9, 12.9, 8., 60)), H["elektronikk"]); D["p_ringspant"] = spant(); L = yh.deler(0., HS); D["p_lager"] = trimesh.util.concatenate([L["lager"], L["arm"], *[yh.speil(L[q], -1) for q in ("lager", "arm")]])
    ki = y.kile(); D["kile_f"], D["kile_b"] = (I(ki, B(a, b, -20, 20, -34.5, -5)) for a, b in ((200, 325), (325, 450))); D["kile_f"], D["kile_b"] = K(D["kile_f"], hel), K(D["kile_b"], hel)
    for a, b, n in ((200, 325, "f"), (325, 450, "b")): D["t_slitekant_" + n] = I(ki, B(a, b, -20, 20, -60, -34.5))
    return D, dict(H=H, L=L, hel=U(y.ytre(haler=False), y.kappe(1), y.kappe(-1)), kanal=U(y.kanal(1), y.kanal(-1), y.stralerør()))
def storst(m, minst=20.):
    L = [p for p in m.split(only_watertight=False) if abs(p.volume) > minst]; return (trimesh.util.concatenate(L) if len(L) > 1 else L[0] if L else m), len(L)
def still(n, m):
    m = m.copy(); snu = lambda a, ax: m.apply_transform(R(r_(a), ax))
    if n[0] in "12": snu(90, (0, 1, 0))                      # bakre flate ned: delen smalner oppover
    elif n[0] in "345" or n == "p_ringspant": snu(-90, (0, 1, 0))   # fremre flate ned
    elif n.startswith(("vinge", "flaperon")): snu(90 if n.endswith("h") else -90, (1, 0, 0))
    elif n.startswith("hale"): snu((90 - y.HALE["vinkel"]) * (1 if n.endswith("h") else -1), (1, 0, 0))   # spenn opp
    elif n.startswith("kile"): snu(90 if n.endswith("f") else -90, (0, 1, 0))
    elif n == "p_lager":   # lagre og armer legges flatt ved siden av hverandre
        L = []
        for i, q in enumerate(m.split(only_watertight=False)):
            u = y.akse(1 if q.center_mass[1] > 0 else -1)[1]; q.apply_transform(trimesh.geometry.align_vectors(u, (0, 0, 1))); q.apply_translation((14. * (i % 3) - q.bounds[:, 0].mean(), 16. * (i // 3) - q.bounds[:, 1].mean(), -q.bounds[0, 2])); L.append(q)
        m = trimesh.util.concatenate(L)
    e = m.extents
    if max(e[:2]) > 170: snu(45, (0, 0, 1))
    m.apply_translation(-np.array([m.bounds[:, 0].mean(), m.bounds[:, 1].mean(), m.bounds[0, 2]])); return m
def sjekk(D, X):
    V = lambda a, b: float(I(a, b).volume) if np.all(a.bounds[0] < b.bounds[1]) and np.all(b.bounds[0] < a.bounds[1]) else 0.
    f = [(a, b, round(V(D[a], D[b]), 1)) for a, b in itertools.combinations(D, 2)]; print("deler mot deler over 5 mm3:", [q for q in f if q[2] > 5]); xb, lb, bb, hb = BAT; bx = lambda x, y_, z, l, b, h: g.boks(x, y_, z, l, b, h)
    H = {"batteri 500": bx(xb, 0, -9.2 + hb / 2, lb, bb, hb), "regulator": bx(70, 0, 0, 38, 16, 7), "gyro": bx(118.5, 0, .2, 36.1, 27.5, 12), "vingerør h": S((XS, 19, Z), (XS, 177, Z - .6), 2.), "flapservo h": bx(*FS, 26, 20, 8), "flapservo v": bx(FS[0], -FS[1], FS[2], 26, 20, 8), "haleservo": bx(HS["x"], HS["y"], HS["z"], 26, 20, 8), "stang": X["L"]["stang"], "servoarm": X["L"]["servoarm"], "aksling": X["L"]["aksling"]}
    import vifte_mini as vm
    for k, m in vm.deler().items():
        if k != "trakt": H["vifte " + k] = m.copy().apply_translation((XV, 0, Z))
    for k, m in H.items(): m.fix_normals(); print(f"{k:16s}", [q for q in [(n, round(V(m, q), 1)) for n, q in D.items()] if q[1] > 1] or "passer", "| i kanal %.0f | utenfor skroget %.0f mm3" % (V(m, X["kanal"]), float(K(m, X["hel"]).volume)))
if __name__ == "__main__":
    D, X = lag(); ut = g.UT / "stl/print_yf23"; ut.mkdir(parents=True, exist_ok=True); [q.unlink() for q in ut.glob("*.stl")]; js = {}
    for n, m in sorted(D.items()):
        m, k = storst(m); D[n] = m; p = still(n, m); p.export(ut / f"{n}.stl"); e = p.extents; js[n] = dict(cg=[round(float(v), 1) for v in m.triangles_center.T @ m.area_faces / m.area], vol=round(float(m.volume) / 1e3, 1), areal=round(float(m.area) / 100, 1))
        print(f"{n:15s} tett {m.is_watertight} biter {k}  {e[0]:.0f} x {e[1]:.0f} x {e[2]:.0f} mm {'FOR STOR' if max(e) > 180 else ''} vol {m.volume/1e3:6.1f} cm3 flate {m.area/100:6.1f} cm2")
    (g.UT / "styrke/deler_yf23.json").write_text(json.dumps(js, indent=0))
    if len(sys.argv) > 1: sjekk(D, X)
