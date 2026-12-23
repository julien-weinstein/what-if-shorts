"""Chance that Earth, falling radially at Jupiter in the plane of the big moons, hits one: each moon's place on its orbit is random.
Hit width 2b seen in the moon's frame: Earth (speed vr) crosses the orbit while the moon moves at vo, so the sweep along the orbit is 2 b sqrt(1 + (vo/vr)^2)."""
import math
GM, GE, vinf, Re = 1.2669e17, 3.986e14, 8790., 6.371e6; T = 0
for n, a, r in (('Callisto', 1.8827e9, 2.41e6), ('Ganymede', 1.0704e9, 2.634e6), ('Europa', 6.711e8, 1.561e6), ('Io', 4.218e8, 1.822e6)):
    vr = math.sqrt(2 * (GM + GE) / a + vinf**2); vo = math.sqrt(GM / a); v = math.hypot(vr, vo); b = (Re + r) * math.sqrt(1 + 2 * GE / (Re + r) / v**2); p = 2 * b * v / vr / (2 * math.pi * a); T += p; print(f'{n:9s} fall {vr/1e3:.1f} km/s, orbit {vo/1e3:.1f} km/s, chance {p*100:.2f}%')
print(f'any of the four: {T*100:.1f}%')
