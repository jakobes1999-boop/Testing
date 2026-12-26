"""Halv vinge og midtkropp (x 150-505, y 0-219): styrke og knekking under CFD-trykk. Bruk: python vinge.py <variant>|alle"""
import sys, numpy as np, functools; from pathlib import Path; from scipy.spatial import cKDTree
R = Path(__file__).resolve().parent.parent; sys.path[:0] = [str(R / "src"), str(R / "cfd")]; W = Path("/tmp/claude-0/s/830083750127/scratchpad")
import design_mini as d, geometry_mini as g, skallfem
d.sett(**d.KAND["k9"][0]); XF, XS, XH = 150., 452., 505.; YS = [0, 20, 50, 75, 110, 150, 190, 219]; NSEG = [2, 3, 3, 4, 4, 4, 3]
@functools.lru_cache(4)
def trykk(al):
    f = W / f"fem/trykk{al}.npz"
    if not f.exists():
        import forces as F, run_cfd as rc; c = W / f"cfdmini/k10_a{al}"; t = max(int(x.name) for x in c.iterdir() if x.name.isdigit()); sf, nf, C, A, oc, cc = F.geom(str((c / "constant/polyMesh").resolve())); np.savez(f, C=C * 1e3, F=F.field(c / str(t) / "p", 1)[oc, 0][:, None] * A * 1.225)
    z = np.load(f); return z["C"], z["F"]
def bygg(t=.45, ror=(2., 1.5), kjol=False, ribber=True, tr=.45, luke=True, boks=0., spant=(), kanal=0., innl='under', fyll=0, kappe=None, tk=None, stiv=0., kant=0.):
    m = skallfem.Modell(); jy = [0.]; rib = [0]
    for a, b, n in zip(YS[:-1], YS[1:], NSEG): jy += list(np.linspace(a, b, 2 * n + 1)[1:]); rib.append(len(jy) - 1)
    n1, n2 = 22, 4; nx = 2 * (n1 + n2); iS = 2 * n1; O, U, X = [], [], []
    for j, y in enumerate(jy):
        xl = max(XF, float(d.x_le(y))); x = np.r_[xl + (XS - xl) * np.linspace(0, 1, 2 * n1 + 1)**1.25, np.linspace(XS, XH, 2 * n2 + 1)[1:]]; u, l = g.halve(x, np.full(len(x), y)); lukk = float(d.x_le(y)) > XF; o, w = [], []
        for i in range(nx + 1):
            z = (u[i] - l[i]) / 2; o.append(m.node(("k" if lukk and i == 0 else "o", i, j), (x[i], y, z if lukk and i == 0 else u[i]))); w.append(m.node(("k" if lukk and i == 0 else "u", i, j), (x[i], y, z if lukk and i == 0 else -l[i])))
        O.append(o); U.append(w)
    O, U = np.array(O).T, np.array(U).T
    lk = lambda c: not (luke and 175 < c[0] < 330 and c[1] < 21); inn = lambda c: not ((225 < c[0] < 285 and 12 < c[1] < 42) or (338 < c[0] < 366 and 5 < c[1] < 23))
    h_ = lambda x0, x1, y0, y1: (lambda c: x0 < c[0] < x1 and y0 < c[1] < y1); IN, DØR = h_(225, 285, 12, 42), h_(338, 366, 5, 23)  # hull i skallet for hver innløpstype: (over, under)
    HO, HU = {"under": ([], [IN, DØR]), "mig": ([DØR], [IN]), "rygg": ([h_(283, 345, -1, 23)], []), "kinn": ([DØR], [h_(200, 240, 23, 49)]), "f35": ([], [h_(244, 266, 26, 49)]), "eksakt": ([], []), "side": ([DØR, h_(240, 268, 24, 46)], []), "over": ([IN, DØR], [])}[innl]; LK = h_(175, 272 if innl == "rygg" else 330, -1, 21)
    lk = lambda c: not (luke and LK(c)) and not any(q(c) for q in HO); inn = lambda c: not any(q(c) for q in HU)
    if kappe:   # nøyaktige kanalformer: skallet mangler der kanalen skjærer gjennom, og kappens yttervegg og bunn bærer utenpå
        import innlop_varianter as iv, trimesh; kn = iv.U(*getattr(iv, kappe)); i0 = inn; inn = lambda c: not kn.contains([(c[0], c[1], c[2])])[0]
        a_, b_ = (0, 0) if kappe == "under" else (rib[1], jy.index(min(jy, key=lambda q: abs(q - 66.67)))) if kappe == "f22" else (rib[1], jy.index(min(jy, key=lambda q: abs(q - 50.)))); xl0 = 262 if kappe == "f22" else 256
        I = [i for i in range(nx + 1) if xl0 < m.X[U[i, a_] - 1][0] < 380]; I = I[I[0] % 2:]; I = I[:len(I) - (len(I) + 1) % 2]; G_ = []
        for k_, i in enumerate(I if kappe != "under" else []):
            A_, B_ = m.X[U[i, a_] - 1], m.X[U[i, b_] - 1]; f = k_ / (len(I) - 1); ned = lambda w: -20. * (1 - max(0, f - .6) / .4) ; r_ = [U[i, a_]]
            for q in range(1, 8): w = q / 8; P = A_ + (B_ - A_) * w; zb = ned(w) if w < .62 else ned(w) + (B_[2] - ned(w)) * (w - .62) / .38; r_.append(m.node(("kp", i, q), (P[0], P[1], min(P[2] if f > .9 else zb, zb if f <= .9 else 0))))
            G_.append(r_ + [U[i, b_]])
        if G_: m.flate(np.array(G_), tk or t, "LW", "KAPPE")
        if stiv and G_:   # tverrspant i kappen (ramme rundt kanalen): fra bunnen og 4 mm inn, og langs skallkanten
            for k_ in range(0, len(I), 4):
                K_ = G_[k_]; c_ = np.mean([m.X[q - 1] for q in K_], 0); F1 = [K_] + [[m.node(("sp", k_, w, q), m.X[n - 1] + (c_ - m.X[n - 1]) * min(.45, w * 2.2 / max(1., np.linalg.norm(c_ - m.X[n - 1])))) for q, n in enumerate(K_)] for w in (1, 2)]; m.flate(np.array(F1), stiv, "LW", "KRAMME%d" % k_)
    m.flate(O, t, "LW", "OVER", lk); m.flate(U, t, "LW", "UNDER", inn)
    def steg(a, b, navn, tt, fra=0, behold=None):  # vegg mellom øvre og nedre linje
        mid = [m.node(("m", min(p, q), max(p, q)), (m.X[p - 1] + m.X[q - 1]) / 2) if p != q else p for p, q in zip(a, b)]
        G = np.array([a, mid, b]).T[fra:]; m.flate(G, tt, "LW", navn, behold); return mid
    sp = steg(O[iS], U[iS], "HOVEDSTEG", tr); steg(O[nx], U[nx], "BAKSTEG", tr); steg(O[iS // 2], U[iS // 2], "FORSTEG", tr, rib[2])
    if fyll: [steg(O[i], U[i], "SPANT%d" % i, tr, rib[2]) for i in fyll]
    if boks: steg(O[:, rib[1]], U[:, rib[1]], "BATTERIBOKS", boks)       # sidevegger i batterirommet, y = 20
    if kanal:  # innløpskanalens indre og ytre vegg, fra buken og halvveis opp
        for yk in ((11., 40.) if innl != 'rygg' else (23.,)):
            j = min(range(0, len(jy), 2), key=lambda q: abs(jy[q] - yk)); I = [i for i in range(nx + 1) if 215 < m.X[U[i, j] - 1][0] < 375]; I = I[I[0] % 2:]; A_, B_ = (U, O) if innl not in ('rygg', 'over', 'side') else (O, U); f_ = lambda i, w: m.node(("kv", w, i, j), m.X[A_[i, j] - 1] + (m.X[B_[i, j] - 1] - m.X[A_[i, j] - 1]) * w / 4)
            m.flate(np.array([[A_[i, j] for i in I], [f_(i, 1) for i in I], [f_(i, 2) for i in I]]), kanal, "LW", "KVEGG%d" % yk)
    if kant:   # vegger på langs i nesekanten, fra spantet foran til vingeroten
        for yk in ((40.,) if kant < 1 else (30., 40.)):
            j = min(range(0, len(jy), 2), key=lambda q: abs(jy[q] - yk)); I = [i for i in range(0 if d.x_le(jy[j]) <= XF else 2, nx + 1) if m.X[U[i, j] - 1][0] < 330]; I = I[:len(I) - (len(I) + 1) % 2]; steg(O[I, j], U[I, j], "KANT%d" % yk, .45)
    for i in spant: steg(O[i, rib[1]:rib[2] + 1], U[i, rib[1]:rib[2] + 1], "KSPANT%d" % i, boks or tr)
    if ribber:
        for k in rib[2:]: steg(O[1:, k] if k < 0 else O[:, k], U[:, k], "RIBBE%d" % k, tr, 2, None)
    if ror: k = [i for i, y in enumerate(jy) if y <= 191]; m.ror([sp[i] for i in k], *ror, "KARBON", "ROR")
    for i in range(nx + 1): m.fast += [(O[i, 0], (2, 4, 6)), (U[i, 0], (2, 4, 6))]
    m.fast += [(mm, (2, 4, 6)) for mm in (sp[0],)] + [(U[i, 0], (3,)) for i in range(nx + 1) if m.X[U[i, 0] - 1][0] > 250] + [(U[iS, 0], (1,))]
    return m, O, U
def last(m, O, U, al, V):
    C, F = trykk(al); s = (V / 8)**2; k = (C[:, 1] > .2) & (C[:, 0] > XF) & (C[:, 1] < 222) & ((C[:, 0] < XH) | ((C[:, 1] > 56) & (C[:, 0] < 556) & (np.abs(C[:, 2]) < 14)))
    br = {q for _, E, *_ in m.sk[:2] for e in E for q in e}; T = {}
    for G, sd in ((O, 1), (U, -1)):
        n = np.array([q for q in set(G.ravel()) if q in br]); t = cKDTree(np.array([m.X[q - 1] for q in n])); v = k & (np.sign(-F[:, 2]) * sd > -2) & ((C[:, 2] > np.interp(C[:, 1], [0, 45, 220], [0, 0, 3])) == (sd > 0)); c = C[v].copy(); c[:, 0] = np.minimum(c[:, 0], XH); _, q = t.query(c); a = np.zeros((len(n), 3)); np.add.at(a, q, F[v] * s)
        for i, f in zip(n, a): m.kraft(i, f); T[i] = f
    return sum(m.F.values())
MAT = {"LW": (860., .35), "KARBON": (120000., .3)}
VAR = {"uten rør og ribber": dict(ror=None, ribber=False), "uten rør": dict(ror=None), "rør 3/2": dict(ror=(1.5, 1.)), "rør 4/3": {}, "rør 4/3, skall 0,6": dict(t=.6), "valgt: rør 4/3, alt 0,40": dict(t=.4, tr=.4)}
def kjor(navn, al=20, V=17., knekk=8):
    m, O, U = bygg(**VAR[navn]); T = last(m, O, U, al, V); r = m.kjor(W / ("fem/v%d_%d" % (list(VAR).index(navn), al)), MAT, knekk); ut = r["U"][O[44, -1] - 1]
    f = {q[0]: (np.nanpercentile(r["strekk"][[i for i, e in enumerate(m.el) if e[0] == q[0]]], 99), np.nanpercentile(r["mtrykk"][[i for i, e in enumerate(m.el) if e[0] == q[0]]], 99)) for q in m.sk[:3]}
    print(f"{navn:24s} løft halv {T[2]:.1f} N, tupp {ut[2]:.1f} mm, strekk/trykk 99 %: " + ", ".join(f"{a} {b[0]:.1f}/{b[1]:.1f}" for a, b in f.items()) + " MPa, knekkfaktor", np.round(r["knekk"][:2], 2), "støyformer", r["stoy"], "elementer", len(m.el), flush=True); return m, O, U, r
if __name__ == "__main__":
    v = sys.argv[1:] or ["rør 4/3"]; [kjor(n) for n in (VAR if v == ["alle"] else v)]
