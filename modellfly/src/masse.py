"""Vekt, tyngdepunkt og treghet for begge flyene, til simulatoren. KORP mini: slicede vekter. YF-23: slicede vekter."""
import sys, json, numpy as np, trimesh, geometry_mini as g; sys.path.insert(0, str(g.UT / "styrke")); import balanse as bl, printdeler as p
def tensor(m, X, c):   # masser i kg, punkter i m
    r = X - c; return sum(q * (v @ v * np.eye(3) - np.outer(v, v)) for q, v in zip(m, r))
def flater(D, w):   # hver del som tynt skall med oppgitt vekt
    M, X = [], []
    for k, m in D.items():
        a = m.area_faces; i = np.argsort(m.triangles_center[:, 0]); C = m.triangles_center[i]; a = a[i]; n = max(1, len(a) // 200)
        for q in np.array_split(np.arange(len(a)), min(200, len(a))): M.append(w[k] * a[q].sum() / a.sum()); X.append((C[q] * a[q][:, None]).sum(0) / a[q].sum()); 
        # spredning i y og z innen hver bunt tas med som to punkter
    return M, X
def tregh(D, w, P):
    M, X = [], []
    for k, m in D.items():
        a = m.area_faces / m.area * w[k]; M += list(a); X += list(m.triangles_center)
    M += [q[1] for q in P]; X += [q[2] for q in P]; M = np.array(M) / 1e3; X = np.array(X, float) / 1e3; c = (M[:, None] * X).sum(0) / M.sum(); r = X - c; I = (M * (r**2).sum(1)).sum() * np.eye(3) - np.einsum('i,ij,ik->jk', M, r, r); return M.sum(), c, I
def ut(n, m, c, I): print(n, "%.1f g, tyngdepunkt x %.1f z %.1f mm, rulle %.2e nikke %.2e gire %.2e kryss %.1e kgm2" % (m * 1e3, c[0] * 1e3, c[2] * 1e3, I[0, 0], I[1, 1], I[2, 2], I[0, 2])); return dict(m=round(float(m), 5), cg=[round(float(q), 5) for q in c], Ixx=float("%.4g" % I[0, 0]), Iyy=float("%.4g" % I[1, 1]), Izz=float("%.4g" % I[2, 2]), Ixz=float("%.4g" % I[0, 2]))
if __name__ == "__main__":
    R = {}; W = {k: v[1] for k, v in json.loads((g.UT / "styrke/vekt.json").read_text()).items()}; D, _ = p.lag(); D = {k: D[k] for k in W}
    for bat in ("350", "500"):
        mt, xb, xr, *_ = bl.regn(bat=bat); mb = bl.BAT[bat][0]; P = [("rør", 2.2, (452, 95, 1.5)), ("rør", 2.2, (452, -95, 1.5)), ("stag", 1.6, (540, 0, 24)), ("lim", 6, (400, 0, 1)), ("vifte", 14, (392, 0, 1.5)), ("servo", 3.9, (435, 47, 0)), ("servo", 3.9, (435, -47, 0)), ("servo", 3.9, (470, 0, 22)), ("gyro", 13, (169, 0, 5)), ("kabler", 8, (225, 0, 5)), ("regulator", 11, (xr, 0, -6.6)), ("batteri", mb, (xb, 0, 0))]
        R["korp" + ("" if bat == "350" else "_500")] = ut("KORP mini " + bat, *tregh(D, W, P))
    import yf23 as Y; s = Y.skall(); H = [Y.hale(1), Y.hale(-1)]; An = sum(m.area for k, m in D.items() if not k.startswith(("p_", "t_", "kile"))); gk = sum(v for k, v in W.items() if not k.startswith(("p_", "t_", "kile"))) / An
    # YF-23 med slicet vekt pr. del (printdeler_yf23.py og styrke/slice.py 2 yf23)
    import printdeler_yf23 as py; Wy = {k: v[1] for k, v in json.loads((g.UT / "styrke/vekt_yf23.json").read_text()).items()}; Dy, _ = py.lag(); Dy = {k: Dy[k] for k in Wy}; print("YF-23 printede deler %.1f g" % sum(Wy.values()))
    P = [("rør", 2.2, (445, 95, 1.5)), ("rør", 2.2, (445, -95, 1.5)), ("tapper", 1.2, (430, 0, 1)), ("lim", 6, (400, 0, 1)), ("vifte", 14, (457, 0, 1.5)), ("flapservo", 3.9, (490, 73, 1)), ("flapservo", 3.9, (490, -73, 1)), ("haleservo", 3.9, (399, 48, 1)), ("haleservo", 3.9, (399, -48, 1)), ("støtstenger", 1.6, (495, 0, -6)), ("aksling", .9, (586, 0, 10)), ("gyro", 10, (118, 0, 0)), ("mottaker", 3, (150, 0, 0)), ("kabler", 10, (250, 0, 5)), ("regulator", 11, (70, 0, 0))]
    m0, c0, _ = tregh(Dy, Wy, P)
    for maal in (float(sys.argv[1]) if len(sys.argv) > 1 else Y.CG,):
        for mb, nv in ((31, "350"), (47, "500")): xb = ((m0 * 1e3 + mb) * maal - m0 * 1e3 * c0[0] * 1e3) / mb; print("YF %s mAh må stå på x = %.0f (midten kan stå fra 160 til 330)" % (nv, xb))
        R["yf23"] = ut("YF-23 500", *tregh(Dy, Wy, P + [("batteri", 47, (xb, 0, 0))]))   # 500 mAh: tyngre batteri langt fram gir tyngdepunktet som trengs
    # Blackbird: 0,8 mm vegg i lett PLA (60 prosent mer enn KORP mini pr. cm2), to 40 mm vifter, 3S 2200 mAh, elektrisk understell
    import sr71 as Q; Ds = dict(skall=Q.skall(), fh=Q.fin(1), fv=Q.fin(-1)); gs = gk * 1.6; Ws = {k: m.area * gs for k, m in Ds.items()}; print("Blackbird trykte deler %.0f g" % sum(Ws.values())); v2 = lambda n, w, x, y, z: [(n, w, (x, y, z)), (n, w, (x, -y, z))]
    P = v2("vifte", 40, 652, 148, 0) + v2("regulator", 20, 600, 60, 0) + v2("elevonservo", 9, 770, 75, 0) + v2("ytre servo", 5, 790, 200, 2) + v2("finneservo", 5, 800, 140, 18) + v2("hjul bak", 26, 612, 78, -38) + [("hjul foran", 20, (235, 0, -30)), ("vingebjelke", 16, (700, 0, 0)), ("langsgående rør", 14, (480, 0, 0)), ("mottaker og gyro", 18, (420, 0, 4)), ("kabler", 26, (560, 0, 0)), ("lim og skruer", 20, (600, 0, 0))]
    m0, c0, _ = tregh(Ds, Ws, P); mb = 172.; xb = ((m0 * 1e3 + mb) * Q.CG - m0 * 1e3 * c0[0] * 1e3) / mb; print("Blackbird uten batteri %.0f g på x = %.0f, batteri må stå på x = %.0f (kan stå fra 190 til 480)" % (m0 * 1e3, c0[0] * 1e3, xb)); R["sr71"] = ut("Blackbird", *tregh(Ds, Ws, P + [("batteri", mb, (xb, 0, 0))]))
    (g.UT / "resultater/masse.json").write_text(json.dumps(R, indent=1))
