"""KORP mini: 40 cm spenn, 30 mm innvendig vifte, haleflate, to finner. Mål i mm, x bakover fra nesen."""
import numpy as np
KRUM = 0.  # krumning i ytterving, andel av korde
X_CHINE, Y_CHINE, SWEEP, Y_TIP, X_TE = 270., 50., 50., 200., 555.  # nesen forlenget 45 mm for å få batteriet langt nok fram
T = np.tan(np.radians(SWEEP)); X_TIP = X_CHINE + (Y_TIP - Y_CHINE) * T
BAK = dict(x1=645., y=40.)                                       # bakkropp
FLAPERON = dict(y0=56., y1=192., chord=32.)
HALE = dict(y0=38., y1=150., x_le=585., cr=95., ct=60., sweep=38.)   # helbevegelig haleflate
FINNE = dict(y=36., x_le=507., cr=105., ct=52., h=80., sweep=42., cant=12., ror=24.)
DYSE = dict(x0=645., x1=677., r0=18., r1=16.1)
def y_kant(x):
    s = np.clip(np.asarray(x, float) / X_CHINE, 0, 1)
    return np.where(np.asarray(x) <= X_CHINE, 2 + (Y_CHINE - 2) * (1 - (1 - s)**1.9)**.9, np.minimum(Y_CHINE + (x - X_CHINE) / T, Y_TIP))
_x = np.linspace(0, X_TIP, 9001)
def x_le(y): return np.interp(np.abs(y), y_kant(_x), _x)
def planform():
    y = np.linspace(0, Y_TIP, 4001); c = (X_TE - x_le(y)) / 1e3; S = 2 * np.trapezoid(c, y / 1e3)
    return dict(S=S, b=2 * Y_TIP / 1e3, MAC=2 * np.trapezoid(c**2, y / 1e3) / S)
# V-hale 45 grader: dx = flyttet fram, kort = hvor mye bakkropp og dyse kortes [mm]
VHALE = dict(bak=dict(dx=0., kort=0.), tett=dict(dx=75., kort=45.), opp=dict(dx=140., kort=80.))
def sett(b=400., krum=0., flapkorde=32., sveip=50.):
    """Bytt vinge: spenn b [mm], krumning (0.02 = 2 %), dybde på flaperon [mm]."""
    global Y_TIP, X_TIP, _x, FLAPERON, KRUM, SWEEP, T
    SWEEP = sveip; T = np.tan(np.radians(sveip))
    Y_TIP = b / 2; X_TIP = X_CHINE + (Y_TIP - Y_CHINE) * T; _x = np.linspace(0, X_TIP, 9001); KRUM = krum; FLAPERON = {**FLAPERON, "y1": Y_TIP - 8, "chord": flapkorde}
# Kandidater i optimaliseringen: (vinge, V-hale). z0 = høyden på halens rot
_V = dict(b=440., krum=.02, flapkorde=50.)
KAND = dict(
    k1=(_V, dict(dx=0., kort=0., sk=1.2, vinkel=35.)),
    k2=(_V, dict(dx=60., kort=36., sk=1.3, vinkel=35.)),
    k3=(_V, dict(dx=0., kort=0., sk=1.2, vinkel=35., z0=-4.)),
    k4=({**_V, "sveip": 45.}, dict(dx=0., kort=0., sk=1.2, vinkel=35.)))
# Runde 2b: mindre pilform mot nesen-opp-tendens; k8 = lav haleflate + skrå V-finner (F-22-oppsett)
_W = dict(krum=.02, flapkorde=50.)
KAND.update(
    k5=(dict(b=420., sveip=40., **_W), dict(dx=0., kort=0., sk=1.1, vinkel=35.)),
    k6=(dict(b=440., sveip=45., **_W), dict(dx=0., kort=0., sk=1.15, vinkel=25., z0=-2.)),
    k7=(dict(b=420., sveip=40., **_W), dict(dx=0., kort=0., sk=1.15, vinkel=25., z0=-2.)),
    k8=(dict(b=440., sveip=45., **_W), dict(dx=75., kort=0., sk=.75, vinkel=50., lav=True)))
# Endelig utgave: k8 med større og brattere finner (retningsstabilitet)
KAND["k9"] = (KAND["k8"][0], dict(dx=45., kort=0., sk=.8, vinkel=60., lav=True))
# k10: som k9, men 45 mm kortere nese (alt bak innløpet på x = 238 er likt)
KAND["k10"] = (KAND["k9"][0], {**KAND["k9"][1], "nese": 45.})
KAND["k11"] = (KAND["k10"][0], {**KAND["k10"][1], "f22": True})   # slank kropp, F-22-inntak, kile, ingen sugeluker
