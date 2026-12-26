"""Passer viften i flykroppen? Største rør (viftehus) som går inn i skroget ved vifta, og hvor mye 40 mm-utgaven stikker ut. python passer.py"""
import numpy as np, trimesh, cfd_skall_mini as c, design_mini as d, yf23 as Y; from scipy.optimize import brentq
vg, d.VHALE["k11"] = d.KAND["k11"]; d.sett(**vg); K = c.bygg(0., 0., "k11"); F = Y.bygg(0., 0.)
def ute(m, x0, x1, z, r): s = trimesh.creation.cylinder(r, segment=((x0, 0, z), (x1, 0, z)), sections=96); o = trimesh.boolean.difference([s, m], engine="manifold"); return o.volume if len(o.faces) else 0.
def storst(m, x0, x1): return max((brentq(lambda r: ute(m, x0, x1, z, r) - 1., 8, 45), z) for z in np.arange(-2, 5.1, .5))
def tverr(m, x):
    s = m.section((1, 0, 0), (x, 0, 0)).to_2D()[0] if False else m.section((1, 0, 0), (x, 0, 0)).vertices; q = s[abs(s[:, 1]) < 3]; return q[:, 2].min(), q[:, 2].max()
for n, m, xv in (("KORP mini", K, 392.), ("YF-23", F, Y.VIFTE)):
    b = max(((brentq(lambda r: ute(m, xv - 3, xv + 31, z, r) - 1., 15, 30, xtol=.05), z) for z in (0., 1., 2., 3.))); print(n, "x=%.0f største husdiameter %.1f mm, senter z %.0f. 40 mm-viften trenger 41,8 og dagens 37,4" % (xv, 2 * b[0], b[1]), "stikker ut %.0f mm3" % ute(m, xv - 3, xv + 31, b[1], 20.9))
