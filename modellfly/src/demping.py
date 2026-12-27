"""Virvelgitter (VLM): dempingen når flyet roterer, og virkningen av ror, for begge flyene. Kontrollpunkt på 3/4 av hver celle.
Akser: x bakover, y styrbord, z opp. Skriver resultater/demping.json. Kontrolleres mot CFD for løft og nøytralpunkt."""
import sys, json, numpy as np, design_mini as d, geometry_mini as g
def flate(rot, tip, ns, nc, navn, L):   # rot/tip: (punkt i forkant, korde)
    p0, c0 = np.array(rot[0], float), rot[1]; p1, c1 = np.array(tip[0], float), tip[1]; s = .5 * (1 - np.cos(np.linspace(0, np.pi, ns + 1)))
    for a, b in zip(s[:-1], s[1:]):
        A, B = p0 + (p1 - p0) * a, p0 + (p1 - p0) * b; ca, cb = c0 + (c1 - c0) * a, c0 + (c1 - c0) * b
        for j in range(nc):
            q = lambda P, c, f: P + [c * (j + f) / nc, 0, 0]
            L.append((q(A, ca, .25), q(B, cb, .25), (q(A, ca, .75) + q(B, cb, .75)) / 2, np.cross(q(B, cb, .5) - q(A, ca, .5), [-1., 0, 0]), navn, (j + .5) / nc, (ca + cb) / 2))
def stripe(xle, xte, y, nc, sd, navn, L):   # kropp og vinge som én flate i z = 0
    for a, b in zip(y[:-1], y[1:]):
        A, B = np.array([xle(a), sd * a, 0.]), np.array([xle(b), sd * b, 0.]); ca, cb = xte(a) - xle(a), xte(b) - xle(b)
        if sd < 0: A, B, ca, cb = B, A, cb, ca
        flate((A, ca), (B, cb), 1, nc, navn, L)
def seg(P, A, B):   # hastighet fra en rett virvel A->B i punktene P
    r1, r2 = P - A, P - B; c = np.cross(r1, r2); n1, n2 = np.linalg.norm(r1, axis=-1), np.linalg.norm(r2, axis=-1); k = (c**2).sum(-1); f = ((B - A) * (r1 / n1[..., None] - r2 / n2[..., None])).sum(-1); return c * (f / (k + (.004**2) * ((B - A)**2).sum(-1)) / 4 / np.pi)[..., None]
class Fly:
    def __init__(s, L, S, b, c, cg):
        s.A, s.B, s.C, N = (np.array([q[i] for q in L]) / (1 if i == 3 else 1e3) for i in range(4)); s.n = N / np.linalg.norm(N, axis=1)[:, None]; s.nv = np.array([q[4] for q in L]); s.f = np.array([q[5] for q in L]); s.S, s.b, s.c, s.cg = S, b, c, np.array(cg)
        P = s.C[:, None]; far = np.array([20., 0, 0]); s.V = seg(P, s.A[None], s.B[None]) + seg(P, (s.A + far)[None], s.A[None]) + seg(P, s.B[None], (s.B + far)[None]); s.M = np.einsum('ijk,ik->ij', s.V, s.n); s.Mi = np.linalg.inv(s.M)
        m = (s.A + s.B) / 2; P = m[:, None]; s.W = seg(P + 1e-9, (s.A + far)[None], s.A[None]) + seg(P + 1e-9, s.B[None], (s.B + far)[None]); np.einsum('iik->ik', s.W)[:] = 0; s.m = m
    def loes(s, al=0., be=0., p=0., q=0., r=0., ror=None):   # p, q, r som pb/2V, qc/2V, rb/2V (standard fortegn: styrbord ned, nese opp, nese til styrbord)
        v = np.array([np.cos(al) * np.cos(be), -np.sin(be), np.sin(al) * np.cos(be)]); om = np.array([-p * 2 / s.b, q * 2 / s.c, -r * 2 / s.b])   # rotasjonsvektor i x bak, y styrbord, z opp
        lok = lambda P: v - np.cross(om, P - s.cg); n = s.n.copy()
        if ror:
            for nv, fmin, vink in ror: k = (s.nv == nv) & (s.f > fmin); a = np.radians(vink); n[k] = n[k] * np.cos(a) + np.array([1., 0, 0]) * np.sin(a)
        G = s.Mi @ -(lok(s.C) * n).sum(1); u = lok(s.m) + np.einsum('ijk,j->ik', s.W, G); F = np.cross(u, s.B - s.A) * G[:, None]; M = np.cross(s.m - s.cg, F).sum(0); F = F.sum(0) * 2 / s.S; M = M * 2 / s.S
        return dict(CL=F[2] * np.cos(al) - F[0] * np.sin(al), CY=F[1], Cl=-M[0] / s.b, Cm=M[1] / s.c, Cn=-M[2] / s.b)
def korp():
    d.sett(**d.KAND["k11"][0]); L = []; pf = d.planform(); xl = np.vectorize(lambda y: max(float(np.interp(y, d.y_kant(np.linspace(0, d.X_TE, 4000)), np.linspace(0, d.X_TE, 4000))), 45.)); f = d.FLAPERON; y = np.unique(np.r_[np.linspace(0, f["y0"], 5), np.linspace(f["y0"], f["y1"], 10), np.linspace(f["y1"], 219.5, 4)])
    h = d.HALE; F = d.FINNE; a = np.radians(30.)
    for sd in (1, -1):
        stripe(xl, lambda y: d.X_TE, y, 10, sd, "vh" if sd > 0 else "vv", L); t = h["x_le"] + (h["y1"] - h["y0"]) * g.tan(h["sweep"]); P = [([h["x_le"], sd * h["y0"], 1.5], h["cr"]), ([t, sd * h["y1"], 1.5], h["ct"])]; flate(*(P if sd > 0 else P[::-1]), 6, 4, "hh" if sd > 0 else "hv", L)
        import innlop_varianter as v; m = v.fin[0 if sd > 0 else 1]; q = m.vertices; top = q[q[:, 2] > q[:, 2].max() - 1]; bun = q[q[:, 2] < q[:, 2].min() + 1]; P = [([bun[:, 0].min(), bun[:, 1].mean(), bun[:, 2].mean()], np.ptp(bun[:, 0])), ([top[:, 0].min(), top[:, 1].mean(), top[:, 2].mean()], np.ptp(top[:, 0]))]; flate(*(P if sd > 0 else P[::-1]), 6, 4, "fh" if sd > 0 else "fv", L)
    return Fly(L, pf["S"], pf["b"], pf["MAC"], (.358, 0, .0015)), dict(flap=(("vh", 1 - f["chord"] / 200.), ("vv", 1 - f["chord"] / 200.)), hale=(("hh", 0.), ("hv", 0.)))
def yf():
    import yf23 as Y; L = []; pf = Y.planform(); x = np.linspace(0, Y.TIP, 5000); xl = lambda y: float(np.interp(y, Y.bredde(x), x)); xt = lambda y: float(Y.x_te(y)); xi = lambda y: Y.XEND; f = Y.FLAP; y = np.unique(np.r_[np.linspace(40, f["y0"], 3), np.linspace(f["y0"], f["y1"], 10), np.linspace(f["y1"], 219.5, 4)])
    for sd in (1, -1):
        stripe(xl, xi, np.linspace(0, 40, 4), 14, sd, "kh" if sd > 0 else "kv", L); stripe(xl, xt, y, 10, sd, "vh" if sd > 0 else "vv", L); p0, u = Y.akse(sd); h = Y.HALE; A = np.array([h["x_le"], sd * h["y"], h["z"]]); B = A + u * h["l"] + [h["l"] * Y.T, 0, 0]; P = [(A, h["cr"]), (B, h["ct"])]; flate(*(P if sd > 0 else P[::-1]), 8, 5, "hh" if sd > 0 else "hv", L)
    return Fly(L, pf["S"], pf["b"], pf["MAC"], (Y.CG / 1e3, 0, .0015)), dict(flap=(("vh", .78), ("vv", .78)), hale=(("hh", 0.), ("hv", 0.)))
def sr():
    import sr71 as Y; L = []; pf = Y.planform(); x = np.linspace(0, Y.XTT, 6000); w = Y.bredde(x); xl = lambda y: float(np.interp(y, np.maximum.accumulate(w), x)) if y > .6 else 4.; xt = lambda y: float(Y.x_te(y)); y = np.unique(np.r_[np.linspace(0, 27, 4), np.linspace(27, 33, 2), np.linspace(33, 117, 8), np.linspace(117, 179, 5), np.linspace(179, 243, 6), np.linspace(243, 256, 2)])
    for sd in (1, -1):
        for a, b in zip(y[:-1], y[1:]): m = (a + b) / 2; stripe(xl, (lambda y: 985.) if m < 27 else xt, [a, b], 12, sd, ("eh" if sd > 0 else "ev") if 33 < m < 117 or 179 < m < 243 else "k", L)
        h = Y.FIN; p1, u = Y.fin_akse(sd); A = np.array([h["x"], sd * Y.YG, h["z"]]); B = A + u * h["h"] + [h["h"] * np.tan(np.radians(h["sveip"])), 0, 0]; P = [(A, h["cr"]), (B, h["ct"])]; flate(*(P if sd > 0 else P[::-1]), 6, 5, "hh" if sd > 0 else "hv", L); C = np.array([Y.XLIP, sd * Y.YG, -26.]); P = [(C, 380.), (C + [0, 0, 51.], 380.)]; flate(*(P if sd > 0 else P[::-1]), 2, 6, "gon", L)   # gondolene bidrar med sideflate
    return Fly(L, pf["S"], pf["b"], pf["MAC"], (Y.CG / 1e3, 0, .001)), dict(flap=(("eh", .83), ("ev", .83)), hale=(("hh", 0.), ("hv", 0.)))
if __name__ == "__main__":
    ut = {}
    for nv, lag in (("korp", korp), ("yf23", yf), ("sr71", sr)):
        F, R = lag(); r = {}; e = 1e-3; k0 = F.loes(np.radians(4)); D = lambda **kw: {k: (F.loes(np.radians(4) + kw.get("al", 0), **{a: b for a, b in kw.items() if a != "al"})[k] - k0[k]) for k in k0}
        dr = np.radians(1.); r["alfa"] = {k: v / e for k, v in D(al=e).items()}
        for a in ("be", "p", "q", "r"): r[a] = {k: v / e for k, v in D(**{a: e}).items()}
        (fh, m1), (fv, _) = R["flap"]; (hh, m2), (hv, _) = R["hale"]
        r["flaps"] = {k: v / dr for k, v in D(ror=[(fh, m1, 1.), (fv, m1, 1.)]).items()}; r["balanse"] = {k: v / dr for k, v in D(ror=[(fh, m1, -1.), (fv, m1, 1.)]).items()}; r["hale"] = {k: v / dr for k, v in D(ror=[(hh, m2, 1.), (hv, m2, 1.)]).items()}; r["hale_ulik"] = {k: v / dr for k, v in D(ror=[(hh, m2, 1.), (hv, m2, -1.)]).items()}
        ut[nv] = {a: {k: round(float(v), 4) for k, v in b.items()} for a, b in r.items()}; print(nv, "celler", len(F.C), "S %.4f MAC %.3f" % (F.S, F.c), "NP bak CG: %.0f mm" % (-r["alfa"]["Cm"] / r["alfa"]["CL"] * F.c * 1e3)); [print("  ", a, b) for a, b in ut[nv].items()]
    (g.UT / "resultater/demping.json").write_text(json.dumps(ut, indent=1))
