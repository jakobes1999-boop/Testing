"""Bilde for telefon: KORP mini før og etter slankingen, og hvor grammene er."""
import sys, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
A, B = (np.load(f) for f in sys.argv[1:3]); I, G, O = "#12181d", "#6b7780", "#d9541e"; plt.rcParams.update({"font.family": "DejaVu Sans", "text.color": I})
f = plt.figure(figsize=(7.2, 10.4), facecolor="white"); f.text(.06, .957, "KORP mini veier nå 220 gram", fontsize=23, weight="bold"); f.text(.06, .927, "30 gram lettere: 16 g på batteriet og 14 g på skroget", fontsize=13.5, color=G)
def tegn(rect, k, tit, sg=1):
    a = f.add_axes(rect); a.fill(*(A[k] * [1, sg]).T, color="#cfd6db", lw=0); a.fill(*(B[k] * [1, sg]).T, color=O, alpha=.9, lw=0); a.set_aspect("equal"); a.axis("off"); f.text(.06, rect[1] + rect[3] + .006, tit, fontsize=12.5); return a
tegn([.05, .745, .9, .145], "side", "Fra siden"); a = tegn([.05, .575, .9, .135], "front", "Forfra")
a.annotate("Grått: slik det var", (0, 27.5), (118, 62), fontsize=11, color=G, arrowprops=dict(arrowstyle="-", color=G, lw=1), va="center"); a.set_ylim(-34, 75)
b = f.add_axes([.06, .075, .88, .445]); D = [("Printet skrog, vinger og hale", 120.1), ("Batteri, 3S 350 mAh", 31), ("Vifte med motor", 14), ("Gyro og mottaker", 13), ("Regulator med kabler", 11), ("Tre servoer", 10.5), ("Kabler og kontakter", 8), ("Karbonrør og stag", 6), ("Lim", 6)]
for i, (n, v) in enumerate(D): y = -i; b.barh(y - .16, v, height=.36, color=O if i < 2 else "#8f9aa2", align="center"); b.text(0, y + .15, n, fontsize=12, va="bottom"); b.text(v + 1.5, y - .16, f"{v:.0f} g", fontsize=12, va="center", weight="bold")
b.set_xlim(0, 135); b.set_ylim(-len(D) + .3, .75); b.axis("off"); f.text(.06, .035, "Vekten av printede deler er fra sliceren. Resten er oppgitt av butikkene eller anslått.\nMed fast understell i stedet for starttralle: 233 g.", fontsize=10.5, color=G, va="center"); f.savefig(sys.argv[3], dpi=150)
