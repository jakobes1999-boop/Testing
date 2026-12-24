"""Snittegning: sugeluker (lukket/åpen) og vippbar dyse (opp/ned)."""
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
def rot(p, v, c=(652, 1.5)): p = np.array(p, float) - c; k, s = np.cos(v), np.sin(v); return np.stack([p[:, 0] * k - p[:, 1] * s, p[:, 0] * s + p[:, 1] * k], -1) + c
for a, gr, t, un in ((ax[1, 0], 15, "Dysen opp: nesen opp", "Strålen skyver bakenden ned."), (ax[1, 1], -15, "Dysen ned: nesen ned", "Strålen skyver bakenden opp.")):
    v = np.radians(gr); xb = np.array([585, 646]); a.fill_between(xb, [16.5, 16.5], [24.5, 22], color="#d4dade"); a.fill_between(xb, [-21, -17.5], [-13.5, -13.5], color="#d4dade"); a.plot(xb, [24.5, 22], color=SKALL, lw=4); a.plot(xb, [-21, -17.5], color=SKALL, lw=4)
    for s in (1, -1):
        a.plot([585, 644], [1.5 + s * 14.5] * 2, color="#7a868f", lw=2.5); w = np.linspace(-.42, .42, 20); k = np.stack([652 + 18.2 * np.sin(w), 1.5 + s * 18.2 * np.cos(w)], -1); a.plot(*k.T, color="#5b6670", lw=5, solid_capstyle="butt")
        h = np.r_[np.stack([652 + 20.4 * np.sin(w), 1.5 + s * 20.4 * np.cos(w)], -1), [[692, 1.5 + s * 14.5]]]; a.plot(*rot(h, v).T, color=INK, lw=4)
    a.add_patch(Circle((652, 1.5), 2.4, color=ROD, zorder=8)); st = rot([(664, 30)], v)[0]; f0 = rot([(662, 21)], v)[0]; a.plot([f0[0], st[0]], [f0[1], st[1]], color=INK, lw=4); a.add_patch(Rectangle((600, 24), 20, 11, color="#2f6fd0")); sx = 612 + (st[0] - 664); a.plot([612, sx], [34, 43], color="#2f6fd0", lw=5); a.plot([sx, st[0]], [43, st[1]], color=GUL, lw=3.5, zorder=7)
    pil(a, (590, 1.5), (640, 1.5), w=5, s=26); e = rot([(694, 1.5), (728, 1.5)], v); pil(a, tuple(e[0]), tuple(e[1]), w=6, s=30); pil(a, (628, 1.5 - 24 * np.sign(gr) + (8 if gr < 0 else 0)) if False else (575, 20 if gr > 0 else -18), (575, -18 if gr > 0 else 20), ROD, 6, s=30)
    a.text(571, 1, "Bakenden\n" + ("ned" if gr > 0 else "opp"), ha="right", va="center", color=ROD, weight="bold"); merk(a, "Servo 2,5 g", (610, 30), (590, 46)); merk(a, "Stag", ((sx + st[0]) / 2, (43 + st[1]) / 2), (640, 53)); merk(a, "Hengsel på hver side", (652, 1.5), (632, -34)); merk(a, "Kuleskjøt holder tett", (653, -16.7), (694, -34))
    a.set_xlim(545, 733); a.set_ylim(-41, 57); a.set_title(t + "\n", loc="left", weight="bold", size=17); a.text(0, 1.015, un, transform=a.transAxes, size=13, color="#4b545b")
for a in ax.flat: a.set_aspect("equal"); a.axis("off")
plt.subplots_adjust(.02, .01, .98, .93, .05, .2); plt.savefig(g.UT / "resultater/luker_og_dyse.png", dpi=130)
