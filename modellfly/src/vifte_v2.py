"""KORP mini vifte 2: 35 mm, 7 blader, 0,2 mm klaring, glatt kanal. Alt i vanlig PETG, ingen metalldeler.
Motoren kjøles innvendig: fire spor bak på rotornavet virker som en liten sentrifugalvifte og suger luft inn i enden av halekonen,
gjennom motorplata og motoren og ut foran motoren. Skriver stl/vifte_v2/*.stl i printstilling. python vifte_v2.py [mappe til bildedeler]"""
import sys, os, json, numpy as np, trimesh, vifte_mini as v, geometry_mini as g
from bladstyrke import blad
v.RT = 17.5; v.ETAV = .77; v.P = 57.; RI, RT, RN, RF, LR, XP, VG = v.RI, v.RT, v.RN, v.RF, v.LR, v.X_P, v.VEGG
import fremdrift as f; v.T0 = f.vifte(v.P, 0, .9, v.A, eta=v.ETAM * v.ETAV, K=.15) / 1000 * 9.81; v.VE = np.sqrt(v.T0 / (1.225 * .9 * v.A)); v.VX = .9 * v.VE; v.DP = .5 * 1.225 * (v.VE**2 + .15 * v.VX**2); v.K_ = v.DP / (v.ETAV * 1.225 * v.W)
FL, SPOR, X1 = 3.0, 1.0, XP + 12.5; e = np.linspace(0, np.pi / 2, 16); hull9 = np.arange(4) * np.pi / 2
def deler():
    D = {}; nav = v.dreid([(0, 0)] + [(x, RF + (RN - RF) * np.sin(np.pi / 2 * min(1, x / (LR - 1.5)))**1.3) for x in np.linspace(0, LR, 14)] + [(LR, 0)])
    bl = v.skovl(v.rotorkant, RF - .5, RT + .6, v.C, 4.4, lambda r: np.interp(r, [RN, RT], [1.4, .75]), 1); rot = v.uni([nav] + [v.rx(bl, 2 * np.pi * k / v.B) for k in range(v.B)])
    rot = trimesh.boolean.intersection([rot, v.syl(-5, 20, 0, 0, RT, 240)], engine="manifold")                       # tuppene følger kanalen nøyaktig
    spor = [v.rx(g.boks(LR - SPOR / 2 + .5, 0, 6.3, SPOR + 1, 3.2, 6.), a) for a in hull9]   # 4 spor, 3,2 mm brede, mellom skruene
    D["rotor"] = v.dif(rot, v.syl(-1, LR - FL, 0, 0, 4.6, 64), v.syl(-1, LR + 1, 0, 0, .8), *v.hull(2.5, -1, LR + 1, 2.2), *spor)
    D["nesekon"] = v.dif(v.uni([v.dreid([(-v.NL, 0)] + [(-v.NL * np.cos(a), RF * .99 * np.sin(a)) for a in e[1:]] + [(0, 0)]), v.syl(-.5, 2.6, 0, 0, 4.5, 64)]), v.dreid([(-v.NL + 1.1, 0)] + [((-v.NL + 1.1) * np.cos(a), 3.7 * np.sin(a)) for a in e[1:]] + [(4, 3.7), (4, 0)]))
    hus = v.dif(v.syl(-3, X1, 0, 0, RI + VG, 240), v.syl(-4, X1 + 1, 0, 0, RI, 240)); sk = v.skovl(v.statorkant, RN - .8, RI + .5, v.CS, XP + 6.2, lambda r: 1.0, 1); plate = v.dreid([(XP, 0), (XP, RN), (X1, RN), (X1, 0)])
    luft = [v.syl(XP - 1, XP + 3, 4.5 * np.cos(a), 4.5 * np.sin(a), 1.2) for a in hull9]
    D["hus"] = v.dif(v.uni([hus, plate] + [v.rx(sk, 2 * np.pi * k / v.BS) for k in range(v.BS)]), v.syl(XP + 2, X1 + 2, 0, 0, RN - .8, 64), *v.hull(4.5, XP - 1, XP + 3, 2.2), *luft, v.syl(XP - 1, XP + 3, 0, 0, 2.2), g.boks(XP - 3, 0, RI + .5, 5, 4.5, 4))
    D["halekon"] = v.dif(v.uni([v.dreid([(X1, 0), (X1, RN), (X1 + 5.5, 6.1), (X1 + 11.5, 4.3), (X1 + 14, 3.5), (X1 + 14, 0)]), v.syl(X1 - 3, X1 + .5, 0, 0, RN - .95, 64)]), v.dreid([(X1 - 4, 0), (X1 - 4, RN - 1.8), (X1 + 1, RN - 1.8), (X1 + 5.5, 5.1), (X1 + 11.5, 3.3), (X1 + 14, 2.6), (X1 + 15, 2.6), (X1 + 15, 0)]))
    # benktest: innløpsmunning som tres på huset, og stativ så viften står på kjøkkenvekta med innsuget ned
    q = np.linspace(0, np.pi / 2, 24); inn = [(-3 - 11 * np.sin(a), RI + 7 * (1 - np.cos(a))) for a in q]
    D["munning"] = v.dreid([(3, RI + VG + .2), (-3, RI + VG + .2), (-3, RI)] + inn[1:] + [(-14, RI + 9.3), (-12.6, RI + 9.3), (-5, RI + 2.4), (3, RI + 2.4)], 160)
    r0 = RI + 7.2; ring = v.dif(v.syl(-18, -12, 0, 0, r0 + 4.6, 120), v.dreid([(-20, r0), (-14.6, r0), (-14, RI + 9.55), (-10, RI + 9.55), (-10, 1), (-20, 1)]), v.syl(-20, -10, 0, 0, 2)); bein = []
    for a in np.arange(3) * 2 * np.pi / 3: b = trimesh.convex.convex_hull(np.array([(x, y, z) for x, rr in ((-18, r0 + 2.4), (-16, r0 + 2.4), (-78, r0 + 20)) for y in (-4, 4) for z in (rr - 1.5, rr + 1.5)])); bein.append(v.rx(b, a))
    D["stativ"] = v.uni([ring] + bein)
    D["motor"] = v.uni([v.syl(v.X_M, v.X_M + 7.5, 0, 0, v.BELL / 2, 64), v.syl(v.X_M + 7.2, XP - 2, 0, 0, 5.6, 48), v.syl(XP - 2.2, XP, 0, 0, 5.8, 48), v.syl(v.X_M - 5, v.X_M + 1, 0, 0, .75)]); return D
def kjoling(P, rpm, Ai):
    """Luft gjennom motoren og sluttemperatur. Ai = fri åpning gjennom viklingene [mm2], ikke oppgitt av leverandøren."""
    w = rpm * 2 * np.pi / 60; dp = .5 * 1.2 * w * w * (RN**2 - 3.3**2) * 1e-6 * .6 + 150.; A = np.array([np.pi * 2.6**2, 4 * np.pi * 1.2**2 + 6., Ai, 4 * 3.2 * SPOR]) * .62e-6; m = np.sqrt(2 * 1.2 * dp / (1 / A**2).sum()); hA = .13 + .6 * m * 1006; q = .28 * P; C = 2.7
    T = 22 + q / hA; return m * 1e3, T, (C / hA * np.log((T - 22) / (T - 80)) if T > 80 else np.inf)
STILL = dict(rotor=90, nesekon=90, hus=90, halekon=90, munning=90, stativ=90)      # grader om y: hvilken side som ligger ned
def still(n, m):
    m = m.copy(); m.apply_transform(trimesh.transformations.rotation_matrix(np.radians(STILL[n]), (0, 1, 0))); m.apply_translation(-np.array([m.bounds[:, 0].mean(), m.bounds[:, 1].mean(), m.bounds[0, 2]])); return m
if __name__ == "__main__":
    D = deler(); u = g.UT / "stl/vifte_v2"; u.mkdir(parents=True, exist_ok=True); tot = 5.3
    for k, m in D.items():
        print("%-8s tett %s deler %d  %.2f g  x %.1f til %.1f  r %.2f" % (k, m.is_watertight, m.body_count, m.volume * 1.27e-3, *m.bounds[:, 0], np.hypot(m.vertices[:, 1], m.vertices[:, 2]).max()))
        if k != "motor": still(k, m).export(u / f"{k}.stl"); tot += m.volume * 1.27e-3 if k in ("rotor", "nesekon", "hus", "halekon") else 0
    I = lambda a, b: round(trimesh.boolean.intersection([D[a], D[b]], engine="manifold").volume, 3); print("vifte med motor %.1f g" % tot, "overlapp", {f"{a}/{b}": I(a, b) for a, b in (("rotor", "hus"), ("rotor", "motor"), ("motor", "hus"), ("halekon", "hus"), ("nesekon", "rotor"), ("munning", "hus"), ("munning", "stativ"), ("munning", "rotor"))})
    for rpm in (54500, 69300): a = blad(7, 8., RT, RN, 1.6, .95, 1000., rpm, 41); print("blad ved %d o/min: %.1f MPa, sikkerhet %.1f, tupp tåler %.0f g, farlig turtall %s" % (rpm, a["strekk"] + a["boy"], a["grense"], a["tupp"], a["farlig"]))
    for Ai in (4., 8., 14.):
        print("fri åpning i motoren %2.0f mm2:" % Ai, " | ".join("%s %.0f W: %.2f g/s, %.0f grader, 80 grader etter %.0f s" % (n, P, *kjoling(P, r, Ai)) for n, P, r in (("rolig", 13., 32000), ("12 m/s", 25., 41000), ("full gass", 57., 54500))))
    print("uten gjennomlufting:", [round(22 + .28 * P / .13) for P in (13, 25, 57)])
    if len(sys.argv) > 1:
        from motor_deler_kutt import kutt
        for n, m in D.items(): m.export(os.path.join(sys.argv[1], "v_" + n + ".stl"))
        kutt(D["hus"]).export(os.path.join(sys.argv[1], "v_hus_kutt.stl")); kutt(D["halekon"], 180, 360).export(os.path.join(sys.argv[1], "v_halekon_kutt.stl"))
