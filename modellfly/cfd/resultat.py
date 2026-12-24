"""Samler CFD-kjøringene: CL, CD, Cm, konvergens. Bruk: python resultat.py <mappe> -> ../resultater/cfd_mini.json"""
import sys, json, re, numpy as np
from pathlib import Path
from forces import forces
D = {}
for c in sorted(Path(sys.argv[1]).glob("*_a*"), key=lambda p: (p.name.split("_a")[0], float(p.name.split("_a")[1]))):
    t = sorted(int(x.name) for x in c.iterdir() if x.name.isdigit() and x.name != "0")
    if len(t) < 2: continue
    f = [forces(c, k) for k in t[-3:]]; a = {k: float(np.mean([x[k] for x in f])) for k in f[0]}; a["it"] = t[-1]; a["dCL"] = float(np.ptp([x["CL"] for x in f])); a["dCm"] = float(np.ptp([x["Cm"] for x in f]))
    n, al = c.name.split("_a"); D.setdefault(n, {})[al] = a; print(f"{n:6s} {al:>4s}° it {t[-1]}  CL {a['CL']:.3f} (±{a['dCL']/2:.3f})  CD {a['CD']:.4f}  Cm {a['Cm']:+.4f} (±{a['dCm']/2:.4f})  L/D {a['CL']/a['CD']:.1f}  y+ {a['yplus']:.0f}")
(Path(__file__).resolve().parent.parent / "resultater/cfd_mini.json").write_text(json.dumps(D, indent=1))
