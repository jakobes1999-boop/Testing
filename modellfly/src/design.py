"""KORP v1 (64 mm EDF, 60 cm spenn, fast understell) - alle designparametre samlet. Mål i mm, x bakover fra nesen, y mot høyre vinge, z opp."""
import numpy as np

X_TE = 900.0        # vingens bakkant
Y_CHINE = 80.0      # halvbredde der chine går over i vinge
X_CHINE = 430.0      # x der vingens forkant starter
SWEEP = 55.0         # forkantsvinkel [grader]
Y_TIP = 300.0        # halvt vingespenn
TC = 0.08            # tykkelse/korde på vingen
EDGE = 0.8           # halv kanttykkelse (2 perimetre x 0.4 mm -> 1.6 mm kant)
H_UP, H_LO = 45.0, 39.0   # kroppens halvhøyde over/under (rommer 64 mm EDF, ca. 70 mm ytre diameter)

FIN = dict(y=125.0, x_le=722.0, cr=155.0, ct=75.0, h=118.0, sweep=42.0, cant=15.0, tc=0.07)
ELEVON = dict(y0=88.0, y1=286.0, chord=65.0)
NOZZLE = dict(x0=842.0, x1=945.0, r0=37.0, r1=29.5)
RHO, NU, G = 1.225, 1.46e-5, 9.81

T = np.tan(np.radians(SWEEP))

def y_edge(x):
    """Halvbredde av planformen ved x (chine + deltavinge)."""
    x = np.asarray(x, float)
    s = np.clip(x / X_CHINE, 0, 1)
    chine = 3.0 + (Y_CHINE - 3.0) * (1 - (1 - s) ** 1.9) ** 0.9
    wing = Y_CHINE + (x - X_CHINE) / T
    return np.where(x <= X_CHINE, chine, np.minimum(wing, Y_TIP))

_xs = np.linspace(0, X_TE, 20001)
def x_le(y):
    """Forkantens x ved spennposisjon y."""
    return np.interp(np.abs(y), y_edge(_xs)[: np.searchsorted(_xs, X_CHINE + (Y_TIP - Y_CHINE) * T)],
                     _xs[: np.searchsorted(_xs, X_CHINE + (Y_TIP - Y_CHINE) * T)])

def planform():
    y = np.linspace(0, Y_TIP, 4001)
    c = (X_TE - x_le(y)) / 1000
    ym = y / 1000
    S = 2 * np.trapezoid(c, ym)
    mac = 2 * np.trapezoid(c**2, ym) / S
    xmac = 2 * np.trapezoid(c * x_le(y) / 1000, ym) / S
    b = 2 * Y_TIP / 1000
    return dict(S=S, b=b, AR=b * b / S, MAC=mac, x_MAC_LE=xmac, tupp=float(c[-1]))

if __name__ == "__main__":
    print(planform())
