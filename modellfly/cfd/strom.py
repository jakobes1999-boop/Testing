"""Strømlinjer fra CFD. Bruk: python strom.py <ut.png> <case> [<case> ...]  -> bilde; brukes også av web-eksporten."""
import sys, re, numpy as np, pyvista as pv
from pathlib import Path
import run_cfd as rc
V = rc.V
def les(c):
    c = Path(c); (c / "c.foam").touch(); r = pv.POpenFOAMReader(str(c / "c.foam")); r.set_active_time_value(r.time_values[-1]); r.cell_to_point_creation = True; m = r.read(); g = m["internalMesh"]
    g.point_data["fart"] = np.linalg.norm(g.point_data["U"], axis=1) / V; b = m["boundary"]["fly"]; b.point_data["Cp"] = b.point_data["p"] / (.5 * V**2); return g, b
def linjer(g, b, al):
    """Frø langs forkanten (virvlene), en rekke foran flyet og over/under kroppen."""
    p = b.points; F = []; g.cell_data.clear()
    for y in np.r_[np.linspace(.004, .048, 7), np.linspace(.055, .214, 12)]:
        s = p[np.abs(p[:, 1] - y) < .003]; s = s[(s[:, 0] < .5)]; le = s[s[:, 0].argmin()]; F += [le + [-.002, .001, .0025], le + [-.004, .002, -.001]]
    a = np.radians(al); w = np.array([np.cos(a), 0, np.sin(a)])
    for y in (.01, .05, .1, .15, .2, .245):
        for z in (.045,): F.append(np.array([.3, y, z]) - w * .45 + [0, 0, .0])
    L = g.streamlines_from_source(pv.PolyData(np.array(F)), vectors="U", integration_direction="both", max_length=2.4, initial_step_length=.2, max_step_length=.4, terminal_speed=1e-3, max_steps=6000); ut = []
    for i in range(L.n_cells):
        q = L.get_cell(i).points; f = L.point_data["fart"][L.get_cell(i).point_ids]; k = (q[:, 0] > -.12) & (q[:, 0] < 1.0) & (q[:, 1] < .32)
        if k.sum() > 8: ut.append((q[k], f[k]))
    return ut
def tekst(ut, cs):
    from PIL import Image, ImageDraw, ImageFont; import matplotlib.font_manager as fm
    im = Image.open(ut).convert("RGB"); W, H = im.size; o = Image.new("RGB", (W, H + 130), "#0f1f2a"); o.paste(im, (0, 0)); dr = ImageDraw.Draw(o); F = lambda n, b=False: ImageFont.truetype(fm.findfont(fm.FontProperties(family="DejaVu Sans", weight="bold" if b else "normal")), n)
    T = [("Rolig flyging, 4° nesevinkel", "Luften følger vingen glatt hele veien."), ("Landing, 20° nesevinkel", "Luften ruller seg opp i to virvler over vingen.\nDe gir ekstra løft.")]
    for i, (a, b) in enumerate(T[:len(cs)]): dr.text((1235, 900 * i + 40), a, "#ffffff", F(44, True)); dr.multiline_text((1235, 900 * i + 104), b, "#c9d6de", F(29))
    x0, x1, y = 800, 1600, H + 30
    for x in range(x0, x1):
        t = (x - x0) / (x1 - x0) * 4; k = min(int(t), 3); C = [(31, 111, 214), (111, 182, 240), (244, 244, 240), (255, 154, 77), (224, 32, 32)]; dr.line([(x, y), (x, y + 26)], tuple(round(C[k][n] + (C[k + 1][n] - C[k][n]) * (t - k)) for n in range(3)))
    for x, t in ((x0, "40 %"), ((x0 + x1) // 2, "samme fart som flyet"), (x1, "160 %")): dr.text((x, y + 34), t, "#ffffff", F(27), anchor="ma")
    dr.text((x0 - 40, y - 2), "Tregere luft", "#ffffff", F(27), anchor="ra"); dr.text((x1 + 40, y - 2), "Raskere luft", "#ffffff", F(27)); o.save(ut)
def tegn(ut, cs):
    pl = pv.Plotter(off_screen=True, shape=(len(cs), 2), window_size=(2400, 900 * len(cs)), border=False); K = pv.LookupTable(__import__("matplotlib").colors.LinearSegmentedColormap.from_list("f", ["#1f6fd6", "#6fb6f0", "#f4f4f0", "#ff9a4d", "#e02020"]), scalar_range=(.4, 1.6))
    for i, c in enumerate(cs):
        al = float(re.search(r"_a(\d+)", c)[1]); g, b = les(c); L = linjer(g, b, al); print(c, len(L), "linjer, fart maks", round(max(f.max() for _, f in L), 2))
        T = pv.MultiBlock()
        for q, f in L:
            s = pv.lines_from_points(q); s["fart"] = f; T.append(s.tube(radius=.00085, n_sides=8))
        T = T.combine().extract_surface(algorithm="dataset_surface"); m = b.extract_surface(algorithm="dataset_surface")
        for j in (0, 1):
            pl.subplot(i, j); pl.set_background("#0f1f2a")
            for o in (0, 1):
                A = [x.copy() if not o else x.reflect((0, 1, 0), point=(0, 0, 0)) for x in (m, T)]; A = [x.rotate_y(al, point=(.36, 0, 0)) for x in A]
                pl.add_mesh(A[0].compute_normals(feature_angle=40, split_vertices=True), color="#8b98a3", smooth_shading=True, specular=.15, ambient=.25); pl.add_mesh(A[1], scalars="fart", cmap=K, lighting=False, show_scalar_bar=False)
            pl.camera.parallel_projection = True; pl.camera.focal_point = (.40, 0, .02); pl.camera.position = ((-1.5, -1.7, 1.75) if j == 0 else (.40, -3, .0)); pl.camera.up = (0, 0, 1); pl.camera.parallel_scale = .335 if j == 0 else .33
    pl.screenshot(ut); tekst(ut, cs)
def web(ut, cs, N=110):
    """Strømlinjer til 3D-siden: x, y, z i 1/20 mm og fart i 1/1000, N punkter per linje (høyre side; siden speiler)."""
    import json, base64; O = {}
    for c in cs:
        al = float(re.search(r"_a(\d+)", c)[1]); L = linjer(*les(c), al); R = []
        for q, f in L:
            s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; u = np.linspace(0, s[-1], N); R.append(np.stack([np.interp(u, s, q[:, k]) * 2e4 for k in range(3)] + [np.interp(u, s, f) * 1000], -1))
        O["%d" % al] = dict(n=len(R), N=N, d=base64.b64encode(np.round(R).astype("<i2").tobytes()).decode())
    Path(ut).write_text(json.dumps(O))
if __name__ == "__main__": (web if sys.argv[1].endswith(".json") else tegn)(sys.argv[1], sys.argv[2:])
