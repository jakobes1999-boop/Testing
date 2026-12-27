"""Ark for telefon: slik dreier halene på YF-23. python yf23_hale_ark.py <mappe> <ut.jpg>"""
import sys, os; from PIL import Image, ImageDraw, ImageFont
M, ut = sys.argv[1:3]; W = 1080; F = lambda s, b=False: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf" % ("-Bold" if b else ""), s); I, G, O = "#12181d", "#5b6770", "#d9541e"
im = Image.new("RGB", (W, 4000), "white"); d = ImageDraw.Draw(im); B = lambda n: Image.open(os.path.join(M, n + ".png")).convert("RGB")
def merke(s, tx, ty, px, py):
    w = d.textlength(s, F(25, True)); d.line((tx + w / 2 + 14, ty + 22, px, py), fill=I, width=3); d.ellipse((px - 7, py - 7, px + 7, py + 7), fill=O, outline="white", width=2); d.rounded_rectangle((tx, ty, tx + w + 28, ty + 44), 8, fill="white"); d.text((tx + 14, ty + 7), s, font=F(25, True), fill=I)
d.text((40, 30), "Slik dreier halene", font=F(48, True), fill=I); d.text((40, 96), "Sett ovenfra, med toppen av kroppen skåret av", font=F(27), fill=G); y = 150; im.paste(B("h_mek"), (0, y))
for q in (("Hale", 40, y + 560, 120, y + 480), ("Aksling, 3 mm karbon", 180, y + 575, 205, y + 415), ("Lager og arm", 60, y + 220, 212, y + 340), ("Stang", 560, y + 390, 640, y + 297), ("Servo", 900, y + 400, 970, y + 300), ("Luftkanal", 640, y + 40, 850, y + 185)): merke(*q)
y += 640; d.text((40, y + 22), "Får de plass?", font=F(33, True), fill=I); y += 78; b = B("h_utslag").resize((540, 460)); im.paste(b, (0, y)); x = 575
d.multiline_text((x, y + 4), "Ja, med to endringer:\n\n1. Det fremste hjørnet av\nroten er skåret bort. Ellers\ntar den borti vingen.\n\n2. Servoen står i vingeroten,\nved siden av luftkanalen.", font=F(27), fill=I, spacing=9); d.multiline_text((x, y + 352), "Rød: bakkant 20 grader opp\nBlå: bakkant 20 grader ned", font=F(27, True), fill=I, spacing=9)
y += 460; d.text((40, y + 22), "Hva utslagene gjør", font=F(33, True), fill=I); y += 84
for n, t, s in (("h_opp", "Begge bakkanter opp", "Halen presses ned,\nog nesen går opp."), ("h_ned", "Begge bakkanter ned", "Halen løftes,\nog nesen går ned."), ("h_gir", "Hver sin vei", "Halen skyves sideveis,\nog nesen svinger.")):
    im.paste(B(n), (0, y)); d.text((x, y + 90), t, font=F(33, True), fill=I); d.multiline_text((x, y + 146), s, font=F(28), fill=G, spacing=9); y += 356
im.crop((0, 0, W, y + 4)).save(ut, quality=90); print(y)
