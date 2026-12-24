"""Vekt og balanse med slicet vekt pr. del. Tyngdepunktet skal ligge på x = 358 (målt fra opprinnelig nesespiss; ny spiss x = 45)."""
import json, functools, sys; from pathlib import Path
R = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(R / "src"))
@functools.lru_cache(1)
def printet():
    import printdeler as p; W = json.loads((R / "styrke/vekt.json").read_text()); D, _ = p.lag(); return [(n, W[n][1], float(D[n].triangles_center[:, 0] @ D[n].area_faces / D[n].area)) for n in W if W[n][1]]
CG = 358.
IKKE = [("Karbonrør, pinner og støtstenger", 6, 455), ("Lim, tape og skruer", 6, 400), ("Vifte med motor", 14, 392), ("2 servoer til flapsene", 7, 438), ("Servo til halen", 3.5, 470), ("Mottaker og gyro", 13, 169), ("Kabler", 8, 225), ("Fjærer til sugelukene", .5, 340)]
STELL = [("Bein og hjul foran", 4, 215), ("Bein og hjul bak", 8, 385), ("Fester", 2, 330)]; TVC = [("Klaffer", 3.2, 668)]; BAT = {"500": (47, 58), "350": (31, 42)}
def regn(stell=False, tvc=False, bat="500"):
    mb, lb = BAT[bat]
    for xr in (218, 172):  # regulatoren bak eller foran i rommet
        L = [q for q in printet() if not (stell and q[0].startswith("t_"))] + IKKE + [("Regulator", 11, xr)] + STELL * stell + TVC * tvc; m = sum(q[1] for q in L); x = ((m + mb) * CG - sum(q[1] * q[2] for q in L)) / mb
        if x - lb / 2 > xr + 16 and x + lb / 2 <= 297: break
    return m + mb, x, xr, x - lb / 2, x + lb / 2, L
if __name__ == "__main__":
    for s in (0, 1):
        for t in (0, 1):
            for b in BAT: m, x, xr, a, c, _ = regn(s, t, b); print("understell" if s else "tralle    ", "vippbar" if t else "fast   ", b, f"{m:.0f} g, batteri {a:.0f}-{c:.0f} (plass 156-297), regulator {xr}", "OK" if a > 156 and c <= 297 and (b == "350" or a > xr + 15) else "KONFLIKT")
