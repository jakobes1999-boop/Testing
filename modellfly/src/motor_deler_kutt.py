import numpy as np, trimesh, vifte_mini as v; from shapely.geometry import Polygon; T = trimesh.transformations
def kutt(m, a0=200, a1=340, r=60):   # fjerner et kakestykke av kanalen så man ser inn
    a = np.radians(np.linspace(a0, a1, 24)); k = trimesh.creation.extrude_polygon(Polygon(np.vstack([[0, 0], np.c_[r * np.cos(a), r * np.sin(a)]])), 300); k.apply_transform(T.rotation_matrix(np.pi / 2, (0, 1, 0)) @ T.rotation_matrix(np.pi / 2, (0, 0, 1))); k.apply_translation((-100, 0, 0)); return v.dif(m, k)
