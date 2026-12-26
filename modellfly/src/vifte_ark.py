"""Ark for telefon: 40 mm vifte med 17 eller 9 blader mot dagens. python vifte_ark.py <mappe> <ut.jpg>"""
import sys, os; from PIL import Image, ImageDraw, ImageFont
M, ut = sys.argv[1:3]; W = 1080; F = lambda s, b=False: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf" % ("-Bold" if b else ""), s); I, G, L = "#12181d", "#5b6770", "#d9dee2"
im = Image.new("RGB", (W, 2010), "white"); d = ImageDraw.Draw(im); d.text((40, 30), "40 mm vifte med 17 blader", font=F(48, True), fill=I); d.text((40, 96), "Passer i begge flyene, men bladene er for tynne", font=F(27), fill=G)
y0 = 150; im.paste(Image.open(os.path.join(M, "s_hoved.png")).convert("RGB"), (0, y0))
def merke(t, tx, ty, px, py):
    w = d.textlength(t, F(25, True)); d.line((tx + w / 2 + 14, ty + 22, px, py), fill=I, width=3); d.ellipse((px - 7, py - 7, px + 7, py + 7), fill="#d9541e", outline="white", width=2); d.rounded_rectangle((tx, ty, tx + w + 28, ty + 44), 8, fill="white"); d.text((tx + 14, ty + 7), t, font=F(25, True), fill=I)
for q in (("Glatt kanal", 30, y0 + 40, 130, y0 + 300), ("17 blader", 330, y0 + 26, 500, y0 + 255), ("Motor", 300, y0 + 680, 600, y0 + 395), ("11 ledeskovler", 690, y0 + 26, 655, y0 + 260), ("Dyse", 930, y0 + 660, 860, y0 + 250)): merke(*q)
y = y0 + 760; im.paste(Image.open(os.path.join(M, "s_tre.png")).convert("RGB"), (0, y)); y += 418; cx = (195, 537, 886)
for x, a, b in zip(cx, ("I dag", "17 blader", "9 blader"), ("35 mm, 7 blader", "40 mm, som tegnet", "40 mm, tykk rot")): d.text((x, y), a, font=F(33, True), fill=I, anchor="ma"); d.text((x, y + 44), b, font=F(24), fill=G, anchor="ma")
y += 92
for n, v, s in (("Skyv", ("134 g", "149 g", "147 g"), ()), ("Rolig flyging", ("9,8 min", "10,3 min", "10,1 min"), ()), ("Lyd på full gass", ("6,4 kHz", "15,5 kHz", "8,2 kHz"), ()), ("Så mye tåler én bladtupp", ("530 g", "70 g", "840 g"), (1,)), ("Vibrerer farlig i rolig flyging", ("Nei", "Ja", "Nei"), (1,))):
    d.line((40, y, W - 40, y), fill=L, width=2); d.text((W / 2, y + 10), n, font=F(23), fill=G, anchor="ma")
    for i, (x, t) in enumerate(zip(cx, v)): d.text((x, y + 42), t, font=F(31, True), fill="#b3261e" if i in s else I, anchor="ma")
    y += 96
d.line((40, y, W - 40, y), fill=L, width=2); d.multiline_text((40, y + 14), "Beregnet, ikke målt. Samme motor og 3-cellers batteri i alle tre.", font=F(23), fill=G); im.crop((0, 0, W, y + 62)).save(ut, quality=90)
