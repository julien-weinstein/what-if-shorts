"""Short #197: a roller coaster whose first hill keeps getting taller, always into the same loop.   python3 gpu/coaster_calc.py
Train: 5 cars, 10 t with riders, 16 m long. Drag area CdA 3.5 m2 (open cars, one behind the other), rolling resistance 1.5 % of the wheel load. Air: density 1.225 exp(-h / 8.0 km). Loop: teardrop, 30 m tall, radius 8 m at the top and 20 m at the bottom.
Known case to check: Kingda Ka, 127 m drop, 206 km/h at the bottom going up; a steel coaster with a 93 m drop (Millennium Force, 91 m) reaches 150 km/h."""
import numpy as np
G, M, CDA, MU = 9.81, 10000., 3.5, .015
def drop(H, slope=80., cda=CDA, m=M):      # down a straight track at this angle, height H; returns speed, time, top speed and where, peak heating
    a = np.radians(slope); v, h, t, best = 3., float(H), 0., (0, 0); q = 0
    while h > 0:
        dt = min(.02, 2. / max(v, 1)); rho = 1.225 * np.exp(-h / 8000.); g = G * (6371e3 / (6371e3 + h)) ** 2; acc = g * np.sin(a) - MU * g * np.cos(a) - .5 * rho * cda * v * v / m; v += acc * dt; h -= v * np.sin(a) * dt; t += dt
        if v > best[0]: best = (v, h)
        q = max(q, rho * v ** 3 * .5 / 1e6)
    return v, t, best, q
def loop(v0, R0=20., R1=8., H=30., n=2000):      # round the teardrop: speed and seat force (g) on the way; stops when the train would drop off (guide wheels hold, so it rolls back when v = 0)
    s = np.linspace(0, 1, n); th = np.pi * s; r = R0 + (R1 - R0) * np.sin(th / 2) ** 2; ds = r * np.pi / n; h = np.cumsum(np.sin(th) * ds); h = h * H / h[-1]; v = v0; top = None; gm = 0
    for i in range(n):
        N = v * v / r[i] / G + np.cos(th[i]); gm = max(gm, N); dh = h[i] - (h[i - 1] if i else 0); v2 = v * v - 2 * G * dh - 2 * ds[i] * (MU * abs(N) * G + .5 * 1.225 * CDA * v * v / M)
        if v2 <= 0: return dict(stops_at=round(h[i], 1), g=round(gm, 1))
        v = v2 ** .5
    return dict(top_speed=round(v * 3.6), g_bottom=round(gm, 1), g_top=round(v * v / R1 / G - 1, 1))
if __name__ == '__main__':
    print('check: 91 m drop', round(drop(91)[0] * 3.6), 'km/h (real 150);  127 m', round(drop(127, 88)[0] * 3.6), 'km/h (real about 190-200 coming down)')
    for H in (25, 32, 40, 60, 100, 200, 400, 828, 1600, 3000, 8849, 20000, 50000, 100000, 400000):
        v, t, b, q = drop(H); T = 288 + min(v, 1e9) ** 2 / 2009; Tb = 220 + b[0] ** 2 / 2009; print(f'{H:7d} m: bottom {v * 3.6:6.0f} km/h after {t:5.0f} s, fastest {b[0] * 3.6:6.0f} km/h at {b[1] / 1000:5.1f} km (nose air {Tb - 273:5.0f} C)', loop(v))
