"""Krasj og hard landing: (a) neselast gjennom midtkroppen, (b) haleslag på bakkroppen, (c) energiregnskap for ofrenesen. python krasj.py [a|b|c]"""
import sys, numpy as np, vinge as v, skallfem, geometry_mini as g, design_mini as d
from vinge import W, XF, XS, XH, MAT
def tall(m, r, navn): i = [k for k, e in enumerate(m.el) if e[0] in navn]; return "strekk %.1f trykk %.1f MPa (99 %%)" % (np.nanpercentile(r["strekk"][i], 99), np.nanpercentile(r["mtrykk"][i], 99))
def nese(navn, F=170., t=.45, kjol=None, luke=True, spant=True, lem=0., **kw):
    """Kraften F tas inn i spantet på x=150 og bæres til bakstegen (fast på x=505): strengt, siden massen egentlig bremser underveis."""
    m, O, U = v.bygg(t=t, luke=luke and not lem, **kw); nj = int(np.argmax([m.X[O[0, j] - 1][0] > XF + 1 for j in range(O.shape[1])])); f = np.arange(0, nj - (nj - 1) % 2)
    if lem: m.sk[0] = (m.sk[0][0], [e for e in m.sk[0][1] if not (lambda c: 175 < c[0] < 330 and c[1] < 21)(np.mean([m.X[q - 1] for q in e[:4]], 0))], *m.sk[0][2:])
    if spant: m.flate(np.array([O[0, f], [m.node(("s", j), (m.X[O[0, j] - 1] + m.X[U[0, j] - 1]) / 2) for j in f], U[0, f]]), 1.5, "PETG", "SPANT")
    m.fast = [(n, ds) for n, ds in m.fast if ds != (1,) and ds != (3,)]; m.fast += [(q, (1, 3)) for G in (O, U) for q in G[-1]]
    if kjol: m.ror([U[i, 0] for i in range(0, 45)], *kjol, "KARBON", "KJOL")
    P = [q for j in f for q in (O[0, j], U[0, j])]
    if kjol: m.kraft(U[0, 0], (F / 4, 0, 0)); [m.kraft(q, (F / 4 / len(P), 0, 0)) for q in P]   # halv modell: F/2, halvparten rett i kjølrøret via spantet
    else: [m.kraft(q, (F / 2 / len(P), 0, 0)) for q in P]
    r = m.kjor(W / ("fem/n_" + "".join(c for c in navn if c.isalnum() and c.isascii())), {**MAT, "PETG": (1800., .38)}, 8); print(f"nese  {navn:34s} {F:.0f} N: {tall(m, r, ('OVER', 'UNDER'))}, sammentrykking {np.nanmax(r['U'][O[0, f] - 1, 0]):.2f} mm, knekkfaktor", np.round(r["knekk"][:2], 2), "støyformer", r["stoy"], flush=True)
def hale(navn, F=15., t=.45, tk=0., stag=None):
    """Bakkroppen som rør fra vingens bakkant, kraft F oppover under dysen. tk = kanalvegg innvendig, stag = karbonrør i hver side"""
    m = skallfem.Modell(); X = np.linspace(505, 646, 37); nt = 48; s = [(475, 30, 21, 18), (525, 37, 27.2, 23.3), (560, 40, 26.5, 23), (605, 37, 23.5, 20.5), (646, 31, 20.5, 17.8)]; s = np.array(s, float); q = lambda k, x: np.interp(x, s[:, 0], s[:, k]); a = np.linspace(0, 2 * np.pi, nt, endpoint=False)
    G = [[m.node(("y", i, j % nt), (x, q(1, x) * np.cos(a[j % nt]), (q(2, x) if np.sin(a[j % nt]) > 0 else q(3, x)) * np.sin(a[j % nt]))) for j in range(nt + 1)] for i, x in enumerate(X)]; m.flate(G, t, "LW", "BAK")
    if tk:
        rk = np.interp(X, [505, 645], [17.2, 16.4]); K = [[m.node(("i", i, j % nt), (x, rk[i] * np.cos(a[j % nt]), 1.5 + rk[i] * np.sin(a[j % nt]))) for j in range(nt + 1)] for i, x in enumerate(X)]; m.flate(K, tk, "LW", "KANAL")
        for i in range(0, 37, 12): M_ = [m.node(("im", i, j % nt), (m.X[G[i][j] - 1] + m.X[K[i][j] - 1]) / 2) for j in range(nt + 1)]; m.flate([G[i], M_, K[i]], .9, "LW", "RING%d" % i)
    if stag: [m.ror([G[i][j] for i in range(37)], *stag, "KARBON", "STAG%d" % j) for j in (0, nt // 2)]
    m.fast += [(n, (1, 2, 3)) for n in set(G[0])] + ([(n, (1, 2, 3)) for n in set(K[0])] if tk else []); P = [j for j in range(nt) if np.sin(a[j]) < -.5]; [m.kraft(G[-1][j], (0, 0, F / len(P))) for j in P]
    m.flate(np.array([[G[-1][j] for j in range(nt + 1)], [m.node(("e", j % nt), m.X[G[-1][j] - 1] * [1, .9, .9]) for j in range(nt + 1)], [m.node(("f", j % nt), m.X[G[-1][j] - 1] * [1, .8, .8]) for j in range(nt + 1)]]), 2., "LW", "ENDERING")
    r = m.kjor(W / ("fem/h_" + "".join(c for c in navn if c.isalnum() and c.isascii())), MAT, 6); print(f"hale  {navn:34s} {F:.0f} N: {tall(m, r, ('BAK',))}, ned {np.nanmax(r['U'][:, 2]):.1f} mm, knekkfaktor", np.round(r["knekk"][:2], 2), "støyformer", r["stoy"], flush=True)
def buk(navn, F=34., kile=False, **kw):
    """Hard buklanding, 14 g: F oppover i slitesålen (x 170-410), motvekt fra vinger, batteri og resten av massen. Halv modell."""
    m, O, U = v.bygg(boks=.45, spant=(8, 16, 24, 32), kanal=.45, **kw); br = {q for _, E, *_ in m.sk for e in E for q in e}; X = lambda q: m.X[q - 1]
    m.fast = [(n, ds) for n, ds in m.fast if ds not in ((3,), (1,))]; kj = [q for q in U[:, 0] if q in br and 170 < X(q)[0] < 410]; kj = [q for q in U.ravel() if q in br and 190 < X(q)[0] < 385 and 6 < X(q)[1] < 12.5] if kile else kj; [m.kraft(q, (0, 0, F / 2 / len(kj))) for q in kj]
    ba = [q for q in U.ravel() if q in br and 236 < X(q)[0] < 298 and 4 < X(q)[1] < 21]; an = [q for q in U[::2, ::2].ravel() if q in br]; fb = .2 * F / 2; [m.kraft(q, (0, 0, -fb / len(ba))) for q in ba]; [m.kraft(q, (0, 0, -(F / 2 - fb) / len(an))) for q in an]
    m.fast += [(U[44, 0], (1, 3)), (U[4, 0], (3,))]; r = m.kjor(W / ("fem/b_" + navn), MAT, 8); print(f"buk   {navn:8s} {F:.0f} N: {tall(m, r, ('OVER', 'UNDER'))}, knekkfaktor", np.round(r["knekk"][:2], 2), "støyformer", r["stoy"], flush=True)
def energi(M=.240):
    """Ofrenese x 45-140: foldekraft for tynt skall (Alexander: 6 s t^1,5 D^0,5) pluss skummende fyll (Gibson-Ashby 0,3 s rho^1,5). Usikkert +-50 %."""
    x = np.linspace(50, 140, 200); xo = np.interp(x, *(lambda g_: (g_ + 45 * (1 - g_ / 238)**2, g_))(np.linspace(0, 238, 500))); u, l = g.halve(xo, np.zeros(200)); b = d.y_kant(xo); A = np.pi / 4 * 2 * b * (u + l); D = np.sqrt(4 * A / np.pi)
    for t, fy in ((.40, .02), (.40, .08), (.45, .05)):
        F = 6 * 10 * t**1.5 * D**.5 + 10 * .3 * fy**1.5 * A; E = np.r_[0, np.cumsum((F[1:] + F[:-1]) / 2 * np.diff(x))] / 1e3; fm = np.maximum.accumulate(F)
        print(f"nese skall {t} fyll {fy:.0%}: opptak maks {E[-1] * .7:.1f} J (70 % slag), kraft {F[0]:.0f}-{F[-1]:.0f} N;", "; ".join(f"{V} m/s: {.5 * M * V * V:.1f} J, " + (f"{np.interp(.5 * M * V * V, E * .7, x - 50) :.0f} mm, topp {np.interp(.5 * M * V * V, E * .7, fm) / M / 9.81:.0f} g" if .5 * M * V * V < E[-1] * .7 else "mer enn nesen tar") for V in (3, 6, 8, 10, 13, 17)))
if __name__ == "__main__":
    q = sys.argv[1:] or ["a", "b", "c"]
    if q[0] == "x":
        k = sys.argv[2]; e = dict(innl="eksakt", kappe=k, tk=float(sys.argv[4]) if len(sys.argv) > 4 else None, stiv=0., kant=float(sys.argv[5]) if len(sys.argv) > 5 else 0.); f = dict(boks=.45, spant=(8, 16, 24, 32), kanal=.45)
        if sys.argv[3] == "n": nese("eksakt " + "".join(sys.argv[2:]).replace(".", "") + " ", F=236., **f, **e)
        if sys.argv[3] == "b": buk(k + "x", kile=k != "under", **e)
        if sys.argv[3] == "v": v.VAR = {"valgt " + k: dict(t=.4, tr=.4, **f, **e)}; W_ = v.W; v.W = W_ / "fem" / k; (v.W / "fem").mkdir(parents=True, exist_ok=True); v.trykk.cache_clear(); import shutil; shutil.copy(W_ / "fem/trykk20.npz", v.W / "fem/trykk20.npz"); v.kjor("valgt " + k)
        sys.exit()
    if "a" in q: sp = (8, 16, 24, 32); K = dict(A=("skall 0,45", {}), B=("B: + batteriboks 0,45", dict(boks=.45)), C=("C: + spant", dict(boks=.45, spant=sp)), D=("D: + rør 4/3 i kjølen", dict(boks=.45, spant=sp, kjol=(2., 1.5))), E=("E: som C, vegger 0,9", dict(boks=.9, spant=sp)), G=("G: som C + kanalvegger", dict(boks=.45, spant=sp, kanal=.45)), H=("H: som G + kjølrør 4/3", dict(boks=.45, spant=sp, kanal=.45, kjol=(2., 1.5))), I=("I: som G, alt 0,6", dict(boks=.6, spant=sp, kanal=.6, t=.6)), P=("P: innløp under (dagens)", dict(boks=.45, spant=sp, kanal=.45)), Q=("Q: innløp på toppen", dict(boks=.45, spant=sp, kanal=.45, innl="over")), F=("F: som E, skall 0,6", dict(boks=.9, spant=sp, t=.6))); [nese(K[k][0], F=236., **K[k][1]) for k in (sys.argv[2] if len(sys.argv) > 2 else "ABCDEF")]
    if "v" in q: k = sys.argv[2]; nese("innløp " + k, F=236., boks=.45, spant=(8, 16, 24, 32), kanal=.45, innl=k); buk(k, innl=k); buk(k + '_kile', kile=True, innl=k)
    if "b" in q: hale("skall 0,45"); hale("skall 0,45 + kanalvegg 0,45", tk=.45); hale("skall 0,9", t=.9); hale("skall 0,45 + to 3/2-rør", stag=(1.5, 1.))
    if "c" in q: energi()
