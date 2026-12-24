import numpy as np, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle, Ellipse, FancyArrowPatch, Circle
import fremdrift as f
SURF, INK, INK2, GRID, BLUE, ORANGE = "#fcfcfb", "#0b0b0b", "#52514e", "#e1e0d9", "#2a78d6", "#eb6834"
plt.rcParams.update({"font.family": "DejaVu Sans", "text.color": INK, "font.size": 11})
fig = plt.figure(figsize=(13, 13), facecolor=SURF)
def ax_(r): a = fig.add_axes(r, facecolor=SURF); a.set_xlim(-70, 760); a.set_ylim(-95, 135); a.set_aspect("equal"); a.axis("off"); return a
def lab(a, t, xy, to): a.annotate(t, xy, to, fontsize=10.5, color=INK, ha="center", va="center", arrowprops=dict(arrowstyle="-", color=INK2, lw=.9, shrinkB=0))
def pil(a, p, q, c=BLUE, w=2.2): a.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=13, lw=w, color=c, zorder=6))
def kropp(a, slutt, h_slutt):
    x = np.linspace(0, slutt, 200); s = np.interp(x, [0, 25, 70, 150, 260, 420, slutt], [0, 7, 14, 22, 27, 27, h_slutt])
    a.add_patch(Polygon(np.r_[np.c_[x, s], np.c_[x[::-1], -s[::-1] * .85]], fc="#e9e8e3", ec=INK2, lw=1.4))
    a.add_patch(Rectangle((95, -9), 72, 18, fc="#c3c2b7", ec=INK2))
# --- vifte
a = ax_([.03, .655, .94, .27]); a.text(-60, 122, "Innvendig vifte (30 mm)", fontsize=15, weight="bold")
kropp(a, 625, 15)
a.add_patch(Polygon([(225, -23), (262, -23), (330, 15), (470, 15), (625, 13), (625, -13), (470, -15), (345, -15), (285, -23), (225, -23)], fc="#d6e6f8", ec=BLUE, lw=1.2, zorder=3))
a.add_patch(Rectangle((408, -17), 22, 34, fc=ORANGE, ec=INK, lw=1, zorder=5))
a.add_patch(Polygon([(500, 24), (548, 82), (590, 82), (600, 17)], fc="#dad9d3", ec=INK2, lw=1.2)); a.add_patch(Rectangle((560, -2.5), 90, 5, fc="#b5b4ab", ec=INK2, zorder=5))
pil(a, (175, -48), (243, -26)); pil(a, (290, -8), (395, 0)); pil(a, (445, 0), (545, 0)); pil(a, (632, 0), (735, 0), w=3.4)
lab(a, "Batteri langt fram\n(balanserer viften)", (130, 9), (110, 66)); lab(a, "Innløp under nesekanten", (250, -23), (285, -66)); lab(a, "Vifte og motor,\nluke over", (419, 17), (400, 72))
lab(a, "Lang kanal fyller kroppen", (480, -14), (480, -66)); lab(a, "Dyse, kan senere\nvippes", (622, -13), (645, -60)); a.text(684, 24, "Smal, rask stråle", ha="center", fontsize=10.5)
# --- propell
b = ax_([.03, .37, .94, .27]); b.text(-60, 122, "Motor inni, propell bak (76 mm)", fontsize=15, weight="bold")
kropp(b, 600, 9)
b.add_patch(Rectangle((560, -8), 32, 16, fc=ORANGE, ec=INK, lw=1, zorder=5)); b.plot([592, 616], [0, 0], color=INK, lw=2.5)
b.add_patch(Ellipse((616, 0), 9, 76, fc=ORANGE, ec=INK, alpha=.9, zorder=5)); b.add_patch(Polygon([(445, 26), (493, 82), (535, 82), (545, 16)], fc="#dad9d3", ec=INK2, lw=1.2)); b.add_patch(Rectangle((505, -2.5), 85, 5, fc="#b5b4ab", ec=INK2, zorder=4))
for y in (-28, 28): pil(b, (632, y), (712, y), w=2.6)
lab(b, "Batteri", (130, 9), (110, 60)); lab(b, "Ledig kropp: ingen innløp eller kanal", (330, -20), (320, -66)); lab(b, "Liten motor, fri kjøling", (576, -8), (490, -66))
lab(b, "Propell på 76 mm trenger\nplass rundt seg", (618, 36), (640, 84)); b.text(684, -52, "Bred, rolig stråle", ha="center", fontsize=10.5)
# --- graf
c = fig.add_axes([.09, .065, .60, .235], facecolor=SURF); V = np.linspace(0, 19, 60); A = f.areal(30, 13)
c.plot(V, [f.propell(110, v, 76) for v in V], color=ORANGE, lw=2); c.plot(V, [f.vifte(110, v, .85, A) for v in V], color=BLUE, lw=2)
c.set_ylim(0, 340); c.set_xlim(0, 19); c.set_xticks([0, 5, 10, 15, 19]); c.tick_params(axis="x", pad=7); c.grid(axis="y", color=GRID, lw=.8); c.set_axisbelow(True); c.tick_params(colors=INK2, length=0); [c.spines[s].set_visible(False) for s in ("top", "right", "left")]; c.spines["bottom"].set_color("#c3c2b7")
c.set_xlabel("Flyfart (m/s)", color=INK2); c.set_title("Beregnet skyvekraft i gram ved samme effekt, 110 W", loc="left", fontsize=13, weight="bold", pad=10)
for v, y, n in ((0, f.propell(110, 0, 76), ""), (0, f.vifte(110, 0, .85, A), "")): c.annotate(f"{y:.0f} g", (v, y), (6, 7), textcoords="offset points", fontsize=11)
c.text(19.3, f.propell(110, 19, 76), "Propell 76 mm", va="center"); c.text(19.3, f.vifte(110, 19, .85, A), "Vifte 30 mm", va="center")
fig.text(.03, .967, "Samme fly på 40 cm, to måter å drive det på", fontsize=19, weight="bold"); fig.text(.03, .944, "Prinsippskisse sett fra siden, ikke ferdig geometri", color=INK2)
fig.text(.09, .012, "Ideell strømningsmodell med antatte virkningsgrader og tap, ikke måling eller CFD.", fontsize=9.5, color=INK2)
fig.savefig("../resultater/vifte_mot_propell.png", dpi=130, facecolor=SURF)
