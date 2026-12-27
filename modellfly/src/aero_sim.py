"""Samler CFD, demping (VLM), vekt og treghet til sim/data/aero.json. Mangler et CFD-punkt, brukes VLM-verdien og det skrives ut."""
import json, sys, re, numpy as np; from pathlib import Path; R = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(R / "cfd")); C = Path(sys.argv[1]); A = sys.argv; sys.argv = ["x"]
import krefter as kr
D = json.loads((R / "resultater/demping.json").read_text()); M = json.loads((R / "resultater/masse.json").read_text()); LAG = R / "resultater/cfd_drift.json"; K = json.loads(LAG.read_text()) if LAG.exists() else {}
def les(n):
    p = C / n; t = sorted(int(x.name) for x in p.iterdir() if x.name.isdigit() and x.name != "0") if p.exists() else []
    if t and t[-1] >= 300 and K.get(n, {}).get("it") != t[-1]: K[n] = dict(it=t[-1], **kr.snitt(p)[1])
    return K.get(n)
ut = {}
OPP = dict(korp=((-6, 4, 12, 20, 28), (4, 20), (6, 20), ("f15", 15), "h10"), sr71=((-4, 5, 12, 20, 28), (5, 18), (6, 18), ("e10", -10), "r10")); OPP["yf23"] = OPP["korp"]
for fly, pre, mn, xr in (("korp", "k11d", "korp", .358), ("yf23", "yf2d", "yf23", .372), ("sr71", "sr1d", "sr71", .585)):
    ALF, RA, YA, FN, HN = OPP[fly]
    P = kr.ref(pre); ks = .7 if fly == "sr71" else 1.; S, b, c = float(P["S"]) / ks**2, float(P["b"]) / ks, float(P["MAC"]) / ks; m = M[mn]; dx = (m["cg"][0] - xr) / c; d = D[fly]; mangler = []; B = {}
    for a in ALF:
        q = les(f"{pre}_a{a}"); B[a] = q
        if not q: mangler.append(a)
    al = [a for a in B if B[a]]; T = dict(a=al, CX=[-B[a]["CX"] for a in al], CZ=[-B[a]["CZ"] for a in al], Cm=[round(B[a]["Cm"] + B[a]["CZ"] * dx, 5) for a in al])   # standard akser: x fram, z ned; moment om eget tyngdepunkt
    def ror(navn, grad, nokkel, vlm):   # virkning av én side pr. grad ved 4 og 20 grader
        r = []
        for a in RA:
            q, o = les(f"{pre}{navn}_a{a}"), B.get(a) or ({k: float(np.interp(a, al, [B[j][k] for j in al])) for k in ("CX", "CZ", "Cm", "Cl", "Cn", "CY")} if len(al) > 2 else None)
            if q and o: e = lambda k: (q[k] - o[k]) / grad / 2; r.append(dict(CX=-e("CX"), CZ=-e("CZ"), Cm=e("Cm") + e("CZ") * dx, Cl=-e("Cl"), Cn=-e("Cn"), CY=e("CY")))
            else:
                mangler.append(f"{navn}_a{a}"); v, u = d[nokkel], d[vlm]; g = np.pi / 180 * (1 if nokkel == "flaps" else -1) * .8; r.append(dict(CX=-.0004, CZ=-v["CL"] * g / 2, Cm=v["Cm"] * g / 2, Cl=-abs(u["Cl"]) * abs(g) / 2 * (1 if nokkel == "flaps" else -1), Cn=0. if nokkel == "flaps" else u["Cn"] * -g / 2, CY=0.))
        return {k: [round(float(q[k]), 6) for q in r] for k in r[0]}
    y = []
    for a in YA:
        q = les(f"{pre}y5_a{a}"); be = np.radians(5)
        if q: y.append(dict(CY=-q["CY"] / be, Cl=q["Cl"] / be, Cn=q["Cn"] / be + (q["CY"] / be) * dx * c / b))
        else: mangler.append(f"y5_a{a}"); y.append({k: d["be"][k] for k in ("CY", "Cl", "Cn")})
    sk = 1.
    a4 = ALF[1]
    if a4 in al and 12 in al: sk = float(np.clip((B[12]["CZ"] - B[a4]["CZ"]) / np.radians(12 - a4) / d["alfa"]["CL"], .8, 1.4))
    f = les(f"{pre}full_a12"); full = {k: round(f[k] - B[12][k], 4) for k in ("CL", "CD", "Cm")} if f and B.get(12) else None
    ut[fly] = dict(S=S, b=b, c=c, m=m["m"], I=[m["Iyy"], m["Izz"], m["Ixx"], m["Ixz"]], cg=m["cg"], tab=T, flap=ror(*FN, "flaps", "balanse"), hale=ror(HN, 10, "hale", "hale_ulik"), beta={k: [round(float(q[k]), 4) for q in y] for k in y[0]},
        demp={a: {k: round(v * (sk if a in ("p", "q") else 1), 4) for k, v in d[a].items()} for a in ("p", "q", "r")}, full=full)
    i4 = al.index(a4) if a4 in al and 12 in al else None; n = np.polyfit(T["CZ"][i4:i4 + 2], T["Cm"][i4:i4 + 2], 1)[0] if i4 is not None else 0; print(fly, "mangler CFD:", mangler or "ingenting", "| stabilitetsmargin %.1f %% = %.0f mm" % (n * 100, n * c * 1e3), "| CFD/VLM %.2f" % sk, "| full gass", full); ut[fly]["margin"] = round(float(n), 4)
for f in ut.values():
    if len(f['tab']['a']) < 3: f['tab'] = ut['korp']['tab']   # midlertidig til egen CFD er ferdig
LAG.write_text(json.dumps(K, indent=0)); (R / "sim/data/aero.json").write_text(json.dumps(ut)); (R / "resultater/aero_sim.json").write_text(json.dumps(ut, indent=1))
