"""Delene til de fotorealistiske Blackbird-bildene. python sr71_blend.py <mappe>"""
import sys, os, numpy as np, trimesh, sr71 as s, geometry_mini as g; M = sys.argv[1]; cc = trimesh.util.concatenate; L = lambda n, m: m.export(os.path.join(M, "sr71_" + n + ".stl")); b = s.b
def kutt(sd, y0, y1, c, gap=0.):   # elevon bak hengsellinjen
    h = lambda y: float(s.x_te(np.array(y))) - c - gap; P = [(h(y0 - gap), y0 - gap), (h(y1 + gap), y1 + gap), (h(y1) + 90, y1 + gap), (h(y0) + 90, y0 - gap)]; return trimesh.convex.convex_hull(np.array([(x, sd * y, z) for x, y in P for z in (-24, 24)], float))
K = [(sd, *e) for sd in (1, -1) for e in s.ELEV.values()]; ving = s.hoved(); gon = b("union", s.gondol(1), s.gondol(-1)); kan = [s.kanal(1), s.kanal(-1)]
sk = b("difference", s.skall(), *[b("difference", kutt(*k, .7), gon) for k in K]); c = sk.triangles_center; r = np.hypot(abs(c[:, 1]) - s.YG, c[:, 2] - s.ZG); inn = (r < 22.2) & (c[:, 0] > s.XLIP + 6); gl = (abs(c[:, 1]) < 13) & (c[:, 2] > 20) & (c[:, 0] > 158) & (c[:, 0] < 212) & (sk.face_normals[:, 2] > .15)
gl = (np.abs(c[:, 0] - 180) < 17) & (np.abs(c[:, 1]) > 2.2) & (np.abs(c[:, 1]) < 13.5) & (c[:, 2] > 23.5) & (sk.face_normals[:, 2] > .1)
sub = lambda i: sk.submesh([np.where(i)[0]], append=True, repair=False); L("skall", sub(~inn & ~gl)); L("inn", sub(inn))
if gl.any(): L("glass", sub(gl))
L("elevon", b("union", *[b("difference", b("intersection", ving, kutt(*k)), gon) for k in K])); L("finne", cc([s.fin(1), s.fin(-1)])); L("spiss", cc([s.spiss(1), s.spiss(-1)])); U = s.understell(); L("legg", cc([u[1] for u in U])); L("hjul", cc([u[2] for u in U]))
R = []
for sd in (1, -1):   # vifte med 12 blad foran motoren
    for k in range(12):
        a = 2 * np.pi * k / 12; bl = trimesh.creation.box((9, 11, .9)); bl.apply_transform(trimesh.transformations.rotation_matrix(np.radians(38), (0, 1, 0))); bl.apply_translation((s.VIFTE + 10, 15.4, 0)); bl.apply_transform(trimesh.transformations.rotation_matrix(a, (1, 0, 0))); bl.apply_translation((0, sd * s.YG, s.ZG)); R.append(bl)
L("rotor", cc(R)); print({f: round(os.path.getsize(os.path.join(M, f)) / 1e6, 1) for f in sorted(os.listdir(M)) if f.startswith("sr71")})
