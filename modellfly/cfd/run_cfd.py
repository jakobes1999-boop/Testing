"""OpenFOAM RANS (k-omega SST) av halvmodell. Kjør: python run_cfd.py <arbeidsmappe> mesh <navn> <flaps> <hale> <nivå>
                                              python run_cfd.py <arbeidsmappe> solve <navn> <alfa> [iter]"""
import sys, os, re, subprocess, shutil, numpy as np
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent / "src"))
import design_mini as d; d.NU, d.RHO = 1.46e-5, 1.225
os.environ.setdefault("WM_PROJECT_DIR", "/usr/share/openfoam")
V = 8.0; XCG = 0.345
P = d.planform()
H = lambda c, o: "FoamFile{version 2.0;format ascii;class %s;object %s;}\n" % (c, o)
KW = r"\b(hex|simpleGrading|levels|vertices|blocks|boundary|faces|features|level|levels|min|max|locationInMesh|patches|CofR|liftDir|dragDir|pitchAxis|libs)\("
def w(p, s): s = re.sub(KW, r"\1 (", s); p.parent.mkdir(parents=True, exist_ok=True); p.write_text(s)
def sh(cmd, cwd, log):
    with open(cwd / log, "w") as f: subprocess.run(cmd, cwd=cwd, env={**os.environ, "PWD": str(cwd)}, stdout=f, stderr=subprocess.STDOUT, check=True)

def mesh(root, name, flaps, hale, lev):
    import cfd_skall_mini as g
    kd = re.match(r"k\d+", name)
    if kd: vg, d.VHALE[name] = d.KAND[kd[0]]; d.sett(**vg)
    c = root / f"mesh_{name}"; shutil.rmtree(c, ignore_errors=True); c.mkdir(parents=True)
    m = g.bygg(flaps, hale, next((k for k in ("tett", "opp") if k in name), "bak") if name.startswith("v") else (name if kd else None)); m.apply_scale(1e-3)
    ym = re.search(r"y(\d+)$", name)  # navn som slutter på y<grader>: hel modell i skrå luftstrøm
    if ym: import trimesh; m.apply_transform(trimesh.transformations.rotation_matrix(-np.radians(float(ym[1])), (0, 0, 1), (XCG, 0, 0)))
    (c / "constant/triSurface").mkdir(parents=True); m.export(c / "constant/triSurface/fly.stl")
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
geometry{{fly.stl{{type triSurfaceMesh;name fly;}}
 boks1{{type searchableBox;min(-0.08 -1 -0.1);max(1.05 0.3 0.24);}}
 virvel{{type searchableBox;min(0.15 -1 -0.01);max(0.76 0.22 0.08);}}}}
castellatedMeshControls{{maxLocalCells 4000000;maxGlobalCells 6000000;minRefinementCells 10;maxLoadUnbalance 0.1;nCellsBetweenLevels 3;
 features({{file "fly.eMesh";level {lev+1};}});
 refinementSurfaces{{fly{{level({lev} {lev+1});patchInfo{{type wall;}}}}}}
 resolveFeatureAngle 30;
 refinementRegions{{boks1{{mode inside;levels((1e15 {lev-2}));}}virvel{{mode inside;levels((1e15 {lev-1}));}}}}
 locationInMesh(-2.013 2.017 1.019);allowFreeStandingZoneFaces true;}}
snapControls{{nSmoothPatch 3;tolerance 2;nSolveIter 50;nRelaxIter 5;nFeatureSnapIter 10;implicitFeatureSnap false;explicitFeatureSnap true;multiRegionFeatureSnap false;}}
addLayersControls{{relativeSizes true;layers{{fly{{nSurfaceLayers 3;}}}}expansionRatio 1.25;finalLayerThickness 0.45;minThickness 0.1;nGrow 0;featureAngle 130;slipFeatureAngle 30;nRelaxIter 5;nSmoothSurfaceNormals 1;nSmoothNormals 3;nSmoothThickness 10;maxFaceThicknessRatio 0.5;maxThicknessToMedialRatio 0.3;minMedianAxisAngle 90;nBufferCellsNoExtrude 0;nLayerIter 50;}}
meshQualityControls{{maxNonOrtho 65;maxBoundarySkewness 20;maxInternalSkewness 4;maxConcave 80;minVol 1e-14;minTetQuality 1e-15;minArea -1;minTwist 0.02;minDeterminant 0.001;minFaceWeight 0.05;minVolRatio 0.01;minTriangleTwist -1;nSmoothScale 4;errorReduction 0.75;}}
mergeTolerance 1e-6;""")
    sh(["blockMesh"], c, "log.block"); sh(["surfaceFeatureExtract"], c, "log.feat"); sh(["snappyHexMesh", "-overwrite"], c, "log.snappy"); sh(["checkMesh"], c, "log.check")

def solve(root, name, al, it):
    c = root / f"{name}_a{al:g}"; shutil.rmtree(c, ignore_errors=True); (c / "constant").mkdir(parents=True)
    (c / "constant/polyMesh").symlink_to(root / f"mesh_{name}/constant/polyMesh")
    a = np.radians(al); u = f"({V*np.cos(a):.6f} 0 {V*np.sin(a):.6f})"; k = 1.5 * (0.003 * V) ** 2; om = k / (5 * d.NU)
    bc = lambda far, wall: "boundaryField{" + ("side2{type slip;}" if re.search(r"y\d+$", name) else "sym{type symmetryPlane;}") + "side{type slip;}inn{%s}ut{%s}fly{%s}}" % (*far, wall)
    fs = lambda v: (f"type fixedValue;value uniform {v};", f"type inletOutlet;inletValue uniform {v};value uniform {v};")
    w(c / "0/U", H("volVectorField", "U") + f"dimensions [0 1 -1 0 0 0 0];internalField uniform {u};" + bc(fs(u), "type noSlip;"))
    w(c / "0/p", H("volScalarField", "p") + "dimensions [0 2 -2 0 0 0 0];internalField uniform 0;" + bc(("type zeroGradient;", "type fixedValue;value uniform 0;"), "type zeroGradient;"))
    w(c / "0/k", H("volScalarField", "k") + f"dimensions [0 2 -2 0 0 0 0];internalField uniform {k};" + bc(fs(k), f"type kqRWallFunction;value uniform {k};"))
    w(c / "0/omega", H("volScalarField", "omega") + f"dimensions [0 0 -1 0 0 0 0];internalField uniform {om};" + bc(fs(om), f"type omegaWallFunction;value uniform {om};"))
    w(c / "0/nut", H("volScalarField", "nut") + f"dimensions [0 2 -1 0 0 0 0];internalField uniform {k/om};" + bc(("type calculated;value uniform 0;",) * 2, "type nutUSpaldingWallFunction;value uniform 0;"))
    w(c / "constant/transportProperties", H("dictionary", "transportProperties") + f"transportModel Newtonian;nu {d.NU};")
    w(c / "constant/turbulenceProperties", H("dictionary", "turbulenceProperties") + "simulationType RAS;RAS{RASModel kOmegaSST;turbulence on;printCoeffs off;}")
    w(c / "system/controlDict", H("dictionary", "controlDict") + f"""application simpleFoam;startFrom startTime;startTime 0;stopAt endTime;endTime {it};deltaT 1;writeControl timeStep;writeInterval 50;purgeWrite 0;writeFormat ascii;""")
    w(c / "system/fvSchemes", H("dictionary", "fvSchemes") + "ddtSchemes{default steadyState;}gradSchemes{default cellLimited Gauss linear 1;}divSchemes{default none;div(phi,U) bounded Gauss linearUpwind grad(U);div(phi,k) bounded Gauss upwind;div(phi,omega) bounded Gauss upwind;div((nuEff*dev2(T(grad(U))))) Gauss linear;div(div(phi,U)) Gauss linear;}laplacianSchemes{default Gauss linear limited 0.5;}interpolationSchemes{default linear;}snGradSchemes{default limited 0.5;}wallDist{method meshWave;}")
    w(c / "system/fvSolution", H("dictionary", "fvSolution") + 'solvers{p{solver GAMG;smoother GaussSeidel;tolerance 1e-8;relTol 0.05;}Phi{$p;}"(U|k|omega)"{solver smoothSolver;smoother symGaussSeidel;tolerance 1e-9;relTol 0.1;}}SIMPLE{consistent no;nNonOrthogonalCorrectors 0;pRefCell 0;pRefValue 0;}potentialFlow{nNonOrthogonalCorrectors 5;}relaxationFactors{fields{p 0.3;}equations{U 0.6;k 0.5;omega 0.5;}}')
    sh(["simpleFoam"], c, "log.simple")

if __name__ == "__main__":
    root = Path(sys.argv[1]).resolve(); n = sys.argv[3]
    if sys.argv[2] == "mesh": mesh(root, n, float(sys.argv[4]), float(sys.argv[5]), int(sys.argv[6]))
    else: solve(root, n, float(sys.argv[4]), int(sys.argv[5]) if len(sys.argv) > 5 else 500)
