"""Kolliderer batteriet med luftkanal, elektronikk eller skall? Overlapp i mm3 for hver kombinasjon."""
import json, base64, numpy as np, trimesh, geometry_mini as g, design_mini as d
d.sett(**d.KAND['k9'][0]); M = json.load(open(g.UT / "web/model.json"))
def del_(k):
    v = np.frombuffer(base64.b64decode(M["deler"][k][0]), "<i2").reshape(-1, 3) / 40; f = np.frombuffer(base64.b64decode(M["deler"][k][1]), "<u2").reshape(-1, 3)
    t = trimesh.Trimesh(v, f); t.merge_vertices(); return t
K, E1, E2 = del_("kanal"), del_("regulator"), del_("gyro")
def inni(m, B): return 0. if not m.is_watertight else trimesh.boolean.intersection([m, B], engine="manifold").volume
print("kanal tett:", K.is_watertight, K.bounds.round(0).tolist())
for k, (vekt, xb) in M["kombo"].items():
    lb, w, h = (58, 17, 30) if k.endswith('500') else (42, 21, 22); B = g.boks(xb, 0, -2, lb, w, h); p = g.plass(xb - lb / 2, xb + lb / 2, w)
    i = (K.vertices[:, 0] > xb - lb / 2) & (K.vertices[:, 0] < xb + lb / 2); klar = abs(K.vertices[i, 1]).min() - w / 2 if i.any() else 99
    print(k, vekt, "g  x %.0f-%.0f" % (xb - lb / 2, xb + lb / 2), "| overlapp kanal %.0f, elektronikk %.0f" % (inni(K, B), inni(E1, B) + inni(E2, B)), "| klaring til kanal %.1f mm" % klar, "| plass opp/ned", np.round(p, 1), "trenger", h / 2 - 2, h / 2 + 2)
