"""Vekt, balanse og 3D-kontroll for kandidatene."""
import sys, trimesh, design_mini as d, geometry_mini as g, cfd_skall_mini as c
for n, (vg, vh) in d.KAND.items():
    if sys.argv[1:] and n not in sys.argv[1:]: continue
    d.sett(**vg); d.VHALE[n] = vh; o = [c.bygg(f, h, n) for f, h in ((0, 0), (10, 10))]; U = g.lag(False, vh["kort"]); U["vhale_h"], U["vhale_v"] = [trimesh.util.concatenate([c.v_hale(s, 0, **vh)] + ([g.hale(s)] if vh.get("lav") else [])) for s in (1, -1)]
    print(n, [m.is_watertight and m.body_count == 1 for m in o], "lengde %.0f" % o[0].bounds[1][0], "S %.4f" % d.planform()["S"], [(cg, "%.1f g + luker 3, batteri %.0f" % tuple(g.balanse(U, cg, ("vhale_h", "vhale_v"))[1:3])) for cg in (340, 350, 360)], flush=True)
