"""Setter motorideene sammen til ett bilde for telefon. python motor_ark.py <mappe> <ut.jpg>"""
import sys, os; from PIL import Image, ImageDraw, ImageFont
M, ut = sys.argv[1:3]; W = 1080; F = lambda s, b=False: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf" % ("-Bold" if b else ""), s); I, G = "#12181d", "#5b6770"
R = [("kanal", "1. Glatt kanal", "Rund munning, jevn innside og 0,2 mm\nfra blad til vegg. Mindre energi går\ntapt i virvler.", "134 til 145 g skyv, 0 g vekt", "Gjør nå", "#1f7a45"),
     ("alu", "2. Skovler som kjøler", "Ledeskovlene lages i aluminium og\nskrus rett på motoren. Luftstrømmen\ntar varmen.", "Ca. 145 til 60 grader på full gass", "Gjør nå", "#1f7a45"),
     ("batteri", "3. Fire celler i batteriet", "Motoren er laget for 4S. I dag bruker\nvi halve effekten. Bygger på 1 og 2.", "230 g skyv, som vekten av flyet", "Neste steg", "#b4560f"),
     ("stor", "4. Større vifte, 40 mm", "Flytter mer luft saktere, og det koster\nmindre strøm. Kroppen blir 5 mm høyere.", "Med punkt 1: 151 g, 1,8 min lengre", "Neste steg", "#b4560f"),
     ("to", "5. To vifter", "Som ekte YF-23. Mer kraft, men 20 g\ntyngre og nesten dobbel strøm.", "252 g skyv, 1,5 min kortere tur", "Til YF-23", "#2b5d9b"),
     ("jet", "6. Jetklaff", "Strålen blåses ut av en spalte langs\nbakkanten og bøyes ned. Vingen løfter\nmer.", "Laveste fart 21 til 16 km/t", "Eksperiment", "#2b5d9b"),
     ("blader", "7. 17 blader", "Hvinet blir så lyst at voksne knapt\nhører det. Skyvet er det samme.", "6,4 til 15,5 kHz på full gass", "Eksperiment", "#2b5d9b"),
     ("ejektor", "8. Kappe som suger med luft", "Bernoulli-ideen din. Hjelper litt i ro,\nmen kappen bremser i fart.", "2 g mer skyv, 1,3 min kortere tur", "Dropp", "#a32a2a")]
h = 316; T = 168; im = Image.new("RGB", (W, T + h * len(R) + 96), "#ffffff"); d = ImageDraw.Draw(im); d.text((40, 34), "Åtte ideer til motoren", font=F(50, True), fill=I); d.text((40, 104), "I dag: 134 g skyv, 58 W, 9,8 min rolig flyging", font=F(27), fill=G)
for i, (n, t, tx, tall, dom, c) in enumerate(R):
    y = T + i * h; p = Image.open(os.path.join(M, n + ".png")).convert("RGB"); b = 430; p = p.resize((b, round(b * p.height / p.width)), Image.LANCZOS); p = p.crop((0, 0, b, min(p.height, h - 16))); im.paste(p, (0, y)); x = b + 28
    d.text((x, y), t, font=F(31, True), fill=I); d.multiline_text((x, y + 48), tx, font=F(25), fill=G, spacing=8); k = tx.count("\n") + 1; d.text((x, y + 60 + 36 * k), tall, font=F(27, True) if d.textlength(tall, F(27, True)) < W - x - 16 else F(25, True), fill=I); yy = y + 106 + 36 * k; w = d.textlength(dom, F(24, True)); d.rounded_rectangle((x, yy, x + w + 32, yy + 42), 8, fill=c); d.text((x + 16, yy + 6), dom, font=F(24, True), fill="white")
d.multiline_text((40, T + h * len(R) + 8), "Beregnet, ikke målt. Sammenlign ideene med hverandre. Det faktiske skyvet må\nmåles på benk, og kan bli lavere.", font=F(23), fill=G, spacing=6); im.save(ut, quality=90)
