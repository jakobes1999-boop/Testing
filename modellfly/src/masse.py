"""Vekt, tyngdepunkt og treghet for begge flyene, til simulatoren. KORP mini: slicede vekter. YF-23: samme gram pr. cm2 som KORP mini."""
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
        mt, xb, xr, *_ = bl.regn(bat=bat); mb = bl.BAT[bat][0]; P = [("rør", 2.2, (452, 95, 1.5)), ("rør", 2.2, (452, -95, 1.5)), ("stag", 1.6, (540, 0, 24)), ("lim", 6, (400, 0, 1)), ("vifte", 14, (392, 0, 1.5)), ("servo", 3.5, (438, 47, 0)), ("servo", 3.5, (438, -47, 0)), ("servo", 3.5, (470, 0, 22)), ("gyro", 13, (169, 0, 5)), ("kabler", 8, (225, 0, 5)), ("regulator", 11, (xr, 0, -6.6)), ("batteri", mb, (xb, 0, 0))]
        R["korp" + ("" if bat == "350" else "_500")] = ut("KORP mini " + bat, *tregh(D, W, P))
    import yf23 as Y; s = Y.skall(); H = [Y.hale(1), Y.hale(-1)]; An = sum(m.area for k, m in D.items() if not k.startswith(("p_", "t_", "kile"))); gk = sum(v for k, v in W.items() if not k.startswith(("p_", "t_", "kile"))) / An
    # KORP har med skjøter, batteriboks og hengselvegger i flaten; YF får 12 prosent ekstra flate for det samme
    Dy = dict(skall=s, hh=H[0], hv=H[1], kile=Y.kile()); Wy = dict(skall=s.area * 1.12 * gk, hh=H[0].area * gk, hv=H[1].area * gk, kile=4.2); print("YF trykte deler: skall %.1f, hale %.1f g" % (Wy["skall"], 2 * Wy["hh"]), "KORP trykt %.1f" % sum(W.values()))
    P = [("rør", 2.2, (445, 95, 1.5)), ("rør", 2.2, (445, -95, 1.5)), ("stag", 1.2, (530, 0, 5)), ("lim", 6, (400, 0, 1)), ("spant", 5.7, (432, 0, 1)), ("vifte", 14, (457, 0, 1.5)), ("flapservo", 7, (490, 0, 14)), ("haleservo", 3.5, (400, 48, 1)), ("haleservo", 3.5, (400, -48, 1)), ("støtstenger", 1.6, (495, 0, -6)), ("aksling og lager", 1.5, (586, 0, 10)), ("gyro og mottaker", 13, (115, 0, 0)), ("kabler", 11, (250, 0, 5)), ("regulator", 11, (62, 0, 0))]
    m0, c0, _ = tregh(Dy, Wy, P)
    for maal in (float(sys.argv[1]) if len(sys.argv) > 1 else Y.CG,):
        xb = ((m0 * 1e3 + 31) * maal - m0 * 1e3 * c0[0] * 1e3) / 31; print("YF batteri må stå på x = %.0f (batteriet er 42 mm langt, midten kan stå fra 150 til 330)" % xb); R["yf23"] = ut("YF-23 350", *tregh(Dy, Wy, P + [("batteri", 31, (xb, 0, 0))]))
    (g.UT / "resultater/masse.json").write_text(json.dumps(R, indent=1))
