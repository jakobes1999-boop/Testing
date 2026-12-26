"""Tallene til arket om 40 mm vifte med 17 blader. Alle varianter regnes likt, med luften bladene stenger for. python motor_varianter.py -> resultater/motor_varianter.json"""
from motor_ideer import *; from scipy.optimize import brentq
def sperre(rt, B, t, rn=7.2, rpm=54500.): r = np.linspace(rn, rt, 30); b = np.arctan2(rpm * 2 * np.pi / 60 * r / 1e3 * .75, 36.); return float(np.average(B * t / np.cos(b) / (2 * np.pi * r), weights=r))
Kb = lambda s: .25 * ((1 / (1 - s))**2 - 1); K0 = Kb(sperre(17.35, 7, .88))
def var(navn, rt, ri, B, c, t, K, m, dy=35, s4=False):
    wh = .3 * 14.8 * .8 if s4 else WH; mot = Motor(U=14.8 if s4 else 11.1); rpm = 68000. if s4 else 54500.; v = Vifte(rt=rt, ri=ri, B=B, c=c, kl=ri - rt, K=K + Kb(sperre(rt, B, t, rpm=rpm)) - K0, rpm=rpm, mot=mot, Pa=41 * (rpm / 54500.)**3)
    dDA = max(0, .12 * np.pi / 4 * ((dy + 5.6)**2 - 41**2) * 1e-6) if dy > 35 else 0; a = fly(v, m=m, dDA=dDA, wh=wh, navn=navn); V = a["bestV"]; W = m / 1000 * G; D = .5 * RHO * V * V * (S * CD(W / (.5 * RHO * V * V * S)) + dDA)
    r = brentq(lambda r: v.punkt(r, V)[0] - D, 9e3, 5e4); a.update(tone_full=B * a["rpm"] / 6e4, tone_rolig=B * r / 6e4, rpm_rolig=r); return a
if __name__ == "__main__":
    R = [var("I dag", 17.35, 17.7, 7, 8., .88, .3, 219.6), var("35 mm glatt, 7 blader", 17.5, 17.7, 7, 8., .88, .15, 221.1), var("40 mm, 7 blader", 19.8, 20., 7, 7., .9, .15, 224.), var("40 mm, 17 blader", 19.8, 20., 17, 4.5, .55, .15, 224.), var("40 mm, 17 blader, 4S", 19.8, 20., 17, 4.5, .55, .15, 230., s4=True) if False else None]
    R = [r for r in R if r] + [var("35 mm glatt, 4S", 17.5, 17.7, 7, 8., .88, .15, 227.1, s4=True), var("40 mm, 17 blader, 4S", 19.8, 20., 17, 4.5, .55, .15, 230., 40, True)]; R[2:4] = [var("40 mm, 7 blader", 19.8, 20., 7, 7., .9, .15, 224., 40), var("40 mm, 17 blader", 19.8, 20., 17, 4.5, .55, .15, 224., 40)]
    for a in R: print(f"{a['navn']:24s} skyv {a['skyv']:4.0f} {a['W']:4.0f} W {a['rpm']:.0f} topp {a['topp']:3.0f} flytid {a['best']:4.1f} @{a['bestV']} tone {a['tone_full']:.1f}/{a['tone_rolig']:.1f} kHz")
    json.dump(R, open(HER + "/../resultater/motor_varianter.json", "w"), indent=1, default=float)
