"""Bøyemoment i vingeroten og spenning i ringen rundt luftkanalen (tynn ring med motsatte momenter på sidene)."""
import numpy as np, vinge as v
C, F = v.trykk(20); s = (17 / 8)**2; k = (C[:, 1] > .2) & (C[:, 0] < 556) & (C[:, 0] > 150) & (C[:, 1] < 222); L = F[:, 2] * s
M = lambda y0: float((L * (C[:, 1] - y0))[k & (C[:, 1] > y0)].sum()); b, h, r = 5., 4.4, 19.8; W = b * h**2 / 6; Wr = np.pi / 4 * (2**4 - 1.5**4) / 2; m = M(18) / 2
print(f"moment ved y=18: {M(18):.0f} Nmm, ved panelskjøten y=75: {M(75):.0f} Nmm; kraft ute {float(L[k & (C[:, 1] > 75)].sum()):.1f} N")
print(f"ring {b}x{h} mm PETG: {m / W:.0f} MPa (50 tåles) hvis ringen bærer alt; karbonrør 4/3: {M(18) / Wr:.0f} MPa (600 tåles, forsiktig)")
A = 2 * (15 * 20)  # limt sokkel
print("landing/tippslag: røret ryker ved ca. %.0f N på vingetuppen" % (600 * Wr / (219 - 39)))
