"""Numbers for long-form #19: a hammer that keeps its size (head 50 x 28 x 28 cm) and gets heavier.   python3 long/hammer/calc.py"""
import math, numpy as np
G, g, RE, ME = 6.674e-11, 9.81, 6.371e6, 5.972e24; A = .28 * .28; V = .50 * .28 * .28; TNT = 4.184e9
ST = [('hammer', 2.3), ('loaded truck', 4e4), ('jumbo jet', 4e5), ('Eiffel Tower', 1.01e7), ('skyscraper', 3.3e8), ('Mount Everest, roughly', 1e14), ('star', 4e17 * V)]
def fall(m, h=397., passes=2, Cd=1., lat=40.75):      # through the Earth along the local vertical: gravity of a layered Earth, drag of melted or broken rock; returns (time, depth) at each turning point
    rr = np.array([0, 1.2215e6, 3.48e6, 5.701e6, 6.346e6, 6.371e6]); ro = [13000, 11000, 4900, 3500, 2800]
    def M(r): return sum(4 / 3 * math.pi * d * (min(r, b) ** 3 - a ** 3) for a, b, d in zip(rr, rr[1:], ro) if r > a)
    k = ME / M(RE); x, v, t, out = RE + h, 0., 0., []; dt = .2
    while len(out) < passes and t < 4e4:
        r = abs(x); s = 1 if x > 0 else -1; d = next((d for b, d in zip(rr[1:], ro) if r < b), 0.); a = -s * G * k * M(min(r, RE)) / r ** 2 - math.copysign(.5 * Cd * d * A * v * v / m + (3e9 * A / m if d else 0), v); v0 = v; v += a * dt; x += v * dt; t += dt
        if v0 * v < 0: out.append((t / 60, abs(x) - RE)) 
        if abs(v) < 1e-3 and r < 1e5 and t > 2000: break
    return out
if __name__ == '__main__':
    for n, m in ST:
        print(f'{n:14s} {m:8.2e} kg  on its face {m * g / A / 1e6:9.3g} MPa (concrete breaks at ~30, hard rock ~200)  own pull in g at 1/3/10/30/50/100/300 m:', ' '.join(f'{G * m / r / r / g:.2g}' for r in (1, 3, 10, 30, 50, 100, 300)))
    for n, m in ST[4:]: print(n, 'turning points (minutes, height over sea level km):', [(round(t, 1), round(h / 1000, 3)) for t, h in fall(m)])
    m = ST[-1][1]; T = fall(m); w = 360 / 1436.07
    for i, (t, h) in enumerate(T): print('comes up', 'N' if i % 2 else 'S', 40.75, 'lon', round(((-73.99 if i % 2 else 106.01) - w * t + 180) % 360 - 180, 2), f'after {t:.1f} min, {h:.0f} m over sea level')
    for v in (20, 50, 90): print('falling past at', v, 'm/s: sideways kick at 50/100/300/600 m', [round(2 * G * m / r / v, 1) for r in (50, 100, 300, 600)], 'm/s')
    E = m / 1.675e-27 * 20 * 1.602e-13; print(f'let go: {E:.2g} J (20 MeV a neutron) = {E / TNT / 1e6:.2g} Mt = {E / 3e23:.2g} dinosaur asteroids; boils the oceans {E / 3.6e27:.0f} times, melts the crust {E / 4e28:.0f} times, {E / 2.24e32:.2%} of what it takes to blow the Earth apart')
