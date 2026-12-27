"""Jetutgavene 2.0: Blackbird i 1,8 ganger og YF-23 i 2,5 ganger så stor målestokk, med ekte små jetmotorer. Mål i mm i grunnmodellens målestokk der ikke annet står.
python jet20.py data <cfd-mappe>: vekt, treghet og luftkrefter til sim/data/aero.json (kjør etter aero_sim.py). python jet20.py form: fly_sr71j.json og fly_yf23j.json.
Motordata fra JetCats datablad (chiefaircraft.com/pub/media/descriptions/pdf/jetcat-data.pdf): P20-SX 24 N, 350 g, 60 x 180 mm, 0,05 kg/s, 90 ml/min. P60-SE 63 N, 845 g, 83 x 245 mm, 0,16 kg/s, 240 ml/min."""
import json, sys, numpy as np, trimesh; from pathlib import Path
import sr71 as Q, yf23 as Y; from eksport_sim import pk, UT
R = Path(__file__).resolve().parent.parent; cc = trimesh.util.concatenate; HUD = .60   # kg pr. m2: glassfiber på skumkjerne, med lakk
sym = lambda n, w, x, y, z: [(n, w, (x, y, z)), (n, w, (x, -y, z))]
JET = dict(
    sr71j=dict(fra="sr71", s=1.8, cg=Q.CG, bak=130., tank=1000, cfd="sr1dj", gml="sr1d", alfa=(1, 5), P=sym("turbin P20", 350, 690, 148, 0) + sym("eksosrør i stål", 90, 820, 148, 0) + sym("pumpe, ventiler og ECU", 130, 480, 25, 0) + sym("batteri til ECU", 110, 330, 10, 0) + [("mottakerbatteri", 150, (300, 0, 0)), ("mottaker og gyro", 50, (360, 0, 0))]
        + sym("elevonservo", 35, 770, 75, 0) + sym("ytre servo", 35, 790, 200, 2) + sym("finneservo", 35, 800, 140, 18) + sym("hjul bak med uttrekk", 260, 612, 78, -38) + [("nesehjul med uttrekk", 180, (235, 0, -30)), ("tank", 120, (Q.CG, 0, 0)), ("vingebjelker", 180, (690, 0, 0)), ("spant", 350, (560, 0, 0)), ("lim og beslag", 150, (560, 0, 0)), ("kabler", 80, (560, 0, 0))]),
    yf23j=dict(fra="yf23", s=2.5, cg=Y.CG, bak=45., tank=1500, cfd="yf2dj", gml="yf2d", alfa=(1, 4), P=[("turbin P60", 845, (425, 0, 1.5)), ("eksosrør i stål", 190, (565, 0, 1.5)), ("pumpe, ventiler og ECU", 150, (222, 0, 0)), ("batteri til ECU", 200, (75, 0, 0)), ("mottakerbatteri", 150, (95, 0, 0)), ("mottaker og gyro", 50, (140, 0, 0))]
        + sym("flapservo", 50, 480, 110, 0) + sym("haleservo", 60, 540, 45, 4) + sym("hjul bak med uttrekk", 350, 380, 80, -34) + [("nesehjul med uttrekk", 250, (160, 0, -30)), ("tank", 150, (Y.CG, 0, 0)), ("vingebjelker", 250, (420, 0, 0)), ("spant", 380, (340, 0, 0)), ("lim og beslag", 200, (350, 0, 0)), ("kabler", 100, (300, 0, 0))]))
def vekt(j):   # skallet fordeles etter areal, resten er punktmasser. Ballast i nesen gir riktig tyngdepunkt, drivstoffet ligger i tyngdepunktet
    s = j["s"]; m = (Q.ytre() if j["fra"] == "sr71" else Y.ytre()); W = m.area_faces * s * s * 1e-6 * HUD; X = m.triangles_center * s / 1e3; Pm = np.array([w for _, w, _ in j["P"]]) / 1e3; Px = np.array([x for *_, x in j["P"]], float) * s / 1e3
    M = W.sum() + Pm.sum(); mx = (W @ X + Pm @ Px); cg = j["cg"] * s / 1e3; xb = j["bak"] * s / 1e3; b = max((mx[0] - cg * M) / (cg - xb), 0); full = j["tank"] * .8e-6 * 1e3
    ma = np.r_[W, Pm, b, full]; pos = np.r_[X, Px, [[xb, 0, 0]], [[cg, 0, 0]]]; mt = ma.sum(); c = ma @ pos / mt; d = pos - c; I = [float(ma @ (d[:, 0]**2 + d[:, 2]**2)), float(ma @ (d[:, 0]**2 + d[:, 1]**2)), float(ma @ (d[:, 1]**2 + d[:, 2]**2)), float(-(ma @ (d[:, 0] * d[:, 2])))]
    return dict(m=float(mt), cg=[float(v) for v in c], I=I, skall=float(W.sum()), ballast=float(b), drivstoff=full)
def data(cfd):
    p = UT / "aero.json"; A = json.loads(p.read_text()); LAG = R / "resultater/cfd_drift.json"; K = json.loads(LAG.read_text()); sys.path.insert(0, str(R / "cfd")); arg = sys.argv; sys.argv = ["x"]; import krefter as kr; sys.argv = arg
    cf = lambda re: .455 / np.log10(re)**2.58   # friksjon på plan flate, helt turbulent
    M = json.loads((R / "resultater/masse.json").read_text())
    for n, j in JET.items():
        a = json.loads(json.dumps(A[j["fra"]])); s = j["s"]; v = vekt(j); T = a["tab"]; ut = []; NY = {}; xr = .372 if j["fra"] == "yf23" else .585; dx = (M[j["fra"]]["cg"][0] - xr) / a["c"]
        for al in j["alfa"]:   # CFD i full størrelse og 80 m/s
            nv = f"{j['cfd']}_a{al}"; q = Path(cfd) / nv; t = sorted(int(x.name) for x in q.iterdir() if x.name.isdigit() and x.name != "0") if q.exists() else []
            if t and t[-1] >= 300 and K.get(nv, {}).get("it") != t[-1]: K[nv] = dict(it=t[-1], **kr.snitt(q)[1])
            if nv in K: NY[al] = K[nv]
        d = 0.
        if len(NY) == 2:   # friksjonen settes aldri lavere enn formelen for plan flate tilsier, fordi nettet er laget for lav fart
            a0, a1 = j["alfa"]; g = K[f"{j['gml']}_a{a1}"]; V0, sk = (25., .7) if j["fra"] == "sr71" else (8., 1.); f = cf(80 * a["c"] * s / 1.46e-5) / cf(V0 * a["c"] * sk / 1.46e-5); mer = max(0., f * g["CDv"] - NY[a1]["CDv"]); d = NY[a1]["CX"] + mer - g["CX"]
            for k in ("CX", "CZ", "Cm"): T[k] = [round(x - (d if k == "CX" else 0), 5) for x in T[k]]
            i = T["a"].index(a1); P = {al: dict(CX=-q["CX"] - mer, CZ=-q["CZ"], Cm=q["Cm"] + q["CZ"] * dx) for al, q in NY.items()}
            for k in ("CX", "CZ", "Cm"): T[k][i] = round(P[a1][k], 5); T[k].insert(i, round(P[a0][k], 5))
            T["a"].insert(i, a0); ut = {al: "CD %.4f" % (q["CD"] + mer) for al, q in NY.items()}; ut["lite fly"] = "CD %.4f" % g["CD"]; ut["friksjon"] = "x %.2f" % f
        a.update(S=a["S"] * s * s, b=a["b"] * s, c=a["c"] * s, m=v["m"], I=v["I"], cg=v["cg"], skala=s, tank=j["tank"], mdriv=v["drivstoff"], full=None); [a.pop(k, 0) for k in ("tekster", "mikser", "neser", "farter")]
        A[n] = a; print(n, "%.2f kg fulltanket (skall %.2f, ballast %.2f, drivstoff %.2f), tyngdepunkt %.0f mm, vingebelastning %.1f kg/m2" % (v["m"], v["skall"], v["ballast"], v["drivstoff"], v["cg"][0] * 1e3, v["m"] / a["S"]), "|", ut or "mangler CFD i full størrelse")
    LAG.write_text(json.dumps(K, indent=0)); p.write_text(json.dumps(A)); (R / "resultater/aero_sim.json").write_text(json.dumps(A, indent=1))
def rev(P, y, z, n=48): m = trimesh.creation.revolve(np.array([(max(r, 0), x) for x, r in P], float), sections=n); m.apply_transform(np.array([[0, 0, 1., 0], [1., 0, 0, y], [0, 1., 0, z], [0, 0, 0, 1]])); m.fix_normals(); return m
def turbin(x0, L, r, y, z):   # startmotor foran, innsugsklokke, hus, dyse med kjegle. x0 er forkanten av startmotoren
    hus = rev([(x0, 0), (x0, .24 * r), (x0 + .2 * L, .24 * r), (x0 + .2 * L, 0)], y, z); u = lambda a: x0 + a * L
    kl = rev([(u(.20), .64 * r), (u(.17), .74 * r), (u(.19), .86 * r), (u(.26), .9 * r), (u(.27), r), (u(.76), r), (u(.79), .88 * r), (u(1.), .60 * r), (u(1.), .56 * r), (u(.78), .80 * r), (u(.6), .8 * r), (u(.3), .6 * r), (u(.20), .64 * r)], y, z); kj = rev([(u(.78), 0), (u(.78), .30 * r), (u(.86), .26 * r), (u(.99), 0)], y, z)
    B = []; T_ = trimesh.transformations
    for k in range(12): b = trimesh.creation.box((.07 * L, .1 * r, .38 * r)); b.apply_transform(T_.rotation_matrix(np.radians(35), (0, 0, 1))); b.apply_translation((u(.235), 0, .43 * r)); b.apply_transform(T_.rotation_matrix(2 * np.pi * k / 12, (1, 0, 0))); b.apply_translation((0, y, z)); B.append(b)
    return cc([hus, kl, kj]), cc(B + [rev([(u(.21), 0), (u(.21), .26 * r), (u(.26), .34 * r), (u(.26), 0)], y, z, 24)]), u(.235)
def hjulsett(nese, hoved, bakke, rn, rh, bn, bh, zn, zh):
    D = []; cyl = lambda p, q, r, n=20: trimesh.creation.cylinder(r, segment=(p, q), sections=n)
    for nv, (x, y), r, w, z0 in (("nese", nese, rn, bn, zn), ("hoved_h", hoved, rh, bh, zh), ("hoved_v", (hoved[0], -hoved[1]), rh, bh, zh)):
        z = bakke + r; L = [cyl((x, y, z0), (x, y, z + r * .45), 2.1), cyl((x, y, z + r * .6), (x, y, z - .1), 1.4), cyl((x, y - w * .9, z), (x, y + w * .9, z), 1.2), cyl((x, y, z + r * 1.1), (x - 9, y, z0 + 2), 1.)]; tw = [-1, 1] if nv == "nese" else [0]; dk = [cyl((x, y + k * w * .62 - w * (.42 if tw[0] else .5), z), (x, y + k * w * .62 + w * (.42 if tw[0] else .5), z), r, 40) for k in tw]
        D.append((nv, trimesh.util.concatenate(L), trimesh.util.concatenate(dk), (x, y, z0)))
    return D
HY = dict(nese=(160., 0.), hoved=(380., 80.)); BY = -82.   # hjulene på YF-23 2.0
def form_sr():
    D = Q.eksport(pk); cg = (Q.CG, 1.); L = lambda x, y=0., z=1.: [float(y), float(z - cg[1]), float(x - cg[0])]; P = [p for p in D["deler"] if not p[0].startswith("rotor")]; s = 1.8
    for sd, nv in ((1, "h"), (-1, "v")):
        q, u = Q.fin_akse(sd); f = Q.fin(sd); topp = Q.b("intersection", f, trimesh.creation.box((400, 200, 40), trimesh.transformations.translation_matrix((800, sd * 126, Q.FIN["z"] + 84 * np.cos(np.radians(15)) + 6)))); topp.vertices += topp.vertex_normals * .25; P.append(["tupp_" + nv, "aksent", pk(topp, cg), L(*q), None, "hale_" + nv])
        T, B, xr = turbin(Q.VIFTE + 2, 180 / s, 30 / s, sd * Q.YG, 0.); P.append(["turbin_" + nv, "metall", pk(T, cg), None]); P.append(["rotor" if sd > 0 else "rotor_v", "metall", pk(B, cg), L(xr, sd * Q.YG, 0.)])
        P.append(["eksos_" + nv, "titan", pk(cc([rev([(748, 13.), (903, 13.), (903, 12.3), (748, 12.3), (748, 13.)], sd * Q.YG, 0), rev([(868, 23.9), (884, 22.6), (907, 19.7), (907, 17.2), (886, 17.6), (868, 17.9), (868, 23.9)], sd * Q.YG, 0)]), cg), None]); P.append(["glo_" + nv, "glo", pk(rev([(752, 0), (752, 12.2), (758, 12.2), (758, 0)], sd * Q.YG, 0, 32), cg), None])
    D.update(navn="Blackbird 2.0", deler=P, skala=s, dyser=[L(905, 148, 0), L(905, -148, 0)]); return D
def form_yf():
    D = Y.eksport(pk); cg = (Y.CG, 1.5); L = lambda x, y=0., z=1.5: [float(y), float(z - cg[1]), float(x - cg[0])]; P = [p for p in D["deler"] if p[0] not in ("kile", "vifte", "rotor")]; s = 2.5
    for p in P: p[1] = {"gra": "kull", "gul": "aksent"}.get(p[1], p[1])
    T, B, xr = turbin(376, 245 / s, 41.5 / s, 0., 1.5); P.append(["turbin", "metall", pk(T, cg), None]); P.append(["rotor", "metall", pk(B, cg), L(xr)])
    dy = Y.b("difference", Y.b("intersection", Y.stralerør(1.25), Y.g.boks(655, 0, 0, 24, 100, 60)), Y.stralerør()); P.append(["dyse", "titan", pk(dy, cg), None]); P.append(["glo_h", "glo", pk(rev([(486, 0), (486, 15), (491, 15), (491, 0)], 0, 1.5, 32), cg), None])
    for nv, legg, dekk, hf in hjulsett(HY["nese"], HY["hoved"], BY, 10., 13., 4., 7., -11., -12.): P.append(["stell_" + nv, "metall", pk(legg, cg), L(*hf), [1, 0, 0]]); P.append(["hjul_" + nv, "gummi", pk(dekk, cg), L(*hf), [1, 0, 0], "stell_" + nv])
    D.update(navn="YF-23 2.0", deler=P, skala=s, dyser=[L(660, 0, 3)]); return D
if __name__ == "__main__":
    if sys.argv[1] == "data": data(sys.argv[2])
    elif sys.argv[1] == "vekt":
        for n, j in JET.items(): print(n, vekt(j))
    else:
        for n, f in (("sr71j", form_sr), ("yf23j", form_yf)): r = f(); (UT / f"fly_{n}.json").write_text(json.dumps(r)); print(n, [(q[0], len(q[2][1]) * 3 // 4 // 6) for q in r["deler"]], (UT / f"fly_{n}.json").stat().st_size)
