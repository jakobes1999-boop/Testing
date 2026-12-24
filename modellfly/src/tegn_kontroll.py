import numpy as np, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, design_mini as d
from matplotlib.patches import Polygon, Circle
SURF, INK, INK2, BODY, UP, DOWN, OPT = "#fcfcfb", "#0b0b0b", "#52514e", "#e9e8e3", "#2a78d6", "#eb6834", "#b5b4ab"
AKT = "#4a3aa7"
plt.rcParams.update({"font.family": "DejaVu Sans", "text.color": INK}); tan = lambda g: np.tan(np.radians(g))
def P(x, y, s): return np.c_[s * np.asarray(y, float), -np.asarray(x, float)]   # nese opp
def hale(s): h = d.HALE; D = (h["y1"] - h["y0"]) * tan(h["sweep"]); return P([h["x_le"], h["x_le"] + D, h["x_le"] + D + h["ct"], h["x_le"] + h["cr"]], [h["y0"], h["y1"], h["y1"], h["y0"]], s)
def flap(s): f = d.FLAPERON; return P([d.X_TE - f["chord"]] * 2 + [d.X_TE] * 2, [f["y0"], f["y1"], f["y1"], f["y0"]], s)
def finne(s, ror=False):
    f = d.FINNE; D = f["h"] * tan(f["sweep"]); yt = f["y"] - f["h"] * np.sin(np.radians(f["cant"])); xr, xt = f["x_le"] + f["cr"], f["x_le"] + D + f["ct"]
    return P([xr - f["ror"], xt - f["ror"] * .7, xt, xr], [f["y"], yt, yt, f["y"]], s) if ror else P([f["x_le"], f["x_le"] + D, xt, xr], [f["y"], yt, yt, f["y"]], s)
def fly(a, farger={}):
    x = np.linspace(0, d.X_TE, 400); y = d.y_kant(x)
    for s in (1, -1):
        a.add_patch(Polygon(hale(s), fc=farger.get(("hale", s), BODY), ec=INK2, lw=1.1, zorder=2))
        a.add_patch(Polygon(P(np.r_[x, d.X_TE, d.BAK["x1"], d.BAK["x1"], 0], np.r_[y, d.BAK["y"], d.BAK["y"] - 8, 0, 0], s), fc=BODY, ec=BODY, lw=.5, zorder=3))
        a.plot(*P(np.r_[x, d.X_TE, d.BAK["x1"], d.BAK["x1"]], np.r_[y, d.BAK["y"], d.BAK["y"] - 8, 0], s).T, color=INK2, lw=1.1, zorder=4)
        a.add_patch(Polygon(flap(s), fc=farger.get(("flap", s), BODY), ec=INK2, lw=1.1, zorder=5))
        a.add_patch(Polygon(finne(s), fc="#dad9d3", ec=INK2, lw=1, zorder=6)); a.add_patch(Polygon(finne(s, True), fc=farger.get(("ror", s), "#dad9d3"), ec=INK2, lw=1, zorder=7))
    n = d.DYSE; a.add_patch(Polygon(np.r_[P([n["x0"], n["x1"]], [n["r0"], n["r1"]], 1), P([n["x1"], n["x0"]], [n["r1"], n["r0"]], -1)], fc=farger.get(("dyse", 1), "#c3c2b7"), ec=INK2, lw=1, zorder=5))
    a.set_aspect("equal"); a.axis("off")
fig = plt.figure(figsize=(14, 13.2), facecolor=SURF)
fig.text(.04, .963, "Kontrollflatene på KORP mini", fontsize=20, weight="bold"); fig.text(.04, .94, "Sett ovenfra, 40 cm spenn. Forslag tegnet fra designmålene, ikke ferdig simulert", fontsize=11.5, color=INK2)
a = fig.add_axes([.04, .37, .92, .56]); F = {}
for s in (1, -1): F["flap", s] = F["hale", s] = AKT; F["ror", s] = OPT
F["dyse", 1] = OPT; fly(a, F); a.set_xlim(-560, 560); a.set_ylim(-740, 15)
def lab(t, sub, xy, to, ha):
    a.annotate("", xy, to, arrowprops=dict(arrowstyle="-", color=INK2, lw=1, shrinkA=4), zorder=9); k = 8 if ha == "left" else -8
    a.text(to[0] + k, to[1] + 8, t, ha=ha, va="center", fontsize=13, weight="bold"); a.text(to[0] + k, to[1] - 10, sub, ha=ha, va="top", fontsize=10.8, color=INK2, linespacing=1.4)
lab("Flaperon, 2 stk.", "Balanseror og flaps i samme flate.\nÉn servo på hver vinge", (165, -539), (255, -360), "left")
lab("Haleflate, 2 halvdeler", "Hele flaten vipper og styrer nesen\nopp og ned. Én felles servo", (100, -655), (255, -605), "left")
lab("Finner, 2 stk.", "Faste. Holder nesen rett fram", tuple(finne(-1)[:2].mean(0)), (-255, -330), "right")
lab("Sideror (valgfritt)", "Ikke nødvendig på mini", tuple(finne(-1, True).mean(0)), (-255, -465), "right")
lab("Vippbar dyse (senere)", "Thrust vectoring på 60 cm-flyet", (-10, -670), (-255, -635), "right")
sm = [("Nesen opp", {("hale", 1): UP, ("hale", -1): UP}, "Halens bakkant opp"), ("Rull mot høyre", {("flap", 1): UP, ("flap", -1): DOWN}, "Høyre opp, venstre ned"),
      ("Start og landing", {("flap", 1): DOWN, ("flap", -1): DOWN, ("hale", 1): UP, ("hale", -1): UP}, "Begge ned 10–20°,\nhalen balanserer")]
for i, (t, f, u) in enumerate(sm):
    b = fig.add_axes([.06 + i * .31, .085, .25, .215]); fly(b, f); b.set_xlim(-330, 330); b.set_ylim(-765, 10)
    for (k, s), c in f.items():
        q = (flap(s) if k == "flap" else hale(s)).mean(0); b.text(q[0] + (70 if k == "hale" else 0) * s, q[1] - (42 if k == "flap" else 0), "▲" if c == UP else "▼", ha="center", va="center", fontsize=12, color=INK, zorder=10)
    fig.text(.185 + i * .31, .325, t, ha="center", fontsize=14, weight="bold"); fig.text(.185 + i * .31, .072, u, ha="center", va="top", fontsize=11, color=INK2)
fig.text(.04, .012, "▲ Blå i de små figurene: bakkanten går opp      ▼ Oransje: bakkanten går ned", fontsize=11)
fig.text(.04, .918, "■", color=AKT, fontsize=14); fig.text(.058, .919, "Bevegelig, trengs på mini", fontsize=11); fig.text(.235, .918, "■", color=OPT, fontsize=14); fig.text(.253, .919, "Valgfritt eller senere", fontsize=11)
fig.savefig("../resultater/kontrollflater_mini.png", dpi=125, facecolor=SURF)
