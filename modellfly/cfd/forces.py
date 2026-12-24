"""Krefter fra OpenFOAM-felt (ascii): CL, CD, Cm. Bruk: python forces.py <case> [<case> ...]"""
import sys, re, numpy as np
from pathlib import Path
from run_cfd import V, XCG, P, d
from functools import lru_cache
def body(t):  # innhold etter FoamFile-hode: antall ( ... )
    m = re.search(r"\n\s*(\d+)\s*\n?\(", t); return int(m[1]), t[m.end():t.rindex(")")]
def scal(p):
    n, b = body(p.read_text()); return np.array(b.split()[:n], int)
def vec(txt): return np.array(re.sub(r"[()]", " ", txt).split(), float)
@lru_cache(4)
def geom(mesh):
    m = Path(mesh); pts = vec(body((m / "points").read_text())[1]).reshape(-1, 3)
    b = re.search(r"\bfly\s*\{[^}]*?nFaces\s+(\d+);\s*startFace\s+(\d+);", (m / "boundary").read_text()); nf, sf = int(b[1]), int(b[2])
    lines = [l for l in body((m / "faces").read_text())[1].split("\n") if l.strip()]; F = [np.array(l[l.index("(")+1:l.index(")")].split(), int) for l in lines]
    own = scal(m / "owner"); nb = scal(m / "neighbour")
    C = np.zeros((nf, 3)); A = np.zeros((nf, 3))
    for i, f in enumerate(F[sf:sf + nf]):
        q = pts[f]; c0 = q.mean(0); r = np.roll(q, -1, 0); a = .5 * np.cross(q - c0, r - c0); w = np.linalg.norm(a, axis=1)
        A[i] = a.sum(0); C[i] = ((q + r + c0) / 3 * w[:, None]).sum(0) / w.sum()
    # cellesenter for eiercellene: snitt av flatesentre
    oc = own[sf:sf + nf]; idx = {c: i for i, c in enumerate(np.unique(oc))}; s = np.zeros((len(idx), 3)); n = np.zeros(len(idx))
    for arr, L in ((own, len(own)), (nb, len(nb))):
        for k in np.nonzero(np.isin(arr, oc))[0]:
            j = idx[arr[k]]; s[j] += pts[F[k]].mean(0); n[j] += 1
    cc = (s / n[:, None])[[idx[c] for c in oc]]
    return sf, nf, C, A, oc, cc
def field(p, kind):
    t = p.read_text(); i = t.index("internalField"); n, b = body(t[i:t.index("boundaryField")]); v = vec(b[: b.rindex(")") if kind == 3 and b.rstrip().endswith(";") else None]); return v[: n * kind].reshape(n, -1)
def patch(p, nf):
    t = p.read_text(); t = t[t.index("boundaryField"):]; t = t[re.search(r"\bfly\b", t).start():]; m = re.search(r"value\s+nonuniform List<scalar>\s*(\d+)\s*\(", t)
    return np.array(t[m.end():t.index(")", m.end())].split(), float) if m else np.zeros(nf)
def forces(case, tm):
    case = Path(case); al = np.radians(float(re.search(r"_a([-\d.]+)$", case.name)[1])); sf, nf, C, A, oc, cc = geom(str((case / "constant/polyMesh").resolve()))
    T = case / str(tm); p = field(T / "p", 1)[oc, 0]; U = field(T / "U", 3)[oc]; nut = patch(T / "nut", nf)
    a = np.linalg.norm(A, axis=1); n = A / a[:, None]; h = np.abs(((C - cc) * n).sum(1)); Ut = U - (U * n).sum(1)[:, None] * n
    Fp = p[:, None] * A; Fv = (d.NU + nut)[:, None] * Ut / h[:, None] * a[:, None]; F = Fp + Fv   # A peker ut av domenet = inn i flyet
    ut = np.sqrt((d.NU + nut) * np.linalg.norm(Ut, axis=1) / h); ym = re.search(r"y(\d+)_a", case.name); q = .5 * V**2 * P["S"] / (1 if ym else 2)  # hel modell ved skrå luftstrøm
    L = np.array([-np.sin(al), 0, np.cos(al)]); D = np.array([np.cos(al), 0, np.sin(al)]); r = C - [XCG, 0, 0]
    My = r[:, 2] * F[:, 0] - r[:, 0] * F[:, 2]
    ek = {}
    if ym:  # positiv Cnb = nesen dreies tilbake mot luftstrømmen; Clb < 0 = ruller vekk fra sideluften
        be = np.radians(float(ym[1])); M = np.cross(r, F).sum(0); ek = dict(Cnb=M[2] / q / P["b"] / be, Clb=(M[0] * np.cos(be) - M[1] * np.sin(be)) / q / P["b"] / be)
    return dict(**ek, CL=F.sum(0) @ L / q, CD=F.sum(0) @ D / q, CDv=Fv.sum(0) @ D / q, Cm=My.sum() / q / P["MAC"], yplus=float(np.median(ut * h / d.NU)))
if __name__ == "__main__":
    for c in sys.argv[1:]:
        for t in sorted(int(x.name) for x in Path(c).iterdir() if x.name.isdigit() and int(x.name) > 0): print(Path(c).name, t, {k: round(float(v), 4) for k, v in forces(c, t).items()}, flush=True)
