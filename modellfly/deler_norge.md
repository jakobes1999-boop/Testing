# Deler fra norske butikker

Sjekket 24. til 27.12.2026. Pris og lager kan endre seg. «Ikke oppgitt» betyr at siden ikke viste lagerstatus. Sjekk om Elefun-prisene er med mva.

## Til begge flyene

| Del | Vekt | Pris | Lager | Butikk |
|---|---|---|---|---|
| [Motor BETAFPV LAVA 1104, 5500 KV](https://www.elefun.no/vare-76234/fpv-race-drone-motor-betafpv-lava-series-1104-5500kv-brushless) (ikke med kjøpt vifte) | 5,3 g | 189 kr | ikke oppgitt | Elefun |
| [Regulator Dualsky Summit 16Lite, 16 A, 2 A BEC](https://www.elefun.no/vare-74481/regulator-borstelos-dualsky-summit-16lite-16a-esc-2-3s-ubec) | 10,2 g uten kabler | 185 kr | ikke oppgitt | Elefun |
| [Gyro Dualsky FC151](https://www.elefun.no/vare-48687/fpv-drone-flight-controller-dualsky-fc151-6-axis-control-for-airplane) | 10 g | 599 kr | ikke oppgitt | Elefun |
| [Servo EMAX ES9251 II](https://rcmodeller.no/radiostyringer/servoer/emax-es-9251-ii-35-gram-07-kg-digital-servo): KORP 3 stk., YF-23 4 stk. | 3,9 g | 99 kr per stk. | på lager | RCModeller |
| [Mottaker RadioMaster ER4 ELRS](https://rcmester.no/produkt/nyheter/radiomaster-elrs-er4-4ch-pwm-receiver-2-4ghz-1) | 3 g | 245 kr | på lager | RC Mester, Høvik |
| [Sender RadioMaster Pocket ELRS LBT](https://www.elefun.no/vare-60929/radioutstyr-sender-radiomaster-pocket-16ch-elrs-lbt-charcoal) | - | 995 kr | ikke oppgitt | Elefun |
| [Batteri Häcker 3S 350 mAh](https://www.rc-modellflysport.no/products/hcker-topfuel-lipo-25c-eco-x-900mah8) til KORP | 31 g | 225 kr | på lager | RC Modellflysport, Spydeberg |
| [Batteri Häcker 3S 500 mAh](https://www.rc-modellflysport.no/products/hcker-topfuel-lipo-25c-eco-x-900mah3) til YF-23 | 47 g | 238 kr | på lager | RC Modellflysport |
| [Lader SkyRC B6neo](https://www.rc-modellflysport.no/products/skyrc-b6neo-2-dc-charger-15a300w) (trenger strømforsyning) | - | 530 kr | på lager | RC Modellflysport |
| [Karbonrør til vingen, 1 m (tegnet for 4/3 mm, sjekk målet)](https://www.rc-modellflysport.no/products/karbon-ror-4x3x1001) | - | 39 kr | på lager | RC Modellflysport |
| [Folie Oralight, 2 m](https://www.rc-modellflysport.no/products/oralight-2m-light-transp-yellow3) | - | 459 kr | på lager | RC Modellflysport |
| [LW-PLA colorFabb, skummer i dysen, 750 g](https://www.elefun.no/p/prod.aspx?v=51218) | ca. 114 g per fly | 395 kr | ikke sjekket | Elefun |
| PETG og TPU, små mengder | 4 til 6 g og 1 til 2 g per fly, i tillegg til viften | ikke sjekket | ikke sjekket | - |

KORP med ett batteri på 350 mAh: ca. 4 200 kr før PETG, TPU, frakt, kontakter, strømforsyning og lim. YF-23 etterpå krever 4 servoer og nytt batteri, resten kan flyttes over.

**Ikke bruk Polymaker LW-PLA.** Den er forhåndsskummet og veier 0,9 g/cm³ i følge databladet, mot ca. 0,54 for colorFabb ved 250 °C og 45 % flyt.

## Vifte

Det er to valg. Begge passer i viftekroppen.

**Egen vifte (35 mm).** Rotor og hus printes, se `stl/vifte_v2/`. Beregnet skyvekraft er 134 g. Bruk den bare hvis den måler minst 115 g på benken, for mange printede rotorer gir mindre enn beregnet.

**Kjøpt vifte.** Ingen fantes i norske butikker. Tallene er fra selgerne og ikke målt av meg.

| Vifte | Oppgitt skyvekraft | Vekt | Pris | Merknad |
|---|---|---|---|---|
| [XFly Galaxy X3, 30 mm, 12 blader](https://www.xfly-model.eu/en/xfly-galaxy/4392-edf-ducted-fan-xfly-galaxy-x3-xfly-model-30mm-12-blades-3s-motor-8500kv.html) | 200 g på 3S, 10 A | 15 g | 42,90 dollar | Anbefalt. Samme batteri som ellers. Lager er usikkert |
| [AEO Power-X, 35 mm, 8 blader](https://www.turbines-rc.com/en/edf-combos-configurator/3572-edf-ducted-fan-aeo-rc-power-x-35mm-8-blades-2s-motor-11000kv.html) | 170 g på 2S, 18,9 A | 18 g | 39,90 dollar | På lager, men krever 2S-batteri og større regulator |
| [QX-Motor QF1611, 30 mm, 6 blader](https://www.qx-motor.com/products/qx-motor-30mm-6-blades-edf-unit-with-qf1611-7000kv-14000kv-6000kv-5000kv-brushless-motor) | 220 g på 3S, 11,2 A | 21 til 22 g | 19,90 til 24,50 dollar | Utsolgt |

Hylsen som fører luften inn i en 30 mm vifte ligger i `stl/adapter/`. Den er tegnet for 33 mm ytre diameter og 20 mm lengde. Lengden er ikke oppgitt av selgeren, så mål viften og kjør `python src/adapter_vifte.py <ytre diameter> <lengde>` før du printer. Print den med 1 til 2 vegger og lite fyll.

## Rettet før bygging

- **Mottaker:** ER4 beholdes og sender alle kanalene til gyroen på én ledning, se [senderoppsett.md](senderoppsett.md). ER8 er utsolgt hos RC Mester og veier 13 g mer.
- **Sender:** Pocket i stedet for T8L. Jeg fant ingen dokumentasjon på at T8L kan blande gass inn på høyderoret, og det trengs.
- **Servoer:** lommene passer nå til 26 x 20 x 8 mm med litt klaring, i begge flyene.
- **Fart:** maks gass settes til 90 %. Det gir ca. 62 km/t. Grensen er 68 km/t for selvbygde fly under 250 g i underkategori A1.
- **Tyngdepunkt på YF-23:** flyttet fram til 347 mm. Det og mindre høyderorsutslag gjorde den stabil i simulatoren.
- **YF-23 i deler:** 18 deler i `stl/print_yf23/`, alle under 180 mm. Printetid ca. 23 timer.
- **Vekt på YF-23:** beregnet 242 g med 500 mAh. Blir delene 7 % tyngre, passerer den 250 g. Vei dem underveis, og bytt til 350 mAh om nødvendig. Da må batteriet helt fram, og tyngdepunktet havner på ca. 350 mm. Det gjør flyet litt mindre stabilt.
- **Elektronikkrommet i YF-23:** lommen gikk gjennom veggen i nesen, og kabelkanalene skar seg inn i luftkanalen. Begge deler er rettet, minste vegg er 1,2 mm i nesen.

## Må måles når delene kommer

- **Motoren:** høyde og diameter er ikke oppgitt av produsenten. Tegnet for 14,2 x 12,5 mm, en forhandler oppgir 15,2 x 16 mm. Mål før viften printes.
- **Karbonrøret:** tegnet for 4 mm ytre diameter.
- **Servoene:** 26 x 20 x 8 mm.

## Forsikring og regler

- Ansvarsforsikring er påkrevd. Den er inkludert for modellflymedlemmer i Norges Luftsportforbund, og gjelder også utenfor modellflyplasser ([NLF](https://nlf.no/grener/modellfly/forsikring/forsikring/)). Siden nevner ikke modeller under 250 g spesielt. Støttemedlemmer er ikke dekket. Prisen avhenger av klubb, se [kontingentkalkulator](https://klubber.nlf.no/kontingentkalkulator) og [klubbliste](https://nlf.no/klubber/modellfly/).
- Høyst 120 meter over bakken, og flyet må være innen synsvidde ([Luftfartstilsynet](https://www.luftfartstilsynet.no/droner/droneregler/droneregler/)).
- Oslo sentrum ligger i restriksjonsområdet R102. Turene dit og til Eiksmarka hører hjemme i simulatoren.
- Blackbird veier 722 g og er bare laget for simulatoren.
