"""Mekanismen som dreier halene på YF-23: 3 mm aksling i to lagre, arm inne i kroppen, stang og servo i vingeroten. python yf23_hale.py"""
import sys, itertools, numpy as np, trimesh, yf23 as y; from yf23_plass import fri_hale, drei, I, D, E_, R
S = lambda p, q, r, n=24: trimesh.creation.cylinder(r, segment=(p, q), sections=n); U = lambda *m: trimesh.boolean.union(list(m), **E_); rom_ = lambda m: m.volume if len(m.faces) else 0.
ARM, SA, SERVO = 7., 10., dict(x=400., y=48., z=1., l=22., b=17., h=8.5, arm=8., ned=1)
def speil(m, sd):
    if sd < 0: m = m.copy(); m.apply_transform(np.diag([1, -1, 1, 1.])); m.fix_normals()
    return m
def deler(a=0., s=None):
    """Styrbord side ved haleutslag a (grader, bakkant opp positivt)."""
    s = s or SERVO; p0, u = y.akse(1); n = np.array([0, u[2], -u[1]]); rot = lambda v: R(np.radians(-a), u)[:3, :3] @ v; P = {}; h0 = p0 - u * SA; ht = h0 + rot(n) * ARM
    P["aksling"] = S(p0 + u * 48, p0 - u * 14.2, 1.5); P["lager"] = trimesh.util.concatenate([D(S(p0 - u * .8, p0 - u * 7.8, 3.2), S(p0 + u, p0 - u * 9, 1.55)), D(S(p0 - u * 12, p0 - u * 14.6, 3.2), S(p0 - u * 11, p0 - u * 16, 1.55))])
    P["arm"] = U(S(h0 + u * 1.2, h0 - u * 1.2, 3.), S(ht + u * .9, ht - u * .9, 1.9), trimesh.convex.convex_hull(np.array([h0 + e * u * .9 + f * np.array([1., 0, 0]) * 2.6 for e in (1, -1) for f in (1, -1)] + [ht + e * u * .9 + f * np.array([1., 0, 0]) * 1.6 for e in (1, -1) for f in (1, -1)])))
    ya = s["y"] - s["b"] / 2 - 2.2; c0 = np.array([s["x"] + 5., ya, s["z"]]); al = np.arcsin(np.clip((ht[0] - h0[0]) / s["arm"], -1, 1)); st = c0 + s["arm"] * np.array([np.sin(al), 0, -s["ned"] * np.cos(al)])
    P["servo"] = U(trimesh.creation.box((s["l"], s["b"], s["h"]), trimesh.transformations.translation_matrix((s["x"], s["y"], s["z"]))), S((c0[0], ya + 3, s["z"]), (c0[0], ya - .6, s["z"]), 2.2)); P["servoarm"] = U(S(c0 + [0, .7, 0], c0 - [0, .7, 0], 2.8), S(st + [0, .7, 0], st - [0, .7, 0], 1.7), trimesh.convex.convex_hull(np.array([q + [f * w, e * .7, 0] for q, w in ((c0, 2.4), (st, 1.4)) for e in (1, -1) for f in (1, -1)])))
    P["stang"] = S(st, ht, .6); P["_ender"] = (st, ht); return P
def feil(P, ytre, unna, vegg=.0): return {k: (round(rom_(D(m, ytre)), 1), round(rom_(I(m, unna)), 1)) for k, m in P.items() if k in ("lager", "arm", "servo", "servoarm", "stang")}
if __name__ == "__main__":
    ytre = U(y.ytre(haler=False), y.kappe(1)); unna = U(y.kanal(1), y.stralerør(1.2), S((436, 0, 1.5), (476, 0, 1.5), 18.9), S((445, 18, 1.5), (445, 190, 1.5), 2.2)); best = []
    for x, yy, z, ned in itertools.product((392., 400., 408., 416.), (48., 54., 60.), (-2., 1., 4.), (1, -1)):
        s = dict(SERVO, x=x, y=yy, z=z, ned=ned); f = feil(deler(0, s), ytre, unna); t = sum(a + b for a, b in f.values()); best.append((round(t, 1), x, yy, z, ned, {k: v for k, v in f.items() if sum(v) > 0}))
    best.sort(key=lambda q: (q[0], q[1])); [print(b) for b in best[:8]]
