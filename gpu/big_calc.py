# numbers for long-form #11 (fire tornado) and Short #198 (cargo ship): python3 gpu/big_calc.py
import math
MPH = 1.609344
print('Fujita 1971: V = 14.1 (F + 2)^1.5 mph; F12 is meant to be Mach 1')
for F in range(0, 13):
    v = 14.1 * (F + 2) ** 1.5 * MPH; m = v / 3.6; print(f'F{F:<2d} {v:6.0f} km/h {m:5.0f} m/s  Mach {m / 340:.2f}  push of the wind {.5 * 1.2 * m * m / 1000:6.1f} kPa  pressure drop in the core (Rankine) {1.2 * m * m / 1000:6.1f} kPa')
assert abs(14.1 * 14 ** 1.5 - 738) < 2      # known case: Mach 1 = 738 mph at -3 C, as Fujita has it
M = 2e8; L, B, D = 400., 60., 16.; print('\nship 400 x 60 x 16 m draught, 200,000 t')
for k in (20, 100, 200, 1000, 10000, 100000, 1000000):
    v = k / 3.6; E = .5 * M * v * v; Fr = v / math.sqrt(9.81 * L); stag = .5 * 1025 * v * v
    print(f'{k:>9,} km/h  energy {E:8.2e} J = {E / 4.184e12:12.4f} kt TNT  Froude {Fr:7.2f}  water pressure on the bow {stag / 1e6:10.2f} MPa  highest a jet can rise {v * v / 2 / 9.81:12.0f} m  Mach in air {v / 340:7.1f}')
print('steel yields at about 350 MPa (0.35 GPa): above', round(math.sqrt(2 * 3.5e8 / 1025) * 3.6), 'km/h the water crushes the hull like a fist')
print('\nwave from energy put into the sea (cavity theory, Glasstone/Ward-Asphaug): cavity radius Rc, depth Dc, first wave ~Dc at Rc, falls as 1/r in deep water')
for k in (1000, 10000, 100000, 1000000):
    E = .5 * M * (k / 3.6) ** 2 * .3; R = (E / (math.pi / 8 * 1025 * 9.81 / 3 * 2)) ** .25; print(f'{k:>9,} km/h: cavity about {R:6.0f} m wide each way, {R / 3:5.0f} m deep; wave {R / 3 * R / 2000:7.1f} m at 2 km, {R / 3 * R / 10000:7.1f} m at 10 km')
