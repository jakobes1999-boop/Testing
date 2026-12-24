"""Massebudsjett og tyngdepunkt. Masse i g, x i mm fra nesen. Estimater til delene er veid."""
import csv, design as d
from pathlib import Path
DEL = [ # navn, masse, x
 ("LW-PLA skall og ribber", 290, 560), ("PETG/ASA: motorfeste, servofester, dyse", 65, 730),
 ("Karbonrør og hengsler", 40, 640), ("Lim, skruer, folie", 35, 580), ("Fast understell, 3 hjul", 95, 560),
 ("64 mm EDF med motor", 138, 690), ("ESC 80 A", 70, 460), ("3 servoer (2 elevon, nesehjul)", 40, 680),
 ("Mottaker, flykontroller", 35, 390), ("Kabler og XT60", 35, 480), ("LiPo 4S 2200 mAh", 240, None)]
def budsjett(x_cg):
    m = sum(a[1] for a in DEL); rest = sum(a[1] * a[2] for a in DEL if a[2]); b = DEL[-1][1]
    return m, (m * x_cg - rest) / b
if __name__ == "__main__":
    for cg in (540, 550, 560, 570, 580, 590):
        m, xb = budsjett(cg); print(f"CG {cg} mm: total {m} g, batteriets tyngdepunkt må ligge på x={xb:.0f} mm")
