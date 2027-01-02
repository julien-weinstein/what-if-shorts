"""Numbers of long-form #20, "What If Every Swing Made Your Lightsaber TWICE as Long?"   python3 long/saber/calc.py"""
import math
G, c, R, M, g = 6.674e-11, 2.998e8, 6.371e6, 5.972e24, 9.81
print('lengths'); [print(f'  swing {n + 1:2d}: {2 ** n:>12,} m', f'= {2 ** n / 1000:,.0f} km' if n > 9 else '') for n in (0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 20, 22, 23, 24, 25, 28, 29)]
for n, T, a in ((8, .8, 72), (11, 2.2, 170), (13, 2., 90), (20, 2., 60), (22, 2, 60), (24, 1., 60), (29, 1., 60)): v = 2 ** n * math.radians(a) / T; print(f'tip speed {2 ** n:,} m, {a} deg in {T} s: {v:,.0f} m/s = {v / 343:,.1f} x sound = {v / c:.3g} c')
print('longest blade whose tip stays below light for 60 deg in 1 s: %.0f km' % (c / math.radians(60) / 1000))
d = 1.049e6; print('level blade of 1,049 km ends %.0f km above the ground' % ((math.hypot(R, d) - R) / 1000), '; at 100 km: %.0f m' % (math.hypot(R, 1e5) - R))
# Earth: a slab of thickness w through the middle is gone
w = .03 * math.sqrt(2 ** 24); rho = 11000; A = math.pi * R * R; m = rho * A * w; print(f'blade {w:.0f} m thick at 16,777 km; slab {m:.2e} kg, to vapour (1.2e7 J/kg) {m * 1.2e7:.2e} J')
# pull between two halves: each half falls with a = (3/8) g  (exact for a uniform sphere: F = 3 G M^2 / 16 R^2)
a = 3 * G * M * M / (16 * R * R) / (M / 2); print('halves pull each other with %.2f m/s2 = %.2f g' % (a, a / g)); t = math.sqrt(w / a); v = a * t; print('gap %.0f m closes in %.1f s, each half at %.0f m/s' % (w, t, v)); E = .5 * M * v * v; print(f'energy {E:.2e} J = {E / 3e23:,.0f} dinosaur asteroids (3e23 J) = {E / 4.184e15:,.0f} megatons')
print('sound (P wave) through the Earth: 20 min; surface 40-90 min')
L = 2 ** 29; print('blade to the far end: light needs %.2f s' % (L / c), '; Moon at 384,400 km: %.2f s' % (3.844e8 / c)); 
Mm, Rm = 7.342e22, 1.7374e6; am = 3 * G * Mm * Mm / (16 * Rm * Rm) / (Mm / 2); wm = .03 * math.sqrt(L); print('Moon: cut %.0f m wide, halves %.2f m/s2, closes in %.0f s' % (wm, am, math.sqrt(wm / am)))
print('Iceberg / ISS: speed 7.66 km/s, height 420 km, lap 92.9 min')
