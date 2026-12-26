"""40 mm vifte med 17 tynne blader, 11 ledeskovler i aluminium og glatt kanal. Samme motor som før (LAVA 1104 5500 KV).
11 skovler mot 17 blader gir et lydmønster som i teorien ikke forplanter seg i en så trang kanal. python vifte_stille.py [mappe til bildedeler]"""
import sys, os, json, numpy as np, trimesh, vifte_mini as v, geometry_mini as g, fremdrift as f
v.RI, v.RT, v.B, v.C, v.BS, v.CS = 20.0, 19.8, 17, 4.5, 11, 7.0; ETA, K = .74, .15; v.A = np.pi * (v.RI**2 - v.RN**2) * 1e-6
v.T0 = f.vifte(v.P, 0, .9, v.A, eta=v.ETAM * ETA, K=K + .13) / 1000 * 9.81; v.VE = np.sqrt(v.T0 / (1.225 * .9 * v.A)); v.VX = .9 * v.VE; v.DP = .5 * 1.225 * (v.VE**2 + (K + .13) * v.VX**2); v.K_ = v.DP / (ETA * 1.225 * v.W)
RI, RT, RN, RF, LR, XP = v.RI, v.RT, v.RN, v.RF, v.LR, v.X_P; e = np.linspace(0, np.pi / 2, 16); NL = 12.
def deler():
    D = {}; nav = v.dreid([(0, 0)] + [(x, RF + (RN - RF) * np.sin(np.pi / 2 * min(1, x / (LR - 1.5)))**1.3) for x in np.linspace(0, LR, 14)] + [(LR, 0)])
    bl = v.skovl(v.rotorkant, RF - .4, RT, v.C, 4.6, lambda r: np.interp(r, [RN, RT], [.45, .32]), 1)      # pluss 0,2 mm fast tykkelse: 0,5-0,65 mm
    D["rotor"] = v.dif(v.uni([nav] + [v.rx(bl, 2 * np.pi * k / v.B) for k in range(v.B)]), v.syl(-1, LR - 2.4, 0, 0, 4.6, 64), v.syl(-1, LR + 1, 0, 0, .8), *v.hull(2.5, -1, LR + 1, 2.2))
    D["nesekon"] = v.dif(v.uni([v.dreid([(-NL, 0)] + [(-NL * np.cos(a), RF * .99 * np.sin(a)) for a in e[1:]] + [(0, 0)]), v.syl(-.5, 3, 0, 0, 4.5, 64)]), v.dreid([(-NL + 1.1, 0)] + [((-NL + 1.1) * np.cos(a), 3.7 * np.sin(a)) for a in e[1:]] + [(4, 3.7), (4, 0)]))
    sk = v.skovl(v.statorkant, RN - .8, RI - .3, v.CS, XP + 4.4, lambda r: .6, 1); plate = v.dreid([(XP, 0), (XP, RN), (XP + 9, RN), (XP + 9, 0)]); ring = v.dif(v.syl(XP - .5, XP + 9, 0, 0, RI, 160), v.syl(XP - 2, XP + 10, 0, 0, RI - .7, 160))
    D["skovler_aluminium"] = v.dif(v.uni([plate, ring] + [v.rx(sk, 2 * np.pi * k / v.BS) for k in range(v.BS)]), v.syl(XP + 2, XP + 12, 0, 0, RN - .8, 64), *v.hull(4.5, XP - 1, XP + 3, 2.2), v.syl(XP - 1, XP + 3, 0, 0, 2.2))
    a = np.linspace(-45, -3, 40); s = (a + 45) / 42; r = RI + 7. * (1 - s)**2.4; t = np.linspace(0, 1, 16); x1 = XP + 9; inn = [(p, q) for p, q in zip(a, r)] + [(XP - .6, RI), (XP - .6, RI + .15), (x1 + .1, RI + .15), (x1 + .1, RI - .7)] + [(x1 + .1 + 30 * q, RI - .7 - 1.0 * (3 * q * q - 2 * q**3)) for q in t[1:]]
    D["kanal"] = v.dreid(inn + [(x1 + 30.1, RI - .7)] + [(x1 + 4, RI + 1.), (XP - 3, RI + 1.)] + [(p, q + .9) for p, q in zip(a[::-1], r[::-1])])
    D["halekon"] = v.dif(v.uni([v.dreid([(x1, 0), (x1, RN), (x1 + 6, 6.2), (x1 + 13, 3.9), (x1 + 19, 1.2), (x1 + 19, 0)]), v.syl(x1 - 3, x1 + .5, 0, 0, RN - .9, 64)]), v.dreid([(x1 - 4, 0), (x1 - 4, RN - 1.7), (x1 + 1, RN - 1.7), (x1 + 6, 5.2), (x1 + 13, 2.9), (x1 + 15, 0)]))
    D["motor"] = v.uni([v.syl(v.X_M, v.X_M + 7.5, 0, 0, v.BELL / 2, 64), v.syl(v.X_M + 7.2, XP - 2, 0, 0, 5.6, 48), v.syl(XP - 2.2, XP, 0, 0, 5.8, 48), v.syl(v.X_M - 5, v.X_M + 1, 0, 0, .75)]); return D
if __name__ == "__main__":
    print("T0 %.0f g ved viften, Vx %.1f Ve %.1f m/s" % (v.T0 / 9.81e-3, v.VX, v.VE)); D = deler(); u = g.UT / "stl/vifte_stille"; u.mkdir(parents=True, exist_ok=True); tot = 5.3
    for r in (RN, 14.9, RT): t = v.trekant(r); print("r %.1f vinkel %s  DF %.2f Re %.0f" % (r, np.degrees(v.rotorkant(r)).round(1), t["DF"], t["Re"]))
    for k, m in D.items():
        ro = 2.68 if "alum" in k else 1.27; tot += 0 if k == "motor" else m.volume * ro * 1e-3 * (.55 if k == "kanal" else 1); print("%-18s tett %s deler %d  %.2f g  x %.1f til %.1f  r %.2f" % (k, m.is_watertight, m.body_count, m.volume * ro * 1e-3, *m.bounds[:, 0], np.hypot(m.vertices[:, 1], m.vertices[:, 2]).max()))
        if k != "motor": m.export(u / f"{k}.stl")
    print("sum med motor %.1f g (kanalen i LW-PLA)" % tot); I = lambda a, b: round(trimesh.boolean.intersection([D[a], D[b]], engine="manifold").volume, 3); print("overlapp", {(a, b): I(a, b) for a, b in (("rotor", "kanal"), ("rotor", "motor"), ("rotor", "skovler_aluminium"), ("motor", "skovler_aluminium"), ("kanal", "skovler_aluminium"), ("halekon", "skovler_aluminium"))})
    if len(sys.argv) > 1:
        import motor_deler_kutt as q
        for n, m in D.items(): m.export(os.path.join(sys.argv[1], "s_" + n + ".stl"))
        q.kutt(D["kanal"]).export(os.path.join(sys.argv[1], "s_kanal_kutt.stl"))
