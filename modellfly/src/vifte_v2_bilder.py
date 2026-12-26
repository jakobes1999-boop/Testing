"""Modeller til bildene av vifte 2: i flykroppen (snittet vannrett) og på kjøkkenvekta. python vifte_v2_bilder.py <mappe>"""
import sys, os, numpy as np, trimesh, printdeler as p, vifte_v2 as q; from motor_deler_kutt import kutt
M = sys.argv[1]; D = q.deler(); T = trimesh.transformations; Z = p.Z; lagre = lambda n, m: m.export(os.path.join(M, n + ".stl"))
ytre, kanal, hull = p.kropp(); rygg = p.K(ytre, kanal, *hull[:4]); lagre("k_kropp", p.I(rygg, p.B(205, 560, -88, 88, -90, Z)))
for n in ("rotor", "nesekon", "motor", "halekon"): lagre("k_" + n, D[n].copy().apply_translation((374.6, 0, Z)))
h = D["hus"].copy().apply_translation((374.6, 0, Z)); lagre("k_hus", p.I(h, p.B(0, 700, -90, 90, -90, Z)))
R = T.rotation_matrix(-np.pi / 2, (0, 1, 0))
for n, m in dict(D, hus_kutt=kutt(D["hus"], 185, 330)).items(): lagre("b_" + n, m.copy().apply_transform(R).apply_translation((0, 0, 78)))
from shapely.geometry import box
v = trimesh.creation.extrude_polygon(box(-70, -95, 70, 75).buffer(10, quad_segs=16), 16); v.apply_translation((0, 0, -16)); lagre("b_vekt", v); s = trimesh.creation.extrude_polygon(box(-26, -96, 26, -78).buffer(2, quad_segs=8), .5); lagre("b_skjerm", s)
