"""Ark for telefon: vifte 2 klar for print. python vifte_v2_ark.py <mappe> <ut.jpg>"""
import sys, os; from PIL import Image, ImageDraw, ImageFont
M, ut = sys.argv[1:3]; W = 1080; F = lambda s, b=False: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf" % ("-Bold" if b else ""), s); I, G, L = "#12181d", "#5b6770", "#d9dee2"
im = Image.new("RGB", (W, 3000), "white"); d = ImageDraw.Draw(im); B = lambda n: Image.open(os.path.join(M, n + ".png")).convert("RGB")
def merke(t, tx, ty, px, py):
    w = d.textlength(t, F(25, True)); d.line((tx + w / 2 + 14, ty + 22, px, py), fill=I, width=3); d.ellipse((px - 7, py - 7, px + 7, py + 7), fill="#d9541e", outline="white", width=2); d.rounded_rectangle((tx, ty, tx + w + 28, ty + 44), 8, fill="white"); d.text((tx + 14, ty + 7), t, font=F(25, True), fill=I)
d.text((40, 30), "Ny vifte, klar for print", font=F(48, True), fill=I); d.text((40, 96), "35 mm, bare plast, 14 g med motor", font=F(27), fill=G); y = 150; im.paste(B("v_spreng"), (0, y))
for q in (("Nesekon", 40, y + 180 - 150, 125, y + 270), ("Rotor", 235, y + 20, 305, y + 195), ("Motor", 385, y + 85, 510, y + 215), ("Hus", 620, y + 370, 690, y + 260), ("Halekon", 880, y + 30, 890, y + 135)): merke(*q)
y += 440; d.text((40, y + 24), "Glatt kanal i flykroppen", font=F(33, True), fill=I); d.text((40, y + 70), "Sett ovenfra, med toppen skåret av", font=F(25), fill=G); y += 116; im.paste(B("v_kropp"), (0, y))
for q in (("Inntak", 40, y + 330, 270, y + 440), ("Vifte", 330, y + 150, 560, y + 290), ("Ingen kant her", 690, y + 440, 590, y + 350), ("Til dysen", 560, y + 30, 740, y + 140), ("Batteri", 60, y + 640, 330, y + 545)): merke(*q)
y += 700; d.text((40, y + 24), "Delene", font=F(33, True), fill=I); y += 80; X = (40, 330, 520, 720)
for x, t in zip(X, ("", "Vekt", "Tid", "Støtte")): d.text((x, y), t, font=F(24), fill=G)
y += 38
for r in (("Rotor", "1,7 g", "39 min", "Under bladene"), ("Nesekon", "0,5 g", "13 min", "Nei"), ("Hus", "5,8 g", "58 min", "Nei"), ("Halekon", "0,8 g", "11 min", "Nei"), ("Munning, til test", "7 g", "30 min", "Nei"), ("Stativ, til test", "10 g", "1 t 2 min", "Nei")):
    d.line((40, y, W - 40, y), fill=L, width=2)
    for x, t, b in zip(X, r, (1, 0, 0, 0)): d.text((x, y + 11), t, font=F(27, bool(b)), fill=I)
    y += 54
y += 26; b = B("v_benk"); h0 = y; im.paste(b.crop((60, 60, 640, 620)), (0, h0)); x = 610; d.text((x, h0 + 6), "Test på kjøkkenvekt", font=F(33, True), fill=I)
d.multiline_text((x, h0 + 66), "1. Fest stativet med tape.\n2. Nullstill vekten.\n3. Gi gass i 10 sekunder.\n4. Les av skyvet i gram.\n\nBlåser den oppover, trykker\nden vekten ned like hardt.", font=F(27), fill=I, spacing=12)
d.multiline_text((x, h0 + 382), "Mål: 145 g\nI dag: 134 g", font=F(33, True), fill=I, spacing=10); d.text((x, h0 + 480), "Beregnet, ikke målt", font=F(24), fill=G); im.crop((0, 0, W, h0 + 560)).save(ut, quality=90)
