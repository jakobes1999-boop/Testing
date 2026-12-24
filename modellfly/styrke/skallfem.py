"""Tynt skall i CalculiX (S8R + rør i B32R). Modellen er en ordbok over noder og flater laget av strukturerte rutenett."""
import numpy as np, subprocess, re
from pathlib import Path
TYPE = 'S8'  # full integrasjon; S8R ga falske knekkformer i T-skjøter
def former(frd):
    """Knekkfaktor og antall noder som reelt deltar i hver form (deltakelsestall). Former på noen få noder er støy i skjøter."""
    ut, cur, akt = [], None, False
    for l in open(frd):
        if l.startswith("  100C"): lam = float(l[12:24])
        elif l.startswith(" -4"): akt = "DISP" in l; cur = []; ut.append((lam, cur)) if akt else None
        elif l.startswith(" -3"): akt = False
        elif akt and l.startswith(" -1"): cur.append([float(l[13 + 12 * i:25 + 12 * i]) for i in range(3)])
    r = []
    for lam, u in ut[1:]: e = (np.array(u)**2).sum(1); r.append((lam, e.sum()**2 / (e**2).sum()))
    return r
class Modell:
    def __init__(s): s.id = {}; s.X = []; s.sk = []; s.bj = []; s.fast = []; s.F = {}
    def node(s, k, x):
        if k not in s.id: s.id[k] = len(s.X) + 1; s.X.append(np.asarray(x, float))
        return s.id[k]
    def flate(s, G, t, mat, navn, behold=None):
        """G: (2m+1)x(2n+1) node-nr; behold(senter) -> bool"""
        G = np.asarray(G); E = []
        for i in range(0, G.shape[0] - 2, 2):
            for j in range(0, G.shape[1] - 2, 2):
                e = [G[i, j], G[i + 2, j], G[i + 2, j + 2], G[i, j + 2], G[i + 1, j], G[i + 2, j + 1], G[i + 1, j + 2], G[i, j + 1]]; c = np.mean([s.X[q - 1] for q in e[:4]], 0)
                if len({e[0], e[1], e[2], e[3]}) == 4 and (behold is None or behold(c)): E.append(e)
        s.sk.append((navn, E, t, mat))
    def ror(s, linje, ro, ri, mat, navn): s.bj.append((navn, [linje[i:i + 3] for i in range(0, len(linje) - 2, 2)], ro, ri, mat))
    def kraft(s, n, f): s.F[n] = s.F.get(n, 0) + np.asarray(f, float)
    def kjor(s, sti, mat, knekk=0):
        sti = Path(sti)
        for _, E, *_ in s.sk:  # rette kanter: midtnoder midt mellom hjørnene
            for e in E:
                for q in range(4): s.X[e[4 + q] - 1] = (s.X[e[q] - 1] + s.X[e[(q + 1) % 4] - 1]) / 2
        L = ["*NODE, NSET=ALLE"]; br = {q for _, E, *_ in s.sk for e in E for q in e} | {q for _, E, *_ in s.bj for e in E for q in e}
        L += ["%d,%.5f,%.5f,%.5f" % (i + 1, *x) for i, x in enumerate(s.X) if i + 1 in br]; n = 0; s.el = []
        for navn, E, t, m in s.sk:
            L.append(f"*ELEMENT, TYPE={TYPE}, ELSET={navn}")
            for e in E: n += 1; s.el.append((navn, t, e)); L.append(",".join(map(str, [n, *e])))
        ns = n
        for navn, E, *_ in s.bj:
            L.append(f"*ELEMENT, TYPE=B32R, ELSET={navn}")
            for e in E: n += 1; L.append(",".join(map(str, [n, *e])))
        for m, (Em, nu) in mat.items(): L += [f"*MATERIAL, NAME={m}", "*ELASTIC", f"{Em},{nu}"]
        for navn, E, t, m in s.sk: L += [f"*SHELL SECTION, ELSET={navn}, MATERIAL={m}", str(t)]
        for navn, E, ro, ri, m in s.bj: L += [f"*BEAM SECTION, ELSET={navn}, MATERIAL={m}, SECTION=PIPE", f"{ro},{ro-ri}", "1.,0.,0." if abs((s.X[E[0][1] - 1] - s.X[E[0][0] - 1])[0]) < 1e-6 else "0.,1.,0."]
        L.append("*BOUNDARY"); L += ["%d,%d,%d" % (a, d, d) for a, ds in s.fast if a in br for d in ds]
        sett = ",".join(q[0] for q in s.sk); L += ["*ELSET, ELSET=SKALL", f"1,{ns},1".replace("1,", "1,", 1)] ; L[-2] = "*ELSET, ELSET=SKALL, GENERATE"
        cl = ["*CLOAD"] + ["%d,%d,%.7g" % (a, d + 1, f[d]) for a, f in s.F.items() if a in br for d in range(3) if abs(f[d]) > 1e-9]
        L += ["*STEP", "*STATIC", *cl, "*NODE PRINT, NSET=ALLE", "U", "*EL PRINT, ELSET=SKALL", "S", "*END STEP"]
        if knekk: L += ["*STEP", "*BUCKLE", str(knekk), *cl, "*NODE FILE", "U", "*END STEP"]
        sti.with_suffix(".inp").write_text("\n".join(L) + "\n"); r = subprocess.run(["ccx", "-i", sti.name], cwd=sti.parent, capture_output=True, text=True, env={"OMP_NUM_THREADS": "2", "PATH": "/usr/bin:/bin"})
        t = sti.with_suffix(".dat").read_text() if sti.with_suffix(".dat").exists() else ""
        if "displacements" not in t: raise RuntimeError(r.stdout[-1500:])
        U = np.full((len(s.X), 3), np.nan); i = t.index("displacements"); j = t.index("stresses")
        for a in re.findall(r"^\s+(\d+)\s+(\S+)\s+(\S+)\s+(\S+)\s*$", t[i:j], re.M):
            if int(a[0]) <= len(s.X): U[int(a[0]) - 1] = [float(q) for q in a[1:]]
        k = t.find("B U C K"); e2 = min([q for q in (t.find("displacements", j), t.find("B U C K", j)) if q > 0] or [len(t)]); S = np.array([[float(q) for q in l.split()[:8]] for l in t[j:e2].split("\n")[1:] if len(l.split()) in (8, 9) and l.split()[0].isdigit()]); T = np.full((ns, 8 if TYPE == 'S8R' else 27, 6), np.nan)
        S = S[S[:, 0] <= ns]; T[S[:, 0].astype(int) - 1, S[:, 1].astype(int) - 1] = S[:, 2:]
        # to og to integrasjonspunkter over tykkelsen (1-4 nederst, 5-8 øverst) -> ekstrapoler til overflaten
        q_ = 4 if TYPE == 'S8R' else 9; m, b = (T[:, -q_:] + T[:, :q_]) / 2, (T[:, -q_:] - T[:, :q_]) / 2 * (3**.5 if TYPE == 'S8R' else (5 / 3)**.5); O = np.stack([m - b, m + b], 1).reshape(ns, -1, 6)
        M = lambda A: np.stack([np.stack([A[..., 0], A[..., 3], A[..., 4]], -1), np.stack([A[..., 3], A[..., 1], A[..., 5]], -1), np.stack([A[..., 4], A[..., 5], A[..., 2]], -1)], -2)
        P = np.linalg.eigvalsh(np.nan_to_num(M(O))); Pm = np.linalg.eigvalsh(np.nan_to_num(M(m)))
        la = [float(q.split()[1]) for q in t[k:].split("\n") if re.match(r"^\s+\d+\s+\S+\s*$", q)] if k > 0 else []
        fo = former(sti.with_suffix('.frd')) if knekk else []; la = [a for a, n_ in fo if n_ > 60]; stoy = [round(a, 2) for a, n_ in fo if n_ <= 60 and (not la or a < la[0])]
        return dict(stoy=stoy, U=U, strekk=P[..., 2].max(1), trykk=-P[..., 0].min(1), mstrekk=Pm[..., 2].max(1), mtrykk=-Pm[..., 0].min(1), knekk=la)
if __name__ == "__main__":  # kontroll mot fasit: tynt rør i aksialt trykk og i bøyning
    R, H, t, E = 20., 60., .45, 860.; m = Modell(); nx, nt = 60, 96; G = [[m.node((i, j % nt), (H * i / nx, R * np.cos(2 * np.pi * j / nt), R * np.sin(2 * np.pi * j / nt))) for j in range(nt + 1)] for i in range(nx + 1)]
    m.flate(G, t, "P", "ROR"); [m.fast.append((q, (1, 2, 3))) for q in set(G[0])]; [m.fast.append((q, (2, 3))) for q in set(G[-1])]
    for j in range(nt): m.kraft(G[-1][j], (-100. * (4 / 6 if j % 2 else 2 / 6) * 2 / nt, 0, 0))
    r = m.kjor("/tmp/claude-0/s/830083750127/scratchpad/fem/test", {"P": (E, .35)}, 1)
    print("trykkspenning %.3f (fasit %.3f) MPa, knekklast %.0f N (fasit %.0f N)" % (np.median(r["mtrykk"]), 100 / (2 * np.pi * R * t), 100 * r["knekk"][0], 2 * np.pi * E * t**2 / np.sqrt(3 * (1 - .35**2))))
