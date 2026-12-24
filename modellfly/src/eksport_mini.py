"""Samler mini-flyet med innmat til web/model.json og STL-filer."""
import json, base64, numpy as np, design_mini as d, geometry_mini as g, trimesh
from cfd_skall_mini import v_hale
CG, NP = 360., 386.                      # NP fra CFD (4-12 grader); x måles fra opprinnelig nesespiss; ny spiss er på x = 45
vg, vh = d.KAND["k9"]; d.sett(**vg)
D = g.lag(False); import vifte_mini
_v = {k: m.copy().apply_translation((g.VIFTE_X, 0, g.Z_AKSE)) for k, m in vifte_mini.deler().items()}; D["viftehus"] = trimesh.util.concatenate([_v["hus"], _v["halekon"]]); D["rotor"] = trimesh.util.concatenate([_v["rotor"], _v["nesekon"]])
D["finner"] = trimesh.util.concatenate([v_hale(s, 0, **vh) for s in (1, -1)])
from slanking import ny, stell, tvc, kropp, hale, fin
FOLIE = 200.  # hale og finner som printet ramme med folie [g/m2 overflate]; skallet ellers 270
NAVN = ["Ribber og motorfeste", "Karbonrør og hengsler", "Lim og skruer", "Vifte med motor", "Fartsregulator", "2 servoer til flapsene", "Servo til halen", "Mottaker og gyro", "Kabler", "Slitesåle", "Sugeluker", "Fester til understell"]
NESE = 45.; dN = 0.0055581 * 270; KR, HF = kropp[0] * 270 - dN, (hale[0] + fin[0]) * FOLIE; BAT = {"500": (47, 58, 17, 30), "350": (31, 42, 21, 22)}   # Häcker 3S 500 mAh 25C: vekt, lengde, bredde, høyde
def bal(r, mb): m = sum(a for a, _ in r) + mb + KR + HF; return m, (m * CG - sum(a * b for a, b in r) - (kropp[0] * 270 * kropp[1] - dN * 54.7) - (hale[0] * hale[1] + fin[0] * fin[1]) * FOLIE) / mb
KOMBO = {}
for ks, rs in (("t", ny), ("u", stell)):
    for kd, rd in (("f", []), ("v", tvc)):
        for kb, (mb, lb, wb, _) in BAT.items(): m, xb = bal(rs + rd, mb); KOMBO[ks + kd + kb] = [round(m), round(xb)]; print(ks, kd, kb, "%.1f g, batteri %.0f-%.0f" % (m, xb - lb / 2, xb + lb / 2), g.plass(xb - lb / 2, xb + lb / 2, wb))
L = [("Kropp og vinge i LW-PLA", KR, 0), ("Hale og finner, ramme med folie", HF, 0)] + [(n, a, b) for n, (a, b) in zip(NAVN, ny)]; m, xb = bal(ny, 47)
# sugeluker på buken rett foran viften: lomme i skallet og to hengslede plater
lb = [g.boks(352, s * 14, -20, 28, 17, 26) for s in (1, -1)]; hel = g.hoved(); ned = hel.copy(); ned.apply_translation((0, 0, 1.2))
for s, n in ((1, "h"), (-1, "v")): D["luke_" + n] = trimesh.boolean.intersection([trimesh.boolean.difference([hel, ned], engine="manifold"), g.boks(352, s * 14, -20, 27, 16, 26)], engine="manifold")
stl = trimesh.boolean.union([trimesh.boolean.difference([D["skall"], *lb], engine="manifold"), D["finner"]], engine="manifold"); D["skall"] = trimesh.boolean.difference([D["skall"], *lb], engine="manifold")
stl = g.kortnese(stl, NESE); D["skall"] = g.kortnese(D["skall"], NESE)  # 45 mm kortere nese
cat = trimesh.util.concatenate
D["batteri"] = g.boks(KOMBO["tf500"][1], 0, -2, 58, 17, 30); D["batteri2"] = g.boks(KOMBO["tf350"][1], 0, 0, 42, 21, 22); D["regulator"] = g.boks(163, 0, -8, 30, 16, 7); D["gyro"] = g.boks(163, 0, 5, 24, 16, 10)
D["servoer"] = cat([g.boks(440, s * 47, 0, 20, 20, 8.5) for s in (1, -1)] + [g.boks(470, 0, 22, 20, 18, 8.2)])
D["karbon"] = cat([g.stang((452, -180, 1.5), (452, 180, 1.5), 2)] + [g.stang((482, 8, 22), (590, 24, 14), .8)])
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
# vippbar flat dyse som tilvalg: rund -> 44 x 16,8 mm, faste sidevegger, to klaffer drevet av halens servo
Z = g.Z_AKSE
def super_(snitt, n=48):  # loft mellom superellipser (x, halv bredde, halv høyde, eksponent)
    t = np.linspace(0, 2 * np.pi, n, endpoint=False); c, s_ = np.cos(t), np.sin(t); V = []
    for x, a, b, e in snitt: V += list(np.c_[np.full(n, x), a * np.sign(c) * abs(c)**(2 / e), Z + b * np.sign(s_) * abs(s_)**(2 / e)])
    k = len(snitt); F = [f for r_ in range(k - 1) for q in range(n) for f in ((r_ * n + q, r_ * n + (q + 1) % n, (r_ + 1) * n + q), (r_ * n + (q + 1) % n, (r_ + 1) * n + (q + 1) % n, (r_ + 1) * n + q))]
    V += [[snitt[0][0], 0, Z], [snitt[-1][0], 0, Z]]; F += [f for q in range(n) for f in ((k * n, (q + 1) % n, q), (k * n + 1, (k - 1) * n + q, (k - 1) * n + (q + 1) % n))]
    m = trimesh.Trimesh(np.array(V, float), F); m.fix_normals(); return m
w = np.linspace(0, 1, 7); u = w * w * (3 - 2 * w)
ytre = super_([(636 + 28 * a, 17.6 + 6.4 * b, 17.6 - 7.4 * b, 2 + 10 * b) for a, b in zip(w, u)]); indre = super_([(635 + 30 * a, 16.2 + 5.8 * b, 16.2 - 7.8 * b, 2 + 10 * b) for a, b in zip(w, u)])
D["tvc_fast"] = cat([trimesh.boolean.difference([ytre, indre], engine="manifold"), *[g.boks(676, q * 23.2, Z, 26, 1.2, 18) for q in (1, -1)]])
D["tvc_opp"] = cat([g.boks(677, 0, Z + 8.9, 26, 43.6, 1), g.boks(668, 14, Z + 12.5, 3, 1.6, 9)]); D["tvc_ned"] = cat([g.boks(677, 0, Z - 8.9, 26, 43.6, 1), g.boks(668, 14, Z - 12.5, 3, 1.6, 9)])
D["tvc_horn"] = g.boks(632, 21, Z + 10, 3, 1.6, 16); D["tvc_stag"] = g.stang((632, 21, Z + 16.5), (668, 14, Z + 16.5), .8)
ut = {"deler": {}, "masse": [[n, round(v, 1)] for n, v, _ in L] + [["Batteri 3S 500 mAh", 47]], "cg": CG, "np": NP, "batteri": round(xb), "total": round(m), "kombo": KOMBO, "hengsel": d.X_TE - d.FLAPERON["chord"], "ving_dm2": round(d.planform()["S"] * 100, 1)}
for k, me in D.items():
    if k == "skall": stl.export(g.UT / "stl/korp_mini_skall.stl")
    v = np.round(me.vertices * 40).astype("<i2"); ut["deler"][k] = [base64.b64encode(v.tobytes()).decode(), base64.b64encode(me.faces.astype("<u2").tobytes()).decode()]; assert len(v) < 65536
(g.UT / "web/model.json").write_text(json.dumps(ut)); print({k: len(m.faces) for k, m in D.items()}, (g.UT / "web/model.json").stat().st_size)
_g = np.linspace(0, 238, 500); gml = lambda x: np.interp(x, _g + NESE * (1 - _g / 238)**2, _g) if x < 238 else x  # ny x -> x i opprinnelig nese
print("innmat innenfor skallet:", {k: round(float(np.mean([-g.halve(np.array([gml(v[0])]), np.array([abs(v[1])]))[1][0] <= v[2] <= g.halve(np.array([gml(v[0])]), np.array([abs(v[1])]))[0][0] for v in D[k].vertices if v[0] < 500])), 2) for k in ("batteri", "batteri2", "regulator", "gyro", "servoer", "viftehus")})
