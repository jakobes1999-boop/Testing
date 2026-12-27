"""Har halene på YF-23 plass? 1) Skjærer til haleroten så den går fri i hele utslaget. 2) Finner plass til aksling og servo snitt for snitt. python yf23_plass.py [grader]"""
import sys, numpy as np, trimesh, yf23 as y; from shapely.geometry import box; from shapely.ops import unary_union
E_ = dict(engine="manifold"); I = lambda a, b: trimesh.boolean.intersection([a, b], **E_); D = lambda a, *b: trimesh.boolean.difference([a, *b], **E_); R = trimesh.transformations.rotation_matrix; MAKS = 20.; SPALT = .8
def fri_hale(sd, maks=MAKS, spalt=SPALT, steg=4.):
    """Halen med rot som går fri av kroppen fra -maks til +maks. Kroppen dreies motsatt vei rundt halens akse og trekkes fra."""
    p0, u = y.akse(sd); k = y.ytre(haler=False); lo, hi = np.array([480, 0, -40]), np.array([706, 130, 70]); b = trimesh.creation.box(bounds=(lo, hi) if sd > 0 else (lo * [1, 0, 1] + [0, -130, 0], hi * [1, 0, 1])); k = I(k, b); h = y.hale(sd, 0, 2.); a = np.arange(-maks, maks + .1, steg)
    return D(h, *[k.copy().apply_translation(u * spalt).apply_transform(R(np.radians(q) * sd, u, p0)) for q in a])
def drei(m, sd, a): p0, u = y.akse(sd); return m.copy().apply_transform(R(np.radians(a) * -sd, u, p0))
def rom(d, x0, x1, unna, ytre, skritt=2.):
    """Steder der en boks (l, b, h) får plass med 1 mm vegg."""
    l, b, h = d; ut = []; xs = np.arange(x0, x1, 5.); sn = {}
    def snitt(m, x):
        s = m.section((1, 0, 0), (x, 0, 0))
        if s is None: return None
        P, T = s.to_2D(to_2D=np.array([[0, 1, 0, 0], [0, 0, 1, 0], [1, 0, 0, -x], [0, 0, 0, 1.]])); return unary_union(P.polygons_full)
    for x in np.arange(x0 - l, x1 + l, 5.): a, k = snitt(ytre, x), snitt(unna, x); sn[x] = None if a is None else a.buffer(-1.) if k is None else a.buffer(-1.).difference(k.buffer(1.))
    for x in xs:
        fe = [sn[q] for q in sn if abs(q - x) <= l / 2 + 2.5]
        if any(q is None for q in fe): continue
        f = fe[0]
        for q in fe[1:]: f = f.intersection(q)
        if f.is_empty: continue
        for yy in np.arange(0, 80, skritt):
            for z in np.arange(-16, 16, skritt):
                if f.contains(box(yy - b / 2, z - h / 2, yy + b / 2, z + h / 2)): ut.append((float(x), float(yy), float(z)))
    return ut
if __name__ == "__main__":
    k = y.ytre(haler=False); A0 = y.hale(1, 0, 0.)
    for maks in ([float(sys.argv[1])] if len(sys.argv) > 1 else [15., 20., 25.]):
        h = fri_hale(1, maks); h = max(h.split(only_watertight=False), key=lambda m: abs(m.volume)); p0, u = y.akse(1); bunn = h.vertices[(h.vertices - p0) @ u < 25]; s = {}
        for x in (505, 520, 540, 560, 585, 610, 635, 655): q = bunn[abs(bunn[:, 0] - x) < 5]; s[x] = round(float(((q - p0) @ u).min()), 1) if len(q) else None
        o = [round(sum(I(drei(h, 1, a), k).volume for _ in (0,)), 1) if len(I(drei(h, 1, a), k).faces) else 0 for a in (-maks, -maks / 2, 0, maks / 2, maks)]
        print("±%.0f grader: tett %s, areal igjen %.1f %%, overlapp %s, rotkant over kroppsfeste (mm) %s" % (maks, h.is_watertight, 100 * h.volume / A0.volume, o, s))
