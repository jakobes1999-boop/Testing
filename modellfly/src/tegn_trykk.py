"""To bilder til telefon: (1) trykk rundt flyet fra siden, (2) hvor frisk luften er ved hver innløpsplassering. Fra CFD, 8 m/s, lukket innløp."""
import sys, json, numpy as np, pyvista as pv, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt; from pathlib import Path; from matplotlib.colors import LinearSegmentedColormap
R = Path(__file__).resolve().parent.parent; sys.path[:0] = [str(R / "cfd")]; C = Path("/tmp/claude-0/s/830083750127/scratchpad/cfdmini")
import strom, geometry_mini as g, design_mini as d, innlop_varianter as iv
V, q = 8., 32.; BLEK, SV, SKR = "#5d6b75", "#10181d", "#2b343b"   # q uten tetthet: 0,5 V^2
DIV = LinearSegmentedColormap.from_list("d", ["#184f95", "#3987e5", "#9ec5f4", "#f0efec", "#f3a9a9", "#e34948", "#9c2322"]); SEK = LinearSegmentedColormap.from_list("s", ["#0d366b", "#256abf", "#6da7ec", "#b7d3f6", "#f3f8fe"])
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 15, "text.color": SV, "axes.edgecolor": "none"}); inni = g.kortnese(g.hoved(140, 60), 45.)
def prov(G, P):
    s = pv.PolyData(P.reshape(-1, 3) / 1e3).sample(G); k = s["vtkValidPointMask"].astype(bool); U = np.where(k[:, None], s["U"], np.nan); p = np.where(k, s["p"], np.nan); return p / q, (p + .5 * (U**2).sum(1)) / q, U
G = {a: strom.les(str(C / f"k10_a{a}"))[0] for a in (4, 20)}
# --- 1: siden
f, ax = plt.subplots(2, 1, figsize=(10, 13.2)); f.subplots_adjust(left=.03, right=.97, top=.855, bottom=.115, hspace=.27)
X, Zz = np.meshgrid(np.linspace(-30, 730, 760), np.linspace(-150, 170, 320))
for a_, a, t in ((ax[0], 4, "Rolig flyging, nesen 4° opp"), (ax[1], 20, "Landing, nesen 20° opp")):
    P = np.stack([X, np.full_like(X, 30.), Zz], -1); cp, _, U = prov(G[a], P); cp = cp.reshape(X.shape); U = U.reshape(*X.shape, 3); m = a_.contourf(X, Zz, np.clip(cp, -1, 1), np.linspace(-1, 1, 41), cmap=DIV, zorder=1)
    a_.streamplot(X[0], Zz[:, 0], U[..., 0], U[..., 2], color=(.06, .09, .11, .45), linewidth=.9, density=(1.1, .9), arrowsize=1.1, zorder=2)
    a_.set_facecolor(SKR); sn = inni.section(plane_origin=(0, 30, 0), plane_normal=(0, 1, 0))
    for L in sn.discrete: a_.fill(L[:, 0], L[:, 2], color=SKR, zorder=4)
    for navn, z, zt in (("På ryggen", 38, 118), ("Over kanten", 17, 0), ("Under kanten", -11, -100)):
        if zt: a_.annotate(navn, (252, z), (252, zt), ha="center", va="center", fontsize=15, fontweight="bold", zorder=9, bbox=dict(boxstyle="round,pad=.3", fc="white", ec="none"), arrowprops=dict(arrowstyle="-", color=SV, lw=1.4))
        else: a_.annotate(navn, (252, z), (95, 88), ha="center", va="center", fontsize=15, fontweight="bold", zorder=9, bbox=dict(boxstyle="round,pad=.3", fc="white", ec="none"), arrowprops=dict(arrowstyle="-", color=SV, lw=1.4))
        a_.plot(252, z, "o", ms=11, mfc="#d21f2b", mec="white", mew=1.6, zorder=10)
    a_.set_title(t, loc="left", fontsize=19, fontweight="bold", pad=10); a_.set_aspect("equal"); a_.set_xlim(-30, 730); a_.set_ylim(-150, 170); a_.set_xticks([]); a_.set_yticks([])
f.text(.03, .955, "Trykket rundt flyet", fontsize=30, fontweight="bold"); f.text(.03, .905, "Snitt 3 cm fra midten, der sideinntakene sitter. Luften kommer fra venstre.", fontsize=15, color=BLEK)
cb = f.colorbar(m, cax=f.add_axes([.2, .062, .6, .016]), orientation="horizontal", ticks=[-1, 0, 1]); cb.ax.set_xticklabels(["Lavt trykk (suger)", "Som i luften rundt", "Høyt trykk (skyver)"], fontsize=14); cb.outline.set_visible(False); cb.ax.tick_params(length=0)
f.savefig(R / "resultater/trykk_fra_siden.png", dpi=140); plt.close(f)
# --- 2: snitt forfra
P_ = {"rygg": (lambda t: np.c_[24 * np.cos(t), 38.2 + 10 * np.sin(t)])(np.linspace(0, 2 * np.pi, 80)), "over": (lambda t: np.c_[35 + 12 * np.cos(t), 17 + 11 * np.sin(t)])(np.linspace(0, 2 * np.pi, 80)), "under": np.array([(55, -.6), (48.5, -18), (26, -18), (31, -.6)])}
from shapely.geometry import Polygon, Point
def tall(G_, n, x=258.):
    q_ = Polygon(P_[n]); b = q_.bounds; yy, zz = np.meshgrid(np.linspace(b[0], b[2], 26), np.linspace(b[1], b[3], 20)); W = np.array([(y, z) for y, z in zip(yy.ravel(), zz.ravel()) if q_.contains(Point(y, z))]); u, l = g.halve(np.full(len(W), x), np.abs(W[:, 0])); W = W[(W[:, 1] > u + .6) | (W[:, 1] < -l - .6) | (np.abs(W[:, 0]) > d.y_kant(x) + .5)]
    cp, c0, U = prov(G_, np.c_[np.full(len(W), x), np.abs(W[:, 0]), W[:, 1]]); return np.nanmean(c0), np.nanmean(cp), np.nanmean(np.hypot(U[:, 1], U[:, 2])), np.nanmean(np.linalg.norm(U, axis=1))
if __name__ == "__main__":
    f, ax = plt.subplots(2, 1, figsize=(10, 14.6)); f.subplots_adjust(left=.03, right=.97, top=.865, bottom=.11, hspace=.2); Y, Zz = np.meshgrid(np.linspace(-95, 95, 420), np.linspace(-48, 74, 270))
    for a_, a, t in ((ax[0], 4, "Rolig flyging, nesen 4° opp"), (ax[1], 20, "Landing, nesen 20° opp")):
        cp, c0, U = prov(G[a], np.stack([np.full_like(Y, 258.), np.abs(Y), Zz], -1)); c0 = c0.reshape(Y.shape); U = U.reshape(*Y.shape, 3); m = a_.contourf(Y, Zz, np.clip(c0, 0, 1), np.linspace(0, 1, 41), cmap=SEK, zorder=1)
        a_.streamplot(Y[0], Zz[:, 0], U[..., 1] * np.sign(Y), U[..., 2], color=(.06, .09, .11, .5), linewidth=.9, density=1.2, arrowsize=1.1, zorder=2)
        for L in inni.section(plane_origin=(258, 0, 0), plane_normal=(1, 0, 0)).discrete: a_.fill(L[:, 1], L[:, 2], color=SKR, zorder=4)
        T = {n: tall(G[a], n) for n in P_}; print(a, {n: [round(float(v), 2) for v in r] for n, r in T.items()})
        for n, navn, xy in (("rygg", "På ryggen", (0, 62)), ("over", "Over kanten", (72, 40)), ("under", "Under kanten", (72, -36))):
            for s in ((1,) if n == "rygg" else (1, -1)): a_.fill(P_[n][:, 0] * s, P_[n][:, 1], facecolor="none", edgecolor="#d21f2b", lw=3, zorder=6)
            a_.text(*xy, f"{navn}\n{min(100, round(T[n][0] * 100))} %", ha="center", va="center", fontsize=16, fontweight="bold", zorder=8, bbox=dict(boxstyle="round,pad=.35", fc="white", ec="none"))
        a_.set_facecolor(SKR); a_.set_title(t, loc="left", fontsize=19, fontweight="bold", pad=10); a_.set_aspect("equal"); a_.set_xlim(-95, 95); a_.set_ylim(-48, 74); a_.set_xticks([]); a_.set_yticks([])
    f.text(.03, .96, "Hvor frisk er luften?", fontsize=30, fontweight="bold"); f.text(.03, .912, "Snitt gjennom flyet sett forfra, like foran inntakene (rødt).\nTallet er hvor mye av luftens energi som er igjen.", fontsize=15, color=BLEK, va="center")
    cb = f.colorbar(m, cax=f.add_axes([.2, .06, .6, .016]), orientation="horizontal", ticks=[0, .5, 1]); cb.ax.set_xticklabels(["Brukt opp, i virvel", "Halvparten", "Helt frisk"], fontsize=14); cb.outline.set_visible(False); cb.ax.tick_params(length=0)
    f.savefig(R / "resultater/frisk_luft.png", dpi=140)
