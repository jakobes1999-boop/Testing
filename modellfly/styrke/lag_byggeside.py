"""Skriver web_bygg/deler.json: printdeler og innmat i monteringsposisjon, med vekt og printtid."""
import json, base64, numpy as np, trimesh, sys; from pathlib import Path
R = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(R / "src")); import printdeler as p, vifte_mini as vm, geometry_mini as g, balanse as b
D, _ = p.lag(); W = json.loads((R / "styrke/vekt.json").read_text()); m, x, xr, *_ = b.regn(); Z = g.Z_AKSE; V = vm.deler(); c = trimesh.util.concatenate
I = dict(batteri=g.boks(x, 0, 2.5, 58, 17, 30), regulator=g.boks(xr, 0, -9, 30, 16, 7), gyro=g.boks(169, 0, 5, 24, 16, 10), servoer=c([g.boks(438, s * 47, 0, 20, 20, 8.5) for s in (1, -1)] + [g.boks(470, 0, 22.9, 20, 18, 8.2)]), roer_h=g.stang((452, 19, Z), (452, 191, Z), 2), roer_v=g.stang((452, -19, Z), (452, -191, Z), 2), vifte=c([V[k].copy().apply_translation((375, 0, Z)) for k in ("hus", "halekon", "motor")]), rotor=c([V[k].copy().apply_translation((375, 0, Z)) for k in ("rotor", "nesekon")]))
def pk(q):
    q = q.copy(); q.merge_vertices(); v = np.round(q.vertices * 40).astype("<i2"); assert len(v) < 65536 and np.abs(q.vertices).max() < 800; return [base64.b64encode(v.tobytes()).decode(), base64.b64encode(q.faces.astype("<u2").tobytes()).decode()]
ut = dict(deler={k: pk(q) for k, q in D.items()}, innmat={k: pk(q) for k, q in I.items()}, vekt={k: [W[k][0], W[k][1], W[k][2]] for k in D}, total=round(m), batteri=[round(x - 29 - 45), round(x + 29 - 45)], cg=round(b.CG - 45))
f = R / "web_bygg/deler.json"; f.write_text(json.dumps(ut)); print(f.stat().st_size, ut["total"], ut["batteri"], ut["cg"], sum(len(q.faces) for q in D.values()))
