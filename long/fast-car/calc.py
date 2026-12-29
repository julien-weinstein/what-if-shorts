# What an indestructible family car (1,500 kg, 2.2 m2 of front) does to the air and the city at each speed.   python3 long/fast-car/calc.py
# Energy given to the air per metre driven = drag: 1/2 rho v^2 Cd A; near light speed the car sweeps up every air atom it meets: gamma (gamma - 1) rho A c^2 (gamma^2 when gamma is large).
# Blast reach: a line of explosive of E joule per metre gives overpressure p at r = sqrt(E / p0) x k(p) (cylindrical blast, Plooster/Taylor scaling); 35 kPa flattens houses, 5 kPa breaks windows.
import math
c, rho, A, m, p0, TNT = 2.998e8, 1.2, 2.2, 1500., 1.013e5, 4.184e12      # TNT = J per kiloton
def gam(v): return 1 / math.sqrt(1 - (v / c) ** 2)
def ke(v): b = v / c; return .5 * m * v * v if b < .01 else (gam(v) - 1) * m * c * c
def perm(v): b = v / c; Cd = .3 if v < 250 else 1.0; return .5 * rho * v * v * Cd * A if b < .01 else gam(v) * (gam(v) - 1) * rho * A * c * c
def reach(E, p): k = {35e3: 1.0, 5e3: 5.0}[p]; return k * math.sqrt(E / p0)
if __name__ == '__main__':
    print('speed'.rjust(16), 'car energy'.rjust(16), 'into air per m'.rjust(20), 'houses flat to', 'windows to', '20 km crossing')
    for n, v in [('100 km/h', 27.8), ('200 km/h', 55.6), ('400 km/h', 111), ('800 km/h', 222), ('1,235 = Mach 1', 343), ('3,000 km/h', 833), ('10,000 km/h', 2778), ('28,000 orbit', 7800), ('100,000 km/h', 27778), ('1 M km/h', 2.78e5), ('1 % c', .01 * c), ('10 % c', .1 * c), ('50 % c', .5 * c), ('90 % c', .9 * c), ('99 % c', .99 * c), ('99.99 % c', .9999 * c)]:
        E, P = ke(v), perm(v); print(n.rjust(16), f'{E / TNT:12.3g} kt', f'{P:12.3g} J = {P / TNT:8.2g} kt', f'{reach(P, 35e3):10.3g} m', f'{reach(P, 5e3):10.3g} m', f'{P * 2e4 / TNT / 1e3:10.3g} Mt', f'{2e4 / v:.3g} s')
# --- near light speed: the car flies straight, so it only touches the air on a tangent. Air met in total = sea level air times sqrt(2 pi R H) = 583 km
if __name__ == '__main__':
    import math as _m
    L = _m.sqrt(2 * _m.pi * 6.371e6 * 8500); print(f'\ntangent path {L / 1e3:.0f} km of sea-level air; dinosaur asteroid about 100 million Mt (4e23 J)')
    for b in (.01, .1, .5, .9, .99, .9999): g = 1 / _m.sqrt(1 - b * b); e = (.5 if b < .2 else 1) * 1.2 * 2.2 * (g * b * 3e8) ** 2 * (1 if b < .2 else 1); M = e * L / 4.184e15; print(f'{b * 100:g} % c: {e / 4.184e12:.3g} kt a metre, {M:.3g} Mt in all = {M / 50:.3g} Tsar Bombas = {M / 1e8:.3g} asteroids; car energy {(g - 1) * 1500 * 9e16 / 4.184e15:.3g} Mt; time on the {2 * _m.sqrt(2 * 6371 * 10):.0f} km below 10 km height {714 / (b * 3e5) * 1000:.3g} ms')
