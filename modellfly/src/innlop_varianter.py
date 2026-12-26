"""Tre måter å løse innløpet på, tegnet på dagens skrog. Skriver web_innlop/innlop.json."""
import json, base64, numpy as np, trimesh, printdeler as p, vifte_mini as vm, design_mini as d, geometry_mini as g
from cfd_skall_mini import v_hale
U, K, I, B = p.U, p.K, p.I, p.B; Z = g.Z_AKSE; c = trimesh.util.concatenate
hel = g.kortnese(g.hoved(140, 60), 45.); D0 = g.lag(False); n = d.DYSE
flk = [B(505, 700, *sorted((s * 56., s * 212.)), -60, 60) for s in (1, -1)]; fin = [v_hale(s, 0, **p.vh) for s in (1, -1)]
ytre = U(hel, g.bakkropp(), g.ror([(n["x0"] - 25, 0, Z, 16.9, 16.9), (n["x0"], 0, Z, 18, 18), (n["x1"], 0, Z, 16.1, 16.1)])); bak = g.ror([(371, 0, Z, 17.7, 17.7), (410, 0, Z, 17.7, 17.7), (645, 0, Z, 16.4, 16.4), (680, 0, Z, 15.3, 15.3)])
Ab = np.pi * (17.7**2 - 7.2**2); a0, b0 = 14.5, .95 * Ab / 2 / np.pi / 14.5
under = [g.ror([(238, s * 27, -21, a0, b0 * 1.15), (256, s * 27, -15.5, a0, b0), (292, s * 23, -8, 13, 9.5), (332, s * 14, -1, 11.5, 13), (375, s * 6.5, Z, 10.5, 17)]) for s in (1, -1)]
# rygg: S-kanal over batteriet og ned til viften
rygg = [g.ror([(277, 0, 38.5, 25.2, 10.8), (283, 0, 38.2, 24.2, 10.2), (300, 0, 36.5, 23.8, 10.6), (320, 0, 28.5, 22, 12.6), (342, 0, 14.5, 20, 15), (360, 0, 4.5, 18, 17.3), (374, 0, Z, 17.7, 17.7)])]
pukkel = g.ror([(279, 0, 38.4, 25.9, 11.5), (284, 0, 38.2, 26.3, 12.2), (300, 0, 37, 26.6, 12.8), (340, 0, 31, 27, 15.5), (385, 0, 23, 25, 17.5), (435, 0, 15, 21, 16), (490, 0, 7, 14, 13)])
# kinn: åpning rett fram under kanten, med rampe i skroget foran
kinn = [g.ror([(176, s * 33, -14, 3, 1.5), (200, s * 35, -13.6, 11, 6), (222, s * 36.5, -13.2, 14.2, 9.1), (250, s * 34.5, -12, 14, 9.2), (292, s * 24, -8, 13, 9.8), (332, s * 14, -1, 11.5, 13), (375, s * 6.5, Z, 10.5, 17)]) for s in (1, -1)]
kappe = [g.ror([(222, s * 36.5, -13.2, 15.2, 10.2), (228, s * 36.3, -13, 15.6, 10.6), (255, s * 34.5, -12, 15.8, 10.8), (300, s * 26, -8.5, 15, 11), (350, s * 16, -2, 10, 9)]) for s in (1, -1)]
dor = lambda sd: [g.boks(352, s * 14, sd * 22, 28, 17, 24) for s in (1, -1)]
def plate(sd, vink=0.):
    m2 = hel.copy(); m2.apply_translation((0, 0, -sd * 1.2)); ut = []
    for s in (1, -1): q = I(K(hel, m2), g.boks(352, s * 14, sd * 22, 27, 16, 24)); q.apply_transform(trimesh.transformations.rotation_matrix(np.radians(vink) * sd, (0, 1, 0), (338.5, 0, sd * 24.5))); ut.append(q)
    return c(ut)
def skall(kan, ekstra=(), dører=()): return K(U(ytre, *ekstra), *kan, bak, *dører, *flk)
def rist():
    """Tynne staver langs flyet i åpningen under, 2,5 mm høye og i flukt med buken."""
    opp = hel.copy(); opp.apply_translation((0, 0, 2.5)); hud = K(hel, opp); ut = []
    for s in (1, -1):
        for q in (-7.5, 0, 7.5): b = I(hud, B(232, 290, s * 27 + q - .5, s * 27 + q + .5, -40, 0), under[0 if s > 0 else 1]); ut.append(b)
    return c(ut)
VAR = {"dagens": (lambda: (skall(under, (), dor(-1)), under, plate(-1, 28), None)), "mig": (lambda: (skall(under, (), dor(1)), under, plate(1, 28), rist())),
       "rygg": (lambda: (skall(rygg, (pukkel,)), rygg, None, None)), "kinn": (lambda: (skall(kinn, kappe, dor(1)), kinn, plate(1, 28), None))}
if __name__ == "__main__":
    def pk(m): m = m.copy(); m.merge_vertices(); v = np.round(m.vertices * 40).astype("<i2"); assert len(v) < 65536; return [base64.b64encode(v.tobytes()).decode(), base64.b64encode(m.faces.astype("<u2").tobytes()).decode()]
    V = vm.deler(); fl = lambda m: m.copy().apply_translation((375, 0, Z)); bat = g.boks(267, 0, 2.5, 58, 17, 30)
    ut = {"felles": {k: pk(m) for k, m in dict(hale=c([D0["hale_h"], D0["hale_v"], D0["flaperon_h"], D0["flaperon_v"]]), finner=c(fin), vifte=c([fl(V[k]) for k in ("hus", "halekon", "motor")]), rotor=c([fl(V[k]) for k in ("rotor", "nesekon")]), batteri=bat, saale=p.lag()[0]["t_slitesaale_f"].union(p.lag()[0]["t_slitesaale_b"], engine="manifold")).items()}, "var": {}}
    for k, f in VAR.items():
        s, kan, pl, ri = f(); kn = U(*kan, bak)
        print(f"{k:7s} {'staver ' + str(ri.bounds.round(0).tolist()) if ri is not None else ''} tett {s.is_watertight} biter {s.body_count}, kanal mot batteri {float(I(kn, bat).volume):.0f} mm3, høyeste punkt på flyet {s.vertices[s.vertices[:, 0] < 450][:, 2].max():.0f}, skall flate {s.area / 100:.0f} cm2, kanal volum {sum(q.volume for q in kan) / 1e3:.0f} cm3")
        ut["var"][k] = {"skall": pk(s), "kanal": pk(kn), **({"plate": pk(pl)} if pl is not None else {}), **({"rist": pk(ri)} if ri is not None else {})}
    f = g.UT / "web_innlop/innlop.json"; f.write_text(json.dumps(ut)); print(f.stat().st_size)
    for nv, kan in (("under", under), ("rygg", rygg), ("kinn", kinn)):
        ar = []
        for x in np.linspace(kan[0].bounds[0, 0] + 8, 368, 8): sn = I(U(*kan), B(x, x + .5, -90, 90, -90, 90)); ar.append(round(float(sn.volume) / .5))
        print(nv, "tverrsnitt langs kanalen mm2:", ar, "vifte", round(Ab))
