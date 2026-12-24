"""Hva gir det å krympe flyet? Vifte, batteri, servoer og elektronikk er faste; skall, ribber, rør og lim følger størrelsen."""
import numpy as np, slanking as s
KR, HF = s.kropp[0] * 270, (s.hale[0] + s.fin[0]) * 200; S0, Sf = .1058, .0
fast = 15 + 7 + 7 + 3.5 + 10 + 3 + 47                    # vifte, regulator, servoer, mottaker/gyro, sugeluker, batteri
def vekt(sv, sk, sh, ribb=22, lim=10, kabel=8, ror=12, saale=3, fest=2):
    """sv vinge, sk kropp (lengde), sh hale: lineær skala. Vingens overflate er ca. 0,150 m2 av 0,287"""
    vinge, kropp = .150 * 270, KR - .150 * 270; m = (KR + HF)
    return fast + vinge * sv**2 + kropp * sk + HF * sh**2 + ribb * (.5 * sk + .5 * sv) + lim * (sk + sv) / 2 + ror * sv + kabel * sk + saale + fest
v = lambda m, Sr: (2 * m / 1000 * 9.81 / (1.225 * S0 * Sr * 1.0084))**.5
print("nå %.1f g" % vekt(1, 1, 1))
for n, a in (("alt 95 %", (.95, .95, .95)), ("alt 90 %", (.9, .9, .9)), ("kun kropp 90 %", (1, .9, 1)), ("kun vinge 90 %", (.9, 1, 1)), ("kun hale og finner 90 %", (1, 1, .9))):
    m = vekt(*a); Sr = a[0]**2; print(f"{n:26s} {m:5.1f} g ({m-vekt(1,1,1):+.1f})  spenn {44*a[0]:.0f} cm  landing {v(m, Sr):.2f} m/s (nå {v(vekt(1,1,1),1):.2f})  start {100*((m**2/Sr)/(vekt(1,1,1)**2)-1):+.0f} %")
