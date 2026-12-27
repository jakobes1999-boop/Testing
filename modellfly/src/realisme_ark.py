"""Ark for telefon: realismesjekk av begge fly. python realisme_ark.py <simulatorbilde> <ut.jpg>"""
import sys; from PIL import Image, ImageDraw, ImageFont
W = 1080; F = lambda s, b=False: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf" % ("-Bold" if b else ""), s); I, G, L = "#12181d", "#56626b", "#d9dee2"
im = Image.new("RGB", (W, 5000), "white"); d = ImageDraw.Draw(im)
def tekst(x, y, t, f, fyll=I, br=W - 80, luft=9):
    o = []
    for av in t.split("\n"):
        l = ""
        for w in av.split():
            if d.textlength((l + " " + w).strip(), f) > br: o.append(l); l = w
            else: l = (l + " " + w).strip()
        o.append(l)
    for l in o: d.text((x, y), l, font=f, fill=fyll); y += f.size + luft
    return y
d.text((40, 34), "Realismesjekk", font=F(50, True), fill=I); y = tekst(40, 108, "Begge flyene kan fly hvis viften gir nok skyv, og det er ikke sikkert. Print og test bare viften først.", F(29), I) + 26
b = Image.open(sys.argv[1]).convert("RGB"); h = int(W * b.height / b.width); im.paste(b.resize((W, h)), (0, y)); y += h + 34
d.text((40, y), "Tallene", font=F(35, True), fill=I); y = tekst(40, y + 50, "Beregnet, og et forsiktig anslag med 115 g skyv og 7 % høyere vekt", F(25), G) + 14
X = (40, 420, 585, 750, 915); X2 = (420, 750)
for x, t in zip(X2, ("KORP mini", "YF-23")): d.text((x, y), t, font=F(27, True), fill=I)
y += 40
for x, t in zip(X[1:], ("Beregnet", "Forsiktig") * 2): d.text((x, y), t, font=F(24), fill=G)
y += 38
for r in (("Vekt", "220 g", "235 g", "218 g", "233 g"), ("Skyv", "134 g", "115 g", "134 g", "115 g"), ("Toppfart", "68 km/t", "57 km/t", "69 km/t", "59 km/t"), ("Stigning", "3,3 m/s", "2,0 m/s", "3,1 m/s", "2,0 m/s"), ("Flytid i 43 km/t", "6,9 min", "4,7 min", "7,2 min", "4,9 min")):
    d.line((40, y, W - 40, y), fill=L, width=2)
    for x, t, f in zip(X, r, (1, 0, 0, 0, 0)): d.text((x, y + 13), t, font=F(27, bool(f)), fill=I)
    y += 58
y += 30
def merke(kind, x, y):
    c = {"ok": "#1b7f4b", "maal": "#b26a00", "endre": "#b3261e"}[kind]; d.ellipse((x, y, x + 40, y + 40), fill=c)
    if kind == "ok": d.line((x + 10, y + 21, x + 17, y + 28, x + 30, y + 13), fill="white", width=5)
    elif kind == "maal": d.text((x + 20, y + 20), "?", font=F(28, True), fill="white", anchor="mm")
    else: d.text((x + 20, y + 20), "!", font=F(28, True), fill="white", anchor="mm")
for kind, tit, P in (
    ("ok", "Holder", (("Plass", "Batteri, gyro, regulator, mottaker og servoer går inn i begge fly med målene fra butikkene."), ("Strøm", "Full gass trekker ca. 5 A. Batteriet tåler 8,75 A og motoren 7,7 A."), ("Balanse", "Begge er stabile i vindtunnelen når tyngdepunktet er riktig."), ("Voldsløkka", "Ligger utenfor alle dronesoner på kartet. Sjekk kartet samme dag."))),
    ("maal", "Usikkert, må måles", (("Skyv", "Trolig 85–130 g. I et forsøk ga printede vifter på 50 og 64 mm under halvparten av toppskyvet til kjøpte."), ("Motorvarme", "Hold full gass i høyst 10–15 sekunder til du har målt."), ("Vekt", "KORP er regnet i printprogrammet. YF-23 er bare anslått."), ("Sakte flyging", "Steiling er det mest usikre i vindtunnelen, særlig for YF-23."), ("Krasj", "Nesen tar en landing i 6 m/s. I toppfart må du regne med vrak."))),
    ("endre", "Må endres før bygging", (("Toppfart", "Regelen for selvbygde fly under 250 g er under 68 km/t. Sett en grense på gassen."), ("Mottaker", "Den på listen har 4 utganger. Med flaps og bryter til gyroen trengs flere."), ("Servoer", "YF-23 trenger 4, listen har 3. Lommene i KORP må gjøres 6 mm lengre."), ("Motormål", "Jeg har antatt 14,2 mm. En butikk oppgir 15,2. Mål den før viften printes."), ("YF-23", "Må deles opp i printbare deler."), ("Forsikring", "Du må ha ansvarsforsikring.")))):
    merke(kind, 40, y); d.text((96, y - 1), tit, font=F(35, True), fill=I); y += 62
    for a, t in P: d.line((40, y, W - 40, y), fill=L, width=2); d.text((40, y + 14), a, font=F(27, True), fill=I); y = tekst(290, y + 14, t, F(27), I, W - 330) + 13
    y += 34
d.text((40, y), "Rekkefølgen jeg anbefaler", font=F(35, True), fill=I); y += 62
for n, t in enumerate(("Øv i simulatoren på Forsiktig.", "Print viften og mål skyvet på kjøkkenvekt.", "115 g eller mer: bygg KORP. 100–115 g: gjør viften bedre først om du kan. Under 100 g: bytt til kjøpt vifte.", "Prøv glideflyging uten motor.", "Bygg YF-23 når KORP har fløyet."), 1):
    d.text((40, y), f"{n}.", font=F(29, True), fill=I); y = tekst(88, y, t, F(29), I, W - 130) + 12
y += 18; y = tekst(40, y, "Alt er beregnet. Ingenting er printet, målt eller fløyet ennå.", F(24), G) + 30
im.crop((0, 0, W, y)).save(sys.argv[2], quality=90); print(y)
