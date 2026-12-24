"""Snittegning: sugeluker (lukket/åpen) og vippbar flat dyse (opp/ned)."""
import numpy as np, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, geometry_mini as g
from matplotlib.patches import Polygon, FancyArrowPatch, Circle, Rectangle
INK, SKALL, LUFT, ROD, GUL = "#14171a", "#2b3138", "#1f6fd6", "#c8161d", "#e5a11f"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 13}); fig, ax = plt.subplots(2, 2, figsize=(16, 9.6), facecolor="white")
def pil(a, p, q, c=LUFT, w=3, r=0., s=18): a.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=s, lw=w, color=c, connectionstyle=f"arc3,rad={r}", zorder=6, shrinkA=0, shrinkB=0))
def merk(a, t, p, q, ha="center"): a.annotate(t, p, q, ha=ha, va="center", color=INK, arrowprops=dict(arrowstyle="-", color=INK, lw=1), zorder=8)
x = np.linspace(262, 440, 200); u, l = g.halve(x, np.full(200, 14.)); kx = [262, 292, 332, 371, 440]; bunn = np.interp(x, kx, [-22, -17, -13, -14, -14]); topp = np.interp(x, kx, [2, 5, 11, 17, 17])
for a, aapen, t, un in ((ax[0, 0], 1, "Sugeluke åpen: start og lav fart", "Viften suger luken inn. Ekstra luft tar snarveien rett til viften."), (ax[0, 1], 0, "Sugeluke lukket: vanlig flyging", "Farten presser luft inn foran. Trykket og en svak fjær lukker luken.")):
    a.fill_between(x, topp + 1.2, u, color="#d4dade"); a.plot(x, u, color=SKALL, lw=4); a.plot(x, topp, color="#7a868f", lw=2.5)
    m = (x < 338) | (x > 366); xv, xh = x[x < 338], x[x > 366]
    for xx, mm in ((xv, x < 338), (xh, x > 366)): a.fill_between(xx, -l[mm], np.minimum(bunn[mm], 0) - .8, color="#d4dade"); a.plot(xx, -l[mm], color=SKALL, lw=4); a.plot(xx, bunn[mm], color="#7a868f", lw=2.5)
    zl = -np.interp(338, x, l); v = np.radians(24 * aapen); a.plot([338, 338 + 28 * np.cos(v)], [zl, zl + 28 * np.sin(v)], color=ROD, lw=6, solid_capstyle="round", zorder=7); a.add_patch(Circle((338, zl), 1.6, color=INK, zorder=8))
    a.add_patch(Rectangle((375, -14), 24, 31, fc="#eef1f3", ec=INK, lw=1.5)); a.add_patch(Rectangle((378, -13.4), 4, 29.8, color=ROD)); a.add_patch(Rectangle((378, -5), 21, 13, color="#8f979d")); a.text(389, 32, "Vifte", ha="center", weight="bold")
    for z0, z1 in ((-9, -2), (-2, 6)): pil(a, (266, z0), (325, z1), w=3 if not aapen else 2)
    if aapen: pil(a, (386, -33), (367, -5), ROD, 4, -.35, 24); pil(a, (372, -36), (359, -19), ROD, 4, -.15, 24)
    pil(a, (404, 2), (436, 2), w=5, s=26); merk(a, "Luke i 0,8 mm plast", (351, zl + (6 if aapen else 0)), (328, -37)); merk(a, "Hengsel av tape", (338, zl), (281, -37))
    a.set_xlim(258, 444); a.set_ylim(-42, 38); a.set_title(t + "\n", loc="left", weight="bold", size=17); a.text(0, 1.015, un, transform=a.transAxes, size=13, color="#4b545b")
def rot(p, v, c): p = np.array(p, float) - c; k, s = np.cos(v), np.sin(v); return np.stack([p[:, 0] * k - p[:, 1] * s, p[:, 0] * s + p[:, 1] * k], -1) + c
for a, gr, t, un in ((ax[1, 0], 15, "Klaffene opp: nesen opp", "Strålen skyver bakenden ned."), (ax[1, 1], -15, "Klaffene ned: nesen ned", "Strålen skyver bakenden opp.")):
    v = np.radians(gr); xb = np.linspace(585, 664, 60); w = np.clip((xb - 636) / 28, 0, 1); w = w * w * (3 - 2 * w); yo = np.where(xb < 636, np.interp(xb, [585, 636], [21.5, 17.6]), 17.6 - 8.8 * w); yi = 14.3 - 7.1 * w
    for s in (1, -1): a.fill_between(xb, 1.5 + s * yi, 1.5 + s * yo, color="#d4dade"); a.plot(xb, 1.5 + s * yo, color=SKALL, lw=4); a.plot(xb, 1.5 + s * yi, color="#7a868f", lw=2.5)
    a.add_patch(Rectangle((664, -6.5), 26, 16, fc="#eef1f3", ec="#9aa3aa", lw=1.2, zorder=1))
    for s in (1, -1): h = (664, 1.5 + s * 8); a.plot(*rot([h, (692, h[1])], v, h).T, color=ROD, lw=6, solid_capstyle="round", zorder=7); a.add_patch(Circle(h, 1.7, color=INK, zorder=8))
    h = (664, 9.5); arm = rot([(667, 9.5), (667, 22)], v, h); a.plot(*arm.T, color=INK, lw=4, zorder=8)
    hs = (632, 1.5); hal = rot([(612, 1.5), (668, 1.5)], v, hs); ha = rot([(632, 1.5), (632, 27)], v, hs); a.plot(*hal.T, color="#2f6fd0", lw=5, alpha=.45, zorder=5, solid_capstyle="round"); a.plot(*ha.T, color="#2f6fd0", lw=4, zorder=6); a.add_patch(Circle(hs, 2, color="#2f6fd0", zorder=8)); a.plot([ha[1][0], arm[1][0]], [ha[1][1], arm[1][1]], color=GUL, lw=3.5, zorder=9)
    pil(a, (588, 1.5), (606, 1.5), w=5, s=24); e = rot([(697, 1.5), (727, 1.5)], v, (664, 1.5)); pil(a, tuple(e[0]), tuple(e[1]), w=6, s=30); pil(a, (575, 20 if gr > 0 else -18), (575, -18 if gr > 0 else 20), ROD, 6, s=30)
    a.text(571, 1, "Bakenden\n" + ("ned" if gr > 0 else "opp"), ha="right", va="center", color=ROD, weight="bold"); merk(a, "Halen, styrt av sin servo", tuple(hal[0]), (606, -34)); merk(a, "Stag", tuple((ha[1] + arm[1]) / 2), (664, 45)); merk(a, "Arm på halen", tuple(ha[1]), (618, 45)); merk(a, "To like klaffer på 26 mm", tuple(rot([(680, -6.5)], v, (664, -6.5))[0]), (690, -34))
    a.set_xlim(545, 733); a.set_ylim(-41, 52); a.set_title(t + "\n", loc="left", weight="bold", size=17); a.text(0, 1.015, un, transform=a.transAxes, size=13, color="#4b545b")
for a in ax.flat: a.set_aspect("equal"); a.axis("off")
plt.subplots_adjust(.02, .01, .98, .93, .05, .2); plt.savefig(g.UT / "resultater/luker_og_dyse.png", dpi=130)
