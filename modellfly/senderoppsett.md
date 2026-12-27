# Oppsett av sender, mottaker og gyro

Verdiene er regnet i simulatoren (`sim/miks.js`, `sim/test_manover.js`). De er et utgangspunkt og må prøves på benken og i lufta.

## Kobling

1. Mottakeren er RadioMaster ER4 (3 g). Den har fire utganger, men flyet trenger flere kanaler. Derfor sendes alle kanalene til gyroen på én ledning (S.BUS).
2. I ELRS-oppsettet (wifi-siden til mottakeren) settes to av utgangene til seriell, og protokollen settes til SBUS. Krever ELRS 3.3 eller nyere. [ELRS om utganger](https://www.expresslrs.org/hardware/pwm-receivers/), [ELRS om seriell](https://www.expresslrs.org/software/serial-protocols/)
3. S.BUS-ledningen går til S.BUS-inngangen på gyroen FC151.
4. Fartsregulatoren kobles til en vanlig utgang på mottakeren, på gasskanalen. Regulatoren gir strøm (5 V) til mottaker, gyro og servoer.
5. Servoene kobles til gyroen.

**Prøv dette på bordet før noe limes.** Jeg har ikke funnet en kilde som viser akkurat ER4 sammen med FC151. Virker ikke SBUS, prøv «Inverted SBUS» i mottakeren.

Kanaler inn til FC151: 1 balanseror høyre, 2 høyderor, 3 gass, 4 sideror, 5 modusbryter, 6 balanseror venstre.

## Utslag

Grader hver vei ved full spak. Mål med vinkelmåler på roret.

| | Balanseror | Høyderor | Sideror | Tyngdepunkt fra nesespissen | Hale i nøytral |
|---|---|---|---|---|---|
| KORP mini | 8 | 11 | fast finne | 359 mm | 5,6 grader |
| YF-23 | 7,5 | 6,5 | 9 | 347 mm | 3,3 grader |

«Hale i nøytral» er vinkelen med bakkanten opp, målt mot flyets lengdeakse, ved 0 på miksen under.

YF-23 har små utslag på høyderoret med vilje. Med 8 grader eller mer kan den steile på full spak.

## Miks fra gass til høyderor

Uten denne drar flyet nesen opp når farten øker. Legg den i senderen som en kurve med seks punkter, gass som kilde og høyderor som mål. Pluss betyr nesen opp.

| Gass | 0 % | 20 % | 40 % | 60 % | 80 % | 100 % |
|---|---|---|---|---|---|---|
| KORP mini, egen vifte | +1,5 | +1,2 | +0,8 | +0,3 | −0,7 | −1,2 |
| KORP mini, kjøpt vifte | +1,8 | +1,5 | +1,0 | +0,5 | −0,5 | −1,1 |
| YF-23, egen vifte | +0,9 | +0,9 | +0,6 | +0,3 | −0,2 | −1,1 |
| YF-23, kjøpt vifte | +0,9 | +0,8 | +0,6 | +0,3 | −0,1 | −1,0 |

Verdiene ved lav gass er stilt inn for en rask glideflukt, 34 km/t for KORP og 42 km/t for YF-23. Med mer høyderor ved lav gass kan YF-23 synke ned i en steiling som den ikke kommer ut av selv.

**Steiler flyet: slipp spaken eller skyv nesen ned, og gi gass.** Å dra nesen opp gjør det verre.

Sett «slow» til rundt 1,2 sekunder opp og ned på miksen, slik at halen følger farten og ikke gasspaken.

Miksen går gjennom gyroen. I modusen som bare demper, flytter den halen direkte. I modusen som retter opp flyet, kan gyroen tolke den som et ønske om en annen nesevinkel. Prøv med motoren frakoblet: skyv gassen sakte opp og se at halen flytter seg som i tabellen. Gjør den ikke det i modusen som retter opp, slå av miksen i den modusen, siden gyroen da holder nesen selv.

## Gass

Sett maks gass til 90 % på begge flyene. Beregnet toppfart blir da 61 til 63 km/t. Med kjøpt vifte går strømmen ned fra 8,8 til 7,1 A, og batteriet på 350 mAh tåler 8,75 A. Grensen for et selvbygd fly under 250 g i underkategori A1 er 19 m/s, 68 km/t, og beregnet toppfart på full gass er 68 til 69 km/t.
Mål farten ved å fly en kjent strekning begge veier med stoppeklokke før du øker gassen.

## Modusbryter

1. Retter opp flyet: til de første turene.
2. Demper bare: når du er trygg på flyet.
3. Av: bare for å feilsøke på bakken.

Simulatoren har de samme tre valgene. Uten gyro klarte ikke autopiloten i simulatoren å holde noen av flyene i lufta, så ikke fly uten.

## Før hver tur

Spakene ut til siden, rorene skal gå riktig vei. Vipp flyet for hånd: nesen ned skal gi halen bakkant opp, og høyre vinge ned skal gi høyre balanseror ned. Gjør gyroen det motsatte, må den snus i oppsettet, ellers styrter flyet.
