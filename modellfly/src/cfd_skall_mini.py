"""Lukket ytre form av KORP mini til CFD (innløp og dyse tettet). flaps: bakkant ned [grader], hale: bakkant opp [grader]."""
import sys, numpy as np, trimesh, design_mini as d, geometry_mini as g
INNT = ((150., 0., -45.), (330., 78., 4.))   # sonen med inntak og kile får finere nett (mm, speilet i y)
def v_hale(sd, hale, dx=0., sk=1., vinkel=45., z0=10., **_):
    """V-hale (vinkel over horisontalen, sk = skala mot dagens haleflate), erstatter hale og finner."""
    h = {**d.HALE, 'cr': d.HALE['cr'] * sk, 'ct': d.HALE['ct'] * sk}; l = (h['y1'] - h['y0']) * sk; c, q_ = np.cos(np.radians(vinkel)), np.sin(np.radians(vinkel))
    th = lambda x, t, q: np.stack([x, sd * (30 + q * c - t * q_), z0 + q * q_ + t * c], -1)
    x0 = h['x_le'] - 15 - dx; m = g.ving((x0, h['cr'], -8.), (x0 + l * g.tan(h['sweep']), h['ct'], l), .06, th)
    m.apply_transform(trimesh.transformations.rotation_matrix(-np.radians(hale), (0, 1, 0), (x0 + 47 * sk, 0, z0))); return m
def bygg(flaps=0., hale=0., v=None):
    k = d.VHALE[v] if v else dict(dx=0., kort=0.)
    m = g.kortnese(g.hoved(150, 60), k.get('nese', 0.)); p = m.vertices.copy(); f = d.FLAPERON; y = np.abs(p[:, 1])
    w = np.clip((y - f["y0"]) / 3, 0, 1) * np.clip((f["y1"] - y) / 3, 0, 1); p[:, 2] -= np.clip(p[:, 0] - (d.X_TE - f["chord"]), 0, None) * np.tan(np.radians(flaps)) * w
    m = trimesh.Trimesh(p, m.faces, process=False); D = [m, g.bakkropp(k['kort'])] + ([v_hale(1, 0 if k.get('lav') else hale, **k), v_hale(-1, 0 if k.get('lav') else hale, **k)] if v else [g.finne(1), g.finne(-1)])
    for s in () if v and not k.get('lav') else (1, -1):
        h = g.hale(s); h.apply_transform(trimesh.transformations.rotation_matrix(-np.radians(hale), (0, 1, 0), (632, 0, g.Z_AKSE))); D.append(h)
        # rotkloss lukker spalten mellom hale og kropp
        r = g.ving((590, 84, 26.), (590, 84, 39.), .06, lambda x, t, p, s=s: np.stack([x, np.full_like(x, s * p), t + g.Z_AKSE], -1)); r.apply_transform(trimesh.transformations.rotation_matrix(-np.radians(hale), (0, 1, 0), (632, 0, g.Z_AKSE))); D.append(r)
    n = {**d.DYSE, 'x0': d.DYSE['x0'] - k['kort'], 'x1': d.DYSE['x1'] - k['kort']}; D.append(g.ror([(n["x0"] - 25, 0, g.Z_AKSE, 16, 16), (n["x0"], 0, g.Z_AKSE, n["r0"], n["r0"]), (n["x1"], 0, g.Z_AKSE, n["r1"], n["r1"])]))
    assert all(p.is_watertight for p in D); u = trimesh.boolean.union(D, engine="manifold"); assert u.is_watertight; return u
def bygg_drift(flaps=0., hale=0., v="k11"):
    """k11 med F-22-inntak, kile og vifte i drift: åpne kanaler med avsug i bunnen (x = 318) og stråle ut av dysen.
    Gir ett tett skall og et merke per trekant: 0 = vegg, 1 = avsug, 2 = dyse."""
    import innlop_varianter as iv
    b = lambda op, *m: getattr(trimesh.boolean, op)(list(m), engine="manifold"); XS = 318.
    kan = [b("intersection", k, g.boks(XS / 2, 0, 0, XS, 300, 300)) for k in iv.f22]
    m = b("difference", b("union", bygg(flaps, hale, v), *iv.f22kappe, iv.kile(raa=True)), *kan); d_ = d.DYSE
    n, c = m.face_normals, m.triangles_center; lab = np.zeros(len(n), int); xd = m.vertices[:, 0][(np.hypot(m.vertices[:, 1], m.vertices[:, 2] - g.Z_AKSE) < d_["r1"] + .1) & (m.vertices[:, 0] > 640)].max()
    lab[(n[:, 0] < -.99) & (abs(c[:, 0] - XS) < .05)] = 1; lab[(n[:, 0] > .99) & (abs(c[:, 0] - xd) < .05)] = 2
    assert m.is_watertight and m.body_count == 1; return m, lab
if __name__ == "__main__":
    for a in ((0, 0), (20, 0), (0, 10), (20, 10)): m = bygg(*a); print(a, m.is_watertight, m.body_count, round(m.area / 1e6, 3), m.bounds.round(0).tolist())
