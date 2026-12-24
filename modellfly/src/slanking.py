"""Hvor mye kan spares, og hvor havner batteriet? Vekt i g, x i mm fra nesen. CG 360."""
import design_mini as d, geometry_mini as g, cfd_skall_mini as c, trimesh
vg, vh = d.KAND["k9"]; d.sett(**vg); D = g.lag(False); fi = [c.v_hale(s, 0, **vh) for s in (1, -1)]
A = lambda *m: (sum(x.area for x in m) / 1e6, sum(x.area * (x.triangles_center.T[0] @ x.area_faces / x.area) for x in m) / sum(x.area for x in m))
kropp, hale, fin = A(D["skall"], D["flaperon_h"], D["flaperon_v"]), A(D["hale_h"], D["hale_v"]), A(*fi)
print("flater m2 og x:", [tuple(round(v, 4) for v in q) for q in (kropp, hale, fin)])
def fly(navn, r, bat, skinn=270., halefl=270.):
    L = [(kropp[0] * skinn, kropp[1]), (hale[0] * halefl, hale[1]), (fin[0] * halefl, fin[1])] + r; m = sum(a for a, _ in L) + bat; xb = (m * 360 - sum(a * b for a, b in L)) / bat
    print(f"{navn:46s} {m:6.1f} g  batteri {bat} g ved x={xb:.0f}  plass {g.plass(xb-27, xb+27, 28)}")
foer = [(22, 375), (12, 425), (10, 380), (15, 387), (10, 226), (14, 389), (10, 222), (8, 225), (5, 290), (3, 345)]
fly("dagens", foer, 33)
ny = [(22, 375), (12, 425), (10, 380), (15, 387), (7, 226), (5, 440), (4.7, 290), (10, 222), (8, 225), (3, 290), (3, 345), (2, 330)]  # siste: fester til understell
fast = [q for q in ny if q != (3, 290)]; stell = fast + [(8, 385), (4, 215)]; tvc = [(7, 655)]
if __name__ == "__main__":
    for n, r in (("lettere deler, 300 mAh", ny), ("med understell", stell), ("med vippbar dyse", ny + tvc), ("med understell og vippbar dyse", stell + tvc)):
        for b in (26,): fly(n, r, b)
    fly("som over, men LW-PLA 0,55 g/cm3 (må testes)", ny, 26, 247.5, 247.5)
    import numpy as np
    q = .5 * 1.225 * 36 * .1058 * .3298; T = .150 * 9.81
    print("moment Nm ved 6 m/s: hale 15 grader %.3f, dyse 15 grader full gass %.3f, halv kraft %.3f" % (q * .0075 * 15, T * np.sin(np.radians(15)) * (.655 - .36), .5 * T * np.sin(np.radians(15)) * (.655 - .36)))
    print("ved 13 m/s: hale %.3f, dyse %.3f" % (q * (13 / 6)**2 * .0075 * 15, .131 * .9 * 9.81 * np.sin(np.radians(15)) * .295))
    print("fri vinkel understell %.1f grader; velting bakover %.1f" % (np.degrees(np.arctan((82 - 17) / (646 - 385))), np.degrees(np.arctan(25 / 82))))
    for W in (.222, .231): print("landing 20 grader, flaps 10:", W, round(float((2 * W * 9.81 / (1.225 * .1058 * 1.0084))**.5), 2))
    fram = lambda r: [(a, 180) if (a, b) == (10, 222) else (a, 185) if (a, b) == (7, 226) else (a, b) for a, b in r]
    for h in (200., 150.): fly("dyse, hale i ramme+folie %d g/m2" % h, fram(ny + tvc), 26, halefl=h); fly("dyse+understell, ramme+folie %d" % h, fram(stell + tvc), 26, halefl=h)
