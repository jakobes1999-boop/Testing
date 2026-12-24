"""Samler mini-flyet med innmat til web/model.json og STL-filer."""
import json, base64, numpy as np, design_mini as d, geometry_mini as g, trimesh
CG, NP = 345., 381.
D = g.lag(); L, m, xb, A = g.balanse(D, CG); print("total %.0f g, batteri x=%.0f, plass %s" % (m, xb, g.plass(xb - 29, xb + 29, 30)))
cat = trimesh.util.concatenate
D["batteri"] = g.boks(xb, 0, 1, 58, 30, 20); D["regulator"] = g.boks(228, 0, -6, 30, 18, 7); D["gyro"] = g.boks(206, 0, 10, 22, 16, 9)
D["servoer"] = cat([g.boks(440, s * 47, 0, 20, 20, 8.5) for s in (1, -1)] + [g.boks(290, 0, 0, 20, 8.5, 18)])
D["karbon"] = cat([g.stang((452, -165, 0), (452, 165, 0), 2)] + [g.stang((300, 0, 12), (590, 24, 14), .8)])
D["understell"] = cat([g.hjul(170, 0, -48, 12, 6), g.stang((170, 0, -20), (170, 0, -48)), *sum(([g.hjul(374, s * 62, -46, 14, 7), g.stang((374, s * 48, -8), (374, s * 58, -46), 1.4)] for s in (1, -1)), [])])
ut = {"deler": {}, "masse": [[n, round(v, 1)] for n, v, _ in L] + [["Batteri 3S 450 mAh", 42]], "cg": CG, "np": NP, "batteri": round(xb), "total": round(m), "ving_dm2": round(d.planform()["S"] * 100, 1)}
for k, me in D.items():
    if k == "skall": me.export(g.UT / "stl/korp_mini_skall.stl")
    v = np.round(me.vertices * 40).astype("<i2"); ut["deler"][k] = [base64.b64encode(v.tobytes()).decode(), base64.b64encode(me.faces.astype("<u2").tobytes()).decode()]; assert len(v) < 65536
(g.UT / "web/model.json").write_text(json.dumps(ut)); print({k: len(m.faces) for k, m in D.items()}, (g.UT / "web/model.json").stat().st_size)
print("innmat innenfor skallet:", {k: round(float(np.mean([-g.halve(np.array([v[0]]), np.array([abs(v[1])]))[1][0] <= v[2] <= g.halve(np.array([v[0]]), np.array([abs(v[1])]))[0][0] for v in D[k].vertices if v[0] < 500])), 2) for k in ("batteri", "regulator", "gyro", "servoer", "viftehus")})
