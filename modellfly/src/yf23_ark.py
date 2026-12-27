"""YF-23 for telefon: fire bilder, omriss og tall. python yf23_ark.py <mappe med gress/luft/bak.png> <flyfoto.png> <ut.jpg>"""
import sys, os, json; from PIL import Image, ImageDraw, ImageFont
M, foto, ut = sys.argv[1:4]; W = 1080; F = lambda s, b=False: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf" % ("-Bold" if b else ""), s); I, G, L, O, Y = "#12181d", "#5b6770", "#d9dee2", "#d9541e", "#46505f"
im = Image.new("RGB", (W, 5000), "white"); d = ImageDraw.Draw(im); R = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); A = json.load(open(R + "/sim/data/aero.json")); V = json.load(open(R + "/resultater/masse.json")); km = lambda v, n=0: f"{v:.{n}f}".replace(".", ",")
def merke(s, tx, ty, px, py):
    w = d.textlength(s, F(25, True)); d.line((tx + w / 2 + 14, ty + 22, px, py), fill=I, width=3); d.ellipse((px - 7, py - 7, px + 7, py + 7), fill=O, outline="white", width=2); d.rounded_rectangle((tx, ty, tx + w + 28, ty + 44), 8, fill="white"); d.text((tx + 14, ty + 7), s, font=F(25, True), fill=I)
def bilde(y, p, h, tit, under, merker=(), topp=.5):
    d.text((40, y + 22), tit, font=F(33, True), fill=I); d.text((40, y + 66), under, font=F(25), fill=G); y += 112; b = Image.open(p).convert("RGB"); b = b.resize((W, round(b.height * W / b.width)), Image.LANCZOS); h = min(h, b.height); o = round((b.height - h) * topp); im.paste(b.crop((0, o, W, o + h)), (0, y))
    for q in merker: merke(q[0], q[1], y + q[2], q[3], y + q[4])
    return y + h
d.text((40, 30), "YF-23 med én motor", font=F(48, True), fill=I); d.text((40, 96), "Samme spenn, vifte og batteri som KORP mini", font=F(27), fill=G); b = Image.open(M + "/gress.png").convert("RGB"); im.paste(b, (0, 150)); y = 150 + b.height
y = bilde(y, foto, 560, "Over Voldsløkka", "Fra simulatoren. Gult er flatene som styrer flyet"); y = bilde(y, M + "/luft.png", 600, "Nedenfra", "To inntak under vingen, som på originalen", (("Inntak", 300, 70, 533, 251), ("Landingskile", 150, 480, 560, 321), ("Flaperon", 860, 40, 775, 160), ("Hale", 900, 200, 815, 200))); y = bilde(y, M + "/bak.png", 600, "Bakfra", "Flat dyse med åpen renne bak", (("Flaperon", 60, 480, 461, 398), ("V-hale", 640, 90, 900, 300), ("Dyse", 560, 510, 777, 415), ("Åpen renne", 800, 520, 845, 440)))
d.text((40, y + 22), "Sammenlignet med KORP mini", font=F(33, True), fill=I); y += 90; sk = 1.02
LEN = {}
for n, cx, c in (("korp", 285, O), ("yf23", 795, Y)):
    if n == "yf23": import yf23 as Q; m = Q.bygg_drift()[0]
    else: import cfd_skall_mini as Q, design_mini as dm; vg, dm.VHALE["k11"] = dm.KAND["k11"]; dm.sett(**vg); m = Q.bygg_drift()[0]
    LEN[n] = m.extents[0] / 10; x0 = m.bounds[0, 0]; lag = Image.new("L", (2 * 510, 2 * round(745 * sk)), 0); dl = ImageDraw.Draw(lag)
    for q in m.vertices[m.faces][:, :, :2]: dl.polygon([(510 + v * sk * 2, 8 + (u - x0) * sk * 2) for u, v in q], fill=255, outline=255)
    lag = lag.resize((510, round(745 * sk)), Image.LANCZOS); im.paste(Image.new("RGB", lag.size, c), (cx - 255, y), lag)
y += round(730 * sk) + 14; kx, yx = 640, W - 40; k, q = A["korp"]["tall"], A["yf23"]["tall"]
T = [("", "KORP mini", "YF-23"), ("Vekt", f'{V["korp"]["m"] * 1e3:.0f} g', f'{V["yf23"]["m"] * 1e3:.0f} g'), ("Lengde", f'{LEN["korp"]:.0f} cm', f'{LEN["yf23"]:.0f} cm'), ("Toppfart", *(f'{a["topp"] * 3.6:.0f} km/t' for a in (k, q))), ("Laveste fart", *(f'{a["sakte"] * 3.6:.0f} km/t' for a in (k, q))), ("Flytid, rolig", *(f'{km(a["best"]["min"], 0)} min' for a in (k, q)))]
for i, (n, u, v) in enumerate(T):
    if i: d.line((40, y, W - 40, y), fill=L, width=2)
    d.text((40, y + 11), n, font=F(27), fill=G); d.text((kx, y + 11), u, font=F(28, True), fill=I if i else O, anchor="ra"); d.text((yx, y + 11), v, font=F(28, True), fill=I if i else Y, anchor="ra"); y += 56
d.line((40, y, W - 40, y), fill=L, width=2); d.multiline_text((40, y + 14), "Beregnet, ikke målt. YF-23-tallene er foreløpige til resten av\nvindtunnelen er ferdig, og vekten er et anslag.", font=F(23), fill=G, spacing=6); im.crop((0, 0, W, y + 88)).save(ut, quality=90); print(y + 88)
