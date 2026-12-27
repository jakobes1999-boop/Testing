"""OpenFOAM RANS (k-omega SST) av halvmodell. Kjør: python run_cfd.py <arbeidsmappe> mesh <navn> <flaps> <hale> <nivå>
                                              python run_cfd.py <arbeidsmappe> solve <navn> <alfa> [iter]"""
import sys, os, re, subprocess, shutil, numpy as np
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent / "src"))
import design_mini as d; d.NU, d.RHO = 1.46e-5, 1.225
os.environ.setdefault("WM_PROJECT_DIR", "/usr/share/openfoam")
V = 8.0; XCG = 0.345
# m/s i avsug og dyse: marsj (0,0147 m3/s) og full gass (0,028 m3/s), samme luftmengde inn og ut
JET = lambda n: "dj" in n   # jetutgavene 2.0: samme nett, men 80 m/s og seighet skalert så strømningen svarer til 1,8 m Blackbird og 2,5 ganger så stor YF-23
fart = lambda n: 80. if JET(n) else 25. if n[0] == "s" else V   # Blackbird regnes i 0,7 skala og høyere fart, så strømningen ligner 1 m fly i ca. 63 km/t
SK = lambda n: .7e-3 if n[0] == "s" else 1e-3
seig = lambda n: 1.46e-5 * ((.7 / 1.8 if n[0] == "s" else 1 / 2.5) if JET(n) else 1)
luft = lambda n: ((36., 78.), (31., 98.))[n[0] == "y"] if JET(n) else ((43.1, 37.9), (59.2, 52.0))["full" in n] if n[0] == "s" else ((11.2, 18.1), (12.3, 15.4), (21.3, 34.4), (23.4, 29.2))[2 * ("full" in n) + (n[0] == "y")]
DRIFT = lambda n: re.match(r"(k11|yf\d*|sr\d*)d", n)
def soner(c, m, lab, name, lev, ym):
    """Skriver STL med navngitte soner: skrog, innt (inntak og kile, finere nett), sug og dyse. m er i meter."""
    import trimesh; import cfd_skall_mini as g
    lo, hi = g.INNT if name[0] == "k" else __import__("sr71" if name[0] == "s" else "yf23").INNT; ko = m.triangles_center / SK(name); sk = SK(name) * 1e3; yj = .1036 if name[0] == "s" else 0.
    if ym: ko = trimesh.transform_points(ko, trimesh.transformations.rotation_matrix(np.radians(float(ym[1])), (0, 0, 1), (XCG / SK(name), 0, 0)))
    ko[:, 1] = abs(ko[:, 1]); lab = np.where((lab == 0) & np.all((ko > lo) & (ko < hi), 1), 3, lab); ut = []
    for k, nv in ((0, "skrog"), (3, "innt"), (1, "sug"), (2, "dyse")):
        ut.append("solid %s\n" % nv + "".join("facet normal %.6g %.6g %.6g\nouter loop\n" % tuple(a) + "".join("vertex %.7g %.7g %.7g\n" % tuple(q) for q in t) + "endloop\nendfacet\n" for a, t in zip(m.face_normals[lab == k], m.triangles[lab == k])) + "endsolid %s\n" % nv)
    (c / "constant/triSurface/fly.stl").write_text("".join(ut)); W = "patchInfo{type wall;}"; Q = "patchInfo{type patch;}"
    return ("regions{skrog{name skrog;}innt{name innt;}sug{name sug;}dyse{name dyse;}}",
            f"regions{{skrog{{level ({lev} {lev+1});{W}}}innt{{level ({lev+1} {lev+2});{W}}}sug{{level ({lev+1} {lev+1});{Q}}}dyse{{level ({lev+1} {lev+1});{Q}}}}}",
            f"innb{{type searchableBox;min ({sk*lo[0]/1e3-.01} {-sk*hi[1]/1e3-.01 if ym else -1} {sk*lo[2]/1e3-.006});max ({sk*hi[0]/1e3} {sk*hi[1]/1e3+.01} {sk*hi[2]/1e3+.004});}}" + "".join(f"straale{i}{{type searchableCylinder;point1 (0.63 {y} 0.0015);point2 (1.0 {y} 0.0015);radius 0.03;}}" for i, y in enumerate((yj, -yj) if ym and yj else (yj,))),
            f"innb{{mode inside;levels ((1e15 {lev if ym or name[0] == 's' else lev+1}));}}" + "".join(f"straale{i}{{mode inside;levels ((1e15 {lev - (name[0] == 's')}));}}" for i in range(2 if ym and yj else 1)))
P = d.planform()
H = lambda c, o: "FoamFile{version 2.0;format ascii;class %s;object %s;}\n" % (c, o)
KW = r"\b(hex|simpleGrading|levels|vertices|blocks|boundary|faces|features|level|levels|min|max|locationInMesh|patches|CofR|liftDir|dragDir|pitchAxis|libs)\("
def w(p, s): s = re.sub(KW, r"\1 (", s); p.parent.mkdir(parents=True, exist_ok=True); p.write_text(s)
def sh(cmd, cwd, log):
    with open(cwd / log, "w") as f: subprocess.run(cmd, cwd=cwd, env={**os.environ, "PWD": str(cwd)}, stdout=f, stderr=subprocess.STDOUT, check=True)

def mesh(root, name, flaps, hale, lev):
    import cfd_skall_mini as g
    kd = re.match(r"k\d+", name)
    if kd: vg, d.VHALE[name] = d.KAND[kd[0]]; d.VHALE[kd[0]] = d.VHALE[name]; d.sett(**vg)
    c = root / f"mesh_{name}"; shutil.rmtree(c, ignore_errors=True); c.mkdir(parents=True)
    drift = DRIFT(name)   # k11d..., yfd...: åpne inntak, avsug og stråle
    if drift: m, lab = (g.bygg_drift(flaps, hale) if name[0] == "k" else __import__("sr71" if name[0] == "s" else "yf23").bygg_drift(flaps, hale)); m.apply_scale(SK(name))
    else: m = __import__("yf23").bygg(flaps, hale) if name.startswith("yf") else g.bygg(flaps, hale, next((k for k in ("tett", "opp") if k in name), "bak") if name.startswith("v") else (name if kd else None)); m.apply_scale(1e-3)
    ym = re.search(r"y(\d+)$", name)  # navn som slutter på y<grader>: hel modell i skrå luftstrøm
    if ym: import trimesh; m.apply_transform(trimesh.transformations.rotation_matrix(-np.radians(float(ym[1])), (0, 0, 1), (XCG, 0, 0)))
    (c / "constant/triSurface").mkdir(parents=True); REG = FLATE = BOKS = BNIV = ""
    if drift: REG, FLATE, BOKS, BNIV = soner(c, m, lab, name, lev, ym)
    else: m.export(c / "constant/triSurface/fly.stl")
    w(c / "system/controlDict", H("dictionary", "controlDict") + "application snappyHexMesh;startFrom startTime;startTime 0;stopAt endTime;endTime 1;deltaT 1;writeControl timeStep;writeInterval 1;writeFormat ascii;")
    w(c / "system/fvSchemes", H("dictionary", "fvSchemes") + "ddtSchemes{default none;}gradSchemes{default Gauss linear;}divSchemes{default none;}laplacianSchemes{default none;}interpolationSchemes{default linear;}snGradSchemes{default corrected;}")
    w(c / "system/fvSolution", H("dictionary", "fvSolution"))
    w(c / "system/blockMeshDict", H("dictionary", "blockMeshDict") + """
vertices((-2.4 0 -3)(4.8 0 -3)(4.8 3 -3)(-2.4 3 -3)(-2.4 0 3)(4.8 0 3)(4.8 3 3)(-2.4 3 3));
blocks(hex(0 1 2 3 4 5 6 7)(48 20 40) simpleGrading(1 1 1));
boundary(inn{type patch;faces((0 4 7 3)(0 3 2 1));}ut{type patch;faces((1 2 6 5)(4 5 6 7));}side{type patch;faces((3 7 6 2));} sym{type symmetryPlane;faces((0 1 5 4));});""")
    if ym: p = c / "system/blockMeshDict"; p.write_text(re.sub(r"\((-2\.4|4\.8) 0 (-?3)\)", r"(\1 -3 \2)", p.read_text()).replace("(48 20 40)", "(48 40 40)").replace("sym{type symmetryPlane;faces ((0 1 5 4));}", "side2{type patch;faces ((0 1 5 4));}"))
    w(c / "system/surfaceFeatureExtractDict", H("dictionary", "surfaceFeatureExtractDict") + "fly.stl{extractionMethod extractFromSurface;extractFromSurfaceCoeffs{includedAngle 140;}writeObj no;}")
    w(c / "system/snappyHexMeshDict", H("dictionary", "snappyHexMeshDict") + f"""
castellatedMesh true;snap true;addLayers true;
geometry{{fly.stl{{type triSurfaceMesh;name fly;{REG}}} {BOKS}
 boks1{{type searchableBox;min(-0.08 -1 -0.1);max(1.05 0.3 0.24);}}
 virvel{{type searchableBox;min(0.15 -1 -0.01);max(0.76 0.22 0.08);}}}}
castellatedMeshControls{{maxLocalCells 4000000;maxGlobalCells 6000000;minRefinementCells 10;maxLoadUnbalance 0.1;nCellsBetweenLevels 3;
 features({{file "fly.eMesh";level {lev+1};}});
 refinementSurfaces{{fly{{level({lev} {lev+1});patchInfo{{type wall;}}{FLATE}}}}}
 resolveFeatureAngle 30;
 refinementRegions{{boks1{{mode inside;levels((1e15 {lev-2}));}}virvel{{mode inside;levels((1e15 {lev-1}));}}{BNIV}}}
 locationInMesh(-2.013 2.017 1.019);allowFreeStandingZoneFaces true;}}
snapControls{{nSmoothPatch 3;tolerance 2;nSolveIter 50;nRelaxIter 5;nFeatureSnapIter 10;implicitFeatureSnap false;explicitFeatureSnap true;multiRegionFeatureSnap false;}}
addLayersControls{{relativeSizes true;layers{{fly{{nSurfaceLayers 3;}}}}expansionRatio 1.25;finalLayerThickness 0.45;minThickness 0.1;nGrow 0;featureAngle 130;slipFeatureAngle 30;nRelaxIter 5;nSmoothSurfaceNormals 1;nSmoothNormals 3;nSmoothThickness 10;maxFaceThicknessRatio 0.5;maxThicknessToMedialRatio 0.3;minMedianAxisAngle 90;nBufferCellsNoExtrude 0;nLayerIter 50;}}
meshQualityControls{{maxNonOrtho 65;maxBoundarySkewness 20;maxInternalSkewness 4;maxConcave 80;minVol 1e-14;minTetQuality 1e-15;minArea -1;minTwist 0.02;minDeterminant 0.001;minFaceWeight 0.05;minVolRatio 0.01;minTriangleTwist -1;nSmoothScale 4;errorReduction 0.75;}}
mergeTolerance 1e-6;""")
    sh(["blockMesh"], c, "log.block"); sh(["surfaceFeatureExtract"], c, "log.feat"); sh(["snappyHexMesh", "-overwrite"], c, "log.snappy"); sh(["checkMesh"], c, "log.check")

def solve(root, name, al, it):
    V = fart(name); c = root / f"{name}_a{al:g}"; shutil.rmtree(c, ignore_errors=True); (c / "constant").mkdir(parents=True)
    (c / "constant/polyMesh").symlink_to(root / f"mesh_{name}/constant/polyMesh")
    a = np.radians(al); u = f"({V*np.cos(a):.6f} 0 {V*np.sin(a):.6f})"; k = 1.5 * (0.003 * V) ** 2; om = k / (5 * seig(name))
    drift = DRIFT(name); gass = luft(name)
    vegg = lambda wall, sug, dyse: ("fly{%s}" % wall) if not drift else "skrog{%s}innt{%s}sug{%s}dyse{%s}" % (wall, wall, sug, dyse)
    bc = lambda far, wall, sug="type zeroGradient;", dyse="type zeroGradient;": "boundaryField{" + ("side2{type slip;}" if re.search(r"y\d+$", name) else "sym{type symmetryPlane;}") + "side{type slip;}inn{%s}ut{%s}" % far + vegg(wall, sug, dyse) + "}"
    fs = lambda v: (f"type fixedValue;value uniform {v};", f"type inletOutlet;inletValue uniform {v};value uniform {v};")
    w(c / "0/U", H("volVectorField", "U") + f"dimensions [0 1 -1 0 0 0 0];internalField uniform {u};" + bc(fs(u), "type noSlip;", *(f"type fixedValue;value uniform ({q} 0 0);" for q in gass)))
    w(c / "0/p", H("volScalarField", "p") + "dimensions [0 2 -2 0 0 0 0];internalField uniform 0;" + bc(("type zeroGradient;", "type fixedValue;value uniform 0;"), "type zeroGradient;"))
    w(c / "0/k", H("volScalarField", "k") + f"dimensions [0 2 -2 0 0 0 0];internalField uniform {k};" + bc(fs(k), f"type kqRWallFunction;value uniform {k};", dyse=f"type fixedValue;value uniform {1.5 * (.05 * gass[1])**2};"))
    w(c / "0/omega", H("volScalarField", "omega") + f"dimensions [0 0 -1 0 0 0 0];internalField uniform {om};" + bc(fs(om), f"type omegaWallFunction;value uniform {om};", dyse=f"type fixedValue;value uniform {np.sqrt(1.5) * .05 * gass[1] / .09**.25 / .0025};"))
    w(c / "0/nut", H("volScalarField", "nut") + f"dimensions [0 2 -1 0 0 0 0];internalField uniform {k/om};" + bc(("type calculated;value uniform 0;",) * 2, "type nutUSpaldingWallFunction;value uniform 0;", *("type calculated;value uniform 0;",) * 2))
    w(c / "constant/transportProperties", H("dictionary", "transportProperties") + f"transportModel Newtonian;nu {seig(name)};")
    w(c / "constant/turbulenceProperties", H("dictionary", "turbulenceProperties") + "simulationType RAS;RAS{RASModel kOmegaSST;turbulence on;printCoeffs off;}")
    w(c / "system/controlDict", H("dictionary", "controlDict") + f"""application simpleFoam;startFrom startTime;startTime 0;stopAt endTime;endTime {it};deltaT 1;writeControl timeStep;writeInterval 50;purgeWrite 0;writeFormat ascii;""")
    w(c / "system/fvSchemes", H("dictionary", "fvSchemes") + "ddtSchemes{default steadyState;}gradSchemes{default cellLimited Gauss linear 1;}divSchemes{default none;div(phi,U) bounded Gauss linearUpwind grad(U);div(phi,k) bounded Gauss upwind;div(phi,omega) bounded Gauss upwind;div((nuEff*dev2(T(grad(U))))) Gauss linear;div(div(phi,U)) Gauss linear;}laplacianSchemes{default Gauss linear limited 0.5;}interpolationSchemes{default linear;}snGradSchemes{default limited 0.5;}wallDist{method meshWave;}")
    w(c / "system/fvSolution", H("dictionary", "fvSolution") + 'solvers{p{solver GAMG;smoother GaussSeidel;tolerance 1e-8;relTol 0.05;}Phi{$p;}"(U|k|omega)"{solver smoothSolver;smoother symGaussSeidel;tolerance 1e-9;relTol 0.1;}}SIMPLE{consistent no;nNonOrthogonalCorrectors 0;pRefCell 0;pRefValue 0;}potentialFlow{nNonOrthogonalCorrectors 5;}relaxationFactors{fields{p 0.3;}equations{U 0.6;k 0.5;omega 0.5;}}')
    sh(["simpleFoam"], c, "log.simple")

if __name__ == "__main__":
    root = Path(sys.argv[1]).resolve(); n = sys.argv[3]
    if sys.argv[2] == "mesh": mesh(root, n, float(sys.argv[4]), float(sys.argv[5]), int(sys.argv[6]))
    else: solve(root, n, float(sys.argv[4]), int(sys.argv[5]) if len(sys.argv) > 5 else 500)
