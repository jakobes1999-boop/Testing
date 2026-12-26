"""Bilde for telefon: YF-23-versjonen med én motor ved siden av KORP mini. python tegn_yf23.py <foto1.png> <foto2.png> <ut.png>"""
import json, sys, os, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt; from matplotlib.collections import PolyCollection
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); I, G, O, Y = "#12181d", "#6b7780", "#d9541e", "#46505f"; plt.rcParams.update({"font.family": "DejaVu Sans", "text.color": I})
A = json.load(open(R + "/sim/data/aero.json")); M = json.load(open(R + "/resultater/masse.json")); komma = lambda v, n=0: f"{v:.{n}f}".replace(".", ",")
def omriss(navn, akser):
    import shapely; from shapely.ops import unary_union; from shapely.geometry import Polygon
    if navn == "yf23": import yf23 as Q; m = Q.bygg_drift()[0]
    else: import cfd_skall_mini as Q, design_mini as d; vg, d.VHALE['k11'] = d.KAND['k11']; d.sett(**vg); m = Q.bygg_drift()[0]
    t = m.vertices[m.faces][:, :, akser]; u, v = t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]; k = np.abs(u[:, 0] * v[:, 1] - u[:, 1] * v[:, 0]) > 1e-3
    return unary_union([Polygon(q).buffer(.05) for q in t[k]]).simplify(.1)
def flate(a, g, dx, dy, c, snu=False):
    for q in (g.geoms if hasattr(g, "geoms") else [g]): x, y = np.array(q.exterior.coords).T; a.fill((y if snu else x) + dx, (-x if snu else y) + dy, color=c, lw=0)
def lengde(n): b = omriss(n, [0, 1]).bounds; return (b[2] - b[0]) / 10
if __name__ == "__main__":
    f1, f2, ut = sys.argv[1:4]; k, y = A["korp"], A["yf23"]; f = plt.figure(figsize=(7.2, 13.2), facecolor="white")
    f.text(.06, .967, "YF-23 med én motor", fontsize=25, weight="bold"); f.text(.06, .944, "Samme spenn, vifte og batteri som KORP mini", fontsize=13.5, color=G)
    for i, p in enumerate((f1, f2)): a = f.add_axes([0, .695 - i * .235, 1, .232]); a.imshow(plt.imread(p), aspect="auto"); a.axis("off")
    a = f.add_axes([.06, .235, .88, .205]); flate(a, omriss("korp", [0, 1]), -230, 45, O, True); flate(a, omriss("yf23", [0, 1]), 230, 0, Y, True); a.set_aspect("equal"); a.axis("off"); a.set_xlim(-470, 470)
    a.annotate("", (-450, -735), (-10, -735), arrowprops=dict(arrowstyle="<->", color=G)); a.text(-230, -765, "44 cm", ha="center", va="top", fontsize=11, color=G); a.annotate("", (10, -735), (450, -735), arrowprops=dict(arrowstyle="<->", color=G)); a.text(230, -765, "44 cm", ha="center", va="top", fontsize=11, color=G); a.set_ylim(-800, 10)
    T = [("", "KORP mini", "YF-23"), ("Vekt", f'{M["korp"]["m"] * 1000:.0f} g', f'{M["yf23"]["m"] * 1000:.0f} g'), ("Lengde", f'{lengde("korp"):.0f} cm', f'{lengde("yf23"):.0f} cm'), ("Toppfart", *(f'{q["tall"]["topp"] * 3.6:.0f} km/t' for q in (k, y))), ("Laveste fart", *(f'{q["tall"]["sakte"] * 3.6:.0f} km/t' for q in (k, y))), ("Flytid i rolig fart", *(f'{q["tall"]["best"]["min"]:.0f} min' for q in (k, y))), ("Stabilitetsmargin", *(f'{q["margin"] * 100:.0f} %' for q in (k, y)))]
    for i, (n, u, v) in enumerate(T):
        yy = .205 - i * .0245; w = "bold" if i == 0 else "normal"; f.text(.06, yy, n, fontsize=13, color=G); f.text(.60, yy, u, fontsize=13.5, ha="right", weight=w, color=O if i == 0 else I); f.text(.94, yy, v, fontsize=13.5, ha="right", weight=w, color=Y if i == 0 else I)
    f.text(.06, .022, "Fart og flytid er beregnet, ikke målt. Vekten av YF-23 er anslått fra modellen.\nFlytid regnet på 80 % av batteriet.", fontsize=10.5, color=G, va="center"); f.savefig(ut, dpi=150)
