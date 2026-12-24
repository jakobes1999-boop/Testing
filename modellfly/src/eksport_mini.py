"""Samler mini-flyet med innmat til web/model.json og STL-filer."""
import json, base64, numpy as np, design_mini as d, geometry_mini as g, trimesh
from cfd_skall_mini import v_hale
CG, NP, MB = 360., 386., 33                      # NP fra CFD (4-12 grader); batteri 3S 350 mAh
vg, vh = d.KAND["k9"]; d.sett(**vg)
D = g.lag(False); D["finner"] = trimesh.util.concatenate([v_hale(s, 0, **vh) for s in (1, -1)])
L, m, xb, A = g.balanse(D, CG, ("hale_h", "hale_v", "finner"), MB, [("Sugeluker", 3, 345)]); print("%.0f g, batteri x=%.0f, plass %s" % (m, xb, g.plass(xb - 27, xb + 27, 30)))
# sugeluker på buken rett foran viften: lomme i skallet og to hengslede plater
lb = [g.boks(352, s * 14, -20, 28, 17, 26) for s in (1, -1)]; hel = g.hoved(); ned = hel.copy(); ned.apply_translation((0, 0, 1.2))
for s, n in ((1, "h"), (-1, "v")): D["luke_" + n] = trimesh.boolean.intersection([trimesh.boolean.difference([hel, ned], engine="manifold"), g.boks(352, s * 14, -20, 27, 16, 26)], engine="manifold")
stl = trimesh.boolean.union([trimesh.boolean.difference([D["skall"], *lb], engine="manifold"), D["finner"]], engine="manifold"); D["skall"] = trimesh.boolean.difference([D["skall"], *lb], engine="manifold")
cat = trimesh.util.concatenate
D["batteri"] = g.boks(xb, 0, 1, 54, 30, 17); D["regulator"] = g.boks(226, 0, -6, 30, 18, 7); D["gyro"] = g.boks(222, 0, 10, 22, 16, 9)
D["servoer"] = cat([g.boks(440, s * 47, 0, 20, 20, 8.5) for s in (1, -1)] + [g.boks(290, 0, 0, 20, 8.5, 18)])
D["karbon"] = cat([g.stang((452, -180, 1.5), (452, 180, 1.5), 2)] + [g.stang((300, 0, 12), (590, 24, 14), .8)])
zb = lambda x, y: -float(g.halve(np.array([float(x)]), np.array([float(abs(y))]))[1][0])
D["saale"] = trimesh.boolean.difference([g.boks(290, 0, -24, 240, 2.4, 14), g.hoved()], engine="manifold")
T = [g.boks(x, 0, -47, 8, 150, 5) for x in (235, 450)] + [g.boks(342, s * 58, -47, 215, 6, 5) for s in (1, -1)]
T += [g.hjul(x, s * 80, -49, 16, 8) for x in (235, 450) for s in (1, -1)]                    # fire hjul
T += [g.boks(450, s * 58, (zb(450, 58) - 47) / 2, 14, 6, 47 + zb(450, 58)) for s in (1, -1)]   # støtter under vingen
T += [g.boks(235, s * 5, -36, 14, 5, 20) for s in (1, -1)] + [g.boks(172, 0, -45, 118, 6, 4), g.boks(165, 0, -31, 5, 10, 30)]  # spor for sålen og stopper foran
D["tralle"] = cat(T)
ut = {"deler": {}, "masse": [[n, round(v, 1)] for n, v, _ in L] + [["Batteri 3S 350 mAh", MB]], "cg": CG, "np": NP, "batteri": round(xb), "total": round(m), "hengsel": d.X_TE - d.FLAPERON["chord"], "ving_dm2": round(d.planform()["S"] * 100, 1)}
for k, me in D.items():
    if k == "skall": stl.export(g.UT / "stl/korp_mini_skall.stl")
    v = np.round(me.vertices * 40).astype("<i2"); ut["deler"][k] = [base64.b64encode(v.tobytes()).decode(), base64.b64encode(me.faces.astype("<u2").tobytes()).decode()]; assert len(v) < 65536
(g.UT / "web/model.json").write_text(json.dumps(ut)); print({k: len(m.faces) for k, m in D.items()}, (g.UT / "web/model.json").stat().st_size)
print("innmat innenfor skallet:", {k: round(float(np.mean([-g.halve(np.array([v[0]]), np.array([abs(v[1])]))[1][0] <= v[2] <= g.halve(np.array([v[0]]), np.array([abs(v[1])]))[0][0] for v in D[k].vertices if v[0] < 500])), 2) for k in ("batteri", "regulator", "gyro", "servoer", "viftehus")})
