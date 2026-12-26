# Styrke, vekt og passform

- `skallfem.py`: tynt skall i CalculiX (S8). Kontroll: tynt rør, knekklast 672 N mot 674 N i fasit. Knekkformer som bare gjelder noen få noder i T-skjøter filtreres bort (`former`), de er numerisk støy og endrer seg ikke med veggtykkelsen.
- `vinge.py`: vinge og midtkropp med trykk fra CFD ved 20 grader, skalert til 17 m/s (ca. 8 g).
- `krasj.py`: neselast gjennom kroppen, haleslag og overslag over energien nesen tar (usikkert +-50 %).
- `ringspant.py`: ringen som fører vingemomentet rundt luftkanalen.
- `slice.py`: vekt og tid fra PrusaSlicer. `balanse.py`: tyngdepunkt og batteriplass. `passform.py`: overlapp mellom deler og innmat.

Ikke regnet: utmatting, varme, limskjøter, fasthet mellom lagene, dynamisk krasj. Lineær knekking overvurderer virkelige tynne skall.
- `innlop_plass.py`: totaltrykk ved ulike innløpsplasseringer (CFD med lukket innløp). `krasj.py a PQ`: neselast med innløp under og over.
- `krasj.py v <under|mig|rygg|kinn>`: nesekrasj og buklanding for hver innløpstype. Formene lages i `src/innlop_varianter.py`.
- `src/innlop_varianter.py` har også `f35`, `oval` (like under nesekanten, uten sugeluker) og `side` (over kanten), pluss `kile()`. `src/tegn_trykk.py` tegner trykk og luftkvalitet, `src/render_foto.py` lager foto i Blender (`bpy`).
- `f22`: inntak utenpå kroppen med spalte. `krasj.py x <under|f35|f22> <n|b|v> <kappetykkelse> <kant>`: nesekrasj, buklanding og sving med nøyaktige kanalformer. Uten vegg i nesekanten (y = 40 mm, `kant=.5`) faller nesekrasj til 1,2 x; med veggen 2,7 x.
