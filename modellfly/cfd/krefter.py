"""Krefter med viften i drift. Skiller viftens skyv (bruttostråle minus innbremsing av inntaksluft) fra luftkreftene på flyet.
python krefter.py <case> ... -> CL, CD, Cm om XREF, og for halv modell sidekraft og moment fra den ene siden (til ror)."""
import sys, re, json, numpy as np; from pathlib import Path; from functools import lru_cache
from run_cfd import d, luft, fart, SK, seig
from forces import body, scal, vec, field
XREF = {"k": .358, "y": .372, "s": .585 * .7}; INN = {"k": (.250, .047, -.0105), "y": (.272, .047, -.011), "s": (.7 * .53, .7 * .148, 0.)}; INN2 = (.307, .047, -.011)   # yf2: inntaket flyttet bakover
def ref(n):
    if n[0] == "y": import yf23; return yf23.planform()
    if n[0] == "s": import sr71; q = sr71.planform(); return dict(S=q["S"] * .49, b=q["b"] * .7, MAC=q["MAC"] * .7)
    d.sett(**d.KAND["k11"][0]); return d.planform()
@lru_cache(3)
def geom(mesh):
    m = Path(mesh); pts = vec(body((m / "points").read_text())[1]).reshape(-1, 3); t = (m / "boundary").read_text(); L = [l for l in body((m / "faces").read_text())[1].split("\n") if l.strip()]; own = scal(m / "owner"); nb = scal(m / "neighbour"); G = {}
    for nv in ("fly", "skrog", "innt", "sug", "dyse"):
        b = re.search(r"\b%s\s*\{[^}]*?nFaces\s+(\d+);\s*startFace\s+(\d+);" % nv, t)
        if not b: continue
        nf, sf = int(b[1]), int(b[2]); C = np.zeros((nf, 3)); A = np.zeros((nf, 3))
        for i, l in enumerate(L[sf:sf + nf]):
            q = pts[np.array(l[l.index("(") + 1:l.index(")")].split(), int)]; c0 = q.mean(0); r = np.roll(q, -1, 0); a = .5 * np.cross(q - c0, r - c0); w = np.linalg.norm(a, axis=1); A[i] = a.sum(0); C[i] = ((q + r + c0) / 3 * w[:, None]).sum(0) / w.sum()
        G[nv] = [sf, nf, C, A, own[sf:sf + nf]]
    alle = np.unique(np.concatenate([g[4] for g in G.values()])); idx = np.full(own.max() + 1, -1); idx[alle] = np.arange(len(alle)); s = np.zeros((len(alle), 3)); n = np.zeros(len(alle))
    for arr in (own, nb):
        for k in np.nonzero(idx[arr] >= 0)[0]: l = L[k]; j = idx[arr[k]]; s[j] += pts[np.array(l[l.index("(") + 1:l.index(")")].split(), int)].mean(0); n[j] += 1
    for g in G.values(): g.append((s / n[:, None])[idx[g[4]]])
    return G
def rand(p, nv, nf):
    t = p.read_text(); t = t[t.index("boundaryField"):]; t = t[re.search(r"\b%s\b" % nv, t).start():]; t = t[:t.index("}")]; m = re.search(r"value\s+nonuniform List<scalar>\s*(\d+)\s*\(", t); return np.array(t[m.end():t.index(")", m.end())].split(), float) if m else np.zeros(nf)
def krefter(case, tm):
    case = Path(case); V = fart(case.name); al = np.radians(float(re.search(r"_a([-\d.]+)$", case.name)[1])); G = geom(str((case / "constant/polyMesh").resolve())); T = case / str(tm); P = ref(case.name); p_ = field(T / "p", 1)[:, 0]; U_ = field(T / "U", 3)
    ym = re.search(r"y(\d+)_a", case.name); xr = np.array([XREF[case.name[0]], 0, .0015]); F = np.zeros(3); M = np.zeros(3); drift = "sug" in G; gass = luft(case.name); Fv_ = 0.; Q = Qd = 0.
    be = np.radians(float(ym[1])) if ym else 0.; R = np.array([[np.cos(be), -np.sin(be), 0], [np.sin(be), np.cos(be), 0], [0, 0, 1.]])   # nettet er dreid -beta om z i (0,345, 0); R fører til flyakser
    x0 = np.array([.345, 0, 0]); ak = lambda q: (q - x0) @ R.T + x0
    for nv, (sf, nf, C, A, oc, cc) in G.items():
        p = p_[oc]; a = np.linalg.norm(A, axis=1); n = A / a[:, None]; f = p[:, None] * A
        if nv in ("sug", "dyse"):
            u = np.array([gass[nv == "dyse"], 0, 0]); f = f + u[None] * (A @ u)[:, None]; Q += float((A @ u).sum()) if nv == "sug" else 0; Qd -= float((A @ u).sum()) if nv == "dyse" else 0   # luft inn og ut hver for seg: jetstrålen regnes kald og har mer luft enn inntaket
        else:
            U = U_[oc]; nut = rand(T / "nut", nv, nf); h = np.abs(((C - cc) * n).sum(1)); Ut = U - (U * n).sum(1)[:, None] * n; fv = (seig(case.name) + nut)[:, None] * Ut / h[:, None] * a[:, None]; f = f + fv; Fv_ += fv.sum(0)
        F += f.sum(0); M += np.cross(C - (np.linalg.inv(R) @ (xr - x0) + x0), f).sum(0)
    F = R @ F; M = R @ M; hv = 1 if ym else 2; q = .5 * V**2 * P["S"] / hv; vf = R @ np.array([np.cos(al), 0, np.sin(al)])
    if drift:   # trekk ut stråle og innbremsing: Q er volumstrøm gjennom inntakene i modellen
        Gd = G["dyse"]; ad = np.abs(Gd[3][:, 0]).sum(); cd = (Gd[2] * np.abs(Gd[3][:, :1])).sum(0) / ad; cd = ak(cd) if ym else cd * [1, 0, 1]; Vj = gass[1]; Fj = np.array([-Qd * Vj, 0, 0]) if not ym else -Qd * Vj * (R @ [1, 0, 0])
        Fr = Q * V * vf; ip = np.array(INN2 if case.name.startswith('yf2') else INN[case.name[0]]) * ([1, 0, 1] if ym else [1, 1, 1]); F = F - Fj - Fr; M = M - np.cross(cd - xr, Fj) - np.cross(ip - xr, Fr)
    L = np.array([-np.sin(al), 0, np.cos(al)]); D = np.array([np.cos(al) * np.cos(be), vf[1], np.sin(al)]); S = lambda v: round(float(v), 5)
    r = dict(CL=S(F @ L / q), CD=S(F @ D / q), CX=S(F[0] / q), CZ=S(F[2] / q), Cm=S(M[1] / q / P["MAC"]), CDv=S(R @ Fv_ @ D / q))
    r.update(CY=S(F[1] / q), Cl=S(M[0] / q / P["b"]), Cn=S(M[2] / q / P["b"])); return r   # skråvind 5 grader fra babord: Cn > 0 og Cl < 0 er stabilt. Halv modell: krefter fra styrbord side
def snitt(c, n=3):
    c = Path(c); t = sorted(int(x.name) for x in c.iterdir() if x.name.isdigit() and x.name != "0")[-n:]; X = [krefter(c, k) for k in t]; r = {k: round(float(np.mean([x[k] for x in X])), 5) for k in X[0]}; r["sprik"] = round(max(x["Cm"] for x in X) - min(x["Cm"] for x in X), 4); return t[-1], r
if __name__ == "__main__":
    for c in sys.argv[1:]: t, r = snitt(c); print(Path(c).name, t, r, flush=True)
