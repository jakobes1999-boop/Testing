"""Hvilken viftegeometri gir mest skyvekraft for samme effekt? Tapsmodell pr. bladrad (Lieblein-profiltap med lav-Re-tillegg, vegg- og sekundærtap,
spissklaring), midlet over tre radier. Gir forskjeller mellom varianter; absolutt nivå er usikkert (+-10 %)."""
import itertools, numpy as np, fremdrift as f
RHO, NU = 1.225, 1.5e-5
def rad(b1, b2, V1, sig, c, h, q=None):  # tapskoeffisient (av inngående dynamisk trykk) for en bladrad
    bm = np.arctan((np.tan(b1) + np.tan(b2)) / 2); D = 1 - np.cos(b1) / np.cos(b2) + np.cos(b1) * abs(np.tan(b1) - np.tan(b2)) / (2 * sig)
    if q: D = 1 - q + np.cos(b1) * abs(np.tan(b1) - np.tan(b2)) / (2 * sig)  # q = W2/W1 når navet vider seg ut
    th = (.0045 + .008 * D**2 + (.06 * (D - .5)**2 * 4 if D > .5 else 0)) * (2.5e5 / (V1 * c / NU))**.4
    CL = 2 / sig * np.cos(bm) * abs(np.tan(b1) - np.tan(b2)); CDx = .020 * (c / sig) / h + .018 * CL**2
    return 2 * th * sig / np.cos(b2) * (np.cos(b1) / np.cos(b2))**2 + CDx * sig * np.cos(b1)**2 / np.cos(bm)**3, D
def regn(rt=15.2, rn=7.2, B=7, c=9., kl=.35, rpm=54500., stator=True, P=57., etam=.72, V0=0., K=.3, forh=.9, rn1=None):
    rn1 = rn1 or rn; A1 = (rt**2 - rn1**2) / (rt**2 - rn**2)  # rn1 = navradius ved forkant
    A = np.pi * (rt**2 - rn**2) * 1e-6; h = (rt - rn) / 1e3; W = rpm * 2 * np.pi / 60; eta = .75
    for _ in range(40):
        g_ = lambda Ve: .5 * RHO * forh * A * Ve * (Ve**2 - V0**2 + K * (Ve * forh)**2) - P * etam * eta
        lo, hi = max(V0, 1), 200.
        for _ in range(50): mi = (lo + hi) / 2; lo, hi = (mi, hi) if g_(mi) < 0 else (lo, mi)
        Ve = lo; Vx = forh * Ve; Kv = P * etam / (RHO * A * Vx) / W; e = []; Ds = []
        for r in np.linspace(rn, rt, 7)[1::2]:
            U = W * r / 1e3; Vt = Kv / (r / 1e3); r1 = np.sqrt(rt**2 - (rt**2 - r**2) * A1); U1 = W * r1 / 1e3; b1, b2 = np.arctan2(U1, Vx / A1), np.arctan2(U - Vt, Vx); W1 = np.hypot(U1, Vx / A1); q = np.hypot(U - Vt, Vx) / W1; sig = B * c / (2 * np.pi * r)
            w, D = rad(b1, b2, W1, sig, c / 1e3, h, q); tap = w * .5 * W1**2; Ds.append(D); a = np.arctan2(Vt, Vx); V2 = np.hypot(Vt, Vx)
            if stator: ws, _ = rad(a, 0., V2, 5 * 12 / (2 * np.pi * r), .012, h); tap += ws * .5 * V2**2
            else: tap += .5 * Vt**2
            e.append(1 - tap / (U * Vt))
        ny = np.clip(np.mean(e) - 1.8 * kl / (h * 1e3), .2, .95); eta = .5 * eta + .5 * ny
    return dict(T=RHO * forh * A * Ve * (Ve - V0) / 9.81 * 1000, eta=eta, D=max(Ds), Ut=W * rt / 1e3)
if __name__ == "__main__":
    vis = lambda n, **k: (lambda a, b: print(f"{n:40s} ro {a['T']:5.0f} g  13 m/s {b['T']:4.0f} g  virkningsgrad {a['eta']:.2f}  belastning {a['D']:.2f}  spiss {a['Ut']:.0f} m/s"))(regn(**k), regn(V0=13., **k))
    vis("tegnet: 30 mm, 7 blader, 0,35 klaring"); vis("uten ledeskovler", stator=False); vis("klaring 0,2 mm", kl=.2); vis("klaring 0,5 mm", kl=.5)
    for B, c in ((3, 12.), (4, 10.), (5, 9.), (5, 11.), (6, 9.), (9, 9.), (11, 7.), (12, 9.)): vis(f"{B} blader, korde {c:.0f}", B=B, c=c)
    for rpm in (40e3, 47e3, 62e3, 70e3): vis("turtall %.0f" % rpm, rpm=rpm)
    for D in (32, 34, 35, 36, 38, 40): 
        best = max(((B, c) for B in (4, 5, 6, 7, 8, 9) for c in (7., 8., 9., 10., 11., 12., 13.)), key=lambda q: regn(rt=D / 2 + .2, B=q[0], c=q[1])["T"] - 200 * max(0, regn(rt=D / 2 + .2, B=q[0], c=q[1])["D"] - .55)); vis(f"{D} mm, {best[0]} blader, korde {best[1]:.0f}", rt=D / 2 + .2, B=best[0], c=best[1])
