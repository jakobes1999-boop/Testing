"""Pakker printdelene til hvert fly: python lag_zip.py -> stl/KORP_mini_printdeler.zip og stl/YF23_printdeler.zip"""
import json, zipfile, shutil; from pathlib import Path
R = Path(__file__).resolve().parent.parent; MAT = {"LW-PLA": "LW-PLA (colorFabb, skummes i dysen)", "PETG": "PETG", "TPU": "TPU"}
FLY = {"KORP mini": ("KORP_mini_printdeler.zip", "stl/print", "styrke/vekt.json", 359, "350 mAh med midten ca. 246 mm fra nesespissen"), "YF-23": ("YF23_printdeler.zip", "stl/print_yf23", "styrke/vekt_yf23.json", 347, "500 mAh med midten ca. 209 mm fra nesespissen. Med 350 mAh må batteriet helt fram (160 mm), og da havner tyngdepunktet på ca. 350 mm")}
def ini(n, m): return m if m != "LW-PLA" else "LW-PLA_nese" if n.startswith("1_") else "LW-PLA_vinge_hale" if n.startswith(("vinge", "flaperon", "hale", "finne", "luke")) else "LW-PLA_kropp"
for navn, (ut, mappe, vekt, cg, bat) in FLY.items():
    V = json.loads((R / vekt).read_text()); stl = sorted((R / mappe).glob("*.stl")); assert {f.stem for f in stl} == set(V), (navn, {f.stem for f in stl} ^ set(V))
    L = [f"{navn}: deler til print", "", "Alle deler ligger riktig vei i filene og får plass på en flate på 180 x 180 mm, høyde 180 mm.", "Bruk innstillingene som står ved hver del. De er laget for PrusaSlicer med 0,4 mm dyse.", "Print luken og en balanseror først, og sjekk vekten mot lista før du printer resten.", "", f"{'Del':16s} {'Gram':>6s} {'Tid':>8s}  Innstillinger"]
    for n, (m, g, t) in V.items(): L.append(f"{n:16s} {g:6.1f} {t // 60:3d} t {t % 60:02d}  innstillinger_{ini(n, m)}.ini")
    L += ["", "Sum: %.0f gram, %.0f timer. %s" % (sum(q[1] for q in V.values()), sum(q[2] for q in V.values()) / 60, ", ".join("%s %.1f g" % (m, sum(q[1] for q in V.values() if q[0] == m)) for m in MAT)), "", "MONTERING", f"Tyngdepunktet skal ligge {cg} mm fra nesespissen. Batteri: {bat}.", "Servolommene passer til 26 x 20 x 8 mm (EMAX ES9251 II). Mål servoene før du printer.", "Karbonrøret er tegnet for 4 mm ytre diameter.", "Prøv gyro, mottaker og rorretning på bordet før noe limes. Se senderoppsett.md.", "", "VIFTE", "Mappen vifte: egen vifte, 35 mm. Mappen adapter: hylse for kjøpt 30 mm vifte, tegnet for 33 mm ytre diameter og 20 mm lengde.", "Mål viften først. Blir målene andre, må hylsen lages på nytt."]
    with zipfile.ZipFile(R / "stl" / ut, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        z.writestr("LES_MEG.txt", "\r\n".join(L)); z.write(R / "senderoppsett.md", "senderoppsett.md")
        for f in stl + sorted((R / mappe).glob("*.ini")): z.write(f, f"print/{f.name}")
        for d, k in (("stl/vifte_v2", "vifte"), ("stl/adapter", "adapter")):
            for f in sorted((R / d).iterdir()): z.write(f, f"{k}/{f.name}")
        ini_n = {i for f in z.namelist() for i in [f] if f.endswith(".ini")}; mangler = {f"print/innstillinger_{ini(n, q[0])}.ini" for n, q in V.items()} - ini_n; assert not mangler, mangler
    print(ut, len(stl), "deler", round((R / "stl" / ut).stat().st_size / 1e6, 1), "MB")
