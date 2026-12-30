"""Numbers of long-form #15: two freight trains, 10,000 t and 1.6 km each, head-on in Ohio, speed doubled 24 times.   python3 long/two-trains/calc.py
Crater, fireball and air blast: Collins, Melosh & Marcus (2005), "Earth Impact Effects Program", treated as a burst at ground level with the crash energy.
What is certain: the energy. What is not: how two streams of iron moving sideways at these speeds share it between ground and air."""
from math import *
M, L, C, D = 1e7, 1600., 299792458., 1145.38e3
def energy(v): g = 1 / sqrt(1 - (v / C) ** 2); return 2 * (g - 1) * M * C * C if v > 3e6 else M * v * v      # both trains, J
def blast(E, psi_kpa):      # distance in km where a ground burst reaches this overpressure (Collins eq. 54: scaled to 1 kt, 1/3 power)
    W = E / 4.184e12; px, rx = 75000., 290.; lo, hi = 1., 1e6
    for _ in range(80):
        r = sqrt(lo * hi); p = px * rx / 4 / r * (1 + 3 * (rx / r) ** 1.3); lo, hi = (r, hi) if p > psi_kpa * 1e3 else (lo, r)
    return lo * W ** (1 / 3) / 1e3
def crater(E):      # final crater km, rock: transient crater of an impactor of the same energy at 20 km/s, 45 degrees, density 3000
    v = 2e4; m = 2 * E / v ** 2; d = (6 * m / pi / 3000) ** (1 / 3); t = 1.161 * (3000 / 2500) ** (1 / 3) * d ** .78 * v ** .44 * 9.81 ** -.22 * sin(pi / 4) ** (1 / 3) / 1e3
    return 1.25 * t if t < 2.56 else 1.17 * t ** 1.13 / 3.2 ** .13
if __name__ == '__main__':
    print(' n        km/h     time to meet    TNT          bombs(50 Mt)  crater km  20 kPa houses fall  5 kPa windows  fireball km  crash lasts')
    for i in range(25):
        k = 50 * 2 ** i; v = k / 3.6; E = energy(v); t = D / 2 / v; T = E / 4.184e9
        s = f'{t/3600:.1f} h' if t > 7200 else f'{t/60:.1f} min' if t > 90 else f'{t:.3g} s' if t > .1 else f'{t*1e3:.2g} ms'
        print(f'{i+1:2d} {k:12,} {s:>12}  {T:12.4g} t  {E/4.184e15/50:10.3g} {crater(E):9.3g} {blast(E,20):12.3g} {blast(E,5):16.3g} {.002*E**(1/3)/1e3:14.3g} {L/v:14.3g} s   v/c {v/C:.4f}')
