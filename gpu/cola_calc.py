"""Short #196: does a flipped Coke + Mentos bottle fly, and how does that change with size?   python3 gpu/cola_calc.py
2 litre bottle: 0.33 m tall, 11 cm wide, 21.7 mm mouth, 2.0 kg drink, 48 g plastic, about 6.2 g CO2 per litre (3.4 'volumes'), 1.1 kg/m3... sealed pressure ~4.5 bar absolute at 20 C.
A bottle made s times bigger: volume s^3, mouth s^2, plastic s^3 (same shape). The gas per kilo of drink does not change with size, so neither does the energy per kilo.
Flow: foam of drink + CO2 coming out of solution (Henry: dissolved = c0 * p/p0), homogeneous, isothermal, leaving at the speed the pressure drop gives (energy integral of dp/rho), choked at the mouth. k = share of the dissolved gas that gets out in time."""
import numpy as np
R, T, M, PA, G, RHO = 8.314, 293., .044, 1.013e5, 9.81, 1000.
def rho(p, p0, c0, k):       # foam density at pressure p; gas out of solution since p0
    x = k * c0 * np.clip(1 - p / p0, 0, 1); return (1 + c0) / (1 / RHO + x * R * T / (M * p))
def jet(pt, p0, c0, k):      # mouth at best (choked) pressure: returns speed, density, pressure
    p = np.geomspace(pt, PA, 300); r = rho(p, p0, c0, k); w = np.concatenate([[0], np.cumsum(.5 * (1 / r[1:] + 1 / r[:-1]) * (p[:-1] - p[1:]))]); v = np.sqrt(2 * w); i = np.argmax(r * v); return v[i], r[i], p[i]
def fly(s, k=.5, n=1, load=0., dt=None, cd=.5, flip=True, p0=4.5e5, plastic=.048, press=True):
    c0 = .0062; A = np.pi / 4 * .0217 ** 2 * s * s; Ab = np.pi / 4 * .11 ** 2 * s * s; h0 = .30 * s; m = 2.0 * s ** 3; me = plastic * s ** 3; z = u = t = 0.; dt = dt or 2e-4 * s; top = umax = 0; T0 = None; lift = None; burn = 0; m0 = m
    pg = p0      # pressure in the head space and drink
    while t < 400 * dt * 1000 and (m > .01 * m0 or z > 0):
        F = q = 0.
        if m > .01 * m0:
            f = m / m0; pg = PA + (p0 - PA) * f if press else PA * 1.05      # the gas left in the drink falls as it empties
            hyd = RHO * (G + max(u - 0, 0) * 0) * h0 * f; v, r, pe = jet(pg + hyd, p0, c0, k); q = min(r * v * A, m / dt); F = q * v + (pe - PA) * A; burn = t
        W = (m + me) * G + load * G / n; D = .5 * 1.2 * cd * Ab * u * abs(u); a = (F - W - D) / (m + me + load / n)
        if T0 is None: T0 = F / W; ve = v
        if z <= 0 and a < 0 and u <= 0: a = 0; u = 0
        elif lift is None and a > 0: lift = m / m0
        u += a * dt; z = max(0, z + u * dt); m = max(0, m - q * dt); t += dt; top = max(top, z); umax = max(umax, u)
        if z <= 0 and m <= .01 * m0: break
    return dict(TW=round(T0, 3), jet=round(ve, 1), lifts_at=lift and round(lift, 3), burn=round(burn, 2), vmax=round(umax, 1), top=round(top, 1), secs=round(t, 1))
if __name__ == '__main__':
    for k in (.2, .5, 1.): 
        print('gas getting out in time', k)
        for s in (1, 3, 6, 10, 30, 100, 300, 1000): print('  %5.1f m tall %14.0f L' % (.33 * s, 2 * s ** 3), fly(s, k))
    print('many small bottles, each lifting L kg'); [print('  ', L, fly(1, .5, 1, L)) for L in (.5, 1, 2, 4, 6, 8, 10)]
