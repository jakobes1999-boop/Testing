"""Slicer alle deler i PrusaSlicer og summerer vekt og tid. python slice.py [fyll %] [korp|yf23]"""
import sys, re, json, subprocess; from pathlib import Path; from concurrent.futures import ThreadPoolExecutor
R = Path(__file__).resolve().parent.parent; G = Path("/tmp/claude-0/s/830083750127/scratchpad/gc"); FY = float(sys.argv[1]) if len(sys.argv) > 1 else 2.; FLY = sys.argv[2] if len(sys.argv) > 2 else 'korp'; MAPPE, UTF = ('stl/print_yf23', 'styrke/vekt_yf23.json') if FLY == 'yf23' else ('stl/print', 'styrke/vekt.json'); TYNN = ('vinge', 'flaperon', 'hale', 'finne', 'luke', 'suge')  # 0,40 mm vegg; kroppen 0,45 mm
MAT = {"LW-PLA": (.54, 235), "PETG": (1.27, 240), "TPU": (1.21, 225)}   # g/cm3 i ferdig del; LW-PLA: colorFabb 45 % flyt
def mat(n): return "PETG" if n.startswith("p_") else "TPU" if n.startswith("t_") else "LW-PLA"
def kjor(f):  # nesen er støtsone og får mer fyll
    n = f.stem; m = mat(n); tung = m != "LW-PLA"; VB = .45 if n.startswith('1_') else .40; fy = 5. if n.startswith('1_') else FY; o = G / f"{FLY}_{n}.gcode"
    c = {"layer-height": .2 if tung else .25, "first-layer-height": .25, "perimeters": 3 if tung else 1, "top-solid-layers": 4 if tung else 0, "bottom-solid-layers": 3 if tung else 0, "fill-density": "100%" if tung else f"{fy:g}%", "fill-pattern": "rectilinear" if tung else "gyroid",
         "extrusion-width": .45 if tung else VB, "external-perimeter-extrusion-width": .45 if tung else VB, "perimeter-extrusion-width": .45 if tung else VB, "infill-extrusion-width": .45, "nozzle-diameter": .4, "filament-diameter": 1.75, "filament-density": MAT[m][0], "temperature": MAT[m][1], "skirts": 0, "bed-shape": "0x0,180x0,180x180,0x180", "max-print-height": 180, "center": "90,90",
         "perimeter-speed": 40, "external-perimeter-speed": 40, "infill-speed": 50, "solid-infill-speed": 40, "travel-speed": 130, "infill-anchor": "600%", "infill-anchor-max": 20}
    if n in ("3_viftekropp", "vinge_h", "1_nese", "p_nesespant", "t_slitekant_f"):  # innstillinger til bruk: aktivt skum med 45 % flyt ved 250 grader (colorFabb)
        e = {} if tung else {"extrusion-multiplier": .45, "temperature": 250, "first-layer-temperature": 250, "bed-temperature": 55, "filament-density": 1.2}; nv = {"3": "LW-PLA_kropp", "v": "LW-PLA_vinge_hale", "1": "LW-PLA_nese", "p": "PETG", "t": "TPU"}[n[0]]; subprocess.run(["prusa-slicer", "--save", str(R / MAPPE / f"innstillinger_{nv}.ini"), *[x for k, v in {**c, **e}.items() for x in ("--" + k, str(v)) if k not in ("center",)]], capture_output=True)
    a = ["prusa-slicer", "--export-gcode", "-o", str(o)] + [x for k, v in c.items() for x in ("--" + k, str(v))] + [str(f)]; r = subprocess.run(a, capture_output=True, text=True)
    if not o.exists() or r.returncode: return n, m, None, (r.stdout + r.stderr)[-60:].replace("\n", " ")
    t = o.read_text(); g = float(re.search(r"filament used \[cm3\] = ([\d.]+)", t)[1]) * MAT[m][0]; h = re.search(r"estimated printing time \(normal mode\) = (.*)", t)[1]; s = sum(int(q) * dict(d=1440, h=60, m=1, s=0)[e] for q, e in re.findall(r"(\d+)([dhms])", h)); return n, m, round(g, 2), s
if __name__ == "__main__":
    [q.unlink() for q in G.glob(f"{FLY}_*.gcode")]
    with ThreadPoolExecutor(2) as p: L = list(p.map(kjor, sorted((R / MAPPE).glob("*.stl"))))
    for n, m, g, t in L: print(f"{n:16s} {m:7s} {g} g  {t if g is None else '%d t %02d min' % divmod(t, 60)}")
    L = [q for q in L if q[2] is not None]; print({m: round(sum(q[2] for q in L if q[1] == m), 1) for m in MAT}, "sum %.1f g, %.0f timer" % (sum(q[2] for q in L), sum(q[3] for q in L) / 60)); (R / UTF).write_text(json.dumps({q[0]: q[1:] for q in L}, indent=0))
