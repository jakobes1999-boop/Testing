"""Flyene til simulatoren: deler med hengsler, i mm med origo i tyngdepunktet. three-akser: x høyre, y opp, z bakover."""
import json, base64, sys, numpy as np, trimesh
from pathlib import Path
UT = Path(__file__).resolve().parent.parent / "sim/data"
def pk(m, cg):
    m = m.copy(); m.merge_vertices(); v = m.vertices; q = np.c_[v[:, 1], v[:, 2] - cg[1], v[:, 0] - cg[0]]   # x bak, y styrbord, z opp -> høyresystem
    f = m.faces[:, ::-1] if np.linalg.det([[0, 1, 0], [0, 0, 1], [1, 0, 0]]) < 0 else m.faces; assert len(v) < 65536 and abs(q).max() < 800
    return [base64.b64encode(np.round(q * 40).astype("<i2").tobytes()).decode(), base64.b64encode(f.astype("<u2").tobytes()).decode()]
def korp():
    import innlop_varianter as v, vifte_mini as vm, geometry_mini as g, design_mini as d, printdeler as p
    s, kan, *_ = v.VAR["f22"](); kn = v.U(*kan); c = s.triangles_center; P = []
    n = np.concatenate([trimesh.proximity.closest_point(kn, q)[1] for q in np.array_split(c, len(c) // 2500 + 1)]); i = (n < .06) & (c[:, 0] < 372) & (c[:, 0] > 231)
    cg = (358., 1.5); fl = lambda m: m.copy().apply_translation((375, 0, v.Z)); V = vm.deler(); D = v.D0; xh = d.X_TE - d.FLAPERON["chord"]; L = lambda x, y=0., z=1.5: [y, z - cg[1], x - cg[0]]
    P.append(["skrog", "lys", pk(s.submesh([np.where(~i)[0]], append=True, repair=False), cg), None]); P.append(["kanal", "mork", pk(s.submesh([np.where(i)[0]], append=True, repair=False), cg), None])
    for k, nv in ((1, "h"), (-1, "v")): P.append(["flap_" + nv, "aksent", pk(D["flaperon_" + nv], cg), L(xh)]); P.append(["hale_" + nv, "lys", pk(D["hale_" + nv], cg), L(632)])
    P.append(["finner", "aksent", pk(v.c(v.fin), cg), None]); P.append(["kile", "mork", pk(v.kile(), cg), None]); P.append(["vifte", "mork", pk(v.c([fl(V[k]) for k in ("hus", "halekon", "motor")]), cg), None]); P.append(["rotor", "metall", pk(v.c([fl(V[k]) for k in ("rotor", "nesekon")]), cg), L(385)])
    return dict(navn="KORP mini", deler=P, nese=[0, float(8), 45 - 358.], dyse=[0, 0, 677 - 358.], lengde=688, spenn=440)
if __name__ == "__main__":
    for n in sys.argv[1:] or ["korp"]:
        r = korp() if n == "korp" else __import__({"sr71": "sr71"}.get(n, "yf23")).eksport(pk); (UT / f"fly_{n}.json").write_text(json.dumps(r)); print(n, [(q[0], len(q[2][1]) * 3 // 4 // 6) for q in r["deler"]], (UT / f"fly_{n}.json").stat().st_size)
