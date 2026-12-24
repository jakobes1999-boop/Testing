"""35 mm printet vifte til BETAFPV LAVA 1104 5500 KV på 3S. Bladform fra hastighetstrekanter (fri virvel), Lieblein/Carter for belastning og avvik.
Mål i mm, x bakover fra forkant av rotoren. Skriver STL til stl/vifte/ og web_vifte/vifte.json."""
import json, base64, numpy as np, trimesh, fremdrift as f, geometry_mini as g
RI, RT, RN, RF = 17.7, 17.35, 7.2, 5.4                       # kanalradius, bladspiss (klaring 0,35), nav bak og foran (kjegleformet)
B, BS, C, CS = 7, 5, 8.0, 12.0                      # blader, ledeskovler, korder
BELL, MOTOR_L = 14.2, 12.5                          # ANTATT motormål: må måles med skyvelære
NL = 10.                                             # lengde på nesekonen
VEGG = .8                                           # to striper med 0,4 mm dyse
LR, X_M = 8.5, 9.0                                  # lengde på rotornav, forkant av motorklokke
X_P = X_M + MOTOR_L                                 # motorplate i statoren
A = np.pi * (RI**2 - RN**2) * 1e-6; P, U_BATT, KV, RM, ETAM, ETAV = 57., 11.1, 5500, .23, .72, .75
I = P / U_BATT; RPM = KV * (U_BATT - I * RM); W = RPM * 2 * np.pi / 60
T0 = f.vifte(P, 0, .9, A, K=.3) / 1000 * 9.81; VE = np.sqrt(T0 / (1.225 * .9 * A)); VX = .9 * VE; DP = .5 * 1.225 * (VE**2 + .3 * VX**2)
RMID = np.sqrt((RT**2 + RN**2) / 2); K_ = DP / (ETAV * 1.225 * W)          # r * Vtheta [m2/s]
def trekant(r):
    U = W * r / 1e3; Vt = K_ / (r / 1e3); b1, b2 = np.arctan2(U, VX), np.arctan2(U - Vt, VX); s = C / (2 * np.pi * r / B); w1, w2 = np.hypot(U, VX), np.hypot(U - Vt, VX)
    return dict(U=U, Vt=Vt, b1=b1, b2=b2, sol=s, w1=w1, DF=1 - w2 / w1 + Vt / (2 * s * w1), haller=w2 / w1, a=np.arctan2(Vt, VX), Re=w1 * C / 1e3 / 1.5e-5)
def skovl(kant, r0, r1, chord, x_mid, tmax, sgn, nr=9, n=22):
    """Blad med sirkelbue-middellinje. kant(r) -> metallvinkler inn/ut fra aksen [rad]; lofter seksjoner på sylindre."""
    s = .5 * (1 - np.cos(np.linspace(0, np.pi, n))); R = []
    for r in np.linspace(r0, r1, nr):
        k1, k2 = kant(r); v = k1 + (k2 - k1) * s; dx = np.r_[0, np.cumsum(np.diff(s) * np.cos((v[1:] + v[:-1]) / 2))]; dy = np.r_[0, np.cumsum(np.diff(s) * np.sin((v[1:] + v[:-1]) / 2))]
        q = chord / np.hypot(dx[-1], dy[-1]); dx, dy = dx * q, dy * q; t = tmax(r) * np.sqrt(np.clip(1 - (2 * np.clip(s, 0, 1)**.72 - 1)**2, 0, 1)) + .2 * np.minimum(1, 8 * s) ; t = t / 2
        x = np.r_[dx - t * np.sin(v), (dx + t * np.sin(v))[:0:-1]] - dx[-1] / 2 + x_mid; y = np.r_[dy + t * np.cos(v), (dy - t * np.cos(v))[:0:-1]] - dy[-1] / 2
        th = sgn * y / r; R.append(np.stack([x, r * np.sin(th), r * np.cos(th)], -1))
    m = g.loft(R); m.merge_vertices(); m.fix_normals(); return m
rx = lambda m, a: m.copy().apply_transform(trimesh.transformations.rotation_matrix(a, (1, 0, 0)))
def dreid(prof, n=120):
    """Omdreiningslegeme fra profil (x, r). Starter og slutter profilen på aksen lukkes den der, ellers er den en lukket ring."""
    p = np.array(prof, float); akse = p[0, 1] == 0 and p[-1, 1] == 0; q = p[1:-1] if akse else p; k = len(q); a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    V = np.concatenate([np.stack([np.full(n, x), r * np.cos(a), r * np.sin(a)], -1) for x, r in q]); F = []; J = np.arange(n); Jn = (J + 1) % n
    for u in range(k - 1 if akse else k): w = (u + 1) % k; F += [np.stack([u * n + J, w * n + J, w * n + Jn], -1), np.stack([u * n + J, w * n + Jn, u * n + Jn], -1)]
    if akse: V = np.r_[V, [[p[0, 0], 0, 0], [p[-1, 0], 0, 0]]]; F += [np.stack([np.full(n, k * n), J, Jn], -1), np.stack([np.full(n, k * n + 1), (k - 1) * n + Jn, (k - 1) * n + J], -1)]
    m = trimesh.Trimesh(V, np.concatenate(F)); m.fix_normals()
    if m.volume < 0: m.invert()
    return m
def syl(x0, x1, y, z, r, n=32): return g.stang((x0, y, z), (x1, y, z), r) if n == 10 else trimesh.creation.cylinder(r, segment=((x0, y, z), (x1, y, z)), sections=n)
def sjekk(L):
    for k, m in enumerate(L):
        if not m.is_volume: print('ikke volum', k, m.is_watertight, m.is_winding_consistent, m.volume, len(m.faces))
    return L
uni = lambda L: trimesh.boolean.union(sjekk(L), engine="manifold"); dif = lambda a, *L: trimesh.boolean.difference([a, *L], engine="manifold")
hull = lambda r, x0, x1, d: [syl(x0, x1, r * np.cos(a), r * np.sin(a), d / 2) for a in np.pi / 4 + np.arange(4) * np.pi / 2]
def rotorkant(r):
    t = trekant(max(r, RN)); t["b1"] = np.arctan2(W * r / 1e3, VX * (RI**2 - RN**2) / (RI**2 - RF**2)); th = t["b1"] - t["b2"]; dv = .26 * th / np.sqrt(t["sol"]); return t["b1"] - np.radians(1), t["b2"] - dv
def statorkant(r):
    a = trekant(max(r, RN))["a"]; return -a, .2 * a      # tar ut virvelen, litt overbøyd for avvik
def deler():
    D = {}
    nav = dreid([(0, 0)] + [(x, RF + (RN - RF) * np.sin(np.pi / 2 * min(1, x / (LR - 1.5)))**1.3) for x in np.linspace(0, LR, 14)] + [(LR, 0)]); bl = skovl(rotorkant, RF - .5, RT, C, 4.4, lambda r: np.interp(r, [RN, RT], [1.0, .75]), 1)
    D["rotor"] = dif(uni([nav] + [rx(bl, 2 * np.pi * k / B) for k in range(B)]), syl(-1, LR - 2.4, 0, 0, 4.6, 64), syl(-1, LR + 1, 0, 0, .8), *hull(2.5, -1, LR + 1, 2.2))
    # nesekon: limes i navet
    e = np.linspace(0, np.pi / 2, 16); D["nesekon"] = uni([dreid([(-NL, 0)] + [(-NL * np.cos(a), RF * .99 * np.sin(a)) for a in e[1:]] + [(0, 0)]), syl(-.5, 3, 0, 0, 4.5, 64)]); D["nesekon"] = dif(D["nesekon"], dreid([(-NL + 1.1, 0)] + [((-NL + 1.1) * np.cos(a), 3.7 * np.sin(a)) for a in e[1:]] + [(4, 3.7), (4, 0)]))
    # hus med stator og motorplate
    x1 = X_P + 12.5; hus = dif(syl(-3, x1, 0, 0, RI + VEGG, 120), syl(-4, x1 + 1, 0, 0, RI, 120))
    sk = skovl(statorkant, RN - .8, RI + .5, CS, X_P + 6.2, lambda r: 1.0, 1); plate = dreid([(X_P, 0), (X_P, RN), (X_P + 12.5, RN), (X_P + 12.5, 0)])
    st = uni([hus, plate] + [rx(sk, 2 * np.pi * k / BS) for k in range(BS)]); D["hus"] = dif(st, syl(X_P + 2, X_P + 14, 0, 0, RN - .8, 64), *hull(4.5, X_P - 1, X_P + 3, 2.2), syl(X_P - 1, X_P + 3, 0, 0, 2.2), g.boks(X_P - 3, 0, RI + .5, 5, 4.5, 4))
    D["halekon"] = uni([dreid([(X_P + 12.5, 0), (X_P + 12.5, RN), (X_P + 18, 6.1), (X_P + 24, 3.6), (X_P + 28, 1.2), (X_P + 28, 0)]), syl(X_P + 9.5, X_P + 13, 0, 0, RN - .9, 64)]); D["halekon"] = dif(D["halekon"], dreid([(X_P + 9, 0), (X_P + 9, RN - 1.7), (X_P + 13, RN - 1.7), (X_P + 18, 5.2), (X_P + 24, 2.6), (X_P + 25, 0)]))
    # innløpstrakt til benktest: avrundet leppe
    a = np.linspace(0, np.pi, 24); D["trakt"] = dreid([(-3, RI), (-3, RI + 1.6), (-6, RI + 1.6)] + [(-6 - 3.5 * np.sin(q) * 1.6, RI + 3.6 + 3.6 * np.cos(q)) for q in a] )
    D["motor"] = uni([syl(X_M, X_M + 7.5, 0, 0, BELL / 2, 64), syl(X_M + 7.2, X_P - 2, 0, 0, 5.6, 48), syl(X_P - 2.2, X_P, 0, 0, 5.8, 48), syl(X_M - 5, X_M + 1, 0, 0, .75)])
    return D
if __name__ == "__main__":
    print("strøm %.1f A, %.0f o/min, T0 %.0f g, Vx %.1f, Ve %.1f m/s, dP %.0f Pa, akseleffekt %.1f W av %.1f" % (I, RPM, T0 / 9.81e-3, VX, VE, DP, 1.225 * A * VX * K_ * W, P * ETAM))
    for r in (RN, RMID, RT): t = trekant(r); k = rotorkant(r); print("r %.1f" % r, {a: round(float(np.degrees(b) if a in ("a", "b1", "b2") else b), 2) for a, b in t.items()}, "metall", np.degrees(k).round(1))
    rho = 1270; w = 2 * np.pi / 60 * 12.6 * KV; sig = rho * w**2 * (RT**2 - RN**2) * 1e-6 / 2 / 1e6; print("spenning i bladrot ved tomgang 12,6 V: %.1f MPa, nav %.1f MPa, spissfart %.0f m/s" % (sig, rho * w**2 * RN**2 * 1e-12 + sig * B * .8 * C / (2 * np.pi * 8.5 * 1.6), w * RT / 1e3))
    D = deler(); ut = {}; (g.UT / "stl/vifte").mkdir(parents=True, exist_ok=True)
    for k, m in D.items():
        print("%-9s tett %s, deler %d, %.2f g PETG, x %.1f til %.1f, r %.2f, %d trekanter" % (k, m.is_watertight, m.body_count, m.volume * 1.27e-3, *m.bounds[:, 0], np.hypot(m.vertices[:, 1], m.vertices[:, 2]).max(), len(m.faces)))
        if k != "motor": m.export(g.UT / f"stl/vifte/{k}.stl")
        v = m.vertices[m.faces].reshape(-1, 3) if False else m.vertices; ut[k] = [base64.b64encode((v * 500).round().astype("<i2").tobytes()).decode(), base64.b64encode(m.faces.astype("<u2").tobytes()).decode()]
    o = trimesh.boolean.intersection([D["rotor"], D["hus"]], engine="manifold"); tot = 5.3 + sum(D[k].volume * 1.27e-3 for k in ("rotor", "nesekon", "hus", "halekon")); print("vifte med motor %.1f g" % tot); print("overlapp rotor/hus", o.volume, " motor/hus", trimesh.boolean.intersection([D["motor"], D["hus"]], engine="manifold").volume, " motor/rotor", trimesh.boolean.intersection([D["motor"], D["rotor"]], engine="manifold").volume)
    json.dump(dict(deler=ut, rpm=round(RPM), skyv=round(T0 / 9.81e-3), gram=round(tot, 1), a=round(float(trekant(RMID)["a"]), 3)), open(g.UT / "web_vifte/vifte.json", "w"))
