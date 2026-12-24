"""Bygger vanntett ytre skall (STL) fra design.py. Bruk: python geometry.py [elevon_grader] [utfil]"""
import sys, numpy as np, trimesh
import design as d

def naca_half(s, tc):
    s = np.clip(s, 0, 1)
    return np.maximum(5 * tc * (0.2969 * np.sqrt(s) - 0.1260 * s - 0.3516 * s**2 + 0.2843 * s**3 - 0.1036 * s**4), 0)

def body_h(x):
    """Kroppens langsgående høydefordeling 0..1."""
    return np.interp(x * 1130 / d.X_TE, [0, 40, 100, 200, 320, 450, 600, 950, 1050, 1130],
                        [.04, .16, .33, .56, .78, .93, 1.0, 1.0, .93, .78])

def halves(x, y):
    yr = np.maximum(y, d.Y_CHINE)
    c = d.X_TE - d.x_le(yr)
    s = (x - d.x_le(yr)) / c
    hw = np.where(s > 0, naca_half(s, d.TC) * c, 0)
    wb = np.minimum(d.y_edge(x), d.Y_CHINE)
    r = np.clip(y / wb, 0, 1)
    bell = np.maximum(0.5 * (1 + np.cos(np.pi * r)), 0) * body_h(x)
    canopy = 10 * np.exp(-((x - 240) / 60) ** 2) * np.exp(-(y / 20) ** 2)
    f = lambda H: (hw**3 + (H * bell) ** 3) ** (1 / 3) + d.EDGE
    return f(d.H_UP) + canopy, f(d.H_LO)

def camber(x, y, de):
    e = d.ELEVON; xh = d.X_TE - e["chord"]
    w = np.clip((y - e["y0"]) / 6, 0, 1) * np.clip((e["y1"] - y) / 6, 0, 1)
    return -np.clip(x - xh, 0, None) * np.tan(np.radians(de)) * w   # + = bakkant ned

def main_body(de=0.0):
    x = np.unique(np.concatenate([np.linspace(0, 60, 16), np.linspace(60, d.X_TE - 70, 150), np.linspace(d.X_TE - 70, d.X_TE, 20)]))
    n = 110
    eta = np.sin(np.linspace(0, np.pi / 2, n))
    eta = np.unique(np.concatenate([-eta, eta]))
    X = np.repeat(x[:, None], len(eta), 1)
    Y = eta[None, :] * d.y_edge(x)[:, None]
    up, lo = halves(X, np.abs(Y)); zc = camber(X, np.abs(Y), de)
    nx, ny = X.shape
    V = np.concatenate([np.stack([X, Y, zc + up], -1).reshape(-1, 3), np.stack([X, Y, zc - lo], -1).reshape(-1, 3)])
    I = np.arange(nx * ny).reshape(nx, ny); J = I + nx * ny
    q = lambda a, b, c, e: np.concatenate([np.stack([a, b, c], -1).reshape(-1, 3), np.stack([a, c, e], -1).reshape(-1, 3)])
    F = [q(I[:-1, :-1], I[1:, :-1], I[1:, 1:], I[:-1, 1:]), q(J[:-1, :-1], J[:-1, 1:], J[1:, 1:], J[1:, :-1]),
         q(I[:-1, -1], I[1:, -1], J[1:, -1], J[:-1, -1]), q(I[:-1, 0], J[:-1, 0], J[1:, 0], I[1:, 0]),
         q(I[0, :-1], I[0, 1:], J[0, 1:], J[0, :-1]), q(I[-1, :-1], J[-1, :-1], J[-1, 1:], I[-1, 1:])]
    m = trimesh.Trimesh(V, np.concatenate(F), process=True); m.fix_normals()
    return m

def loft(rings):
    n = len(rings[0]); V = np.concatenate(rings); F = []
    for k in range(len(rings) - 1):
        a = np.arange(n) + k * n; b = np.roll(np.arange(n), -1) + k * n
        F += [np.stack([a, b, b + n], -1), np.stack([a, b + n, a + n], -1)]
    for k, s in ((0, -1), (len(rings) - 1, 1)):
        c = len(V); V = np.vstack([V, rings[k].mean(0)])
        a = np.arange(n) + k * n; b = np.roll(np.arange(n), -1) + k * n
        F.append(np.stack([np.full(n, c), a, b][::s], -1))
    m = trimesh.Trimesh(V, np.concatenate(F), process=True); m.fix_normals(); return m

def fin(side):
    f = d.FIN; s = 0.5 * (1 - np.cos(np.linspace(0, np.pi, 40)))
    rings = []
    for t in (-0.07, 0.0, 0.5, 1.0):
        c = f["cr"] + (f["ct"] - f["cr"]) * max(t, 0); z = t * f["h"]
        xl = f["x_le"] + max(t, 0) * f["h"] * np.tan(np.radians(f["sweep"]))
        th = naca_half(s, f["tc"]) * c + 0.5
        px = np.concatenate([xl + s * c, (xl + s * c)[::-1]]); py = np.concatenate([th, -th[::-1]])
        a = np.radians(f["cant"])
        y0 = f["y"] - z * np.sin(a) + py * np.cos(a); z0 = z * np.cos(a) + py * np.sin(a)
        rings.append(np.stack([px, side * y0, z0], -1))
    return loft(rings)

def nozzle():
    n = d.NOZZLE; th = np.linspace(0, 2 * np.pi, 96, endpoint=False)
    return loft([np.stack([np.full(96, x), r * np.cos(th), 3 + r * np.sin(th)], -1)
                 for x, r in ((n["x0"], n["r0"] - 4), (n["x0"] + 50, n["r0"] - 1), (n["x1"], n["r1"]))])

def build(de=0.0):
    parts = [main_body(de), fin(1), fin(-1), nozzle()]
    assert all(p.is_watertight for p in parts), [p.is_watertight for p in parts]
    m = trimesh.boolean.union(parts, engine="manifold"); assert m.is_watertight
    return m

if __name__ == "__main__":
    de = float(sys.argv[1]) if len(sys.argv) > 1 else 0.0
    out = sys.argv[2] if len(sys.argv) > 2 else "../stl/korp_v1_ytre.stl"
    m = build(de); m.export(out)
    print(out, "vanntett", m.is_watertight, "våt overflate m2 %.3f" % (m.area / 1e6), "volum L %.2f" % (m.volume / 1e6), m.bounds.round(1).tolist())
