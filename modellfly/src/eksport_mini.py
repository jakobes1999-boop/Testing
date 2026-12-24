"""Samler mini-flyet med innmat til web/model.json og STL-filer."""
import json, base64, numpy as np, design_mini as d, geometry_mini as g, trimesh
CG, NP = 345., 381.
from cfd_skall_mini import v_hale
D, U = g.lag(), g.lag(False); U["vhale_h"], U["vhale_v"] = v_hale(1, 0), v_hale(-1, 0)
L, m, xb, A = g.balanse(D, CG); Lv, mv, xbv, Av = g.balanse(U, CG, ("vhale_h", "vhale_v"))
for n, a, b in (("hale", m, xb), ("V-hale", mv, xbv)): print("%s: %.0f g, batteri x=%.0f, plass %s" % (n, a, b, g.plass(b - 29, b + 29, 30)))
stl = D["skall"]; D["skall"] = U["skall"]; D["finner"] = trimesh.util.concatenate([g.finne(1), g.finne(-1)]); D["vhale_h"], D["vhale_v"] = U["vhale_h"], U["vhale_v"]
cat = trimesh.util.concatenate
D["batteri"] = g.boks(xb, 0, 1, 58, 30, 20); D["regulator"] = g.boks(228, 0, -6, 30, 18, 7); D["gyro"] = g.boks(206, 0, 10, 22, 16, 9)
D["servoer"] = cat([g.boks(440, s * 47, 0, 20, 20, 8.5) for s in (1, -1)] + [g.boks(290, 0, 0, 20, 8.5, 18)])
D["karbon"] = cat([g.stang((452, -165, 0), (452, 165, 0), 2)] + [g.stang((300, 0, 12), (590, 24, 14), .8)])
zb = lambda x, y: -float(g.halve(np.array([float(x)]), np.array([float(abs(y))]))[1][0])
D["saale"] = trimesh.boolean.difference([g.boks(290, 0, -24, 240, 2.4, 14), g.hoved()], engine="manifold")
T = [g.boks(x, 0, -47, 8, 150, 5) for x in (235, 450)] + [g.boks(342, s * 58, -47, 215, 6, 5) for s in (1, -1)]
T += [g.hjul(x, s * 80, -49, 16, 8) for x in (235, 450) for s in (1, -1)]                    # fire hjul
T += [g.boks(450, s * 58, (zb(450, 58) - 47) / 2, 14, 6, 47 + zb(450, 58)) for s in (1, -1)]   # støtter under vingen
T += [g.boks(235, s * 5, -36, 14, 5, 20) for s in (1, -1)] + [g.boks(172, 0, -45, 118, 6, 4), g.boks(165, 0, -31, 5, 10, 30)]  # spor for sålen og stopper foran
D["tralle"] = cat(T)
ut = {"deler": {}, "masse": [[n, round(v, 1)] for n, v, _ in L] + [["Batteri 3S 450 mAh", 42]], "cg": CG, "np": NP, "batteri": round(xb), "total": round(m), "v": {"total": round(mv), "batteri": round(xbv), "skall": round(Lv[0][1])}, "ving_dm2": round(d.planform()["S"] * 100, 1)}
for k, me in D.items():
    if k == "skall": stl.export(g.UT / "stl/korp_mini_skall.stl")
    v = np.round(me.vertices * 40).astype("<i2"); ut["deler"][k] = [base64.b64encode(v.tobytes()).decode(), base64.b64encode(me.faces.astype("<u2").tobytes()).decode()]; assert len(v) < 65536
(g.UT / "web/model.json").write_text(json.dumps(ut)); print({k: len(m.faces) for k, m in D.items()}, (g.UT / "web/model.json").stat().st_size)
print("innmat innenfor skallet:", {k: round(float(np.mean([-g.halve(np.array([v[0]]), np.array([abs(v[1])]))[1][0] <= v[2] <= g.halve(np.array([v[0]]), np.array([abs(v[1])]))[0][0] for v in D[k].vertices if v[0] < 500])), 2) for k in ("batteri", "regulator", "gyro", "servoer", "viftehus")})
