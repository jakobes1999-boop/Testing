"""Tre måter å løse innløpet på, tegnet på dagens skrog. Skriver web_innlop/innlop.json."""
import json, base64, numpy as np, trimesh, printdeler as p, vifte_mini as vm, design_mini as d, geometry_mini as g
from cfd_skall_mini import v_hale
U, K, I, B = p.U, p.K, p.I, p.B; Z = g.Z_AKSE; c = trimesh.util.concatenate
hel = g.kortnese(g.hoved(140, 60), 45.); D0 = g.lag(False); n = d.DYSE
flk = [B(505, 700, *sorted((s * 56., s * 212.)), -60, 60) for s in (1, -1)]; fin = [v_hale(s, 0, **p.vh) for s in (1, -1)]
ytre = U(hel, g.bakkropp(), g.ror([(n["x0"] - 25, 0, Z, 16.9, 16.9), (n["x0"], 0, Z, 18, 18), (n["x1"], 0, Z, 16.1, 16.1)])); bak = g.ror([(370.6, 0, Z, 17.7, 17.7), (410, 0, Z, 17.7, 17.7), (645, 0, Z, 16.4, 16.4), (680, 0, Z, 15.3, 15.3)])
Ab = np.pi * (17.7**2 - 7.2**2); a0, b0 = 14.5, .95 * Ab / 2 / np.pi / 14.5
under = [g.ror([(238, s * 27, -21, a0, b0 * 1.15), (256, s * 27, -15.5, a0, b0), (292, s * 23, -8, 13, 9.5), (332, s * 14, -1, 11.5, 13), (375, s * 6.5, Z, 10.5, 17)]) for s in (1, -1)]
# rygg: S-kanal over batteriet og ned til viften
rygg = [g.ror([(277, 0, 38.5, 25.2, 10.8), (283, 0, 38.2, 24.2, 10.2), (300, 0, 36.5, 23.8, 10.6), (320, 0, 28.5, 22, 12.6), (342, 0, 14.5, 20, 15), (360, 0, 4.5, 18, 17.3), (374, 0, Z, 17.7, 17.7)])]
pukkel = g.ror([(279, 0, 38.4, 25.9, 11.5), (284, 0, 38.2, 26.3, 12.2), (300, 0, 37, 26.6, 12.8), (340, 0, 31, 27, 15.5), (385, 0, 23, 25, 17.5), (435, 0, 15, 21, 16), (490, 0, 7, 14, 13)])
sokkel = g.ror([(283, 0, 27, 24, 6), (296, 0, 25.5, 26.3, 13), (320, 0, 22, 27, 16), (360, 0, 17, 26, 17), (400, 0, 12, 22, 16), (440, 0, 8, 17, 13)])  # tetter mellom pukkelen og skroget
# kinn: åpning rett fram under kanten, med rampe i skroget foran
kinn = [g.ror([(176, s * 33, -14, 3, 1.5), (200, s * 35, -13.6, 11, 6), (222, s * 36.5, -13.2, 14.2, 9.1), (250, s * 34.5, -12, 14, 9.2), (292, s * 24, -8, 13, 9.8), (332, s * 14, -1, 11.5, 13), (375, s * 6.5, Z, 10.5, 17)]) for s in (1, -1)]
kappe = [g.ror([(222, s * 36.5, -13.2, 15.2, 10.2), (228, s * 36.3, -13, 15.6, 10.6), (255, s * 34.5, -12, 15.8, 10.8), (300, s * 26, -8.5, 15, 11), (350, s * 16, -2, 10, 9)]) for s in (1, -1)]
# side: åpning over nesekanten, som A-4 Skyhawk, med renne i skroget foran
side = [g.ror([(226, s * 39, 20, 3, 2), (246, s * 36.5, 18, 10, 9), (262, s * 35, 17, 12, 11), (295, s * 27.5, 13.5, 12.3, 11.2), (335, s * 14.5, 5, 11.5, 13.5), (375, s * 6.5, Z, 10.5, 17)]) for s in (1, -1)]
sidekappe = [g.ror([(262, s * 35, 17, 13, 12), (268, s * 34.8, 16.8, 13.4, 12.4), (295, s * 28, 13.5, 13.6, 12.4), (340, s * 16, 6, 13, 13), (380, s * 9, 1, 10, 10)]) for s in (1, -1)]
def kile(ned=-39., raa=False):
    """Utskiftbar landingskile: bred mot buken, smal nederst, skrå foran så den glir over gress."""
    P = [(x, y, z) for x, b, z in ((158, 6, -14), (195, 8.5, -14), (375, 8.5, -14), (405, 5, -14), (200, 1.5, ned), (380, 1.5, ned), (162, 2.5, -23)) for y in (b, -b)]
    m = trimesh.convex.convex_hull(np.array(P, float)); return m if raa else K(m, hel)
# F-35 / oval: like under nesekanten, skråstilt åpning, skarp ytterkant og avrundet innside (leppe 2 mm). Ingen sugeluker.
FM = {"f35": np.array([(55., -.6), (48.5, -18.), (26., -18.), (31., -.6)]), "oval": None,
      "f22": np.array([(69., -1.5), (51., -18.), (22., -18.), (47., -1.5)])}   # F-22: fri av kroppen med 3 mm spalte, vegger skrått innover
def snitt(form, mer=0., skarp=False):
    """Tverrsnitt (y, z) i faste retninger; mer = utvidelse i mm, skarp = hjørner uten avrunding (utsiden av kappen)."""
    c0 = np.array([47., -10.5]) if form == "f22" else np.array([40.3, -9.6]); t = np.linspace(0, 2 * np.pi, 96, endpoint=False)
    if form in ("f35", "f22"):
        from shapely.geometry import Polygon, LineString
        h_ = np.arctan2(*(FM[form] - c0).T[::-1]) % (2 * np.pi); t = np.unique(np.r_[t, h_, (h_ + .02) % 6.2831, (h_ - .02) % 6.2831]); q = Polygon(FM[form]); q = q.buffer(mer, join_style=2) if skarp else q.buffer(-1.8).buffer(1.8 + mer, quad_segs=12)
        P = np.array([(lambda h: h if h.geom_type == "Point" else list(h.geoms)[0])(q.exterior.intersection(LineString([c0, c0 + 80 * np.array([np.cos(a), np.sin(a)])]))).coords[0] for a in t])
    else: a, b, v = 15. + mer, 9. + mer, np.radians(12); P = c0 + np.stack([a * np.cos(t) * np.cos(v) - b * np.sin(t) * np.sin(v), a * np.cos(t) * np.sin(v) + b * np.sin(t) * np.cos(v)], -1)
    return P, c0, t
def leppe(P, form="f35"):
    if form == "f22": return 236. + 1.05 * (P[:, 0] - (47 + (P[:, 1] + 1.5) * 25. / 16.5)) + .45 * (-1.5 - P[:, 1])   # leppen følger vingeforkanten
    return 246. + .45 * (-.6 - P[:, 1]) + .34 * (P[:, 0] - 28)   # x for åpningen: øvre, indre hjørne lengst fram
def halvrund(t, r, ut=0., y0=6.5, inn=-.6):
    """Halv sirkel med radius r om viftens akse, sett fra (y0, 0): de to kanalene møtes i nøyaktig samme runde åpning som viften, uten trinn."""
    c_, s_ = np.cos(t), np.sin(t); q = -y0 * c_ + np.sqrt(np.maximum(r * r - (y0 * s_)**2, 0)); fl = np.where(c_ < -1e-6, (inn - ut - y0) / np.minimum(c_, -1e-6), 1e9); q = np.minimum(q, fl); return np.stack([q * c_, q * s_], -1)
def bane(form, s, ut=0., start=0.):
    """Ringer fra 5 mm bak leppen til viften; ut = veggtykkelse utenpå (kappen)."""
    P0, c0, t = snitt(form, ut, ut > 0); A0 = leppe(snitt(form)[0], form) + start; R = []
    for w in ((0., .12, .22, .32, .42, .52, .62, .72, .8, .86, .91, .95, .98, 1.) if form == "f22" else (0., .12, .22, .32, .42, .52, .62, .72, .86, 1.)):
        x = A0 + ((371. if form == "f22" else 375.) - A0) * w; g_ = w * w * (3 - 2 * w); C = c0 + (np.array([6.5, Z]) - c0) * g_; E = halvrund(t, 17.7 + ut, ut) if form == "f22" else np.stack([(10.5 + ut) * np.cos(t), (17. + ut) * np.sin(t)], -1); Q = (P0 - c0) * (1 - g_) + E * g_ + C; R.append(np.c_[x, s * Q[:, 0], Q[:, 1]])
    return R
def kantkanal(form, s, vegg=0.):
    if vegg: m = g.loft(bane(form, s, vegg, start=8.)); m.fix_normals(); return m   # kanalen med vegg utenpå
    R = []; P0, c0, t = snitt(form)
    for u, mer in ((-26, None), (-14, -2.), (-3, 1.), (0, 2.), (.6, 1.25), (1.6, .5), (3., .08))[3 if form == 'f22' else 0:]:   # renne foran, så avrundet leppe; aldri gjennom nesekanten
        P = snitt(form, mer)[0] if mer is not None else c0 + (P0 - c0) * .45 + [-6, 4]; P[:, 1] = np.minimum(P[:, 1], -.35); R.append(np.c_[leppe(P0, form) + u, s * P[:, 0], P[:, 1]])
    B_ = bane(form, s, start=5.)
    for r in B_[:2]: r[:, 2] = np.minimum(r[:, 2], -.35)
    m = g.loft(R + B_); m.fix_normals(); return m
def kantkappe(form, s):
    R = bane(form, s, 1.6 if form == "f22" else 2.2, start=.3)[:10 if form == "f22" else 9]
    for r in R[:4]: r[:, 2] = np.minimum(r[:, 2], 1.)
    m = g.loft(R); m.fix_normals()
    if form == "f22":   # ytterveggen fortsetter rett bakover og inn under vingen
        P, c0, t = snitt(form, 1.6, True); L = leppe(snitt(form)[0], form); R = []
        for u, w, c1 in ((.3, 1., (0, 0)), (24, 1., (0, 0)), (50, .93, (44, -10.5)), (80, .78, (41.5, -8.5)), (112, .55, (40, -7)), (150, .1, (40, -6))): Q = np.array(c1) + (P - (c0 if w < 1 else 0)) * w; R.append(np.c_[L + u, s * Q[:, 0], np.minimum(Q[:, 1], 1.)])
        f = g.loft(R); f.fix_normals(); m = U(m, f)
    return m
f35 = [kantkanal("f35", s) for s in (1, -1)]; f35kappe = [kantkappe("f35", s) for s in (1, -1)]; oval = [kantkanal("oval", s) for s in (1, -1)]; ovalkappe = [kantkappe("oval", s) for s in (1, -1)]
f22 = [kantkanal("f22", s) for s in (1, -1)]; f22kappe = [kantkappe("f22", s) for s in (1, -1)]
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
       "rygg": (lambda: (skall(rygg, (pukkel, sokkel)), rygg, None, None)), "kinn": (lambda: (skall(kinn, kappe, dor(1)), kinn, plate(1, 28), None)),
       "f22": (lambda: (skall(f22, f22kappe), f22, None, None)), "f35": (lambda: (skall(f35, f35kappe), f35, None, None)), "oval": (lambda: (skall(oval, ovalkappe), oval, None, None)),
       "side": (lambda: (skall(side, sidekappe, dor(1)), side, plate(1, 28), None))}
if __name__ == "__main__":
    def pk(m): m = m.copy(); m.merge_vertices(); v = np.round(m.vertices * 40).astype("<i2"); assert len(v) < 65536; return [base64.b64encode(v.tobytes()).decode(), base64.b64encode(m.faces.astype("<u2").tobytes()).decode()]
    V = vm.deler(); fl = lambda m: m.copy().apply_translation((375, 0, Z)); bat = g.boks(267, 0, 2.5, 58, 17, 30)
    ut = {"felles": {k: pk(m) for k, m in dict(hale=c([D0["hale_h"], D0["hale_v"], D0["flaperon_h"], D0["flaperon_v"]]), finner=c(fin), vifte=c([fl(V[k]) for k in ("hus", "halekon", "motor")]), rotor=c([fl(V[k]) for k in ("rotor", "nesekon")]), batteri=bat, saale=p.lag()[0]["t_slitesaale_f"].union(p.lag()[0]["t_slitesaale_b"], engine="manifold")).items()}, "var": {}}
    for k, f in ((q, VAR[q]) for q in ("dagens", "mig", "rygg", "kinn")):
        s, kan, pl, ri = f(); kn = U(*kan, bak)
        print(f"{k:7s} {'staver ' + str(ri.bounds.round(0).tolist()) if ri is not None else ''} tett {s.is_watertight} biter {s.body_count}, kanal mot batteri {float(I(kn, bat).volume):.0f} mm3, høyeste punkt på flyet {s.vertices[s.vertices[:, 0] < 450][:, 2].max():.0f}, skall flate {s.area / 100:.0f} cm2, kanal volum {sum(q.volume for q in kan) / 1e3:.0f} cm3")
        ut["var"][k] = {"skall": pk(s), "kanal": pk(kn), **({"plate": pk(pl)} if pl is not None else {}), **({"rist": pk(ri)} if ri is not None else {})}
    f = g.UT / "web_innlop/innlop.json"; f.write_text(json.dumps(ut)); print(f.stat().st_size)
    for nv, kan in (("under", under), ("rygg", rygg), ("kinn", kinn)):
        ar = []
        for x in np.linspace(kan[0].bounds[0, 0] + 8, 368, 8): sn = I(U(*kan), B(x, x + .5, -90, 90, -90, 90)); ar.append(round(float(sn.volume) / .5))
        print(nv, "tverrsnitt langs kanalen mm2:", ar, "vifte", round(Ab))
