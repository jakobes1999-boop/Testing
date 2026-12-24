"""Samler mini-flyet med innmat til web/model.json og STL-filer."""
import json, base64, numpy as np, design_mini as d, geometry_mini as g, trimesh
from cfd_skall_mini import v_hale
CG, NP, MB = 360., 386., 26                      # NP fra CFD (4-12 grader); batteri 3S 300 mAh, 48x17x17 mm
vg, vh = d.KAND["k9"]; d.sett(**vg)
D = g.lag(False); D["finner"] = trimesh.util.concatenate([v_hale(s, 0, **vh) for s in (1, -1)])
A = sum(D[k].area for k in ("skall", "flaperon_h", "flaperon_v", "hale_h", "hale_v", "finner")) / 1e6
from slanking import ny, kropp, hale, fin
NAVN = ["Ribber og motorfeste", "Karbonrør og hengsler", "Lim og skruer", "Vifte med motor", "Fartsregulator", "2 små servoer", "Servo til halen", "Mottaker og gyro", "Kabler", "Slitesåle", "Sugeluker", "Fester til understell"]
L = [("Skall i LW-PLA", A * 270, (kropp[0] * kropp[1] + hale[0] * hale[1] + fin[0] * fin[1]) / A)] + [(n, a, b) for n, (a, b) in zip(NAVN, ny)]
m = sum(a for _, a, _ in L) + MB; xb = (m * CG - sum(a * b for _, a, b in L)) / MB; print("%.0f g, batteri x=%.0f, plass %s" % (m, xb, g.plass(xb - 24, xb + 24, 17)))
# sugeluker på buken rett foran viften: lomme i skallet og to hengslede plater
lb = [g.boks(352, s * 14, -20, 28, 17, 26) for s in (1, -1)]; hel = g.hoved(); ned = hel.copy(); ned.apply_translation((0, 0, 1.2))
for s, n in ((1, "h"), (-1, "v")): D["luke_" + n] = trimesh.boolean.intersection([trimesh.boolean.difference([hel, ned], engine="manifold"), g.boks(352, s * 14, -20, 27, 16, 26)], engine="manifold")
stl = trimesh.boolean.union([trimesh.boolean.difference([D["skall"], *lb], engine="manifold"), D["finner"]], engine="manifold"); D["skall"] = trimesh.boolean.difference([D["skall"], *lb], engine="manifold")
cat = trimesh.util.concatenate
D["batteri"] = g.boks(xb, 0, 1, 48, 17, 17); D["regulator"] = g.boks(226, 0, -6, 30, 18, 7); D["gyro"] = g.boks(222, 0, 10, 22, 16, 9)
D["servoer"] = cat([g.boks(440, s * 47, 0, 20, 20, 8.5) for s in (1, -1)] + [g.boks(290, 0, 0, 20, 8.5, 18)])
D["karbon"] = cat([g.stang((452, -180, 1.5), (452, 180, 1.5), 2)] + [g.stang((300, 0, 12), (590, 24, 14), .8)])
zb = lambda x, y: -float(g.halve(np.array([float(x)]), np.array([float(abs(y))]))[1][0])
D["saale"] = trimesh.boolean.difference([g.boks(290, 0, -24, 240, 2.4, 14), g.hoved()], engine="manifold")
T = [g.boks(x, 0, -47, 8, 150, 5) for x in (235, 450)] + [g.boks(342, s * 58, -47, 215, 6, 5) for s in (1, -1)]
T += [g.hjul(x, s * 80, -49, 16, 8) for x in (235, 450) for s in (1, -1)]                    # fire hjul
T += [g.boks(450, s * 58, (zb(450, 58) - 47) / 2, 14, 6, 47 + zb(450, 58)) for s in (1, -1)]   # støtter under vingen
T += [g.boks(235, s * 5, -36, 14, 5, 20) for s in (1, -1)] + [g.boks(172, 0, -45, 118, 6, 4), g.boks(165, 0, -31, 5, 10, 30)]  # spor for sålen og stopper foran
D["tralle"] = cat(T)
# understell som tilvalg: tre bein som stikkes i fester, 32 mm hjul
B = []
for s in (1, -1): B += [g.stang((385, s * 58, -4), (385, s * 74, -66), 1.1), g.stang((385, s * 72, -66), (385, s * 82, -66), 1.1), g.hjul(385, s * 79, -66, 16, 7), g.boks(385, s * 58, -zb(385, 58) - 1, 16, 9, 4)]
B += [g.stang((205, 0, -8), (212, 0, -45), 1.1), g.stang((212, 0, -45), (212, 7, -50), 1.1), g.stang((212, 7, -50), (212, 7, -66), 1.1), g.stang((212, 7, -66), (212, -4, -66), 1.1), g.hjul(212, 0, -66, 16, 6), g.boks(205, 0, -zb(205, 0) - 1, 14, 10, 4)]
D["understell"] = cat(B)
# vippbar dyse som tilvalg: kule på røret, dyse med hylse og to sidehengsler, servo og stag på toppen
Z = g.Z_AKSE; kule = lambda R, x0, x1, n=9: g.ror([(x, 0, Z, max((R * R - (x - 652)**2)**.5, 1), max((R * R - (x - 652)**2)**.5, 1)) for x in np.linspace(x0, x1, n)])
hull = lambda x0, x1, r0, r1: g.ror([(x0, 0, Z, r0, r0), (x1, 0, Z, r1, r1)]); bd = lambda a, *b: trimesh.boolean.difference([a, *b], engine="manifold")
D["tvc_fast"] = cat([bd(kule(18.2, 642, 661), hull(640, 663, 14.2, 13.8)), g.boks(612, 0, 25.5, 17, 8.5, 9), g.boks(618, 0, 31, 3, 3, 5)])
yt = trimesh.boolean.union([kule(20, 643, 666), g.ror([(662, 0, Z, 17.6, 17.6), (692, 0, Z, 15.2, 15.2)])], engine="manifold")
D["tvc_dyse"] = cat([bd(yt, kule(18.7, 640, 664, 13), hull(655, 694, 14.4, 13.2)), g.stang((652, -22.5, Z), (652, -18, Z), 2.4), g.stang((652, 18, Z), (652, 22.5, Z), 2.4), g.boks(664, 0, Z + 21, 3, 3, 10)])
D["tvc_stag"] = g.stang((618, 0, Z + 31), (664, 0, Z + 25), .8)
ut = {"deler": {}, "masse": [[n, round(v, 1)] for n, v, _ in L] + [["Batteri 3S 300 mAh", MB]], "cg": CG, "np": NP, "batteri": round(xb), "total": round(m), "hengsel": d.X_TE - d.FLAPERON["chord"], "ving_dm2": round(d.planform()["S"] * 100, 1)}
for k, me in D.items():
    if k == "skall": stl.export(g.UT / "stl/korp_mini_skall.stl")
    v = np.round(me.vertices * 40).astype("<i2"); ut["deler"][k] = [base64.b64encode(v.tobytes()).decode(), base64.b64encode(me.faces.astype("<u2").tobytes()).decode()]; assert len(v) < 65536
(g.UT / "web/model.json").write_text(json.dumps(ut)); print({k: len(m.faces) for k, m in D.items()}, (g.UT / "web/model.json").stat().st_size)
print("innmat innenfor skallet:", {k: round(float(np.mean([-g.halve(np.array([v[0]]), np.array([abs(v[1])]))[1][0] <= v[2] <= g.halve(np.array([v[0]]), np.array([abs(v[1])]))[0][0] for v in D[k].vertices if v[0] < 500])), 2) for k in ("batteri", "regulator", "gyro", "servoer", "viftehus")})
