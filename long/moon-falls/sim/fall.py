#!/usr/bin/env python3
"""What if the Moon stopped in its orbit and fell straight down?

Radial two-body infall from rest (relative separation r0 = 384,400 km), μ = G(M⊕ + M☾).
Time to fall from r0 to r (closed form):  t(r) = sqrt(r0³/2μ) · [ sqrt(x(1−x)) + arccos(sqrt(x)) ],  x = r/r0.
Speed at r: v = sqrt(2μ(1/r − 1/r0)). Contact when r = R⊕ + R☾.
Also: angular size in the sky (from Earth's surface facing the Moon), tide-raising force relative to today (∝ 1/d³),
Roche limits, collision energy in the centre-of-mass frame, comparison numbers.
"""
import math
G = 6.674e-11; ME = 5.972e24; MM = 7.342e22; RE = 6.371e6; RM = 1.7374e6; r0 = 3.844e8
mu = G * (ME + MM); T = math.sqrt(r0**3 / (2 * mu))
t = lambda r: T * (math.sqrt((r / r0) * (1 - r / r0)) + math.acos(math.sqrt(r / r0)))
v = lambda r: math.sqrt(2 * mu * (1 / r - 1 / r0))
rc = RE + RM; tc = t(rc)
print(f"fall time to contact: {tc/86400:.3f} days = {tc/3600:.1f} h; impact speed {v(rc)/1e3:.2f} km/s")
ang = lambda r: 2 * math.degrees(math.atan(RM / (r - RE)))   # seen from the sub-lunar point
a0 = ang(r0)
rho_E, rho_M = 5514, 3344
roche_fluid = 2.44 * RE * (rho_E / rho_M) ** (1 / 3); roche_rigid = 1.26 * RE * (rho_E / rho_M) ** (1 / 3)
print(f"Roche limit: fluid {roche_fluid/1e3:.0f} km, rigid {roche_rigid/1e3:.0f} km (centre to centre)")
print(f"{'dist km':>10} {'t (days)':>9} {'left':>12} {'speed km/s':>10} {'size× today':>11} {'ang°':>6} {'tide×':>10}")
for d in [384400, 300000, 200000, 150000, 100000, 75000, 50000, 42164, 30000, 20000, roche_fluid / 1e3, 15000, 12000, roche_rigid / 1e3, 9000, rc / 1e3]:
    r = d * 1e3; left = tc - t(r)
    lt = f"{left/86400:.2f} d" if left > 86400 else (f"{left/3600:.2f} h" if left > 3600 else f"{left/60:.1f} min")
    print(f"{d:10.0f} {t(r)/86400:9.3f} {lt:>12} {v(r)/1e3:10.3f} {ang(r)/a0:11.1f} {ang(r):6.2f} {(r0/r)**3:10.0f}")
for day in [1, 2, 3, 4, 4.5]:   # distance after N days (invert numerically)
    lo, hi = rc, r0
    for _ in range(100):
        m = (lo + hi) / 2
        if t(m) > day * 86400: lo = m
        else: hi = m
    print(f"after {day} days: {lo/1e3:,.0f} km, speed {v(lo):.0f} m/s, looks {ang(lo)/a0:.1f}× wider")
mred = ME * MM / (ME + MM); E = 0.5 * mred * v(rc) ** 2
print(f"collision energy {E:.2e} J = {E/4.2e23:.2e} × Chicxulub; boil oceans (3.6e27 J) ×{E/3.6e27:.0f}; Earth binding 2.24e32 J -> {E/2.24e32*100:.1f}%")
print(f"melting: rock latent+sensible ≈ 1.5e6 J/kg -> {E/1.5e6:.2e} kg of rock = {E/1.5e6/(ME*0.004)*100:.0f}% of the crust's mass (crust ≈ 0.4% of Earth)")
print(f"orbital speed today {math.sqrt(mu/r0):.0f} m/s; Moon mass = {MM/ME*100:.2f}% of Earth; Earth after merge +{MM/ME*100:.1f}% mass")
print(f"Moon volume: {4/3*math.pi*RM**3/1e9:.2e} km³; USA width 4500 km vs Moon {2*RM/1e3:.0f} km")
