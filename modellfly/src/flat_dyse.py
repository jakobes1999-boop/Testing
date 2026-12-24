"""Rund mot rektangulær dyse: skyvekraft, tap og styremoment."""
import numpy as np, fremdrift as f
A = f.areal(30, 13); Au = .9 * A
def tap(P, D, L, ov): return .022 * L * P / (4 * Au) + ov          # friksjon i siste 60 mm + overgang rund->flat
r = np.sqrt(Au / np.pi); rund = tap(2 * np.pi * r, 0, .060, 0)
print("utløp %.0f mm2, rund diameter %.1f mm" % (Au * 1e6, 2e3 * r))
for navn, b in (("rund", None), ("flat 30 mm", .030), ("flat 36 mm", .036), ("flat 44 mm", .044)):
    if b is None: K = rund; t = "Ø%.0f" % (2e3 * r)
    else: h = Au / b; K = tap(2 * (b + h), 0, .060, .04); t = "%.0f x %.1f" % (b * 1e3, h * 1e3)
    dK = K - rund; print(f"{navn:12s} {t:10s}", " ".join("V=%d: %.0f g (%+.1f %%)" % (V, f.vifte(110, V, .9, A, K=.3 + dK), 100 * (f.vifte(110, V, .9, A, K=.3 + dK) / f.vifte(110, V, .9, A, K=.3) - 1)) for V in (0, 6, 13)))
T = .150 * 9.81; a = .295
for v in (10, 15, 20): print("vinkel %d: moment ved 6 m/s %.3f Nm; tapt fremdrift %.1f %%" % (v, T * np.sin(np.radians(v)) * a, 100 * (1 - np.cos(np.radians(v)))))
print("kraft på klaff kg*cm", .150 * np.sin(np.radians(15)) * 1.25, " klaffer+sidevegger g", (2 * 36 * 25 + 2 * 25 * 18) * .8 * 1.24e-3)
