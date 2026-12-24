"""Vekt, balanse og 3D-kontroll for kandidatene."""
import design_mini as d, geometry_mini as g, cfd_skall_mini as c
for n, (vg, vh) in d.KAND.items():
    d.sett(**vg); d.VHALE[n] = vh; o = [c.bygg(f, h, n) for f, h in ((0, 0), (10, 10))]; U = g.lag(False, vh["kort"]); U["vhale_h"], U["vhale_v"] = c.v_hale(1, 0, **vh), c.v_hale(-1, 0, **vh)
    print(n, [m.is_watertight and m.body_count == 1 for m in o], "lengde %.0f" % o[0].bounds[1][0], "S %.4f" % d.planform()["S"], [(cg, "%.1f g + luker 3, batteri %.0f" % tuple(g.balanse(U, cg, ("vhale_h", "vhale_v"))[1:3])) for cg in (340, 350, 360)], flush=True)
