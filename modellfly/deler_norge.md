# KORP mini: deler fra norske butikker

Sjekket 24.12.2026. Pris og lager kan endre seg. «Ikke oppgitt» betyr at siden ikke viste lagerstatus.

| Del | Vekt | Pris | Lager | Butikk |
|---|---|---|---|---|
| [Motor BETAFPV LAVA 1104, 5500 KV](https://www.elefun.no/vare-76234/fpv-race-drone-motor-betafpv-lava-series-1104-5500kv-brushless) | 5,3 g | 189 kr | ikke oppgitt | Elefun |
| [Regulator Dualsky Summit 16Lite, 16 A, 2 A BEC](https://www.elefun.no/vare-74481/regulator-borstelos-dualsky-summit-16lite-16a-esc-2-3s-ubec) | 10,2 g uten kabler | 185 kr | ikke oppgitt | Elefun |
| [Gyro Dualsky FC151](https://www.elefun.no/vare-48687/fpv-drone-flight-controller-dualsky-fc151-6-axis-control-for-airplane) | 10 g | 599 kr | ikke oppgitt | Elefun |
| [3 stk. servo EMAX ES9251 II](https://rcmodeller.no/radiostyringer/servoer/emax-es-9251-ii-35-gram-07-kg-digital-servo) | 3 x 3,5 g | 3 x 99 kr | på lager | RCModeller |
| [Mottaker RadioMaster ER4 ELRS](https://rcmester.no/produkt/nyheter/radiomaster-elrs-er4-4ch-pwm-receiver-2-4ghz-1) | 3 g | 245 kr | på lager | RC Mester, Høvik |
| [Sender RadioMaster T8L ELRS](https://rcmester.no/produkt/radioutstyr/sendere-1/alle-sendere/radiomaster-t8l-10ch-elrs-m2-lbt-blue-2) | - | 495 kr | ikke oppgitt | RC Mester, Høvik |
| [Batteri Häcker 3S 350 mAh](https://www.rc-modellflysport.no/products/hcker-topfuel-lipo-25c-eco-x-900mah8) | 31 g | 225 kr | på lager | RC Modellflysport, Spydeberg |
| Alternativ, 16 g tyngre og lengre flytid: [Häcker 3S 500 mAh](https://www.rc-modellflysport.no/products/hcker-topfuel-lipo-25c-eco-x-900mah3) | 47 g | 238 kr | på lager | RC Modellflysport |
| [Lader SkyRC B6neo](https://www.rc-modellflysport.no/products/skyrc-b6neo-2-dc-charger-15a300w) (trenger strømforsyning) | - | 530 kr | på lager | RC Modellflysport |
| [Karbonrør til vingen, 1 m (tegnet for 4/3 mm, sjekk målet)](https://www.rc-modellflysport.no/products/karbon-ror-4x3x1001) | - | 39 kr | på lager | RC Modellflysport |
| [Folie Oralight, 2 m](https://www.rc-modellflysport.no/products/oralight-2m-light-transp-yellow3) | - | 459 kr | på lager | RC Modellflysport |
| [LW-PLA colorFabb, skummer i dysen, 750 g](https://www.elefun.no/p/prod.aspx?v=51218) | 113 g brukes | 395 kr | ikke sjekket | Elefun |
| PETG og TPU, små mengder (spant, vifte, slitekant på kilen) | 5,7 g og 1,1 g + viften | ikke sjekket | ikke sjekket | - |

Sum med ett batteri på 350 mAh: ca. 3 700 kr før PETG, TPU, frakt, kontakter, strømforsyning og lim.

Flyet veier 220 g ferdig med 350 mAh og starttralle, 233 g med fast understell. 500 mAh gir 236 g, men batteriet må da stå for langt bak uten vippbar dyse.

Viften (rotor og hus) printes selv. 35 mm, se `stl/vifte/` og `src/vifte_mini.py`. Beregnet: ca. 135 g skyvekraft ved 57 W på 3S. Mål motoren før print: 14,2 x 12,5 mm er antatt. Må måles på benk.

**Ikke bruk Polymaker LW-PLA.** Den er forhåndsskummet og veier 0,9 g/cm³ i følge databladet, mot ca. 0,54 for colorFabb ved 250 °C og 45 % flyt. Printede deler: `stl/print/`, vekter i `styrke/vekt.json`.

## Rettelser etter realismesjekken

- **Mottaker:** ER4 har bare 4 utganger (gass, balanseror, høyderor og enten sideror eller gyrobryter). Med flaps og bryter til gyroen trengs flere, for eksempel [ER8 hos RC Mester](https://rcmester.no/search?q=radiomaster), 595 kr. Lagerstatus er ikke sjekket.
- **Gyro:** FC151 har egne innstillinger for V-hale og flaperoner ([bruksanvisning](https://shop.jaspermodellbau.de/WebRoot/Store20/Shops/62039107/MediaGallery/anleitung/9721091_FC151_Manual-en.pdf)). Uten bryter står den alltid i modusen som retter opp flyet. Mål: 36,1 x 27,5 x 12 mm.
- **Servoer:** KORP trenger 3, YF-23 trenger 4. RCModeller oppgir 26 x 20 x 8 mm og 3,9 g. Lommene i KORP er 20,5 mm lange nå og må tilpasses servoen du kjøper.
- **Motor:** høyde og diameter er ikke oppgitt av produsenten. Tegnet for 14,2 mm, en forhandler oppgir 15,2 x 16 mm. Mål før viften printes.
- **Priser:** sjekk om Elefun-prisene er med mva.
